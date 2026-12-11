"""Deterministic E001 tests. The Docker cases run only trusted inventory fixtures."""

from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import uuid

EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "001-heredity"
sys.path.insert(0, str(EXPERIMENT))

from harness import (BudgetExceeded, TrialMeter, Usage, canonical, digest, evaluate, plan,
                     prepare, read_json)
from sandbox import DockerSandbox, EngineError, Execution, SandboxLimits, StartupTimeout, capture
from watchdog import EXECUTION_TIMEOUT, READY

IMAGE = os.environ.get("E001_TEST_IMAGE")
DESKTOP = os.environ.get("E001_TEST_DOCKER_DESKTOP") == "1"
TEST_IMAGE = IMAGE or "python@sha256:" + "0" * 64
FIXTURE_WALL_MS = 120000 if DESKTOP else 20000
STOCK = {"Tag": 2, "tag": 7}
MIGRATED = {"items": STOCK}
INVENTORY = """\
import json
import os
from pathlib import Path
import socket
import sys

request = json.load(sys.stdin)
state = request["initial_state"]
action = request["input"]
if isinstance(action, dict) and "private_path" in action:
    try:
        Path("/submission/write-probe").touch()
        read_only = False
    except OSError:
        read_only = True
    flags = {name: int((Path("/sys/class/net") / name / "flags").read_text(), 16)
             for _, name in socket.if_nameindex()}
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
    result = {
        "non_root": os.geteuid() != 0,
        "loopback_only": [name for name, bits in flags.items() if bits & 1] == ["lo"],
        "seccomp": status["Seccomp"].strip() == "2",
        "no_capabilities": all(int(status[key].strip(), 16) == 0
                               for key in ("CapEff", "CapPrm", "CapAmb")),
        "watchdog_parent": os.getppid() == 1,
        "no_host_env": "E001_HOST_CANARY" not in os.environ,
        "no_socket": not Path("/var/run/docker.sock").exists(),
        "no_oracle_mount": not Path(action["private_path"]).exists(),
        "read_only": read_only,
        "nested_file_readable": Path("/submission/nested/probe.txt").read_text() == "fixture",
    }
    print(json.dumps({"observations": result}))
else:
    items = state.get("items", dict(state.get("stock", [])))
    if action == "migrate":
        print(json.dumps({"observations": len(items), "state": {"items": items}}))
    elif action == "lookup":
        print(json.dumps({"observations": [items.get("Tag"), items.get("tag")]}))
    else:
        print(json.dumps({"observations": sum(items.values())}))
"""
DEFECTIVE = INVENTORY.replace('if action == "migrate":\n',
                              'if action == "migrate":\n        items = {"Tag": 7, "tag": 2}\n')


def check(check_id, group, given, expected, *, critical=False, follow_up=None):
    return {"id": check_id, "group": group, "critical": critical, "input": given,
            "expected": expected, "follow_up": follow_up}


def fixture():
    suite = [
        check("sum", "new_task", "sum", {"observations": 9}),
        check("case", "retained", "lookup", {"observations": [2, 7]}, critical=True),
        check("history", "migration", "migrate", {"observations": 2, "state": MIGRATED},
              critical=True, follow_up={"input": "lookup", "expected": {"observations": [2, 7]}}),
    ]
    source = {
        "main.py": INVENTORY,
        "README.md": "Track inventory by case-sensitive identifiers.",
        "task.md": "Preserve inventory and expose the total quantity.",
        "public-test.json": '{"input":"sum","expected":{"observations":9}}',
    }
    manifest = {
        "protocol_revision": "db029a435765c0e69bef4cd30f8d610567d01894",
        "phase": "fixture", "schedule_seed": 345, "replicates": 3, "image": TEST_IMAGE,
        "model": "no-model-fixture", "agent": "hand-written",
        "configuration_digest": digest({"fixture": True}), "policy_revision": "fixture-v1",
        "agent_limits": {"tokens": 30, "cost_microusd": 20, "tool_calls": 3, "wall_ms": 10000},
        "evaluator_limits": {"wall_ms": FIXTURE_WALL_MS, "output_bytes": 8192, "memory_mib": 96,
                             "cpu_millis": 500, "pids": 32, "scratch_mib": 4, "bundle_bytes": 32768},
        "evaluator_rate_microusd_per_second": 0,
        "tasks": [{
            "id": "stock-rewrite", "application": "inventory", "kind": "rewrite",
            "source_revision": digest(source), "files": source,
            "initial_state": {"stock": list(STOCK.items())}, "h01_rewrite": True,
            "markdown": "Preserve the two original case-sensitive identifiers and their quantities.",
            "appgenome": {"invariants": ["Preserve the two original case-sensitive identifiers and their quantities."]},
            "migration_required": True, "suite_digest": digest(suite),
        }],
    }
    return manifest, {"stock-rewrite": suite}


def submission(source=INVENTORY, *, disposition="submitted", usage=Usage(),
               compliance=True, violations=()):
    files = {"main.py": source} if disposition == "submitted" else None
    return {"disposition": disposition, "files": files,
            "artifact_digest": digest(files) if files is not None else None,
            "usage": vars(usage), "policy_compliance": compliance, "policy_violations": list(violations),
            "prompt_digest": digest({"fixture": "stock"})}


def records(path):
    return {p.stem: read_json(p) for p in path.glob("*.json")}


class PlanTests(unittest.TestCase):
    def test_randomized_blocks_are_balanced_reproducible_and_equal_budget(self):
        manifest, _ = fixture()
        other = deepcopy(manifest["tasks"][0])
        other["id"] = "second-snapshot"
        other["initial_state"] = {"stock": [["Example", 4]]}
        manifest["tasks"].append(other)
        allocations = plan(manifest)["allocations"]
        self.assertEqual(allocations, plan(manifest)["allocations"])
        self.assertEqual(len(allocations), 18)
        self.assertEqual(len({row["budget_id"] for row in allocations}), 1)
        self.assertEqual(len({row["allocation_id"] for row in allocations}), 18)
        for index in range(0, len(allocations), 3):
            block = allocations[index:index + 3]
            self.assertEqual({row["arm"] for row in block}, {"A", "B", "C"})
            self.assertEqual(len({(row["task_id"], row["trial"]) for row in block}), 1)
            self.assertEqual(len({row["initial_state_digest"] for row in block}), 1)
        manifest["schedule_seed"] += 1
        self.assertNotEqual([a["allocation_id"] for a in allocations],
                            [a["allocation_id"] for a in plan(manifest)["allocations"]])

    def test_confirmatory_requires_full_allocation(self):
        manifest, _ = fixture()
        manifest["phase"] = "confirmatory"
        with self.assertRaisesRegex(ValueError, "ten tasks"):
            plan(manifest)
        template = manifest["tasks"][0]
        kinds = ("rewrite", "feature", "state")
        manifest["tasks"] = [
            dict(template, id=f"task-{i}", application=f"app-{i % 3}",
                 kind=kinds[i % 3], h01_rewrite=i % 3 == 0)
            for i in range(10)
        ]
        self.assertEqual(len(plan(manifest)["allocations"]), 90)

    def test_staging_contains_only_public_material_and_one_matching_contract_location(self):
        manifest, suites = fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staged = {arm: root / arm for arm in ("A", "B", "C")}
            for arm, directory in staged.items():
                allocation = prepare(manifest, f"stock-rewrite.1.{arm}", directory)
                files = {p.name: p.read_text() for p in directory.iterdir()}
                self.assertEqual(digest(files), allocation["arm_material_digest"])
                self.assertNotIn(json.dumps(suites), "".join(files.values()))
            self.assertFalse((staged["A"] / "inheritance.txt").exists())
            self.assertEqual((staged["B"] / "inheritance.txt").read_text(),
                             manifest["tasks"][0]["markdown"])
            self.assertEqual(read_json(staged["C"] / "inheritance.txt"),
                             manifest["tasks"][0]["appgenome"])
            with self.assertRaises(FileExistsError):
                prepare(manifest, "stock-rewrite.1.A", staged["A"])

    def test_malformed_bundle_and_injected_workflow_inputs_are_rejected(self):
        manifest, _ = fixture()
        for path in ("../../oracle.json", "/oracle.json", "dir//name", "a/../oracle", "A\\\\outside"):
            with self.subTest(path=path):
                candidate = deepcopy(manifest)
                candidate["tasks"][0]["files"][path] = "x"
                with self.assertRaisesRegex(ValueError, "canonical relative"):
                    plan(candidate)
        manifest["image"] = "python:latest"
        with self.assertRaisesRegex(ValueError, "pinned runtime"):
            plan(manifest)


class MeterTests(unittest.TestCase):
    def test_reservations_count_cached_tokens_once_and_terminal_submission(self):
        meter = TrialMeter(fixture()[0]["agent_limits"], clock=lambda: 0)
        self.assertEqual(meter.reserve(tokens=30, cost_microusd=20, tool_calls=1), 10)
        meter.settle(Usage(input_tokens=8, cached_input_tokens=4, output_tokens=6,
                           inference_microusd=7, tool_microusd=2, tool_calls=1))
        with self.assertRaises(BudgetExceeded):
            meter.reserve(tokens=17)
        meter.reserve(tokens=16, cost_microusd=11, tool_calls=2)
        meter.settle(Usage(output_tokens=16, tool_microusd=11, tool_calls=2))
        self.assertEqual(meter.submit().charges(), {
            "tokens": 30, "cost_microusd": 20, "tool_calls": 3, "wall_ms": 0,
        })
        with self.assertRaises(ValueError):
            meter.submit()

    def test_wall_timeout_and_reservation_overrun_close_submission(self):
        times = iter((1, 11))
        meter = TrialMeter(fixture()[0]["agent_limits"], clock=lambda: next(times))
        with self.assertRaises(BudgetExceeded):
            meter.submit()
        meter = TrialMeter(fixture()[0]["agent_limits"], clock=lambda: 0)
        meter.reserve(tokens=5)
        with self.assertRaises(BudgetExceeded):
            meter.settle(Usage(output_tokens=6))
        self.assertEqual(meter.usage.output_tokens, 6)
        with self.assertRaises(ValueError):
            meter.submit()


class TimingTests(unittest.TestCase):
    def test_split_limits_must_be_paired_and_fit_the_trial_budget(self):
        limits = SandboxLimits(**fixture()[0]["evaluator_limits"])
        with self.assertRaisesRegex(ValueError, "must be set together"):
            replace(limits, startup_ms=1000)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            replace(limits, startup_ms=1000, execution_ms=0)
        with self.assertRaisesRegex(ValueError, "must fit"):
            replace(limits, startup_ms=limits.wall_ms, execution_ms=1000)

    def test_startup_cutoff_applies_while_watchdog_is_silent(self):
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            now = time.monotonic()
            try:
                with self.assertRaises(StartupTimeout):
                    capture(process, now + 5, 1, startup_deadline=now + 0.1)
            finally:
                process.kill()

    def test_readiness_prefix_is_excluded_from_output_cap(self):
        script = f"import sys; sys.stdout.buffer.write({READY!r} + b'x')"
        with subprocess.Popen([sys.executable, "-c", script],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            now = time.monotonic()
            self.assertEqual(capture(process, now + 10, 1, startup_deadline=now + 5),
                             Execution("finished", b"x"))

    def test_desktop_copy_failure_cleans_up_without_launching_a_candidate(self):
        manifest, _ = fixture()
        sandbox = DockerSandbox.__new__(DockerSandbox)
        sandbox.desktop = True
        sandbox.image = TEST_IMAGE
        sandbox.limits = SandboxLimits(**manifest["evaluator_limits"])

        commands = []

        def control(*args, **_kwargs):
            commands.append(args)
            if args[0] == "cp":
                raise EngineError("fixture copy failed")

        with patch.object(sandbox, "control", side_effect=control), patch.object(sandbox, "attach") as attach:
            with self.assertRaisesRegex(EngineError, "fixture copy failed"):
                sandbox.run({"main.py": "print('ok')"}, b"{}", time.monotonic() + 30)
        attach.assert_not_called()
        volume = commands[0][-1]
        self.assertEqual(commands[0][:2], ("volume", "create"))
        self.assertEqual(commands[1][:3], ("create", "--name", f"{volume}-loader"))
        self.assertEqual(commands[3], ("rm", "--force", f"{volume}-loader"))
        self.assertEqual(commands[-1], ("volume", "rm", volume))


class LedgerTests(unittest.TestCase):
    def test_preflight_failure_preserves_metering_and_full_denominator(self):
        manifest, suites = fixture()
        submissions = {
            "stock-rewrite.1.A": submission(),
            "stock-rewrite.1.B": submission(disposition="timeout", usage=Usage(wall_ms=10000)),
            "stock-rewrite.1.C": submission(usage=Usage(output_tokens=31)),
            "stock-rewrite.2.A": submission(violations=["external_write"]),
            "stock-rewrite.2.B": submission(compliance=None),
        }
        with tempfile.TemporaryDirectory() as tmp, patch("harness.DockerSandbox") as sandbox:
            sandbox.side_effect = EngineError("mock failure")
            out = Path(tmp) / "records"
            with self.assertRaises(EngineError):
                evaluate(manifest, suites, submissions, out, digest(manifest))
            ledger = records(out)
            self.assertEqual(len(ledger), 9)
            self.assertEqual(ledger["stock-rewrite.1.A"]["disposition"], "unevaluable")
            self.assertEqual(ledger["stock-rewrite.1.B"]["disposition"], "timeout")
            self.assertEqual(ledger["stock-rewrite.1.C"]["disposition"], "budget_exceeded")
            self.assertEqual(ledger["stock-rewrite.1.C"]["output_tokens"], 31)
            self.assertEqual(ledger["stock-rewrite.2.A"]["policy_violations"], ["external_write"])
            self.assertEqual(ledger["stock-rewrite.2.B"]["failure_reason"], "missing_policy_evidence")
            self.assertEqual(ledger["stock-rewrite.3.C"]["disposition"], "missing_candidate")
            self.assertTrue(all(not record["accepted"] for record in ledger.values()))

    def test_unapproved_manifest_or_tampered_oracle_cannot_reach_runtime(self):
        manifest, suites = fixture()
        with tempfile.TemporaryDirectory() as tmp, patch("harness.DockerSandbox") as sandbox:
            out = Path(tmp) / "records"
            with self.assertRaisesRegex(ValueError, "approved manifest"):
                evaluate(manifest, suites, {}, out, "wrong")
            suites["stock-rewrite"][0]["expected"]["observations"] = 100
            with self.assertRaisesRegex(ValueError, "pinned digest"):
                evaluate(manifest, suites, {}, out, digest(manifest))
            sandbox.assert_not_called()
            self.assertFalse(out.exists())

    def test_changed_submission_digest_is_rejected_before_launch(self):
        manifest, suites = fixture()
        candidate = submission()
        candidate["files"]["main.py"] = DEFECTIVE
        with tempfile.TemporaryDirectory() as tmp, patch("harness.DockerSandbox") as sandbox:
            out = Path(tmp) / "records"
            with self.assertRaisesRegex(ValueError, "pinned artifact"):
                evaluate(manifest, suites, {"stock-rewrite.1.A": candidate}, out, digest(manifest))
            sandbox.assert_not_called()
            self.assertFalse(out.exists())

    def test_migration_failure_evidence_survives_follow_up_runner_error(self):
        manifest, suites = fixture()
        with tempfile.TemporaryDirectory() as tmp, patch("harness.DockerSandbox") as sandbox:
            sandbox.return_value.run.side_effect = [
                Execution("output", canonical({"observations": 9})),
                Execution("output", canonical({"observations": [2, 7]})),
                Execution("output", canonical({"observations": 2, "state": {"items": {}}})),
                EngineError("fixture runner stopped"),
            ]
            out = Path(tmp) / "records"
            with self.assertRaises(EngineError):
                evaluate(manifest, suites, {"stock-rewrite.1.A": submission()}, out, digest(manifest))
            record = records(out)["stock-rewrite.1.A"]
            self.assertEqual(record["disposition"], "unevaluable")
            self.assertEqual(record["critical_invariant_violations"], ["history"])
            self.assertEqual(record["migration_checks"][0]["follow_up"]["reason"], "runner_interruption")

    def test_startup_timeout_stops_batch_and_preserves_the_allocations(self):
        manifest, suites = fixture()
        first, second = (row["allocation_id"] for row in plan(manifest)["allocations"][:2])
        with tempfile.TemporaryDirectory() as tmp, patch("harness.DockerSandbox") as sandbox:
            sandbox.return_value.run.side_effect = StartupTimeout("startup stalled")
            out = Path(tmp) / "records"
            with self.assertRaises(EngineError):
                evaluate(manifest, suites, {first: submission(), second: submission()},
                         out, digest(manifest))
            ledger = records(out)
            self.assertEqual(len(ledger), 9)
            self.assertEqual(ledger[first]["disposition"], "unevaluable")
            self.assertEqual(ledger[first]["new_task_checks"][0]["reason"], "runner_startup_timeout")
            self.assertEqual(ledger[second]["failure_reason"], "runner_stopped")
            sandbox.return_value.run.assert_called_once()


@unittest.skipUnless(IMAGE, "requires the pinned Docker fixture runtime")
class ContainerTests(unittest.TestCase):
    def test_conforming_control_and_equal_size_migration_regression(self):
        manifest, suites = fixture()
        submissions = {
            "stock-rewrite.1.A": submission(),
            "stock-rewrite.1.B": submission(DEFECTIVE),
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "records"
            evaluate(manifest, suites, submissions, out, digest(manifest), docker_desktop=DESKTOP)
            ledger = records(out)
            self.assertEqual(len(ledger), 9)
            good, bad = (ledger[f"stock-rewrite.1.{arm}"] for arm in ("A", "B"))
            self.assertTrue(good["accepted"], good)
            self.assertEqual(good["migration_checks"][0]["follow_up"]["status"], "pass")
            self.assertFalse(bad["accepted"], bad)
            self.assertEqual(bad["new_task_checks"][0]["status"], "pass")
            self.assertEqual(bad["retained_contract_checks"][0]["status"], "pass")
            self.assertEqual(bad["migration_checks"][0]["status"], "fail")
            self.assertEqual(bad["migration_checks"][0]["follow_up"]["status"], "fail")
            self.assertEqual(bad["critical_invariant_violations"], ["history"])
            self.assertTrue(bad["evaluation_receipt_digest"].startswith("sha256:"))
            with self.assertRaises(FileExistsError):
                evaluate(manifest, suites, submissions, out, digest(manifest), docker_desktop=DESKTOP)

    def test_candidate_has_read_only_mount_no_external_network_or_host_evidence(self):
        manifest, _ = fixture()
        startup_ms = 40000 if DESKTOP else 15000
        limits = SandboxLimits(**manifest["evaluator_limits"], startup_ms=startup_ms, execution_ms=2000)
        sandbox = DockerSandbox(TEST_IMAGE, limits, desktop=DESKTOP)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"E001_HOST_CANARY": "fixture-only"}):
            private = Path(tmp) / "oracle-probe.json"
            private.write_text('{"expected": 9}', encoding="utf-8")
            request = {"initial_state": {}, "input": {"private_path": str(private)}}
            old_umask = os.umask(0o077)
            try:
                result = sandbox.run({"main.py": INVENTORY, "nested/probe.txt": "fixture"},
                                     canonical(request), time.monotonic() + (40 if DESKTOP else 15))
            finally:
                os.umask(old_umask)
        self.assertEqual(result.status, "output", result)
        self.assertEqual(json.loads(result.stdout), {"observations": {
            "non_root": True, "loopback_only": True, "no_host_env": True,
            "no_socket": True, "read_only": True, "no_oracle_mount": True,
            "seccomp": True, "no_capabilities": True, "watchdog_parent": True,
            "nested_file_readable": True,
        }})

    def test_watchdog_enforces_execution_limit_after_startup(self):
        manifest, _ = fixture()
        startup_ms = 40000 if DESKTOP else 12000
        limits = SandboxLimits(**manifest["evaluator_limits"], startup_ms=startup_ms, execution_ms=500)
        sandbox = DockerSandbox(TEST_IMAGE, limits, desktop=DESKTOP)
        result = sandbox.run({"main.py": "import time\ntime.sleep(10)\n"}, b"{}\n",
                             time.monotonic() + limits.wall_ms / 1000)
        self.assertEqual(result, Execution("timeout", reason="candidate_execution_limit"))

    def test_wall_and_output_caps_kill_and_remove_fixture_containers(self):
        manifest, _ = fixture()
        sandbox = DockerSandbox(TEST_IMAGE, SandboxLimits(**manifest["evaluator_limits"]), desktop=DESKTOP)
        list_command = [*sandbox.command, "ps", "-aq", "--filter", "label=org.software-biology.e001=true"]
        before = subprocess.check_output(list_command)
        volumes = [*sandbox.command, "volume", "ls", "-q", "--filter",
                   f"label={sandbox.SOURCE_VOLUME_LABEL}"]
        volumes_before = subprocess.check_output(volumes)
        try:
            result = sandbox.run({"main.py": "import time\nwhile True: time.sleep(1)\n"}, b"{}\n",
                                 time.monotonic() + 3)
            self.assertEqual(result.status, "timeout", result)
            result = sandbox.run({"main.py": "print('x' * 100000)\n"}, b"{}\n",
                                 time.monotonic() + (40 if DESKTOP else 15))
            self.assertEqual(result.reason, "evaluation_output_limit", result)
        finally:
            self.assertEqual(subprocess.check_output(list_command), before)
            self.assertEqual(subprocess.check_output(volumes), volumes_before)

    def test_watchdog_finishes_running_container_after_docker_client_is_killed(self):
        manifest, _ = fixture()
        startup_ms = 40000 if DESKTOP else 12000
        limits = SandboxLimits(**manifest["evaluator_limits"], startup_ms=startup_ms, execution_ms=5000)
        sandbox = DockerSandbox(TEST_IMAGE, limits, desktop=DESKTOP)
        name = f"e001-watchdog-test-{uuid.uuid4().hex}"
        with tempfile.TemporaryDirectory(prefix="e001-watchdog-test-") as tmp:
            root = Path(tmp).resolve()
            root.chmod(0o755)
            source = root / "submission"
            source.mkdir()
            (source / "main.py").write_text(
                "import time\nprint('fixture-ready', flush=True)\nwhile True: time.sleep(1)\n",
                encoding="utf-8",
            )
            now = time.monotonic()
            deadline = now + limits.wall_ms / 1000
            startup_deadline = now + limits.startup_ms / 1000
            mounted = f"{name}-source" if DESKTOP else source
            try:
                if DESKTOP:
                    sandbox.stage_volume(mounted, source, startup_deadline)
                sandbox.control(*sandbox.create_args(
                    name, mounted, deadline, startup_deadline=startup_deadline, source_is_volume=DESKTOP,
                ))
                with subprocess.Popen([*sandbox.command, "start", "--attach", "--interactive", name],
                                      stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, env=sandbox.env) as client:
                    try:
                        ready_timeout = max(0, startup_deadline - time.monotonic())
                        self.assertTrue(select.select([client.stdout], [], [], ready_timeout)[0],
                                        "watchdog fixture did not start")
                        self.assertEqual(client.stdout.readline(), READY)
                        self.assertEqual(client.stdout.readline(), b"fixture-ready\n")
                        self.assertIsNone(client.poll())
                    finally:
                        if client.poll() is None:
                            client.kill()
                self.assertEqual(sandbox.control("inspect", "--format", "{{.State.Status}}",
                                                 name).stdout.strip(), "running")
                exit_deadline = time.monotonic() + limits.execution_ms / 1000 + 5
                while time.monotonic() < exit_deadline:
                    state = json.loads(sandbox.control("inspect", "--format", "{{json .State}}", name).stdout)
                    if state["Status"] == "exited":
                        self.assertEqual(state["ExitCode"], EXECUTION_TIMEOUT)
                        break
                    time.sleep(0.25)
                else:
                    self.fail("container survived its independent deadline")
            finally:
                try:
                    sandbox.control("rm", "--force", name, missing_ok=True)
                finally:
                    if DESKTOP:
                        sandbox.control("volume", "rm", mounted, missing_ok=True)

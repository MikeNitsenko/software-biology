"""Exercise the pilot adapter with fake provider responses only."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from test_e001_harness import INVENTORY, fixture
from harness import digest, read_json, validate_submissions
from openai_pilot import (ADAPTER, OpenAITransport, ProviderFailure, authorize, configuration_digest,
                          estimate, generate_batch, generate_trial)
from sandbox import SandboxLimits


def pilot():
    manifest, _ = fixture()
    config = {
        "max_input_tokens": 1200, "max_output_tokens": 1000,
        "input_rate": 2_000_000, "cached_input_rate": 1_000_000,
        "cache_write_surcharge": 500_000, "output_rate": 8_000_000,
    }
    manifest.update(phase="pilot", model="fixture-2026-12-10", agent=ADAPTER,
                    configuration_digest=configuration_digest(config))
    manifest["agent_limits"] = {
        "tokens": 2200, "cost_microusd": 11000, "wall_ms": 10000, "tool_calls": 0,
    }
    return manifest, config


def completion(model="fixture-2026-12-10", *, text=None, status="completed"):
    text = json.dumps({"files": {"main.py": INVENTORY}}) if text is None else text
    return {
        "id": "resp_test123", "model": model, "service_tier": "default", "status": status,
        "usage": {"input_tokens": 100, "output_tokens": 50,
                  "input_tokens_details": {"cached_tokens": 20, "cache_write_tokens": 10}},
        "output": [
            {"type": "reasoning"},
            {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]},
        ],
    }


class FakeProvider:
    def __init__(self, replies=(), count=100):
        self.replies = iter(replies)
        self.count = count
        self.calls = []

    def request(self, operation, body, timeout):
        self.calls.append((operation, body, timeout))
        if operation == "count":
            return {"input_tokens": self.count}
        reply = next(self.replies, completion(model=body["model"]))
        if isinstance(reply, Exception):
            raise reply
        return reply


def run_fixture(manifest, config, out, provider):
    approved = estimate(manifest, config)
    return generate_batch(
        manifest, config, out, provider,
        approved_digest=approved["trial_manifest_digest"],
        approved_maximum=approved["maximum_generation_cost_microusd"], clock=lambda: 0,
    )


class PilotAdapterTests(unittest.TestCase):
    def test_estimate_is_frozen_and_reserves_worst_case_for_every_allocation(self):
        manifest, config = pilot()
        schedule = estimate(manifest, config)
        self.assertEqual(schedule["max_tokens_per_allocation"], 2200)
        self.assertEqual(schedule["max_cost_microusd_per_allocation"], 11000)
        self.assertEqual(schedule["maximum_generation_cost_microusd"], 99000)
        with self.assertRaisesRegex(ValueError, "approved maximum"):
            authorize(schedule, digest(manifest), 98999)
        with self.assertRaisesRegex(ValueError, "approved manifest digest"):
            authorize(schedule, "different", 99000)
        changed = dict(config, output_rate=1)
        with self.assertRaisesRegex(ValueError, "frozen manifest"):
            estimate(manifest, changed)
        manifest["phase"] = "fixture"
        with self.assertRaisesRegex(ValueError, "pilot or confirmatory"):
            estimate(manifest, config)

    def test_confirmatory_collection_requires_its_own_digest_and_budget(self):
        manifest, config = pilot()
        pilot_schedule = estimate(manifest, config)
        template = manifest["tasks"][0]
        tasks = []
        for index in range(10):
            task = deepcopy(template)
            kind = ("rewrite", "feature", "state")[index % 3]
            task.update(id=f"confirmed-{index}", application=f"app-{index % 3}",
                        kind=kind, h01_rewrite=kind == "rewrite")
            tasks.append(task)
        manifest.update(phase="confirmatory", tasks=tasks)
        schedule = estimate(manifest, config)
        self.assertEqual(len(schedule["allocations"]), 90)
        self.assertEqual(schedule["maximum_generation_cost_microusd"], 990000)
        provider = FakeProvider()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            with self.assertRaisesRegex(ValueError, "approved manifest digest"):
                generate_batch(manifest, config, out, provider,
                               approved_digest=pilot_schedule["trial_manifest_digest"],
                               approved_maximum=990000)
            with self.assertRaisesRegex(ValueError, "approved maximum"):
                generate_batch(manifest, config, out, provider,
                               approved_digest=schedule["trial_manifest_digest"],
                               approved_maximum=99000)
            self.assertFalse(out.exists())
            self.assertEqual(provider.calls, [])
            self.assertTrue(run_fixture(manifest, config, out, provider))
            submissions = read_json(out / "submissions.json")
            self.assertEqual(len(submissions), 90)
            self.assertEqual({row["disposition"] for row in submissions.values()}, {"submitted"})
            self.assertEqual([call[0] for call in provider.calls], ["count", "generate"] * 90)

    def test_runs_fresh_matched_requests_and_outputs_harness_compatible_submissions(self):
        manifest, config = pilot()
        provider = FakeProvider()
        schedule = estimate(manifest, config)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            self.assertTrue(run_fixture(manifest, config, out, provider))
            submissions = read_json(out / "submissions.json")
            report = read_json(out / "generation-report.json")
            validate_submissions(submissions, schedule["allocations"],
                                 SandboxLimits(**manifest["evaluator_limits"]))
            self.assertFalse(report["halted"])
            self.assertEqual(len(submissions), 9)
            self.assertEqual(len(provider.calls), 18)
            configuration = set()
            for i, allocation in enumerate(schedule["allocations"]):
                count_method, count, _ = provider.calls[2 * i]
                method, request, _ = provider.calls[2 * i + 1]
                self.assertEqual((count_method, method), ("count", "generate"))
                self.assertEqual(count, {k: request[k] for k in ("model", "instructions", "input")})
                configuration.add(digest({key: val for key, val in request.items() if key != "input"}))
                self.assertFalse(request["store"])
                self.assertEqual(request["tools"], [])
                self.assertNotIn("previous_response_id", request)
                files = json.loads(request["input"])["files"]
                self.assertNotIn("suite_digest", request["input"])
                self.assertNotIn("allocation_id", request["input"])
                if allocation["arm"] == "A":
                    self.assertNotIn("inheritance.txt", files)
                elif allocation["arm"] == "B":
                    self.assertEqual(files["inheritance.txt"], manifest["tasks"][0]["markdown"])
                else:
                    self.assertEqual(json.loads(files["inheritance.txt"]),
                                     manifest["tasks"][0]["appgenome"])
                entry = submissions[allocation["allocation_id"]]
                self.assertEqual(entry["disposition"], "submitted")
                self.assertEqual(entry["artifact_digest"], digest(entry["files"]))
                self.assertEqual(entry["prompt_digest"], digest(request))
                self.assertEqual(entry["usage"]["inference_microusd"], 585)
                self.assertEqual(entry["usage"]["cached_input_tokens"], 20)
                self.assertEqual(report["receipts"][allocation["allocation_id"]]["cache_write_tokens"], 10)
            self.assertEqual(len(configuration), 1)
            with self.assertRaises(FileExistsError):
                run_fixture(manifest, config, out, provider)
            self.assertEqual(len(provider.calls), 18)

    def test_rejects_overlong_input_before_model_call(self):
        manifest, config = pilot()
        provider = FakeProvider(count=1201)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            self.assertTrue(run_fixture(manifest, config, out, provider))
            submissions = read_json(out / "submissions.json")
            self.assertEqual({item["disposition"] for item in submissions.values()}, {"budget_exceeded"})
            self.assertEqual([call[0] for call in provider.calls], ["count"] * 9)

    def test_timeout_after_dispatch_stops_and_keeps_unknown_usage(self):
        manifest, config = pilot()
        provider = FakeProvider([ProviderFailure("provider_deadline", timeout=True)])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            self.assertFalse(run_fixture(manifest, config, out, provider))
            submissions = read_json(out / "submissions.json")
            self.assertEqual(len(provider.calls), 2)
            self.assertEqual(len(submissions), 9)
            charged_unknown = [value for value in submissions.values() if value["disposition"] == "timeout"]
            self.assertEqual(len(charged_unknown), 1)
            self.assertIsNone(charged_unknown[0]["usage"])
            self.assertEqual(sum(item["disposition"] == "not_run" for item in submissions.values()), 8)
            self.assertTrue(read_json(out / "generation-report.json")["halted"])

    def test_request_that_misses_deadline_during_checkpoint_never_dispatches(self):
        manifest, config = pilot()
        schedule = estimate(manifest, config)
        provider = FakeProvider()
        clock = [0]
        pending = []

        def slow_checkpoint(entry):
            pending.append(entry)
            clock[0] = 11

        entry, receipt, halted = generate_trial(
            {"model": manifest["model"], "instructions": "fixture", "input": "fixture"},
            config, manifest, schedule, provider, slow_checkpoint, lambda: clock[0],
        )
        self.assertEqual([call[0] for call in provider.calls], ["count"])
        self.assertEqual(pending[0]["disposition"], "unevaluable")
        self.assertEqual(entry["disposition"], "timeout")
        self.assertEqual(entry["usage"]["inference_microusd"], 0)
        self.assertEqual(receipt["reason"], "trial_deadline_before_generation")
        self.assertFalse(halted)

    def test_invalid_bundle_and_incomplete_response_retain_charged_usage(self):
        manifest, config = pilot()
        provider = FakeProvider([
            completion(text='{"files":{"main.py":"ok","../private":"bad"}}'),
            completion(status="incomplete"),
        ])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            self.assertTrue(run_fixture(manifest, config, out, provider))
            failures = [entry for entry in read_json(out / "submissions.json").values()
                        if entry["disposition"] == "missing_candidate"]
            self.assertEqual(len(failures), 2)
            for entry in failures:
                self.assertIsNone(entry["files"])
                self.assertEqual(entry["usage"]["inference_microusd"], 585)

    def test_changed_provider_model_or_usage_overrun_halts_without_candidate(self):
        manifest, config = pilot()
        overrun = completion()
        overrun["usage"]["output_tokens"] = 2200
        for response, expected in [(completion(model="different"), "unevaluable"),
                                   (overrun, "budget_exceeded")]:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as tmp:
                provider = FakeProvider([response])
                out = Path(tmp) / "generation"
                self.assertFalse(run_fixture(manifest, config, out, provider))
                self.assertEqual(len(provider.calls), 2)
                attempted = [entry for entry in read_json(out / "submissions.json").values()
                             if entry["disposition"] != "not_run"]
                self.assertEqual(len(attempted), 1)
                self.assertEqual(attempted[0]["disposition"], expected)
                self.assertIsNone(attempted[0]["files"])
                self.assertIsNotNone(attempted[0]["usage"])

    def test_unexpected_provider_action_stops_batch_and_is_recorded(self):
        manifest, config = pilot()
        response = completion()
        response["output"].append({"type": "web_search_call", "status": "completed"})
        provider = FakeProvider([response])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "generation"
            self.assertFalse(run_fixture(manifest, config, out, provider))
            self.assertEqual(len(provider.calls), 2)
            entries = read_json(out / "submissions.json").values()
            failure, = (entry for entry in entries if entry["disposition"] == "unevaluable")
            self.assertFalse(failure["policy_compliance"])
            self.assertEqual(failure["policy_violations"], ["unexpected_provider_action"])
            self.assertEqual(failure["usage"]["inference_microusd"], 585)

    def test_http_worker_is_bounded_without_inherited_credentials_or_key_in_args(self):
        with patch("openai_pilot.subprocess.run") as worker:
            worker.return_value = subprocess.CompletedProcess([], 0, b'{"input_tokens":25}', b"")
            transport = OpenAITransport("test-key")
            self.assertEqual(transport.request("count", {"input": "test"}, 0.5), {"input_tokens": 25})
            self.assertNotIn("test-key", " ".join(worker.call_args.args[0]))
            self.assertEqual(set(worker.call_args.kwargs["env"]), {"OPENAI_API_KEY", "PATH"})
            self.assertEqual(worker.call_args.kwargs["timeout"], 0.5)

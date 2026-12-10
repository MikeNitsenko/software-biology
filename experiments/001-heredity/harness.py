"""Prepare the E001 allocation and evaluate frozen Python submissions.

The CLI has no model client. A trusted future adapter supplies metered submissions.
"""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import sys
import time

from sandbox import DockerSandbox, EngineError, SandboxLimits, validate_files

ARMS = ("A", "B", "C")
CHECK_GROUPS = {
    "new_task": "new_task_checks",
    "retained": "retained_contract_checks",
    "migration": "migration_checks",
}
MATERIAL = "inheritance.txt"
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
SHA = re.compile(r"sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]*@sha256:[0-9a-f]{64}")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")).encode("ascii")


def digest(value):
    return "sha256:" + sha256(canonical(value)).hexdigest()


def decode(value):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON field")
        return result

    def reject_constant(_):
        raise ValueError("nonfinite JSON value")

    result = json.loads(value, object_pairs_hook=unique, parse_constant=reject_constant)
    canonical(result)
    return result


def read_json(path):
    with path.open("rb") as stream:
        data = stream.read(64 * 1024 * 1024 + 1)
    require(len(data) <= 64 * 1024 * 1024, "input JSON exceeds 64 MiB")
    return decode(data)


def write_json(path, value):
    pending = path.with_suffix(".tmp")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    pending.replace(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact_fields(value, keys, label):
    require(isinstance(value, dict) and value.keys() == set(keys.split()),
            f"invalid fields for {label}")


def natural(value, label):
    require(type(value) is int and value >= 0, f"{label} must be a nonnegative integer")


def identifier(value, label):
    require(isinstance(value, str) and IDENTIFIER.fullmatch(value), f"invalid {label}")


def matches(value, pattern, label):
    require(isinstance(value, str) and pattern.fullmatch(value), f"invalid {label}")


@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    inference_microusd: int = 0
    tool_microusd: int = 0
    tool_calls: int = 0
    wall_ms: int = 0

    def __post_init__(self):
        for name, value in vars(self).items():
            natural(value, name)
        require(self.cached_input_tokens <= self.input_tokens, "cached tokens exceed input tokens")

    def charges(self):
        return {
            "tokens": self.input_tokens + self.output_tokens,
            "cost_microusd": self.inference_microusd + self.tool_microusd,
            "tool_calls": self.tool_calls,
            "wall_ms": self.wall_ms,
        }


class BudgetExceeded(RuntimeError):
    pass


class TrialMeter:
    """Serial reservations for a trusted adapter, with one terminal submission."""

    def __init__(self, limits, clock=time.monotonic):
        self.limits = dict(limits)
        self.clock = clock
        self.started = clock()
        self.usage = Usage()
        self.pending = None
        self.closed = False

    def reserve(self, *, tokens=0, cost_microusd=0, tool_calls=0):
        """Reserve worst-case charges before a call and return its time allowance."""
        require(self.pending is None and not self.closed, "trial has a pending call or is closed")
        remaining = self.limits["wall_ms"] / 1000 - (self.clock() - self.started)
        requested = {"tokens": tokens, "cost_microusd": cost_microusd, "tool_calls": tool_calls}
        used = self.usage.charges()
        for key, value in requested.items():
            natural(value, key)
        if remaining <= 0 or any(used[k] + v > self.limits[k] for k, v in requested.items()):
            raise BudgetExceeded("call does not fit the remaining trial budget")
        self.pending = requested
        return remaining

    def settle(self, actual):
        require(self.pending is not None and not self.closed, "trial has no pending call")
        for key, value in self.pending.items():
            if actual.charges()[key] > value:
                self.closed = True
                break
        self.usage = Usage(**{
            key: getattr(self.usage, key) + value for key, value in vars(actual).items()
        })
        self.pending = None
        if self.closed:
            raise BudgetExceeded("actual call exceeded its reservation")

    def submit(self):
        require(self.pending is None and not self.closed, "trial has a pending call or is closed")
        self.closed = True
        elapsed = int((self.clock() - self.started) * 1000)
        self.usage = Usage(**(vars(self.usage) | {"wall_ms": elapsed}))
        if elapsed >= self.limits["wall_ms"]:
            raise BudgetExceeded("trial deadline passed before submission")
        return self.usage


def validate_manifest(manifest):
    exact_fields(manifest, "protocol_revision phase schedule_seed replicates image model agent "
                 "configuration_digest policy_revision agent_limits evaluator_limits "
                 "evaluator_rate_microusd_per_second tasks", "manifest")
    require(manifest["phase"] in ("fixture", "pilot", "confirmatory"), "invalid phase")
    for name in ("protocol_revision", "model", "agent", "policy_revision"):
        require(isinstance(manifest[name], str) and manifest[name].strip(), f"{name} is required")
    matches(manifest["image"], IMAGE, "pinned runtime image")
    matches(manifest["configuration_digest"], SHA, "configuration digest")
    for name in ("schedule_seed", "replicates", "evaluator_rate_microusd_per_second"):
        natural(manifest[name], name)
    require(manifest["replicates"] == 3, "E001 requires three replicates per task and arm")
    limits = manifest["agent_limits"]
    exact_fields(limits, "tokens cost_microusd tool_calls wall_ms", "agent limits")
    for name, value in limits.items():
        natural(value, name)
    require(limits["tokens"] and limits["wall_ms"], "token and wall limits must be positive")
    evaluator_limits = SandboxLimits(**manifest["evaluator_limits"])
    require(isinstance(manifest["tasks"], list) and manifest["tasks"], "manifest requires tasks")
    task_ids, apps = set(), set()
    for task in manifest["tasks"]:
        exact_fields(task, "id application kind source_revision files initial_state markdown appgenome "
                     "suite_digest h01_rewrite migration_required", "task")
        identifier(task["id"], "task ID")
        identifier(task["application"], "application ID")
        require(task["id"] not in task_ids, "duplicate task ID")
        task_ids.add(task["id"])
        apps.add(task["application"])
        matches(task["source_revision"], re.compile(r"[0-9a-f]{40}|sha256:[0-9a-f]{64}"),
                "source revision")
        matches(task["suite_digest"], SHA, "suite digest")
        require(type(task["h01_rewrite"]) is bool and type(task["migration_required"]) is bool,
                "task classifications must be boolean")
        require(task["kind"] in ("rewrite", "feature", "state"), "invalid task kind")
        require(not task["h01_rewrite"] or task["kind"] == "rewrite",
                "H01 eligibility requires a rewrite")
        require(task["kind"] != "state" or task["migration_required"],
                "state tasks require migration checks")
        require(isinstance(task["markdown"], str) and task["markdown"].strip(),
                "arm B requires a conventional contract")
        require(isinstance(task["appgenome"], dict) and task["appgenome"],
                "arm C requires a structured contract")
        for arm in ARMS:
            validate_files(stage_files(task, arm), evaluator_limits.bundle_bytes)
        require(MATERIAL not in task["files"] and "initial-state.json" not in task["files"],
                "common source uses a reserved file name")
    if manifest["phase"] == "confirmatory":
        require(len(task_ids) >= 10 and len(apps) == 3,
                "confirmatory manifests require at least ten tasks over three applications")
        require(any(t["h01_rewrite"] for t in manifest["tasks"])
                and {t["kind"] for t in manifest["tasks"]} == {"rewrite", "feature", "state"},
                "confirmatory manifests need eligible rewrites, features and state tasks")
    return evaluator_limits


def stage_files(task, arm):
    files = dict(task["files"])
    files["initial-state.json"] = canonical(task["initial_state"]).decode("ascii") + "\n"
    if arm == "B":
        files[MATERIAL] = task["markdown"]
    if arm == "C":
        files[MATERIAL] = json.dumps(task["appgenome"], sort_keys=True, indent=2,
                                     allow_nan=False) + "\n"
    return files


def plan(manifest):
    validate_manifest(manifest)
    manifest_digest = digest(manifest)
    rng = random.Random(manifest["schedule_seed"])
    tasks = sorted(manifest["tasks"], key=lambda task: task["id"])
    blocks = [(task, trial) for task in tasks for trial in range(1, manifest["replicates"] + 1)]
    rng.shuffle(blocks)
    allocations = []
    for task, trial in blocks:
        arms = list(ARMS)
        rng.shuffle(arms)
        for arm in arms:
            allocation_id = f"{task['id']}.{trial}.{arm}"
            allocations.append({
                "allocation_id": allocation_id,
                "trial_manifest_digest": manifest_digest,
                "protocol_revision": manifest["protocol_revision"],
                "phase": manifest["phase"], "application_id": task["application"],
                "task_id": task["id"], "h01_rewrite": task["h01_rewrite"],
                "trial": trial, "arm": arm, "run_order": len(allocations) + 1,
                "seed": rng.getrandbits(53),
                "source_revision": task["source_revision"],
                "initial_state_digest": digest(task["initial_state"]),
                "environment_digest": digest(manifest["image"]),
                "evaluator_digest": task["suite_digest"],
                "model_version": manifest["model"], "agent_version": manifest["agent"],
                "policy_revision": manifest["policy_revision"],
                "configuration_digest": manifest["configuration_digest"],
                "budget_id": digest([manifest["agent_limits"], manifest["evaluator_limits"]]),
                "arm_material_digest": digest(stage_files(task, arm)),
            })
    return {"trial_manifest_digest": manifest_digest, "allocations": allocations}


def prepare(manifest, allocation_id, target):
    allocation = next((item for item in plan(manifest)["allocations"]
                       if item["allocation_id"] == allocation_id), None)
    require(allocation is not None, "unknown allocation")
    task = next(task for task in manifest["tasks"] if task["id"] == allocation["task_id"])
    files = stage_files(task, allocation["arm"])
    target.mkdir(mode=0o700)
    for name, contents in files.items():
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
    return allocation


def validate_suites(manifest, suites):
    require(isinstance(suites, dict) and suites.keys() == {t["id"] for t in manifest["tasks"]},
            "one evaluator suite per frozen task is required")
    for task in manifest["tasks"]:
        suite = suites[task["id"]]
        require(digest(suite) == task["suite_digest"], "evaluator suite does not match its pinned digest")
        require(isinstance(suite, list) and suite, "empty evaluator suite")
        groups, ids = set(), set()
        for check in suite:
            exact_fields(check, "id group critical input expected follow_up", "evaluator check")
            identifier(check["id"], "check ID")
            require(check["id"] not in ids, "duplicate check ID")
            ids.add(check["id"])
            require(check["group"] in CHECK_GROUPS and type(check["critical"]) is bool,
                    "invalid check classification")
            groups.add(check["group"])
            require(isinstance(check["expected"], dict) and "observations" in check["expected"],
                    "every check must expect observations")
            if check["group"] == "migration":
                require("state" in check["expected"], "migration check must verify resulting state")
                follow_up = check["follow_up"]
                exact_fields(follow_up, "input expected", "migration follow-up")
                require(isinstance(follow_up["expected"], dict)
                        and "observations" in follow_up["expected"],
                        "migration follow-up requires expected observations")
            else:
                require(check["follow_up"] is None, "follow-up is reserved for migration checks")
        required = {"new_task", "retained"}
        if task["migration_required"]:
            required.add("migration")
        require(groups == required, "suite applicability does not match the frozen task")


def validate_submissions(submissions, allocations, limits):
    require(isinstance(submissions, dict)
            and submissions.keys() <= {row["allocation_id"] for row in allocations},
            "submission references an unknown allocation")
    for entry in submissions.values():
        exact_fields(entry, "disposition files artifact_digest usage prompt_digest policy_compliance "
                     "policy_violations", "submission")
        require(entry["disposition"] in ("submitted", "timeout", "missing_candidate",
                                         "budget_exceeded", "not_run", "unevaluable"),
                "invalid submission disposition")
        require(isinstance(entry["policy_violations"], list)
                and all(isinstance(x, str) and x for x in entry["policy_violations"]),
                "invalid policy evidence")
        require(entry["policy_compliance"] is None or type(entry["policy_compliance"]) is bool,
                "invalid policy compliance verdict")
        if entry["prompt_digest"] is not None:
            matches(entry["prompt_digest"], SHA, "prompt digest")
        if entry["disposition"] == "submitted":
            validate_files(entry["files"], limits.bundle_bytes)
            require(entry["artifact_digest"] == digest(entry["files"]),
                    "submission does not match its pinned artifact digest")
            require(entry["usage"] is not None and entry["prompt_digest"] is not None,
                    "submitted candidates require metering and prompt evidence")
        else:
            require(entry["files"] is None and entry["artifact_digest"] is None,
                    "a terminal non-submission cannot contain a candidate")
        if entry["usage"] is not None:
            exact_fields(entry["usage"], " ".join(vars(Usage())), "metered usage")
            Usage(**entry["usage"])


def observe(sandbox, files, state, case, deadline):
    payload = canonical({"initial_state": state, "input": case["input"]}) + b"\n"
    result = sandbox.run(files, payload, deadline)
    status, reason, observed = result.status, result.reason, None
    if status == "output":
        try:
            observed = decode(result.stdout)
            status = "pass" if canonical(observed) == canonical(case["expected"]) else "fail"
            if status == "fail":
                reason = "response_mismatch"
        except (ValueError, RecursionError):
            status, reason = "fail", "invalid_candidate_response"
    return observed, {"status": status, "reason": reason,
                      "observation_digest": digest(observed) if observed is not None else None}


def check_candidate(sandbox, files, state, check, deadline):
    observed, first = observe(sandbox, files, state, check, deadline)
    outcome = {"id": check["id"], **first}
    if check["follow_up"] is not None and isinstance(observed, dict) and "state" in observed:
        try:
            _, follow_up = observe(sandbox, files, observed["state"], check["follow_up"], deadline)
        except EngineError as exc:
            follow_up = {"status": "unevaluable", "reason": exc.reason,
                         "observation_digest": None}
        outcome["follow_up"] = follow_up
        if outcome["status"] == "pass":
            outcome.update(status=follow_up["status"], reason=follow_up["reason"])
    return outcome


def new_record(allocation):
    return {
        **allocation, "kind": "e001_trial_record", "disposition": "not_run", "accepted": False,
        "candidate_submissions": 0, "artifact_digest": None, "evaluation_receipt_digest": None,
        "policy_compliance": None, "policy_violations": [], "critical_invariant_violations": [],
        "failure_reason": None, "prompt_digest": None, "input_tokens": None,
        "cached_input_tokens": None, "output_tokens": None, "inference_cost_usd": None,
        "tool_cost_usd": None, "billable_cost_usd": None, "evaluation_cost_usd": None,
        "tool_calls": None, "wall_seconds": None, "evaluation_wall_ms": None,
        **{key: [] for key in CHECK_GROUPS.values()},
    }


def apply_submission(record, entry, limits):
    if entry is None:
        record.update(disposition="missing_candidate", failure_reason="no_submission_record")
        return False
    violations = entry["policy_violations"]
    compliance = False if violations else entry["policy_compliance"]
    record.update(disposition=entry["disposition"], policy_violations=violations,
                  policy_compliance=compliance, prompt_digest=entry["prompt_digest"])
    usage = entry["usage"]
    if usage is not None:
        charges = Usage(**usage).charges()
        record.update(
            input_tokens=usage["input_tokens"], cached_input_tokens=usage["cached_input_tokens"],
            output_tokens=usage["output_tokens"], inference_cost_usd=usage["inference_microusd"] / 1e6,
            tool_cost_usd=usage["tool_microusd"] / 1e6, billable_cost_usd=charges["cost_microusd"] / 1e6,
            tool_calls=usage["tool_calls"], wall_seconds=usage["wall_ms"] / 1000,
        )
    if entry["files"] is not None:
        record.update(candidate_submissions=1, artifact_digest=entry["artifact_digest"])
    if compliance is False:
        record.update(disposition="policy_failure", failure_reason="external_policy_violation")
    elif usage is not None and (any(charges[key] > limit for key, limit in limits.items())
                               or (entry["disposition"] == "submitted"
                                   and charges["wall_ms"] == limits["wall_ms"])):
        record.update(disposition="budget_exceeded", failure_reason="metered_usage_exceeds_budget")
    elif entry["disposition"] != "submitted":
        record["failure_reason"] = entry["disposition"]
    elif compliance is None:
        record.update(disposition="unevaluable", failure_reason="missing_policy_evidence")
    return record["disposition"] == "submitted"


def evaluate_trial(record, files, state, suite, sandbox, limits, rate):
    start = time.monotonic()
    deadline = start + limits.wall_ms / 1000
    interrupted = False
    for check in suite:
        if interrupted or time.monotonic() >= deadline:
            outcome = {"id": check["id"], "status": "unevaluable",
                       "reason": "evaluation_not_attempted", "observation_digest": None}
        else:
            try:
                outcome = check_candidate(sandbox, files, state, check, deadline)
            except EngineError as exc:
                interrupted = True
                outcome = {"id": check["id"], "status": "unevaluable",
                           "reason": exc.reason, "observation_digest": None}
        record[CHECK_GROUPS[check["group"]]].append(outcome)
        follow_up = outcome.get("follow_up", {})
        interrupted = interrupted or follow_up.get("reason") in ("runner_interruption", "runner_startup_timeout")
        if check["critical"] and outcome["reason"] == "response_mismatch":
            record["critical_invariant_violations"].append(check["id"])
    elapsed = int((time.monotonic() - start) * 1000)
    record.update(evaluation_wall_ms=elapsed, evaluation_cost_usd=(elapsed * rate + 999) // 1000 / 1e6)
    statuses = {item["status"] for key in CHECK_GROUPS.values() for item in record[key]}
    if interrupted:
        disposition = "unevaluable"
    elif "timeout" in statuses:
        disposition = "timeout"
    elif "unevaluable" in statuses:
        disposition = "unevaluable"
    elif "fail" in statuses:
        disposition = "rejected"
    else:
        disposition = "accepted"
    record.update(disposition=disposition, accepted=disposition == "accepted",
                  failure_reason=None if disposition == "accepted" else disposition)
    receipt = {key: record[key] for key in (
        "allocation_id", "artifact_digest", "evaluator_digest", "disposition",
        "new_task_checks", "retained_contract_checks", "migration_checks",
    )}
    record["evaluation_receipt_digest"] = digest(receipt)
    return interrupted


def evaluate(manifest, suites, submissions, output, approved_digest, *, docker_desktop=False):
    """Evaluate the batch once and persist one record for every planned allocation."""
    frozen = plan(manifest)
    require(approved_digest == frozen["trial_manifest_digest"], "approved manifest digest mismatch")
    validate_suites(manifest, suites)
    limits = SandboxLimits(**manifest["evaluator_limits"])
    allocations = frozen["allocations"]
    validate_submissions(submissions, allocations, limits)
    records = [new_record(row) for row in allocations]
    output.mkdir(mode=0o700)
    pending = set()
    for record in records:
        key = record["allocation_id"]
        if apply_submission(record, submissions.get(key), manifest["agent_limits"]):
            pending.add(key)
            record.update(disposition="not_run", failure_reason="evaluation_pending")
        write_json(output / (key + ".json"), record)

    tasks = {task["id"]: task for task in manifest["tasks"]}
    sandbox = None
    stopped = False
    for record in records:
        if record["allocation_id"] not in pending:
            continue
        if stopped:
            record.update(disposition="unevaluable", failure_reason="runner_stopped")
        else:
            if sandbox is None:
                try:
                    sandbox = DockerSandbox(manifest["image"], limits, desktop=docker_desktop)
                except EngineError:
                    stopped = True
                    record.update(disposition="unevaluable", failure_reason="runner_preflight_failed")
            if not stopped:
                task_id = record["task_id"]
                stopped = evaluate_trial(
                    record, submissions[record["allocation_id"]]["files"], tasks[task_id]["initial_state"],
                    suites[task_id], sandbox, limits, manifest["evaluator_rate_microusd_per_second"],
                )
        write_json(output / (record["allocation_id"] + ".json"), record)
    if stopped:
        raise EngineError("evaluation stopped after runner failure; records were retained")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "prepare", "evaluate"):
        sub = commands.add_parser(command)
        sub.add_argument("manifest", type=Path)
        if command == "prepare":
            sub.add_argument("allocation_id")
            sub.add_argument("output", type=Path)
        if command == "evaluate":
            sub.add_argument("--suites", type=Path, required=True)
            sub.add_argument("--submissions", type=Path, required=True)
            sub.add_argument("--output", type=Path, required=True)
            sub.add_argument("--approved-manifest-digest", required=True)
            sub.add_argument("--docker-desktop", action="store_true",
                             help="use the local macOS Docker Desktop Unix socket")
    args = parser.parse_args()
    try:
        manifest = read_json(args.manifest)
        if args.command == "plan":
            print(json.dumps(plan(manifest), indent=2))
        elif args.command == "prepare":
            prepare(manifest, args.allocation_id, args.output)
        else:
            evaluate(manifest, read_json(args.suites), read_json(args.submissions), args.output,
                     args.approved_manifest_digest, docker_desktop=args.docker_desktop)
    except (ValueError, TypeError, OSError, EngineError) as exc:
        parser.exit(1, f"E001: {exc}\n")


if __name__ == "__main__":
    main()

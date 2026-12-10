"""Metered, single-turn OpenAI generation for the E001 pilot coordinator."""

import argparse
from dataclasses import replace
from http.client import HTTPSConnection
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from harness import (BudgetExceeded, TrialMeter, Usage, canonical, decode, digest,
                     exact_fields, natural, plan, read_json, require, stage_files, write_json)
from sandbox import validate_files

ADAPTER = "e001-openai-single-turn-v1"
INSTRUCTIONS = (
    "Apply the common task instructions in the supplied repository files. "
    "Return exactly one JSON object with a single key files. Its value must be a "
    "map of the complete candidate's relative UTF-8 file paths to file contents. "
    "Include main.py. Preserve applicable existing obligations. "
    "The common files are the source, task, public tests and initial state. "
    "If inheritance.txt is present, use it as an additional contract for the same task."
)
REQUEST_POLICY = {
    "store": False, "background": False, "truncation": "disabled",
    "service_tier": "default", "tools": [],
}
PROVIDER_PATHS = {"count": "/v1/responses/input_tokens", "generate": "/v1/responses"}
MILLION = 1_000_000
RESPONSE_BYTES = 2 * 1024 * 1024


class ProviderFailure(RuntimeError):
    """A request ended without a usable provider response."""

    def __init__(self, reason, *, timeout=False):
        super().__init__(reason)
        self.reason = reason
        self.timeout = timeout


def rate_cost(config, input_tokens, output_tokens, *, cached=0, cache_writes=0):
    price = (
        (input_tokens - cached) * config["input_rate"]
        + cached * config["cached_input_rate"]
        + cache_writes * config["cache_write_surcharge"]
        + output_tokens * config["output_rate"]
    )
    return (price + MILLION - 1) // MILLION


def configuration_digest(config):
    exact_fields(config, "max_input_tokens max_output_tokens input_rate cached_input_rate "
                 "cache_write_surcharge output_rate", "OpenAI configuration")
    for name, value in config.items():
        natural(value, name)
    require(config["max_input_tokens"] > 0 and config["max_output_tokens"] >= 16,
            "input must be positive and max_output_tokens must be at least 16")
    require(config["cached_input_rate"] <= config["input_rate"]
            and config["input_rate"] > 0 and config["output_rate"] > 0,
            "expected positive standard rates and a non-increasing cache read rate")
    return digest({"adapter": ADAPTER, "instructions": INSTRUCTIONS,
                   "request_policy": REQUEST_POLICY, "config": config})


def estimate(manifest, config):
    frozen = plan(manifest)
    require(manifest["phase"] in ("pilot", "confirmatory"),
            "generation requires a pilot or confirmatory manifest")
    require(manifest["agent"] == ADAPTER, "manifest selects a different adapter")
    require(manifest["configuration_digest"] == configuration_digest(config),
            "adapter settings or rate card do not match the frozen manifest")
    inputs, outputs = config["max_input_tokens"], config["max_output_tokens"]
    tokens = inputs + outputs
    cost = rate_cost(config, inputs, outputs, cache_writes=inputs)
    limits = manifest["agent_limits"]
    require(tokens <= limits["tokens"] and cost <= limits["cost_microusd"],
            "adapter's worst-case request does not fit the per-trial budget")
    return {
        **frozen,
        "max_tokens_per_allocation": tokens,
        "max_cost_microusd_per_allocation": cost,
        "maximum_generation_cost_microusd": cost * len(frozen["allocations"]),
    }


def common_request(files, model):
    return {
        "model": model, "instructions": INSTRUCTIONS,
        "input": canonical({"files": files}).decode("ascii"),
    }


class OpenAITransport:
    """Run a bounded HTTP request in a trusted worker with no candidate execution."""

    def __init__(self, api_key):
        require(bool(api_key), "OPENAI_API_KEY is required for an authorized live pilot")
        self.api_key = api_key

    def request(self, operation, body, timeout):
        try:
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "_request", operation],
                input=canonical(body), capture_output=True, timeout=timeout,
                env={"OPENAI_API_KEY": self.api_key, "PATH": os.defpath},
            )
        except subprocess.TimeoutExpired as exc:
            raise ProviderFailure("provider_deadline", timeout=True) from exc
        except OSError as exc:
            raise ProviderFailure("provider_worker_unavailable") from exc
        if result.returncode:
            raise ProviderFailure("provider_transport_or_http_error")
        try:
            return decode(result.stdout)
        except (ValueError, RecursionError) as exc:
            raise ProviderFailure("invalid_provider_response") from exc


def request_worker(operation):
    path = PROVIDER_PATHS[operation]
    data = sys.stdin.buffer.read(RESPONSE_BYTES + 1)
    if len(data) > RESPONSE_BYTES:
        return 1
    connection = HTTPSConnection("api.openai.com", timeout=60)
    try:
        connection.request("POST", path, body=data, headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
            "Content-Type": "application/json",
        })
        response = connection.getresponse()
        if response.status != 200:
            return 1
        result = response.read(RESPONSE_BYTES + 1)
        if len(result) > RESPONSE_BYTES:
            return 1
        sys.stdout.buffer.write(result)
        return 0
    except (OSError, ValueError, KeyError):
        return 1
    finally:
        connection.close()


def response_usage(response, config):
    reported = response["usage"]
    inputs, outputs = reported["input_tokens"], reported["output_tokens"]
    details = reported["input_tokens_details"]
    cached, writes = details["cached_tokens"], details.get("cache_write_tokens", 0)
    for name, value in (("input", inputs), ("output", outputs), ("cached", cached), ("cache write", writes)):
        natural(value, name)
    require(cached <= inputs and writes <= inputs, "invalid provider cache accounting")
    usage = Usage(input_tokens=inputs, cached_input_tokens=cached, output_tokens=outputs,
                  inference_microusd=rate_cost(config, inputs, outputs, cached=cached, cache_writes=writes))
    return usage, writes


def response_files(response, file_limit):
    items = response["output"]
    require(isinstance(items, list), "invalid provider output")
    pieces = []
    for item in items:
        if item["type"] == "reasoning":
            continue
        require(item["type"] == "message" and item["role"] == "assistant",
                "unexpected provider output item")
        for content in item["content"]:
            require(content["type"] == "output_text", "provider produced no usable text")
            pieces.append(content["text"])
    bundle = decode("".join(pieces))
    exact_fields(bundle, "files", "generated bundle")
    validate_files(bundle["files"], file_limit)
    return bundle["files"]


def terminal(disposition, prompt=None, usage=None, files=None, policy=None, violations=()):
    return {
        "disposition": disposition, "files": files, "artifact_digest": digest(files) if files is not None else None,
        "usage": vars(usage) if usage is not None else None, "prompt_digest": prompt,
        "policy_compliance": policy, "policy_violations": list(violations),
    }


def generate_trial(request, config, manifest, schedule, transport, mark_submitting, clock):
    meter = TrialMeter(manifest["agent_limits"], clock=clock)
    deadline = meter.started + manifest["agent_limits"]["wall_ms"] / 1000

    def wall(usage):
        return replace(usage, wall_ms=max(0, int((clock() - meter.started) * 1000)))

    prompt = digest(request | REQUEST_POLICY | {"max_output_tokens": config["max_output_tokens"]})
    receipt = {"reason": None, "provider_response_id": None, "cache_write_tokens": None,
               "provider_input_count": None}
    try:
        allowance = meter.reserve()
        counted = transport.request("count", request, allowance)["input_tokens"]
        natural(counted, "provider input count")
        meter.settle(Usage())
    except ProviderFailure as exc:
        receipt["reason"] = exc.reason
        return terminal("timeout" if exc.timeout else "unevaluable", prompt), receipt, True
    except (KeyError, TypeError, ValueError):
        receipt["reason"] = "invalid_provider_input_count"
        return terminal("unevaluable", prompt), receipt, True
    except BudgetExceeded:
        receipt["reason"] = "trial_deadline_before_count"
        return terminal("timeout", prompt, wall(Usage())), receipt, False
    receipt["provider_input_count"] = counted
    if counted > config["max_input_tokens"]:
        receipt["reason"] = "input_cap"
        return terminal("budget_exceeded", prompt, wall(meter.usage)), receipt, False
    try:
        meter.reserve(tokens=schedule["max_tokens_per_allocation"],
                      cost_microusd=schedule["max_cost_microusd_per_allocation"])
    except BudgetExceeded:
        receipt["reason"] = "trial_deadline_before_generation"
        return terminal("timeout", prompt, wall(meter.usage)), receipt, False

    # A crash after dispatch must not be mistaken for a zero-cost, unstarted trial.
    mark_submitting(terminal("unevaluable", prompt))
    allowance = deadline - clock()
    if allowance <= 0:
        receipt["reason"] = "trial_deadline_before_generation"
        return terminal("timeout", prompt, wall(meter.usage)), receipt, False
    try:
        response = transport.request("generate", request | REQUEST_POLICY | {
            "max_output_tokens": config["max_output_tokens"],
        }, allowance)
        usage, writes = response_usage(response, config)
    except ProviderFailure as exc:
        receipt["reason"] = exc.reason
        return terminal("timeout" if exc.timeout else "unevaluable", prompt), receipt, True
    except (KeyError, TypeError, ValueError):
        receipt["reason"] = "missing_or_invalid_provider_usage"
        return terminal("unevaluable", prompt), receipt, True
    response_id = response.get("id")
    if isinstance(response_id, str) and re.fullmatch(r"resp_[a-zA-Z0-9]{1,120}", response_id):
        receipt["provider_response_id"] = response_id
    receipt["cache_write_tokens"] = writes
    try:
        meter.settle(usage)
    except BudgetExceeded:
        receipt["reason"] = "provider_exceeded_reservation"
        return terminal("budget_exceeded", prompt, wall(meter.usage)), receipt, True
    if usage.input_tokens > config["max_input_tokens"] or usage.output_tokens > config["max_output_tokens"]:
        receipt["reason"] = "provider_exceeded_token_cap"
        return terminal("budget_exceeded", prompt, wall(meter.usage)), receipt, True
    if (response.get("model") != manifest["model"]
            or response.get("service_tier") not in (None, "default")):
        receipt["reason"] = "provider_model_or_service_tier_mismatch"
        return terminal("unevaluable", prompt, wall(meter.usage), policy=False,
                        violations=(receipt["reason"],)), receipt, True
    items = response.get("output")
    if isinstance(items, list) and any(isinstance(item, dict) and item.get("type") not in
                                       ("message", "reasoning") for item in items):
        receipt["reason"] = "unexpected_provider_action"
        return terminal("unevaluable", prompt, wall(meter.usage), policy=False,
                        violations=(receipt["reason"],)), receipt, True
    files = None
    if response.get("status") != "completed":
        receipt["reason"] = "generation_incomplete"
    else:
        try:
            files = response_files(response, manifest["evaluator_limits"]["bundle_bytes"])
        except (KeyError, TypeError, ValueError, RecursionError):
            receipt["reason"] = "invalid_candidate_bundle"
    try:
        usage = meter.submit()
    except BudgetExceeded:
        receipt["reason"] = "trial_deadline_after_generation"
        return terminal("timeout", prompt, meter.usage), receipt, False
    disposition = "submitted" if files is not None else "missing_candidate"
    return terminal(disposition, prompt, usage, files, True), receipt, False


def authorize(schedule, approved_digest, approved_maximum):
    require(schedule["trial_manifest_digest"] == approved_digest,
            "approved manifest digest mismatch")
    natural(approved_maximum, "approved maximum generation cost")
    require(schedule["maximum_generation_cost_microusd"] <= approved_maximum,
            "scheduled generation exceeds the approved maximum")


def generate_batch(manifest, config, output, transport, *, approved_digest, approved_maximum,
                   clock=time.monotonic):
    schedule = estimate(manifest, config)
    authorize(schedule, approved_digest, approved_maximum)
    output.mkdir(mode=0o700)
    tasks = {task["id"]: task for task in manifest["tasks"]}
    submissions = {row["allocation_id"]: terminal("not_run") for row in schedule["allocations"]}
    receipts = {}
    submissions_path = output / "submissions.json"
    write_json(submissions_path, submissions)

    def save(allocation_id, entry):
        submissions[allocation_id] = entry
        write_json(submissions_path, submissions)

    halted = False
    for row in schedule["allocations"]:
        key = row["allocation_id"]
        request = common_request(stage_files(tasks[row["task_id"]], row["arm"]), row["model_version"])
        entry, receipt, halted = generate_trial(
            request, config, manifest, schedule, transport, lambda pending: save(key, pending), clock,
        )
        save(key, entry)
        receipts[key] = receipt
        write_json(output / "generation-report.json", {
            "trial_manifest_digest": schedule["trial_manifest_digest"],
            "maximum_generation_cost_microusd": schedule["maximum_generation_cost_microusd"],
            "halted": halted, "receipts": receipts,
        })
        if halted:
            return False
    return True


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "_request" and sys.argv[2] in PROVIDER_PATHS:
        return request_worker(sys.argv[2])
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("configuration-digest").add_argument("config", type=Path)
    for command in ("estimate", "generate"):
        sub = commands.add_parser(command)
        sub.add_argument("manifest", type=Path)
        sub.add_argument("config", type=Path)
        if command == "generate":
            sub.add_argument("--output", type=Path, required=True)
            sub.add_argument("--approved-manifest-digest", required=True)
            sub.add_argument("--approved-maximum-microusd", required=True, type=int)
    args = parser.parse_args()
    try:
        config = read_json(args.config)
        if args.command == "configuration-digest":
            print(configuration_digest(config))
            return 0
        manifest = read_json(args.manifest)
        schedule = estimate(manifest, config)
        if args.command == "estimate":
            print(canonical(schedule).decode("ascii"))
            return 0
        authorize(schedule, args.approved_manifest_digest, args.approved_maximum_microusd)
        transport = OpenAITransport(os.environ.get("OPENAI_API_KEY"))
        completed = generate_batch(
            manifest, config, args.output, transport,
            approved_digest=args.approved_manifest_digest,
            approved_maximum=args.approved_maximum_microusd,
        )
        if not completed:
            parser.exit(1, "E001 generation halted. Review the private records before authorizing any recovery.\n")
        return 0
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(1, f"E001: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())

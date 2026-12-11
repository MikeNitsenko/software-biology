# E001 isolated evaluation harness

This harness prepares allocations and evaluates final Python submissions under the [E001 protocol](PROTOCOL.md). It implements the fixture and evaluation boundary for [#4](https://github.com/MikeNitsenko/software-biology/issues/4). The hand-written inventory controls in [the CI tests](../../tests/test_e001_harness.py) are public fixtures. Reserve separate tasks and private evaluator material for an authorized pilot or confirmatory collection.

## Inputs and allocation

The CLI uses Python 3.12 and standard-library dependencies. ./harness.py in the examples below refers to this directory.

    python harness.py plan experiment.json
    python harness.py prepare experiment.json <allocation-id> <new-workspace>

Keep the complete manifest on the trusted coordinator. Hand the adapter only the prepared workspace and its allocation metadata. The metadata records hashes rather than private evaluator content. Each workspace starts from the same pinned task files and state. Arm A receives the common materials, B receives the Markdown contract in inheritance.txt, and C receives AppGenome JSON at that same location. Review the two documents against a common fact inventory before freezing. The harness checks their presence and representation.

The manifest contains:

| Field | Meaning |
|---|---|
| protocol_revision, phase, schedule_seed, replicates | Frozen protocol revision, fixture/pilot/confirmatory phase, scheduling seed and three replicates. |
| image, model, agent, configuration_digest, policy_revision | Common digest-pinned Linux Python image and pinned adapter and policy identifiers. |
| agent_limits | Shared tokens, cost_microusd, tool_calls and wall_ms caps. |
| evaluator_limits | Shared wall_ms for an entire trial's evaluation, optional startup_ms and execution_ms for each fresh container, and per-process-set memory_mib, cpu_millis, pids, scratch_mib, output_bytes and bundle_bytes. |
| evaluator_rate_microusd_per_second | Approved operating rate for evaluator wall time. Keep authoring, maintenance and pilot costs in the separate protocol ledger. |
| tasks | Each task supplies id, application, kind (rewrite, feature or state), source_revision, files, initial_state, markdown, appgenome, suite_digest, h01_rewrite and migration_required. Put common task instructions and public tests among files. |

Use the inventory fixture factory in [the tests](../../tests/test_e001_harness.py) as a concrete manifest and suite example. Canonical JSON consists of sorted keys, ASCII escaping and compact separators. harness.digest returns its SHA-256, prefixed with sha256:. plan prints the manifest digest and the randomized task/replicate blocks with A/B/C within each block. Pin the schedule plus the approved budgets and rates before collection. Confirmatory planning requires at least ten tasks, three applications and three replicates per arm. The operator freezes pilot and confirmatory manifests separately and checks that they use disjoint tasks.

## Submissions and independent evaluator

A trusted generation adapter can use TrialMeter to reserve worst-case charges **before** each call and settle actual use. Give the downstream call the returned time allowance and a provider-side output cap. Count cached input as part of total input. Use a fresh session per allocation and close it on the single final submission. The adapter owns every generation call, external policy evidence and enforcement of provider-side limits. The [pilot adapter](ADAPTER.md) uses a single OpenAI Responses request and exports the submission format below.

With the private evaluator files outside the agent workspace, run:

    python harness.py evaluate experiment.json --suites evaluator.json \
      --submissions submissions.json --output <new-private-records-directory> \
      --approved-manifest-digest <digest-from-the-approved-plan>

The digest checks the frozen input. The operator is responsible for the separate human authorization required by the protocol. The suite JSON is keyed by task ID. Each check has id, group (new_task, retained or migration), critical, input, expected and follow_up. Expected JSON always has observations. A migration also has an exact expected state and a follow-up object with input and expected. Set follow_up to null for other checks. Give each check a fresh copy of the initial state. A migration follow-up runs in a **new** container with only the emitted checkpoint as state. Use unique synthetic cases and keep expected outputs independent of candidate code.

The submission JSON is keyed by allocation ID and contains at most one terminal entry per allocation. An entry has disposition (submitted, timeout, missing_candidate, budget_exceeded, not_run or unevaluable), files (a relative UTF-8 file map with main.py for a submitted candidate, otherwise null), artifact_digest (the frozen file map digest for a submitted candidate, otherwise null), usage (the TrialMeter counters, or null if unavailable on a non-submission), prompt_digest, policy_compliance (true, false or null) and policy_violations (a list). The trusted adapter supplies policy evidence. Missing policy evidence cannot produce acceptance.

The container calls main.py with one JSON line on standard input containing initial_state and input. It must return one JSON object on standard output. That object contains observations and, for migrations, the exported state that the next process will consume. The evaluator compares exact canonical JSON outside the container. Candidate code sees its current input but receives no suite file, expected output, verdict, other case, or receipt. This interface supports explicit JSON checkpoints for Python synthetic tasks.

Evaluation checks the suite and submitted artifact hashes, budget and authorization digest before launch. It records checks in all applicable groups until the common evaluator deadline or an infrastructure stop. Each allocation gets one JSON record, including missing, failed or unevaluable submissions. The output directory must be new. Records are initialized before execution starts and updated atomically, so an interruption preserves the allocated denominator and available usage. The implementation performs one evaluation attempt and stops the batch on runner failures. Retain the frozen inputs and record files together for provenance.

Set `startup_ms` and `execution_ms` together. Their sum must fit within `wall_ms`. Startup covers staging, Docker launch and the watchdog's isolation checks. The unprivileged watchdog emits a readiness prefix before starting candidate code and enforces `execution_ms` from that point. The coordinator consumes the prefix before reading the candidate's response. A startup deadline marks the check `runner_startup_timeout`, makes the trial unevaluable and stops the batch. A candidate execution deadline marks the check `candidate_execution_limit`. The whole-trial wall limit remains in force and the evaluator records elapsed time, including setup and cleanup, for costing. Choose the whole-trial allowance for the full sequence of checks. Existing manifests with neither optional field use the whole-trial deadline alone.

## Runner requirements

The default evaluator uses a local Docker Engine on Linux. On macOS, pass `--docker-desktop` to `evaluate` to select the local Docker Desktop Unix socket. Preload the manifest's pinned image for the runner architecture. Both modes require a Linux engine with memory, swap, CPU and PID limits. Each container explicitly requests the built-in seccomp profile. This allows a Docker Desktop daemon with an unconfined default to run E001 with seccomp enabled for each invocation.

On Docker Desktop the runner copies the staged candidate files into a fresh Docker-managed volume through a loader container that stays stopped. The candidate receives a read-only mount of that volume. The runner removes the loader before starting the candidate and removes the candidate container and volume after the check. Linux uses a read-only bind mount. Staging counts against the startup and whole-trial deadlines in both modes.

The harness disables image pulls and runs the candidate as an unprivileged UID with no capabilities, external networking, host environment or Docker socket. The root and code mounts are read-only. Temporary storage and combined output are bounded. A trusted, non-dumpable PID 1 checks seccomp and privilege settings before launching the candidate. Its independent timer exits at the deadline even if the Docker client is gone. The Linux kernel then terminates the processes left in the namespace. Resource limits apply to the watchdog and candidate together. The coordinator removes the container after the invocation. A cleanup error stops further evaluation. The trusted engine, kernel and runtime image remain part of the isolation boundary. Verify them and the external adapter before authorizing generated submissions. Use the same backend across arms and retain the backend, engine version, kernel version and architecture alongside the trial records. [Docker runtime controls](https://docs.docker.com/engine/containers/run/) · [Linux PID namespaces](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)

CI exercises the sandbox with hand-written controls. It covers migration, network and filesystem boundaries, output limits and a disconnected Docker client. To repeat the controls on Docker Desktop, preload the pinned ARM64 fixture image, set `E001_TEST_IMAGE` to that reference and run `E001_TEST_DOCKER_DESKTOP=1 python -m unittest discover -s tests -p test_e001_harness.py -v` from the repository root. The tests cover a client failure with the runner kernel still operating. CI fixture results contain no model inference or benchmark measurements.

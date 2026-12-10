# E001 — Behavioral heredity and genome efficiency

Status: proposed protocol, not preregistered or executed as an agent study. Freeze a protocol revision before collecting data.

## Hypotheses
H01: explicit semantic contracts can help preserve behavior across implementations. H05: a structured genome can reduce cost per accepted modification relative to conventional documentation and tests.

## Design
Construct at least 10 synthetic tasks over 3 small applications, including rewrites, feature additions and state changes. Use 3 independent trials per task per arm (60 runs for two arms). Pilot separately and exclude pilot runs from confirmatory analysis. Arm A receives source, README and public tests. Arm B receives identical materials plus a compact genome. Add an information-matched plain-text arm in a follow-up to separate information content from representation. Use identical model versions, agent settings, tool permissions, initial commits, maximum token/cost budget and time limits. Randomize run order, isolate each trial, and do not reveal previous solutions. Freeze held-out acceptance tests before execution; keep them outside agent write and read access. Do not use the published illustrative fixture as a held-out test.

## Primary endpoint
Total cost of all runs divided by number of accepted runs in each arm, including failed attempts. If none pass, report no finite cost per success. Report genome creation and maintenance effort separately and as a sensitivity analysis. Acceptance requires all task tests and preserved critical invariants. Record token counts (cached and uncached), billable cost, time, success/failure and reason. Do not compare token counts across tokenizers without qualification.

## Decision and analysis
A practical target is at least 25% lower cost per accepted run with no observed decrease in acceptance and no critical invariant violations in the genome arm. Report paired task-level outcomes and uncertainty (e.g. task-cluster bootstrap); do not interpret this small pilot as proof of noninferiority or broad generalization. Stop after the fixed budget and count timeouts as failures. Publish all trial records and deviations. A result may be inconclusive.

## Safety
Use disposable isolated execution with network denied, resource caps, no secrets, no external writes and no access to evaluator files. Humans authorize every run. The illustrative local Python runner executes only known hand-written variants; it does not implement isolation or call any agent.

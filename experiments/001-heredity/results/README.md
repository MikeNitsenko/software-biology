# E001 run history

| Run (UTC) | Evidence | Scope |
|---|---|---|
| 2026-12-10 pilot | [Nine original allocation records](2026-12-10-pilot.json) | One paid generation and evaluation batch on a synthetic notification-preference rewrite |
| 2026-12-10 evaluation replay | [Nine linked allocation records](2026-12-10-evaluation-replay.json) | Eight frozen bundles rerun through the same held-out suite, plus the allocation that produced no bundle |
| 2026-12-11 confirmatory collection | [Report, run metadata and 90 allocation records](2026-12-11-confirmatory/README.md) | Ten frozen tasks across three applications, with three replicates per task and arm |

The pilot compared A, conventional repository context, B, a Markdown contract, and C, AppGenome. B and C presented seven identical statements at the same path. The model, generation workflow, tokens, task and independent suite were shared across arms. One task and three replicates per arm make these observations exploratory.

## Runner and measurement

The pilot's 30-second evaluation limit included every container launch. Three trials reached the limit before the final attempted container started. One observed launch took 24.3 seconds. A separate series of six hand-written evaluations covered 24 starts. From attach to container start, the median was 4.74 seconds and the maximum was 12.83 seconds. From container start to exit, the maximum was 0.61 seconds. These intervals include runner overhead and describe the sampled Docker Desktop setup.

The replay froze a 35-second startup limit and a 5-second execution limit per fresh container, with a 180-second whole-trial limit. This allows for the observed startup variation across the four invocations of a migration evaluation. The pinned ARM64 image, memory, CPU, process and output caps, held-out cases, saved bundles and allocation order were carried forward. The conforming control passed and the deliberate migration defect was found before any replayed candidate ran.

## Outcomes

| Arm | Pilot | Evaluation replay |
|---|---|---|
| A · repository context | 1 accepted, 1 rejected, 1 timeout | 2 accepted, 1 rejected |
| B · Markdown contract | 1 accepted, 2 timeouts | 3 accepted |
| C · AppGenome | 2 accepted, 1 missing candidate | 2 accepted, 1 missing candidate |

The three pilot timeouts became acceptances in the replay. The other six dispositions matched. The replay recorded 32 container starts. Attach to start ranged from 0.54 to 27.01 seconds, while start to exit ranged from 0.27 to 0.49 seconds. These are Docker event intervals, which include runner and watchdog overhead. The new timing policy allowed evaluation to finish despite long launches. See the [separate confirmatory collection](2026-12-11-confirmatory/README.md) for the H01 and H05 results.

## Reading the records

Join the ledgers by `allocation_id` and check `artifact_digest` for candidate identity. Each replay row refers to an existing allocation. Analyze the runs separately because their evaluator policies differ. The JSON includes the configuration and suite digests, per-check outcomes, resource limits, elapsed times and receipt hashes. Check summaries use group and order to keep held-out cases and expected values private.

Inference cost for the pilot and replay is recorded once in the pilot. The replay made zero model requests. A zero evaluator rate is the local accounting assumption. Full cost per acceptance would also require measured host, authoring, review and maintenance costs.

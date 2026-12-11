# E001 confirmatory collection — 2026-12-11

The series completed all 90 allocated attempts. The independent evaluator accepted 64 candidates and rejected 25. One attempt returned an invalid candidate bundle. Provider usage totaled **$0.299740** at the approved Global rates. The H01 estimate was positive on this corpus, with an interval spanning the prespecified worthwhile threshold. H05 full cost was unavailable, and C failed the zero-critical-violation guard.

**Records** · [Run metadata and cost ledger](run.json) · [Arm A](arm-a.json) · [Arm B](arm-b.json) · [Arm C](arm-c.json)

## Configuration and provenance

The fixed design assigned three replicates per arm to each of 10 tasks across three applications. A received conventional repository context. B received that context and a Markdown preservation contract. C received the same additional statements in AppGenome at the same path. The precollection review checked the information match and the separation between model-facing material and independent evaluation. Each task used a shared held-out suite across all arms. [Protocol](../../PROTOCOL.md) · [Confirmatory design](../../CONFIRMATORY.md) · [Precollection review index](../../confirmatory-review.json)

All arms used `gpt-5.4-mini-2026-03-17`, one submission, one request, zero tools, and equal caps of 4,096 input tokens, 4,096 output tokens, and 120 seconds for generation. The ARM64 Docker Desktop evaluator used a fresh read-only source volume for each invocation, with 35 seconds for startup, 5 seconds for execution, and 180 seconds per allocation. Before collection, the qualified runner accepted all 10 conforming controls and rejected all 10 targeted defects. The collection ran at revision [`ab4a1aa`](https://github.com/MikeNitsenko/software-biology/tree/ab4a1aa2368c68fa31653a9ac5b07cfb466ba9d9) on 2026-12-11 from 13:07:42 to 13:19:36 UTC, an elapsed time of about 11 minutes 54 seconds. [Runner qualification](../../../../research/iterations/2026-12-11-research-11.md)

The approved private manifest was `sha256:05954b661dda84582e74bc55dcaa97af7b6245642ae29fafb4021d3dfaca8ec5`. It superseded the proposal indexed before approval. The eight changed held-out suite digests record oracle strengthening before collection. The model-facing materials, allocation schedule and caps stayed fixed. The run metadata includes the SHA-256 of the approved analysis document and the digests of the actual suites. This collection stands separately from the exploratory pilot and evaluation replay. [Run metadata](run.json) · [Earlier evidence](../README.md)

## Outcomes and failure analysis

| Arm | Allocated | Accepted | Rejected | Missing candidate | Accepted per allocated attempt |
|---|---:|---:|---:|---:|---:|
| A · repository context | 30 | 20 | 10 | 0 | 66.7% |
| B · Markdown contract | 30 | 22 | 8 | 0 | 73.3% |
| C · AppGenome | 30 | 22 | 7 | 1 | 73.3% |
| **Total** | **90** | **64** | **25** | **1** | **71.1%** |

Every allocation received a metered provider response. All 89 valid bundles reached independent evaluation. No timeouts, infrastructure failures, or observed policy violations occurred during this collection.

| Arm | Response mismatch | Candidate process exited unsuccessfully | Invalid candidate bundle | Critical checks failed | Allocations with a critical check failure |
|---|---:|---:|---:|---:|---:|
| A | 10 | 0 | 0 | 15 | 10 |
| B | 6 | 2 | 0 | 9 | 6 |
| C | 4 | 3 | 1 | 8 | 4 |
| **Total** | **20** | **5** | **1** | **32** | **20** |

A response mismatch means the evaluator observed a response different from the expected one. A candidate exit means a candidate process returned an unsuccessful exit status. The invalid bundle failed before evaluation and still incurred model cost. Failure counts by check group overlap because an allocation can fail several checks. The migration follow-up is nested within migration.

| Arm | New-task check failed | Retained-behavior check failed | Migration check failed | Migration follow-up failed |
|---|---:|---:|---:|---:|
| A | 5 | 5 | 10 | 10 |
| B | 3 | 6 | 7 | 5 |
| C | 3 | 7 | 7 | 7 |

The ledgers preserve every allocation in its original run order, including the attempt without a candidate. Task aliases join to the run metadata. Check outcomes use the group, ordinal, and coarse reason. The task briefs, candidate code, closed cases and oracles, raw observations, and provider response identifiers remain in the private archive.

## Costs and resources

| Arm | Input tokens | Cached input tokens | Output tokens | Metered USD | Operating USD per accepted candidate | Total evaluator wall time |
|---|---:|---:|---:|---:|---:|---:|
| A | 27,117 | 0 | 20,987 | $0.114790 | $0.005740 | 109.614 s |
| B | 32,976 | 6,144 | 16,836 | $0.096358 | $0.004380 | 109.548 s |
| C | 36,804 | 17,536 | 16,180 | $0.088592 | $0.004027 | 104.995 s |
| **Total** | **96,897** | **23,680** | **54,003** | **$0.299740** |  | **324.157 s** |

Cached tokens count toward input totals. The approved cap was $2.00 and the worst-case reserve was $1.935360. The frozen Global rate card charged $0.75 per million uncached input tokens, $0.075 per million cached input tokens, and $4.50 per million output tokens. The metered total is from response usage. Invoice reconciliation remains pending. There were no tool charges. The local evaluator's accounting rate was zero, and generation wall times summed to 388.127 seconds.

Preparation and evaluation design, fact extraction and equivalence review, B and C authoring and review, shared repository upkeep, and B and C contract upkeep had no measured hours or rates. The ledger leaves these seven entries blank. Host and preparation tool opportunity costs were also unmeasured. [Run metadata and cost ledger](run.json)

## H01 · Preservation during rewrites

On the six eligible rewrite tasks, A preserved behavior in **8/18** allocations (44.4%), B in **11/18** (61.1%), and C in **11/18** (61.1%, descriptive). Preservation required every retained-behavior and migration check, including replay, to pass. The denominator includes all allocated rewrite attempts.

| Rewrite task | A preserved | B preserved | C preserved |
|---|---:|---:|---:|
| T01 | 1/3 | 0/3 | 2/3 |
| T02 | 1/3 | 1/3 | 1/3 |
| T04 | 1/3 | 2/3 | 1/3 |
| T05 | 1/3 | 3/3 | 1/3 |
| T07 | 2/3 | 2/3 | 3/3 |
| T08 | 2/3 | 3/3 | 3/3 |

The equal-task-weighted B minus A difference was **+16.7 percentage points**. The prespecified 95% percentile interval was **+5.6 to +27.8 points** from 20,000 paired task bootstrap draws, resampled within application. It includes the +10-point worthwhile threshold, so the series is inconclusive about reaching that threshold. H01 estimates the benefit of adding a conventional contract to repository context. Its estimate comes from six rewrites across three applications and one fixed model and workflow.

## H05 · Cost per accepted candidate

At 30 allocated attempts per arm, the **operating-only C/B ratio was 0.9194** (8.1% lower in C). Both arms accepted 22 candidates, so the acceptance guard was met. C recorded eight critical check failures across four allocations and failed the zero-critical-violation guard. The difference in measured operating cost includes differences in cached input and output usage under this schedule.

| Paired task | B accepted / 3 | B metered USD | C accepted / 3 | C metered USD |
|---|---:|---:|---:|---:|
| T01 | 0 | $0.011021 | 2 | $0.009195 |
| T02 | 1 | $0.012137 | 1 | $0.012655 |
| T03 | 3 | $0.008285 | 3 | $0.008004 |
| T04 | 2 | $0.009432 | 1 | $0.009501 |
| T05 | 3 | $0.009010 | 1 | $0.008874 |
| T06 | 3 | $0.007330 | 3 | $0.007635 |
| T07 | 2 | $0.010459 | 3 | $0.009629 |
| T08 | 3 | $0.011350 | 3 | $0.008243 |
| T09 | 3 | $0.010027 | 3 | $0.007880 |
| T10 | 2 | $0.007307 | 2 | $0.006976 |

Missing labor and upkeep measurements prevent estimating the full-cost ratio and its interval, including the planned sensitivity horizons of 90 and 300 attempts per arm. The prespecified target of at least 25% full-cost savings remains unevaluated.

# E001 confirmatory collection proposal

This proposal specifies a separate collection under [E001](PROTOCOL.md) for [issue #3](https://github.com/MikeNitsenko/software-biology/issues/3). The [exploratory pilot and evaluation replay](results/README.md) are separate evidence. The maintainer approves the private collection package, approval digests and budget before any model calls.

## Corpus and allocation

| Application | Rewrites eligible for H01 | Feature addition | State change |
|---|---:|---:|---:|
| Workshop bookings | 2 | 1 | 1 |
| Pantry stock | 2 | 1 | 0 |
| Reading list | 2 | 0 | 1 |
| **Total** | **6** | **2** | **2** |

The rewrite tasks cover indexing records by identifier and grouping them by domain key. The feature and state tasks add distinct operations or extend the persisted schema. Each task has a pinned starter, historical state, shared task instructions, a public compatibility example and the same held-out suite across A/B/C. These applications and tasks are separate from the notification-preference pilot. The limited set of applications and migration patterns defines the scope of any result.

Allocate three fresh replicates per task per arm, for 30 attempts per arm and 90 total. Shuffle task/replicate blocks and arm order within blocks with schedule seed `8415023`. Arm A receives the common files. Arms B and C receive the same additional preservation statements at `inheritance.txt`, in Markdown and AppGenome respectively. Check identical statements, headings or field semantics, unchanged common files and absence of answer-specific hints before approval. Representation size and token use are measured as part of the treatment.

The private coordinator holds the trial manifest, rate card and allocation. The evaluator holds the held-out cases, expected values and controls. The maintainer or an evaluator author outside the generation workflow signs off on equivalence and oracle coverage. Before launch, verify all public examples, run one trusted conforming and one deliberately defective candidate per task, and check each expected verdict. The [public evidence index](confirmatory-review.json) links the digests and offline checks to the proposed package.

## Fixed settings and collection rules

- Use the pinned model snapshot `gpt-5.4-mini-2026-03-17` and the same one-request workflow as the pilot. Each allocation gets 4,096 input and 4,096 output tokens, 120 seconds, zero tools and one final submission. Count cached input within the input cap. The per-allocation generation reserve is 21,504 microdollars at the pilot rate card, for a proposed total reserve of 1,935,360 microdollars. Confirm the project rate card and funding before approving the budget.
- Use the pinned Linux ARM64 image and a common evaluator with per-container limits of 35 seconds for startup and 5 seconds for execution, and 180 seconds for the evaluation of an entire allocation. Preserve fresh isolated processes, a read-only candidate, zero networking, an independent watchdog and the same resource limits in all arms. Record the exact backend, engine, kernel and image. The longest startup observed in the pilot replay was 27.01 seconds. Use the offline controls to verify the selected runner before collection.
- Complete the frozen allocation once. Keep declined, failed, timed-out, interrupted and unstarted trials in the ledger. Classify runner startup failures separately from candidate execution deadlines. Stop the batch on unsafe or ambiguous provider behavior, failed isolation or evaluator infrastructure failure. Keep the disposition and costs observed before the stop, including unknown costs. Reconcile uncertain charges. The proposed policy has zero automatic retries and no resubmission after held-out feedback. An early stop that prevents the planned analysis yields an inconclusive comparison.

## Analysis to freeze

**H01.** For the six eligible rewrite tasks, score a preservation pass only when every required retained check and migration check, including replay, is observed to pass. The denominator is all three allocated replicates per arm per task. Count missing and unevaluable preservation as no observed pass. For each rewrite task, subtract the A preservation fraction from B's, then average the six differences with equal task weight. Report acceptance, timing failures, critical violations and policy deviations separately. The proposed worthwhile change is +10 percentage points.

**H05.** For B and C compute operating cost per acceptance and full cost per acceptance over a primary horizon of 30 allocated attempts per arm. Operating costs accrue for all attempts, including failures. Full cost divides projected operating cost over that horizon plus the arm's allocated preparation, review and maintenance costs by projected acceptances over the same horizon. Equivalently, use `(H × mean operating cost per attempt + arm preparation and maintenance over H) / (H × acceptance fraction)`. The proposed target is C/B ≤ 0.75, with observed C acceptance at least as high as B and zero observed critical violations in C. Treat the guardrails as descriptive.

Spread task preparation and evaluator work shared by all arms equally across A/B/C. Split shared fact extraction and the equivalence audit equally between B and C. Attribute representation-specific authoring, review and upkeep directly. Record labor time, rate, horizon and supporting evidence before calculating costs. Keep model metering, tools and evaluation wall time separately. The local evaluator's accounting rate is zero, with time still recorded for a cost sensitivity analysis. Report operating-only results and proposed sensitivity horizons of 90 and 300 attempts per arm, using documented maintenance assumptions. Unknown labor, operating cost or acceptance denominators make the corresponding full-cost estimate unavailable. Preserve unknown values in the ledger.

For both endpoints, report per-task paired results and percentile 95% intervals using 20,000 bootstrap draws with seed `654921`. In each draw resample whole tasks within each application with replacement. Retain all arms and replicates for each drawn task. For H01 resample only the eligible rewrite tasks. For H05 carry task-specific costs with the drawn task and apply fixed collection-level costs once per draw. Use linear interpolation at the 2.5th and 97.5th percentiles. If either B or C has zero acceptances, report arm totals with an undefined ratio. Report the fraction of resamples with an undefined ratio and withhold the ratio interval whenever that fraction is positive.

For H01, an interval wholly below +10 percentage points weakens the proposed effect. For H05, an interval wholly above 0.75 weakens the proposed cost target. Report imprecise or unavailable results as inconclusive. The minimum design here has six H01 tasks and three application strata. It gives a bounded estimate on this corpus, with no claim of power for the proposed thresholds.

## Review before approval

1. Verify the private package hashes, the staged information match for every task and the held-out oracle independently of generation.
2. Approve the analysis choices, collect the missing cost inputs, and record the exact runner and adapter revisions.
3. Approve the exact confirmatory manifest digest and a separate hard spend cap. Record any revision as a new proposed freeze and rerun the affected offline checks before authorization.

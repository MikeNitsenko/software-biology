---
layout: default
title: Evolution Lab
---

# Evolution Lab

Experiments must have a question, baseline, fixed evaluation criteria, budget, and a record of every trial. We distinguish proposed protocols from executed results.

## E001 — Behavioral heredity and genome efficiency

**Status:** confirmatory collection completed on 2026-12-11; active research paused.

Does explicit structured hereditary information improve accepted changes relative to conventional documentation and tests, without increasing total cost?

The first fixture uses a small pizza-order scoring program. Multiple implementations are checked against an external contract. The captured local run accepted the original and rewritten variants and rejected the deliberately regressed variant. Five unit tests passed. This demonstrates the evaluation mechanism only. It does not test whether agents benefit from a genome.

[Protocol and fixture source](https://github.com/MikeNitsenko/software-biology/tree/main/experiments/001-heredity)

The [AppGenome Explorer]({{ '/playground/appgenome-explorer.html' | relative_url }}) provides a related browser-based JavaScript fixture with branching, migration and declaration checks. It is separate from the Python E001 fixture and is not the controlled agent study.

## Confirmatory results

All 90 allocated attempts across ten tasks and three applications were recorded. Repository context (A) accepted 20/30, Markdown contract (B) 22/30, and information-matched AppGenome (C) 22/30. The exploratory pilot and replay are separate from this collection.

- **H01 — inconclusive at the worthwhile threshold.** On six rewrite tasks, B preserved behavior in 11/18 attempts versus A's 8/18. The estimated difference was +16.7 percentage points (prespecified 95% interval: +5.6 to +27.8), spanning the +10-point worthwhile threshold.
- **H05 — critical guard failed; full-cost target unevaluated.** C had 8.1% lower measured operating cost per acceptance than B, with equal acceptance counts, but eight critical check failures across four allocations violated the zero-critical-violation guard. Unmeasured preparation, review and upkeep prevent estimating full cost or assessing the 25% savings target.

These findings are limited to the evaluated corpus, model and workflow. They do not establish that AppGenome improves outcomes or reduces full cost. [Confirmatory report and allocation records](https://github.com/MikeNitsenko/software-biology/blob/main/experiments/001-heredity/results/2026-12-11-confirmatory/README.md) · [Exploratory pilot and replay](https://github.com/MikeNitsenko/software-biology/blob/main/experiments/001-heredity/results/README.md)

Active research remains paused until the maintainer reviews a concrete recurring, costly problem that ordinary contracts, tests and review leave unresolved, and a bounded comparison addressing it. [Resumption criteria](https://github.com/MikeNitsenko/software-biology/blob/main/RESEARCH_PLAN.md#research-pause).

## Evidence policy

Record task ID, source revision, model and agent versions, prompts, configuration, trial seed where available, token accounting, wall time, cost, and independent test outcomes. Never omit failed trials. Keep evaluation code outside candidate write access. Publish redacted artifacts, not secrets or personal data. Use synthetic tasks to reduce contamination; separately report any uncertainty about prior exposure.

## Reproduce the fixture locally

```sh
python -m unittest discover -s tests -v
python experiments/001-heredity/run.py
```

No inference, credentials or network access required. See the repository for the code and exact scope.

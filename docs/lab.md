---
layout: default
title: Evolution Lab
---

# Evolution Lab

Experiments must have a question, baseline, fixed evaluation criteria, budget, and a record of every trial. We distinguish proposed protocols from executed results.

## E001 — Behavioral heredity and genome efficiency

**Status:** protocol-ready; deterministic fixture available; controlled agent study not run.

Does explicit structured hereditary information improve accepted changes relative to conventional documentation and tests, without increasing total cost?

The first fixture uses a small pizza-order scoring program. Multiple implementations are checked against an external contract. The captured local run accepted the original and rewritten variants and rejected the deliberately regressed variant. Five unit tests passed. This demonstrates the evaluation mechanism only. It does not test whether agents benefit from a genome.

[Protocol and fixture source](https://github.com/MikeNitsenko/software-biology/tree/main/experiments/001-heredity)

The [AppGenome Explorer]({{ '/playground/appgenome-explorer.html' | relative_url }}) provides a related browser-based JavaScript fixture with branching, migration and declaration checks. It is separate from the Python E001 fixture and is not the controlled agent study.

## Evidence policy

Record task ID, source revision, model and agent versions, prompts, configuration, trial seed where available, token accounting, wall time, cost, and independent test outcomes. Never omit failed trials. Keep evaluation code outside candidate write access. Publish redacted artifacts, not secrets or personal data. Use synthetic tasks to reduce contamination; separately report any uncertainty about prior exposure.

## Reproduce the fixture locally

```sh
python -m unittest discover -s tests -v
python experiments/001-heredity/run.py
```

No inference, credentials or network access required. See the repository for the code and exact scope.

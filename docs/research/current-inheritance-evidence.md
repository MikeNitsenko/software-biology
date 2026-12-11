---
layout: default
title: Keeping inheritance evidence current
---

# Keeping inheritance evidence current

**R03.1 · Design note · 2026-12-11.** A Markdown contract with pinned references is sufficient for the Mars pizza tracker case below. The structured profile offers stable field paths for consumers that already parse it. Both representations need an independent evidence record and the same rule for checking what that record covers.

## What the published example carries

The public Mars pizza tracker fixture expresses eight identical statements in Markdown and in a structured JSON profile associated with the AppGenome research. The fact inventory fixes the wording and coverage. It leaves open whether labels and grouping change how a reader or agent uses the material. [Markdown contract](https://github.com/MikeNitsenko/software-biology/blob/11ec5fc15d89523261a0255366d2402ab705580d/research/examples/r01-3/contract.md) · [Structured profile](https://github.com/MikeNitsenko/software-biology/blob/11ec5fc15d89523261a0255366d2402ab705580d/research/examples/r01-3/structured-profile.json) · [Fact inventory](https://github.com/MikeNitsenko/software-biology/blob/11ec5fc15d89523261a0255366d2402ab705580d/research/examples/r01-3/facts.tsv)

| What a reviewer needs | Markdown | Structured profile |
|---|---|---|
| Purpose, valid IDs, order transition and score | F01–F04 are labeled bullets | `purpose`, `contract.input`, `contract.transition` and `contract.score` |
| Starting instance and migration obligation | F05 specifies IDs `A` and `b`. F06 requires preserving them exactly | `state.instance` and `state.migration` |
| Allowed changes and authority | F07 permits storage and presentation changes. F08 records the external network policy | `scope` and `authority` |
| Which contract revision and independent evaluation govern the change | The example specifies the facts. The task or review supplies the applicable contract and evaluation references | The profile specifies the same facts. The task or review supplies the same external references |

The structured profile is an information-matched sketch. The separately published AppGenome 0.1 artifact names capabilities and invariants and records a state shape, permissions and lineage. Its `schema_version` identifies the representation version. Its application ID identifies the tracker. References to the governing contract and independent verdict belong in the surrounding review records. [Example README](https://github.com/MikeNitsenko/software-biology/blob/11ec5fc15d89523261a0255366d2402ab705580d/research/examples/r01-3/README.md) · [AppGenome 0.1 artifact](https://github.com/MikeNitsenko/software-biology/blob/11ec5fc15d89523261a0255366d2402ab705580d/experiments/001-heredity/genome.json) · [AppGenome draft](appgenome.html)

## A receipt for an older contract

Consider a hypothetical storage rewrite. Under contract revision `C1`, an independent evaluator `Q1` inspects build `X` immediately after migration from the source snapshot containing exactly `{A, b}`. It observes both IDs with their original case and a score of 2. Record `R1` records a pass for those observations under `C1`.

The maintainer then adopts `C2` for a new task revision. It explicitly requires closing and reopening the new store and observing the same IDs and score before any further writes. To isolate the evidence question, the new task cites build `X`, the same source snapshot, environment and policy, and the previous record `R1`. The labels here stand for immutable references in a real review.

| Reference in the new task | Markdown illustration | JSON illustration |
|---|---|---|
| Adopted contract | Contract revision `C2` | `"contract_revision": "C2"` |
| Evidence offered | Independent record `R1` | `"evidence_ref": "R1"` |
| Scope when the reviewer opens `R1` | Build `X`, contract `C1`, evaluator `Q1`, migration before reopening | The same build, contract, evaluator and observation scope |

These annotations illustrate references that could accompany either artifact. The reviewer can resolve them in both forms and see the mismatch. A tracker that keeps migrated IDs only in memory could produce the recorded observation and then reopen empty. That possibility shows why `R1` cannot establish the new obligation. The record stays valid for the earlier observation. The reopening requirement is **unverified**, and the task cannot be accepted on that evidence. A later independent observation of missing IDs after reopening would establish a failure.

For this review, the maintainer pins the adopted contract and task scope. The independent evaluator records the candidate build, applicable contract and check versions, state, environment, policy and observations. Where pinned references differ, a reviewer can carry forward only evidence whose applicability to a specified obligation has been established independently. The candidate's declaration can point to evidence. Authority to adopt the contract and control of the evaluator stay outside the candidate. [Formal foundations](formal-foundations.html)

## Representation decision

Use Markdown with pinned links to the approved task, governing obligations and independent evaluation as the default for this case. A structured profile could help automation locate references consistently. The same comparison still depends on maintaining those references and checking them against an independent record. One walkthrough establishes that both representations can express the relevant distinction. It provides no measurement of review accuracy, model behavior or maintenance cost.

E001 provides a separate empirical constraint. Markdown and AppGenome each had 22 acceptances in 30 attempts, and AppGenome failed the zero-critical-violation guard. The lower measured operating cost for AppGenome leaves the full-cost comparison unresolved because labor and upkeep were unmeasured. For this case, keep AppGenome 0.1 experimental. Revisit a separate structured profile if real reviews show a recurring reference error that fixed Markdown conventions cannot address at comparable effort. [E001 confirmatory report](https://github.com/MikeNitsenko/software-biology/blob/4aac542e161d84b8ea730d074e8ceb98be375f6a/experiments/001-heredity/results/2026-12-11-confirmatory/README.md#L71)

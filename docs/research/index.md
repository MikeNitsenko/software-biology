---
layout: default
title: Research agenda
---

# Research agenda

Each hypothesis has a stable identifier. Statuses: proposed, protocol-ready, running, supported in scope, not supported, inconclusive, guard failed / target unevaluated. A result is always bounded by the evaluated tasks and conditions.

| ID | Hypothesis | Test | Status |
|---|---|---|---|
| H01 | Semantic heredity | Preserve independent behavioral contracts across a rewrite | Inconclusive at worthwhile threshold |
| H02 | Cumulative adaptation | Compare sequential changes against fresh generation | Proposed |
| H03 | Recombination | Transfer a capability across implementations versus regenerate | Proposed |
| H04 | Specialization | Compare variants under different task distributions | Proposed |
| H05 | Genome efficiency | Compare cost per accepted change with and without a genome | Critical guard failed; full-cost target unevaluated |
| H06 | Invariant stability | Track violations over ten sequential mutations | Proposed |
| H07 | Diversity advantage | Change requirements after selecting candidates; compare equal budgets | Proposed |

**Research paused since 2026-12-11.** E001 is complete. H01 showed a positive preservation estimate (+16.7 percentage points; 95% interval +5.6 to +27.8) spanning the +10-point worthwhile threshold. For H05, AppGenome matched Markdown at 22/30 acceptances but failed the zero-critical-violation guard; full cost was unavailable. The remaining hypotheses are proposed, not scheduled. [E001 results](https://github.com/MikeNitsenko/software-biology/blob/main/experiments/001-heredity/results/2026-12-11-confirmatory/README.md) · [Resumption criteria](https://github.com/MikeNitsenko/software-biology/blob/main/RESEARCH_PLAN.md#research-pause).

## Why these questions?

The [founding essays](../essays/) explain the thought experiments and philosophical questions motivating H01–H07. They are deliberately exploratory; the hypotheses below remain subject to independent testing.

## Scientific literature

- [R01.1 — Software was evolving long before AI](foundations.html): ten foundational publications, direct conceptual overlap, counterevidence, and implications for the experimental design.

- [R01.2 — Evolution is a strategy, not a guarantee](evolutionary-search.html): established search methods, diversity, recent counterevidence and stronger experimental controls.

- [R01.3 — Does software need a genome?](contracts-and-heredity.html): existing representations, modern spec-driven development, a field-by-field audit and an information-matched example.

## Formal foundations

[R02.1 — Semantic heredity and governed evolution](formal-foundations.html) defines software identity, preservation and evolvability, and connects counterexamples to tests of H01–H07.

## AppGenome

[Draft vocabulary and example](appgenome.html). H01 and H05 were evaluated in E001. A genome is a hypothesis about what information is worth preserving, not a substitute for source code.

[R03.1 — Keeping inheritance evidence current](current-inheritance-evidence.html) compares the published paired example and traces how a prior evaluation becomes insufficient for a revised obligation.

## Software ecology

Study populations, dependencies, capability transfer, resource limits, lifecycle and archival. Begin with isolated, finite populations; do not infer open-ended evolution from a short experiment.

## Living research plan

Read the [research plan](plan.html) for workstreams, decision gates and iteration records.

## Research status and resumption

The literature review, E001 protocol, exploratory pilot, confirmatory collection and representation walkthrough are complete. R03.1 found Markdown contracts with pinned references sufficient for its evaluated walkthrough. No new experiments are scheduled.

Reconsider only when real development reveals a recurring, costly problem unresolved by ordinary contracts, tests and review. The maintainer must review a concrete case and a bounded comparison measuring time and full cost per accepted change at comparable quality before research resumes. See the [working queue](https://github.com/MikeNitsenko/software-biology/blob/main/research/QUEUE.md).

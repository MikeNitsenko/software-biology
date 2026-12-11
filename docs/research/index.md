---
layout: default
title: Research agenda
---

# Research agenda

Each hypothesis has a stable identifier. Statuses: proposed, protocol-ready, running, supported in scope, not supported, inconclusive. A result is always bounded by the evaluated tasks and conditions.

| ID | Hypothesis | Test | Status |
|---|---|---|---|
| H01 | Semantic heredity | Preserve independent behavioral contracts across a rewrite | Protocol-ready |
| H02 | Cumulative adaptation | Compare sequential changes against fresh generation | Proposed |
| H03 | Recombination | Transfer a capability across implementations versus regenerate | Proposed |
| H04 | Specialization | Compare variants under different task distributions | Proposed |
| H05 | Genome efficiency | Compare cost per accepted change with and without a genome | Protocol-ready |
| H06 | Invariant stability | Track violations over ten sequential mutations | Proposed |
| H07 | Diversity advantage | Change requirements after selecting candidates; compare equal budgets | Proposed |

## Why these questions?

The [founding essays](../essays/) explain the thought experiments and philosophical questions motivating H01–H07. They are deliberately exploratory; the hypotheses below remain subject to independent testing.

## Scientific literature

- [R01.1 — Software was evolving long before AI](foundations.html): ten foundational publications, direct conceptual overlap, counterevidence, and implications for the experimental design.

- [R01.2 — Evolution is a strategy, not a guarantee](evolutionary-search.html): established search methods, diversity, recent counterevidence and stronger experimental controls.

- [R01.3 — Does software need a genome?](contracts-and-heredity.html): existing representations, modern spec-driven development, a field-by-field audit and an information-matched example.

## Formal foundations

[R02.1 — Semantic heredity and governed evolution](formal-foundations.html) defines software identity, preservation and evolvability, and connects counterexamples to tests of H01–H07.

## AppGenome

[Draft vocabulary and example](appgenome.html). H01 and H05 are the first targets. A genome is a hypothesis about what information is worth preserving, not a substitute for source code.

[R03.1 — Keeping inheritance evidence current](current-inheritance-evidence.html) compares the published paired example and traces how a prior evaluation becomes insufficient for a revised obligation.

## Software ecology

Study populations, dependencies, capability transfer, resource limits, lifecycle and archival. Begin with isolated, finite populations; do not infer open-ended evolution from a short experiment.

## Living research plan

Read the [research plan](plan.html) for workstreams, decision gates and iteration records.

## Roadmap

1. Review terminology and related work; stabilize E001 protocol before collecting data.
2. Construct held-out test cases and comparable agent prompts; measure a small pilot.
3. Publish all trial records, including unsuccessful changes; invite replication.
4. Decide whether to refine the representation, abandon it, or test recombination and diversity.

New questions should be proposed through GitHub issues and reviewed before being added to the agenda.

---
layout: default
title: Manifesto
---

# A manifesto for Software Biology

*Founding draft · 2026-12-10 · Position, not established theory*

Software is usually treated as an artifact designed and maintained by humans. AI-assisted programming makes it increasingly feasible to create many related variants and change them repeatedly. We ask whether inheritance, variation and selection can become useful organizing principles for software development.

This is not a claim that software is alive, conscious, or destined to evolve autonomously. Biological concepts are models to test, not evidence by analogy. Conventional engineering remains the baseline.

## Principles

1. Human goals come first. People define purpose, permissions, resource limits and acceptance criteria.
2. Preserve behavior, not just code. A rewritten implementation can retain some observable contracts, but exact reproduction needs versioned artifacts and environments.
3. Prefer diversity over a universal fitness score. Different contexts favor different solutions; immutable safety constraints are not optimization objectives.
4. Evaluate independently. Candidates cannot change the evaluator, grant themselves privileges or publish themselves.
5. Account for the cost of the abstraction itself. Compare against Git, tests, specifications and simple search before proposing a new standard.
6. Keep the work reproducible and corrigible. Record versions, failures, assumptions and negative results.
7. Keep experiments bounded. No autonomous propagation, unsupervised deployments, personal data or unrestricted external actions.

## The Software Garden

A garden is a metaphor for controlled exploration: maintainers establish conditions, allow variation, preserve useful diversity and remove unwanted artifacts. It does not imply that the artifacts have interests or rights of their own. All execution remains isolated and authorized.

## What would change our minds?

If explicit heredity provides no repeatable benefit over ordinary documentation and tests after accounting for maintenance cost, we should simplify or abandon AppGenome. If a population offers no advantage over independent attempts at equal budget, we should not build a population manager.

# Research queue

Living, reviewable queue. Read RESEARCH_PLAN.md first. Status: ready, proposed, blocked, in-review, done (merged and reviewed). Open PRs override stale status; do not duplicate their scope. Priority is order within the ready set.

| ID | Status | Deliverable | Issue / dependency |
|---|---|---|---|
| R01.1 | done | Map foundational software evolution and artificial life literature; [reviewed note and source register](../docs/research/foundations.md) (maintainer acceptance of this PR completes the deliverable) | #2 |
| R01.2 | done | [Review and source register](../docs/research/evolutionary-search.md): evolutionary programming, diversity, AI-driven search and strong baselines (complete upon maintainer acceptance of this PR) | #2 |
| R01.3 | done | [Comparative review](../docs/research/contracts-and-heredity.md), source register and matched examples (complete upon maintainer acceptance of this PR) | #2 |
| R02.1 | in-review | [Formal foundations](../docs/research/formal-foundations.md) and [iteration record](iterations/2026-12-10-research-04.md). Completion requires maintainer acceptance and merge. | #2; R01.1–R01.3 |
| R03.1 | proposed | Compare genome representation to existing engineering primitives; design decision and examples, no gratuitous version bump | R01.3, R02.1 |
| R04.1 | in-review | [E001 three-arm protocol](../experiments/001-heredity/PROTOCOL.md) and [confirmatory package proposal](../experiments/001-heredity/CONFIRMATORY.md). Independent review, qualified runner and explicit approval of the freeze and spending cap precede collection. | #3 |
| R05.1 | done | [Isolated E001 evaluation harness](../experiments/001-heredity/HARNESS.md) and [iteration record](iterations/2026-12-10-research-06.md). | #4; PR #19 |
| R05.2 | in-review | Review the [pilot and evaluation replay history](../experiments/001-heredity/results/README.md), including the frozen allocations, runner timeouts and costs. | #5; PR #22 |
| R06.1 | proposed | Formalize population/recombination/diversity hypotheses and potential failure cases | R01.2, R02.1 |
| R07.1 | proposed | Synthesize reviewed research into conceptual paper and public research directions | R01–R04 |

A frontier scan can inform any ready item. Add newly justified items with source and dependency; do not silently change the scope. Record changes in iteration records and request maintainer review.

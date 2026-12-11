# Research queue

Living, reviewable queue. Read RESEARCH_PLAN.md first. Status: ready, proposed, blocked, in-review, done (merged and reviewed). Open PRs override stale status; do not duplicate their scope. Priority is order within the ready set.

**Paused since 2026-12-11.** E001 was inconclusive at the worthwhile preservation threshold, and the full-cost benefit remains unknown. R03.1 found pinned Markdown references sufficient for its walkthrough. Reconsider when real development shows a recurring, costly problem that ordinary contracts, tests and review leave unresolved. The maintainer reviews a concrete case and a bounded comparison before resuming. [Research pause and resumption criteria](../RESEARCH_PLAN.md#research-pause)

| ID | Status | Deliverable | Issue / dependency |
|---|---|---|---|
| R01.1 | done | Map foundational software evolution and artificial life literature; [reviewed note and source register](../docs/research/foundations.md) (maintainer acceptance of this PR completes the deliverable) | #2 |
| R01.2 | done | [Review and source register](../docs/research/evolutionary-search.md): evolutionary programming, diversity, AI-driven search and strong baselines (complete upon maintainer acceptance of this PR) | #2 |
| R01.3 | done | [Comparative review](../docs/research/contracts-and-heredity.md), source register and matched examples (complete upon maintainer acceptance of this PR) | #2 |
| R02.1 | done | [Formal foundations](../docs/research/formal-foundations.md) and [iteration record](iterations/2026-12-10-research-04.md). | #2; R01.1–R01.3; PR #17 |
| R03.1 | done | [Representation decision and stale-evidence walkthrough](../docs/research/current-inheritance-evidence.md). | R01.3, R02.1; PR #27 |
| R04.1 | done | [Three-arm E001 protocol](../experiments/001-heredity/PROTOCOL.md) and [confirmatory design](../experiments/001-heredity/CONFIRMATORY.md). The maintainer approved the frozen package and spending cap before collection. | #3; PRs #18, #23 |
| R05.1 | done | [Isolated E001 evaluation harness](../experiments/001-heredity/HARNESS.md) and [Docker Desktop qualification with 20 trusted controls](iterations/2026-12-11-research-11.md). | #4; PRs #19, #24 |
| R05.2 | done | [E001 exploratory pilot and evaluation replay](../experiments/001-heredity/results/README.md), including the frozen allocations, runner timeouts and costs. | #5; PR #22 |
| R05.3 | done | [E001 confirmatory report and 90 allocation records](../experiments/001-heredity/results/2026-12-11-confirmatory/README.md). H01 was inconclusive at the worthwhile threshold. H05 full cost was unavailable, and AppGenome failed the zero-critical-violation guard. | R04.1, R05.1, R05.2; PR #25 |
| R06.1 | proposed | Formalize population/recombination/diversity hypotheses and potential failure cases | R01.2, R02.1 |
| R07.1 | proposed | Synthesize reviewed research into conceptual paper and public research directions | R01–R04 |

When research is active, a frontier scan can inform any ready item. Add newly justified items with source and dependency; do not silently change the scope. Record changes in iteration records and request maintainer review.

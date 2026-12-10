---
layout: default
title: Evolutionary search and its limits
---

<div class="eyebrow">Research note R01.2 / 2026-12-10 / Version 0.1</div>

# Evolution is a strategy, not a guarantee

<p class="lede">From genetic programming to LLM-driven code search: the real scientific question is not whether software can evolve, but whether preserving and selecting descendants improves outcomes at comparable cost.</p>

**Evidence status:** targeted literature review and methodological recommendations. No new experimental results. Read [R01.1](foundations.html) for the earlier distinction between software maintenance, digital evolution and agent-assisted semantic adaptation.

## 1. We are not inventing evolutionary programming

Koza's 1992 monograph describes the induction of useful programs through selection and breeding of program populations [S01]. Harman and Jones (2001) broadened the idea to software engineering decisions that can be formulated as search over competing constraints [S02]. These precedents rule out a novelty claim based merely on treating programs as evolutionary candidates.

GenProg uses test-guided genetic programming to repair existing software [S03]. This is a particularly close precedent for preserving required functionality while modifying code. The relevant distinction for Software Biology is not that our variants are programs, or that they are evaluated. It is whether supplying explicit hereditary information improves the modification process relative to established engineering representations.

Two studies should discipline that distinction. Qi et al. (2014) report that a simpler random repair search needed fewer trials and test executions than GenProg in 23 of 24 tested buggy versions [S04]. Smith et al. (2015) studied repair overfitting on a benchmark of 998 bugs, distinguishing tests used to guide repair from independent tests used to evaluate it [S05]. These results concern their respective repair systems and datasets, not all evolutionary methods or current LLMs. They nevertheless make two controls indispensable: compare with simple search, and do not equate passing visible tests with retaining the intended behavior.

## 2. Diversity, novelty and shifting requirements

Novelty search challenges the assumption that an objective always guides search toward a useful solution [S06]. MAP-Elites organizes high-performing candidates across user-defined descriptor cells instead of retaining only a global champion [S07]. It is a direct methodological predecessor of our H04 (specialization) and H07 (diversity advantage).

Our P002 Playground deliberately simplifies this idea. It retains specialists along three fixed axes. It is not MAP-Elites and it is not evidence that archives outperform simpler strategies on real software. In particular, its trait axes anticipate future environment changes. That design choice can favor the archive.

A meaningful H07 experiment would separate the training environments from independently chosen future requirements. A candidate descriptor must correspond to a measured property, not an unsupported declaration. Examples include offline operation, measured latency, or compatibility with a specified data interface. Safety and correctness gates must be satisfied before candidates can compete on optional qualities.

The archive and single-champion strategies must have access to the same starting information and pay for search, evaluation, retention, and post-shift adaptation. An additional independent-sampling baseline tests whether retained lineages contribute anything beyond trying more alternatives.

## 3. LLMs as variation operators

FunSearch pairs a frozen language model with a program skeleton and executable evaluator. It uses selected programs as context for further proposals, and reports new mathematical constructions and bin-packing heuristics [S08]. AlphaEvolve generalizes this approach to broader code changes and multiple evaluators, reporting improvements in mathematical and computational tasks [S09]. Neither system establishes that a distinct semantic-genome artifact improves preservation of application contracts or state.

CodeEvolve offers a useful open-source comparison: island populations, LLM-assisted recombination and prompt-based refinement [S10]. Its authors distinguish comparisons with reported closed-source results from matched open-source experiments. We should not flatten those into a single leaderboard or adopt a framework on headline claims alone. Frameworks are candidates for later study, not dependencies required to test E001.

Hughes et al. (2024) propose an observer-relative notion of open-endedness involving novelty and learnability [S11]. This is a position paper. A finite sequence of successful patches or a higher evaluation score does not establish open-ended evolution. Our first benchmark should ask about bounded semantic adaptation, not unbounded improvement.

SWE-bench provides a different kind of useful precedent: repository-level tasks grounded in issues and patches, with reproducible execution environments and test-based evaluation [S12]. E001 is not a replacement for this benchmark. We need controlled synthetic tasks initially because we want to manipulate the representation of inherited information while holding task, code, agent and evaluator fixed. External validity on real repositories is a separate phase; public task exposure is a possible confound.

## 4. Frontier evidence: inspect the lineage, not just the winner

### What do agents actually evolve?

Pelleriti et al. (May 19, 2026, preprint v1) introduce EvoTrace and EvoReplay, collecting histories across four frameworks and sixteen tasks [S13]. Their analyses report recurring code cycling and distinguish structural changes from parameter tuning. Roughly 30% of added lines in their traces reintroduce lines that had previously been deleted. This statistic measures source-text recurrence, not semantic recurrence. They also investigate a single-program tuning baseline and differences between public and private evaluations.

This motivates a change in our future trace design: record candidate IDs, parent relationships, actual diffs, context and evaluator versions, measured contract outcomes and costs. A lineage is not proof that a capability was inherited. To detect semantic gains and losses, evaluate stable capability IDs against a fixed suite at each checkpoint. Classifying an edit as a mutation, recombination or structural innovation should be secondary to observable behavior.

The preprint's domains and frameworks are limited. We have not reproduced the diagnostics or validated the authors' edit classifier. Do not assume its statistics transfer to application maintenance.

### Equal proposals are not equal compute

Oved et al. (October 13, 2026, preprint) re-index logged evolutionary runs by tokens and compare them with independent sampling, also auditing evaluator validity [S14]. They report a margin of at most 5% in twelve of fifteen task–method pairs after budget matching and audit, with larger gains concentrated on one task. This is task-dependent counterevidence to a general superiority claim, not proof that evolution never pays. The authors note the limited tasks and the comparison window constrained by the available sampling pool. The latter can favor sampling because the evolutionary curves continue improving outside that window.

For E001, record input, cached input, output and reasoning tokens where exposed, model and pricing revision, wall time, evaluator execution, and authoring and maintenance effort. A token cap is useful within the same model configuration; raw token counts are not a universal measure of FLOPs or cost across different models. All attempts, errors, and rejected candidates belong in the denominator.

For population studies, equalizing candidate counts as in P002 is a teaching simplification only. Compare methods across pre-specified resource budgets, and report both cost and performance frontiers. Audit validity on all arms rather than selectively removing invalid winners.

## 5. Separate the scientific questions

There are two interventions that must not be bundled in the first experiment:

- **Representation:** what information is provided to the agent and how is it expressed?
- **Search policy:** how many candidates are generated, which are retained, and how is feedback used?

If we introduce AppGenome and a population-search algorithm simultaneously, we cannot attribute a measured advantage to either. E001 should vary representation while keeping the agent's search policy fixed. A subsequent study can vary retention and search policy with representation held constant.

| Question | Required comparison | Outcome |
|---|---|---|
| H01/H05: does semantic information help? | Ordinary repository context vs extra information in plain text vs information-matched AppGenome | Joint task acceptance and contract preservation; total cost |
| H02: does ancestry improve later adaptation? | Sequential accepted descendants vs independently generated candidates with equivalent cumulative requirements | Accepted outcomes over time and cost of accumulated regressions |
| H03: does recombination help? | Two-parent context vs single-parent editing vs fresh generation; match available capability information and budget | Verified capability transfer and preserved invariants |
| H04/H07: does retaining diversity help? | Single champion, independent sampling, and a descriptor-based archive | Adaptation under held-out requirement shifts, including archive cost |
| H06: do invariants survive successive edits? | Fixed independent checks at every predetermined checkpoint, with identical feedback access | Failures across attempts, not just surviving lineages |

These comparisons are proposed, not frozen protocols. The population studies remain separate from E001. No hypothesis has been validated by this review.

## 6. An explicit falsification strategy

Before running agents, specify the acceptance conjunction: completion of the new task, preservation of prior contract, valid state migration where required, and compliance with externally defined policies. Publish the design but keep held-out test cases and evaluator execution outside the candidate's access during trials. A failed or missing output counts as a failed trial. Evaluate all arms symmetrically. A failure to reject a null hypothesis is not evidence of equivalence.

An improvement in visible test scores without corresponding hidden-test improvements does not support semantic inheritance. A cheaper score obtained by skipping required functionality is a failure, not optimization. An archive that requires disproportionate additional cost is not evidence of a practical diversity advantage. A structured declaration that cannot outperform an information-matched prose control may still be convenient documentation, but its measured added value has not been established.

The experimental design should allow the simplest method to win.

## 7. Source register and scope

This review used public web queries on genetic programming, search-based software engineering, repair baselines, repair overfitting, novelty search, MAP-Elites, FunSearch, AlphaEvolve, open-endedness, SWE-bench and evolutionary coding research from 2026. Search date: December 10, 2026. The selection is purposive and English-language, with emphasis on direct overlap and disconfirming findings. It is not a systematic review, complete citation search, or independent replication. The monograph, several historical papers, and the position paper were inspected through abstracts or publisher descriptions; the recent preprints and FunSearch were inspected through available HTML excerpts. No raw runs were reproduced.

The following register distinguishes publication types and accessed portions. Preprints are not treated as independently established evidence. Stable identifiers allow correction and further review.

- **S01** — J. R. Koza (1992), [Genetic Programming: On the Programming of Computers by Means of Natural Selection](https://mitpress.mit.edu/9780262527910/genetic-programming/). research monograph; access: publisher description.
- **S02** — M. Harman; B. F. Jones (2001), [Search-based software engineering](https://doi.org/10.1016/S0950-5849(01)00189-6). journal position paper; access: publisher abstract.
- **S03** — C. Le Goues; T. Nguyen; S. Forrest; W. Weimer (2012 (online 2011)), [GenProg: A Generic Method for Automatic Software Repair](https://doi.org/10.1109/TSE.2011.104). journal empirical paper; access: publisher abstract.
- **S04** — Y. Qi; X. Mao; Y. Lei; Z. Dai; C. Wang (2014), [The Strength of Random Search on Automated Program Repair](https://doi.org/10.1145/2568225.2568254). conference empirical paper; access: bibliographic abstract.
- **S05** — E. K. Smith; E. T. Barr; C. Le Goues; Y. Brun (2015), [Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair](https://doi.org/10.1145/2786805.2786825). conference empirical paper; access: author abstract.
- **S06** — J. Lehman; K. O. Stanley (2011), [Abandoning objectives: evolution through the search for novelty alone](https://doi.org/10.1162/EVCO_a_00025). journal research paper; access: indexed abstract.
- **S07** — J.-B. Mouret; J. Clune (2015), [Illuminating search spaces by mapping elites](https://arxiv.org/abs/1504.04909). preprint; access: abstract and introductory text.
- **S08** — B. Romera-Paredes et al. (2024 (online 2023-12-14)), [Mathematical discoveries from program search with large language models](https://doi.org/10.1038/s41586-023-06924-6). journal research paper; access: publisher HTML abstract and main method.
- **S09** — A. Novikov et al. (2025-06-16), [AlphaEvolve: A coding agent for scientific and algorithmic discovery](https://arxiv.org/abs/2506.13131). white paper / preprint; access: abstract and introduction.
- **S10** — H. Assumpção; D. Ferreira; L. Campos; F. Murai (2025-10-15 initial posting), [CodeEvolve: An open source evolutionary coding agent for algorithm discovery and optimization](https://arxiv.org/abs/2510.14150). preprint; access: abstract and introduction; retrieved version may be revised.
- **S11** — E. Hughes et al. (2024), [Position: Open-Endedness is Essential for Artificial Superhuman Intelligence](https://proceedings.mlr.press/v235/hughes24a.html). conference position paper; access: publisher abstract.
- **S12** — C. E. Jimenez et al. (2024), [SWE-bench: Can Language Models Resolve Real-world Github Issues?](https://openreview.net/forum?id=VTF8yNQM66). conference benchmark paper; access: conference abstract and project page https://www.swebench.com/original.
- **S13** — N. Pelleriti et al. (2026-05-19), [What Do Evolutionary Coding Agents Evolve?](https://arxiv.org/abs/2605.20086v1). preprint v1; access: HTML introduction, results and discussion.
- **S14** — T. Oved; R. Pony; O. Naparstek; U. Barzelay (2026-10-13), [LLM Evolutionary Search Strategies Should be Compared by Tokens](https://arxiv.org/abs/2610.23977). preprint; access: retrieved text abstract, introduction, conclusion and limitations.

[Machine-readable source register](https://github.com/MikeNitsenko/software-biology/blob/main/research/literature/r01-2-sources.tsv).

**Next:** R01.3 must map existing specification and contract representations. R04.1 should then specify the information-matched control, explicit resource accounting, all-attempt denominators and independent evaluator policy. Do not change AppGenome's version or add an evolutionary runtime before those reviews.

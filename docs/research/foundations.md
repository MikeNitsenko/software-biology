---
layout: default
title: Foundations of software evolution
---

<div class="eyebrow">Research note R01.1 / 2026-12-10 / Version 0.1</div>

# Software was evolving long before AI

<p class="lede">A critical map of software evolution, digital organisms and the limits of biological analogy. What changes when the variation operator is a coding agent?</p>

**Evidence status:** targeted exploratory literature review, not a systematic review or a new empirical study. This note separates published findings, conceptual arguments and our proposed research questions. It does not establish novelty.

## The problem is older than our terminology

The history of software evolution gives us a useful starting point and an uncomfortable constraint: we cannot claim to discover software evolution. Nor can we claim that comparing software to biological populations is new.

The potential contribution of Software Biology is narrower. We want to establish whether *explicit, implementation-independent inheritance information*, combined with bounded agent-assisted changes and independent evaluation, improves the adaptation of useful software. If ordinary specifications, tests and version control suffice, the new abstraction should be abandoned.

## 1. Evolution as continuing change

In 1980, Meir Lehman classified programs by their relationship to the problems and environments in which they operate. The research emphasized long-term change in systems embedded in a changing world. Maintenance was not simply an unfortunate consequence of a bad initial design. [L1]

Lehman and Ramil's 2003 retrospective refined this account around E-type systems and the empirical regularities observed in their evolution. [L2] This is not Darwinian population dynamics. The unit of observation is primarily an evolving software system and its development process.

**What we learn:** even if code generation becomes inexpensive, requirements, operating environments, human understanding and verification obligations can continue changing. AI may change the relative costs of adaptation, not eliminate the need to adapt.

**Counterevidence and scope.** Neamtiu, Xie and Chen tested the eight laws across 705 releases from nine open-source projects, representing 108 aggregate project-years. Only continuing change and continuing growth were supported in every sampled project; the results for other laws varied by project or operational definition. [L3] This is a reason to treat software evolution laws as empirically scoped rather than universal physical principles. It is not evidence that those two laws apply to every ephemeral application.

**Consequence for our research:** measure acceptance, regressions, maintenance effort and change cost directly. Neither lines of code nor number of versions is a sufficient proxy for adaptation.

## 2. The biological analogy is already a contested research question

In 2005, Davor Svetinovic and Michael Godfrey explicitly proposed parallels between biological and software evolution, including the distinction between change in an individual artifact and change across a software family. They discussed populations, phenotype and environmental pressures, and argued that purposeful human variation can still be studied using evolutionary concepts. Their paper is a position paper rather than an empirical demonstration. [L4, especially Sections 2–3]

Ladislav Samuelis challenged this analogy in 2012. His position stresses the difference between the processes represented by software and the human activity of deciding which model to implement. In particular, he disputes the suggestion that the source of variation and its incorporation into a population are unimportant. [L5, Section 3]

The disagreement matters more to us than the metaphor. An AI agent changes the machinery of variation. It does not eliminate the distinction between producing a candidate and determining what that candidate should accomplish.

Our response is to make these mechanisms explicit rather than settle the philosophical dispute by terminology:

- Who supplies the task and the acceptance criteria?
- What is the unit of inheritance: a source artifact, a semantic contract, an instance or a family?
- Which transformations produce descendants, and how is their provenance recorded?
- Who chooses which candidates are retained, and for what future use?
- Which constraints remain outside the authority of the candidate or the agent?

An artifact may change its behavior because its environment changed, without any modification to its source. An independently written program may satisfy the same contract without sharing lineage. Conversely, a direct fork may lose its parent's guarantees. These are distinctions to observe, not identities to impose by definition.

## 3. Evolution implemented as computation

Tierra, developed by Thomas Ray, represents a different kind of research. In his 1992 working paper, Ray reports experiments with self-replicating instruction sequences competing for virtual CPU time and memory. Mutation and resource competition gave rise to varied ecological interactions, including parasitic strategies. [L6]

Avida provided a platform for controlled experiments with evolving digital programs, configurable environments and detailed measurements. [L7] Lenski, Ofria, Pennock and Adami reported in 2003 that populations of digital organisms acquired complex logic functions through sequences of mutations. Previously acquired functions and some initially disadvantageous changes could contribute to later capabilities. [L8]

These are specific results in artificial-life systems. They do not show that business applications evolve usefully by replicating themselves, that human-defined software requirements are preserved, or that a separate semantic genome is beneficial.

**A methodological lesson:** record ancestors, transformations and outcomes, control resources, and compare independent runs. This makes historical dependence measurable. Do not infer a benefit from a single attractive evolutionary narrative.

**A safety and conceptual lesson:** reproductive success under virtual resource competition is different from usefulness to a software user. A policy that rewards replication can select for exploitation of the environment rather than satisfaction of intended requirements. Our work does not require autonomous replication or uncontrolled deployment.

## 4. Open-ended evolution is a separate question

Taylor et al. (2016) distinguish different possible meanings of open-ended evolution and separate observed evolutionary properties from mechanisms hypothesized to produce them. [L9] Dolson, Vostinar, Wiser and Ofria (2019) propose the MODES metrics for examining change, novelty, complexity and ecological potential; they demonstrate the metrics in specific evolutionary systems. [L10]

This suggests that a sustained improvement curve, a large population or a sequence of new artifacts is not by itself evidence of open-ended evolution.

Our current Playground models have finite state spaces or fixed roles. P002 compares two retention policies over three numerical traits. P003 compares staffing policies under resource constraints. Neither attempts to measure the emergence of qualitatively new types of software. Calling these demonstrations open-ended would confuse the question with the result.

## 5. Four meanings of software evolution

The following is our working taxonomy, not a taxonomy claimed by the cited authors. The mechanisms may coexist.

| Mode | Unit of observation | Variation | Retention or selection | Example |
|---|---|---|---|---|
| System maintenance | Versioned system | Intentional change | Review, deployment, continued use | E-type software |
| Population-based search | Candidate solution | Mutation, recombination, generation | External objective or acceptance evaluator | Evolutionary optimization |
| Digital evolution | Replicating instruction sequence | Heritable mutations | Differential reproduction under environmental rules | Tierra, Avida |
| Agent-assisted semantic adaptation (proposed focus) | Candidate artifact and explicit contract | Bounded agent-assisted modification | Independent tests, policy and human-directed retention | E001 proposal |

The fourth row is not claimed to be a new scientific category. The next literature iterations must compare it with genetic programming, search-based software engineering, program synthesis, automated repair, contracts, software product lines and recent agent-assisted development. It may be better understood as a combination of existing methods.

## 6. Operationalizing the analogy

Let a candidate be a tuple consisting of a versioned implementation, an inherited declaration, a state snapshot and a recorded environment. A transformation produces a candidate and a provenance edge; its output may be invalid. An evaluator, fixed independently of the transformation, applies task acceptance checks, preserved-contract checks and policy constraints. The environment and contract revisions must be recorded separately.

This is a proposed experimental notation. It does not require a biological interpretation or a new file format.

An important distinction follows: **inheritance of a declaration is not inheritance of behavior.** Copying a promise is easy. Verifying that the promise remains true is the costly part. Our AppGenome proposal should be assessed as an information representation, not a source of correctness or a mechanism of automatic enforcement.

| Hypothesis | Operational implication | Failure or competing explanation |
|---|---|---|
| H01 — Semantic heredity | Compare the proportion of all attempted modifications that satisfy fixed inherited contracts; report task acceptance separately | Conventional source, tests and specifications already preserve those properties |
| H02 — Cumulative adaptation | Compare sequential modifications with fresh starts under matched total resources | Earlier changes accumulate errors or irrelevant constraints |
| H05 — Genome efficiency | Compare cost per accepted change, including authoring and maintenance costs | Extra context, not genome structure, explains apparent gains |
| H06 — Invariant stability | Measure violations across a predetermined sequence of changes | Public tests are overfit or the evaluator misses regressions |
| H07 — Diversity advantage | Compare retained variants under held-out changes in requirements | A single maintained version and fresh generation suffice after archive costs |

H03 and H04 remain open and will receive more detailed baselines during the population and reuse reviews.

## 7. What would be a meaningful contribution?

A modest research contribution would be a reproducible finding that agents given a particular structured representation retain independently tested properties more reliably or at lower total cost than agents using an information-matched conventional description.

A stronger claim would require multiple independent application domains, different agents and task distributions, held-out evaluations, and evidence that the effect survives the expense of keeping the representation current. The research is valuable even if the effect is negative.

For E001, a two-arm comparison of ordinary engineering materials against the same materials plus a genome is insufficient to isolate structure. It measures a combined intervention: extra information and its representation. The protocol review (R04.1) should bring an information-matched plain-text arm into the main design before confirmatory trials, rather than treating it as an optional follow-up. This is a recommendation for review, not a frozen protocol amendment.

## 8. Source register and search limitations

The identifiers below also appear in the [source register](https://github.com/MikeNitsenko/software-biology/blob/main/research/literature/r01-1-sources.tsv). Access scope matters: an abstract supports narrower claims than a full methods review. No raw data were reanalyzed.

- **L1** — M. M. Lehman (1980), *Programs, life cycles, and laws of software evolution*, Proceedings of the IEEE 68(9), 1060–1076. [Publisher](https://ieeexplore.ieee.org/document/1456074). Abstract and indexed excerpts.
- **L2** — M. M. Lehman and J. F. Ramil (2003), *Software evolution—Background, theory, practice*, Information Processing Letters 88(1–2), 33–44. [DOI](https://doi.org/10.1016/S0020-0190(03)00382-X). Publisher abstract.
- **L3** — I. Neamtiu, G. Xie and J. Chen (2013; online 2011), *Towards a better understanding of software evolution: an empirical study on open-source software*, Journal of Software: Evolution and Process 25, 193–218. [DOI](https://doi.org/10.1002/smr.564). Abstract and indexed introductory excerpts.
- **L4** — D. Svetinovic and M. Godfrey (2005), *Software and Biological Evolution: Some Common Principles, Mechanisms, and a Definition*. [Author copy](https://plg.uwaterloo.ca/~migod/papers/2005/iwpse05.pdf). Position paper; extracted text, particularly Sections 2–3.
- **L5** — L. Samuelis (2012), *Notes on the Parallels Between Biological and Software Evolution*, BCI local proceedings, 129–132. [Proceedings](https://ceur-ws.org/Vol-920/) · [Paper](https://ceur-ws.org/Vol-920/p129-samuelis.pdf). Position paper; extracted text, especially Section 3.
- **L6** — T. S. Ray (1992), *Evolution, Ecology and Optimization of Digital Organisms*, Santa Fe Institute working paper 92-08-042. [Author publication register](https://tomray.me/pubs/) · [Working paper copy](https://homeostasis.scs.carleton.ca/~soma/adapsec/readings/tierra-92-08-042.pdf). Author abstract and indexed metadata; working paper status, not independent replication.
- **L7** — C. Ofria and C. O. Wilke (2004), *Avida: A Software Platform for Research in Computational Evolutionary Biology*, Artificial Life 10(2), 191–229. [DOI](https://doi.org/10.1162/106454604773563612). Abstract.
- **L8** — R. E. Lenski, C. Ofria, R. T. Pennock and C. Adami (2003), *The evolutionary origin of complex features*, Nature 423, 139–144. [DOI](https://doi.org/10.1038/nature01568). Publisher abstract and figure descriptions; full text subscription restricted in this review.
- **L9** — T. Taylor et al. (2016), *Open-Ended Evolution: Perspectives from the OEE Workshop in York*, Artificial Life 22(3), 408–423. [DOI](https://doi.org/10.1162/artl_a_00210) · [Author record](https://www.tim-taylor.com/paper-details/taylor2016openended.html). Workshop synthesis abstract.
- **L10** — E. L. Dolson, A. E. Vostinar, M. J. Wiser and C. Ofria (2019), *The MODES Toolbox: Measurements of Open-Ended Dynamics in Evolving Systems*, Artificial Life 25(1), 50–73. [DOI](https://doi.org/10.1162/artl_a_00280). Abstract and indexed introduction.

Searches on 2026-12-10 used public web queries for Lehman's laws, open-source empirical tests, Tierra, Avida, complex features, biological/software evolution parallels, and open-ended evolution metrics. The selection favored foundational and directly relevant primary or conceptual publications, including a dissenting position. It is purposive, English-language and incomplete; no exhaustive database search, duplicate screening, quality scoring, citation-network audit or meta-analysis was performed. Some full texts and PDF visual previews were inaccessible. A separate systematic or scoping review would need a registered search protocol and explicit selection criteria.

**Next:** [research plan](plan.html), R01.2 (evolutionary computation and open-endedness), R01.3 (existing engineering representations), and R04.1 (E001 protocol review). No hypothesis status is advanced by this literature note.

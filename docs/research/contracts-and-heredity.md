---
layout: default
title: Does software need a genome?
---

<div class="eyebrow">Research note R01.3 / 2026-12-10 / Version 0.1</div>

# Does software need a genome?

<p class="lede">Most of the proposed pieces already exist. What, if anything, is lost when we use ordinary engineering artifacts to carry intent across AI-assisted rewrites?</p>

**Evidence status:** targeted comparative literature review and design recommendation. Not a systematic review, interoperability implementation or empirical agent experiment. [R01.1](foundations.html) established prior art for the biological analogy; [R01.2](evolutionary-search.html) separated representation from search policy. Here we test the rationale for the representation itself.

## 1. The strongest objection to AppGenome

A program can already be described by requirements, contracts, API descriptions, schemas, feature models, tests, version-control history and deployment policies. Putting these in one JSON object does not create new semantics. Nor is the ability to retain intent across a rewrite a new problem.

The relevant question is whether a small, stable, explicitly scoped representation of inheritance obligations reduces the cost or failure rate of agent-assisted adaptation **relative to the best suitable existing artifacts**. The null position is that ordinary engineering is sufficient. A unified index might be useful even if a new specification language is not.

### Families and variability

FODA (1990) concerns common properties and differences among related systems [C01]. Software product-line engineering builds families using managed common assets [C02]. UVL supplies a textual representation for variability with Boolean, arithmetic and type constructs [C03]. These are direct precedents for our mutable traits, specialization and product-family questions. A family with planned variability is not the same experiment as discovering new variants under changing requirements; however, a feature model is an appropriate baseline when variability is known. Do not recreate its constraint language inside AppGenome.

### Contracts, substitution and refinement

Design by Contract makes behavioral obligations explicit using assertions [C04]. Liskov and Wing's behavioral subtyping concerns preserving properties promised by a supertype even when an implementation or representation differs [C05]. Abadi and Lamport's refinement mappings relate lower-level and higher-level state-machine descriptions under stated assumptions [C06]. This is a much stronger theoretical precedent than comparing code similarity.

For software descendants, the relevant relation is directional and scoped. A descendant may add functionality without invalidating a parent's guarantees. A descendant need not be a language-level subtype. A fork with common source is not necessarily a behavioral refinement. A completely independent implementation may meet the same contract without being a genealogical descendant.

Syntax-guided synthesis already separates correctness requirements from the space of allowable implementations [C07]. We should not claim that generating code from an implementation-independent specification is a novel mechanism. The practical challenge is the expense of formalizing the right properties and keeping them aligned with user intent.

### Requirements traceability

Gotel and Finkelstein's empirical study distinguishes tracing the origins of requirements from tracing their downstream realization [C08]. This matters for AI-generated software: a durable statement of intent can still drift if nobody records why it was adopted or who may revise it. A stable requirement ID and a revision history are not novel on their own. They could nevertheless be useful experimental controls.

## 2. A field-by-field audit of AppGenome 0.1

The table maps every field in our published minimal example to plausible existing engineering representations. This is a conceptual crosswalk, not a claim of lossless automatic conversion.

| Existing field | Existing mechanism | Recommendation |
|---|---|---|
| schema_version | Versioned schema and compatibility policy | Retain only as representation metadata |
| id | Repository/artifact identifiers, application IDs | Distinguish logical app identity from immutable revision and instance identity |
| purpose | Requirements, product specifications, rationale and goals | Reference authoritative intent; avoid duplicate descriptions |
| capabilities | API descriptions, feature models and requirements | Reference stable identifiers and interface contracts |
| invariants | Design by Contract, formal properties, independent tests | Reference explicit obligations; do not invent a second assertion language |
| mutable_traits | Feature-model variability constraints, change policy | Use existing variability models where applicable; explicit owner-approved scope otherwise |
| state_schema | JSON Schema, domain/database schemas | Reference shape and migration contract separately |
| permissions | External authorization and policy-as-code | Record requested or required limits; never grant authority |
| lineage | Git ancestry, PROV-DM, build attestations | Reference verifiable history; distinguish derivation from compatibility |

JSON Schema can constrain the shape of a state snapshot [C09], but a structurally valid empty array cannot establish that historical orders were retained. An OpenAPI description can state a service interface and its semantics [C10]; merely validating the description does not prove the running service fulfills every behavioral requirement.

PROV-DM models derivations, activities and responsible agents [C11]. SLSA build provenance records how artifacts were produced, within its trust model [C12]. Neither a parent hash nor a valid build attestation alone proves behavioral preservation. Open Policy Agent illustrates how a policy decision is separate from enforcement at the application or harness [C13]. A candidate's editable permissions field must not substitute for independently enforced authorization.

We currently have no demonstrated irreducible field. The possible contribution is a **change protocol and compact index of existing obligations**, not a universal replacement for their underlying languages.

## 3. A concrete counterexample: the Mars pizza tracker

Use the original P004/E001 domain: a tracker of completed orders. The original state is a set of case-sensitive IDs; completing a duplicate must not increment its score. The tracker has an initial state containing A and b.

An ordinary engineering package can express the same intent as AppGenome:

- Requirements describe the goal and unique-order rule, give it a stable ID and identify its owner.
- A contract specifies the allowed transition from an existing set to its union with the newly completed ID, and the score as the size of that set.
- A schema restricts snapshots to arrays of distinct strings; a migration obligation requires preservation of the actual IDs from the original instance.
- A change request permits storage or UI changes but not relaxing the contract.
- An external policy prohibits network access; provenance records the original revision and transformation.

A hypothetical Map rewrite may satisfy all of these. A List that counts duplicates can violate the contract despite identical metadata. A correct new instance with empty records is a distinct instance, not necessarily a behavioral regression. A declared permission change can be invalid under the external policy even when all functional checks pass.

There is no need for AppGenome to express any of those examples. What could help is the agent's ability to locate and retain the relevant obligations reliably, without repeating irrelevant context. See the [paired illustrative representations](https://github.com/MikeNitsenko/software-biology/tree/main/research/examples/r01-3) for a small semantic content audit; these examples are public teaching material and must not be used as held-out benchmark tasks.

## 4. Modern competition: spec-driven agent development

GitHub Spec Kit already organizes agent work around specifications, plans, tasks and implementation/convergence checks. Its documentation explicitly discusses alternative policies for persisting specifications, rather than imposing one maintenance approach [C14]. This is a much stronger practical comparator than an unstructured README alone. It is a workflow toolkit, not proof that structured specs improve every agent task.

A retrieved August 2026 SpecMine preprint describes a large corpus of specification artifacts and PR changes linking them to implementations [C17]. This suggests a possible observational source for specification maintenance and drift. It does not establish causality. The accessible early text and later index records for the same arXiv identifier have different titles/authors; the later version was not accessible in this review. We use only claims from the retrieved initial text, and do not combine findings or authors across versions.

Two recent agent studies point in different directions.

**Context can hurt.** Gloaguen et al. evaluate repository-level context files across coding agents, both on existing SWE-bench tasks and on a new benchmark of repository issues [C15]. Their retrieved early text reports no general benefit from the extra instructions and inference cost increases exceeding 20%; the author workshop record summarizes the result as no improvement in task success. The exact success-rate wording differs across retrieved versions. We do not collapse them into a single effect estimate. This is counterevidence to the assumption that any extra structured documentation helps. It is not a direct comparison of AppGenome and an information-matched contract document.

**Explicit contracts can help a different task.** Tufano et al. use a contract-writing stage before generating tests, evaluated against 90 historical production bugs [C16]. At five runs, they report a 63.2% bug-detection rate for the spec-driven agent, 9.8 percentage points above baseline, and higher branch coverage. This is test generation, not implementation migration or heredity. The intervention includes an extra reasoning stage; their qualitative assessments also use an LLM judge. It does not isolate the effect of document structure or establish cost-effectiveness of our proposal.

Together these results motivate minimal, relevant context, independent checks and strict cost accounting. They do not justify either adopting or abandoning a genome without the relevant comparison.

## 5. Recommended research direction: an inheritance profile, not a new language

Do not change AppGenome 0.1 yet. For R03.1, examine the following minimal profile as a proposal, not a schema release:

| Concern | Candidate approach |
|---|---|
| Which properties survive? | Stable IDs referencing authoritative contracts at explicit revisions |
| What may change? | Task-specific scope and owner-approved policy |
| Which instance is being adapted? | Separate state identity, migration mapping and preservation conditions |
| What was actually changed? | Parent and output revision plus transformation/provenance record |
| What has been verified? | Independent evaluator identity, scope, result and resource cost |

Separate three artifacts conceptually: an **inheritance manifest** that states obligations, a **transformation request** that authorizes a bounded change, and an **evaluation record** that reports evidence. The candidate may propose a change but cannot approve it, alter its evaluator, or grant new permissions.

This separation is a design recommendation, not a new theorem. Existing artifacts may already implement it sufficiently. Avoid copying every specification, test or provenance record into the manifest. Prefer links pinned to immutable revisions. A reference that cannot be resolved is missing evidence, not a successful check.

## 6. Formal distinction to carry into R02.1

Let C be a fixed set of obligations for an initial implementation P under an environment E. A new task T proposes permitted changes, and a transformation produces P'. Let A be an independently controlled evaluator for C and T. Its observations are evidence about the tested subset of behavior. For an existing instance, define an explicit relation M between original and migrated state; preserving data shape does not establish M. A provenance relation records P' derived from P and is logically independent of whether A accepts P'.

If every relevant behavior of P' can be shown to refine the specified behavior under the stated abstraction and assumptions, we may have a formal refinement result in that scope. In the ordinary agent benchmark, we only have finite tests. Use **tested contract preservation**, not semantic equivalence, to describe a pass. General behavioral equivalence is not something the manifest can certify.

## 7. Consequences for E001

Keep three arms under one fixed agent workflow:

- A: source, ordinary README, public tests and the same task/operating instructions.
- B: identical materials plus a concise, well-organized conventional requirements/contract document.
- C: identical materials plus AppGenome encoding the same additional facts and scope as B.

B must be a strong comparator, not deliberately inconvenient prose. Match semantic content using a fact inventory reviewed before the trial, including preconditions, state obligations and change permissions. Avoid hidden extra hints in field names, examples or evaluator links. Keep document placement, read availability, task instructions and tool permissions equivalent. Measure actual prompt and tool tokens; do not pad to artificial equal lengths. If structure provides indexing or machine consumption beyond presentation, study that mechanism separately rather than silently giving one arm more tools.

Estimate C versus B as the representation contrast; B versus A as the extra-information contrast; C versus A as the combined intervention. Use an independent evaluator for all attempted modifications, not only selected survivors. Count preparation, review, maintenance and execution costs. Report regressions and critical policy violations separately. Pre-specify analysis and thresholds in R04.1 before trials.

The proposed decision is explicit: if C does not offer practical benefit over B in the evaluated scope, do not invest in a dedicated schema or runtime on the basis of that result. If B and C both improve on A, retain the useful information and choose the simplest adequate representation. If the data are too uncertain to distinguish the approaches, report an inconclusive result rather than declaring equivalence. A broader SDD workflow comparison and a multi-generation drift study may be worthwhile later, but should not be bundled into this initial representation experiment.

## 8. Sources and limitations

Search date: December 10, 2026. Purposive queries covered product lines, variability languages, contracts, behavioral subtyping, refinement, synthesis, requirements traceability, JSON Schema, API description, provenance, policy enforcement, and modern specification-driven agent studies. We used public abstracts, institutional records, specification text and selected accessible HTML passages. No full systematic search, data reanalysis, formal proof or conversion testing was performed. Tool documentation describes capabilities, not experimental effect sizes. The recent studies are version-sensitive; the conflicting SpecMine index metadata and AGENTS.md abstract wording are recorded rather than silently reconciled.

- **C01** — Kang et al. (1990-11-01), [Feature-Oriented Domain Analysis (FODA) Feasibility Study](https://www.sei.cmu.edu/library/feature-oriented-domain-analysis-foda-feasibility-study/). technical report; access: SEI abstract.
- **C02** — Clements and Northrop (2001-08-20), [Software Product Lines: Practices and Patterns](https://www.sei.cmu.edu/library/software-product-lines-practices-and-patterns/). research/practice book; access: SEI abstract and publisher description.
- **C03** — Benavides et al. (2025), [UVL: Feature modelling with the Universal Variability Language](https://doi.org/10.1016/j.jss.2024.112326). journal paper; access: publisher abstract; journal issue July 2025.
- **C04** — Bertrand Meyer (1992-10), [Applying 'design by contract'](https://doi.org/10.1109/2.161279). journal paper; access: publisher abstract.
- **C05** — Barbara H. Liskov and Jeannette M. Wing (1994-11), [A Behavioral Notion of Subtyping](https://www.cs.cmu.edu/Groups/venari/subtype-toplas.html). journal paper; access: author abstract; DOI 10.1145/197320.197383.
- **C06** — Martin Abadi and Leslie Lamport (1988-07), [The Existence of Refinement Mappings](https://www.microsoft.com/en-us/research/publication/the-existence-of-refinement-mappings/). conference theory paper; access: author/institution abstract.
- **C07** — Rajeev Alur et al. (2013-10), [Syntax-guided synthesis](https://dspace.mit.edu/entities/publication/bf74e326-5c4c-4a29-867a-cb0bd67fcc9f). conference research paper; access: institutional abstract.
- **C08** — Orlena Gotel and Anthony Finkelstein (1994), [An analysis of the requirements traceability problem](https://discovery.ucl.ac.uk/id/eprint/749/). conference empirical paper; access: repository abstract.
- **C09** — JSON Schema contributors (draft 2020-12), [JSON Schema Validation: A Vocabulary for Structural Validation of JSON](https://json-schema.org/draft/2020-12/json-schema-validation). specification; access: normative text sections 1–3.
- **C10** — OpenAPI Initiative (2024-10-24), [OpenAPI Specification 3.1.1](https://spec.openapis.org/oas/v3.1.1.html). specification; access: normative sections 2–4.
- **C11** — W3C PROV Working Group (2013-04-30), [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/). W3C Recommendation; access: abstract and conceptual model.
- **C12** — SLSA contributors (v1.2), [Build: Provenance](https://slsa.dev/spec/v1.2/build-provenance). approved specification; access: specification purpose, model and parsing rules.
- **C13** — Open Policy Agent (accessed 2026-12-10), [How to Deploy OPA](https://www.openpolicyagent.org/docs/deploy). tool documentation; access: official documentation.
- **C14** — GitHub (accessed 2026-12-10), [Spec Kit: Spec Persistence Models](https://github.github.com/spec-kit/). tool documentation; access: official workflow docs and spec-persistence.md at main.
- **C15** — Thibaud Gloaguen et al. (2026-02-12), [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/abs/2602.11988). preprint / ICLR workshop; access: retrieved early HTML abstract and introduction; author workshop record https://www.sri.inf.ethz.ch/publications/gloaguen2026agentsmd.
- **C16** — Michele Tufano et al. (2026-08-17), [Grounding AI Agents in Contracts: An Empirical Evaluation of Spec-Driven Test Generation](https://arxiv.org/abs/2608.17177). conference workshop paper / preprint; access: retrieved HTML sections 1, 4.4 and 5.1; publisher DOI 10.1145/3842652.3843195.
- **C17** — Shyam Agarwal and Bogdan Vasilescu (2026-08-25), [SpecMine: A Large-Scale Corpus of Spec-Driven Development Artifacts](https://arxiv.org/abs/2608.25202). preprint initial text; access: retrieved initial HTML sections I-A and I-B; later indexed title/authors differ; later version not verified.

[Machine-readable source register](https://github.com/MikeNitsenko/software-biology/blob/main/research/literature/r01-3-sources.tsv).

**Next:** formal vocabulary in R02.1, minimal representation decision in R03.1, and review of the three-arm experimental design in R04.1. No AppGenome version or hypothesis status changes are warranted on this review alone.

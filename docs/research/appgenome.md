---
layout: default
title: AppGenome draft
---

# AppGenome 0.1

*Experimental representation · Not a standard*

A genome is a structured description of the properties intended to survive a change of implementation. We distinguish purpose (why), heritable contracts (what), phenotype (how), state (instance data), and environment (execution conditions). Provenance records derivation, not equivalence.

An application may be reimplemented without preserving all of its behavior. A passing finite test suite is evidence of compatibility in scope, not proof of semantic equivalence.

## Minimal example

```json
{
  "schema_version": "0.1",
  "id": "mars-pizza",
  "purpose": "Track completed pizza orders",
  "capabilities": ["complete_order", "get_score"],
  "invariants": ["score_nonnegative", "no_duplicate_order_credit"],
  "mutable_traits": ["presentation", "implementation"],
  "state_schema": {"completed_orders": "unique string IDs"},
  "permissions": {"network": false},
  "lineage": {"parents": []}
}
```

The machine-readable example used in E001 lives beside its fixture. The fixture does not derive assertions from the genome. The evaluator is external to the genome; declarations are not enforcement. Actual runtime isolation must be provided separately.

<div class="playground-feature"><span class="eyebrow">Try it yourself / P004</span><h2>Can a descendant keep its promises?</h2><p>Run the same independent behavioral and migration tests against four hand-written variants. See how declarations and observed outcomes can diverge.</p><a class="play-button" href="{{ '/playground/appgenome-explorer.html' | relative_url }}">Open AppGenome Explorer →</a></div>

## Compare with existing approaches

The [R01.3 literature review](contracts-and-heredity.html) maps the draft fields to existing contracts, feature models, schemas, provenance and policies. A new format is not assumed to be necessary; a minimal reference profile is a candidate for study, not an approved revision of 0.1.

## Open questions

- Which fields add information beyond a README and test suite?
- Can requirements be represented compactly without hiding ambiguity?
- Which properties should be immutable, and who can approve changes?
- How should state compatibility and cross-language implementations be assessed?
- What provenance and licensing information is necessary for safe reuse?

Do not standardize a format until evidence demonstrates a recurring need.

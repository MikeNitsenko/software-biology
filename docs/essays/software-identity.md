---
layout: default
title: The Ship of Theseus, but made of software
---

<div class="eyebrow">Essay 02 / Identity and heredity / 2026-12-10</div>

# The Ship of Theseus, but made of software

<p class="lede">If an AI replaces every line of an application, can it still be the same application?</p>

Consider a small app used to organize tennis matches. It started as a web page. Over time, someone replaces its matching algorithm, redesigns its interface, moves it to a different database and finally rewrites it in a different programming language.

The players still use it to arrange matches. Their records remain intact. Nobody gets assigned to two courts at the same time. The organizer still confirms the final pairings.

Is the original program gone?

The classical Ship of Theseus asks whether an object remains itself as its material parts are replaced. Software makes that question strangely practical. Unlike a wooden ship, a program can be copied, branched and rewritten while several versions coexist.

Now suppose we create a second app from the same source, with a fresh database. Is it the same program? It may be the same implementation but a different instance. Conversely, two implementations may share the same behavior for a particular set of inputs. They need not share the same source code.

<div class="playground-feature"><span class="eyebrow">Try it yourself / P001</span><h2>Where would you draw the line?</h2><p>Change the artifact and compare five definitions of identity in our interactive model.</p><a class="play-button" href="{{ '/playground/ship-of-theseus.html' | relative_url }}">Open the Ship of Theseus →</a></div>

## Identity is not one thing

There are at least four different notions of sameness:

| Kind of identity | Question |
|---|---|
| Artifact identity | Are these the same exact bytes, dependencies and build? |
| Lineage identity | Did one version derive from the other? |
| Behavioral compatibility | Do they preserve a specified set of observable properties? |
| Instance continuity | Do they preserve the same state, permissions and history? |

None automatically implies the others. A copied program can violate a contract after one edit. An independently implemented program can satisfy the same contract without common ancestry. A new instance can share code while containing unrelated data.

This is why treating source code as digital DNA is both useful and insufficient. Source code is heritable information, but it does not explain which properties matter to a user, which differences are permitted, or which behavior must never change.

## The genome as an explicit inheritance contract

AppGenome is our provisional name for a research question: can a compact, structured description of heritable properties help an agent change software without breaking what matters?

A candidate representation distinguishes:

- **Telos** — the human-defined purpose of the application.
- **Genome** — descriptions of capabilities, contracts and constraints intended to survive a change.
- **Phenotype** — the concrete implementation and its observed behavior.
- **State** — the individual instance's data and accumulated history.
- **Environment** — the dependencies, resources and conditions under which the artifact runs.
- **Lineage** — evidence of derivation, including parent versions and transformations.

<div class="concept-flow"><div><strong>Purpose</strong><small>Why it exists</small></div><span aria-hidden="true">→</span><div><strong>Genome</strong><small>What must survive</small></div><span aria-hidden="true">→</span><div><strong>Implementation</strong><small>How it works</small></div></div>

Imagine asking an agent to rewrite our tennis app so it works offline. The agent can change the UI, storage and scheduling algorithm, but the obligation to avoid double bookings survives. If offline operation makes shared confirmation impossible, the agent must surface the conflict rather than quietly redefine the application.

Here is an illustrative description, not an approved AppGenome schema:

```yaml
purpose: organize recreational tennis matches
inherit:
  capabilities: [collect_availability, match_players]
  invariants: [no_double_booking, explicit_confirmation]
changeable:
  - visual_design
  - matching_algorithm
  - storage_backend
state:
  preserve: [players, confirmations, match_history]
```

The description is not enforcement. Independent tests, migration checks and runtime permissions would still be needed.

## Is code disposable?

There is a tempting claim: once models can write software cheaply, we might only need to preserve its meaning. Code could become a replaceable expression of a semantic specification.

But meaning is hard to capture. Error handling, timing, accessibility, privacy guarantees, performance, and countless tacit expectations can be absent from a short specification. A finite test suite cannot establish equivalence for arbitrary programs. Reproducing an exact version also requires its implementation, dependencies and environment. A prompt alone does not guarantee identical regeneration.

A more modest hypothesis is that *some* valuable properties can be made explicit, inherited and checked across rewrites. For others, the source remains the best available description.

Ordinary engineering has long used contracts, tests, schemas and specification languages. A new format must therefore compete against those tools — including a plain-language document with the same information. If it merely moves existing requirements into YAML, it may add maintenance cost without providing any new capability.

## An experiment, not a standard

Our [first experimental protocol](../lab.html) proposes comparing the same agent and engineering materials with and without a structured genome, using held-out acceptance checks. A follow-up information-matched comparison would isolate whether structure, rather than additional information, contributes to any benefit.

If this work fails to improve the cost or reliability of change, we should simplify AppGenome or discard it.

What survives a rewrite may ultimately be a contract between people rather than a property of the code itself. That is why software identity is not just a technical question. It is also a question of what people have reason to expect from their tools.

[Back to essays](./) · [Read the AppGenome draft](../research/appgenome.html)

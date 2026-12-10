---
layout: default
title: Should we cultivate software or let it evolve?
---

<div class="eyebrow">Essay 04 / Philosophy and governance / 2026-12-10</div>

# Should we cultivate software or let it evolve?

<p class="lede">Even if we can organize software evolution, it does not follow that we should.</p>

Imagine a world in which programs are cheap to create, can be changed by agents, and can be combined with other programs. We could respond by creating infrastructure for their unrestricted spread. We could also choose to keep every change tightly supervised. Between these extremes is a more interesting question: which parts of the process should be autonomous, and which should remain under human authority?

## Three environments

**The laboratory.** A controlled setting. Candidates are created under a fixed budget, evaluated independently, and discarded or archived. No candidate can deploy itself or change the conditions of its evaluation. The goal is knowledge, not survival.

**The garden.** A cultivated setting. People decide what they want to grow, allow variations, preserve useful diversity, and remove unwanted artifacts. Agents can suggest and implement changes, but the surrounding rules remain human-governed. The goal is usefulness over time.

**The wilderness.** An uncontrolled setting. Programs compete for users, computation, money or visibility, with little oversight. There is no reason to expect the winners to align with human welfare. The goal, if any, is set by the effective incentives.

These are proposed design metaphors, not stages that every system must pass through. We do not propose building the wilderness.

## Survival is not value

Evolution is not a moral principle. A program that spreads widely need not be helpful. A service that maximizes engagement need not improve a person's life. A system that earns a large budget may simply have discovered a profitable form of manipulation.

Even apparently reasonable engineering measures can fail when turned into objectives.

| Selection pressure | A possible failure |
|---|---|
| More descendants | Low-quality duplicates and spam |
| More time spent | Manipulative design |
| Lower compute cost | Lost accuracy or reliability |
| More features | Unnecessary complexity |
| Higher test score | Optimization to the tests rather than the task |

This is related to Goodhart's law: a proxy can lose its value as a measure when heavily optimized. Our response should not be to invent a more elaborate single score. We should separate hard constraints from context-dependent preferences, retain trade-offs, and allow independent human judgment.

<div class="pullquote">An application has no entitlement to reproduce, acquire resources, or expand its permissions simply because it can.</div>

## Who defines the purpose?

The purpose of a tool should not be confused with a drive for self-preservation. A scheduling program exists to help its users schedule. If it no longer serves that purpose, retiring it is a legitimate outcome, not a failure of the ecosystem.

A human owner can authorize a bounded change: improve scheduling, retain records, and stay within an agreed budget. The program cannot decide that acquiring broader access is necessary to its continued existence. The rules for permission, evaluation and deployment must lie outside the part being modified.

This principle applies to the development agents as well. An agent may propose a new policy but should not grant itself the ability to approve it. Evaluation should be independent of the candidate. Access to the outside world must be explicit, revocable and minimal.

## The overlooked lifecycle: ending things

If creating software becomes easy, deleting it becomes more important. Every temporary application can leave behind credentials, data, public links, subscriptions and resources.

A thoughtful lifecycle therefore distinguishes an artifact's retirement from the destruction of records people need to preserve. It asks what must be exported, who may retain it, when permissions should expire, and how to verify cleanup.

Software ecology without decomposition risks becoming software accumulation. The environmental metaphor is helpful here because it reminds us that a system is not sustainable merely because it can produce more things.

<div class="playground-feature"><span class="eyebrow">Try it yourself / P003</span><h2>Can a garden sustain itself?</h2><p>Compare lifecycle policies with limited compute and storage. See how building, validation and retirement compete for resources.</p><a class="play-button" href="{{ '/playground/software-garden.html' | relative_url }}">Enter the garden →</a></div>

## The smallest useful garden

We can begin with a few hand-written applications, a bounded agent-assisted modification task, independent tests and human review. The project does not need autonomous replication, a public marketplace, a new runtime, or permission to alter production systems.

The [Evolution Lab](../lab.html) starts with a deterministic toy fixture and a proposed controlled agent study. The [manifesto](../manifesto.html) sets explicit constraints. Neither is a demonstration of autonomous evolution.

The important test is not whether we can make digital systems look biological. It is whether the proposed mechanisms improve human-directed engineering under realistic constraints.

If they do not, there is nothing to cultivate. If they do, we can keep the smallest mechanisms that work and discard the rest.

[Back to essays](./) · [Read the manifesto](../manifesto.html)

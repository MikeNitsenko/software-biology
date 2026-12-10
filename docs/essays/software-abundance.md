---
layout: default
title: When software stops being scarce
---

<div class="eyebrow">Essay 01 / Economics and culture / 2026-12-10</div>

# When software stops being scarce

<p class="lede">We have spent decades learning how to build software efficiently. What happens when the act of building is no longer the expensive part?</p>

Imagine five friends trying to organize a tennis match. They need to collect availability, choose a time, pair players, and remember who has confirmed. Today they might search for a scheduling app, create a group poll, or assemble a spreadsheet. Each tool brings its own model of how a group ought to behave.

Now imagine that one of them asks an AI to make exactly the tool the group needs. It appears in the conversation as a small interactive object. The group uses it on Saturday. On Sunday the interface is no longer needed. The result — who played, the score, the expenses they agreed to share — may still matter.

Nobody set out to start a software company. Nobody wanted to become a developer. Software was simply a side effect of an intention.

## An application as a message

A message can convey a statement, a photograph can convey a scene, and an application can convey a rule or a shared activity. An invitation to play a game can contain the game itself. A request to choose a restaurant can contain the group's decision process. A birthday invitation might be an interactive story that only exists for one evening.

We call this possibility *ephemeral software*. It need not be useless or unreliable because it is temporary. Its lifetime should correspond to the lifetime of the problem.

In August 2025, Anish Acharya described [Disposable Software](https://a16z.com/disposable-software/) as a consequence of changing development economics. His examples include small games and a family photo-sharing app that would have been difficult to justify under conventional development costs. This is a market thesis with examples, not a measurement of how widespread disposable software has become.

<div class="pullquote">What if the natural unit of software is no longer a product, but an interaction?</div>

There is an important technical difference between a temporary interface and temporary information. The interface for settling a shared trip can disappear. The amounts owed, receipts and agreements may need to remain. A later application should be able to interpret those records without reconstructing their meaning from screenshots.

This suggests a distinction:

| Disposable | Durable |
|---|---|
| Interface for one situation | User-owned state and history |
| A particular implementation | Validated contracts and semantic meaning |
| A temporary room | Participant permissions and necessary records |
| A generated view | The provenance of its underlying information |

Not every application should be disposable. A payment ledger, a medical system or an emergency control system requires much stronger continuity and validation. The hypothesis is that a growing class of low-risk interfaces may benefit from a much shorter life.

## A fork without a developer

On December 9, 2026, Anthropic [announced Explore](https://claude.com/resources/articles/explore-artifacts), a beta catalog for discovering and adapting Claude artifacts. Its *Make your own* action creates a separate version that a user can modify through conversation. According to the [official help documentation](https://support.claude.com/en/articles/18944521-use-explore-to-find-and-make-your-own-artifacts), a copy from the public catalog does not inherit saved data.

This is a concrete example of something previously associated with developers: forking an application. A person can begin with a useful artifact and change it instead of starting from nothing.

It does not establish that the resulting variants form an evolutionary ecosystem. Nor does it establish interoperability between platforms, semantic equivalence, or the ability to carry state across arbitrary rewrites. It does make those questions less abstract.

The familiar distinction between author and consumer begins to blur. A person can consume one version, become the author of another, and share it under the platform's rules. A single artifact may give rise to many personal versions.

## What becomes scarce?

The cost of generating code is not the total cost of software. There are still costs of running it, understanding it, maintaining data, verifying correctness, defending boundaries and obtaining trust. It is possible that cheap generation increases these costs by increasing the number of artifacts that must be managed.

If this happens, the important question is not how to generate the next million programs. It is how to decide which programs are useful, which can be trusted, what should survive a rewrite and when a temporary application should be retired.

One possible response is an infrastructure of shared behavior, provenance, portable state and independent verification. Another is that ordinary databases, contracts, version control and tests will be sufficient. We should not invent a new layer until we can show why the old ones fail.

## Questions worth testing

- Can an agent reuse an existing small application more reliably or cheaply than generating one from scratch?
- Can user state survive the replacement of a generated interface?
- Does explicit provenance improve a user's ability to trust or reject a derivative artifact?
- What is the full lifecycle cost of a short-lived application, including cleanup and verification?

These are research questions, not predictions. They connect software abundance to [AppGenome](software-identity.html), [population-based development](software-populations.html), and the [Software Garden](software-garden.html).

[Back to essays](./)

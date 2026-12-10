---
layout: default
title: What if software comes in species?
---

<div class="eyebrow">Essay 03 / Evolution and selection / 2026-12-10</div>

# What if software comes in species?

<p class="lede">Instead of seeking one perfect application, imagine preserving a family of useful, related alternatives.</p>

A capybara runs a chaotic pizza restaurant on Mars. This is the seed of a hypothetical small browser game. Customers arrive, the chef fulfills orders, and the game awards points.

Someone makes an underwater sushi version. Another adds two-player cooperation. A third turns the game into a mathematical puzzle. They are not simply different themes. Each derivative may preserve some mechanics and change others.

Now ask an agent to build a game for four friends with unreliable internet. Which ancestor should it use? The most popular version may be the wrong starting point. A simple offline branch might be better suited to the new environment than a feature-rich multiplayer branch.

<div class="family-tree" role="img" aria-label="An illustrative family tree: Mars Pizza gives rise to Ocean Sushi, Co-op Pizza and a Puzzle variant. Co-op Pizza and Puzzle inform an offline group game."><div class="family-root">Mars Pizza<br><small>Seed artifact</small></div><div class="family-branches"><div>Ocean Sushi<small>New setting</small></div><div>Co-op Pizza<small>New interaction</small></div><div>Pizza Puzzle<small>New rules</small></div></div><div class="family-root family-child">Offline Group Game<br><small>Selected and recombined traits</small></div></div>

This toy example is a thought experiment, not a generated game or experimental outcome.

## Variation, inheritance, selection

Biological evolution does not require a conscious designer of every trait. Its central logic involves heritable variation and differences in reproductive success. Software does not need to be alive for an engineered process to exhibit some of that logic.

In software, a parent could be a versioned artifact; a mutation could be an AI-assisted edit; inheritance could be preservation of behavior and provenance; and selection could be an external decision based on tests and usefulness.

But the analogy has limits. A software fork is often intentional. It can preserve exact information and acquire changes from unrelated projects. A user chooses whether to create a derivative, rather than being forced to participate in a biological struggle for survival.

It may be closer to artificial selection, with occasional horizontal transfer, than to natural selection. The vocabulary should illuminate specific mechanisms rather than disguise ordinary code reuse.

## Why keep the losers?

An optimization loop normally attempts to find the best answer to a defined problem. Once it finds a winner, intermediate candidates can look like waste.

But a new environment can reverse yesterday's ordering. A highly optimized cloud implementation may be useless during a network outage. A more conservative variant may be preferable where privacy matters. A small experimental branch may contain a capability that becomes valuable years later.

This gives us a reason to investigate *diversity*, not just maximum fitness. Different variants may occupy different niches. The benefit is conditional: maintaining a population is costly, and many archived variants will never be useful again.

The key comparison is between a diverse archive and simpler alternatives. Give each the same resource budget, expose both to a later change in requirements, and measure accepted outcomes. If a single well-maintained implementation plus fresh generation adapts just as well, there is little reason to manage populations.

<div class="playground-feature"><span class="eyebrow">Try it yourself / P002</span><h2>Does diversity pay for itself?</h2><p>Compare two selection strategies in a reproducible toy model. Change the environment and the cost of retaining alternatives.</p><a class="play-button" href="{{ '/playground/software-populations.html' | relative_url }}">Explore the simulation →</a></div>

## From evolution to ecology

A richer possibility is that programs inherit capabilities from unrelated programs. The tennis organizer borrows voting from a group travel tool and a ranking mechanism from a game. It is not necessary to copy the entire applications to inherit their useful behavior.

A future software ecology might consist of independent capabilities that specialize, interact, and are assembled into temporary applications. Some produce information, others validate it, others manage state, and others clean up obsolete resources.

None of these ideas is entirely new. Libraries, packages, product families and service composition already support reuse. What changes with AI is potentially the speed and flexibility of composing and modifying them.

Google DeepMind's [AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) (2025) illustrates automated candidate generation and evaluation in algorithm discovery. The [Open-Endedness is Essential for Artificial Superhuman Intelligence](https://proceedings.mlr.press/v235/hughes24a.html) position paper (2024) asks how systems might keep producing novel and learnable outcomes. These works motivate our questions; neither demonstrates that an ecosystem of everyday AI-generated apps will sustain open-ended evolution.

## When is evolution worth the overhead?

We should distinguish a sequence of edits from a population-based process, and both from open-ended evolution. A finite benchmark in which candidates improve under fixed tests does not establish the latter.

Our proposed research agenda asks whether explicit inheritance helps preserve properties, whether recombination saves effort, whether diversity provides resilience under changed requirements, and whether benefits survive the cost of managing an archive.

There is no need to create a new evolutionary framework until ordinary Git, existing test infrastructure and simple search provide a convincing baseline. The strongest outcome of this research may be a small improvement to conventional development rather than a new paradigm.

[Back to essays](./) · [Read the research hypotheses](../research/)

---
layout: default
title: Software populations
---

<div class="eyebrow">P002 / Interactive computational model</div>

# Is the best application worth keeping?

<p class="lede">Two teams have the same development budget. One keeps its current winner. The other preserves specialists. Change the environment and discover whether diversity pays for itself.</p>

Imagine a family of applications that can trade efficiency, privacy and functionality against one another. A cloud-first application may excel today and become a poor choice tomorrow when a customer requires offline operation. Should we keep alternative implementations even when they are not currently useful?

<div id="population-lab" class="pop-lab">
  <noscript><p>Enable JavaScript to run this model. Its rules and limitations are described below.</p></noscript>
  <div class="pop-panel">
    <span class="eyebrow">01 / Configure the environment</span>
    <h2>Choose what matters</h2>
    <div class="pop-controls">
      <label>Environment<select id="pop-env"><option value="efficiency">Resource pressure · efficiency</option><option value="privacy">Privacy-first</option><option value="features">Feature-rich</option><option value="balanced">Balanced needs</option></select></label>
      <label>Mutation size<select id="pop-mutation"><option value="1">1 · incremental</option><option value="2" selected>2 · moderate</option><option value="4">4 · large changes</option></select></label>
      <label>Archive cost / extra variant<select id="pop-cost"><option value="0">0 points</option><option value="3" selected>3 points</option><option value="10">10 points</option><option value="20">20 points</option></select></label>
      <label>Seed<input id="pop-seed" type="number" min="0" max="4294967295" step="1" value="42" /></label>
    </div>
    <p class="pop-caption">Changing the environment or archive cost re-evaluates the current candidates without generating new ones. Mutation size applies to future generations. The seed takes effect on reset.</p>
    <div class="pop-buttons"><button id="pop-reset" type="button">Reset with seed</button><button id="pop-step" type="button">Next generation</button><button id="pop-run" type="button">Run 10 generations</button></div>
    <p id="pop-status" role="status" aria-live="polite">Generation 0 · 0 mutations per strategy</p>
    <p id="pop-shift" class="pop-caption">No environment change yet.</p>
  </div>
  <div class="pop-compare">
    <section class="pop-panel" aria-labelledby="champion-title"><span class="eyebrow">Strategy A</span><h2 id="champion-title">Keep the winner</h2><p class="pop-caption">Keep just the highest scoring candidate in the current environment.</p><div id="pop-a"></div></section>
    <section class="pop-panel" aria-labelledby="archive-title"><span class="eyebrow">Strategy B</span><h2 id="archive-title">Keep specialists</h2><p class="pop-caption">Keep the best current candidate and one specialist per trait; deduplicate identical variants.</p><div id="pop-b"></div></section>
  </div>
  <div class="pop-panel">
    <span class="eyebrow">02 / Compare outcomes</span>
    <h2>Does diversity pay?</h2>
    <p id="pop-verdict" class="pop-verdict"></p>
    <p class="pop-caption">Net score = best current fit minus archive cost for each retained variant beyond the first. Scores are illustrative utility points, not dollars or measured software quality.</p>
    <div class="pop-legend"><span><i class="pop-a-key"></i> Keep the winner</span><span><i class="pop-b-key"></i> Keep specialists</span></div>
    <svg id="pop-chart" viewBox="0 0 600 240" role="img" aria-label="Net fitness history across model events"></svg>
    <details><summary>View numeric history (last 20 events)</summary><div class="pop-table"><table><thead><tr><th>Generation</th><th>Event</th><th>Winner net</th><th>Archive net</th></tr></thead><tbody id="pop-history"></tbody></table></div></details>
    <button type="button" id="pop-export">Download reproducible run (JSON)</button>
  </div>
</div>

## Three experiments to try

1. **An abrupt change.** Start with resource pressure, run ten generations, then switch to privacy-first. Compare the immediate net scores before generating another candidate. Can the archive reuse a specialist?
2. **The cost of keeping alternatives.** Raise the archive cost. Can retaining a larger set of candidates become worse than maintaining just one?
3. **A stable environment.** Reset, leave the environment unchanged and try several seeds. Does retaining specialists help every time? How does mutation size change the outcome?

## Model, not measurement

Each candidate allocates 12 integer units across efficiency, privacy and functionality. The sum never changes. A mutation transfers between one and the selected maximum number of units from one trait to another, bounded by the available units. Every generation evaluates exactly six new candidates per strategy, including unchanged or duplicate proposals. Both strategies start from the same balanced candidate and receive the same sequence of random parent-selection and mutation draws; parents may differ. Randomness is deterministic given the seed and sequence of user actions.

The environment assigns relative weights to each trait. Fit is the weighted sum divided by the maximum possible weighted sum, scaled to 100. Strategy A retains the highest-fit candidate among its parent and offspring. Strategy B retains that candidate and a specialist maximizing each trait from its existing archive and offspring (at most four distinct variants). Equal scores use a deterministic trait-order tiebreak. The archive chooses parents uniformly from its retained variants, not by the current score. The champion policy does not retain discarded candidates for later use.

The initial state is identical. Mutation counts are matched, but storage, parent-selection policies and maintenance work differ; the archive cost is an adjustable proxy, not a claim of equal total cost. When the environment changes, both strategies re-evaluate only their retained candidates. No new candidate is generated until you advance a generation.

A fixed trait space and known niches make this a deliberately restricted search problem, not open-ended evolution. The archive is informed by the trait axes, which may favor it under some shifts; different distributions, selection rules and costs could reverse the result. Repeated runs explore this model only. They do not establish that populations of actual programs are more useful, cheaper or safer.

This model is motivated by [H07 — Diversity advantage]({{ '/research/' | relative_url }}) and the essay [What if software comes in species?]({{ '/essays/software-populations.html' | relative_url }}). A controlled study of real software would need an independent task distribution, held-out environment changes, cost accounting and strong simple baselines.

[Return to Playground](./)

<script src="{{ '/assets/population-model.js' | relative_url }}" defer></script>
<script src="{{ '/assets/population-ui.js' | relative_url }}" defer></script>

---
layout: default
title: The Software Garden
---

<div class="eyebrow">P003 / Interactive computational model</div>

# Can a software ecosystem sustain itself?

<p class="lede">Creating software is only one part of the lifecycle. Someone must verify the results, retire expired artifacts and reclaim the resources they occupy. What happens when those activities compete for a finite budget?</p>

Imagine three identical gardens, each with twelve worker slots, finite storage and the same incoming demand. Builders produce candidate artifacts. Validators accept useful candidates or reject defective ones. Recyclers remove discarded material. All three activities draw on the same computing budget.

<div id="garden-lab" class="pop-lab">
  <noscript><p>Enable JavaScript to run the model. The rules are described below.</p></noscript>
  <div class="pop-panel">
    <span class="eyebrow">01 / Set the conditions</span>
    <h2>Resources and demand</h2>
    <div class="pop-controls">
      <label>Compute units per tick<select id="garden-budget"><option value="12">12 · scarcity</option><option value="20" selected>20 · moderate</option><option value="30">30 · abundance</option></select></label>
      <label>New tasks per tick<select id="garden-demand"><option value="4">4 · quiet</option><option value="8" selected>8 · normal</option><option value="12">12 · surge</option></select></label>
      <label>Candidate validity<select id="garden-quality"><option value="40">40% · unreliable</option><option value="75" selected>75% · moderate</option><option value="95">95% · reliable</option></select></label>
      <label>Seed<input id="garden-seed" type="number" min="0" max="4294967295" step="1" value="42" /></label>
    </div>
    <p class="pop-caption">Each garden gets the same inputs and random quality draws. Settings apply to future ticks; reset starts a new run with the selected seed and settings.</p>
    <div class="pop-buttons"><button id="garden-reset" type="button">Reset with seed</button><button id="garden-step" type="button">Next tick</button><button id="garden-run" type="button">Run 10 ticks</button></div>
    <p id="garden-status" role="status" aria-live="polite">Tick 0 · 0 tasks offered to each garden</p>
  </div>
  <div class="garden-compare" id="garden-cards"></div>
  <div class="pop-panel">
    <span class="eyebrow">02 / Compare the ecosystems</span>
    <h2>Useful output versus accumulation</h2>
    <p id="garden-summary" class="pop-verdict"></p>
    <label for="garden-metric">Chart metric</label>
    <select id="garden-metric"><option value="accepted">Cumulative verified deliveries</option><option value="waste">Stored waste</option><option value="pending">Pending validation</option><option value="spent">Cumulative compute spent</option></select>
    <div class="pop-legend garden-legend"><span><i style="background:#355c91"></i> Build-first</span><span><i style="background:#a66c39"></i> Fixed balance</span><span><i style="background:#19704f"></i> Adaptive garden</span></div>
    <svg id="garden-chart" viewBox="0 0 600 240" role="img" aria-label="Garden comparison over time"></svg>
    <details><summary>Numeric history (last 10 ticks)</summary><div class="pop-table"><table><thead><tr><th>Tick</th><th>Build-first</th><th>Fixed balance</th><th>Adaptive garden</th></tr></thead><tbody id="garden-history"></tbody></table></div></details>
    <button type="button" id="garden-export">Download reproducible run (JSON)</button>
  </div>
</div>

## Experiments to try

**A flood of low-quality software.** Set validity to 40%, run twenty ticks and inspect the pending and waste inventories. Is making more artifacts actually helpful?

**The environment changes.** Begin with high validity and normal demand. After ten ticks, lower validity or reduce available compute. Compare the fixed allocation with the adaptive garden. Does its ability to move workers justify the switching cost?

**When does adaptation fail?** Try a quiet workload, high quality and abundant compute. A fixed allocation may be sufficient. Change settings frequently: feedback is delayed and moving workers costs resources. Do not assume adaptation always improves outcomes.

## How the model works

A worker is an abstract capacity slot, not a running process. Each policy starts with six builders, four validators and two recyclers. At most one worker is reassigned per tick, at a cost of one compute unit. Build-first moves toward a 10/1/1 allocation; fixed balance retains 6/4/2; the adaptive policy responds to pending work and waste, while keeping at least one slot for every role. These are deliberately simple policies, not optimized algorithms.

Each tick proceeds in this order:

1. Pending artifacts aged three ticks become waste. No storage is freed by expiration alone.
2. Reassign at most one worker according to the policy, if compute permits.
3. Recycle up to one waste artifact per recycler, at one unit each.
4. Build up to one candidate per builder and per incoming task, at two units each, subject to available storage and compute.
5. Validate up to one pending candidate per validator (oldest first), at one unit each. A valid candidate is delivered and leaves storage; an invalid candidate becomes waste.

Storage holds at most 24 artifacts (pending plus waste). Each incoming task has one candidate opportunity in this toy model; tasks not built that tick count as unserved and are not queued. All policies see the same quality draw for each task position in each tick. A candidate stores its validity when built, so a later settings change cannot retroactively alter it. Unused compute is not carried forward.

The adaptive target uses the inventory after expiration: if waste is at least six, favor recycling (4/4/4); otherwise if pending is at least six, favor validation (4/6/2); otherwise if demand is four or less, use 4/5/3; otherwise use 6/4/2. The policy moves one worker from the largest surplus role to the largest deficit role. The rules are visible and bounded, with deterministic tie-breaking. No policy can change its resource ceiling or evaluator.

The primary observable is verified deliveries, with compute spent, pending work, discarded artifacts and unserved tasks reported separately. No single combined fitness score is imposed. A delivered candidate is only a model-defined success, not a proven correct real program.

## What this model cannot establish

Roles are assigned by the model, not discovered through evolution. Quality is a random draw, not an independent code review. The policies differ in staffing and do not represent every possible centralized or decentralized system. The adaptive thresholds were chosen for illustration, not fitted to evidence. Storage slots, compute units and time are abstract.

This is a finite, deterministic thought experiment about lifecycle and incentives, not an actual ecosystem or a demonstration that cooperation, specialization or self-organizing software emerge in the real world. A stronger study would compare tuned baselines over held-out demand traces and include real cost and quality measurements.

Read [Should we cultivate software or let it evolve?]({{ '/essays/software-garden.html' | relative_url }}) for the philosophical context, or [return to Playground](./).

<script src="{{ '/assets/garden-model.js' | relative_url }}" defer></script>
<script src="{{ '/assets/garden-ui.js' | relative_url }}" defer></script>

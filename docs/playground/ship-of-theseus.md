---
layout: default
title: The Ship of Theseus
---

<div class="eyebrow">P001 / Interactive thought experiment</div>

# When does an application stop being itself?

<p class="lede">Replace every part of a tennis scheduling app. Keep the rules, lose the records, or change the very reason it exists. Then decide what you mean by “the same application.”</p>

The original app collects availability, pairs players, prohibits double bookings and records confirmations. It has a particular build, an existing group of players, and a documented history.

<div class="theseus" id="theseus">
  <noscript><p>Enable JavaScript to explore the model. The accompanying essay explains the underlying distinctions.</p></noscript>
  <section aria-labelledby="scenarios-heading">
    <h2 id="scenarios-heading">Begin with a scenario</h2>
    <div class="theseus-presets">
      <button type="button" data-preset="rewrite"><strong>The complete rewrite</strong><small>New code, interface and runtime. Same rules and records.</small></button>
      <button type="button" data-preset="fork"><strong>The identical copy</strong><small>Same build, but a new group and empty history.</small></button>
      <button type="button" data-preset="independent"><strong>The independent twin</strong><small>Same stipulated contract, independently created.</small></button>
    </div>
  </section>
  <div class="theseus-workspace">
    <section class="theseus-panel" aria-labelledby="changes-heading">
      <span class="eyebrow">01 / Change the artifact</span>
      <h2 id="changes-heading">What happens next?</h2>
      <div class="theseus-actions">
        <button type="button" data-action="rewrite"><strong>Rewrite the code</strong><small>New implementation; preserve specified rules and state.</small></button>
        <button type="button" data-action="interface"><strong>Redesign the interface</strong><small>Change presentation, not the core contract.</small></button>
        <button type="button" data-action="runtime"><strong>Port to a new runtime</strong><small>New build and dependencies; preserve rules and records.</small></button>
        <button type="button" data-action="fork"><strong>Fork with empty state</strong><small>Copy the current build and history of derivation, not user records.</small></button>
        <button type="button" data-action="contract"><strong>Allow double bookings</strong><small>Change an observable behavioral contract.</small></button>
        <button type="button" data-action="purpose"><strong>Repurpose the app</strong><small>Turn the scheduler into a pizza-order tracker.</small></button>
      </div>
      <div class="theseus-buttons"><button type="button" id="theseus-undo">Undo last step</button><button type="button" id="theseus-reset">Reset to original</button></div>
    </section>
    <section class="theseus-panel" aria-labelledby="identity-heading">
      <span class="eyebrow">02 / Compare with the original</span>
      <h2 id="identity-heading">Five kinds of continuity</h2>
      <p class="theseus-caption">These are stipulated properties of the model, not measured software equivalence.</p>
      <dl class="theseus-traits">
        <div><dt>Artifact &amp; build<small>Exact implementation and build configuration</small></dt><dd data-trait="artifact">Preserved</dd></div>
        <div><dt>Lineage<small>Documented derivation from the original</small></dt><dd data-trait="lineage">Preserved</dd></div>
        <div><dt>Core behavioral contract<small>The specified scheduling rules, not all behavior</small></dt><dd data-trait="behavior">Preserved</dd></div>
        <div><dt>Instance continuity<small>Original group, records and individual history</small></dt><dd data-trait="instance">Preserved</dd></div>
        <div><dt>Purpose<small>The human goal of arranging tennis matches</small></dt><dd data-trait="purpose">Preserved</dd></div>
      </dl>
      <div class="theseus-verdict">
        <label for="theseus-lens">My definition of “the same application”</label>
        <select id="theseus-lens">
          <option value="behavior">Same core behavioral contract</option>
          <option value="artifact">Same exact artifact and build</option>
          <option value="lineage">Same lineage</option>
          <option value="instance">Same instance and history</option>
          <option value="purpose">Same purpose</option>
          <option value="all">All five kinds of continuity</option>
        </select>
        <p id="theseus-result" role="status" aria-live="polite">Same under this criterion.</p>
        <p class="theseus-caption">Change the definition without changing the app. Does your conclusion change?</p>
      </div>
    </section>
  </div>
  <section class="theseus-history" aria-labelledby="history-heading">
    <h2 id="history-heading">History of your application</h2>
    <ol id="theseus-history"><li>Original tennis scheduler</li></ol>
  </section>
</div>

## What did you discover?

The identical copy preserves an artifact but not an instance. The independent twin preserves the stipulated behavior but not lineage. A complete rewrite can preserve a contract without preserving the implementation. A change of purpose can leave ancestry intact.

There is no universal identity score here. We intentionally let you choose a criterion rather than treating philosophical identity as a numerical quantity.

The model assumes that several changes preserve the core contract. In a real application, that would require independent verification. Even passing all known tests would not prove equivalence for every possible input, environment or side effect. Real migrations may also fail to preserve state.

This is why the proposed [AppGenome]({{ '/research/appgenome.html' | relative_url }}) distinguishes intended inheritance from verified outcomes. The question is whether expressing these commitments explicitly helps people and agents change software more effectively.

[Read the accompanying essay]({{ '/essays/software-identity.html' | relative_url }}) · [Return to Playground](./)

<script src="{{ '/assets/theseus.js' | relative_url }}" defer></script>

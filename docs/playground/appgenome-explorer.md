---
layout: default
title: AppGenome Explorer
---

<div class="eyebrow">P004 / Executable inheritance fixture</div>

# Can a descendant keep its promises?

<p class="lede">A genome can describe what a program ought to inherit. Only an independent evaluator can check whether a particular implementation actually did.</p>

Our Mars pizza restaurant tracks completed orders. Each distinct, case-sensitive order ID earns one point. An existing instance contains orders A and b. Create descendants, inspect their declared genome, and execute the same fixed tests against every variant.

<div id="genome-lab" class="pop-lab">
  <noscript><p>Enable JavaScript to run the fixture. No code or data is sent to an external service.</p></noscript>
  <section class="pop-panel">
    <span class="eyebrow">01 / Choose a parent and transformation</span>
    <h2>Create a descendant</h2>
    <div class="pop-controls">
      <label>Parent<select id="genome-parent"></select></label>
      <label>Implementation<select id="genome-implementation"><option value="inherit">Inherit parent</option><option value="set">Set of unique IDs</option><option value="map">Map of unique IDs</option><option value="list">List counting duplicates (regression)</option><option value="fold">Case-insensitive Set (regression)</option></select></label>
      <label>Instance state<select id="genome-state"><option value="inherit">Migrate parent's records</option><option value="empty">Start with empty state</option></select></label>
      <label>Declared invariant<select id="genome-contract"><option value="inherit">Inherit parent's declaration</option><option value="require">Require unique order credit</option><option value="remove">Remove unique order credit promise</option></select></label>
      <label>Declared network permission<select id="genome-network"><option value="inherit">Inherit parent's declaration</option><option value="deny">Deny network</option><option value="allow">Request network access</option></select></label>
    </div>
    <p class="pop-caption">These are predefined, trusted implementations, not generated or user-supplied code. Changing a permission declaration grants no capability. The external evaluator and original acceptance policy stay fixed.</p>
    <div class="pop-buttons"><button type="button" id="genome-create">Create and evaluate</button><button type="button" id="genome-reset">Reset lineage</button></div>
    <p id="genome-status" role="status" aria-live="polite"></p>
  </section>
  <div class="genome-compare">
    <section class="pop-panel"><span class="eyebrow">02 / Declared heredity</span><h2 id="genome-title">Original</h2><p class="pop-caption">The document states intent; it does not enforce behavior.</p><pre id="genome-json" class="genome-code"></pre><h3>Change from parent</h3><ul id="genome-diff"></ul></section>
    <section class="pop-panel"><span class="eyebrow">03 / Independent evaluation</span><h2>Does the implementation comply?</h2><p id="genome-verdict" class="pop-verdict" role="status"></p><p class="pop-caption">The suite always tests the founding contract and original instance, even if a descendant changes its declaration. It is finite and public, not a proof of equivalence.</p><div id="genome-tests" class="genome-tests"></div><h3>Declaration policy</h3><div id="genome-policy" class="genome-tests"></div></section>
  </div>
  <section class="pop-panel">
    <span class="eyebrow">04 / Run the actual implementation</span>
    <h2>Play with orders</h2>
    <p class="pop-caption">This sandbox starts from the selected variant's stored instance. Completing an order here does not modify the recorded lineage or test results.</p>
    <div class="pop-buttons"><button type="button" data-order="A">Complete A</button><button type="button" data-order="a">Complete a</button><button type="button" data-order="b">Complete b</button><button type="button" data-order="C">Complete C</button><button type="button" id="genome-trial-reset">Reset trial</button></div>
    <p id="genome-trial" role="status" aria-live="polite"></p>
  </section>
  <section class="pop-panel">
    <span class="eyebrow">05 / Inspect provenance</span><h2>Family tree</h2>
    <p class="pop-caption">Select any node to inspect it or use it as a parent. Rejected variants remain visible; acceptance is not a property of ancestry alone.</p>
    <ol id="genome-lineage" class="genome-lineage"></ol>
    <button type="button" id="genome-export">Download lineage and test results (JSON)</button>
  </section>
</div>

## Four things to try

1. Rewrite the original using a Map. The implementation changes, but the tested behavior and state survive.
2. Use the List implementation and retain the unique-credit declaration. The genome still promises correctness, yet the duplicate tests fail.
3. Remove that declaration and create another List descendant. The fixed evaluator still fails: changing the promise does not change the original acceptance rule.
4. Start with empty state, or request network access. The former can pass fresh-instance behavior tests while failing continuity. The latter can pass every behavior test but fail the permission policy.

## What is actually executed?

The browser runs four small, hand-written JavaScript implementations with a common order API. Each fresh behavior test creates a new instance and performs actual calls, checking the score trace, duplicate handling and case sensitivity. Separate migration checks start from the selected variant's stored records, then exercise existing and new IDs. The expected values are defined outside the candidate and are not generated from the editable declaration. The permission and invariant-declaration checks compare metadata with an immutable founding policy; they do not verify runtime isolation or enforce permissions on arbitrary code. The page never evaluates user-supplied code and no variant has a network API.

The genome is an illustrative extension of the [0.1 draft]({{ '/research/appgenome.html' | relative_url }}), using the same order-tracking example as [E001]({{ '/lab.html' | relative_url }}). It is not a new specification version. The recorded state uses a toy snapshot of IDs; selecting empty state is legitimate for a new instance, but fails this particular continuity requirement. A parent with lost state cannot recover the original data just by inheriting its records.

These are executed deterministic fixture tests, not an AI-agent benchmark. No evidence here establishes that supplying AppGenome to an agent improves development. That is the separate E001 question.

[Return to Playground](./) · [Read about AppGenome]({{ '/research/appgenome.html' | relative_url }})

<script src="{{ '/assets/genome-model.js' | relative_url }}" defer></script>
<script src="{{ '/assets/genome-ui.js' | relative_url }}" defer></script>

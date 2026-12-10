(() => {
  "use strict";
  const root = document.getElementById("theseus");
  if (!root) return;
  const initial = { artifact: true, lineage: true, behavior: true, instance: true, purpose: true };
  const actions = {
    rewrite: { label: "Rewrote the implementation", changes: { artifact: false } },
    interface: { label: "Redesigned the interface", changes: { artifact: false } },
    runtime: { label: "Ported to a new runtime", changes: { artifact: false } },
    fork: { label: "Forked with empty state", changes: { instance: false } },
    contract: { label: "Allowed double bookings", changes: { artifact: false, behavior: false } },
    purpose: { label: "Repurposed as a pizza-order tracker", changes: { artifact: false, behavior: false, purpose: false, instance: false } },
    independent: { label: "Independently reconstructed the original contract with fresh state", changes: { artifact: false, lineage: false, instance: false } }
  };
  const presets = { rewrite: ["rewrite", "interface", "runtime"], fork: ["fork"], independent: ["independent"] };
  let history = [];
  const lens = root.querySelector("#theseus-lens");
  const historyList = root.querySelector("#theseus-history");
  const result = root.querySelector("#theseus-result");
  const undo = root.querySelector("#theseus-undo");
  const reset = root.querySelector("#theseus-reset");
  function render() {
    const state = history.reduce((current, key) => ({ ...current, ...actions[key].changes }), { ...initial });
    for (const element of root.querySelectorAll("[data-trait]")) {
      const preserved = state[element.dataset.trait];
      element.textContent = preserved ? "Preserved" : "Changed";
      element.dataset.status = preserved ? "preserved" : "changed";
    }
    const same = lens.value === "all" ? Object.values(state).every(Boolean) : state[lens.value];
    result.textContent = same ? "Same under this criterion." : "Different under this criterion.";
    result.dataset.same = String(same);
    historyList.replaceChildren();
    const steps = ["Original tennis scheduler", ...history.map(key => actions[key].label)];
    for (const label of steps) {
      const li = document.createElement("li");
      li.textContent = label;
      historyList.append(li);
    }
    for (const button of root.querySelectorAll("[data-action]")) {
      // The contract change is only meaningful while the app still schedules tennis.
      button.disabled = history.includes(button.dataset.action) || (button.dataset.action === "contract" && !state.purpose);
    }
    undo.disabled = history.length === 0;
    reset.disabled = history.length === 0;
  }
  for (const button of root.querySelectorAll("[data-action]")) {
    button.addEventListener("click", () => { history.push(button.dataset.action); render(); });
  }
  for (const button of root.querySelectorAll("[data-preset]")) {
    button.addEventListener("click", () => { history = [...presets[button.dataset.preset]]; render(); });
  }
  undo.addEventListener("click", () => { history.pop(); render(); });
  reset.addEventListener("click", () => { history = []; render(); });
  lens.addEventListener("change", render);
  render();
})();

(() => {
  "use strict";
  const root = document.getElementById("population-lab");
  if (!root) return;
  const $ = id => root.querySelector("#" + id);
  const env = $("pop-env"), mutation = $("pop-mutation"), cost = $("pop-cost"), seed = $("pop-seed");
  const number = x => x.toFixed(1);
  const names = ["Efficiency", "Privacy", "Functionality"];
  const model = window.SBPopulationModel;
  const MAX_GENERATIONS = 200;
  let run, shift = "";
  function params() { return [env.value, Number(mutation.value), Number(cost.value)]; }
  function reset() {
    if (!seed.checkValidity() || seed.value === "") { seed.reportValidity(); return; }
    run = model.create(Number(seed.value), ...params());
    // Initial parameters belong in the export, even when no settings were changed.
    shift = "";
    render();
  }
  function node(tag, content, cls) {
    const n = document.createElement(tag);
    if (content !== undefined) n.textContent = content;
    if (cls) n.className = cls;
    return n;
  }
  function candidate(x, winner) {
    const row = node("div", undefined, "pop-candidate");
    row.append(node("strong", winner ? "Current best" : "Retained specialist"));
    x.forEach((v, i) => {
      const bar = node("div", undefined, "pop-trait");
      const label = node("span", names[i] + " " + v + "/12");
      const track = node("span", undefined, "pop-track");
      const fill = node("span", undefined, "pop-fill pop-trait-" + i);
      fill.style.width = (100*v/12) + "%";
      track.append(fill); bar.append(label, track); row.append(bar);
    });
    return row;
  }
  function renderStrategy(id, stats, pool) {
    const box = $(id);
    box.replaceChildren();
    const summary = node("div", undefined, "pop-score");
    summary.append(node("strong", number(stats.net)), node("span", "net points"));
    box.append(summary, node("p", "Gross fit " + number(stats.fit) + " · " + stats.retained + " retained", "pop-caption"));
    pool.forEach(x => box.append(candidate(x, x.join(",") === stats.winner.join(","))));
  }
  const NS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs, content) {
    const e = document.createElementNS(NS, tag);
    for (const [k,v] of Object.entries(attrs)) e.setAttribute(k, String(v));
    if (content !== undefined) e.textContent = content;
    return e;
  }
  function chart(history) {
    const g = $("pop-chart"); g.replaceChildren();
    const xmin=45, xmax=580, ymin=15, ymax=207;
    const lo=Math.min(0, ...history.flatMap(h => [h.a,h.b])), hi=100;
    const x=i => xmin+(xmax-xmin)*i/Math.max(1,history.length-1);
    const y=v => ymax-(ymax-ymin)*(v-lo)/(hi-lo);
    for(let i=0;i<=4;i++){
      const v=lo+(hi-lo)*i/4;
      g.append(svg("line",{x1:xmin,x2:xmax,y1:y(v),y2:y(v),stroke:"#d9e3db"}),svg("text",{x:xmin-6,y:y(v)+4,"text-anchor":"end","font-size":11,fill:"#526661"},Math.round(v)));
    }
    history.forEach((h,i)=>{if(h.event==="environment")g.append(svg("line",{x1:x(i),x2:x(i),y1:ymin,y2:ymax,stroke:"#8e6944","stroke-dasharray":"4 4"}));});
    for(const [k,color] of [["a","#355c91"],["b","#19704f"]]){
      g.append(svg("polyline",{points:history.map((h,i)=>x(i)+","+y(h[k])).join(" "),stroke:color,"stroke-width":2.5,fill:"none"}));
      const i=history.length-1;g.append(svg("circle",{cx:x(i),cy:y(history[i][k]),r:4,fill:color}));
    }
    g.append(svg("text",{x:xmin,y:229,"font-size":11,fill:"#526661"},"Start"),svg("text",{x:xmax,y:229,"text-anchor":"end","font-size":11,fill:"#526661"},"Latest event"));
    g.setAttribute("aria-label","Net scores over "+history.length+" events. Latest: winner "+number(history.at(-1).a)+", archive "+number(history.at(-1).b)+". Dashed lines indicate environmental changes.");
  }
  function render() {
    const s = run.snapshot(), h = run.history();
    $("pop-status").textContent = "Generation "+s.generation+" · "+s.mutations+" mutations per strategy";
    $("pop-shift").textContent = shift || "No environment change yet.";
    renderStrategy("pop-a",s.a,s.aPool); renderStrategy("pop-b",s.b,s.bPool);
    const delta=s.b.net-s.a.net;
    $("pop-verdict").textContent = Math.abs(delta)<0.05 ? "The strategies have equal net scores (to one decimal place)." : (delta>0?"The specialist archive":"The single winner")+" leads by "+number(Math.abs(delta))+" net points.";
    $("pop-step").disabled=s.generation>=MAX_GENERATIONS; $("pop-run").disabled=s.generation>=MAX_GENERATIONS;
    chart(h);
    $("pop-history").replaceChildren(...h.slice(-20).map(v=>{
      const tr=node("tr");[v.generation,v.event,number(v.a),number(v.b)].forEach(x=>tr.append(node("td",String(x))));return tr;
    }));
  }
  function configure() {
    const before=run.snapshot(), after=run.configure(...params());
    if(before.env!==after.env) shift="Last shift at generation "+before.generation+": gross fit A "+number(before.a.fit)+" → "+number(after.a.fit)+", B "+number(before.b.fit)+" → "+number(after.b.fit)+". No mutations used.";
    render();
  }
  function advance(n) {
    for(let i=0;i<n && run.snapshot().generation<MAX_GENERATIONS;i++)run.step();
    render();
  }
  [env,mutation,cost].forEach(e=>e.addEventListener("change",configure));
  $("pop-reset").addEventListener("click",reset);
  $("pop-step").addEventListener("click",()=>advance(1));
  $("pop-run").addEventListener("click",()=>advance(10));
  $("pop-export").addEventListener("click",()=>{
    const blob=new Blob([JSON.stringify(run.exportRun(),null,2)+"\n"],{type:"application/json"});
    const url=URL.createObjectURL(blob), link=node("a");link.href=url;link.download="p002-run.json";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  reset();
})();

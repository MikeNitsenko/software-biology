(() => {
  "use strict";
  const root=document.getElementById("garden-lab");
  if(!root)return;
  const $=id=>root.querySelector("#"+id), model=window.SBGardenModel;
  const controls=[$("garden-budget"),$("garden-demand"),$("garden-quality")], seed=$("garden-seed");
  const names={build:"Build-first",fixed:"Fixed balance",adaptive:"Adaptive garden"};
  const descriptions={build:"Moves capacity toward generation.",fixed:"Keeps the original staffing allocation.",adaptive:"Moves capacity in response to inventory."};
  const colors={build:"#355c91",fixed:"#a66c39",adaptive:"#19704f"};
  const metrics={accepted:"Verified deliveries",waste:"Stored waste",pending:"Pending validation",spent:"Compute spent"};
  const MAX=200;
  let run;
  function settings(){return {budget:Number(controls[0].value),demand:Number(controls[1].value),quality:Number(controls[2].value)};}
  function node(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
  function reset(){if(!seed.checkValidity()||seed.value===""){seed.reportValidity();return;}run=model.create(Number(seed.value),settings());render();}
  function card(policy,s){
    const el=node("section",undefined,"pop-panel garden-card");el.dataset.policy=policy;
    el.append(node("h2",names[policy]),node("p",descriptions[policy],"pop-caption"));
    const headline=node("div",undefined,"pop-score");headline.append(node("strong",String(s.totals.accepted)),node("span","verified deliveries"));el.append(headline);
    const label=node("p","Worker allocation · 12 slots","pop-caption");el.append(label);
    const strip=node("div",undefined,"garden-strip");
    s.workers.forEach((v,i)=>{const part=node("span",String(v),"garden-role-"+i);part.style.width=v/12*100+"%";part.title=model.roles[i]+": "+v;strip.append(part);});
    strip.setAttribute("aria-label",s.workers.map((v,i)=>model.roles[i]+": "+v).join(", "));el.append(strip);
    el.append(node("p","Builders "+s.workers[0]+" · Validators "+s.workers[1]+" · Recyclers "+s.workers[2],"pop-caption"));
    const dl=node("dl",undefined,"garden-stats");
    const entries=[["Pending",s.pending],["Waste",s.waste],["Storage used",(s.pending+s.waste)+"/24"],["Compute last tick",s.last.spent+"/"+s.last.budget],["Compute total",s.totals.spent],["Unserved tasks",s.totals.unserved],["Rejected",s.totals.rejected],["Expired",s.totals.expired],["Recycled",s.totals.recycled]];
    for(const [k,v] of entries){const wrap=node("div");wrap.append(node("dt",k),node("dd",String(v)));dl.append(wrap);}
    el.append(dl);return el;
  }
  const NS="http://www.w3.org/2000/svg";
  function svg(tag,attrs,text){const e=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e;}
  function chart(history,metric){
    const g=$("garden-chart");g.replaceChildren();
    const left=48,right=580,top=15,bottom=207;
    const hi=Math.max(4,...history.flatMap(h=>model.policies.map(p=>h.policies[p][metric])));
    const x=i=>left+(right-left)*i/Math.max(1,history.length-1), y=v=>bottom-(bottom-top)*v/hi;
    for(let i=0;i<=4;i++){const v=hi*i/4;g.append(svg("line",{x1:left,x2:right,y1:y(v),y2:y(v),stroke:"#d9e3db"}),svg("text",{x:left-6,y:y(v)+4,"text-anchor":"end","font-size":11,fill:"#526661"},Math.round(v)));}
    for(const p of model.policies){g.append(svg("polyline",{points:history.map((h,i)=>x(i)+","+y(h.policies[p][metric])).join(" "),stroke:colors[p],fill:"none","stroke-width":2.5}));const i=history.length-1;g.append(svg("circle",{cx:x(i),cy:y(history[i].policies[p][metric]),r:4,fill:colors[p]}));}
    g.append(svg("text",{x:left,y:229,"font-size":11,fill:"#526661"},"Tick 0"),svg("text",{x:right,y:229,"font-size":11,"text-anchor":"end",fill:"#526661"},"Tick "+history.at(-1).tick));
    g.setAttribute("aria-label",metrics[metric]+". Latest: "+model.policies.map(p=>names[p]+" "+history.at(-1).policies[p][metric]).join(", "));
  }
  function render(){
    const s=run.snapshot(), h=run.history(), metric=$("garden-metric").value;
    $("garden-status").textContent="Tick "+s.tick+" · "+s.policies.build.totals.offered+" tasks offered to each garden";
    $("garden-cards").replaceChildren(...model.policies.map(p=>card(p,s.policies[p])));
    const maximum=Math.max(...model.policies.map(p=>s.policies[p].totals.accepted));
    const leaders=model.policies.filter(p=>s.policies[p].totals.accepted===maximum).map(p=>names[p]);
    $("garden-summary").textContent=leaders.length===3?"All three policies have equal verified output.":leaders.join(" and ")+" lead"+(leaders.length===1?"s":"")+" on verified deliveries ("+maximum+"). Compare the other costs before choosing a policy.";
    $("garden-step").disabled=s.tick>=MAX;$("garden-run").disabled=s.tick>=MAX;
    chart(h,metric);
    $("garden-history").replaceChildren(...h.slice(-10).map(row=>{const tr=node("tr");[row.tick,...model.policies.map(p=>row.policies[p][metric])].forEach(v=>tr.append(node("td",String(v))));return tr;}));
  }
  function advance(n){for(let i=0;i<n&&run.snapshot().tick<MAX;i++)run.step();render();}
  controls.forEach(c=>c.addEventListener("change",()=>{run.configure(settings());render();}));
  $("garden-metric").addEventListener("change",render);
  $("garden-reset").addEventListener("click",reset);
  $("garden-step").addEventListener("click",()=>advance(1));
  $("garden-run").addEventListener("click",()=>advance(10));
  $("garden-export").addEventListener("click",()=>{const blob=new Blob([JSON.stringify(run.exportRun(),null,2)+"\n"],{type:"application/json"});const url=URL.createObjectURL(blob),a=node("a");a.href=url;a.download="p003-run.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  reset();
})();

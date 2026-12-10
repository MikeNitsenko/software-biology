(() => {
  "use strict";
  const root=document.getElementById("genome-lab");
  if(!root)return;
  const $=id=>root.querySelector("#"+id),model=window.SBGenomeModel,run=model.create();
  let selected="mars-pizza",trial;
  const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
  function rows(target,tests){
    $(target).replaceChildren(...tests.map(t=>{
      const row=node("div",undefined,"genome-test");row.dataset.test=t.id;row.dataset.pass=String(t.pass);
      const title=node("div",undefined,"genome-test-heading");
      title.append(node("strong",t.name),node("span",t.pass?"Pass":"Fail","genome-test-status"));row.append(title);
      row.append(node("small","Expected: "+JSON.stringify(t.expected)),node("small","Actual: "+JSON.stringify(t.actual)));return row;
    }));
  }
  function trialRender(){ $("genome-trial").textContent="Score: "+trial.score()+" · Records: "+(trial.records().join(", ")||"(empty)"); }
  function select(id){
    selected=id;trial=run.trial(id);render();trialRender();
  }
  function render(){
    const all=run.list(),v=run.inspect(selected),p=v.parent?run.inspect(v.parent):null;
    $("genome-parent").replaceChildren(...all.map(n=>{const o=node("option",n.id+" · "+model.labels[n.implementation]);o.value=n.id;return o;}));
    $("genome-parent").value=selected;
    $("genome-create").disabled=all.length>=model.limit;
    $("genome-status").textContent=all.length+" of "+model.limit+" variants · Selected "+selected;
    $("genome-title").textContent=v.id+" · "+model.labels[v.implementation];
    $("genome-json").textContent=JSON.stringify(v.genome,null,2);
    const diffs=p?[
      ["Implementation",p.implementation,v.implementation],
      ["Stored state",p.records.join(", ")||"(empty)",v.records.join(", ")||"(empty)"],
      ["Unique-credit promise",p.uniqueCredit,v.uniqueCredit],
      ["Network permission",p.network,v.network]
    ].map(([label,before,after])=>label+": "+(before===after?"unchanged ("+after+")":before+" → "+after)):["Founding artifact; no parent."];
    $("genome-diff").replaceChildren(...diffs.map(s=>node("li",s)));
    const verdict=$("genome-verdict");verdict.textContent=v.evaluation.accepted?"Accepted by the fixed fixture":"Rejected by the fixed fixture";verdict.dataset.accepted=String(v.evaluation.accepted);
    rows("genome-tests",v.evaluation.tests);rows("genome-policy",v.evaluation.policy);
    const byParent=new Map();
    for(const n of all){const key=n.parent||"";if(!byParent.has(key))byParent.set(key,[]);byParent.get(key).push(n);}
    function tree(parent){
      const list=node("ol");
      for(const n of byParent.get(parent)||[]){
        const li=node("li"),b=node("button",n.id+" · "+model.labels[n.implementation]+" · "+(n.evaluation.accepted?"Accepted":"Rejected"));
        b.type="button";b.dataset.variant=n.id;b.setAttribute("aria-pressed",String(n.id===selected));b.addEventListener("click",()=>select(n.id));li.append(b);
        if(byParent.has(n.id))li.append(tree(n.id));list.append(li);
      }
      return list;
    }
    $("genome-lineage").replaceChildren(...tree("").children);
  }
  $("genome-create").addEventListener("click",()=>{
    const v=run.derive($("genome-parent").value,{implementation:$("genome-implementation").value,state:$("genome-state").value,contract:$("genome-contract").value,network:$("genome-network").value});
    for(const id of ["genome-implementation","genome-state","genome-contract","genome-network"])$(id).value="inherit";
    select(v.id);
  });
  $("genome-reset").addEventListener("click",()=>{run.reset();for(const id of ["genome-implementation","genome-state","genome-contract","genome-network"])$(id).value="inherit";select("mars-pizza");});
  root.querySelectorAll("[data-order]").forEach(b=>b.addEventListener("click",()=>{trial.complete(b.dataset.order);trialRender();}));
  $("genome-trial-reset").addEventListener("click",()=>{trial=run.trial(selected);trialRender();});
  $("genome-export").addEventListener("click",()=>{
    const blob=new Blob([JSON.stringify(run.exportRun(),null,2)+"\n"],{type:"application/json"});
    const url=URL.createObjectURL(blob),a=node("a");a.href=url;a.download="p004-lineage.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  select(selected);
})();

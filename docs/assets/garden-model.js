/* P003: bounded deterministic lifecycle model. No network or candidate code execution. */
(() => {
  "use strict";
  const ROLES = ["builder", "validator", "recycler"], POLICIES = ["build", "fixed", "adaptive"];
  const CAPACITY = 24, SLOTS = 12, TTL = 3;
  function rng(seed) {
    let x = seed >>> 0;
    return () => {
      x = (x + 0x6D2B79F5) >>> 0;
      let t=x; t=Math.imul(t^(t>>>15),t|1); t^=t+Math.imul(t^(t>>>7),t|61);
      return ((t^(t>>>14))>>>0)/4294967296;
    };
  }
  function init() {
    return { workers:[6,4,2], pending:[], waste:0,
      totals:{built:0,accepted:0,rejected:0,expired:0,recycled:0,unserved:0,spent:0,offered:0},
      last:{budget:0,spent:0,unused:0,built:0,accepted:0,rejected:0,expired:0,recycled:0,unserved:0,reassigned:0} };
  }
  function target(policy, s, demand) {
    if (policy==="build") return [10,1,1];
    if (policy==="fixed") return [6,4,2];
    if (s.waste>=6) return [4,4,4];
    if (s.pending.length>=6) return [4,6,2];
    return demand<=4?[4,5,3]:[6,4,2];
  }
  function advance(s, policy, tick, settings, draws) {
    const {budget,demand,quality}=settings;
    let left=budget;
    const last={budget,spent:0,unused:0,built:0,accepted:0,rejected:0,expired:0,recycled:0,unserved:0,reassigned:0};
    const live=s.pending.filter(a=>tick-a.born<TTL);
    last.expired=s.pending.length-live.length;
    s.pending=live; s.waste+=last.expired;
    const desired=target(policy,s,demand), delta=s.workers.map((n,i)=>desired[i]-n);
    const from=delta.indexOf(Math.min(...delta)), to=delta.indexOf(Math.max(...delta));
    if(left>=1 && delta[from]<0 && delta[to]>0 && s.workers[from]>1) {
      s.workers[from]--;s.workers[to]++;left--;last.reassigned=1;
    }
    last.recycled=Math.min(s.waste,s.workers[2],left);
    s.waste-=last.recycled;left-=last.recycled;
    last.built=Math.min(demand,s.workers[0],Math.floor(left/2),CAPACITY-s.waste-s.pending.length);
    for(let i=0;i<last.built;i++)s.pending.push({born:tick,valid:draws[i]<quality/100});
    left-=2*last.built;
    const checked=Math.min(s.workers[1],left,s.pending.length);
    for(let i=0;i<checked;i++){
      const a=s.pending.shift();
      if(a.valid)last.accepted++;else{last.rejected++;s.waste++;}
    }
    left-=checked;
    last.unserved=demand-last.built;last.spent=budget-left;last.unused=left;
    for(const k of ["built","accepted","rejected","expired","recycled","unserved","spent"])s.totals[k]+=last[k];
    s.totals.offered+=demand;s.last=last;
  }
  function create(seed, initial={budget:20,demand:8,quality:75}) {
    const random=rng(seed), states=Object.fromEntries(POLICIES.map(p=>[p,init()]));
    let settings={...initial}, tick=0;
    const events=[{type:"start",tick,settings:{...settings}}], history=[];
    function snapshot(){
      return {tick,settings:{...settings},policies:Object.fromEntries(POLICIES.map(p=>{
        const s=states[p];return [p,{workers:[...s.workers],pending:s.pending.length,waste:s.waste,
          totals:{...s.totals},last:{...s.last}}];
      }))};
    }
    function record(){
      const s=snapshot();
      history.push({tick,policies:Object.fromEntries(POLICIES.map(p=>[p,{
        accepted:s.policies[p].totals.accepted,waste:s.policies[p].waste,pending:s.policies[p].pending,spent:s.policies[p].totals.spent
      }]))});
    }
    record();
    return {snapshot,
      step(){
        tick++;const draws=Array.from({length:settings.demand},random);
        for(const p of POLICIES)advance(states[p],p,tick,settings,draws);
        events.push({type:"tick",tick});record();return snapshot();
      },
      configure(next){
        if(Object.keys(settings).every(k=>settings[k]===next[k]))return snapshot();
        settings={...next};events.push({type:"settings",tick,settings:{...settings}});return snapshot();
      },
      history:()=>JSON.parse(JSON.stringify(history)),
      exportRun:()=>({model:"P003-v1",seed:seed>>>0,constants:{capacity:CAPACITY,slots:SLOTS,ttl:TTL},events:JSON.parse(JSON.stringify(events)),history:JSON.parse(JSON.stringify(history)),final:snapshot()})
    };
  }
  window.SBGardenModel={create,roles:ROLES,policies:POLICIES,capacity:CAPACITY,slots:SLOTS};
})();

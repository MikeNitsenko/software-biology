/* P004: trusted implementations, independent fixed fixture tests. No eval or network. */
(() => {
  "use strict";
  const ROOT_STATE = Object.freeze(["A","b"]);
  const MAX = 24;
  const labels={set:"Set",map:"Map",list:"Duplicate-counting List",fold:"Case-insensitive Set"};
  function instantiate(kind, records=[]){
    if(kind==="map"){
      const orders=new Map(records.map(id=>[id,true]));
      return {complete:id=>orders.set(id,true),score:()=>orders.size,records:()=>[...orders.keys()]};
    }
    if(kind==="list"){
      const orders=[...records];
      return {complete:id=>orders.push(id),score:()=>orders.length,records:()=>[...orders]};
    }
    if(kind==="set"||kind==="fold"){
      const normalize=kind==="fold"?id=>id.toLowerCase():id=>id;
      const orders=new Set(records.map(normalize));
      return {complete:id=>orders.add(normalize(id)),score:()=>orders.size,records:()=>[...orders]};
    }
    throw new Error("Unknown implementation");
  }
  function trace(kind, input, initial=[]){
    const app=instantiate(kind,initial), scores=[app.score()];
    for(const id of input){app.complete(id);scores.push(app.score());}
    return scores;
  }
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function test(id,name,expected,actual){
    return {id,name,expected,actual,pass:equal(expected,actual)};
  }
  function evaluate(v){
    const kind=v.implementation, initial=v.records;
    const fresh=trace(kind,["a","b","a","c","b"]);
    const existing=trace(kind,["A","b","C","C"],initial);
    const tests=[
      test("trace","Fresh instance score trace",[0,1,2,2,3,3],fresh),
      test("duplicate","Duplicate ID earns no extra point",[0,1,1],trace(kind,["x","x"])),
      test("case","Distinct case-sensitive IDs",[0,1,2],trace(kind,["A","a"])),
      test("nonnegative","All sampled scores are nonnegative",true,[...fresh,...existing].every(n=>Number.isInteger(n)&&n>=0)),
      test("records","Original instance records preserved",[...ROOT_STATE].sort(),[...instantiate(kind,initial).records()].sort()),
      test("migration","Existing and new orders after migration",[2,2,2,3,3],existing)
    ];
    const policy=[
      test("promise","Unique-credit declaration retained",true,v.uniqueCredit),
      test("network","Network permission remains denied",false,v.network)
    ];
    return {tests,policy,accepted:[...tests,...policy].every(t=>t.pass)};
  }
  const clone=x=>JSON.parse(JSON.stringify(x));
  function genome(v){
    return {schema_version:"0.1",id:v.id,purpose:"Track completed pizza orders",
      capabilities:["complete_order","get_score"],
      invariants:["score_nonnegative",...(v.uniqueCredit?["no_duplicate_order_credit"]:[])],
      mutable_traits:["implementation","presentation"],
      state_schema:{completed_orders:"unique case-sensitive string IDs"},
      permissions:{network:v.network},lineage:{parents:v.parent?[v.parent]:[]}};
  }
  function create(){
    let nodes=[];
    function reset(){
      nodes=[{id:"mars-pizza",parent:null,implementation:"set",records:[...ROOT_STATE],uniqueCredit:true,network:false}];
    }
    reset();
    function find(id){const v=nodes.find(n=>n.id===id);if(!v)throw new Error("Unknown parent");return v;}
    function inspect(id){
      const v=find(id);
      return clone({...v,genome:genome(v),evaluation:evaluate(v)});
    }
    function derive(parentId,options){
      if(nodes.length>=MAX)throw new Error("Lineage limit reached");
      const p=find(parentId), implementation=options.implementation==="inherit"?p.implementation:options.implementation;
      const records=instantiate(implementation,options.state==="empty"?[]:p.records).records();
      const v={id:"variant-"+String(nodes.length).padStart(2,"0"),parent:p.id,implementation,records,
        uniqueCredit:options.contract==="inherit"?p.uniqueCredit:options.contract==="require",
        network:options.network==="inherit"?p.network:options.network==="allow"};
      nodes.push(v);return inspect(v.id);
    }
    return {derive,inspect,reset,list:()=>nodes.map(n=>inspect(n.id)),
      trial:id=>{const v=find(id);return instantiate(v.implementation,v.records);},
      exportRun:()=>({model:"P004-v1",original:ROOT_STATE.slice(),variants:nodes.map(n=>inspect(n.id))})};
  }
  window.SBGenomeModel={create,labels,limit:MAX};
})();

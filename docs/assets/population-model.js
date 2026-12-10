/* P002: deterministic, bounded illustrative search model. No network or execution of candidate code. */
(() => {
  "use strict";
  const TOTAL = 12, BUDGET = 6;
  const WEIGHTS = { efficiency: [6, 1, 1], privacy: [1, 6, 1], features: [1, 1, 6], balanced: [1, 1, 1] };
  const key = a => a.join(",");
  const score = (a, env) => {
    const w = WEIGHTS[env];
    return 100 * a.reduce((sum, n, i) => sum + n * w[i], 0) / (TOTAL * Math.max(...w));
  };
  function best(pool, metric) {
    return [...pool].sort((a, b) => metric(b) - metric(a) || key(a).localeCompare(key(b), "en"))[0];
  }
  function unique(pool) { return [...new Map(pool.map(a => [key(a), a])).values()]; }
  function archive(pool, env) {
    return unique([best(pool, a => score(a, env)), ...[0, 1, 2].map(i => best(pool, a => a[i]))]);
  }
  function random(seed) {
    let state = seed >>> 0;
    return () => {
      state = (state + 0x6D2B79F5) >>> 0;
      let t = state;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function mutate(parent, draw, size) {
    const a = [...parent], from = Math.floor(draw[1] * 3);
    const to = (from + 1 + Math.floor(draw[2] * 2)) % 3;
    const amount = Math.min(a[from], 1 + Math.floor(draw[3] * size));
    a[from] -= amount; a[to] += amount;
    return a;
  }
  function stats(pool, env, cost) {
    const winner = best(pool, a => score(a, env));
    const fit = score(winner, env);
    return { winner, fit, retained: pool.length, net: fit - cost * (pool.length - 1) };
  }
  function create(seed, env = "efficiency", size = 2, cost = 3) {
    const rng = random(seed);
    let a = [[4, 4, 4]], b = [[4, 4, 4]], generation = 0;
    const events = [], history = [];
    function snapshot() {
      return { generation, mutations: generation * BUDGET, env, size, cost,
        a: stats(a, env, cost), b: stats(b, env, cost), aPool: a.map(x => [...x]), bPool: b.map(x => [...x]) };
    }
    function record(event) {
      const s = snapshot();
      events.push({ ...event, generation });
      history.push({ generation, event: event.type, env, size, cost, a: s.a.net, b: s.b.net });
    }
    record({ type: "start" });
    return {
      snapshot,
      step() {
        const draws = Array.from({length: BUDGET}, () => Array.from({length: 4}, rng));
        const offspring = pool => draws.map(d => mutate(pool[Math.floor(d[0] * pool.length)], d, size));
        a = [best([...a, ...offspring(a)], x => score(x, env))];
        b = archive([...b, ...offspring(b)], env);
        generation++;
        record({type: "generation"});
        return snapshot();
      },
      configure(nextEnv, nextSize, nextCost) {
        if (nextEnv === env && nextSize === size && nextCost === cost) return snapshot();
        const changed = nextEnv !== env;
        env = nextEnv; size = nextSize; cost = nextCost;
        record({type: changed ? "environment" : "settings", env, size, cost});
        return snapshot();
      },
      history: () => history.map(x => ({...x})),
      exportRun: () => ({ model: "P002-v1", seed: seed >>> 0, budgetPerGeneration: BUDGET,
        events: events.map(x => ({...x})), history: history.map(x => ({...x})), final: snapshot() })
    };
  }
  window.SBPopulationModel = { create, score, mutate, total: TOTAL, budget: BUDGET };
})();

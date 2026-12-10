"""P002 functional and deterministic model checks in a real browser."""
import json
from urllib.parse import urljoin
from playwright.sync_api import expect

def check_population(page, base, evidence):
    page.set_viewport_size({"width": 1440, "height": 1000})
    response = page.goto(urljoin(base, "playground/software-populations.html"), wait_until="load")
    assert response and response.ok
    root = page.locator("#population-lab")
    expect(root.locator("#pop-status")).to_have_text("Generation 0 · 0 mutations per strategy")
    root.locator("#pop-run").click()
    expect(root.locator("#pop-status")).to_have_text("Generation 10 · 60 mutations per strategy")
    root.locator("#pop-env").select_option("privacy")
    expect(root.locator("#pop-shift")).to_contain_text("No mutations used")
    expect(root.locator("#pop-status")).to_have_text("Generation 10 · 60 mutations per strategy")
    page.screenshot(path=str(evidence / "populations-desktop.png"), full_page=True)
    root.locator("#pop-cost").select_option("20")
    root.locator("#pop-mutation").select_option("4")
    root.locator("#pop-step").click()
    expect(root.locator("#pop-status")).to_have_text("Generation 11 · 66 mutations per strategy")
    with page.expect_download() as downloaded:
        root.locator("#pop-export").click()
    data = json.loads(downloaded.value.path().read_text())
    assert data["seed"] == 42 and data["final"]["generation"] == 11
    assert data["history"][0]["env"] == "efficiency"
    assert data["events"][0]["type"] == "start"
    root.locator("#pop-reset").click()
    expect(root.locator("#pop-status")).to_have_text("Generation 0 · 0 mutations per strategy")
    checks = page.evaluate("""() => {
      const m = window.SBPopulationModel;
      const simulate = seed => {
        const r = m.create(seed, "efficiency", 2, 3);
        for (let i=0;i<20;i++) r.step();
        r.configure("privacy", 4, 10);
        for (let i=0;i<20;i++) r.step();
        return r.exportRun();
      };
      const x=simulate(42), y=simulate(42);
      const replay=m.create(x.seed,x.history[0].env,x.history[0].size,x.history[0].cost);
      for(const e of x.events.slice(1)){if(e.type==="generation") replay.step();else replay.configure(e.env,e.size,e.cost);}
      const allValid = [0,1,42,4294967295].every(seed=>{
        const r=m.create(seed);for(let i=0;i<40;i++){
          const s=r.step();
          if(s.mutations!==(i+1)*6 || s.aPool.length!==1 || s.bPool.length>4 ||
            [...s.aPool,...s.bPool].some(a=>a.some(v=>v<0||!Number.isInteger(v)) || a.reduce((p,q)=>p+q,0)!==12)) return false;
          if(Math.abs(s.b.net-(s.b.fit-s.cost*(s.b.retained-1)))>1e-9) return false;
        }return true;
      });
      const r=m.create(42);r.step();const before=r.snapshot();r.configure("privacy",2,20);const after=r.snapshot();
      return {repeat:JSON.stringify(x)===JSON.stringify(y), replay:JSON.stringify(x)===JSON.stringify(replay.exportRun()),
        valid:allValid, unchanged:before.mutations===after.mutations && JSON.stringify(before.bPool)===JSON.stringify(after.bPool),
        balanced:m.score([12,0,0],"balanced")===m.score([0,12,0],"balanced")};
    }""")
    assert all(checks.values()), checks
    page.set_viewport_size({"width": 390, "height": 844})
    button = root.locator("#pop-step")
    button.focus()
    button.press("Enter")
    expect(root.locator("#pop-status")).to_have_text("Generation 1 · 6 mutations per strategy")
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"), "P002 mobile horizontal overflow"
    page.screenshot(path=str(evidence / "populations-mobile.png"), full_page=True)
    print("P002 interaction and model checks passed: equal mutation budget, seed replay, trait conservation, archive bounds, settings, export, keyboard, mobile.", flush=True)

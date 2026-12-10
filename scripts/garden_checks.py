"""P003 browser and model checks shared by preview and deployed smoke."""
import json
from urllib.parse import urljoin
from playwright.sync_api import expect

def check_garden(page, base, evidence):
    page.set_viewport_size({"width": 1440, "height": 1000})
    response = page.goto(urljoin(base, "playground/software-garden.html"), wait_until="load")
    assert response and response.ok
    root = page.locator("#garden-lab")
    expect(root.locator("#garden-status")).to_have_text("Tick 0 · 0 tasks offered to each garden")
    expect(root.locator("[data-policy]")).to_have_count(3)
    root.locator("#garden-run").click()
    expect(root.locator("#garden-status")).to_have_text("Tick 10 · 80 tasks offered to each garden")
    root.locator("#garden-quality").select_option("40")
    root.locator("#garden-budget").select_option("12")
    root.locator("#garden-demand").select_option("12")
    expect(root.locator("#garden-status")).to_have_text("Tick 10 · 80 tasks offered to each garden")
    root.locator("#garden-run").click()
    expect(root.locator("#garden-status")).to_have_text("Tick 20 · 200 tasks offered to each garden")
    root.locator("#garden-metric").select_option("waste")
    expect(root.locator("#garden-chart")).to_have_attribute("aria-label", __import__("re").compile("Stored waste"))
    page.screenshot(path=str(evidence / "garden-desktop.png"), full_page=True)
    with page.expect_download() as downloaded:
        root.locator("#garden-export").click()
    data = json.loads(downloaded.value.path().read_text())
    assert data["seed"] == 42 and data["final"]["tick"] == 20
    assert data["events"][0]["settings"] == {"budget":20,"demand":8,"quality":75}
    checks = page.evaluate("""data => {
      const m=window.SBGardenModel;
      const replay=m.create(data.seed,data.events[0].settings);
      for(const e of data.events.slice(1)){if(e.type==="tick")replay.step();else replay.configure(e.settings);}
      const valid=[0,1,42,4294967295].every(seed=>{
        const r=m.create(seed);let before=r.snapshot();
        for(let i=0;i<120;i++){
          if(i%10===0)r.configure({budget:[12,20,30][(i/10)%3],demand:[4,8,12][(i/10)%3],quality:[40,75,95][(i/10)%3]});
          const s=r.step();
          for(const p of m.policies){
            const v=s.policies[p], old=before.policies[p], t=v.last, z=v.totals;
            if(v.workers.reduce((a,b)=>a+b,0)!==12 || v.workers.some(x=>x<1||!Number.isInteger(x)))return false;
            if(v.pending<0||v.waste<0||v.pending+v.waste>24)return false;
            if(t.spent+t.unused!==s.settings.budget||t.spent<0||t.unused<0||t.spent!==2*t.built+t.accepted+t.rejected+t.recycled+t.reassigned)return false;
            if(old.pending+old.waste+t.built-t.accepted-t.recycled!==v.pending+v.waste)return false;
            if(z.built+z.unserved!==z.offered||z.built!==z.accepted+z.rejected+z.expired+v.pending||z.rejected+z.expired!==z.recycled+v.waste)return false;
            if(t.built+t.unserved!==s.settings.demand||t.reassigned>1)return false;
          }
          if(new Set(m.policies.map(p=>s.policies[p].totals.offered)).size!==1)return false;
          before=s;
        }return true;
      });
      return {replay:JSON.stringify(replay.exportRun())===JSON.stringify(data),valid};
    }""",data)
    assert all(checks.values()),checks
    root.locator("#garden-reset").click()
    expect(root.locator("#garden-status")).to_have_text("Tick 0 · 0 tasks offered to each garden")
    page.set_viewport_size({"width":390,"height":844})
    button=root.locator("#garden-step")
    button.focus()
    button.press("Enter")
    expect(root.locator("#garden-status")).to_have_text("Tick 1 · 12 tasks offered to each garden")
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"), "P003 mobile horizontal overflow"
    page.screenshot(path=str(evidence / "garden-mobile.png"), full_page=True)
    print("P003 interaction and model checks passed: deterministic replay, equal inputs, compute and inventory conservation, worker and storage bounds, export, keyboard, mobile.",flush=True)

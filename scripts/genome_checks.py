"""P004 executed fixture and lineage checks on preview and public Pages."""
import json
from urllib.parse import urljoin
from playwright.sync_api import expect

def check_genome(page, base, evidence):
    page.set_viewport_size({"width":1440,"height":1000})
    response=page.goto(urljoin(base,"playground/appgenome-explorer.html"),wait_until="load")
    assert response and response.ok
    root=page.locator("#genome-lab")
    def verdict(accepted):
        expect(root.locator("#genome-verdict")).to_have_attribute("data-accepted",str(accepted).lower())
    def test(test_id,passed):
        expect(root.locator(f'[data-test="{test_id}"]')).to_have_attribute("data-pass",str(passed).lower())
    def create(parent,implementation="inherit",state="inherit",contract="inherit",network="inherit"):
        for name,value in [("parent",parent),("implementation",implementation),("state",state),("contract",contract),("network",network)]:
            root.locator("#genome-"+name).select_option(value)
        root.locator("#genome-create").click()
    verdict(True)
    create("mars-pizza","map")
    verdict(True)
    test("migration",True)
    create("variant-01","list")
    verdict(False)
    test("duplicate",False)
    test("promise",True)
    root.locator('[data-order="A"]').click()
    expect(root.locator("#genome-trial")).to_contain_text("Score: 3")
    root.locator("#genome-trial-reset").click()
    expect(root.locator("#genome-trial")).to_contain_text("Score: 2")
    create("variant-02",contract="remove")
    verdict(False)
    test("duplicate",False)
    test("promise",False)
    create("mars-pizza","fold")
    test("case",False)
    test("records",False)
    create("mars-pizza","map",state="empty")
    test("trace",True)
    test("migration",False)
    create("mars-pizza","map",network="allow")
    test("trace",True)
    test("network",False)
    verdict(False)
    page.screenshot(path=str(evidence/"appgenome-desktop.png"),full_page=True)
    with page.expect_download() as download:
        root.locator("#genome-export").click()
    data=json.loads(download.value.path().read_text())
    assert len(data["variants"])==7
    assert data["variants"][3]["parent"]=="variant-02"
    assert data["variants"][1]["evaluation"]["accepted"] is True
    assert data["variants"][6]["evaluation"]["accepted"] is False
    root.locator('[data-variant="variant-01"]').click()
    verdict(True)
    expect(root.locator("#genome-parent")).to_have_value("variant-01")
    checks=page.evaluate("""() => {
      const m=window.SBGenomeModel, a=m.create(), b=m.create();
      const options={implementation:"map",state:"empty",contract:"inherit",network:"inherit"};
      const child=a.derive("mars-pizza",options);
      const grand=a.derive(child.id,{...options,state:"inherit"});
      b.derive("mars-pizza",options);
      b.derive(child.id,{...options,state:"inherit"});
      const stateLost=grand.records.length===0&&!grand.evaluation.accepted;
      const deterministic=JSON.stringify(a.exportRun())===JSON.stringify(b.exportRun());
      const snapshot=a.inspect("mars-pizza");snapshot.records.push("bad");
      const isolated=a.inspect("mars-pizza").records.length===2;
      for(let i=3;i<m.limit;i++)a.derive("mars-pizza",{...options,state:"inherit"});
      let bounded=false;try{a.derive("mars-pizza",options);}catch(e){bounded=true;}
      return {stateLost,deterministic,isolated,bounded};
    }""")
    assert all(checks.values()),checks
    root.locator("#genome-reset").click()
    expect(root.locator("[data-variant]")).to_have_count(1)
    verdict(True)
    page.set_viewport_size({"width":390,"height":844})
    root.locator("#genome-implementation").select_option("list")
    root.locator("#genome-create").focus()
    root.locator("#genome-create").press("Enter")
    verdict(False)
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"),"P004 mobile horizontal overflow"
    page.screenshot(path=str(evidence/"appgenome-mobile.png"),full_page=True)
    print("P004 checks passed: executed behavior, migration, declaration policy, lineage, deterministic export, isolation, bounds, keyboard, mobile.",flush=True)

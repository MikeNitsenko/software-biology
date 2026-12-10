"""Browser checks shared by preview CI and deployed Pages smoke."""
from urllib.parse import urljoin
from playwright.sync_api import expect

def check_theseus(page, base, evidence):
    response = page.goto(urljoin(base, "playground/ship-of-theseus.html"), wait_until="load")
    assert response and response.ok, "P001 failed to load"
    root = page.locator("#theseus")
    result = root.locator("#theseus-result")
    lens = root.locator("#theseus-lens")
    def trait(name, value):
        expect(root.locator(f'[data-trait="{name}"]')).to_have_text(value)
    def same(value):
        expect(result).to_have_text("Same under this criterion." if value else "Different under this criterion.")
    def preset(name):
        root.locator(f'[data-preset="{name}"]').click()
    def action(name):
        root.locator(f'[data-action="{name}"]').click()
    for name in ("artifact", "lineage", "behavior", "instance", "purpose"):
        trait(name, "Preserved")
    same(True)
    expect(root.locator("#theseus-undo")).to_be_disabled()
    preset("rewrite")
    trait("artifact", "Changed")
    for name in ("lineage", "behavior", "instance", "purpose"):
        trait(name, "Preserved")
    same(True)
    lens.select_option("artifact")
    same(False)
    lens.select_option("all")
    same(False)
    page.screenshot(path=str(evidence / "theseus-desktop.png"), full_page=True)
    preset("fork")
    trait("artifact", "Preserved")
    trait("lineage", "Preserved")
    trait("instance", "Changed")
    lens.select_option("artifact")
    same(True)
    lens.select_option("instance")
    same(False)
    preset("independent")
    trait("lineage", "Changed")
    trait("behavior", "Preserved")
    lens.select_option("lineage")
    same(False)
    lens.select_option("behavior")
    same(True)
    root.locator("#theseus-reset").click()
    action("contract")
    trait("behavior", "Changed")
    same(False)
    expect(root.locator('[data-action="contract"]')).to_be_disabled()
    root.locator("#theseus-undo").click()
    same(True)
    action("purpose")
    trait("purpose", "Changed")
    trait("instance", "Changed")
    trait("lineage", "Preserved")
    expect(root.locator('[data-action="contract"]')).to_be_disabled()
    root.locator("#theseus-reset").click()
    expect(root.locator("#theseus-history li")).to_have_count(1)
    for name in ("artifact", "lineage", "behavior", "instance", "purpose"):
        trait(name, "Preserved")
    page.set_viewport_size({"width": 390, "height": 844})
    # Use keyboard activation, not just mouse input.
    button = root.locator('[data-action="rewrite"]')
    button.focus()
    button.press("Enter")
    trait("artifact", "Changed")
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"), "P001 mobile horizontal overflow"
    page.screenshot(path=str(evidence / "theseus-mobile.png"), full_page=True)
    print("P001 interaction checks passed: rewrite, fork, independent reconstruction, contract, purpose, lens, undo, reset, keyboard, mobile.", flush=True)

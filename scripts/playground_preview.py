"""Serve the actual rendered Jekyll output under the project URL prefix."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright, expect
from theseus_checks import check_theseus
from population_checks import check_population
from garden_checks import check_garden
from genome_checks import check_genome

def check_formal_foundations(page, base):
    for source in ('research/', 'references.html', 'journal/'):
        response = page.goto(base + source)
        assert response and response.ok, source
        page.get_by_role('main').get_by_role('link', name=re.compile(r'^R02\.1')).click()
        expect(page.get_by_role('heading', level=1)).to_have_text(
            'Software Biology: Semantic Heredity and Governed Evolution in the Age of AI-Generated Software'
        )
    expect(page.get_by_role('heading', name=re.compile(r'Falsifiable propositions for H01'))).to_be_visible()
    expect(page.get_by_role('row', name=re.compile(r'^H07'))).to_be_visible()
    print('R02.1 research page and three incoming links checked.', flush=True)

def main():
    evidence = Path("preview-evidence")
    evidence.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        shutil.copytree("_site", Path(directory) / "software-biology")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=directory))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}/software-biology/"
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                context = browser.new_context(viewport={"width": 1440, "height": 1000})
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.url.startswith(base) and r.status >= 400 else None)
                response = page.goto(base)
                assert response and response.ok
                page.get_by_role("navigation").get_by_role("link", name="Playground").click()
                expect(page.get_by_role("heading", name="just read the hypothesis. Try it.")).to_be_visible()
                page.get_by_role("link", name="Enter the experiment").click()
                expect(page.get_by_role("heading", name="When does an application stop being itself?")).to_be_visible()
                assert page.evaluate("Array.from(document.styleSheets).some(s => s.href && s.href.endsWith('/assets/site.css'))")
                check_theseus(page, base, evidence)
                check_population(page, base, evidence)
                check_garden(page, base, evidence)
                check_genome(page, base, evidence)
                check_formal_foundations(page, base)
                assert not errors, errors
                browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    print("Rendered Jekyll preview checks passed.", flush=True)

if __name__ == "__main__":
    main()

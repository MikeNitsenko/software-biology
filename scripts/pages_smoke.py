"""Read-only smoke test of the actual public Pages site, not a local build.

PR runs check the existing production site (not PR content). Main runs
require the served Jekyll revision to match the triggering commit.
"""
import json
import os
import time
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urldefrag
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright
from theseus_checks import check_theseus
from population_checks import check_population
from garden_checks import check_garden
from genome_checks import check_genome

BASE = "https://mikenitsenko.github.io/software-biology/"
EXPECTED = os.environ.get("EXPECTED_REVISION", "")
EVIDENCE = Path("pages-evidence")
REQUIRED = (
    "", "essays/", "essays/software-abundance.html",
    "essays/software-identity.html", "essays/software-populations.html",
    "essays/software-garden.html", "manifesto.html", "research/",
    "research/appgenome.html", "research/plan.html", "lab.html",
    "journal/", "references.html",
)

def within_site(url):
    u, b = urlsplit(url), urlsplit(BASE)
    return u.scheme == b.scheme and u.netloc == b.netloc and u.path.startswith(b.path)

def wait_for_revision():
    if not EXPECTED:
        print("BASELINE ONLY: checking currently deployed site; no PR preview or revision assertion.", flush=True)
        return None
    last = None
    for attempt in range(30):
        try:
            request = Request(BASE + "build-info.json?revision=" + EXPECTED + "&attempt=" + str(attempt),
                              headers={"Cache-Control": "no-cache", "User-Agent": "Software-Biology-Pages-Smoke"})
            with urlopen(request, timeout=10) as response:
                if not within_site(response.geturl()):
                    raise RuntimeError("Unexpected revision endpoint redirect")
                last = json.load(response).get("revision")
            if last == EXPECTED:
                print("Verified served revision: " + last, flush=True)
                return last
        except (OSError, ValueError, RuntimeError) as error:
            last = str(error)
        print(f"Waiting for deployed revision ({attempt + 1}/30): {last}", flush=True)
        if attempt < 29:
            time.sleep(15)
    raise RuntimeError(f"Expected deployment {EXPECTED} not observed; last result: {last}")

def run():
    EVIDENCE.mkdir(exist_ok=True)
    report = {"expected_revision": EXPECTED or None, "observed_revision": None,
              "pages": [], "errors": [], "status": "failed"}
    try:
        report["observed_revision"] = wait_for_revision()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            context = browser.new_context(viewport={"width": 1440, "height": 1000})
            # No third-party scripts, tracking, or requests outside this public site.
            context.route("**/*", lambda route: route.continue_() if within_site(route.request.url) else route.abort())
            page = context.new_page()
            errors = report["errors"]
            page.on("pageerror", lambda error: errors.append(f"JavaScript: {page.url}: {error}"))
            page.on("requestfailed", lambda req: errors.append(f"Request failed: {req.url}: {req.failure}") if within_site(req.url) else None)
            page.on("response", lambda res: errors.append(f"HTTP {res.status}: {res.url}") if within_site(res.url) and res.status >= 400 else None)

            pending = deque(urljoin(BASE, path) for path in REQUIRED)
            visited = set()
            # Only same-site links; never fetch arbitrary external destinations.
            while pending:
                url = pending.popleft()
                if url in visited:
                    continue
                if len(visited) >= 100:
                    raise RuntimeError("Crawl limit reached; expand the reviewed route set intentionally.")
                visited.add(url)
                response = page.goto(url, wait_until="load", timeout=20000)
                if response is None or not response.ok or not within_site(page.url):
                    errors.append(f"Navigation failed: {url}")
                    continue
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    # Same-site download links may legitimately be non-HTML.
                    report["pages"].append({"url": url, "status": response.status, "type": content_type})
                    continue
                if page.locator("main").count() != 1 or not page.locator("h1").count():
                    errors.append(f"Missing main content or heading: {url}")
                if "{{" in page.locator("main").inner_text():
                    errors.append(f"Possible unrendered Liquid expression: {url}")
                css_url = urljoin(BASE, "assets/site.css")
                stylesheet = page.request.get(css_url, timeout=10000)
                if not stylesheet.ok or "text/css" not in stylesheet.headers.get("content-type", ""):
                    errors.append(f"Stylesheet not served: {css_url}")
                if not page.locator('link[rel="stylesheet"]').count() or not page.evaluate("Array.from(document.styleSheets).some(s => s.href && s.href.endsWith('/assets/site.css'))"):
                    errors.append(f"Stylesheet missing from document: {url}")
                report["pages"].append({"url": url, "status": response.status, "title": page.title()})
                print(f"HTTP {response.status} {url} | {page.title()}", flush=True)
                for link in page.locator("a[href]").evaluate_all("(links) => links.map(a => a.href)"):
                    target, _ = urldefrag(link)
                    if within_site(target) and target not in visited:
                        pending.append(target)
                if url == BASE:
                    page.screenshot(path=str(EVIDENCE / "home-desktop.png"), full_page=True)
                if url.endswith("/essays/software-identity.html"):
                    page.screenshot(path=str(EVIDENCE / "essay-desktop.png"), full_page=True)

            page.set_viewport_size({"width": 390, "height": 844})
            for path, name in [("", "home-mobile"), ("essays/software-identity.html", "essay-mobile")]:
                response = page.goto(urljoin(BASE, path), wait_until="load", timeout=20000)
                if response is None or not response.ok:
                    errors.append(f"Mobile navigation failed: {path}")
                elif page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                    errors.append(f"Mobile horizontal overflow: {path}")
                page.screenshot(path=str(EVIDENCE / (name + ".png")), full_page=True)
            # PR baseline may still be the prior production version. Main must include P001.
            if EXPECTED:
                page.set_viewport_size({"width": 1440, "height": 1000})
                check_theseus(page, BASE, EVIDENCE)
                check_population(page, BASE, EVIDENCE)
                check_garden(page, BASE, EVIDENCE)
                check_genome(page, BASE, EVIDENCE)
                report["playground"] = "P001–P004 interaction checks passed"
            browser.close()
        # Check the revision again to catch a deployment changing during the crawl.
        if EXPECTED:
            report["observed_revision"] = wait_for_revision()
        if report["errors"]:
            raise RuntimeError("\n".join(report["errors"]))
        report["status"] = "passed"
    except Exception as error:
        report["errors"].append(str(error))
        raise
    finally:
        (EVIDENCE / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2), flush=True)

if __name__ == "__main__":
    run()

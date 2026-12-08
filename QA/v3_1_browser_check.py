"""Browser smoke tests against isolated application data.

Start the app with ROUTER_LANG=en and a new, empty ROUTER_HISTORY_PATH, then set ROUTER_TEST_URL
(and QA_DEMO=1 for a demo server). Optionally set ROUTER_BROWSER_PATH to a Chromium executable.
"""
import json
import os
from pathlib import Path
from time import perf_counter
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

shots = Path("QA/screenshots/v3_1/after")
shots.mkdir(parents=True, exist_ok=True)
url = os.environ["ROUTER_TEST_URL"]
demo = os.environ.get("QA_DEMO") == "1"


def settled_click(locator):
    """Streamlit briefly keeps the previous run's widgets while it reruns; wait for a single match."""
    expect(locator).to_have_count(1)
    locator.click()

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("ROUTER_BROWSER_PATH"))
    for run in range(3 if demo else 1):
        page = browser.new_page(viewport={"width":1440,"height":980})
        if demo:
            page.context.route("**/*", lambda route: route.continue_()
                               if urlsplit(route.request.url).hostname == urlsplit(url).hostname else route.abort())
        start = perf_counter()
        page.goto(url)
        if demo:
            expect(page.get_by_text("Classroom demo", exact=False)).to_be_visible()
            page.get_by_role("button", name="Start Guided Demo").click()
            expect(page.get_by_text("Step 1 of 6")).to_be_visible()
            page.get_by_role("button", name="Next", exact=True).click()
            page.get_by_role("button",name="Load example task").click()
            expect(page.get_by_role("textbox",name="What do you want to accomplish?")).to_have_value(
                json.loads(Path("demo/tasks.json").read_text())["Coding"]
            )
        else:
            # The onboarding tip never blocks the form: the input is usable straight away.
            expect(page.get_by_role("textbox",name="What do you want to accomplish?")).to_be_visible()
            page.get_by_role("button",name="Start using").click()
            expect(page.get_by_text("Which AI tools do you use?", exact=False).first).to_be_visible()
            settled_click(page.get_by_role("button",name="Continue",exact=True))
            expect(page.get_by_text("connect your browser and local logs",exact=False)).to_be_visible()
            settled_click(page.get_by_role("button",name="Continue",exact=True))
            expect(page.get_by_text("Collection stays off",exact=False)).to_be_visible()
            settled_click(page.get_by_role("button",name="Done",exact=True))
            page.get_by_role("button",name="Solve a math problem").click()
            expect(page.get_by_role("textbox",name="What do you want to accomplish?")).to_have_value(
                "Solve this probability problem: what is the chance that two dice sum to 7?")
        page.get_by_role("button",name="Recommend",exact=True).click()
        expect(page.get_by_text("How did it go?",exact=True).first).to_be_visible(timeout=20000)
        print("demo" if demo else "first recommendation", run+1, round(perf_counter()-start,2))
        page.screenshot(path=shots / ("demo.png" if demo else "recommend.png"))
        if demo:
            sidebar = page.get_by_test_id("stSidebar")
            sidebar.get_by_text("AI Usage",exact=True).click()
            page.get_by_role("button",name="Run Sample Collectors").click()
            expect(page.get_by_text("Imported 0 new sample events.")).to_be_visible()
            sidebar.get_by_text("Batch Optimization",exact=True).click()
            page.get_by_role("button",name="Load batch preset").click()
            expect(page.get_by_role("textbox",name="Tasks, one per line")).to_have_value(
                json.loads(Path("demo/tasks.json").read_text())["Batch"]
            )
            page.get_by_role("button",name="Optimize assignments").click()
            expect(page.get_by_text("Optimal estimated cost",exact=False)).to_be_visible()
            sidebar.get_by_text("Research",exact=True).click()
            expect(page.get_by_text("Held-out research results")).to_be_visible()
            page.get_by_role("button",name="Reset Demo").click()
            expect(page.get_by_text("Classroom demo", exact=False)).to_be_visible()
        else:
            page.get_by_role("button",name="Save recommendation").click()
            expect(page.get_by_text("Recommendation saved to History.")).to_be_visible()
            page.get_by_test_id("stSidebar").get_by_text("My Usage",exact=True).click()
            expect(page.get_by_role("button",name="Export report (HTML)")).to_be_visible()
            with page.expect_download() as download:
                page.get_by_role("button",name="Export report (HTML)").click()
            assert "Data limitations" in download.value.path().read_text()
            page.screenshot(path=shots/"usage.png")
            page.get_by_test_id("stSidebar").get_by_text("Settings",exact=True).click()
            expect(page.get_by_text("Pair this browser",exact=False)).to_have_count(0)
            expect(page.get_by_role("button",name="Create pairing code")).to_be_visible()
            expect(page.get_by_text("Danger zone",exact=True)).to_be_visible()
            page.screenshot(path=shots/"settings.png")
        print("complete demo" if demo else "recommendation, export and settings", round(perf_counter()-start,2))
        page.close()
    if not demo:
        # A new visitor on a 1280×900 window: open → example → Recommend is two clicks, and the recommended
        # model name is on the first screen without scrolling.
        fresh = browser.new_page(viewport={"width":1280,"height":900})
        fresh.goto(url)
        clicks = 0
        fresh.get_by_role("button",name="Write an email").click(); clicks += 1
        expect(fresh.get_by_role("textbox",name="What do you want to accomplish?")).to_have_value(
            "Write an email to my professor asking for a two-day extension on the assignment.")
        fresh.get_by_role("button",name="Recommend",exact=True).click(); clicks += 1
        expect(fresh.get_by_text("How did it go?",exact=True).first).to_be_visible(timeout=20000)
        print("clicks to first recommendation", clicks)
        name = fresh.get_by_test_id("stMain").locator("h2").first
        expect(name).to_be_visible()
        box = name.bounding_box()
        scrolled = fresh.evaluate("Math.max(scrollY, ...[...document.querySelectorAll('*')].map(e => e.scrollTop))")
        assert scrolled == 0 and box["y"] >= 0 and box["y"] + box["height"] <= 900, (scrolled, box)
        print("model name on first screen at y =", round(box["y"]), "of 900:", name.inner_text())
        fresh.screenshot(path=shots/"first-screen-1280x900.png")
        fresh.close()
        mobile = browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        mobile.goto(url)
        expect(mobile.get_by_role("button",name="Recommend",exact=True)).to_be_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
        mobile.screenshot(path=shots/"mobile.png")

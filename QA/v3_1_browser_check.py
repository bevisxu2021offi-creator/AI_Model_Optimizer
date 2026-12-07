"""Browser smoke tests against isolated application data. Set ROUTER_TEST_URL."""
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
            page.get_by_role("button",name="Start using").click()
            expect(page.get_by_text("Which AI tools do you use?", exact=True)).to_be_visible()
            page.get_by_role("button",name="Continue",exact=True).click()
            expect(page.get_by_text("You can connect browser tools",exact=False)).to_be_visible()
            page.get_by_role("button",name="Continue",exact=True).click()
            expect(page.get_by_text("Collection stays off",exact=False)).to_be_visible()
            page.get_by_role("button",name="Continue to recommendation").click()
            expect(page.get_by_role("textbox",name="What do you want to accomplish?")).to_be_visible()
            page.get_by_role("textbox",name="What do you want to accomplish?").fill("Help me solve a probability problem.")
        page.get_by_role("button",name="Recommend",exact=True).click()
        expect(page.get_by_text("Historical configuration. Live availability is unverified.",exact=True)).to_be_visible(timeout=12000)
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
            page.screenshot(path=shots/"settings.png")
        print("complete demo" if demo else "recommendation, export and settings", round(perf_counter()-start,2))
        page.close()
    if not demo:
        mobile = browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        mobile.goto(url)
        expect(mobile.get_by_role("button",name="Recommend",exact=True)).to_be_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
        mobile.screenshot(path=shots/"mobile.png")

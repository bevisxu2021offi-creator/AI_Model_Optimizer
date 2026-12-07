"""Run with ROUTER_DEMO=1 server and a synthetic database."""
import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import APP_PORT, DEMO_PORT  # noqa: E402

URL = os.environ.get("ROUTER_TEST_URL", f"http://127.0.0.1:{DEMO_PORT}")
SHOTS = Path("QA/screenshots/v3")
SHOTS.mkdir(exist_ok=True)


def navigate(page, label):
    page.get_by_test_id("stSidebar").get_by_text(label, exact=True).click()
    expect(page.get_by_role("heading", name=label, exact=True)).to_be_visible()


with sync_playwright() as engine:
    browser = engine.chromium.launch(executable_path=os.environ.get("ROUTER_BROWSER_PATH"))
    for run in range(3):
        context = browser.new_context(viewport={"width": 1440, "height": 980})
        unrelated = []
        def allow_local(route):
            if route.request.url.startswith(URL + "/"):
                route.continue_()
            else:
                unrelated.append(route.request.url.split("/")[2])
                route.abort()
        context.route("**/*", allow_local)
        page = context.new_page()
        page.goto(URL + "/")
        expect(page.get_by_text("Classroom demo", exact=False)).to_be_visible(timeout=25000)
        expect(page.get_by_text("1,274", exact=True)).to_be_visible()
        page.get_by_role("button", name="Run Sample Collectors").click()
        expect(page.get_by_text("Imported 0 new sample events.")).to_be_visible()
        navigate(page, "New Task")
        page.get_by_role("button", name="Load task preset").click()
        expect(page.get_by_role("textbox", name="Task", exact=True)).to_have_value(
            "Debug a Python script that groups sales by month and validate the output.")
        page.get_by_role("button", name="Optimize assignments").click()
        expect(page.get_by_text("Optimal estimated cost", exact=False)).to_be_visible(timeout=20000)
        if run == 0:
            page.screenshot(path=SHOTS / "demo-recommendation.png")
        navigate(page, "Batch Optimization")
        page.get_by_role("button", name="Load batch preset").click()
        page.get_by_role("button", name="Optimize assignments").click()
        expect(page.get_by_text("Optimal estimated cost", exact=False)).to_be_visible()
        budget = page.get_by_role("spinbutton", name="Total estimated budget")
        budget.fill("0")
        budget.press("Enter")
        page.get_by_role("button", name="Optimize assignments").click()
        expect(page.get_by_text("Solver status", exact=False)).to_be_visible()
        navigate(page, "History")
        expect(page.get_by_text("Cold start", exact=False)).to_be_visible()
        page.get_by_role("button", name="Save rating").click()
        expect(page.get_by_text("Cold start", exact=False)).not_to_be_visible()
        navigate(page, "Research")
        expect(page.get_by_text("Held-out research results")).to_be_visible()
        expect(page.get_by_text("V2 comparison")).to_be_visible(timeout=20000)
        expect(page.get_by_test_id("stImage").first).to_be_visible()
        if run == 0:
            page.screenshot(path=SHOTS / "demo-research.png")
        page.get_by_role("button", name="Reset Demo").click()
        navigate(page, "History")
        expect(page.get_by_text("Cold start", exact=False)).to_be_visible()
        navigate(page, "AI Usage")
        expect(page.get_by_text("1,274", exact=True)).to_be_visible()
        print(f"Demo run {run + 1} passed (external requests blocked: {len(unrelated)}).")
        context.close()

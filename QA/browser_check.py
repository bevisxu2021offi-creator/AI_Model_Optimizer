import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import APP_PORT, DEMO_PORT  # noqa: E402

URL = os.environ.get("ROUTER_TEST_URL", f"http://127.0.0.1:{APP_PORT}")
SHOTS = Path("QA/screenshots")
SHOTS.mkdir(exist_ok=True)


def select(page, name):
    page.get_by_test_id("stSidebar").get_by_text(name, exact=True).click()
    expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("ROUTER_BROWSER_PATH"), headless=True)
    page = browser.new_page(viewport={"width": 1420, "height": 1000})
    page.goto(URL)
    optimize = page.get_by_role("button", name="Optimize assignments")
    expect(optimize).to_be_visible(timeout=30000)
    optimize.click()
    expect(page.get_by_text("Optimal estimated cost", exact=False)).to_be_visible()
    page.screenshot(path=SHOTS / "router-desktop.png")
    budget = page.get_by_role("spinbutton", name="Total estimated budget")
    budget.fill("0")
    budget.press("Enter")
    optimize.click()
    expect(page.get_by_text("Solver status: Infeasible", exact=False)).to_be_visible()
    select(page, "Batch Optimization")
    tasks = page.get_by_role("textbox", name="Tasks, one per line")
    tasks.fill("Help me solve a probability problem.\nDebug a complex Python script.")
    tasks.press("Tab")
    expect(page.get_by_role("combobox", name="Task 2 category")).to_be_visible()
    select(page, "Overview")
    expect(page.get_by_text("No usage in this time range", exact=False)).to_be_visible()
    select(page, "History")
    page.locator('input[type=file]').first.set_input_files({
        "name": "usage.csv", "mimeType": "text/csv",
        "buffer": b"timestamp,model_id,total_tokens,token_measurement\n2026-12-07T12:00:00Z,demo-model,321,measured\n",
    })
    page.get_by_role("button", name="Import usage").click()
    expect(page.get_by_text("Imported 1 events.")).to_be_visible()
    page.get_by_role("button", name="Import usage").click()
    expect(page.get_by_text("Imported 0 events.")).to_be_visible()
    select(page, "AI Usage")
    page.get_by_role("combobox", name="Time range").click()
    page.get_by_text("All time", exact=True).click()
    expect(page.get_by_text("Reported total tokens")).to_be_visible()
    expect(page.get_by_text("321", exact=True).first).to_be_visible()
    expect(page.get_by_text("Import usage metadata")).not_to_be_visible()
    page.keyboard.press("Escape")
    expect(page.get_by_role("combobox", name="Time range")).to_have_attribute("aria-expanded", "false")
    page.screenshot(path=SHOTS / "usage-desktop.png")
    select(page, "New Task")
    page.get_by_text("API catalog + personal ratings", exact=True).click()
    expect(page.get_by_text("Unverified candidates")).to_be_visible()
    optimize.click()
    expect(page.get_by_text("Solver status: Infeasible", exact=False)).to_be_visible()
    select(page, "History")
    page.locator('input[type=file]').nth(1).set_input_files({
        "name": "ratings.csv", "mimeType": "text/csv",
        "buffer": b"task_category,model_used,quality_score\nmath,gpt-5.4-mini-2026-03-17,0.90\n",
    })
    page.get_by_role("button", name="Import CSV").click()
    expect(page.get_by_text("Cold start", exact=False)).not_to_be_visible()
    select(page, "New Task")
    page.get_by_text("API catalog + personal ratings", exact=True).click()
    optimize.click()
    expect(page.get_by_text("Optimal estimated cost", exact=False)).to_be_visible()
    select(page, "Settings")
    expect(page.get_by_text("Local data sources")).to_be_visible()
    select(page, "Models")
    expect(page.get_by_text("API model catalog")).to_be_visible()
    select(page, "Insights")
    expect(page.get_by_text("Personal outcome evidence")).to_be_visible()
    select(page, "Research")
    expect(page.get_by_text("Held-out research results")).to_be_visible()
    page.screenshot(path=SHOTS / "research-desktop.png")

    mobile = browser.new_page(viewport={"width":390,"height":844}, is_mobile=True, has_touch=True)
    mobile.goto(URL)
    expect(mobile.get_by_role("button", name="Optimize assignments")).to_be_visible(timeout=30000)
    mobile.get_by_role("button", name="Optimize assignments").click()
    result = mobile.get_by_text("Optimal estimated cost", exact=False)
    expect(result).to_be_visible()
    result.scroll_into_view_if_needed()
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    mobile.screenshot(path=SHOTS / "router-mobile.png")
    print("Browser checks passed")

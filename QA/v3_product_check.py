"""Smoke-test current API cold start and mobile route against an isolated app."""
import os

from playwright.sync_api import expect, sync_playwright

URL = os.environ["ROUTER_TEST_URL"]


def navigation(page, name):
    page.get_by_test_id("stSidebar").get_by_text(name, exact=True).click()
    expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.environ.get("ROUTER_BROWSER_PATH"))
    page = browser.new_page(viewport={"width":1440,"height":1000})
    page.goto(URL)
    page.get_by_text("API catalog + personal ratings", exact=True).click()
    expect(page.get_by_text("Unverified candidates")).to_be_visible()
    navigation(page, "History")
    page.locator("input[type=file]").nth(1).set_input_files({
        "name":"ratings.csv","mimeType":"text/csv",
        "buffer":b"task_category,model_used,quality_score\nmath,gpt-5.4-mini-2026-03-17,0.9\n",
    })
    page.get_by_role("button", name="Import CSV").click()
    expect(page.get_by_text("Cold start", exact=False)).not_to_be_visible()
    navigation(page, "New Task")
    page.get_by_text("API catalog + personal ratings", exact=True).click()
    page.get_by_role("button",name="Optimize assignments").click()
    expect(page.get_by_text("Optimal estimated cost",exact=False)).to_be_visible()
    duration = page.get_by_role("spinbutton", name="Maximum p90 call duration", exact=False)
    duration.fill("5")
    duration.press("Enter")
    page.get_by_role("button",name="Optimize assignments").click()
    expect(page.get_by_text("Solver status: Infeasible",exact=False)).to_be_visible()
    navigation(page, "Settings")
    expect(page.get_by_text("Local data sources")).to_be_visible()
    expect(page.get_by_text("Model catalog updates")).to_be_visible()
    page.screenshot(path="QA/screenshots/v3/product-settings.png")
    mobile = browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    mobile.goto(URL)
    mobile.get_by_text("RouterBench replay", exact=True).click()
    mobile.get_by_role("button",name="Optimize assignments").click()
    result = mobile.get_by_text("Optimal estimated cost",exact=False)
    expect(result).to_be_visible()
    result.scroll_into_view_if_needed()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
    mobile.screenshot(path="QA/screenshots/v3/product-mobile.png")
    print("Desktop API cold start, feedback unlock, settings, and mobile route passed.")

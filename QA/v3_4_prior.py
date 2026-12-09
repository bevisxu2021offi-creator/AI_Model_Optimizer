"""V3.4 stage 3 in real Chrome: the card names its benchmark basis, the footer credits the sources, Settings shows
the data dates and a password-type key field. Fresh data and catalog folders; HOME is the temporary folder.

    PLAYWRIGHT_CHROMIUM_EXECUTABLE=".../Google Chrome" .venv/bin/python QA/v3_4_prior.py
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from playwright.sync_api import sync_playwright  # noqa: E402

from tests.e2e.conftest import running_app  # noqa: E402
from tests.playwright_browser import launch_options  # noqa: E402

SHOTS = ROOT / "QA/screenshots/v3_4/prior"
SHOTS.mkdir(parents=True, exist_ok=True)


def main():
    facts = {}
    with tempfile.TemporaryDirectory() as folder, running_app(Path(folder), HOME=folder) as app, \
            sync_playwright() as playwright:
        browser = playwright.chromium.launch(**launch_options())
        page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1400})
        page.goto(app.url)
        box = page.get_by_role("textbox", name="你想让 AI 帮你做什么？")
        box.wait_for(timeout=60000)
        for name, task in (("1-card-en-code", "Write a Python function that sums sales by month."),
                           ("2-card-zh", "帮我写一封委婉拒绝客户加价要求的商务邮件")):
            box.fill(task)
            page.get_by_role("button", name="推荐模型").click()
            page.locator(".aio-result").wait_for(timeout=60000)
            page.wait_for_timeout(800)
            facts[name] = {"chip": page.locator(".aio-chip").first.inner_text(),
                           "explain": page.locator(".aio-explain").first.inner_text()}
            page.screenshot(path=SHOTS / f"{name}.png", full_page=True)
        page.get_by_text("为什么这样推荐", exact=True).first.click()
        page.wait_for_timeout(500)
        facts["why_prior_line"] = next((line for line in page.locator("li").all_inner_texts() if "初始估计" in line), None)
        footer = page.get_by_text("效果评估数据来源", exact=False).first
        footer.scroll_into_view_if_needed()
        facts["footer"] = footer.inner_text()
        page.screenshot(path=SHOTS / "3-footer.png")
        page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).click()
        group = page.locator(".st-key-set-models")
        group.wait_for(timeout=60000)
        group.get_by_text("效果评估数据").first.scroll_into_view_if_needed()
        page.wait_for_timeout(800)
        facts["settings_dates"] = group.get_by_text("LMArena 排行榜", exact=False).first.inner_text()
        facts["key_field_type"] = group.locator("input[type=password]").first.get_attribute("type")
        group.screenshot(path=SHOTS / "4-settings.png")
        browser.close()
    (SHOTS / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2))
    print(json.dumps(facts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

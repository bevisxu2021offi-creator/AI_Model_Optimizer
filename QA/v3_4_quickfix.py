"""V3.4 stage 0 before/after screenshots for P4, P5, P8 and P9, in real Chromium with a fresh data folder.

    .venv/bin/python QA/v3_4_quickfix.py before     # on the code before the fixes
    .venv/bin/python QA/v3_4_quickfix.py after

PLAYWRIGHT_CHROMIUM_EXECUTABLE picks the browser (system Chrome is fine: no extension is loaded here).
HOME points at the temporary folder so the screenshots show no paths from this computer.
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

STAGE = sys.argv[1] if len(sys.argv) > 1 else "after"
SHOTS = ROOT / "QA/screenshots/v3_4" / STAGE
SHOTS.mkdir(parents=True, exist_ok=True)


def ask(page, task):
    box = page.get_by_role("textbox", name="你想让 AI 帮你做什么？")
    box.fill(task)
    page.get_by_role("button", name="推荐模型").click()
    page.locator(".aio-result").wait_for(timeout=60000)
    page.wait_for_timeout(800)


def main():
    facts = {}
    with tempfile.TemporaryDirectory() as folder, running_app(Path(folder), HOME=folder) as app, sync_playwright() as playwright:
        browser = playwright.chromium.launch(**launch_options())
        page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 900})
        page.goto(app.url)
        page.get_by_role("textbox", name="你想让 AI 帮你做什么？").wait_for(timeout=60000)

        # P4: the per-task limit a new user gets without setting anything
        ask(page, "帮我调试一个 Python 多线程死锁问题")
        more = page.get_by_text("更多选项", exact=False).first
        more.scroll_into_view_if_needed()
        more.click()
        page.get_by_text("为什么这样推荐", exact=True).first.click()
        page.wait_for_timeout(500)
        page.screenshot(path=SHOTS / "p4-limit.png", full_page=True)
        facts["p4_why_limit_line"] = next((line for line in page.locator("li").all_inner_texts()
                                           if "每次" in line), None)
        facts["p4_limit_inputs"] = page.locator("input[type=number]").evaluate_all("els => els.map(e => e.value)")

        # P5: alternatives under the default floor
        ask(page, "Write a Python function that sums sales by month.")
        alts = page.get_by_text("也可以考虑", exact=False).first
        alts.scroll_into_view_if_needed()
        page.screenshot(path=SHOTS / "p5-alternatives.png")
        facts["p5_below_floor_lines"] = page.get_by_text("效果下限", exact=False).count()
        facts["p7_middle_dots"] = page.locator("[data-testid=stCaptionContainer]").filter(has_text="·").count()

        # P9: footer row and the connect tip's two buttons
        page.mouse.wheel(0, 4000)
        page.wait_for_timeout(500)
        page.screenshot(path=SHOTS / "p9-footer.png")
        boxes = {}
        for name in ("实验室", "隐私说明", "启动离线 Demo"):
            box = page.get_by_text(name, exact=True).last.bounding_box(timeout=5000)
            boxes[name] = round(box["y"] + box["height"] / 2, 1) if box else None
        facts["p9_footer_centres"] = boxes
        connect = page.locator(".st-key-tip-connect button").bounding_box()
        close = page.locator(".st-key-tip-close button").bounding_box()
        facts["p9_tip_gap_px"] = round(close["x"] - (connect["x"] + connect["width"]), 1) if connect and close else None

        # P8: sync instructions in Settings
        page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).click()
        page.get_by_text("连接其他来源（可选）", exact=False).first.wait_for(timeout=30000)
        page.get_by_text("连接其他来源（可选）", exact=False).first.click()
        page.wait_for_timeout(800)
        sync = page.get_by_text("后台同步", exact=False).or_(page.get_by_text("定时同步", exact=False)).first
        sync.scroll_into_view_if_needed()
        page.screenshot(path=SHOTS / "p8-sync-text.png")
        facts["p8_sync_text"] = sync.inner_text()
        browser.close()
    (SHOTS / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2))
    print(json.dumps(facts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

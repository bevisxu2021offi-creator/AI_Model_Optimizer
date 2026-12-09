"""Stage 1 "before" screenshots: the current app and extension, Chinese UI, fresh data folder, real Chromium.

Also runs new-user script A against the current version as a baseline (time, clicks, dead ends).
Writes QA/screenshots/v3_3/before/*.png and QA/screenshots/v3_3/before/baseline.json. Run from the root:

    .venv/bin/python QA/v3_3_before.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import extension_launch_options  # noqa: E402
APP_PORT, BRIDGE_PORT = int(os.environ.get("QA_APP_PORT", 8551)), int(os.environ.get("QA_BRIDGE_PORT", 8555))
SHOTS = ROOT / "QA/screenshots/v3_3/before"
SHOTS.mkdir(parents=True, exist_ok=True)
TASK = "帮我把这段英文邮件改得更礼貌，并翻译成中文"
JARGON = ("历史基准", "证据", "游标")


def wait_for(url, seconds=60):
    for _ in range(seconds * 2):
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except OSError:
            time.sleep(0.5)
    raise SystemExit(f"{url} did not answer")


def settle(page):
    page.wait_for_timeout(400)
    expect(page.get_by_test_id("stStatusWidget")).to_have_count(0, timeout=30000)
    page.wait_for_timeout(300)


with tempfile.TemporaryDirectory() as scratch:
    scratch = Path(scratch)
    env = {**os.environ, "ROUTER_DATA_DIR": str(scratch / "data"), "ROUTER_LANG": "zh",
           "ROUTER_BRIDGE_PORT": str(BRIDGE_PORT), "ROUTER_HISTORY_PATH": str(scratch / "data/history.sqlite")}
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.port", str(APP_PORT)], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    extension = scratch / "ext/chrome"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    baseline = {}
    try:
        wait_for(f"http://127.0.0.1:{APP_PORT}/_stcore/health")
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(
                str(scratch / "profile"), **extension_launch_options(headless=True), locale="zh-CN",
                viewport={"width": 1280, "height": 900},
                args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            ext_id = worker.url.split("/")[2]
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))

            # Script A against the current version.
            start = time.perf_counter()
            page.goto(f"http://127.0.0.1:{APP_PORT}/")
            page.wait_for_timeout(1000)
            page.screenshot(path=SHOTS / "01-home-at-1s.png")
            body = page.locator("body").inner_text().strip()
            baseline["visible_text_at_1s"] = len(body)
            expect(page.get_by_role("textbox").first).to_be_visible(timeout=30000)
            baseline["seconds_to_input_visible"] = round(time.perf_counter() - start, 1)
            settle(page)
            page.screenshot(path=SHOTS / "02-home.png", full_page=True)
            baseline["primary_buttons_on_home"] = page.locator("button[kind=primary], button[data-testid=stBaseButton-primary]").count()
            clicks = 0
            page.get_by_role("textbox").first.fill(TASK)
            page.get_by_role("button", name="推荐", exact=True).click()
            clicks += 1
            settle(page)
            page.screenshot(path=SHOTS / "03-result.png", full_page=True)
            text = page.locator("[data-testid=stMain]").inner_text()
            baseline["jargon_on_result"] = [word for word in JARGON if word in text]
            baseline["result_marked_historical"] = "历史基准" in text
            go = page.get_by_role("link").filter(has_text="打开")
            baseline["result_has_open_site_link"] = go.count() > 0
            baseline["seconds_to_result"] = round(time.perf_counter() - start, 1)
            baseline["clicks_to_result"] = clicks

            sidebar = page.get_by_test_id("stSidebar")
            for index, name in enumerate(("我的用量", "模型", "设置"), start=4):
                sidebar.get_by_text(name, exact=True).click()
                settle(page)
                page.screenshot(path=SHOTS / f"0{index}-{['usage', 'models', 'settings'][index - 4]}.png",
                                full_page=True)
            more = sidebar.get_by_text("更多工具", exact=False)
            if more.count():
                more.first.click()
                page.wait_for_timeout(500)
                page.screenshot(path=SHOTS / "07-more-tools.png")

            popup = context.new_page()
            popup.on("pageerror", lambda error: errors.append(str(error)))
            popup.set_viewport_size({"width": 360, "height": 620})
            popup.goto(f"chrome-extension://{ext_id}/popup.html")
            popup.wait_for_timeout(800)
            popup.screenshot(path=SHOTS / "08-popup-unpaired.png")
            popup.locator("#task").fill(TASK)
            popup.locator("#ask").click()
            popup.wait_for_timeout(1200)
            baseline["popup_unpaired_answer"] = popup.locator("#answer").inner_text()
            popup.screenshot(path=SHOTS / "09-popup-unpaired-dead-end.png")
            popup.get_by_role("button", name="Settings", exact=True).click()
            popup.wait_for_timeout(300)
            popup.screenshot(path=SHOTS / "10-popup-settings.png", full_page=True)
            baseline["popup_language"] = "en" if "Recommend" in popup.locator("body").inner_text() else "zh"
            baseline["page_errors"] = errors
            context.close()
    finally:
        server.terminate()
        server.wait(10)
    (SHOTS / "baseline.json").write_text(json.dumps(baseline, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(baseline, indent=2, ensure_ascii=False))

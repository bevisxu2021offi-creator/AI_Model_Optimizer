"""Stage 2 acceptance in real Chromium: top navigation, lab menu, footer links, language switch, first paint.

Fresh data folder, Chinese browser. Every step clicks the real control. Run from the project root:

    .venv/bin/python QA/v3_3_frame.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import launch_options  # noqa: E402
PORT = int(os.environ.get("QA_APP_PORT", 8561))
SHOTS = ROOT / "QA/screenshots/v3_3/after"
SHOTS.mkdir(parents=True, exist_ok=True)


def wait_for(url, seconds=60):
    for _ in range(seconds * 2):
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except OSError:
            time.sleep(0.5)
    raise SystemExit(f"{url} did not answer")


with tempfile.TemporaryDirectory() as scratch:
    scratch = Path(scratch)
    env = {**os.environ, "ROUTER_DATA_DIR": str(scratch / "data"), "ROUTER_BRIDGE_PORT": "8565",
           "ROUTER_HISTORY_PATH": str(scratch / "data/history.sqlite")}
    env.pop("ROUTER_LANG", None)  # the language must follow the browser
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.port", str(PORT)], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    result = {}
    try:
        wait_for(f"http://127.0.0.1:{PORT}/_stcore/health")
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(**launch_options())
            page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            start = time.perf_counter()
            page.goto(f"http://127.0.0.1:{PORT}/")
            expect(page.get_by_text("AI Optimizer", exact=True).first).to_be_visible(timeout=15000)
            result["seconds_to_brand"] = round(time.perf_counter() - start, 2)
            page.wait_for_timeout(1000 - min(1000, int(result["seconds_to_brand"] * 1000)))
            page.screenshot(path=SHOTS / "s2-01-at-1s.png")
            expect(page.get_by_role("textbox").first).to_be_visible(timeout=30000)
            result["seconds_to_input"] = round(time.perf_counter() - start, 2)
            page.wait_for_timeout(500)
            page.screenshot(path=SHOTS / "s2-02-home.png")
            for label, file in (("用量", "s2-03-usage.png"), ("设置", "s2-04-settings.png")):
                page.get_by_role("link", name=label, exact=True).first.click()
                expect(page.get_by_role("heading", name=label, exact=True)).to_be_visible(timeout=20000)
                if label == "设置":  # Models and prices moved into Settings
                    expect(page.get_by_role("heading", name="模型与价格")).to_be_visible(timeout=20000)
                page.wait_for_timeout(800)
                page.screenshot(path=SHOTS / file)
            page.get_by_test_id("stTopNavSection").click()
            page.wait_for_timeout(400)
            page.screenshot(path=SHOTS / "s2-05-lab-menu.png")
            page.get_by_role("menuitem", name="批量优化").click()
            expect(page.get_by_role("heading", name="批量优化", exact=True)).to_be_visible(timeout=20000)
            page.screenshot(path=SHOTS / "s2-06-batch.png")
            page.get_by_role("link", name="隐私说明", exact=True).first.click()
            expect(page.get_by_role("heading", name="隐私说明", exact=True)).to_be_visible(timeout=20000)
            page.screenshot(path=SHOTS / "s2-07-privacy.png", full_page=True)
            page.get_by_role("link", name="实验室", exact=True).last.click()
            expect(page.get_by_role("heading", name="实验室", exact=True)).to_be_visible(timeout=20000)
            page.screenshot(path=SHOTS / "s2-08-lab-page.png", full_page=True)
            page.get_by_test_id("stMain").evaluate("element => element.scrollTo(0, 0)")
            page.get_by_test_id("stSelectbox").first.click()
            page.get_by_role("option", name="English").click()
            expect(page.get_by_role("heading", name="Lab", exact=True)).to_be_visible(timeout=20000)
            page.screenshot(path=SHOTS / "s2-09-english.png")
            result["page_errors"] = errors
            browser.close()
    finally:
        server.terminate()
        server.wait(10)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    assert not result.get("page_errors"), result

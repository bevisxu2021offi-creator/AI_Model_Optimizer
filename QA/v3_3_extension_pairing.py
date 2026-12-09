"""Real-browser acceptance for the fixed extension ID: app Settings → pairing code → extension popup → Connected.

Starts its own app server on spare ports with a throwaway data folder, so a running copy of the app (and its
bridge on 8515) is not touched. Run from the project root:

    .venv/bin/python QA/v3_3_extension_pairing.py
"""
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
from tests.playwright_browser import extension_launch_options  # noqa: E402
sys.path.insert(0, str(ROOT))
from src.extension_id import EXTENSION_ID  # noqa: E402

APP_PORT, BRIDGE_PORT = int(os.environ.get("QA_APP_PORT", 8541)), int(os.environ.get("QA_BRIDGE_PORT", 8545))
SHOTS = ROOT / "QA/screenshots/v3_3"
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
    env = {**os.environ, "ROUTER_DATA_DIR": str(scratch / "data"), "ROUTER_LANG": "zh",
           "ROUTER_BRIDGE_PORT": str(BRIDGE_PORT)}
    # A new, empty history file: with only ROUTER_DATA_DIR set, the app would migrate the project's old
    # data/personal_history.sqlite (and any pairing in it) on first start.
    env["ROUTER_HISTORY_PATH"] = str(scratch / "data/personal_history.sqlite")
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.port", str(APP_PORT)], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    extension = scratch / "Somewhere permanent/chrome"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    try:
        wait_for(f"http://127.0.0.1:{APP_PORT}/_stcore/health")
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(
                str(scratch / "profile"), **extension_launch_options(headless=True), viewport={"width": 1280, "height": 900},
                args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            loaded = worker.url.split("/")[2]
            assert loaded == EXTENSION_ID, (loaded, EXTENSION_ID)
            print("extension loaded with the fixed ID", loaded)

            app = context.new_page()
            errors = []
            app.on("pageerror", lambda error: errors.append(str(error)))
            app.goto(f"http://127.0.0.1:{APP_PORT}/")
            sidebar = app.get_by_test_id("stSidebar")
            sidebar.get_by_text("设置", exact=True).click()
            field = app.get_by_role("textbox", name="插件 ID（Extension ID）")
            expect(field).to_have_value(EXTENSION_ID)
            print("Settings → 连接工具 shows the ID already filled in")
            app.screenshot(path=SHOTS / "settings-prefilled-id.png")
            app.get_by_role("button", name="生成配对码").click()
            expect(app.get_by_text("Chrome 已配对", exact=False)).to_be_visible(timeout=20000)
            code = app.get_by_test_id("stCode").first.inner_text().strip()
            assert len(code) >= 32, code
            print("pairing code created in the app")
            app.screenshot(path=SHOTS / "settings-paired.png")

            popup = context.new_page()
            popup.on("pageerror", lambda error: errors.append(str(error)))
            popup.set_viewport_size({"width": 360, "height": 640})
            popup.goto(f"chrome-extension://{loaded}/popup.html")
            popup.get_by_role("button", name="Settings", exact=True).click()
            expect(popup.locator("#extension-id")).to_have_text(EXTENSION_ID)
            popup.locator("#token").fill(code)
            popup.locator("#port").fill(str(BRIDGE_PORT))
            popup.locator("#app-port").fill(str(APP_PORT))
            popup.get_by_role("button", name="Save pairing").click()
            expect(popup.locator("#status")).to_contain_text("Connected", timeout=10000)
            expect(popup.locator("#open-app")).to_have_attribute("href", f"http://127.0.0.1:{APP_PORT}/")
            print("extension popup: Connected, and 'Open AI Optimizer' points at the app port")
            popup.screenshot(path=SHOTS / "popup-connected.png")

            popup.get_by_role("button", name="Recommend", exact=True).first.click()
            popup.locator("#task").fill("帮我解一道概率题：掷两颗骰子，点数之和为 7 的概率是多少？")
            popup.locator("#ask").click()
            expect(popup.locator("#answer strong")).to_be_visible(timeout=20000)
            print("popup recommendation for a Chinese task:", popup.locator("#answer").inner_text())
            popup.screenshot(path=SHOTS / "popup-recommend-zh.png")
            assert errors == [], errors
            context.close()
    finally:
        server.terminate()
        server.wait(timeout=10)
print("A1 acceptance passed. Screenshots in", SHOTS.relative_to(ROOT))

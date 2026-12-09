"""Load the real MV3 package in Chromium with a routed synthetic chat page."""
import json
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from src.collectors.base import database
from src.collectors.browser_bridge import handler_for

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import extension_launch_options  # noqa: E402
fixture = "<html><body><p data-message-author-role=user>Debug Python</p></body></html>"
with TemporaryDirectory() as directory, sync_playwright() as playwright:
    target = Path(directory)
    extension = target / "extension"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    manifest = extension / "manifest.json"
    config = json.loads(manifest.read_text())
    # Pregrant a single test host in the temporary package to bypass the interactive prompt.
    config["host_permissions"].append("https://chatgpt.com/*")
    manifest.write_text(json.dumps(config))
    context = playwright.chromium.launch_persistent_context(
        str(target / "profile"), **extension_launch_options(headless=True),
        executable_path=os.environ.get("ROUTER_CHROMIUM_PATH"),
        args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
    worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
    extension_id = worker.url.split("/")[2]
    db = target / "synthetic.sqlite"
    token = "temporary-chromium-fixture-token"
    with HTTPServer(("127.0.0.1", 0), handler_for(db, extension_id, token, product=True)) as server:
        with ThreadPoolExecutor(1) as thread:
            thread.submit(server.serve_forever)
            try:
                popup = context.new_page()
                popup.goto(f"chrome-extension://{extension_id}/popup.html")
                popup.get_by_role("button", name="Settings", exact=True).click()
                popup.locator("#token").fill(token)
                popup.locator("#port").fill(str(server.server_port))
                popup.get_by_role("button", name="Save pairing").click()
                expect(popup.locator("#token")).to_have_attribute("placeholder", "Pairing saved")
                popup.get_by_role("checkbox", name="ChatGPT").check()
                for attempt in range(30):
                    if popup.evaluate("chrome.storage.local.get('enabled').then(s => s.enabled?.['chatgpt.com'])"):
                        break
                    popup.wait_for_timeout(100)
                else:
                    raise AssertionError("The extension did not enable the fixture source.")
                chat = context.new_page()
                chat.route("https://chatgpt.com/**", lambda route: route.fulfill(body=fixture, content_type="text/html"))
                chat.goto("https://chatgpt.com/v3-fixture")
                chat.wait_for_timeout(500)
                chat.locator("body").evaluate(
                    "(body) => body.insertAdjacentHTML('beforeend', '<p data-message-author-role=assistant>Test response</p>')")
                for attempt in range(30):
                    state = popup.evaluate("chrome.storage.local.get(['lastStatus','queue'])")
                    if state.get("lastStatus") == "Connected":
                        break
                    popup.wait_for_timeout(500)
                else:
                    raise AssertionError(state)
                with database(db) as connection:
                    row = connection.execute("SELECT * FROM usage_events").fetchone()
                    assert row["source"] == "Browser ChatGPT" and row["model_id"] is None
                popup.get_by_role("button", name="Recommend", exact=True).first.click()
                popup.get_by_label("What do you want to accomplish?").fill("Help me solve a probability problem.")
                popup.locator("#ask").click()
                expect(popup.locator("#answer")).to_contain_text("Historical RouterBench predictions", timeout=10000)
                shot = ROOT / "QA/screenshots/v3_1/after"
                shot.mkdir(parents=True, exist_ok=True)
                popup.set_viewport_size({"width":360,"height":620})
                popup.screenshot(path=shot / "chrome-recommend.png")
                popup.get_by_role("button", name="Usage", exact=True).click()
                expect(popup.locator("#usage-values")).to_contain_text("Recorded activities")
                popup.get_by_role("button", name="Settings", exact=True).click()
                popup.get_by_role("checkbox", name="ChatGPT").uncheck()
                for attempt in range(30):
                    if not popup.evaluate("chrome.storage.local.get('enabled').then(s => s.enabled?.['chatgpt.com'])"):
                        break
                    popup.wait_for_timeout(100)
                else:
                    raise AssertionError("The extension did not disable the fixture source.")
                print("MV3 Chromium package, popup pairing, local POST and metadata import passed.")
            finally:
                server.shutdown()
                context.close()

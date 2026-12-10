"""U19 ①: when a site says a model's allowance is used up, the extension keeps only the model ID and the reset time,
and the next suggestion steps down one model with the reason on the card. Real Chromium, a local stand-in page."""
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import EXTENSION_SKIP_REASON, extension_launch_options, missing  # noqa: E402

PAGE = """<!doctype html><html><body>
<button data-testid="model-selector-dropdown">Claude Sonnet 5.5</button>
<div data-testid="chat-input"><div class="ProseMirror" contenteditable="true"></div></div>
<div role="alert">You've reached your usage limit for Sonnet. Your limit resets at 11:59 PM.</div>
</body></html>"""
SNAPSHOT = {"access_config": {"version": 1, "configured": True, "region": "US", "free_entries": [], "allow_api": False},
            "subscriptions": ["claude-pro"], "blocked": [], "strongest": "spare"}


def extension_copy(folder):
    shutil.copytree(ROOT / "extensions/chrome", folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    # Stands in for the user turning the draft card on for claude.ai (permission prompt and registration).
    manifest["host_permissions"] = [*manifest.get("host_permissions", []), "https://claude.ai/*"]
    manifest["content_scripts"] = [{"matches": ["https://claude.ai/*"], "run_at": "document_idle",
                                    "js": ["shared_data.js", "classify.js", "entry_routes.js", "draft_sites.js", "draft.js"]}]
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_a_limit_notice_steps_down_one_model(tmp_path):
    from playwright.sync_api import sync_playwright
    folder = tmp_path / "chrome"
    extension_copy(folder)
    with sync_playwright() as playwright:
        try:
            context = playwright.chromium.launch_persistent_context(
                str(tmp_path / "profile"), **extension_launch_options(headless=True),
                args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])
        except Exception as problem:  # pragma: no cover - depends on the machine
            if missing(problem):
                pytest.skip(EXTENSION_SKIP_REASON)
            raise
        try:
            context.route(re.compile(r"https://claude\.ai/.*"), lambda route: route.fulfill(
                status=200, content_type="text/html", body=PAGE))
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            worker.evaluate("snapshot => chrome.storage.local.set({draftEnabled: {'claude.ai': true}, "
                            "entrySnapshot: snapshot})", SNAPSHOT)
            page = context.new_page()
            page.goto("https://claude.ai/new")
            hits = None
            for _ in range(40):
                hits = worker.evaluate("chrome.storage.local.get('limitHits').then(s => s.limitHits)")
                if hits:
                    break
                page.wait_for_timeout(250)
            assert hits and list(hits) == ["claude-sonnet-5-5"], hits   # the model ID and a time, nothing else
            assert isinstance(hits["claude-sonnet-5-5"], (int, float))

            # The next suggestion for a hard task would have been Sonnet (U19 default); now it is Opus.
            page.locator("div.ProseMirror").click()
            page.keyboard.type("帮我调试一个 Python 多线程死锁问题")
            cdp = context.new_cdp_session(page)
            text = ""
            for _ in range(40):
                page.wait_for_timeout(250)
                tree = cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})
                text = json.dumps(tree, ensure_ascii=False)
                if "Opus" in text and ("额度已用完" in text or "allowance is used up" in text):
                    break
            assert "Opus" in text and ("额度已用完" in text or "allowance is used up" in text)
        finally:
            context.close()

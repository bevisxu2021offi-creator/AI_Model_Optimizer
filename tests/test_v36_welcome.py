"""W1, W2 (V3.6 section 2B): installed and answered once, the extension suggests on a chat site without the app,
without pairing and without opening the popup. Chromium cannot click a permission prompt, so the copy under test
lists the sites as already granted; chrome.permissions.request then resolves at once, as after the person's "Allow".
"""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import EXTENSION_SKIP_REASON, extension_launch_options, message, missing  # noqa: E402
sync_api = pytest.importorskip("playwright.sync_api")
FIXTURE = ('<title>fixture</title><button data-testid="model-selector-dropdown">Opus</button>'
           '<form><div data-testid="chat-input"><div contenteditable="true" class="ProseMirror" role="textbox" '
           'aria-label="Composer" style="min-height:60px;border:1px solid"></div></div></form>')


def granted_copy(tmp_path):
    folder = tmp_path / "extension"
    shutil.copytree(ROOT / "extensions/chrome", folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["host_permissions"] += manifest["optional_host_permissions"]
    (folder / "manifest.json").write_text(json.dumps(manifest))
    return folder


def launch(playwright, tmp_path, folder):
    try:
        return playwright.chromium.launch_persistent_context(
            str(tmp_path / "profile"), **extension_launch_options(headless=True), locale="zh-CN",
            args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])
    except Exception as problem:
        if missing(problem):
            pytest.skip(EXTENSION_SKIP_REASON)
        raise


def welcome_page(ctx):
    for _ in range(50):
        found = [page for page in ctx.pages if page.url.endswith("/welcome.html")]
        if found:
            return found[0]
        try:
            ctx.wait_for_event("page", timeout=200)
        except sync_api.TimeoutError:
            pass
    raise AssertionError("the welcome page did not open on install")


def test_one_click_and_three_answers_are_enough(tmp_path):
    folder = granted_copy(tmp_path)
    with sync_api.sync_playwright() as playwright:
        ctx = launch(playwright, tmp_path, folder)
        try:
            requested = []
            ctx.on("request", lambda request: requested.append(request.url))
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
            page = welcome_page(ctx)
            page.wait_for_load_state()
            page.get_by_role("button", name=message(worker, "welcomeEnable")).click()
            sync_api.expect(page.locator("#enable-status")).to_contain_text("8")
            page.get_by_label("Claude Pro").check()
            sync_api.expect(page.locator("#access-status")).to_have_text(message(worker, "accessSaved"))
            state = worker.evaluate("chrome.storage.local.get(null)")
            assert state["entrySource"] == "extension" and "token" not in state
            assert state["entrySnapshot"]["subscriptions"] == ["claude-pro"]
            assert all(state["draftEnabled"].values()) and len(state["draftEnabled"]) == 8

            chat = ctx.new_page()
            chat.route("https://claude.ai/**", lambda route: route.fulfill(body=FIXTURE, content_type="text/html"))
            chat.goto("https://claude.ai/new")
            task = "把“你好”翻译成英文"
            chat.get_by_role("textbox").fill(task)
            sync_api.expect(chat.locator("[data-optimizer-draft]")).to_be_visible(timeout=6000)
            outside = [url for url in requested
                       if not url.startswith(("chrome-extension://", "https://claude.ai/"))]
            assert outside == [] and not any(task in url for url in requested)
        finally:
            ctx.close()


def test_a_later_change_in_the_app_wins_and_says_so(tmp_path):
    """W2: answers given here stay in use when the app is first seen; a later change in the app replaces them."""
    folder = granted_copy(tmp_path)
    with sync_api.sync_playwright() as playwright:
        ctx = launch(playwright, tmp_path, folder)
        try:
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
            app = {"access_config": {"version": 1, "configured": True, "region": "US", "free_entries": [],
                                     "allow_api": False}, "subscriptions": ["chatgpt-plus"]}
            choose = "(state) => globalThis.optimizerAccess.choose(state)"
            answers = {"subscriptions": ["claude-pro"], "free_entries": [], "spend": "none",
                       "updated_at": "2026-12-09T10:00:00Z"}
            first = worker.evaluate(choose, {"accessAnswers": answers, "appSnapshot": app, "appChangedAt": ""})
            later = worker.evaluate(choose, {"accessAnswers": answers, "appSnapshot": app,
                                             "appChangedAt": "2026-12-09T11:00:00Z"})
            assert (first["source"], first["snapshot"]["subscriptions"]) == ("extension", ["claude-pro"])
            assert (later["source"], later["snapshot"]["subscriptions"]) == ("app", ["chatgpt-plus"])
            unknown = worker.evaluate("(a) => globalThis.optimizerAccess.snapshotFromAnswers(a)",
                                      {"subscriptions": ["claude-pro", "made-up"], "free_entries": ["chatgpt-plus"]})
            assert unknown["subscriptions"] == ["claude-pro"] and unknown["access_config"]["free_entries"] == []
        finally:
            ctx.close()

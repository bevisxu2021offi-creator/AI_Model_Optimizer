"""The Chrome extension in real Chromium: a fixed ID wherever the folder lives, a clean popup, and pairing.

Follows Playwright's documented extension setup (launch_persistent_context + --load-extension). Skipped only
when Playwright's Chromium is not installed; CI installs it.
"""
import json
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
from pathlib import Path

import pytest

from src.extension_id import EXTENSION_ID, extension_id

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import EXTENSION_SKIP_REASON, extension_launch_options, missing  # noqa: E402
EXTENSION = ROOT / "extensions/chrome"
sync_api = pytest.importorskip("playwright.sync_api")


def test_manifest_key_fixes_the_extension_id():
    manifest = json.loads((EXTENSION / "manifest.json").read_text(encoding="utf-8"))
    assert manifest.get("key"), "manifest.json needs a public key so the ID does not depend on the folder path"
    assert re.fullmatch(r"[a-p]{32}", EXTENSION_ID)
    assert extension_id(manifest["key"]) == EXTENSION_ID


def test_private_key_is_never_committed():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "keys/" in ignored and "*.pem" in ignored
    assert not list(EXTENSION.rglob("*.pem")), "the extension folder (which users zip and share) holds no key"


def test_popup_has_no_version_specific_wording():
    for name in ("popup.html", "popup.js"):
        assert not re.search(r"V\d+\.\d+", (EXTENSION / name).read_text(encoding="utf-8")), name


def _chromium(playwright, folder, profile):
    try:
        return playwright.chromium.launch_persistent_context(
            str(profile), **extension_launch_options(headless=True),
            args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])
    except Exception as problem:  # pragma: no cover - depends on the machine
        if missing(problem):
            pytest.skip(EXTENSION_SKIP_REASON)
        raise


def _loaded_id(context):
    worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
    return worker.url.split("/")[2]


def test_same_id_from_two_folders(tmp_path):
    """One-click pairing itself is covered by new-user script B (tests/e2e/test_script_b.py)."""
    ids = []
    with sync_api.sync_playwright() as playwright:
        for name in ("Downloads/chrome", "Somewhere else/AI Optimizer extension"):
            folder = tmp_path / name
            shutil.copytree(EXTENSION, folder)
            context = _chromium(playwright, folder, tmp_path / f"profile-{len(ids)}")
            try:
                ids.append(_loaded_id(context))
            finally:
                context.close()
    assert ids == [EXTENSION_ID, EXTENSION_ID]


def _until(page, expression, timeout=10):
    """Poll an expression that returns a promise. Playwright's wait_for_function treats a pending promise as truthy."""
    deadline = time.time() + timeout
    while not page.evaluate(expression):
        assert time.time() < deadline, f"timed out waiting for {expression}"
        page.wait_for_timeout(100)


def _paired_popup(context, loaded, port, token):
    """Open the popup already paired (pairing is script B's subject), with Advanced open."""
    popup = context.new_page()
    popup.goto(f"chrome-extension://{loaded}/popup.html")
    popup.evaluate("([port, token]) => chrome.storage.local.set({port, token})", [port, token])
    popup.reload()
    popup.locator("#advanced summary").click()
    return popup


def test_captured_chat_uses_the_shared_rules_and_token_estimate(tmp_path):
    """A ChatGPT-like fixture page in real Chromium: the stored record matches the app's own classifier."""
    from src.classifier import classify_rules
    from src.collectors.base import database
    from src.collectors.browser_bridge import handler_for
    from src.tokens import METHOD, estimate_tokens

    question = "帮我用 Python 写一个函数，按月份汇总销售额"
    answer = "好的，下面是一个使用 pandas 的示例函数。"
    fixture = f"<html><body><p data-message-author-role=user>{question}</p></body></html>"
    folder = tmp_path / "chrome"
    shutil.copytree(EXTENSION, folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    manifest["host_permissions"].append("https://chatgpt.com/*")  # pre-grant the fixture host in this copy only
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    db, token = tmp_path / "capture.sqlite", "capture-test-code"
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, folder, tmp_path / "profile")
        try:
            loaded = _loaded_id(context)
            with HTTPServer(("127.0.0.1", 0), handler_for(db, loaded, token, product=True)) as bridge, \
                    ThreadPoolExecutor(1) as thread:
                thread.submit(bridge.serve_forever)
                try:
                    popup = _paired_popup(context, loaded, bridge.server_port, token)
                    popup.get_by_role("checkbox", name="ChatGPT").check()
                    sync_api.expect(popup.get_by_role("checkbox", name="ChatGPT")).to_be_checked()
                    _until(popup, "chrome.storage.local.get('enabled').then(s => s.enabled?.['chatgpt.com'] === true)")
                    chat = context.new_page()
                    errors = []
                    chat.on("pageerror", lambda error: errors.append(str(error)))
                    chat.route("https://chatgpt.com/**",
                               lambda route: route.fulfill(body=fixture, content_type="text/html; charset=utf-8"))
                    chat.goto("https://chatgpt.com/c/fixture")
                    chat.wait_for_timeout(500)
                    chat.evaluate("(text) => document.body.insertAdjacentHTML('beforeend', "
                                  "`<p data-message-author-role=assistant>${text}</p>`)", answer)
                    for _ in range(40):
                        with database(db) as connection:
                            row = connection.execute("SELECT * FROM usage_events").fetchone()
                        if row:
                            break
                        chat.wait_for_timeout(250)
                    assert row is not None, "the captured chat never reached the bridge"
                    assert errors == []
                finally:
                    bridge.shutdown()
        finally:
            context.close()
    assert row["task_category"] == classify_rules(question)[0] == "code"
    assert row["input_tokens"] == estimate_tokens(question)
    assert row["output_tokens"] == estimate_tokens(answer)
    assert row["token_estimate_method"] == METHOD
    assert row["token_measurement"] == "estimated"


def test_stale_capture_scripts_are_refreshed(tmp_path):
    """Registered content scripts keep their file list across updates. background.js re-registers them on
    onInstalled and on "Sync now"; Playwright cannot reload a --load-extension extension, so the test clicks
    "Sync now", which runs the same function."""
    background = (EXTENSION / "background.js").read_text(encoding="utf-8")
    assert "chrome.runtime.onInstalled.addListener(() => sequential(refreshRegistrations))" in background
    folder = tmp_path / "chrome"
    shutil.copytree(EXTENSION, folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    manifest["host_permissions"].append("https://chatgpt.com/*")
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    registered = "chrome.scripting.getRegisteredContentScripts({ids: ['chatgpt']}).then(list => list[0]?.js)"
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, folder, tmp_path / "profile")
        try:
            loaded = _loaded_id(context)
            popup = _paired_popup(context, loaded, 8599, "stale-test")
            popup.get_by_role("checkbox", name="ChatGPT").check()
            _until(popup, "chrome.storage.local.get('enabled').then(s => Boolean(s.enabled?.['chatgpt.com']))")
            popup.evaluate("""async () => {   // what an older version left behind
                await chrome.scripting.unregisterContentScripts({ids: ["chatgpt"]});
                await chrome.scripting.registerContentScripts([{id: "chatgpt", matches: ["https://chatgpt.com/*"],
                    js: ["adapters.js", "content.js"], runAt: "document_idle"}]);
            }""")
            assert [name.rsplit("/", 1)[-1] for name in popup.evaluate(registered)] == ["adapters.js", "content.js"]
            popup.locator("#sync").click()
            _until(popup, registered + ".then(files => files?.length === 4)")
            assert [name.rsplit("/", 1)[-1] for name in popup.evaluate(registered)] == [
                "shared_data.js", "classify.js", "adapters.js", "content.js"]
        finally:
            context.close()


def test_popup_says_when_evidence_is_insufficient(tmp_path, monkeypatch):
    """A task unlike any benchmark prompt: the popup still recommends, and says the evidence is insufficient."""
    import numpy as np
    from src import quick_recommend
    from src.collectors.browser_bridge import handler_for
    from src.ml import embedding, knn

    snapshot = tmp_path / "knn.npz"
    knn.save_snapshot(snapshot, np.eye(2, 4, dtype=np.float32), np.full((2, 2), .5), np.full((2, 2), 1e-4),
                      ["a", "b"], k=1, ood_threshold=.5)
    monkeypatch.setattr(quick_recommend, "knn_predictor", lambda: knn.KnnPredictor(snapshot))
    monkeypatch.setattr(embedding, "encode_ready", lambda texts: np.array([[0, 0, 0, 1]] * len(texts),
                                                                                    dtype=np.float32))
    expect = sync_api.expect
    errors = []
    token = "e2e-evidence-code"
    from tests.v35_fixtures import access
    access(tmp_path / "bridge.sqlite", free=("chatgpt-free",))
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, EXTENSION, tmp_path / "profile")
        loaded = _loaded_id(context)
        with HTTPServer(("127.0.0.1", 0), handler_for(tmp_path / "bridge.sqlite", loaded, token, product=True)) \
                as bridge, ThreadPoolExecutor(1) as thread:
            thread.submit(bridge.serve_forever)
            try:
                popup = _paired_popup(context, loaded, bridge.server_port, token)
                popup.on("pageerror", lambda error: errors.append(str(error)))
                popup.locator("#task").fill("帮我给奶奶写一首关于院子里柿子树的生日小诗。")
                popup.locator("#ask").click()
                expect(popup.locator("#evidence-low")).to_be_visible(timeout=20000)
                expect(popup.locator("#evidence-low")).to_contain_text(re.compile("Insufficient evidence|证据不足"))
                expect(popup.locator("#model")).not_to_be_empty()
                popup.set_viewport_size({"width": 360, "height": 620})
                popup.wait_for_timeout(600)  # let the card's fade-in finish
                popup.screenshot(path=tmp_path / "popup-insufficient-evidence.png")
            finally:
                bridge.shutdown()
                context.close()
    assert errors == []


def test_updated_files_reload_the_extension_and_keep_the_connection(tmp_path):
    """`run.py update` rewrites extensions/chrome in place: the extension notices the new version on disk,
    reloads itself and keeps its stored connection, so nothing is reinstalled or paired again."""
    folder = tmp_path / "chrome"
    shutil.copytree(EXTENSION, folder)
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, folder, tmp_path / "profile")
        try:
            loaded = _loaded_id(context)
            # Unpacked extensions only run with Developer mode on (as for every real "Load unpacked" user);
            # without it Chrome disables the extension on reload.
            settings = context.new_page()
            settings.goto("chrome://extensions")
            developer = settings.locator("extensions-manager >> extensions-toolbar >> #devMode")
            if not developer.is_checked():
                developer.click()
            popup = context.new_page()
            popup.goto(f"chrome-extension://{loaded}/popup.html")
            popup.evaluate("chrome.storage.local.set({port: 8599, token: 'kept-token'})")
            before = popup.evaluate("chrome.runtime.getManifest().version")
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            manifest["version"] = "9.9.9"
            (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            popup.reload()  # opening the popup checks the version on disk
            deadline = time.time() + 15
            version = before
            while time.time() < deadline and version == before:
                time.sleep(0.5)
                try:
                    page = context.new_page()
                    page.goto(f"chrome-extension://{loaded}/popup.html")
                    version = page.evaluate("chrome.runtime.getManifest().version")
                    token = page.evaluate("chrome.storage.local.get('token').then(v => v.token)")
                    page.close()
                except Exception:  # the extension is restarting
                    continue
            assert version == "9.9.9"
            assert token == "kept-token"
        finally:
            context.close()


def test_popup_names_the_app_as_the_settings_source_and_follows_app_changes(tmp_path):
    """Spec 2.1: one versioned configuration. The extension never edits it; the app's saved copy wins on sync."""
    from src.collectors.browser_bridge import handler_for
    from tests.v35_fixtures import access

    expect = sync_api.expect
    token = "e2e-settings-source"
    db = tmp_path / "bridge.sqlite"
    access(db, free=("chatgpt-free",))
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, EXTENSION, tmp_path / "profile")
        loaded = _loaded_id(context)
        with HTTPServer(("127.0.0.1", 0), handler_for(db, loaded, token, product=True)) as bridge, \
                ThreadPoolExecutor(1) as thread:
            thread.submit(bridge.serve_forever)
            try:
                popup = _paired_popup(context, loaded, bridge.server_port, token)
                source = popup.locator("#settings-source")
                expect(source).to_contain_text(re.compile(r"\d{4}-\d{2}-\d{2}"), timeout=10000)
                expect(source).to_contain_text(re.compile("AI Optimizer"))
                # The user changes the plan in the app; the next sync replaces the extension's snapshot.
                access(db, free=("chatgpt-free", "google-ai-free"))
                popup.evaluate("chrome.runtime.sendMessage({type:'settings'})")
                stored = popup.evaluate("chrome.storage.local.get(['entrySnapshot','entrySyncedAt'])")
                assert stored["entrySnapshot"]["access_config"]["free_entries"] == ["chatgpt-free", "google-ai-free"]
                assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T.+", stored["entrySyncedAt"])
            finally:
                bridge.shutdown()
                context.close()

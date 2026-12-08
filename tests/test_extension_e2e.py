"""The Chrome extension in real Chromium: a fixed ID wherever the folder lives, a clean popup, and pairing.

Follows Playwright's documented extension setup (launch_persistent_context + --load-extension). Skipped only
when Playwright's Chromium is not installed; CI installs it.
"""
import json
import re
import shutil
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
from pathlib import Path

import pytest

from src.extension_id import EXTENSION_ID, extension_id

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = ROOT / "extensions/chrome"
sync_api = pytest.importorskip("playwright.sync_api")


def test_manifest_key_fixes_the_extension_id():
    manifest = json.loads((EXTENSION / "manifest.json").read_text())
    assert manifest.get("key"), "manifest.json needs a public key so the ID does not depend on the folder path"
    assert re.fullmatch(r"[a-p]{32}", EXTENSION_ID)
    assert extension_id(manifest["key"]) == EXTENSION_ID


def test_private_key_is_never_committed():
    ignored = (ROOT / ".gitignore").read_text()
    assert "keys/" in ignored and "*.pem" in ignored
    assert not list(EXTENSION.rglob("*.pem")), "the extension folder (which users zip and share) holds no key"


def test_popup_has_no_version_specific_wording():
    for name in ("popup.html", "popup.js"):
        assert not re.search(r"V\d+\.\d+", (EXTENSION / name).read_text()), name


def _chromium(playwright, folder, profile):
    try:
        return playwright.chromium.launch_persistent_context(
            str(profile), channel="chromium", headless=True,
            args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])
    except Exception as problem:  # pragma: no cover - depends on the machine
        if "Executable doesn't exist" in str(problem):
            pytest.skip("Playwright Chromium is not installed (python -m playwright install chromium)")
        raise


def _loaded_id(context):
    worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
    return worker.url.split("/")[2]


def test_same_id_from_two_folders_and_pairing_works(tmp_path):
    from src.collectors.browser_bridge import handler_for

    ids = []
    with sync_api.sync_playwright() as playwright:
        for name in ("Downloads/chrome", "Somewhere else/AI Optimizer extension"):
            folder = tmp_path / name
            shutil.copytree(EXTENSION, folder)
            context = _chromium(playwright, folder, tmp_path / f"profile-{len(ids)}")
            try:
                ids.append(_loaded_id(context))
                if len(ids) == 2:
                    _pair_in_popup(context, ids[-1], tmp_path / "bridge.sqlite", handler_for)
            finally:
                context.close()
    assert ids == [EXTENSION_ID, EXTENSION_ID]


def _pair_in_popup(context, loaded_id, db, handler_for):
    expect = sync_api.expect
    errors = []
    token = "e2e-test-pairing-code"
    with HTTPServer(("127.0.0.1", 0), handler_for(db, loaded_id, token, product=True)) as bridge, \
            ThreadPoolExecutor(1) as thread:
        thread.submit(bridge.serve_forever)
        try:
            popup = context.new_page()
            popup.on("pageerror", lambda error: errors.append(str(error)))
            popup.goto(f"chrome-extension://{loaded_id}/popup.html")
            expect(popup.locator("#status")).not_to_have_text("Checking connection…")
            expect(popup.locator("#status")).to_contain_text("Pair in Settings")   # not paired yet
            popup.get_by_role("button", name="Settings", exact=True).click()
            expect(popup.locator("#extension-id")).to_have_text(EXTENSION_ID)
            popup.locator("#token").fill(token)
            popup.locator("#port").fill(str(bridge.server_port))
            popup.get_by_role("button", name="Save pairing").click()
            expect(popup.locator("#token")).to_have_attribute("placeholder", "Pairing saved")
            expect(popup.locator("#status")).to_contain_text("Connected")
            shots = ROOT / "QA/screenshots/v3_3"
            shots.mkdir(parents=True, exist_ok=True)
            popup.set_viewport_size({"width": 360, "height": 620})
            popup.screenshot(path=shots / "extension-paired.png")
            popup.locator("#token").fill("wrong-code")
            popup.get_by_role("button", name="Save pairing").click()
            expect(popup.locator("#status")).to_contain_text("Connection rejected")
            popup.screenshot(path=shots / "extension-pairing-rejected.png")
        finally:
            bridge.shutdown()
    assert errors == []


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
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["host_permissions"].append("https://chatgpt.com/*")  # pre-grant the fixture host in this copy only
    (folder / "manifest.json").write_text(json.dumps(manifest))
    db, token = tmp_path / "capture.sqlite", "capture-test-code"
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, folder, tmp_path / "profile")
        try:
            loaded = _loaded_id(context)
            with HTTPServer(("127.0.0.1", 0), handler_for(db, loaded, token, product=True)) as bridge, \
                    ThreadPoolExecutor(1) as thread:
                thread.submit(bridge.serve_forever)
                try:
                    popup = context.new_page()
                    popup.goto(f"chrome-extension://{loaded}/popup.html")
                    popup.get_by_role("button", name="Settings", exact=True).click()
                    popup.locator("#token").fill(token)
                    popup.locator("#port").fill(str(bridge.server_port))
                    popup.get_by_role("button", name="Save pairing").click()
                    popup.get_by_role("checkbox", name="ChatGPT").check()
                    sync_api.expect(popup.get_by_role("checkbox", name="ChatGPT")).to_be_checked()
                    popup.wait_for_function(
                        "chrome.storage.local.get('enabled').then(s => s.enabled?.['chatgpt.com'] === true)")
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
    onInstalled and on Retry sync; Playwright cannot reload a --load-extension extension, so the test clicks
    Retry sync, which runs the same function."""
    background = (EXTENSION / "background.js").read_text()
    assert "chrome.runtime.onInstalled.addListener(() => sequential(refreshRegistrations))" in background
    folder = tmp_path / "chrome"
    shutil.copytree(EXTENSION, folder)
    manifest = json.loads((folder / "manifest.json").read_text())
    manifest["host_permissions"].append("https://chatgpt.com/*")
    (folder / "manifest.json").write_text(json.dumps(manifest))
    registered = "chrome.scripting.getRegisteredContentScripts({ids: ['chatgpt']}).then(list => list[0]?.js)"
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, folder, tmp_path / "profile")
        try:
            loaded = _loaded_id(context)
            popup = context.new_page()
            popup.goto(f"chrome-extension://{loaded}/popup.html")
            popup.get_by_role("button", name="Settings", exact=True).click()
            popup.get_by_role("checkbox", name="ChatGPT").check()
            popup.wait_for_function("chrome.storage.local.get('enabled').then(s => s.enabled?.['chatgpt.com'])")
            popup.evaluate("""async () => {   // what an older version left behind
                await chrome.scripting.unregisterContentScripts({ids: ["chatgpt"]});
                await chrome.scripting.registerContentScripts([{id: "chatgpt", matches: ["https://chatgpt.com/*"],
                    js: ["adapters.js", "content.js"], runAt: "document_idle"}]);
            }""")
            assert [name.rsplit("/", 1)[-1] for name in popup.evaluate(registered)] == ["adapters.js", "content.js"]
            popup.get_by_role("button", name="Retry sync").click()
            popup.wait_for_function(registered + ".then(files => files?.length === 4)")
            assert [name.rsplit("/", 1)[-1] for name in popup.evaluate(registered)] == [
                "shared_data.js", "classify.js", "adapters.js", "content.js"]
        finally:
            context.close()


def test_popup_says_when_evidence_is_insufficient(tmp_path, monkeypatch):
    """A task unlike any benchmark prompt: the popup still answers, and says the evidence is insufficient."""
    import numpy as np
    from src import quick_recommend
    from src.collectors.browser_bridge import handler_for
    from src.ml import embedding, knn

    models = quick_recommend.predictor().models
    snapshot = tmp_path / "knn.npz"
    knn.save_snapshot(snapshot, np.eye(2, 4, dtype=np.float32), np.full((2, len(models)), .5),
                      np.full((2, len(models)), 1e-4), models, k=1, ood_threshold=.5)
    monkeypatch.setattr(quick_recommend, "knn_predictor", lambda: knn.KnnPredictor(snapshot))
    monkeypatch.setattr(embedding, "encode", lambda texts, batch_size=64: np.array([[0, 0, 0, 1]] * len(texts),
                                                                                    dtype=np.float32))
    expect = sync_api.expect
    errors = []
    token = "e2e-evidence-code"
    with sync_api.sync_playwright() as playwright:
        context = _chromium(playwright, EXTENSION, tmp_path / "profile")
        loaded = _loaded_id(context)
        with HTTPServer(("127.0.0.1", 0), handler_for(tmp_path / "bridge.sqlite", loaded, token, product=True)) \
                as bridge, ThreadPoolExecutor(1) as thread:
            thread.submit(bridge.serve_forever)
            try:
                popup = context.new_page()
                popup.on("pageerror", lambda error: errors.append(str(error)))
                popup.goto(f"chrome-extension://{loaded}/popup.html")
                popup.get_by_role("button", name="Settings", exact=True).click()
                popup.locator("#token").fill(token)
                popup.locator("#port").fill(str(bridge.server_port))
                popup.get_by_role("button", name="Save pairing").click()
                expect(popup.locator("#status")).to_contain_text("Connected")
                popup.locator("button[data-panel=recommend]").click()
                popup.locator("#task").fill("帮我给奶奶写一首关于院子里柿子树的生日小诗。")
                popup.locator("#ask").click()
                expect(popup.locator("#answer .evidence-warning")).to_contain_text("Insufficient evidence",
                                                                                  timeout=20000)
                expect(popup.locator("#answer strong")).to_be_visible()
                popup.set_viewport_size({"width": 360, "height": 620})
                popup.screenshot(path=ROOT / "QA/screenshots/v3_3/popup-insufficient-evidence.png")
            finally:
                bridge.shutdown()
                context.close()
    assert errors == []

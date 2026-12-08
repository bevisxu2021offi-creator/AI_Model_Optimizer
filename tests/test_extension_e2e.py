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

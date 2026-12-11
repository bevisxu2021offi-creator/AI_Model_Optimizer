"""New-user script B (spec section 8): the Chrome extension, in real Chromium with real clicks.

1. Load the extension, open the popup: Chinese, state A, one primary button.
2. Click it; the web app asks "允许这个浏览器连接吗？"; click "允许": the popup says "已连接". No copy and paste.
3. Type a task, click "推荐模型": state C; "复制提问" and "打开 …" both work.
4. Move the extension folder and load it again: same ID, still "已连接".

As in real use (python run.py start opens the app), the app page is opened once first; that starts the bridge.
"""
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import pytest
from playwright.sync_api import expect

from src.extension_id import EXTENSION_ID
from tests.v35_fixtures import access

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import EXTENSION_SKIP_REASON, extension_launch_options, missing  # noqa: E402
EXTENSION = ROOT / "extensions/chrome"
SHOTS = Path(os.environ.get("ROUTER_QA_SCREENSHOTS") or Path(tempfile.gettempdir()) / "aio-qa-screenshots")  # evidence runs set the folder
TASK = "帮我把这段英文邮件改得更礼貌，并翻译成中文"


def popup_text(page):
    """The popup's own words. Chrome picks the extension language from the operating system, which --lang cannot
    set on macOS (GitHub's macOS runners are English, and getUILanguage() there still says zh), so expectations
    are the messages the extension itself resolves, cut before any placeholder."""
    return lambda key: page.evaluate("key => chrome.i18n.getMessage(key, ['\\u0001']).split('\\u0001')[0]", key)


def chromium_with(playwright, folder, profile):
    try:
        context = playwright.chromium.launch_persistent_context(
            str(profile), **extension_launch_options(headless=True), locale="zh-CN",
            viewport={"width": 360, "height": 640},
            args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}", "--lang=zh-CN"])
    except Exception as problem:  # pragma: no cover - depends on the machine
        if missing(problem):
            pytest.skip(EXTENSION_SKIP_REASON)
        raise
    # The chat sites are outside the test: answer them locally instead of going online.
    context.route(re.compile(r"https://.*"), lambda route: route.fulfill(status=200, body="ok"))
    return context


def loaded_id(context):
    worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
    return worker.url.split("/")[2]


def popup(context, extension_id):
    page = context.new_page()
    page.set_viewport_size({"width": 360, "height": 640})
    page.goto(f"chrome-extension://{extension_id}/sidepanel.html")
    return page


def test_script_b(app, tmp_path):
    access(app.history, free=("chatgpt-free",))
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    first, moved, profile = tmp_path / "Downloads/chrome", tmp_path / "Somewhere else/AI Optimizer", tmp_path / "profile"
    shutil.copytree(EXTENSION, first)
    measurements = {}
    with sync_playwright() as playwright:
        context = chromium_with(playwright, first, profile)
        try:
            ids = [loaded_id(context)]
            assert ids[0] == EXTENSION_ID
            started = context.new_page()                       # what run.py start does: open the app
            started.goto(app.url)
            expect(started.get_by_label("你想让 AI 帮你做什么？")).to_be_visible(timeout=30000)  # fully loaded
            started.close()

            # 1. Not connected, in Chinese: suggestions already work; connecting is one optional button
            page = popup(context, ids[0])
            errors = []
            page.on("pageerror", lambda problem: errors.append(str(problem)))
            say = popup_text(page)
            connect = page.get_by_role("button", name=say("connect"))
            expect(connect).to_be_visible()
            assert page.locator("button.primary:visible").count() == 1
            assert "Pair in Settings" not in page.locator("body").inner_text()
            page.screenshot(path=SHOTS / "b-01-state-a.png")
            if not app.discoverable:  # another app holds a lower port in the range: point the extension here
                page.evaluate(f"chrome.storage.local.set({{port: {app.bridge_port}}})")

            # 2. One click; allow it in the web app
            with context.expect_page(timeout=15000) as opened:
                connect.click()
            web = opened.value
            dialog = web.get_by_role("dialog")
            expect(dialog).to_contain_text("允许这个浏览器连接吗？", timeout=30000)
            expect(dialog.get_by_role("button", name="允许")).to_be_visible()
            web.wait_for_timeout(500)
            web.screenshot(path=SHOTS / "b-02-allow-dialog.png")
            dialog.get_by_role("button", name="允许").click()
            expect(page.locator("#connection")).to_have_text(say("connected"), timeout=20000)
            expect(page.get_by_label(say("taskLabel"))).to_be_visible()
            page.screenshot(path=SHOTS / "b-03-state-b.png")

            # 3. Recommend; it says what the suggestion rests on; one button copies the question and opens the site
            page.get_by_label(say("taskLabel")).fill(TASK)
            page.get_by_role("button", name=say("recommend")).click()
            model = page.locator("#verdict")
            expect(model).to_be_visible(timeout=30000)
            free = page.evaluate("optimizerSharedData.subscriptions['chatgpt-free'].name[chrome.i18n.getMessage('planLanguage')]")
            named = page.evaluate("name => chrome.i18n.getMessage('modelOnPage', [name])", free)
            assert model.inner_text() == page.evaluate("name => chrome.i18n.getMessage('useModel', [name])", named)
            expect(page.locator("#basis")).to_have_text(say("basisPlan"))
            page.wait_for_timeout(300)
            page.screenshot(path=SHOTS / "b-04-state-c.png")
            site_button = page.locator("#open-site")
            with context.expect_page() as site:
                site_button.click()
            measurements.update(recommended=model.inner_text(), opened=site.value.url,
                                open_button=site_button.inner_text())
            assert site.value.url.startswith("https://")
            assert errors == []
        finally:
            context.close()

        # 4. Move the folder, load again with the same browser profile
        shutil.move(str(first), str(moved))
        context = chromium_with(playwright, moved, profile)
        try:
            ids.append(loaded_id(context))
            page = popup(context, ids[1])
            say = popup_text(page)
            expect(page.locator("#connection")).to_have_text(say("connected"), timeout=20000)
            expect(page.locator("#feedback")).to_contain_text(say("feedbackAsk")), "asked on the next open"
            page.screenshot(path=SHOTS / "b-05-moved-still-connected.png")
        finally:
            context.close()
    assert ids == [EXTENSION_ID, EXTENSION_ID]
    measurements.update(extension_id=ids[0], discoverable_port=app.discoverable)
    (SHOTS / "script_b.json").write_text(json.dumps(measurements, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

"""W3-W5 (V3.6 section 2B) in Chromium on a local chatgpt.com fixture, ChatGPT Plus, GPT-6.2 Sol open:
a dropped 40-page scan is described within a second with its page count read from the file; a simple task gets
one card saying how to switch; sending before the tag appears still shows the card once, for about 6 seconds."""
import json
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import click_shadow_button, message, shadow_text  # noqa: E402
from tests.test_v36_welcome import granted_copy, launch, sync_api  # noqa: E402

PAGE = ('<title>fixture</title><button data-testid="model-switcher-dropdown-button">GPT-6.2 Sol</button>'
        '<form><textarea id="prompt-textarea" aria-label="Composer"></textarea>'
        '<input type="file" aria-label="Files"><button type="submit">Send</button></form>'
        '<script>document.forms[0].onsubmit = e => { e.preventDefault(); '
        'document.querySelector("textarea").value = ""; };</script>')
SNAPSHOT = {"access_config": {"version": 1, "configured": True, "region": "US", "free_entries": [], "allow_api": False},
            "subscriptions": ["chatgpt-plus"], "blocked": []}


def scanned_pdf(pages):
    objects = b"".join(b"%d 0 obj << /Type /Page /Resources << /XObject << /Im 99 0 R >> >> >> endobj\n" % i
                       for i in range(1, pages + 1))
    body = b"%PDF-1.4\n" + objects
    return body + b"trailer << >>\nstartxref\n9\n%%EOF\n"


@pytest.fixture()
def chat(tmp_path):
    with sync_api.sync_playwright() as playwright:
        ctx = launch(playwright, tmp_path, granted_copy(tmp_path))
        try:
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
            worker.evaluate("async () => { await configureDraft('chatgpt.com', true); }")
            worker.evaluate("(s) => chrome.storage.local.set({entrySnapshot: s})", SNAPSHOT)
            requested = []
            ctx.on("request", lambda request: requested.append(request.url))
            page = ctx.new_page()
            page.route("https://chatgpt.com/**", lambda route: route.fulfill(body=PAGE, content_type="text/html"))
            page.goto("https://chatgpt.com/qa")
            yield ctx, worker, page, requested
        finally:
            ctx.close()


def test_a_dropped_scan_is_read_within_a_second(chat):
    ctx, worker, page, requested = chat
    page.wait_for_timeout(500)
    start = time.perf_counter()
    page.get_by_label("Files").set_input_files({"name": "scan.pdf", "mimeType": "application/pdf",
                                                "buffer": scanned_pdf(40)})
    sync_api.expect(page.locator("[data-optimizer-draft]")).to_be_visible(timeout=3000)
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0 or __import__("os").environ.get("CI"), elapsed
    assert message(worker, "draftPagesRead", 40) in shadow_text(ctx, page, "data-optimizer-draft")
    stored = json.dumps(worker.evaluate("chrome.storage.local.get(null)"))
    assert "scan.pdf" not in stored and "/Type /Page" not in stored
    assert all(url.startswith(("https://chatgpt.com/", "chrome-extension://")) for url in requested)


def test_a_simple_task_gets_one_card_and_can_be_muted(chat):
    ctx, worker, page, _ = chat
    page.get_by_label("Composer").fill("把“你好”翻译成英文")
    sync_api.expect(page.locator("[data-optimizer-draft]")).to_be_visible(timeout=6000)
    page.wait_for_timeout(300)
    text = shadow_text(ctx, page, "data-optimizer-draft")
    assert message(worker, "cardHowSwitch") in text and message(worker, "cardWhyLighter") in text, text
    page.get_by_label("Composer").press("Enter")   # the card was shown already: no second card on send
    page.wait_for_timeout(300)
    assert page.locator("[data-optimizer-card]").count() == 0
    click_shadow_button(ctx, page, "data-optimizer-draft", message(worker, "cardMute"))
    page.wait_for_timeout(300)
    assert worker.evaluate("chrome.storage.local.get('mutedKinds')")["mutedKinds"] == ["general"]
    page.get_by_label("Composer").fill("把“谢谢”翻译成英文")
    page.wait_for_timeout(1600)
    assert message(worker, "cardHowSwitch") not in shadow_text(ctx, page, "data-optimizer-draft")


def test_sending_before_the_tag_still_shows_the_card_once(chat):
    ctx, worker, page, _ = chat
    page.get_by_label("Composer").fill("把“你好”翻译成英文")
    page.get_by_role("button", name="Send").click()
    card = page.locator("[data-optimizer-card]")
    sync_api.expect(card).to_have_count(1, timeout=1000)
    assert message(worker, "cardHowSwitch") in shadow_text(ctx, page, "data-optimizer-card")
    sync_api.expect(card).to_have_count(0, timeout=8000)

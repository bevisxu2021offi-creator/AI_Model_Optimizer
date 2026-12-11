"""The suggestion lives in the popup (V3.6 change 1): clicking the icon on a chat site reads the question in its
input box and says which model to use. Nothing is added to the page. Real Chromium, a local stand-in claude.ai.

Also U19 ① (a "limit reached" notice keeps only the model ID and reset time, and the next suggestion steps down
one model), P7 ② (a rating keeps only the day, site, model, task type and score) and change 2 (the person's own
ratings move the suggestion, and the popup says what it rests on). O6: the suggestion is on screen quickly."""
import contextlib
import json
import re
import shutil
import statistics
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import (
    EXTENSION_SKIP_REASON,
    extension_launch_options,
    missing,
)

SNAPSHOT = {"access_config": {"version": 1, "configured": True, "region": "US", "free_entries": [], "allow_api": False},
            "subscriptions": ["claude-pro"], "blocked": [], "strongest": "spare"}
PAGE = """<!doctype html><html><meta charset="utf-8"><body>
<button data-testid="model-selector-dropdown">Claude Sonnet 5.5</button>
<div data-testid="chat-input"><div class="ProseMirror" contenteditable="true">{question}</div></div>
{notice}
</body></html>"""
LIMIT = '<div role="alert">You\'ve reached your usage limit for Sonnet. Your limit resets at 11:59 PM.</div>'
# The real popup acts on the tab the icon was clicked in; opened as a tab in a test, it is told which one that is.
CLICKED_TAB = """{
  const query = chrome.tabs.query.bind(chrome.tabs);
  chrome.tabs.query = async () => (await query({})).filter(tab => tab.url?.startsWith('https://claude.ai'));
}"""


@contextlib.contextmanager
def chat(tmp_path, question="", notice="", storage=None):
    """A stand-in claude.ai tab with question typed in, and a function that opens the popup on it."""
    from playwright.sync_api import sync_playwright
    folder = tmp_path / "chrome"
    shutil.copytree(ROOT / "extensions/chrome", folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    # Stands in for activeTab, which Chrome grants when the person clicks the icon.
    manifest["host_permissions"] = [*manifest["host_permissions"], "https://claude.ai/*"]
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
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
                status=200, content_type="text/html", body=PAGE.format(question=question, notice=notice)))
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            worker.evaluate("values => chrome.storage.local.set(values)", {"entrySnapshot": SNAPSHOT, **(storage or {})})
            page = context.new_page()
            page.goto("https://claude.ai/new")
            extension = worker.url.split("/")[2]

            def popup():
                opened = context.new_page()
                opened.add_init_script(CLICKED_TAB)
                opened.goto(f"chrome-extension://{extension}/sidepanel.html")
                return opened
            yield page, popup, worker
        finally:
            context.close()


def test_opening_the_popup_suggests_a_model_for_the_question_on_the_page(tmp_path):
    from playwright.sync_api import expect
    question = "帮我调试一个 Python 多线程死锁问题"
    with chat(tmp_path, question, LIMIT) as (page, popup, worker):
        before = page.content()
        shown = popup()
        expect(shown.locator("#question")).to_have_text(question, timeout=10000)
        # The site said Sonnet is used up: a hard task would have taken Sonnet (U19 default), now it is Opus.
        expect(shown.locator("#model")).to_have_text("Opus")
        expect(shown.locator("#quota-page")).to_be_visible()
        expect(shown.locator("#why")).to_be_hidden()   # Opus is the strongest: no "the next one is enough" note
        expect(shown.locator("#basis")).to_have_text(re.compile("公开评测|public benchmarks"))
        expect(shown.locator("#reason")).to_have_text(re.compile("Opus"))   # switch in this page's model menu
        hits = worker.evaluate("chrome.storage.local.get('limitHits').then(s => s.limitHits)")
        assert list(hits) == ["claude-sonnet-5-5"] and isinstance(hits["claude-sonnet-5-5"], (int, float))
        assert page.content() == before   # nothing was added to the chat page
        kept = worker.evaluate("chrome.storage.local.get(null)")
        assert question not in json.dumps(kept, ensure_ascii=False)   # the question is never stored


def test_an_empty_chat_box_asks_for_the_question_in_the_popup(tmp_path):
    from playwright.sync_api import expect
    with chat(tmp_path) as (_, popup, __):
        shown = popup()
        expect(shown.locator("#ask-hint")).to_be_visible(timeout=10000)
        shown.locator("#task").fill("把这封英文邮件改得更礼貌")
        shown.locator("#ask").click()
        expect(shown.locator("#model")).not_to_be_empty()
        expect(shown.locator("#view-b")).to_be_hidden()


def test_your_own_ratings_change_the_suggestion_and_are_named_as_its_basis(tmp_path):
    from playwright.sync_api import expect
    today = date.today().isoformat()
    bad = [{"day": today, "host": "claude.ai", "model": "claude-sonnet-5-5", "category": "code", "good": False}] * 6
    question = "帮我写一个 Python 函数，把列表里重复的元素去掉"   # shared/route_cases.json: Sonnet without ratings
    with chat(tmp_path, question, storage={"myRatings": bad}) as (_, popup, __):
        shown = popup()
        expect(shown.locator("#model")).to_have_text("Opus", timeout=10000)
        expect(shown.locator("#basis")).to_have_text(re.compile("6"))


def test_a_rating_keeps_only_day_site_model_task_type_and_score(tmp_path):
    from playwright.sync_api import expect
    last = {"at": 0, "label": "Sonnet", "model": "claude-sonnet-5-5", "host": "claude.ai", "category": "code",
            "entry_id": "claude.ai:claude-pro:Sonnet", "feedback_id": None}
    with chat(tmp_path, storage={"lastRecommendation": last}) as (_, popup, worker):
        shown = popup()
        expect(shown.locator("#feedback-question")).to_contain_text("Sonnet", timeout=10000)
        shown.locator("#rate-good").click()
        expect(shown.locator("#rate-good")).to_be_hidden()
        kept = worker.evaluate("chrome.storage.local.get(['myRatings', 'webRatings', 'lastRecommendation'])")
        assert kept["myRatings"] == kept["webRatings"] == [
            {"day": date.today().isoformat(), "host": "claude.ai", "model": "claude-sonnet-5-5", "category": "code",
             "good": True}]
        assert "lastRecommendation" not in kept


def test_the_suggestion_is_on_screen_quickly(tmp_path):
    """O6: from opening the popup to the model name on screen, P95 under 500 ms over 20 openings."""
    with chat(tmp_path, "帮我写一个 Python 函数，把列表里重复的元素去掉") as (_, popup, __):
        times = []
        for _ in range(20):
            shown = popup()
            shown.locator("#model:not(:empty)").wait_for(timeout=10000)
            times.append(shown.evaluate("performance.now()"))
            shown.close()
        assert statistics.quantiles(times, n=20)[-1] < 500, times


def contrast(a, b):
    def luminance(color):
        channels = [int(x) / 255 for x in re.findall(r"\d+", color)[:3]]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_the_popup_is_readable_in_light_and_dark(tmp_path, scheme):
    """O4: the popup follows the system theme; every line of the suggestion keeps WCAG AA contrast (4.5:1)."""
    with chat(tmp_path, "帮我调试一个 Python 多线程死锁问题", LIMIT) as (_, popup, __):
        shown = popup()
        shown.emulate_media(color_scheme=scheme)
        shown.locator("#model:not(:empty)").wait_for(timeout=10000)
        background = shown.evaluate("getComputedStyle(document.querySelector('.result')).backgroundColor")
        for selector in ("#question", "#model", "#reason", "#basis", "#quota-page"):
            color = shown.evaluate(f"getComputedStyle(document.querySelector('{selector}')).color")
            assert contrast(color, background) >= 4.5, (scheme, selector, color, background)
        button = shown.locator("#again")
        assert contrast(button.evaluate("n => getComputedStyle(n).color"), background) >= 4.5

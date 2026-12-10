"""O4 and O7 on stand-in claude.ai pages in real Chromium: the tag follows the site's dark or light theme with
readable contrast, is announced politely, never takes the focus, can be reached with Tab and closed with Esc."""
import re

import pytest

from tests.playwright_browser import EXTENSION_SKIP_REASON, extension_launch_options, missing
from tests.test_v36_page_extras import SNAPSHOT, extension_copy

PAGE = """<!doctype html><html><body style="background:{background};color:{text};margin:0">
<button data-testid="model-selector-dropdown">Claude Opus 5.5</button>
<div data-testid="chat-input"><div class="ProseMirror" contenteditable="true"></div></div>
</body></html>"""


def luminance(color):
    channels = [int(x) / 255 for x in re.findall(r"\d+", color)[:3]]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def tag_nodes(cdp):
    """(host attributes, wrapper attributes, first button backendNodeId) from the pierced DOM, or None."""
    def walk(node, inside):
        attrs = dict(zip(node.get("attributes", [])[::2], node.get("attributes", [])[1::2]))
        if "data-optimizer-draft" in attrs:
            inside = {"host": attrs}
        if inside is not None and node.get("nodeName") == "DIV" and "aria-live" in attrs:
            inside["wrapper"] = attrs
        if inside is not None and node.get("nodeName") == "BUTTON" and "button" not in inside:
            inside["button"] = node["backendNodeId"]
        for child in [*node.get("children", []), *node.get("shadowRoots", [])]:
            found = walk(child, inside)
            if found and "button" in found:
                return found
        return inside if inside and "button" in inside else None
    return walk(cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"], None)


from contextlib import contextmanager


@contextmanager
def tag_page(tmp_path, background, text, system, storage=None):
    """A stand-in claude.ai page with the extension's tag turned on; yields (page, cdp, worker)."""
    from playwright.sync_api import sync_playwright
    folder = tmp_path / "chrome"
    extension_copy(folder)
    with sync_playwright() as playwright:
        try:
            context = playwright.chromium.launch_persistent_context(
                str(tmp_path / "profile"), **extension_launch_options(headless=True), color_scheme=system,
                args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])
        except Exception as problem:  # pragma: no cover - depends on the machine
            if missing(problem):
                pytest.skip(EXTENSION_SKIP_REASON)
            raise
        try:
            context.route(re.compile(r"https://claude\.ai/.*"), lambda route: route.fulfill(
                status=200, content_type="text/html", body=PAGE.format(background=background, text=text)))
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            worker.evaluate("values => chrome.storage.local.set(values)",
                            {"draftEnabled": {"claude.ai": True}, "entrySnapshot": SNAPSHOT, **(storage or {})})
            page = context.new_page()
            page.goto("https://claude.ai/new")
            yield page, context.new_cdp_session(page), worker
        finally:
            context.close()


def shown(page, cdp):
    page.locator("div.ProseMirror").click()
    page.keyboard.type("Translate this sentence into French: good morning")
    for _ in range(40):
        page.wait_for_timeout(250)
        found = tag_nodes(cdp)
        if found:
            return found
    raise AssertionError("the tag did not appear")


@pytest.mark.parametrize("theme,background,text", [("dark", "rgb(33, 33, 33)", "rgb(236, 236, 236)"),
                                                   ("light", "rgb(255, 255, 255)", "rgb(13, 13, 13)")])
def test_the_tag_follows_the_site_theme_and_the_keyboard(tmp_path, theme, background, text):
    # the system says the opposite of the site
    with tag_page(tmp_path, background, text, "light" if theme == "dark" else "dark") as (page, cdp, _):
        found = shown(page, cdp)
        assert f"color-scheme: {theme}" in found["host"].get("style", "")
        assert found["wrapper"].get("role") == "status" and found["wrapper"]["aria-live"] == "polite"
        assert page.evaluate("document.activeElement.className") == "ProseMirror", "the focus stays in the box"
        node = cdp.send("DOM.resolveNode", {"backendNodeId": found["button"]})["object"]["objectId"]
        colors = cdp.send("Runtime.callFunctionOn", {"objectId": node, "returnByValue": True, "functionDeclaration":
                          "function() { const s = getComputedStyle(this); "
                          "const bg = getComputedStyle(this.parentElement).backgroundColor; "
                          "return [s.color, s.backgroundColor, bg]; }"})["result"]["value"]
        assert contrast(colors[0], colors[1]) >= 4.5, colors
        assert luminance(colors[1]) < 0.2 if theme == "dark" else luminance(colors[1]) > 0.8, colors
        page.keyboard.press("Tab")    # from the chat box to the tag's first button
        page.keyboard.press("Escape")
        for _ in range(20):
            if not tag_nodes(cdp):
                break
            page.wait_for_timeout(100)
        assert not tag_nodes(cdp), "Esc closed the tag"
        assert page.evaluate("document.activeElement.className") == "ProseMirror", "the focus went back"


def test_after_three_closes_a_task_type_shows_only_a_dot(tmp_path):
    """O5: the count is kept per task type in the browser only; the popup's reset brings every tag back."""
    with tag_page(tmp_path, "rgb(255, 255, 255)", "rgb(13, 13, 13)", "light") as (page, cdp, worker):
        found = shown(page, cdp)
        page.keyboard.press("Tab")
        page.keyboard.press("Escape")
        fatigue = None
        for _ in range(20):
            fatigue = worker.evaluate("chrome.storage.local.get('tagFatigue').then(s => s.tagFatigue)")
            if fatigue:
                break
            page.wait_for_timeout(100)
        assert fatigue and list(fatigue.values()) == [1], fatigue
        worker.evaluate("values => chrome.storage.local.set(values)",
                        {"tagFatigue": {category: 3 for category in fatigue}})
        page.keyboard.press("ControlOrMeta+A")
        page.keyboard.press("Backspace")
        page.wait_for_timeout(1500)
        found = shown(page, cdp)
        node = cdp.send("DOM.resolveNode", {"backendNodeId": found["button"]})["object"]["objectId"]
        label = cdp.send("Runtime.callFunctionOn", {"objectId": node, "returnByValue": True, "functionDeclaration":
                         "function() { return [this.textContent, this.getAttribute('aria-label'), "
                         "this.nextElementSibling.hidden]; }"})["result"]["value"]
        assert label[0] == "•" and label[1] and label[2], label   # a dot, still named, and no close button

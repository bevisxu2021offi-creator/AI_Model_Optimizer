"""Which Chromium the browser tests use.

PLAYWRIGHT_CHROMIUM_EXECUTABLE points at an installed browser (for example
/Applications/Google Chrome.app/Contents/MacOS/Google Chrome). Without it, Playwright's own Chromium is used.
Only when neither exists are the browser tests skipped.
"""
import os


def launch_options(**extra):
    path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    return {**({"executable_path": path} if path else {"channel": "chromium"}), **extra}


def branded_chrome(path):
    """Google Chrome itself (not Chromium, not Chrome for Testing): since version 137 it ignores --load-extension."""
    name = os.path.basename(path or "")
    return name in {"Google Chrome", "chrome.exe", "google-chrome", "google-chrome-stable"} and "for Testing" not in path


def extension_launch_options(**extra):
    """Like launch_options, but never branded Chrome: Playwright's Chromium is used instead."""
    path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    if path and not branded_chrome(path):
        return {"executable_path": path, **extra}
    return {"channel": "chromium", **extra}


def missing(problem):
    """True when the failure only means no browser is installed (so the test may skip)."""
    return "Executable doesn't exist" in str(problem) or "executable doesn't exist" in str(problem).lower()


EXTENSION_SKIP_REASON = ("Extension tests need Chromium or Chrome for Testing (Google Chrome 137+ cannot load an "
                         "unpacked extension from the command line): run `python -m playwright install chromium`, "
                         "or point PLAYWRIGHT_CHROMIUM_EXECUTABLE at Chromium / Chrome for Testing.")
SKIP_REASON = ("No Chromium for the browser tests: run `python -m playwright install chromium`, or set "
               "PLAYWRIGHT_CHROMIUM_EXECUTABLE to an installed Chrome.")


def shadow_text(ctx, page, attribute):
    """All text inside the element carrying `attribute`, including its closed shadow root (DevTools protocol)."""
    session = ctx.new_cdp_session(page)
    try:
        root = session.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]

        def walk(node):
            yield node
            for child in [*node.get("children", []), *node.get("shadowRoots", [])]:
                yield from walk(child)
        hosts = [n for n in walk(root) if attribute in n.get("attributes", [])[::2]]
        nodes = [n for host in hosts for n in walk(host)]
        styles = {n["nodeId"] for n in nodes if n.get("nodeName") == "STYLE"}
        text = [n["nodeValue"].strip() for n in nodes if n.get("nodeType") == 3 and n.get("parentId") not in styles]
        return " ".join(part for part in text if part)
    finally:
        session.detach()


def click_shadow_button(ctx, page, attribute, label):
    """Click the button whose text is `label` inside a closed shadow root, at its on-screen position."""
    session = ctx.new_cdp_session(page)
    try:
        root = session.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]

        def walk(node):
            yield node
            for child in [*node.get("children", []), *node.get("shadowRoots", [])]:
                yield from walk(child)
        host = next(n for n in walk(root) if attribute in n.get("attributes", [])[::2])
        button = next(n for n in walk(host) if n.get("nodeName") == "BUTTON" and
                      " ".join(c["nodeValue"] for c in walk(n) if c.get("nodeType") == 3).strip() == label)
        quad = session.send("DOM.getBoxModel", {"backendNodeId": button["backendNodeId"]})["model"]["content"]
    finally:
        session.detach()
    page.mouse.click((quad[0] + quad[4]) / 2, (quad[1] + quad[5]) / 2)


def message(worker, key, *values):
    """The extension's own words, as Chrome resolves them for this machine (CI runners use the English file even
    when getUILanguage() says zh). With no values, the text before the first placeholder."""
    if values:
        return worker.evaluate("([key, values]) => chrome.i18n.getMessage(key, values)", [key, [str(v) for v in values]])
    return worker.evaluate("key => chrome.i18n.getMessage(key, ['\\u0001']).split('\\u0001')[0]", key)

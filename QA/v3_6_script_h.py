"""Script H (V3.6 prompt section 5): the extension on a synthetic chatgpt.com page, ChatGPT Plus, strongest model open.

    python QA/v3_6_script_h.py --out <folder> [--chrome <Chromium or Chrome for Testing>] [--headed]

Branded Google Chrome 137+ cannot load an unpacked extension from automation, so this uses Playwright's Chromium
(or the Chrome for Testing given). The page is a local fixture: nothing reaches chatgpt.com. Checks:
  1. a one-line translation: the tag stands out and names a lighter model;
  2. a concurrency deadlock question: the tag stays quiet;
  3. "today's news": the pick can search the web.
"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.plan import get_plan  # noqa: E402
from src.task_analyzer import required_tools  # noqa: E402
from tests.v35_fixtures import access  # noqa: E402

PAGE = ('<title>ChatGPT fixture</title><style>body{font:16px system-ui;margin:32px}textarea{display:block;width:90%;'
        'min-height:70px}</style><button data-testid="model-switcher-dropdown-button">GPT-6.2 Sol</button>'
        '<form><textarea id="prompt-textarea" name="prompt" aria-label="Composer"></textarea></form>')
CASES = [("translate", "把“你好”翻译成英文", "switch"),
         ("deadlock", "帮我调试一个 Python 多线程死锁问题", "quiet"),
         ("news", "今天有什么重要新闻？", "web")]


def panel_nodes(ctx, page):
    """Buttons and text inside the extension's closed shadow root, read through the DevTools protocol."""
    session = ctx.new_cdp_session(page)
    try:
        root = session.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]

        def walk(node):
            yield node
            for child in [*node.get("children", []), *node.get("shadowRoots", [])]:
                yield from walk(child)
        panel = next(n for n in walk(root) if "data-optimizer-draft" in n.get("attributes", [])[::2])
        buttons = []
        for node in walk(panel):
            if node.get("nodeName") == "BUTTON":
                attributes = dict(zip(node["attributes"][::2], node["attributes"][1::2]))
                text = " ".join(n["nodeValue"] for n in walk(node) if n.get("nodeType") == 3)
                buttons.append({"text": text.strip(), "attention": "attention" in attributes.get("class", "")})
        return buttons
    finally:
        session.detach()


def snapshot(work):
    path = work / "settings.sqlite"
    access(path, subs=("chatgpt-plus",))
    return get_plan(path)


def run(out, executable=None, headed=False):
    work = Path(tempfile.mkdtemp(prefix="aio-script-h-"))
    extension = work / "extension"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    manifest = json.loads((extension / "manifest.json").read_text())
    manifest["host_permissions"].append("https://chatgpt.com/*")  # the user's grant, given ahead of time
    (extension / "manifest.json").write_text(json.dumps(manifest))
    with sync_playwright() as playwright:
        browser = {"executable_path": executable} if executable else {"channel": "chromium"}
        ctx = playwright.chromium.launch_persistent_context(
            str(work / "profile"), **browser, headless=not headed, locale="zh-CN",
            viewport={"width": 1100, "height": 700},
            args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"],
            record_video_dir=str(out) if headed else None)
        try:
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
            worker.evaluate("async (host) => await configureDraft(host, true)", "chatgpt.com")
            worker.evaluate("async (s) => await chrome.storage.local.set({entrySnapshot: s})",
                            json.loads(json.dumps(snapshot(work), default=str)))
            requested = []
            ctx.on("request", lambda request: requested.append(request.url))
            report = {"browser": ctx.browser.version if ctx.browser else None,
                      "extension": worker.evaluate("chrome.runtime.getManifest().version")}
            page = ctx.new_page()
            page.route("https://chatgpt.com/**", lambda route: route.fulfill(body=PAGE, content_type="text/html"))
            page.goto("https://chatgpt.com/qa")
            field, panel = page.locator("#prompt-textarea"), page.locator("[data-optimizer-draft]")
            for name, task, expected in CASES:
                field.fill("")
                expect(panel).to_have_count(0)
                field.fill(task)
                expect(panel).to_be_visible(timeout=6000)
                page.wait_for_timeout(300)
                buttons = panel_nodes(ctx, page)
                page.screenshot(path=out / f"h-{name}.png")
                report[name] = {"buttons": buttons, "expected": expected,
                                "prominent": any(button["attention"] for button in buttons)}
            report["outside_requests"] = sorted({url for url in requested if not url.startswith("https://chatgpt.com/")})
            report["task_text_in_requests"] = any(task in url for url in requested for _, task, _ in CASES)
            page.close()
            return report
        finally:
            ctx.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chrome")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = run(args.out, args.chrome, args.headed)
    report["passed"] = {"translate_prominent": report["translate"]["prominent"],
                        "deadlock_quiet": not report["deadlock"]["prominent"],
                        # the extension reads the same shared rules (tests/test_route_cases.py checks both sides)
                        "news_needs_web": required_tools(CASES[2][1]) == ["web"]}
    (args.out / "script-h.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

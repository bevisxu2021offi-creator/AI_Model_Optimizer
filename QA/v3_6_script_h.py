"""Script H: the side panel next to stand-in pages for chatgpt.com, claude.ai and gemini.google.com.

    python QA/v3_6_script_h.py --out <folder> [--chrome <Chromium or Chrome for Testing>] [--headed]

Branded Google Chrome 137+ cannot load an unpacked extension from automation, so this uses Playwright's Chromium
(or the Chrome for Testing given). Chrome's real side panel cannot be driven from automation either: the panel page
is opened in its own window, 360 px wide, and each screenshot puts it beside the chat page. The chat pages are the
local stand-ins of tests/test_v36_popup_suggest.py; nothing reaches the real sites. For each site:
  1. typing a question the open model fits: the card is quiet;
  2. typing one where another model fits: "switch to Y", prominent (screenshot 1);
  3. attaching a file: the card is asked again at once (screenshot 2);
  4. sending: the card stays, marked as the question just sent (screenshot 3);
  5. nothing is added to the chat page and nothing goes to another address.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.test_v36_popup_suggest import (  # noqa: E402
    FOLLOW, OUTSIDE_THE_BOX, SENT, SITES, page_html, snapshot, type_in)

CHAT, PANEL, HEIGHT = 900, 360, 640


def side_by_side(page, panel, path):
    """The chat page on the left and the panel on the right, as Chrome lays them out."""
    left, right = path.with_suffix(".chat.png"), path.with_suffix(".panel.png")
    page.screenshot(path=left)
    panel.screenshot(path=right)
    with Image.open(left) as a, Image.open(right) as b:
        joined = Image.new("RGB", (a.width + b.width, max(a.height, b.height)), "white")
        joined.paste(a, (0, 0))
        joined.paste(b, (a.width, 0))
        joined.save(path)
    left.unlink()
    right.unlink()


def card(panel):
    def read(selector):
        found = panel.locator(selector)
        return found.inner_text() if found.is_visible() else ""
    return {"label": read("#question-label"), "question": read("#question"), "verdict": read("#verdict"),
            "tone": panel.locator("#verdict").get_attribute("class") or "", "reason": read("#reason"),
            "how": read("#how"), "basis": read("#basis")}


def one_site(context, extension, host, out):
    site, steps = SITES[host], {}
    page = context.new_page()
    page.set_viewport_size({"width": CHAT, "height": HEIGHT})
    page.goto(f"https://{host}/new")
    before = page.evaluate(OUTSIDE_THE_BOX)
    panel = context.new_page()
    panel.set_viewport_size({"width": PANEL, "height": HEIGHT})
    panel.add_init_script(f"({FOLLOW})({json.dumps(host)})")
    panel.goto(f"chrome-extension://{extension}/sidepanel.html")
    page.bring_to_front()
    type_in(page, host, site["quiet"])
    expect(panel.locator("#verdict")).to_have_class(re.compile("quiet"), timeout=10000)
    steps["fits"] = card(panel)
    type_in(page, host, site["loud"])
    expect(panel.locator("#verdict")).to_have_class(re.compile("loud"), timeout=5000)
    steps["typing"] = card(panel)
    side_by_side(page, panel, out / f"{host}-1-typing.png")
    drawn = panel.evaluate("document.body.dataset.drawnAt")
    page.set_input_files("#upload", files=[{"name": "photo.png", "mimeType": "image/png", "buffer": b"\x89PNG" + b"0" * 64}])
    panel.wait_for_function("old => document.body.dataset.drawnAt !== old", arg=drawn, timeout=3000)
    steps["upload"] = card(panel)
    side_by_side(page, panel, out / f"{host}-2-upload.png")
    page.locator("#send").click()
    expect(panel.locator("#question-label")).to_have_text(SENT, timeout=5000)
    page.wait_for_timeout(600)
    steps["sent"] = card(panel)
    side_by_side(page, panel, out / f"{host}-3-sent.png")
    steps["added_to_page"] = page.evaluate(OUTSIDE_THE_BOX) - before
    panel.close()
    page.close()
    return steps


def browser(playwright, work, executable, headed):
    folder = work / "chrome"
    shutil.copytree(ROOT / "extensions/chrome", folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    manifest["host_permissions"] = [*manifest["host_permissions"], *(f"https://{host}/*" for host in SITES)]
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")   # the person's one-time grants
    chosen = {"executable_path": executable} if executable else {"channel": "chromium"}
    return playwright.chromium.launch_persistent_context(
        str(work / "profile"), **chosen, headless=not headed, locale="zh-CN", device_scale_factor=2,
        args=[f"--disable-extensions-except={folder}", f"--load-extension={folder}"])


def run(out, executable=None, headed=False):
    work = Path(tempfile.mkdtemp(prefix="aio-script-h-"))
    with sync_playwright() as playwright:
        context = browser(playwright, work, executable, headed)
        try:
            requests = []
            context.on("request", lambda request: requests.append(request.url))
            context.route(re.compile(r"https?://(?!127\.0\.0\.1).*"), lambda route: route.fulfill(
                status=200, content_type="text/html", body=next(
                    (page_html(host) for host in SITES if route.request.url.startswith(f"https://{host}/")), "")))
            worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
            worker.evaluate("values => chrome.storage.local.set(values)", {"entrySnapshot": snapshot()})
            extension = worker.url.split("/")[2]
            report = {"browser": context.browser.version if context.browser else "chromium (persistent)",
                      "extension": worker.evaluate("chrome.runtime.getManifest().version"),
                      "sites": {host: one_site(context, extension, host, out) for host in SITES}}
            report["outside_requests"] = sorted({url for url in requests if not url.startswith(
                (*(f"https://{host}/" for host in SITES), "chrome-extension://"))})
            return report
        finally:
            context.close()
            shutil.rmtree(work, ignore_errors=True)


def checks(report):
    passed = {}
    for host, steps in report["sites"].items():
        typed, sent = steps["typing"], steps["sent"]
        passed[host] = {"fits_is_quiet": "quiet" in steps["fits"]["tone"],
                        "switch_is_loud": "loud" in typed["tone"] and SITES[host]["switch"] in typed["verdict"],
                        "sent_is_kept": bool(SENT.search(sent["label"])) and sent["question"] == SITES[host]["loud"],
                        "nothing_added": steps["added_to_page"] == 0}
    passed["no_outside_requests"] = report["outside_requests"] == []
    return passed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chrome")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = run(args.out, args.chrome, args.headed)
    report["passed"] = checks(report)
    (args.out / "script-h.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["passed"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

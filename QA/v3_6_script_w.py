"""Stage 1B acceptance (V3.6 section 2B, W): fresh extension -> welcome page -> one click and three answers ->
chatgpt.com fixture -> tag appears -> drop a 40-page scan -> page count read automatically. The AI Optimizer app is
never started and the popup is never opened. Screenshots and a JSON record go to --out.

    python QA/v3_6_script_w.py --out <folder>

Uses Playwright's Chromium (Google Chrome 137+ cannot load an unpacked extension from automation). Chromium
cannot click a permission prompt, so the copy under test lists the sites as already granted.
"""
import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import shadow_text  # noqa: E402
from tests.test_v36_page_files import PAGE, scanned_pdf  # noqa: E402
from tests.test_v36_welcome import granted_copy, launch, sync_api, welcome_page  # noqa: E402


def run(out):
    work = Path(tempfile.mkdtemp(prefix="aio-script-w-"))
    report = {}
    with sync_api.sync_playwright() as playwright:
        ctx = launch(playwright, work, granted_copy(work))
        try:
            requested = []
            ctx.on("request", lambda request: requested.append(request.url))
            page = welcome_page(ctx)
            page.wait_for_load_state()
            page.set_viewport_size({"width": 900, "height": 1000})
            page.screenshot(path=out / "w-01-welcome.png", full_page=True)
            page.get_by_role("button", name="在这些 AI 网站上显示建议").click()
            page.get_by_label("ChatGPT Plus").check()
            sync_api.expect(page.locator("#access-status")).to_have_text("已保存。")
            page.screenshot(path=out / "w-02-answered.png", full_page=True)
            report["welcome_opened_on_install"] = True

            chat = ctx.new_page()
            chat.set_viewport_size({"width": 900, "height": 600})
            chat.route("https://chatgpt.com/**", lambda route: route.fulfill(body=PAGE, content_type="text/html"))
            chat.goto("https://chatgpt.com/qa")
            chat.get_by_label("Composer").fill("把“你好”翻译成英文")
            sync_api.expect(chat.locator("[data-optimizer-draft]")).to_be_visible(timeout=6000)
            chat.wait_for_timeout(300)
            chat.screenshot(path=out / "w-03-tag.png")
            report["tag_text"] = shadow_text(ctx, chat, "data-optimizer-draft")

            chat.goto("https://chatgpt.com/qa2")
            chat.wait_for_timeout(500)
            start = time.perf_counter()
            chat.get_by_label("Files").set_input_files({"name": "scan.pdf", "mimeType": "application/pdf",
                                                        "buffer": scanned_pdf(40)})
            sync_api.expect(chat.locator("[data-optimizer-draft]")).to_be_visible(timeout=3000)
            report["scan_seconds"] = round(time.perf_counter() - start, 3)
            chat.screenshot(path=out / "w-04-scan.png")
            report["scan_pages_read"] = "自动读出：40 页" in shadow_text(ctx, chat, "data-optimizer-draft")
            report["outside_requests"] = sorted({url for url in requested
                                                 if not url.startswith(("chrome-extension://", "https://chatgpt.com/"))})
        finally:
            ctx.close()
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = run(args.out)
    (args.out / "script-w.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

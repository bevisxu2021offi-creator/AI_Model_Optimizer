"""Script G baseline (V3.6 prompt section 5): a new user, fresh data folder, no settings, real Chrome.

    python QA/v3_6_first_use.py --chrome '/path/to/Google Chrome' --out <folder>

Measures what the health table needs: top-level navigation items, clickable controls in the first screen
(1280x900), and whether "帮我写一封请假邮件" gets a recommendation within 60 seconds without visiting Settings.
Every request that leaves 127.0.0.1 is answered locally and counted, so the page never goes online.
"""
import argparse
import json
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests/e2e"))
from conftest import running_app  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

TASK = "帮我写一封请假邮件"
CONTROLS = ("button:visible, a[href]:visible, input:visible, textarea:visible, select:visible, "
            "[role=button]:visible, [role=combobox]:visible, [role=radio]:visible, [role=checkbox]:visible, "
            "[role=tab]:visible, summary:visible")


def first_screen_controls(page):
    """Distinct clickable elements whose box starts inside the first 900 px."""
    count = 0
    for handle in page.locator(CONTROLS).element_handles():
        box = handle.bounding_box()
        if box and box["width"] > 0 and box["height"] > 0 and box["y"] < 900:
            count += 1
    return count


def run(chrome, out):
    outside = []
    with tempfile.TemporaryDirectory(prefix="aio-v36-g-") as temp, running_app(Path(temp)) as app, \
            sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=chrome, headless=False)
        page = browser.new_context(locale="zh-CN", viewport={"width": 1280, "height": 900}).new_page()
        page.route(re.compile(r"https?://(?!127\.0\.0\.1|localhost).*"),
                   lambda route, request: (outside.append(request.url), route.fulfill(status=200, body="")))
        start = time.perf_counter()
        page.goto(app.url)
        field = page.get_by_label("你想让 AI 帮你做什么？")
        field.wait_for(timeout=30000)
        page.wait_for_timeout(500)
        page.screenshot(path=out / "g-01-home.png")
        nav = page.locator('header [data-testid="stTopNavLink"]:visible, header [data-testid="stTopNavSection"]:visible')
        numbers = {"nav_items": nav.count(), "first_screen_controls": first_screen_controls(page)}
        field.fill(TASK)
        page.get_by_role("button", name="推荐模型").click()
        try:
            page.locator(".aio-model").wait_for(timeout=60000 - int((time.perf_counter() - start) * 1000))
            numbers["recommended"] = page.locator(".aio-model").inner_text().strip()
        except Exception:  # recorded, not hidden: no recommendation in time
            numbers["recommended"] = None
        numbers["seconds"] = round(time.perf_counter() - start, 1)
        page.wait_for_timeout(500)
        page.screenshot(path=out / "g-02-after-recommend.png", full_page=True)
        # Page text is not kept: Settings lists local tool folders, which include the user's home path.
        numbers["ended_on"] = page.locator('[data-testid="stTopNavLink"][aria-current="page"], '
                                           '[data-testid="stTopNavLink"][aria-selected="true"]').all_inner_texts()
        numbers["outside_requests"] = sorted(set(outside))
        browser.close()
    return numbers


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    numbers = run(args.chrome, args.out)
    (args.out / "first-use.json").write_text(json.dumps(numbers, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(numbers, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

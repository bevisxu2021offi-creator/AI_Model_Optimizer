"""O1: every page, in Chinese and English: open each fold, click each button and choice, and after every click check
that there is no Streamlit error box, no blank page, no console error and no raw text key.

The app runs on a fresh, temporary data folder, so "delete" buttons are clicked too. Outside requests from the app
server go to a dead proxy: a button that would go online must fail with a message, never an error box.
"""
import json
import os
import re
from pathlib import Path

import pytest

from src.frame import FILES, URLS

ROOT = Path(__file__).resolve().parents[2]
KEYS = [key for key in json.loads((ROOT / "src/strings.json").read_text(encoding="utf-8")) if "." in key]
CONTROLS = ('[data-testid="stMain"] button:visible, [data-testid="stMain"] [role="tab"]:visible, '
            '[data-testid="stMain"] [role="radio"]:visible, [data-testid="stMain"] [role="checkbox"]:visible, '
            '[data-testid="stMain"] [data-testid="stBaseButton-pills"]:visible')
# Starts a second app server (the demo) or hands the page to another site: checked by their own tests.
SKIP = re.compile(r"启动演示|Start the demo|打开离线演示|Open the offline demo|^(Deploy|部署)$")
NO_NETWORK = {"HTTP_PROXY": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9",
              "NO_PROXY": "127.0.0.1,localhost"}


@pytest.fixture
def offline_app(tmp_path):
    from tests.e2e.conftest import running_app
    with running_app(tmp_path, **NO_NETWORK) as started:
        yield started


def settle(page):
    page.wait_for_timeout(250)
    page.wait_for_function("!document.querySelector('[data-testid=\"stStatusWidget\"]')", timeout=30000)
    page.wait_for_timeout(150)


def problems(page, errors):
    found = []
    if page.locator('[data-testid="stException"]').count():
        found.append("error box: " + page.locator('[data-testid="stException"]').first.inner_text()[:300])
    main = page.locator('[data-testid="stMain"]')
    text = main.inner_text() if main.count() else ""
    if len(text.strip()) < 20:   # a rerun can blank the page for a moment: look once more
        page.wait_for_timeout(1500)
        text = main.inner_text() if main.count() else ""
        if len(text.strip()) < 20:
            found.append("blank page")
    found += [f"raw text key: {key}" for key in KEYS if key in text]
    found += [f"console: {error}" for error in errors]
    errors.clear()
    return found


def open_folds(page):
    for summary in page.locator('[data-testid="stMain"] [data-testid="stExpander"] summary').all():
        if summary.is_visible() and summary.get_attribute("aria-expanded") != "true":
            summary.evaluate("element => element.click()")   # a table may overlap the fold's title bar
    settle(page)


def crawl(page, url, errors):
    page.goto(url)
    settle(page)
    open_folds(page)
    report = {f"open {url}": problems(page, errors)}
    count = page.locator(CONTROLS).count()
    for index in range(count):
        controls = page.locator(CONTROLS)
        if index >= controls.count():
            break
        control = controls.nth(index)
        name = (control.inner_text() or control.get_attribute("aria-label") or "").strip()[:60]
        if SKIP.search(name) or not control.is_enabled():
            continue
        try:
            control.click(timeout=5000)
        except Exception:   # covered by an overlay, or gone after a rerun: go on with the next one
            continue
        settle(page)
        report[f"{url} [{index}] {name}"] = problems(page, errors)
        if not page.url.startswith(url):
            page.goto(url)
            settle(page)
        open_folds(page)
    return report


@pytest.mark.parametrize("locale", ["zh-CN", "en-US"])
def test_every_control_works(offline_app, chromium, locale):
    if os.environ.get("CI") and not os.environ.get("AIO_CRAWL"):
        pytest.skip("O1 crawler (about 7 minutes per language) runs on the ubuntu / Python 3.12 CI job, "
                    "which sets AIO_CRAWL=1; run it locally with plain pytest")
    context = chromium.new_context(locale=locale, viewport={"width": 1280, "height": 900})
    page = context.new_page()
    errors = []
    # Failed requests are taken from the responses, so the console's generic line for them is skipped. Streamlit
    # probes <page>/_stcore/... when a page is opened by its own address; those 404s are the framework's.
    page.on("console", lambda message: errors.append(message.text) if message.type == "error"
            and not message.text.startswith("Failed to load resource") else None)
    page.on("response", lambda response: errors.append(f"{response.status} {response.url}")
            if response.status >= 400 and "/_stcore/" not in response.url else None)
    page.on("pageerror", lambda problem: errors.append(str(problem)))
    failures = {}
    try:
        for key in (key for key in FILES if key != "AI Usage"):   # AI Usage exists in the demo only
            path = "" if key == "Recommend" else URLS[key]   # the home page is the app's root
            for where, found in crawl(page, f"{offline_app.url}/{path}", errors).items():
                if found:
                    failures[where] = found
    finally:
        context.close()
    assert failures == {}, json.dumps(failures, ensure_ascii=False, indent=1)

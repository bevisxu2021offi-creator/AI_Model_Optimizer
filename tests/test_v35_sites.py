"""Composer selectors against markup observed on the public pages (2026-12-09, stage4/run25), not invented shapes."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sync_api = pytest.importorskip("playwright.sync_api")

OBSERVED = {
    # logged-out chatgpt.com: the old #prompt-textarea is absent
    "chatgpt.com": '<textarea id="mobile-composer-prompt" name="prompt" aria-label="Chat with ChatGPT" '
                   'placeholder="Ask ChatGPT"></textarea>',
    # chat.mistral.ai now opens /work with a ProseMirror editor without a role
    "chat.mistral.ai": '<div class="ProseMirror" contenteditable="true" data-placeholder="Ask anything"></div>',
    # the shape the existing fixtures use stays supported
    "claude.ai": '<div class="ProseMirror" contenteditable="true" role="textbox"></div>',
}


def test_composer_selectors_match_observed_markup():
    if not shutil.which("node"):
        pytest.skip("Node.js is needed to run the extension rules: install Node.js 20+ (https://nodejs.org) and rerun")
    from tests.playwright_browser import launch_options, missing
    sites = json.loads(subprocess.run(["node", "-e", "require('./extensions/chrome/draft_sites.js');"
                                       "process.stdout.write(JSON.stringify(globalThis.optimizerDraftSites))"],
                                      cwd=ROOT, check=True, capture_output=True, text=True).stdout)
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(**launch_options(headless=True))
        except Exception as problem:  # pragma: no cover
            if missing(problem):
                pytest.skip("No Chromium: run `python -m playwright install chromium` and rerun")
            raise
        page = browser.new_page()
        for host, markup in OBSERVED.items():
            page.set_content(f"<form>{markup}</form>")
            assert page.locator(sites[host]["composer"]).count() == 1, host
        browser.close()

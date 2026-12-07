"""Playwright DOM fixtures for three adapters. No provider pages or accounts are opened."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "extensions/chrome"
FIXTURES = {
    "chatgpt.com": ("<p data-message-author-role=user>Debug Python secret example</p>",
                    "<div data-message-author-role=assistant>Here is a sample result.</div>", "ChatGPT"),
    "claude.ai": ("<p data-testid=user-message>Debug Python secret example</p>",
                  '<div data-is-streaming="false"><div class="standard-markdown">Here is a sample result.</div></div>', "Claude"),
    "gemini.google.com": ("<user-query>Debug Python secret example</user-query>",
                         '<model-response><p class="markdown">Here is a sample result.</p></model-response>', "Gemini"),
}

with sync_playwright() as tools:
    browser = tools.chromium.launch(executable_path=os.environ.get("ROUTER_BROWSER_PATH"))
    for host, (user, response, provider) in FIXTURES.items():
        page = browser.new_page()
        page.route("**/*", lambda route: route.fulfill(body="<html><body></body></html>", content_type="text/html"))
        page.goto(f"https://{host}/fixture-only")
        page.evaluate("""() => {
            window.records = [];
            window.enabled = false;
            window.chrome = { storage: {local: {get: async () => ({
                token: "fixture", enabled: {[location.hostname]: window.enabled}
            })}}, runtime: { sendMessage: async message => { records.push(message.payload); return true; }}};
        }""")
        page.add_script_tag(path=EXT / "adapters.js")
        page.add_script_tag(path=EXT / "content.js")
        page.locator("body").evaluate("(el, html) => el.innerHTML = html", user + response)
        page.wait_for_timeout(2500)
        assert page.evaluate("records.length") == 0
        page.evaluate("() => { window.enabled = true; document.body.append('new-render'); }")
        page.wait_for_function("records.length === 1")
        item = page.evaluate("records[0]")
        assert item["provider"] == provider and item["task_category"] == "code"
        assert item["total_tokens"] == item["input_tokens"] + item["output_tokens"]
        assert "secret example" not in str(item)
        page.evaluate("document.body.append('same-render')")
        page.wait_for_timeout(2550)
        assert page.evaluate("records.length") == 1
        page.close()
        print(provider, "fixture passed (disabled, enabled, derived metadata, duplicate mutation)")

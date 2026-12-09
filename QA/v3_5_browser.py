"""Synthetic browser acceptance for V3.5. No provider sign-in or upload."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from http.server import HTTPServer
import io
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.collectors.base import database, store  # noqa: E402
from src.collectors.browser_bridge import handler_for  # noqa: E402
from src.entry_feedback import record, summary  # noqa: E402
from src.extension_id import EXTENSION_ID  # noqa: E402
from tests.e2e.conftest import free_port, running_app  # noqa: E402
from tests.v35_fixtures import access  # noqa: E402

MARKER = "Write a polite two-sentence note about sample order ORCHID-QA-2357."
SITES = {
    "chatgpt.com": '<textarea id="prompt-textarea" aria-label="Composer"></textarea>',
    "claude.ai": '<div class="ProseMirror" contenteditable="true" role="textbox"> </div>',
    "gemini.google.com": '<rich-textarea><div role="textbox" contenteditable="true"> </div></rich-textarea>',
}


def panel_text(ctx, page):
    """Read the closed-shadow test label without adding a production data attribute."""
    session = ctx.new_cdp_session(page)
    try:
        root = session.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]
        def nodes(node):
            yield node
            for child in [*node.get("children", []), *node.get("shadowRoots", [])]:
                yield from nodes(child)
        panel = next(node for node in nodes(root) if "data-optimizer-draft" in node.get("attributes", [])[::2])
        return " ".join(node["nodeValue"] for node in nodes(panel) if node.get("nodeType") == 3)
    finally:
        session.detach()


def draft_checks(browser_type, work, out, executable):
    extension = work / "fixture-extension"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    manifest = extension / "manifest.json"
    data = json.loads(manifest.read_text())
    data["host_permissions"] += [f"https://{host}/*" for host in SITES]
    manifest.write_text(json.dumps(data))
    ctx = browser_type.launch_persistent_context(
        str(work / "extension-profile"), executable_path=executable, headless=True, locale="en-US",
        args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
    try:
        worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=8000)
        version = worker.evaluate("chrome.runtime.getManifest().version")
        requested = []
        ctx.on("request", lambda request: requested.append(request.url))
        report = {}
        quiet_label = worker.evaluate("chrome.i18n.getMessage('draftStay')")
        for host, composer in SITES.items():
            worker.evaluate("""async (host) => {
                return await configureDraft(host, true);
            }""", host)
            if not worker.evaluate("async (host) => (await chrome.scripting.getRegisteredContentScripts()).some(s => s.matches.includes('https://' + host + '/*'))", host):
                raise AssertionError(f"Site permission was not granted: {host}")
            page = ctx.new_page()
            page.route(f"https://{host}/**", lambda route: route.fulfill(body=(
                '<title>Fixture</title><style>body{font:18px system-ui;margin:35px}form{max-width:650px}'
                'textarea,[role=textbox]{display:block;min-height:60px;width:95%;border:1px solid gray}</style>'
                f'<h1>{host} fixture</h1><form>{composer}<input type=file aria-label="Files"></form>'), content_type="text/html"))
            page.goto(f"https://{host}/qa")
            field, panel = page.get_by_role("textbox"), page.locator("[data-optimizer-draft]")
            field.fill(MARKER)
            expect(panel).to_be_visible(timeout=6000)
            assert quiet_label in panel_text(ctx, page), host
            assert field.inner_text() == MARKER if host != "chatgpt.com" else field.input_value() == MARKER
            page.screenshot(path=out / f"fixture-{host}-offline.png")
            field.fill("What is an example of a reference number?")
            expect(panel).to_have_count(0)
            expect(panel).to_be_visible(timeout=6000)
            page.get_by_label("Files").set_input_files({"name":"fixture.png", "mimeType":"image/png",
                                                      "buffer": sample_image()})
            expect(panel).to_be_visible(timeout=6000)
            page.screenshot(path=out / f"fixture-{host}-attachment.png")
            page.evaluate("history.pushState({}, '', '/qa-second')")
            expect(panel).to_have_count(0)
            worker.evaluate("(host) => configureDraft(host, false)", host)
            expect(panel).to_have_count(0)
            page.close()
            report[host] = {"fixture": True, "draft_unchanged": True, "rapid_edit": True,
                            "file_metadata": True, "navigation": True, "consent_revocation": True}
        assert all(MARKER not in url for url in requested)
        assert all(any(url.startswith("https://" + host + "/") for host in SITES)
                   for url in requested), requested
        storage = worker.evaluate("chrome.storage.local.get(null)")
        assert "ORCHID-QA-2357" not in json.dumps(storage) and "fixture.png" not in json.dumps(storage)
        return {"version": version, "sites": report, "network": sorted(set(requested))}
    finally:
        ctx.close()


def bridge_checks(browser_type, work, out, executable):
    extension = work / "paired-bridge-extension"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    manifest = extension / "manifest.json"
    data = json.loads(manifest.read_text())
    data["host_permissions"].append("https://chatgpt.com/*")
    manifest.write_text(json.dumps(data))
    path = work / "pair-fixture.sqlite"
    access(path, free=("chatgpt-free",))
    token = "local-fixture-token"
    base = handler_for(path, EXTENSION_ID, token, product=True)
    calls = []

    class CheckHandler(base):
        def do_POST(self):
            if self.path == "/entry-recommend":
                # Inspect only the synthetic request and discard its body immediately.
                incoming = self.rfile.read(int(self.headers["Content-Length"]))
                payload = json.loads(incoming)
                calls.append({"attachment_keys": [sorted(a) for a in payload.get("attachments", [])],
                              "has_sample_draft": "ORCHID-QA-2357" in payload.get("task", ""),
                              "has_file_name_or_bytes": b"local-fixture.png" in incoming or b"iVBORw0KGgo" in incoming})
                self.rfile = io.BytesIO(incoming)
            return super().do_POST()

    with HTTPServer(("127.0.0.1", 0), CheckHandler) as bridge, ThreadPoolExecutor(1) as pool:
        pool.submit(bridge.serve_forever)
        ctx = browser_type.launch_persistent_context(
            str(work / "paired-bridge-profile"), executable_path=executable, headless=True,
            args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
        try:
            worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
            worker.evaluate("""async ([token, port]) => {
                await chrome.storage.local.set({token, port, localEnhancement:true});
                await configureDraft('chatgpt.com', true);
                await refreshSettings();
            }""", [token, bridge.server_port])
            page = ctx.new_page()
            remote = []
            page.on("request", lambda request: remote.append(request.url))
            page.route("https://chatgpt.com/**", lambda route: route.fulfill(
                body="<h1>Attachment fixture</h1><form><textarea id=prompt-textarea></textarea><input type=file></form>",
                content_type="text/html"))
            page.goto("https://chatgpt.com/qa-paired")
            page.locator("#prompt-textarea").fill(MARKER)
            page.locator("input[type=file]").set_input_files(
                {"name":"local-fixture.png", "mimeType":"image/png", "buffer":sample_image()})
            expect(page.locator("[data-optimizer-draft]")).to_be_visible(timeout=10000)
            page.screenshot(path=out / "paired-metadata.png")
            assert calls and any(sample["attachment_keys"] and sample["has_sample_draft"] for sample in calls), calls
            assert not any(sample["has_file_name_or_bytes"] for sample in calls)
            assert remote == ["https://chatgpt.com/qa-paired"], remote
            state = worker.evaluate("chrome.storage.local.get(null)")
            assert "ORCHID-QA-2357" not in json.dumps(state) and "local-fixture.png" not in json.dumps(state)
            assert all(b"ORCHID-QA-2357" not in f.read_bytes() and b"local-fixture.png" not in f.read_bytes()
                       for f in work.glob("*.sqlite*"))
            return {"version": worker.evaluate("chrome.runtime.getManifest().version"),
                    "provider_navigation": remote, "loopback_requests": calls, "metadata_only": True}
        finally:
            ctx.close()
            bridge.shutdown()



def sample_image():
    raw = io.BytesIO()
    image = Image.new("RGB", (480, 260), "#dbeafe")
    from PIL import ImageDraw
    ImageDraw.Draw(image).text((32, 100), "Sample traceback: ValueError: invalid value", fill="#172554")
    image.save(raw, format="PNG")
    return raw.getvalue()


def app_checks(browser_type, work, out, executable):
    with running_app(work) as app:
        browser = browser_type.launch(executable_path=executable, headless=True)
        ctx = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        requests = []
        ctx.on("request", lambda request: requests.append((request.url, request.post_data or "")))
        ctx.route(re.compile(r"https://.*"), lambda route: route.abort())
        page.goto(app.url)
        field = page.get_by_role("textbox").first
        field.fill(MARKER)
        page.get_by_role("button", name="Recommend a model", exact=True).click()
        expect(page.get_by_text("Choose the entries you can use in Settings first.")).to_be_visible(timeout=15000)
        page.screenshot(path=out / "app-01-unconfigured.png")
        page.get_by_role("link", name="Settings", exact=True).click()
        expect(page.get_by_text("Region for entry access", exact=True)).to_be_visible(timeout=15000)
        page.screenshot(path=out / "app-02a-settings-before.png")
        page.get_by_text("United States", exact=True).click()
        page.get_by_test_id("stMultiSelect").filter(has_text="Free entries I can use").locator("input").click()
        page.get_by_role("option", name="ChatGPT Free", exact=True).click()
        page.keyboard.press("Escape")
        page.get_by_role("button", name="Save plan").click()
        page.screenshot(path=out / "app-02-settings.png")
        page.get_by_role("link", name="Recommend", exact=True).click()
        page.get_by_role("textbox").first.fill(MARKER)
        page.locator('input[type=file]').set_input_files({"name":"fixture.png", "mimeType":"image/png", "buffer":sample_image()})
        page.get_by_role("button", name="Recommend a model", exact=True).click()
        expect(page.get_by_text("Free, with remaining quota unknown", exact=True)).to_be_visible(timeout=15000)
        page.screenshot(path=out / "app-03-image-result.png")
        page.get_by_role("button", name="Useful", exact=True).click()
        ctx.close()
        assert all(url.startswith(app.url) or "ORCHID-QA-2357" not in body for url, body in requests)
        for path in app.data.glob("*.sqlite*"):
            raw = path.read_bytes()
            assert b"ORCHID-QA-2357" not in raw and b"fixture.png" not in raw
        version = browser.version
        browser.close()
    return {"browser": version, "clean_setup": True, "image_route": True, "feedback": True,
            "remote_requests": [url for url, _ in requests if url.startswith("https://")]}


def billing_checks(browser_type, work, out, executable):
    with running_app(work, ROUTER_BRIDGE_PORT=str(free_port())) as app:
        access(app.history, allowed=("Google",), allow_api=True, api_monthly=10.,
               api_billed=0., api_billed_on=date.today().isoformat())
        browser = browser_type.launch(executable_path=executable, headless=True)
        session = browser.new_context(locale="en-US", viewport={"width":1280, "height":900})
        calls = []
        session.on("request", lambda request: calls.append(request.url))
        session.route("https://**/*", lambda route: route.abort())
        try:
            page = session.new_page()
            page.goto(app.url)
            page.get_by_role("textbox").first.fill("Find section 17 and the notice period in this synthetic scanned PDF.")
            page.locator("input[type=file]").set_input_files(ROOT / "demo/fixtures/v3_5/sample-scan.pdf")
            page.get_by_text("1. Confirm PDF metadata manually", exact=True).click()
            number = page.get_by_role("spinbutton", name="Page count")
            number.fill("40")
            number.press("Tab")
            page.get_by_role("button", name="Recommend a model", exact=True).click()
            basis = page.get_by_text("This estimate bills PDF page images", exact=False).first
            expect(basis).to_be_visible(timeout=15000)
            basis.scroll_into_view_if_needed()
            page.screenshot(path=out / "scan-api-cost.png")
            remote = [url for url in calls if url.startswith("https:")]
            assert not remote
            return {"browser": browser.version, "synthetic_pdf_pages": 40, "cost_basis_visible": True,
                    "optimizer_remote_requests": remote}
        finally:
            session.close()
            browser.close()


def usage_checks(browser_type, work, out, executable):
    with running_app(work, ROUTER_BRIDGE_PORT=str(free_port())) as app:
        record(app.history, {"recommendation": {"entry_id": "api:gpt-5.4", "kind": "api",
                                               "cost": .01, "cost_upper": .03},
                             "category": "code", "attachment_needs": []})
        with database(app.history) as db:
            store(db, "Fixture API", [{"source_event_id": "qa-turn", "session_id": "qa-session", "model_id": "gpt-5.4",
                                      "timestamp": datetime.now(timezone.utc).isoformat(), "environment": "OpenAI API",
                                      "actual_cost": .02, "cost_measurement": "billed"}])
        browser = browser_type.launch(executable_path=executable, headless=True)
        try:
            page = browser.new_page(locale="en-US", viewport={"width": 1280, "height": 900})
            page.goto(app.url)
            page.get_by_role("link", name="Usage", exact=True).click()
            page.get_by_text("Link recommendations to actual usage", exact=True).click()
            for label in ("Recommendation number", "Actual usage event number"):
                number = page.get_by_role("spinbutton", name=label, exact=True)
                number.fill("1")
                number.press("Tab")
            page.get_by_role("button", name="Confirm link").click()
            expect(page.get_by_text("1 linked usage events", exact=False)).to_be_visible(timeout=15000)
            assert summary(app.history)["matched"] == 1
            page.screenshot(path=out / "linked-usage.png")
            return {"browser": browser.version, "explicit_usage_links": 1, "self_reported": 0}
        finally:
            browser.close()


def followup_checks(browser_type, work, out, executable):
    """Page-count hint, the evidence-gated API option and the usage outcome metrics, in one app session."""
    from datetime import timedelta
    from src.entry_feedback import feedback
    with running_app(work, ROUTER_BRIDGE_PORT=str(free_port())) as app:
        access(app.history, subs=("google-ai-plus",), allowed=("OpenAI",), allow_api=True, api_monthly=10.,
               api_billed=0., api_billed_on=date.today().isoformat())
        now = datetime.now(timezone.utc)
        with database(app.history) as db:   # synthetic local ratings that separate the intervals
            db.executemany("""INSERT INTO history(task_id,timestamp,task_category,task_difficulty,model_recommended,
                              model_used,quality_score) VALUES(?,?,?,?,?,?,?)""",
                           [(f"{m}-{i}", (now - timedelta(days=1, minutes=i)).isoformat(), "math", "hard", m, m, q)
                            for m, q in (("gemini-4-hydrogen", .2), ("gpt-6.2-sol", .95)) for i in range(60)])
        browser = browser_type.launch(executable_path=executable, headless=True)
        session = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 1000})
        calls = []
        session.on("request", lambda request: calls.append(request.url))
        session.route("https://**/*", lambda route: route.abort())
        try:
            page = session.new_page()
            page.goto(app.url)
            page.get_by_role("textbox").first.fill("Find section 17 and the notice period in this synthetic scanned PDF.")
            page.locator("input[type=file]").set_input_files(ROOT / "demo/fixtures/v3_5/sample-scan.pdf")
            hint = page.get_by_text("a structure scan suggests about 40 pages", exact=False)
            expect(hint).to_be_visible(timeout=15000)
            page.get_by_text("1. Confirm PDF metadata manually", exact=True).click()
            number = page.get_by_role("spinbutton", name="Page count")
            expect(number).to_have_value("40")
            hint.scroll_into_view_if_needed()
            page.screenshot(path=out / "pdf-page-hint.png")
            page.goto(app.url)   # a new session: Streamlit's uploader keeps files across set_input_files([])
            page.get_by_role("textbox").first.fill(
                "Prove that a differentiable function with zero derivative on an interval is constant.")
            page.get_by_role("button", name="Recommend a model", exact=True).click()
            option = page.get_by_text("API option (extra cost)", exact=True)
            expect(option).to_be_visible(timeout=15000)
            option.scroll_into_view_if_needed()
            page.screenshot(path=out / "api-option.png", full_page=True)
            page.get_by_role("button", name="Recommend a model", exact=True).click()
            page.wait_for_timeout(1500)
            with database(app.history) as db:
                first = db.execute("SELECT id, entry_id FROM entry_recommendations ORDER BY rowid").fetchone()
            feedback(app.history, first["id"], first["entry_id"], "unavailable")
            page.get_by_role("link", name="Usage", exact=True).click()
            attempts = page.get_by_text("recommendation requests", exact=False)
            expect(attempts).to_be_visible(timeout=15000)
            attempts.scroll_into_view_if_needed()
            page.screenshot(path=out / "usage-outcomes.png")
            text = attempts.inner_text()
            remote = [url for url in calls if url.startswith("https:")]
            assert not remote
            return {"browser": browser.version, "page_hint": 40, "api_option_visible": True,
                    "usage_attempts_line": text, "optimizer_remote_requests": remote}
        finally:
            session.close()
            browser.close()


SANDBOX = ('(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
           '(allow network-outbound (remote ip "localhost:*"))')


def offline_checks(browser_type, work, out, executable):
    """macOS: the app process runs under sandbox-exec with all non-loopback traffic denied. Rules layer only:
    this machine cannot bound the PDF parser's memory, so the parse layer stays off (manual confirmation)."""
    import subprocess
    import urllib.request
    port, data = free_port(), work / "offline-data"
    env = {**os.environ, "ROUTER_DATA_DIR": str(data), "ROUTER_BRIDGE_PORT": str(free_port()),
           "ROUTER_HISTORY_PATH": str(data / "personal_history.sqlite"), "ROUTER_CATALOG_DIR": str(work / "catalog")}
    for name in ("ROUTER_LANG", "ROUTER_DEMO", "ROUTER_HOSTED"):
        env.pop(name, None)
    access(env["ROUTER_HISTORY_PATH"], subs=("claude-pro",), free=("chatgpt-free",))
    probe = subprocess.run(["sandbox-exec", "-p", SANDBOX, sys.executable, "-c",
                            "import socket\ntry:\n socket.create_connection(('93.184.215.14',443),timeout=3)\n print('open')\n"
                            "except OSError as e:\n print('blocked', type(e).__name__)"], capture_output=True, text=True)
    server = subprocess.Popen(["sandbox-exec", "-p", SANDBOX, sys.executable, "-m", "streamlit", "run", "app.py",
                               "--server.headless", "true", "--server.port", str(port),
                               "--browser.gatherUsageStats", "false"], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1):
                    break
            except OSError:
                import time
                time.sleep(.5)
        browser = browser_type.launch(executable_path=executable, headless=True)
        session = browser.new_context(locale="en-US", viewport={"width": 1280, "height": 1000})
        calls = []
        session.on("request", lambda request: calls.append(request.url))
        session.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda route: route.abort())
        results = {}
        cases = [("traceback", "What is this error?", ROOT / "demo/fixtures/v3_5/sample-traceback.png", None),
                 ("scan", "Find section 17 and the notice period in this synthetic scanned contract.",
                  ROOT / "demo/fixtures/v3_5/sample-scan.pdf", (40, False)),
                 ("memo", "Summarize this memo in 5 bullet points.", ROOT / "demo/fixtures/v3_5/sample-memo.pdf", (3, True))]
        for name, task, fixture, pdf in cases:
            page = session.new_page()
            page.goto(url)
            page.get_by_role("textbox").first.fill(task)
            page.locator("input[type=file]").set_input_files(fixture)
            if pdf:
                page.get_by_text("1. Confirm PDF metadata manually", exact=True).click()
                expect(page.get_by_role("spinbutton", name="Page count")).to_have_value(str(pdf[0]))
                if pdf[1]:
                    page.get_by_text("Readable text layer", exact=True).click()
            page.get_by_role("button", name="Recommend a model", exact=True).click()
            expect(page.get_by_text("Recommended", exact=True).or_(page.get_by_role("alert")).first).to_be_visible(timeout=20000)
            page.wait_for_timeout(800)
            page.screenshot(path=out / f"offline-{name}.png", full_page=True)
            with database(env["ROUTER_HISTORY_PATH"]) as db:
                row = db.execute("SELECT entry_id, attachment_types FROM entry_recommendations ORDER BY rowid DESC").fetchone()
            results[name] = dict(row) if row else None
            page.close()
        version = browser.version
        session.close()
        browser.close()
    finally:
        server.terminate()
        _, errors = server.communicate(timeout=10)
    remote = sorted({u for u in calls if not u.startswith(url)})
    for path in data.glob("*.sqlite*"):
        assert b"sample-scan" not in path.read_bytes() and b"notice period" not in path.read_bytes()
    return {"browser": version, "app_network": probe.stdout.strip(), "results": results,
            "browser_non_loopback_requests_aborted": remote,
            "app_stderr_network_errors": [line for line in errors.splitlines() if "Errno" in line or "denied" in line][:5]}


SEND_FIXTURE = """<title>Fixture</title><style>body{font:18px system-ui;margin:35px}form{max-width:650px}
textarea,[role=textbox]{display:block;min-height:60px;width:95%;border:1px solid gray}</style>
<h1>{HOST} fixture (synthetic)</h1><form id=f>{COMPOSER}<button type=button id=send>Send</button></form><p id=sent>0</p>
<script>
let sent = 0;
const field = () => document.querySelector('textarea,[role=textbox]');
function send() { if (!(field().value ?? field().innerText).trim()) return; sent++; document.querySelector('#sent').textContent = sent; }
document.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); } });
document.querySelector('#send').addEventListener('click', send);
</script>"""


def send_checks(browser_type, work, out, executable):
    """Spec 3.1: the in-page tag must not block, swallow or repeat a send. The same key and click sequence is run with
    the extension off and on; the site's own send counter must match. Recorded as video for the three sites."""
    extension = work / "send-extension"
    shutil.copytree(ROOT / "extensions/chrome", extension)
    manifest = extension / "manifest.json"
    data = json.loads(manifest.read_text())
    data["host_permissions"] += [f"https://{host}/*" for host in SITES]
    manifest.write_text(json.dumps(data))
    videos = out / "video"
    ctx = browser_type.launch_persistent_context(
        str(work / "send-profile"), executable_path=executable, headless=True, locale="en-US",
        record_video_dir=str(videos), record_video_size={"width": 900, "height": 560}, viewport={"width": 900, "height": 560},
        args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"])
    report, named = {}, {}
    try:
        worker = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker", timeout=8000)
        for host, composer in SITES.items():
            counts = {}
            for enabled in (False, True):
                worker.evaluate("([host, on]) => configureDraft(host, on)", [host, enabled])
                page = ctx.new_page()
                body = SEND_FIXTURE.replace("{HOST}", host).replace("{COMPOSER}", composer)
                page.route(f"https://{host}/**", (lambda text: lambda route: route.fulfill(body=text, content_type="text/html"))(body))
                page.goto(f"https://{host}/qa-send")
                field, panel = page.get_by_role("textbox"), page.locator("[data-optimizer-draft]")
                field.click()
                page.keyboard.type("Explain the derivative of x squared with steps.")
                if enabled:
                    expect(panel).to_be_visible(timeout=6000)
                else:
                    page.wait_for_timeout(1500)
                page.keyboard.press("Enter")                      # 1 send
                # IME: Enter that confirms a composition must not send (site rule); the tag must not change that.
                page.keyboard.type("x")
                page.evaluate("""() => { const f = document.querySelector('textarea,[role=textbox]');
                    f.dispatchEvent(new CompositionEvent('compositionstart', {bubbles:true}));
                    f.dispatchEvent(new KeyboardEvent('keydown', {key:'Enter', isComposing:true, bubbles:true}));
                    f.dispatchEvent(new CompositionEvent('compositionend', {bubbles:true, data:'x'})); }""")
                page.locator("#send").dblclick()                   # the site's own double-click behaviour
                page.wait_for_timeout(800)
                counts[enabled] = int(page.locator("#sent").inner_text())
                kept = field.input_value() if host == "chatgpt.com" else field.inner_text()
                named[page.video.path()] = f"fixture-{host}-{'tag' if enabled else 'no-extension'}.webm"
                page.close()
            report[host] = {"sends_without_extension": counts[False], "sends_with_tag": counts[True],
                            "same": counts[False] == counts[True], "draft_text_kept": bool(kept.strip())}
            assert counts[False] == counts[True], (host, counts)
        version = worker.evaluate("chrome.runtime.getManifest().version")
    finally:
        ctx.close()
    for source, name in named.items():
        Path(source).rename(videos / name)
    for leftover in videos.glob("page@*.webm"):
        leftover.unlink()   # the extension's blank start page
    names = sorted(p.name for p in videos.glob("*.webm"))
    return {"extension": version, "sites": report, "videos": names,
            "send_confirmation": "not enabled: tag is non-blocking; no reliable once-only send hook was verified"}


def probe_checks(browser_type, work, out, executable, headless=True):
    """Public pages only: no sign-in, no typing, no upload, no send. Records status, title, whether the adapter's
    composer selector matches a visible element, and file inputs. A fresh profile, not the user's own."""
    import subprocess
    sites = json.loads(subprocess.run(["node", "-e", "require('./extensions/chrome/draft_sites.js');"
                                       "process.stdout.write(JSON.stringify(globalThis.optimizerDraftSites))"],
                                      cwd=ROOT, check=True, capture_output=True, text=True).stdout)
    ctx = browser_type.launch_persistent_context(str(work / f"probe-{headless}"), executable_path=executable,
                                                 headless=headless, locale="en-US", viewport={"width": 1280, "height": 900})
    report = {}
    try:
        for host, adapter in sites.items():
            page = ctx.new_page()
            try:
                response = page.goto(f"https://{host}/", wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(6000)
                composers = page.locator(adapter["composer"])
                visible = sum(composers.nth(i).is_visible() for i in range(min(composers.count(), 5)))
                report[host] = {"status": response.status if response else None, "final_url": page.url,
                                "title": page.title()[:80], "visible_composers": visible,
                                "file_inputs": page.locator("input[type=file]").count()}
                page.screenshot(path=out / f"probe-{'headless' if headless else 'headed'}-{host}.png")
            except Exception as problem:  # recorded, not hidden
                report[host] = {"error": type(problem).__name__, "detail": str(problem)[:160]}
            finally:
                page.close()
        version = ctx.browser.version if ctx.browser else None
    finally:
        ctx.close()
    return {"browser": version, "headless": headless, "sites": report}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("app", "extension", "bridge", "billing", "usage", "followup", "offline", "send", "probe", "probe-headed"))
    parser.add_argument("--chrome")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    os.environ.update(ROUTER_EMBEDDINGS="0", PYTHON_KEYRING_BACKEND="keyring.backends.fail.Keyring")
    with tempfile.TemporaryDirectory(prefix="aopt-v35-qa-") as temp, sync_playwright() as playwright:
        run = {"app":app_checks, "extension":draft_checks, "bridge":bridge_checks, "billing":billing_checks, "usage":usage_checks, "followup":followup_checks, "offline":offline_checks, "send":send_checks, "probe":probe_checks,
               "probe-headed":lambda *a: probe_checks(*a, headless=False)}[args.mode]
        print(json.dumps(run(playwright.chromium, Path(temp), args.out, args.chrome), indent=2))


if __name__ == "__main__":
    main()

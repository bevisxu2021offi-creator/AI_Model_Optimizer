"""One-click pairing (spec 4.6, X2/X3): the extension asks, the person allows it in the web app, the token moves
in the background. Nothing is copied or pasted."""
import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer

import pytest

from src import browser_pairing as pairing_store
from src.collectors.browser_bridge import handler_for
from src.extension_id import EXTENSION_ID

ORIGIN = f"chrome-extension://{EXTENSION_ID}"


@pytest.fixture
def bridge(tmp_path):
    db = tmp_path / "bridge.sqlite"
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_for(db, EXTENSION_ID, None, product=True, app_port=8512))
    with ThreadPoolExecutor(1) as thread:
        thread.submit(server.serve_forever)
        server.db = db
        yield server
        server.shutdown()
        server.server_close()


def post(server, path, body=None, origin=ORIGIN, token=None):
    headers = {"Content-Type": "application/json", "Origin": origin}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"http://127.0.0.1:{server.server_port}{path}", method="POST",
                                     data=json.dumps(body or {}).encode(), headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as problem:
        return problem.code, None


def test_hello_finds_the_app_without_a_token(bridge):
    assert post(bridge, "/hello") == (200, {"app": "AI Optimizer", "app_port": 8512, "paired": False})


def test_other_origins_cannot_ask(bridge):
    assert post(bridge, "/hello", origin="https://example.com")[0] == 403
    assert post(bridge, "/pair-request", origin="chrome-extension://" + "b" * 32)[0] == 403


def test_request_waits_for_a_person_then_delivers_the_token_once(bridge):
    status, body = post(bridge, "/pair-request")
    assert status == 200
    request_id = body["request_id"]
    assert post(bridge, "/pair-status", {"request_id": request_id}) == (200, {"status": "pending"})
    assert [r["request_id"] for r in pairing_store.pending_requests(bridge.db)] == [request_id]
    pairing_store.decide(bridge.db, request_id, allow=True)
    status, body = post(bridge, "/pair-status", {"request_id": request_id})
    assert body["status"] == "approved" and body["token"] == pairing_store.pairing(bridge.db)[1]
    assert post(bridge, "/pair-status", {"request_id": request_id}) == (200, {"status": "delivered"})
    assert post(bridge, "/status", token=body["token"]) == (200, {"connected": True}), "no restart needed"
    assert post(bridge, "/hello")[1]["paired"] is True


def test_denied_requests_get_no_token(bridge):
    request_id = post(bridge, "/pair-request")[1]["request_id"]
    pairing_store.decide(bridge.db, request_id, allow=False)
    assert post(bridge, "/pair-status", {"request_id": request_id}) == (200, {"status": "denied"})
    assert pairing_store.pairing(bridge.db) is None


def test_repeated_asks_reuse_one_pending_request(bridge):
    first = post(bridge, "/pair-request")[1]["request_id"]
    assert post(bridge, "/pair-request")[1]["request_id"] == first
    assert len(pairing_store.pending_requests(bridge.db)) == 1


def test_requests_expire(bridge):
    request_id = post(bridge, "/pair-request")[1]["request_id"]
    later = datetime.now(timezone.utc) + timedelta(minutes=pairing_store.REQUEST_MINUTES + 1)
    assert pairing_store.pending_requests(bridge.db, now=later) == []
    with pytest.raises(ValueError):
        pairing_store.decide(bridge.db, request_id, allow=True, now=later)


def test_protected_endpoints_still_need_the_token(bridge):
    assert post(bridge, "/status")[0] == 403
    assert post(bridge, "/recommend", {"task": "hi"})[0] == 403
    assert post(bridge, "/status", token="guess")[0] == 403


def test_bridge_runs_before_pairing(tmp_path):
    """The app starts the bridge even when nothing is paired, so the extension can ask."""
    bridge = pairing_store.BrowserBridge(tmp_path / "b.sqlite")
    try:
        bridge.start(app_port=8512, port=0)
        assert bridge.server is not None
    finally:
        bridge.stop()


def _app(path, monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    monkeypatch.setattr(pairing_store.BrowserBridge, "start", lambda self, app_port=None, port=None: None)
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_web_app_asks_and_allowing_pairs_the_browser(tmp_path, monkeypatch):
    path = tmp_path / "h.sqlite"
    request_id = pairing_store.request_pairing(path, EXTENSION_ID)
    at = _app(path, monkeypatch)
    assert "允许" in [b.label for b in at.button] and "拒绝" in [b.label for b in at.button]
    next(b for b in at.button if b.label == "允许").click()
    at.run()
    assert pairing_store.pairing(path)[0] == EXTENSION_ID
    assert pairing_store.pair_status(path, request_id, EXTENSION_ID)["status"] == "approved"
    assert "允许" not in [b.label for b in at.button], "asked once"


def test_web_app_deny(tmp_path, monkeypatch):
    path = tmp_path / "h.sqlite"
    request_id = pairing_store.request_pairing(path, EXTENSION_ID)
    at = _app(path, monkeypatch)
    next(b for b in at.button if b.label == "拒绝").click()
    at.run()
    assert pairing_store.pairing(path) is None
    assert pairing_store.pair_status(path, request_id, EXTENSION_ID)["status"] == "denied"


def test_settings_needs_no_pairing_code(tmp_path, monkeypatch):
    from src.frame import FILES
    at = _app(tmp_path / "h.sqlite", monkeypatch)
    at.switch_page(FILES["Settings"])
    at.run()
    labels = [b.label for b in at.button] + [t.label for t in at.text_input]
    assert "生成配对码" not in labels and "插件 ID（Extension ID）" not in labels

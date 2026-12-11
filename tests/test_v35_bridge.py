"""Paired recommendation protocol and persistence checks using synthetic data."""
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from src.collectors.browser_bridge import handler_for
from tests.v35_fixtures import access


def test_legacy_text_and_attachment_routes_enforce_scope_without_persisting_draft(tmp_path):
    identifier, token = "b" * 32, "fixture-only-token"
    path = tmp_path / "qa.sqlite"
    access(path, free=("chatgpt-free",))
    marker = "SYNTHETIC-V35-DO-NOT-PERSIST"
    with HTTPServer(("127.0.0.1", 0), handler_for(path, identifier, token, product=True)) as bridge,             ThreadPoolExecutor(1) as pool:
        pool.submit(bridge.serve_forever)

        def post(action, body, origin=f"chrome-extension://{identifier}", credential=token):
            request = Request(f"http://127.0.0.1:{bridge.server_port}/{action}",
                              data=json.dumps(body).encode(),
                              headers={"Origin": origin, "Authorization": "Bearer " + credential,
                                       "Content-Type": "application/json"})
            try:
                with urlopen(request, timeout=4) as response:
                    return response.status, json.load(response)
            except HTTPError as error:
                return error.code, {}

        try:
            status, legacy = post("recommend", {"task": f"Write a sample note about {marker}"})
            assert status == 200 and legacy["recommendation"]["plan"] == "chatgpt-free"
            payload = {"task": f"Describe the screenshot of {marker}", "host": "chatgpt.com",
                       "attachments": [{"kind": "image", "size": 800, "width": 100, "height": 100}]}
            assert post("entry-recommend", payload, origin="https://chatgpt.com")[0] == 403
            assert post("entry-recommend", payload, credential="wrong")[0] == 403
            assert post("entry-recommend", {"task": marker * 500})[0] == 413
            assert post("entry-recommend", {**payload, "attachments": [{"kind": "image", "bytes": "FILE-CONTENT"}]})[0] == 400
            status, saved = post("entry-recommend", payload)
            assert status == 200 and saved["recommendation"]["kind"] == "free"
            assert "feedback_id" in saved
            assert marker not in json.dumps(saved)
            feedback = {"identifier": saved["feedback_id"], "entry_id": saved["recommendation"]["entry_id"],
                        "value": "used"}
            assert post("entry-feedback", {**feedback, "entry_id": "unsolicited"})[0] == 400
            assert post("entry-feedback", feedback)[0] == post("entry-feedback", feedback)[0] == 200
        finally:
            bridge.shutdown()
    assert all(marker.encode() not in f.read_bytes() and b"FILE-CONTENT" not in f.read_bytes()
               for f in tmp_path.glob("qa.sqlite*"))


def test_chrome_catalog_snapshot_tracks_active_apply_rollback_without_private_fields(tmp_path, monkeypatch):
    from src.catalog import store
    from src.catalog.extension_snapshot import active_snapshot

    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "state"))
    base = active_snapshot()
    assert base["ref"] == "bundled/2026-12-09"
    assert "gpt-6-astra" in {item["model_id"] for item in base["models"]}
    assert not any("notes" in item or "sources" in item for item in base["models"])
    json.dumps(base, allow_nan=False)
    store.rollback()
    legacy = active_snapshot()
    assert legacy["ref"] == "legacy" and len(legacy["models"]) < len(base["models"])
    store.apply("bundled/2026-12-09")
    assert active_snapshot() == base

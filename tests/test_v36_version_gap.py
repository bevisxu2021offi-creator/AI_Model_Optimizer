"""O8: when the paired extension is not the version this app ships, both sides say so and give the command."""
import json
from pathlib import Path

from src import browser_pairing as pairing_store
from tests.test_v33_pairing import _app, bridge, post  # noqa: F401  (bridge is a fixture)

ROOT = Path(__file__).resolve().parents[1]


def paired(server):
    request_id = post(server, "/pair-request")[1]["request_id"]
    pairing_store.decide(server.db, request_id, allow=True)
    return pairing_store.pairing(server.db)[1]


def test_the_bridge_records_the_extension_version_and_answers_with_the_shipped_one(bridge):  # noqa: F811
    token = paired(bridge)
    shipped = json.loads((ROOT / "extensions/chrome/release.json").read_text(encoding="utf-8"))["version"]
    status, body = post(bridge, "/entry-settings", {"version": shipped}, token=token)
    assert status == 200 and body["extension_version"] == shipped
    assert pairing_store.version_gap(bridge.db) is None
    post(bridge, "/entry-settings", {"version": "0.1.0"}, token=token)
    assert pairing_store.version_gap(bridge.db) == {"extension": "0.1.0", "app": shipped}
    post(bridge, "/entry-settings", {"version": "<script>"}, token=token)  # not a version: ignored
    assert pairing_store.version_gap(bridge.db)["extension"] == "0.1.0"


def test_the_app_shows_the_gap_and_the_command(tmp_path, monkeypatch):
    path = tmp_path / "h.sqlite"
    at = _app(path, monkeypatch)
    assert not at.warning, "no gap before the extension reports a version"
    pairing_store.note_extension(path, "0.1.0")
    at.run()
    assert any("0.1.0" in warning.value for warning in at.warning)
    assert any(code.value == "python run.py update" for code in at.code)

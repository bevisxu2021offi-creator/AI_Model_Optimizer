"""Spec 7.3: OpenAI and Anthropic organization usage with admin keys kept only in the system keychain."""
import json
import logging
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import pytest

from src.collectors import api_usage
from src.collectors.base import database, store

SECRET = "sk-ant-admin01-very-secret-value"
NOW = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)


@pytest.fixture
def keychain(monkeypatch):
    """An in-memory stand-in for the keyring backend."""
    stored = {}
    monkeypatch.setattr(api_usage.keyring, "set_password", lambda s, u, p: stored.__setitem__((s, u), p))
    monkeypatch.setattr(api_usage.keyring, "get_password", lambda s, u: stored.get((s, u)))
    monkeypatch.setattr(api_usage.keyring, "delete_password", lambda s, u: stored.pop((s, u)))
    return stored


def test_keys_live_only_in_the_keychain(tmp_path, keychain, caplog):
    caplog.set_level(logging.DEBUG)
    api_usage.save_key("anthropic", SECRET)
    assert keychain == {(api_usage.SERVICE, "anthropic-admin"): SECRET}
    assert api_usage.has_key("anthropic") and not api_usage.has_key("openai")
    api_usage.delete_key("anthropic")
    assert not api_usage.has_key("anthropic")
    with pytest.raises(ValueError):
        api_usage.save_key("anthropic", "   ")
    assert SECRET not in caplog.text


ANTHROPIC_USAGE = {"data": [{"starting_at": "2026-12-07T00:00:00Z", "ending_at": "2026-12-08T00:00:00Z",
                             "group": {"model": "claude-sonnet-5-5"},
                             "usage": {"uncached_input_tokens": 1000, "cache_read_input_tokens": 200,
                                       "cache_creation": {"ephemeral_1h_input_tokens": 0, "ephemeral_5m_input_tokens": 50},
                                       "output_tokens": 300, "total_tokens": 1550, "requests": 4}}],
                   "has_more": False, "next_page": None}
ANTHROPIC_COST = {"data": [{"starting_at": "2026-12-07T00:00:00Z", "ending_at": "2026-12-08T00:00:00Z",
                            "group": {"model": "claude-sonnet-5-5"},
                            "cost": {"amount": "123.450000", "list_amount": "123.450000", "currency": "USD"}}],
                  "has_more": False, "next_page": None}
OPENAI_PAGES = [
    {"object": "page", "data": [{"object": "bucket", "start_time": 1796601600, "end_time": 1796688000, "results": [
        {"object": "organization.usage.completions.result", "input_tokens": 500, "output_tokens": 100,
         "input_cached_tokens": 50, "num_model_requests": 2, "model": "gpt-5.4-mini-2026-03-17"}]}],
     "has_more": True, "next_page": "page-2"},
    {"object": "page", "data": [{"object": "bucket", "start_time": 1796688000, "end_time": 1796774400, "results": []}],
     "has_more": False, "next_page": None},
]


def fake_get(calls):
    def get(url, headers, params):
        calls.append((url, headers, params))
        if "analytics/usage" in url:
            return ANTHROPIC_USAGE
        if "analytics/cost" in url:
            return ANTHROPIC_COST
        return OPENAI_PAGES[1 if params.get("page") else 0]
    return get


def test_anthropic_rows_merge_tokens_and_billed_cost(tmp_path, keychain):
    api_usage.save_key("anthropic", SECRET)
    calls = []
    added = api_usage.sync(tmp_path / "a.sqlite", "anthropic", days=7, now=NOW, get=fake_get(calls))
    assert added == 1
    url, headers, params = calls[0]
    assert headers["x-api-key"] == SECRET and headers["anthropic-beta"] == api_usage.ANTHROPIC_BETA
    assert params["group_by[]"] == "model" and params["time_bucket_width"] == "1d"
    with closing(sqlite3.connect(tmp_path / "a.sqlite")) as db:
        row = db.execute("SELECT source, model_id, input_tokens, cached_input_tokens, cache_creation_tokens, "
                         "output_tokens, total_tokens, actual_cost, token_measurement, cost_measurement "
                         "FROM usage_events").fetchone()
    assert row == ("Anthropic API", "claude-sonnet-5-5", 1000, 200, 50, 300, 1550, pytest.approx(1.2345),
                   "measured", "billed")
    # Idempotent: the same day and model is one record.
    api_usage.sync(tmp_path / "a.sqlite", "anthropic", days=7, now=NOW, get=fake_get([]))
    with closing(sqlite3.connect(tmp_path / "a.sqlite")) as db:
        assert db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0] == 1


def test_openai_follows_pages_and_records_measured_tokens(tmp_path, keychain):
    api_usage.save_key("openai", "sk-admin-openai")
    calls = []
    assert api_usage.sync(tmp_path / "o.sqlite", "openai", days=7, now=NOW, get=fake_get(calls)) == 1
    assert [c[2].get("page") for c in calls] == [None, "page-2"]
    assert calls[0][1]["Authorization"] == "Bearer sk-admin-openai"
    assert calls[0][2]["group_by"] == "model" and calls[0][2]["bucket_width"] == "1d"
    with closing(sqlite3.connect(tmp_path / "o.sqlite")) as db:
        row = db.execute("SELECT model_id, input_tokens, output_tokens, cached_input_tokens, total_tokens, "
                         "actual_cost, token_measurement FROM usage_events").fetchone()
    assert row == ("gpt-5.4-mini-2026-03-17", 500, 100, 50, 600, None, "measured")


def test_sync_without_a_key_says_so(tmp_path, keychain):
    with pytest.raises(api_usage.MissingKey):
        api_usage.sync(tmp_path / "none.sqlite", "openai", now=NOW, get=fake_get([]))


def test_errors_never_contain_the_key(tmp_path, keychain):
    api_usage.save_key("anthropic", SECRET)

    def failing(url, headers, params):
        raise api_usage.ApiError(f"HTTP 401 for {url}")
    with pytest.raises(api_usage.ApiError) as error:
        api_usage.sync(tmp_path / "e.sqlite", "anthropic", now=NOW, get=failing)
    assert SECRET not in str(error.value)


def test_api_rows_win_over_local_estimates_for_the_same_day_and_model(tmp_path):
    """Reconciliation: a Claude Code day already billed through the API is not counted twice."""
    import pandas as pd
    from src.state import load_registry
    from src.usage_summary import spend
    registry = load_registry()
    model = "claude-sonnet-5-5" if "claude-sonnet-5-5" in registry.index else registry.index[0]
    with database(tmp_path / "r.sqlite") as db:
        store(db, "Claude Code", [dict(source_event_id="local", timestamp="2026-12-07T10:00:00Z", model_id=model,
                                       input_tokens=1000, output_tokens=1000, total_tokens=2000,
                                       token_measurement="measured")])
        store(db, "Anthropic API", [dict(source_event_id="api", timestamp="2026-12-07T00:00:00Z", model_id=model,
                                         total_tokens=2000, actual_cost=0.5, token_measurement="measured",
                                         cost_measurement="billed")])
        data = pd.read_sql_query("SELECT * FROM usage_events", db)
    total = spend(data, registry)
    assert total["actual"] == pytest.approx(0.5) and total["estimated"] == 0
    assert total["reconciled"] == 1


def test_settings_api_section_saves_and_never_shows_the_key(tmp_path, monkeypatch, keychain):
    from tests.test_v33_settings import settings
    at = settings(tmp_path / "s.sqlite", monkeypatch)
    at.text_input(key="api-key-anthropic").set_value(SECRET).run()
    next(b for b in at.button if b.key == "api-save-anthropic").click().run()
    assert keychain[(api_usage.SERVICE, "anthropic-admin")] == SECRET
    shown = json.dumps([str(e.proto) for e in at.main], ensure_ascii=False)
    assert SECRET not in shown
    assert "已保存在系统钥匙串" in " ".join(c.value for c in at.caption)

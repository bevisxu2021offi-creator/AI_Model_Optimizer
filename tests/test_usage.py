import json
import sqlite3
from pathlib import Path

import pandas as pd
import pytest

from src.collectors import claude_code, codex
from src.collectors.base import database, store, sync_source
from src.collectors.history_import import records
from src.personalization import rating_evidence


def line(value):
    return (json.dumps(value) + "\n").encode()


def claude_message(identifier, count):
    return line({"type": "assistant", "sessionId": "sample", "timestamp": "2026-12-07T08:00:00Z",
                 "message": {"id": identifier, "usage": {"input_tokens": 2, "output_tokens": count,
                             "cache_read_input_tokens": 8, "cache_creation_input_tokens": 1,
                             "cache_creation_tokens": 1}}})


def test_incremental_sync_preserves_legacy_and_updates_metadata(tmp_path):
    db_path = tmp_path / "legacy.sqlite"
    with sqlite3.connect(db_path) as legacy:
        legacy.execute("CREATE TABLE history (score REAL)")
        legacy.execute("INSERT INTO history VALUES (0.8)")
    log = tmp_path / "sample.jsonl"
    log.write_bytes(claude_message("a", 3) + b'{"incomplete":')
    with database(db_path) as db:
        assert sync_source(db, "Claude Code", claude_code.records) == 0
        db.execute("INSERT INTO data_sources(source,path,enabled) VALUES(?,?,1)", ("Claude Code", str(log)))
        assert sync_source(db, "Claude Code", claude_code.records) == 1
        assert sync_source(db, "Claude Code", claude_code.records) == 0
        db.execute("UPDATE data_sources SET enabled=0")
        log.write_bytes(claude_message("a", 7) + claude_message("b", 1))
        assert sync_source(db, "Claude Code", claude_code.records) == 0
        db.execute("UPDATE data_sources SET enabled=1")
    with database(db_path) as db:
        assert sync_source(db, "Claude Code", claude_code.records) == 2
        items = db.execute("SELECT * FROM usage_events ORDER BY source_event_id").fetchall()
        assert [row["total_tokens"] for row in items] == [18, 12]
        assert items[0]["model_id"] is None and items[0]["actual_cost"] is None
        assert db.execute("SELECT score FROM history").fetchone()[0] == .8
        db.execute("DELETE FROM usage_events")
    with database(db_path) as db:
        assert sync_source(db, "Claude Code", claude_code.records) == 0
        assert db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0] == 0


def test_codex_components_are_not_added_twice():
    usage = dict(input_tokens=100, cached_input_tokens=50, output_tokens=20,
                 reasoning_output_tokens=10, total_tokens=120)
    token = {"type": "event_msg", "payload": {"type": "token_count",
             "info": {"last_token_usage": usage, "total_token_usage": usage}}}
    payload = line({"type": "turn_context", "payload": {"model": "sample-model", "effort": "high"}})
    result, = codex.records(payload + line(token) + line(token), Path("fixture.jsonl"))
    assert (result["model_id"], result["reasoning_mode"]) == ("sample-model", "high")
    assert (result["total_tokens"], result["cached_input_tokens"], result["reasoning_tokens"]) == (120, 50, 10)


def test_usage_import_dedup_and_validation(tmp_path):
    payload = b"timestamp,model_id,total_tokens\n2026-12-07T08:00:00Z,m,42\n"
    rows = list(records(payload, "csv"))
    with database(tmp_path / "test.sqlite") as db:
        assert store(db, "Metadata import", rows) == 1
        assert store(db, "Metadata import", rows) == 0
        assert db.execute("SELECT actual_cost FROM usage_events").fetchone()[0] is None
    with pytest.raises(ValueError, match="labeled|Mark quality"):
        list(records(b'[{"timestamp":"2026-12-07T08:00:00Z","quality_score":0.7}]', "json"))


def test_feedback_prefers_recent_exact_category_and_model():
    rows = pd.DataFrame([
        ["2026-10-01T00:00:00Z", "code", "m-1", .1, 999],
        ["2026-12-01T00:00:00Z", "code", "m-1", .9, 2],
        ["2026-12-01T00:00:00Z", "math", "m-1", .2, 2],
        ["2026-12-01T00:00:00Z", "code", "m-2", .3, 2],
        ["2026-12-09T00:00:00Z", "code", "m-1", 0, 2],
        ["2026-12-02T00:00:00Z", "code", "m-1", None, 999],
    ], columns=["timestamp", "task_category", "model_used", "quality_score", "total_tokens"])
    result = rating_evidence(rows, 10, now=pd.Timestamp("2026-12-07", tz="UTC"))
    score = result.loc[("code", "m-1")]
    assert score["count"] == 2
    assert score["total"] / score["weight"] > .85
    assert len(result) == 3


def test_api_estimate_counts_cache_and_reasoning_once():
    from src.usage_cost import estimated_text_cost

    usage = dict(token_measurement="measured", input_tokens=100, output_tokens=40,
                 cached_input_tokens=60, reasoning_tokens=20)
    rate = dict(input_usd_per_million=1, cached_input_usd_per_million=.1,
                output_usd_per_million=5)
    assert estimated_text_cost(usage, rate) == pytest.approx(246 / 1_000_000)
    assert estimated_text_cost(dict(usage, cached_input_tokens=None), rate) is None

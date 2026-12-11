import json
import sqlite3
from datetime import date

import pandas as pd
import pytest

from src.collectors.base import database, store, sync_source
from src.collectors.gemini_cli import records
from src.decision_constraints import eligible_history, latency_estimate, quotas, similar_tasks
from src.privacy import delete_usage, recover
from src.token_learning import learn_output


def test_gemini_incremental_tokens_and_derived_features(tmp_path):
    log = tmp_path / "session-fixture.jsonl"
    log.write_text('{"sessionId":"sample"}\n{"type":"user","content":[{"text":"debug Python example"}]}\n', encoding="utf-8")
    with database(tmp_path / "test.sqlite") as db:
        db.execute("INSERT INTO data_sources(source,path,enabled) VALUES(?,?,1)", ("Gemini CLI", str(log)))
        db.execute("INSERT INTO source_options VALUES(?,1)", ("Gemini CLI",))
        assert sync_source(db, "Gemini CLI", records) == 0
        with log.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(dict(type="gemini", id="message", model="sample",
                                        tokens=dict(input=100, output=20, cached=60, thoughts=15, total=135))) + "\n")
        assert sync_source(db, "Gemini CLI", records) == 1
        assert sync_source(db, "Gemini CLI", records) == 0
        row = db.execute("SELECT * FROM usage_events").fetchone()
        assert (row["source_event_id"], row["task_category"], row["total_tokens"]) == ("sample:message", "code", 135)
        assert row["cached_input_tokens"] == 60 and row["reasoning_tokens"] == 15
        assert "debug Python" not in db.execute("SELECT derived FROM usage_features").fetchone()[0]


def test_utc_scoped_delete_tombstone_and_read_only_recovery(tmp_path):
    events = [{"source_event_id":"outside","timestamp":"2026-12-08T00:00:00Z"},
              {"source_event_id":"inside","timestamp":"2026-12-08T00:00:00+02:00"}]
    path = tmp_path / "test.sqlite"
    with database(path) as db:
        assert store(db, "Fixture", events) == 2
        assert delete_usage(db, "Fixture", start=date(2026,12,7), end=date(2026,12,7)) == 1
        assert store(db, "Fixture", events) == 0
    output = tmp_path / "recovered.sqlite"
    recover(path, output)
    with sqlite3.connect(output) as db:
        assert db.execute("SELECT source_event_id FROM usage_events").fetchone()[0] == "outside"
    with pytest.raises(ValueError):
        recover(path, output)


def test_duration_filter_and_similar_metadata():
    source = pd.DataFrame(dict(task_category=["code"]*7, environment=["API"]*6+["CLI"],
                               reasoning_mode=["high"]*5+["low","high"], duration=[1,2,3,4,5,99,99]))
    assert latency_estimate(eligible_history(source,"code","API","high")) == pytest.approx(4.6)
    assert latency_estimate(eligible_history(source,"code","API","low")) is None
    assert quotas({"m":3,"n":1},{"m":0}) == {"m":0,"n":1}
    rows = pd.DataFrame(dict(category=["code","code","math"], prompt_length=[100,55,50], created_at=[3,2,1]))
    assert similar_tasks(50, "code", rows).index.tolist() == [1,0]


def test_output_regression_beats_median_on_synthetic_chronological_history():
    rows = pd.DataFrame({"task_id":range(50), "prompt_length":range(120, 620, 10),
                         "output_tokens":[100 + i*10 for i in range(50)],
                         "timestamp":pd.date_range("2026-01-01", periods=50, tz="UTC")})
    value, train, val, error, median_error = learn_output(rows, 510)
    assert 300 < value < 550 and (train,val)==(40,10)
    assert error < median_error
    assert learn_output(rows.head(20), 100) is None


def test_public_quality_requires_exact_config_and_rejects_changed_snapshot(tmp_path):
    from src.public_evidence import current_rows, save

    catalog = pd.DataFrame({"version":["v1"],"environment":["API"]},index=["model"])
    with database(tmp_path / "public.sqlite") as db:
        save(db,catalog,model="model",version="v1",environment="API",category="code",
             url="https://example.test/evaluation",successes=85,samples=100)
        row = current_rows(db,catalog)["code","model"]
        assert 0.75 < row["lower_score"] < 0.85
        catalog.loc["model","version"]="v2"
        assert current_rows(db,catalog) == {}
        with pytest.raises(ValueError):
            save(db,catalog,model="model",version="v1",environment="API",category="code",
                 url="https://example.test/evaluation",successes=85,samples=100)

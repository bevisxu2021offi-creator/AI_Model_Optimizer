"""Spec 5 real feedback: availability, time and actions, comparable cost, redo rate. Local and derived only."""
from datetime import datetime, timedelta, timezone

from src.collectors.base import database, store
from src.entry_feedback import (attempt, cost_comparison, feedback, link_usage, outcome_summary, record, schema)

PICK = {"entry_id": "api:gpt-6.2-sol", "kind": "api", "cost": .01, "cost_upper": .05}


def _result(pick=PICK, category="code", needs=()):
    return {"recommendation": pick, "category": category, "attachment_needs": list(needs), "reason_code": None}


def test_attempts_store_only_derived_fields(tmp_path):
    path = tmp_path / "d.sqlite"
    attempt(path, _result(), elapsed_ms=180.4, actions=2)
    attempt(path, {**_result(pick=None), "reason_code": "api_budget"}, elapsed_ms=90., actions=1)
    with database(path) as db:
        schema(db)
        columns = [row[1] for row in db.execute("PRAGMA table_info(entry_attempts)")]
        rows = db.execute("SELECT * FROM entry_attempts").fetchall()
    assert set(columns) == {"id", "created_at", "category", "attachment_types", "available", "reason_code",
                            "elapsed_ms", "actions"}
    assert [(r["available"], r["reason_code"], r["actions"]) for r in rows] == [(1, None, 2), (0, "api_budget", 1)]
    stats = outcome_summary(path)
    assert stats["attempts"] == 2 and stats["executable"] == 1
    assert stats["median_ms"] == 135.2 and stats["median_actions"] == 1.5


def test_availability_and_redo_rates_need_enough_samples(tmp_path):
    path = tmp_path / "d.sqlite"
    ids = [record(path, _result()) for _ in range(20)]
    for identifier in ids[:15]:
        feedback(path, identifier, PICK["entry_id"], "used")
    for identifier in ids[15:18]:
        feedback(path, identifier, PICK["entry_id"], "unavailable")
    for identifier in ids[:4]:
        feedback(path, identifier, PICK["entry_id"], "redone")
    stats = outcome_summary(path)
    assert stats["used"] == 15 and stats["unavailable"] == 3 and stats["redone"] == 4 and stats["total"] == 20
    assert stats["availability"] is None, "18 answers are fewer than 20"
    assert stats["redo_rate"] == 4 / 20
    feedback(path, ids[18], PICK["entry_id"], "used")
    feedback(path, ids[19], PICK["entry_id"], "used")
    assert outcome_summary(path)["availability"] == 17 / 20


def test_cost_comparison_uses_only_linked_events_and_keeps_kinds_apart(tmp_path):
    path = tmp_path / "d.sqlite"
    identifier = record(path, _result())
    later = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
    with database(path) as db:
        store(db, "OpenAI API", [dict(source_event_id="e1", session_id="s1", timestamp=later, model_id="gpt-6.2-sol",
                                       environment="API", actual_cost=.03, cost_measurement="billed",
                                       token_measurement="measured")])
        store(db, "OpenAI API", [dict(source_event_id="e2", session_id="s1", timestamp=later, model_id="gpt-6.2-sol",
                                       environment="API", actual_cost=9., cost_measurement="billed",
                                       token_measurement="measured")])
        event = db.execute("SELECT event_id FROM usage_events WHERE source_event_id='e1'").fetchone()[0]
    link_usage(path, identifier, event)
    groups = cost_comparison(path)
    assert groups == [{"category": "code", "attachments": "", "entry_id": "api:gpt-6.2-sol", "kind": "api",
                       "measurement": "billed", "n": 1, "within_estimate": 1, "median_actual": .03,
                       "estimate_low": .01, "estimate_high": .05}]


def test_pages_log_attempts_and_show_them_without_task_text(tmp_path, monkeypatch):
    from tests.test_v33_recommend_ui import new_session, recommend
    from tests.test_v33_usage import _app
    from tests.v35_fixtures import access

    path = tmp_path / "history.sqlite"
    access(path, free=("chatgpt-free",))
    marker = "ORCHID-QA-2357 write an email to my professor"
    at = recommend(new_session(path, monkeypatch), marker)
    recommend(at, marker)
    with database(path) as db:
        rows = db.execute("SELECT actions, available FROM entry_attempts ORDER BY rowid").fetchall()
    assert [tuple(r) for r in rows] == [(1, 1), (2, 1)]
    assert all(b"ORCHID-QA-2357" not in f.read_bytes() for f in tmp_path.glob("history.sqlite*"))
    usage = _app(path, monkeypatch)
    text = " ".join(c.value for c in usage.caption)
    assert "请求推荐 2 次，其中 2 次给出了能直接用的推荐" in text and "中位操作次数 1.5" in text

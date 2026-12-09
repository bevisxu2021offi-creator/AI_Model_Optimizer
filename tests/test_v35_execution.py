from datetime import datetime, timezone

import pytest

from src import entry_feedback
from src.collectors.base import database, store


def test_execution_requires_an_explicit_event_id_and_the_right_entry(tmp_path):
    path = tmp_path / "usage.sqlite"
    result = {"recommendation": {"entry_id": "api:gpt-5.4", "kind": "api", "cost": .01, "cost_upper": .03},
              "category": "code", "attachment_needs": []}
    key = entry_feedback.record(path, result)
    with database(path) as db:
        events = [{"source_event_id": model, "model_id": model,
                   "timestamp": datetime.now(timezone.utc).isoformat(),
                   "session_id": "explicit-fixture-turn", "actual_cost": .025, "cost_measurement": "billed", "environment": "OpenAI API"}
                  for model in ("gpt-5.4", "gpt-5.5")]
        store(db, "OpenAI API", events)
        ids = {row["model_id"]: row["event_id"] for row in db.execute("SELECT event_id,model_id FROM usage_events")}
    with pytest.raises(ValueError):
        entry_feedback.link_usage(path, key, ids["gpt-5.5"])
    assert not entry_feedback.summary(path)["matched"]
    entry_feedback.link_usage(path, key, ids["gpt-5.4"])
    entry_feedback.link_usage(path, key, ids["gpt-5.4"])
    assert entry_feedback.summary(path)["matched"] == 1
    other = entry_feedback.record(path, result)
    with pytest.raises(ValueError):
        entry_feedback.link_usage(path, other, ids["gpt-5.4"])
    with database(path) as db:
        db.execute("DELETE FROM usage_events WHERE event_id=?", (ids["gpt-5.4"],))
    assert not entry_feedback.summary(path)["matched"]

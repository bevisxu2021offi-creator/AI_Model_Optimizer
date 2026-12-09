"""Spec 6.3: a monthly budget paced by a dual price λ, and subscription message quotas as capacity limits."""
from datetime import datetime, timedelta, timezone

import pytest

from src.collectors.base import database, store
from src.plan import save_plan

NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
TASK = "Write a Python function that sums sales by month."


def test_dual_price_stays_zero_on_pace_and_rises_when_overspending():
    from src.pacing import dual_price
    target = 100 / 31
    assert dual_price([target] * 10, 100, 31) == 0
    assert dual_price([0.5 * target] * 10, 100, 31) == 0
    rising = [dual_price([3 * target] * days, 100, 31) for days in (1, 2, 5)]
    assert 0 < rising[0] < rising[1] < rising[2]
    # Under-spending afterwards brings it back down, never below zero.
    assert dual_price([3 * target] * 2 + [0] * 20, 100, 31) == 0


def _spend(db_path, dollars_per_day, days, model="x"):
    with database(db_path) as db:
        store(db, "API", [dict(source_event_id=f"s{day}-{i}", timestamp=(NOW - timedelta(days=day)).isoformat(),
                               model_id=model, actual_cost=dollars_per_day / 4, token_measurement="measured")
                          for day in range(days) for i in range(4)])


def test_month_lambda_reads_this_months_spend(tmp_path):
    from src.pacing import month_lambda
    db_path = tmp_path / "pace.sqlite"
    assert month_lambda(db_path, NOW) is None  # no monthly budget set
    save_plan(db_path, monthly_budget=31.0)
    calm = month_lambda(db_path, NOW)
    assert calm["lambda"] == 0 and calm["spent"] == 0
    _spend(db_path, 5.0, 9)  # $5 a day against $1 a day
    busy = month_lambda(db_path, NOW)
    assert busy["lambda"] > 0 and busy["spent"] == pytest.approx(45)
    assert busy["per_task"] == pytest.approx(31 / (36 / (9.5 / 31)), rel=0.01)


def test_overspending_month_makes_the_balanced_pick_cheaper(tmp_path, monkeypatch):
    from src import pacing, quick_recommend
    db_path = tmp_path / "rec.sqlite"
    free = quick_recommend.recommendation(db_path, TASK, floor=0.0)
    assert free["pacing"] is None
    save_plan(db_path, monthly_budget=1.0)
    monkeypatch.setattr(pacing, "month_lambda", lambda path, now=None: {
        "lambda": 50.0, "per_task": 0.001, "spent": 5.0, "budget": 1.0, "target": 0.3})
    paced = quick_recommend.recommendation(db_path, TASK, floor=0.0)
    assert paced["pacing"]["lambda"] == 50.0
    assert paced["recommendation"]["cost"] <= free["recommendation"]["cost"]
    assert paced["recommendation"]["model"] != free["recommendation"]["model"]
    # Explicit priorities keep their meaning.
    best = quick_recommend.recommendation(db_path, TASK, priority="Best Quality")
    assert best["recommendation"]["model"] == quick_recommend.recommendation(
        tmp_path / "other.sqlite", TASK, priority="Best Quality")["recommendation"]["model"]


def test_used_up_quota_moves_the_pick_to_another_model(tmp_path):
    from src.quick_recommend import recommendation
    from src.state import load_registry
    db_path = tmp_path / "quota.sqlite"
    first = recommendation(db_path, TASK)["recommendation"]
    name = load_registry().loc[first["model"], "display_name"]
    save_plan(db_path, plan="subscription", quotas={"rows": [{"model": name, "messages": 2, "hours": 5}]})
    now = datetime.now(timezone.utc)
    with database(db_path) as db:
        store(db, "Browser ChatGPT", [dict(source_event_id=f"q{i}", timestamp=(now - timedelta(hours=i + 1)).isoformat(),
                                           model_id=first["model"], token_measurement="estimated") for i in range(2)])
    again = recommendation(db_path, TASK)
    assert again["recommendation"]["model"] != first["model"]
    assert again["quota_blocked"] == [{"model": first["model"], "label": first["label"], "used": 2, "limit": 2,
                                       "hours": 5}]


def test_quota_counts_only_the_window_and_matches_loose_model_names(tmp_path):
    from src.pacing import quota_use
    from src.state import load_registry
    registry = load_registry()
    model = registry.index[0]
    db_path = tmp_path / "window.sqlite"
    now = datetime.now(timezone.utc)
    loose = model.upper().replace("-", " ")
    with database(db_path) as db:
        store(db, "Browser Claude", [dict(source_event_id="in", timestamp=(now - timedelta(hours=1)).isoformat(),
                                          model_id=loose),
                                     dict(source_event_id="out", timestamp=(now - timedelta(hours=9)).isoformat(),
                                          model_id=model)])
    rows = [{"model": registry.loc[model, "display_name"], "messages": 1, "hours": 5}]
    assert quota_use(db_path, rows, registry, now) == {model: {"used": 1, "limit": 1, "hours": 5}}

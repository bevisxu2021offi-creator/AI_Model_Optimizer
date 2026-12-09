"""V3.3 stage 3: the main pick is always a model from today's catalog (spec 4.2, 6.1 last item)."""
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from src.state import load_registry

W1_TASK = "帮我把这段英文邮件改得更礼貌，并翻译成中文"


@pytest.fixture
def registry():
    return load_registry()


def recommend(tmp_path, task=W1_TASK, **options):
    from src.quick_recommend import recommendation
    options.setdefault("prior_source", "price")  # the v3.3 behaviour these tests pin down; v3.4: test_v34_prior.py
    return recommendation(tmp_path / "fresh.sqlite", task, **options)


def rate(path, category, model, score, count):
    from src.collectors.base import database
    with database(path) as db:
        for _ in range(count):
            db.execute("""INSERT INTO history(task_id,timestamp,task_category,task_difficulty,model_recommended,
                          model_used,quality_score) VALUES(?,?,?,?,?,?,?)""",
                       (str(uuid4()), datetime.now(timezone.utc).isoformat(), category, "standard", model, model, score))


def test_first_recommendation_is_a_current_catalog_model(tmp_path, registry):
    result = recommend(tmp_path)
    pick = result["recommendation"]
    assert pick["model"] in registry.index
    assert pick["historical"] is False
    assert pick["destination"].startswith("https://") and pick["site"]
    assert pick["confidence"] == "low", "no ratings and no public results: confidence must say so"
    assert pick["confidence_reason"] == "embeddings_off"  # tests run with embeddings off; the task is Chinese
    assert all(alt["model"] in registry.index for alt in result["alternatives"])


@pytest.mark.parametrize("priority", ["Balanced", "Best Quality", "Lowest Cost"])
def test_every_priority_recommends_from_the_catalog(tmp_path, registry, priority):
    pick = recommend(tmp_path, "Write an email to my professor asking for an extension", priority=priority)["recommendation"]
    assert pick["model"] in registry.index


def test_priorities_order_by_price_position_when_nothing_is_rated(tmp_path, registry):
    task = "Write an email to my professor asking for an extension"
    cheap = recommend(tmp_path, task, priority="Lowest Cost")["recommendation"]
    best = recommend(tmp_path, task, priority="Best Quality", budget=1.0)["recommendation"]
    within = [r for r in recommend(tmp_path, task, priority="Lowest Cost")["alternatives"] if not r["below_floor"]]
    assert cheap["cost"] == min(row["cost"] for row in [cheap, *within])
    assert best["quality"] >= cheap["quality"] and best["cost"] > cheap["cost"]


def test_prior_rises_with_price_inside_a_task_type():
    from src.catalog_estimates import price_prior
    low, _ = price_prior("math", 0.0001, [0.0001, 0.001, 0.01])
    high, width = price_prior("math", 0.01, [0.0001, 0.001, 0.01])
    assert high > low and 0 < width < 0.25


def test_personal_ratings_move_the_estimate_and_raise_confidence(tmp_path, registry):
    path = tmp_path / "fresh.sqlite"
    task = "Write an email to my professor asking for an extension"
    from src.quick_recommend import recommendation
    before = recommendation(path, task)
    model = before["alternatives"][-1]["model"]
    rate(path, before["category"], model, 1.0, 30)
    after = recommendation(path, task)
    assert after["recommendation"]["model"] == model
    assert after["recommendation"]["confidence"] in {"high", "medium"}
    assert after["recommendation"]["ratings"] == 30


def test_confidence_levels_come_from_interval_width():
    from src.catalog_estimates import confidence
    assert confidence(0.05) == "high"
    assert confidence(0.15) == "medium"
    assert confidence(0.30) == "low"


def test_tight_budget_still_recommends_and_says_why(tmp_path):
    result = recommend(tmp_path, "Write an email to my professor", budget=0.0)
    assert result["recommendation"] is not None
    assert result["relaxed"] == "budget"


def test_required_tools_limit_the_choice(tmp_path, registry):
    pick = recommend(tmp_path, "Edit the file main.py in my repository to rename the function")["recommendation"]
    tools = set(str(registry.loc[pick["model"], "tools"]).split("|"))
    assert "file editing" in tools


def test_alternatives_carry_relative_differences(tmp_path):
    result = recommend(tmp_path, "Write an email to my professor")
    for alt in result["alternatives"]:
        assert alt["cost_ratio"] > 0
        assert alt["quality_change"] in {"better", "similar", "worse", "unknown"}


def test_result_explains_the_prior_without_historical_wording(tmp_path):
    result = recommend(tmp_path)
    why = result["why"]
    assert why["catalog_size"] >= 2 and why["reference_models"] == 11
    assert 0 < why["price_correlation"] <= 1


def test_alternatives_still_show_when_only_one_model_meets_the_floor(tmp_path):
    task = "Write a Python function that sums sales by month."
    result = recommend(tmp_path, task)
    assert result["alternatives"], "the card always offers something to compare with"
    pool_models = {r["model"] for r in result["alternatives"] if not r["below_floor"]}
    assert any(r["below_floor"] for r in result["alternatives"]) or pool_models
    outside = next(r for r in result["alternatives"] if r["below_floor"])
    assert outside["quality"] < 0.55
    chosen = recommend(tmp_path, task, choose=outside["model"])
    assert chosen["recommendation"]["model"] == outside["model"]

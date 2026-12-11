"""V3.4 stage 4: how much model a task needs enters the ranking (spec 4, script A additions)."""
import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from src.catalog import store
from src.classifier import classify
from src.quick_recommend import recommendation
from src.ranking import DEMAND_FLOOR, DEMAND_WEIGHT, order as _rank
from src.task_analyzer import demand

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/v3_4"
TIERS = pd.read_csv(EXP / "model_tiers.csv").set_index("model_id").tier

# The bundled catalog on the day it was checked: prices and shutdown dates must not depend on when tests run.
REGISTRY = store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 12, 9))
HARD = ["帮我调试一个 Python 多线程死锁问题", "证明闭区间上连续函数一致连续"]
EASY = "帮我把这段英文邮件改得更礼貌"


def _tier(model):
    from src.benchmarks.prior import catalog_key
    return TIERS.get(catalog_key(model) or model)


@pytest.mark.parametrize("task, expected", [
    ("帮我调试一个 Python 多线程死锁问题", "high"),
    ("证明闭区间上连续函数一致连续", "high"),
    ("Implement a lock-free concurrent queue in Rust", "high"),
    ("Design a distributed consensus protocol for five nodes", "high"),
    ("帮我把这段英文邮件改得更礼貌", "low"),
    ("Translate this sentence into Chinese: The meeting is moved.", "low"),
    ("What is the capital of Australia?", "low"),
    ("Write a haiku about autumn rain.", "low"),
    ("把下面这段中文产品说明翻译成地道的日语，保持营销语气（约 400 字）", "normal"),
    ("用 Python 写一个函数，按月份汇总销售额", "normal"),
])
def test_demand(task, expected):
    assert demand(task, classify(task)[0]) == expected


def test_proofs_are_math_and_deadlocks_stay_code():
    assert classify("证明闭区间上连续函数一致连续")[0] == "math"
    assert classify("Prove that there are infinitely many primes.")[0] == "math"
    assert classify("帮我调试一个 Python 多线程死锁问题")[0] == "code"


def test_weights_and_floors_go_from_quality_to_cost():
    assert DEMAND_WEIGHT["high"] > DEMAND_WEIGHT["normal"] > DEMAND_WEIGHT["low"]
    assert DEMAND_FLOOR["low"] < DEMAND_FLOOR["normal"] == DEMAND_FLOOR["high"]


def test_rank_by_weight():
    pool = [{"quality": .70, "cost": .010}, {"quality": .69, "cost": .002}, {"quality": .40, "cost": .0002}]
    assert _rank(pool, "Balanced", weight=1.0)[0]["quality"] == .70
    assert _rank(pool, "Balanced", weight=0.0)[0]["cost"] == .0002
    # the old fixed weight is still the default
    assert _rank(pool, "Balanced")[0]["cost"] == .002


@pytest.mark.parametrize("task", HARD)
def test_script_a_hard_tasks_get_the_strong_tier_without_a_default_cap(tmp_path, task):
    result = recommendation(tmp_path / "h.sqlite", task, registry=REGISTRY)
    pick = result["recommendation"]
    assert result["demand"] == "high"
    assert _tier(pick["model"]) == "strong", pick["model"]
    assert result["relaxed"] is None and result["why"]["budget"] is None  # no per-task cap when none is set
    assert pick["confidence"] != "low" or pick["confidence_reason"] != "prior_only"
    assert pick["prior_basis"][0]["source"] != "price"


def test_script_a_easy_task_gets_a_cheap_good_enough_model(tmp_path):
    result = recommendation(tmp_path / "h.sqlite", EASY, registry=REGISTRY)
    pick = result["recommendation"]
    assert result["demand"] == "low"
    assert _tier(pick["model"]) == "light", pick["model"]
    assert pick["quality"] >= DEMAND_FLOOR["low"]
    assert pick["prior_basis"][0]["source"] != "price"
    assert result["reason"] == "cheapest"


def test_a_floor_the_user_sets_is_kept_on_easy_tasks(tmp_path):
    result = recommendation(tmp_path / "h.sqlite", EASY, floor=0.6, registry=REGISTRY)
    assert result["recommendation"]["quality"] >= 0.6
    assert result["why"]["floor"] == 0.6 and result["why"]["floor_set"]


def test_all_runs_and_the_holdout_are_kept():
    for run in ("run1", "run2", "run3", "run4", "run5", "holdout", "holdout_run5"):
        assert (EXP / run / "prior_compare_tasks.csv").exists(), run
    held = json.loads((EXP / "holdout/prior_compare_summary.json").read_text(encoding="utf-8"))
    assert held["task_file"] == "tier_tasks_holdout.csv"
    assert {row["prior"] for row in held["tasks"]} == {"price", "benchmark"}
    for row in held["tasks"]:
        low, high = row["acceptable_ci95"]
        assert low <= row["acceptable"] / row["tasks"] <= high


# ---------------------------------------------------------------- P7: alternatives show a real comparison

def test_alternatives_compare_benchmark_estimates(tmp_path):
    result = recommendation(tmp_path / "h.sqlite", "Write a Python function that sums sales by month.",
                            registry=REGISTRY)
    changes = [a["quality_change"] for a in result["alternatives"]]
    assert changes and "unknown" not in changes


def test_a_price_only_estimate_is_not_compared(tmp_path):
    from src.ranking import compare
    base = {"ratings": 0, "public_samples": 0, "quality": .6, "cost": .01, "half_width": .02}
    bench = dict(base, prior_basis=[{"source": "lmarena", "metrics": ["math"]}])
    price = dict(base, prior_basis=[{"source": "price"}], quality=.7)
    assert compare(price, bench)["quality_change"] == "unknown"
    assert compare(dict(bench, quality=.7), bench)["quality_change"] == "better"


def test_alternative_card_has_two_lines_and_no_middle_dot(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    from tests.v35_fixtures import access
    access(tmp_path / "history.sqlite", subs=("claude-pro",))
    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "catalog"))  # a new install: the bundled catalog
    store._cached_frame.cache_clear()
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    at.run()
    at.text_area(key="quick_task").set_value("用 Python 写一个函数，按月份汇总销售额")
    at.run()
    next(b for b in at.button if b.label == "推荐模型").click()
    at.run()
    assert not at.exception
    captions = [c.value for c in at.caption]
    quality = [c for c in captions if c.startswith("效果：")]
    cost = [m.value for m in at.markdown if m.value == "套餐内，无额外费用"][1:]
    assert len(quality) == len(cost) >= 1
    assert all("暂无可靠对比" in c for c in quality)
    assert not any("·" in c for c in quality + cost)


# ---------------------------------------------------------------- models about to shut down

def test_models_in_their_last_month_are_not_recommended(tmp_path):
    soon = set(REGISTRY.index[REGISTRY.shuts_down_soon])
    assert {"gpt-5-nano", "gpt-5", "gemini-4-argon"} <= soon
    for task in [EASY, *HARD, "Summarize this article in three bullet points."]:
        result = recommendation(tmp_path / "h.sqlite", task, registry=REGISTRY)
        assert result["recommendation"]["model"] not in soon
        assert not {a["model"] for a in result["alternatives"]} & soon
    later = store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 10, 1))
    assert not later.loc["gpt-5-nano", "shuts_down_soon"]  # more than 30 days before its date


def test_a_low_level_from_disagreeing_sources_says_so(tmp_path):
    pick = recommendation(tmp_path / "h.sqlite", EASY, registry=REGISTRY)["recommendation"]
    if pick["confidence"] == "low":
        assert pick["prior_reasons"], "a low benchmark level always names its reason on the card"

"""V3.4 spec 2.4 / P10: recommend only from models the user can use (Settings → Models I can use)."""
import json
import re
from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import access
from src.catalog import store
from src.plan import get_plan, save_plan
from src.quick_recommend import recommendation

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data/catalog/snapshots/subscriptions-2026-12-09"
REGISTRY = store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 12, 9))
CLAUDE_PRO = {"claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"}
TASKS = ["帮我调试一个 Python 多线程死锁问题", "证明闭区间上连续函数一致连续", "帮我把这段英文邮件改得更礼貌",
         "Write a Python function that sums sales by month.", "What is the capital of Australia?",
         "把下面这段中文产品说明翻译成地道的日语，保持营销语气（约 400 字）"]


# ---------------------------------------------------------------- the plan data

def test_every_plan_model_is_in_the_catalog_and_every_page_quote_is_on_the_page():
    catalog = {m["model_id"] for m in store.load("bundled/2026-12-09")["models"]}
    manifest = json.loads((SNAPSHOT / "manifest.json").read_text(encoding="utf-8"))
    for name, plan in access.plans().items():
        assert plan["snapshot"] in manifest["pages"], name
        assert manifest["pages"][plan["snapshot"]]["url"] == plan["source"], name
        page = re.sub(r"\s+", " ", (SNAPSHOT / plan["snapshot"]).read_text(encoding="utf-8"))
        if not plan["verified"]:
            assert plan["models"] == [] and plan["notes"], f"{name}: an unverified plan unlocks nothing and says why"
        for entry in plan["models"]:
            assert entry["model"] in catalog, (name, entry["model"])
            assert entry["match"] in {"name", "family"}
            if not entry["quote"].startswith("Models and usage table"):  # a reading of the plan table
                assert re.sub(r"\s+", " ", entry["quote"]) in page, (name, entry["quote"])


def test_claude_pro_does_not_include_fable_but_max_does():
    plans = access.plans()
    assert {m["model"] for m in plans["claude-pro"]["models"]} == CLAUDE_PRO
    assert "claude-fable-5-2" in {m["model"] for m in plans["claude-max"]["models"]}


def test_usable():
    assert access.usable(REGISTRY, [], []) is None  # nothing said: every model stays in
    mine = access.usable(REGISTRY, ["claude-pro"], [])
    assert set(mine) == CLAUDE_PRO and mine["claude-opus-5-5"] == [("subscription", "claude-pro")]
    both = access.usable(REGISTRY, ["claude-pro"], ["DeepSeek"])
    assert {"deepseek-v4-pro", "deepseek-flash"} <= set(both) and CLAUDE_PRO <= set(both)
    assert access.usable(REGISTRY, ["kimi-plus"], []) == {}  # names no model


def test_only_known_plans_are_saved_and_no_key_is_stored(tmp_path):
    path = tmp_path / "h.sqlite"
    with pytest.raises(ValueError):
        save_plan(path, subscriptions=["claude-pro", "made-up"])
    save_plan(path, subscriptions=["claude-pro"], api_vendors=["OpenAI"])
    plan = get_plan(path)
    assert plan["subscriptions"] == ["claude-pro"] and plan["api_vendors"] == ["OpenAI"]
    assert get_plan(tmp_path / "new.sqlite")["subscriptions"] == []


# ---------------------------------------------------------------- acceptance: only Claude Pro ticked

@pytest.mark.parametrize("task", TASKS)
def test_with_only_claude_pro_every_recommendation_is_a_claude_pro_model(tmp_path, task):
    path = tmp_path / "h.sqlite"
    save_plan(path, subscriptions=["claude-pro"])
    result = recommendation(path, task, registry=REGISTRY)
    assert result["access"]["set"]
    assert result["recommendation"]["model"] in CLAUDE_PRO
    assert {a["model"] for a in result["alternatives"]} <= CLAUDE_PRO
    assert result["recommendation"]["access"] == [("subscription", "claude-pro")]


def test_only_unverified_plans_ticked_says_so(tmp_path):
    path = tmp_path / "h.sqlite"
    save_plan(path, subscriptions=["kimi-plus"])
    result = recommendation(path, "Write a haiku about autumn rain.", registry=REGISTRY)
    assert result["recommendation"] is None and result["reason_code"] == "no_usable_model"


# ---------------------------------------------------------------- pages

def _app(tmp_path, monkeypatch, lang="zh"):
    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "catalog"))  # a new install: the bundled catalog
    store._cached_frame.cache_clear()
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", lang)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    at.run()
    assert not at.exception
    return at


def _recommend(at, task):
    at.text_area(key="quick_task").set_value(task)
    at.run()
    next(b for b in at.button if b.label == "推荐模型").click()
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_without_answers_a_free_version_is_recommended_and_answering_is_offered(tmp_path, monkeypatch):
    """U1: no dead end. Before any answer the pick comes from the free versions, and the card asks for more."""
    at = _recommend(_app(tmp_path, monkeypatch), "帮我把这段英文邮件改得更礼貌")
    from tests.v35_fixtures import access as configure_access
    assert not any("请先在设置里选择" in row.value for row in at.warning)
    assert at.session_state["quick_result"][1]["recommendation"]["kind"] == "free"
    assert any(button.label.startswith("你能用哪些 AI？") for button in at.button)
    configure_access(tmp_path / "history.sqlite", subs=("claude-pro",))
    at = _recommend(at, "帮我调试一个 Python 多线程死锁问题")
    assert at.session_state["quick_result"][1]["recommendation"]["plan"] == "claude-pro"
    assert any("套餐内，无额外费用" in row.value for row in at.markdown)


def test_settings_records_subscriptions_and_vendors_without_keys(tmp_path, monkeypatch):
    from tests.test_pages import open_page
    at = open_page(_app(tmp_path, monkeypatch, lang="en"), "Settings")
    subs = at.button_group(key="settings-access-subs")
    vendors = at.multiselect(key="plan-vendors")
    assert "Claude Pro" in subs.options and "DeepSeek" in vendors.options
    assert "kimi-pro" not in subs.options and any("Kimi" in c.value for c in at.caption), "U5: named as not supported"
    assert not [i for i in at.text_input if "plan" in (i.key or "")], "no key field in My plan"
    subs.set_value(["claude-pro"])
    next(b for b in at.button if b.label == "Save").click()
    at.run()
    at.multiselect(key="plan-vendors").set_value(["DeepSeek"])
    at.run()
    next(b for b in at.button if b.label == "Save plan").click()
    at.run()
    assert not at.exception
    plan = get_plan(tmp_path / "history.sqlite")
    assert plan["subscriptions"] == ["claude-pro"] and plan["api_vendors"] == ["DeepSeek"]


def test_an_estimate_does_not_depend_on_which_models_are_in_the_pool(tmp_path):
    everyone = recommendation(tmp_path / "a.sqlite", "帮我调试一个 Python 多线程死锁问题", registry=REGISTRY)
    path = tmp_path / "b.sqlite"
    save_plan(path, subscriptions=["claude-pro"])
    mine = recommendation(path, "帮我调试一个 Python 多线程死锁问题", registry=REGISTRY)
    quality = {r["model"]: r["quality"] for r in [everyone["recommendation"], *everyone["alternatives"]]}
    for row in [mine["recommendation"], *mine["alternatives"]]:
        if row["model"] in quality:
            assert row["quality"] == pytest.approx(quality[row["model"]])
    from src.quick_recommend import _eligible, _estimate
    import pandas as pd
    rows = _eligible(REGISTRY, "Write a SQL query.", [])
    _estimate(rows, "code", pd.DataFrame(columns=["weight", "total", "count"]), {}, None, "benchmark")
    full = {r["model"]: r["quality"] for r in rows}
    few = [r for r in _eligible(REGISTRY, "Write a SQL query.", []) if r["model"] in CLAUDE_PRO]
    _estimate(few, "code", pd.DataFrame(columns=["weight", "total", "count"]), {}, None, "benchmark")
    assert {r["model"]: r["quality"] for r in few} == pytest.approx({m: full[m] for m in CLAUDE_PRO})


def test_a_good_or_not_good_on_the_card_is_your_own_rating_for_the_next_suggestion(tmp_path, monkeypatch):
    """V3.6 change 2: 不好用 on a web suggestion is kept as the person's rating (once per card, only the day, site,
    model, task type and score), and enough of them move the next suggestion away from that model."""
    from src import web_ratings
    from tests.v35_fixtures import access as configure_access
    db = tmp_path / "history.sqlite"
    configure_access(db, subs=("claude-pro",))
    task = "帮我写一个 Python 函数，把列表里重复的元素去掉"   # shared/route_cases.json: Sonnet without ratings
    at = _recommend(_app(tmp_path, monkeypatch), task)
    assert at.session_state["quick_result"][1]["recommendation"]["family"] == "Sonnet"
    assert any("依据：公开评测" in row.value for row in at.caption)
    for _ in range(2):
        next(b for b in at.button if b.label == "不好用").click()
        at.run()
    assert web_ratings.summary(db) == [{"host": "claude.ai", "model": "claude-sonnet-5-5", "category": "code",
                                        "good": 0, "total": 1}]
    web_ratings.rate_pick(db, at.session_state["quick_result"][1]["recommendation"], "code", False)
    for _ in range(4):
        web_ratings.rate_pick(db, {"plan": "claude-pro", "host": "claude.ai", "family": "Sonnet"}, "code", False)
    at = _recommend(at, task + "。")
    assert at.session_state["quick_result"][1]["recommendation"]["family"] == "Opus"
    assert any("依据：你的 6 次评价 + 公开评测" in row.value for row in at.caption)

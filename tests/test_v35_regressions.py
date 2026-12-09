"""V3.4 behaviours that still apply to paid entries after the V3.5 scope change (spec 1.1)."""
from datetime import date, datetime, timedelta, timezone

from src.catalog import store
from src.collectors.base import database, store as store_events
from src.entry_recommend import recommend_entry
from src.plan import save_plan
from tests.v35_fixtures import api_access

TASK = "Prove that a differentiable function with zero derivative is constant."


def _registry():
    return store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 12, 9))


def test_priority_still_orders_paid_entries(tmp_path):
    path = tmp_path / "data.sqlite"
    api_access(path, monthly=50.)
    registry = _registry()
    cheap = recommend_entry(path, TASK, priority="Lowest Cost", registry=registry)
    best = recommend_entry(path, TASK, priority="Best Quality", registry=registry)
    pool = [cheap["recommendation"], *cheap["alternatives"]]
    assert all(row["kind"] == "api" for row in pool) and len(pool) >= 2
    assert cheap["recommendation"]["cost"] == min(row["cost"] for row in pool)
    assert best["recommendation"]["quality"] >= cheap["recommendation"]["quality"]
    assert best["recommendation"]["entry_id"] != cheap["recommendation"]["entry_id"]


def _overspent(path):
    api_access(path, monthly=50.)
    save_plan(path, monthly_budget=1.0)
    now = datetime.now(timezone.utc)
    with database(path) as db:
        store_events(db, "OpenAI API", [dict(source_event_id=f"p{i}", timestamp=(now - timedelta(minutes=i + 1)).isoformat(),
                                             model_id="gpt-5.6", actual_cost=1.0, token_measurement="measured")
                                        for i in range(3)])


def test_monthly_pace_is_reported_for_paid_entries(tmp_path):
    path = tmp_path / "data.sqlite"
    _overspent(path)
    result = recommend_entry(path, TASK, registry=_registry())
    assert result["recommendation"]["kind"] == "api"
    assert result["pacing"] and result["pacing"]["spent"] >= 3 and result["pacing"]["lambda"] > 0


def test_monthly_pace_does_not_apply_to_free_entries(tmp_path):
    from tests.v35_fixtures import access
    path = tmp_path / "data.sqlite"
    access(path, free=("chatgpt-free",))
    save_plan(path, monthly_budget=1.0)
    result = recommend_entry(path, "Write an email to my professor", registry=_registry())
    assert result["recommendation"]["cost"] == 0 and result.get("pacing") is None


def test_pace_note_is_shown_on_the_card(tmp_path, monkeypatch):
    from tests.test_v33_recommend_ui import new_session, recommend

    path = tmp_path / "history.sqlite"
    _overspent(path)
    at = recommend(new_session(path, monkeypatch), "Translate good morning into French.")
    assert at.session_state["quick_result"][1]["recommendation"]["kind"] == "api"
    assert any("这个月花得比预算快" in c.value for c in at.caption)


# Spec 2.2 layer 2: with a feasible web entry, an API option needs credible evidence of a clear gain on a hard task.
def _ratings(path, model, score, n, category="math"):
    now = datetime.now(timezone.utc)
    with database(path) as db:
        db.executemany("""INSERT INTO history(task_id,timestamp,task_category,task_difficulty,model_recommended,
                          model_used,quality_score) VALUES(?,?,?,?,?,?,?)""",
                       [(f"{model}-{category}-{i}", (now - timedelta(days=1, minutes=i)).isoformat(), category, "hard", model,
                         model, score) for i in range(n)])


def _plus_and_api(path, monthly=10.):
    from tests.v35_fixtures import access
    access(path, subs=("google-ai-plus",), allowed=("OpenAI",), allow_api=True, api_monthly=monthly,
           api_billed=0., api_billed_on=date.today().isoformat())


def test_api_option_needs_separated_evidence_against_the_strongest_plan_model(tmp_path):
    path = tmp_path / "data.sqlite"
    _plus_and_api(path)
    registry = _registry()
    plain = recommend_entry(path, TASK, registry=registry)
    assert plain["recommendation"]["plan"] == "google-ai-plus"
    assert plain["api_option"] is None, "public benchmark intervals overlap, so no API is offered"
    _ratings(path, "gemini-4-hydrogen", 0.2, 60)
    _ratings(path, "gpt-6.2-sol", 0.95, 60)
    rated = recommend_entry(path, TASK, registry=registry)
    option = rated["api_option"]
    assert rated["recommendation"]["plan"] == "google-ai-plus", "the included entry stays the main pick"
    assert option and option["kind"] == "api" and option["quality_change"] == "better"
    assert option["cost_upper"] <= 10 and option["evidence_against"] == ["gemini-4-hydrogen"]


def test_api_option_is_not_offered_for_simple_tasks_or_a_zero_budget(tmp_path):
    path = tmp_path / "data.sqlite"
    _plus_and_api(path)
    _ratings(path, "gemini-4-hydrogen", 0.2, 60, "writing")
    _ratings(path, "gpt-6.2-sol", 0.95, 60, "writing")
    _ratings(path, "gemini-4-hydrogen", 0.2, 60)
    _ratings(path, "gpt-6.2-sol", 0.95, 60)
    registry = _registry()
    assert recommend_entry(path, "Write a short thank-you note to my neighbour.", registry=registry)["api_option"] is None
    _plus_and_api(path, monthly=0.)
    assert recommend_entry(path, TASK, registry=registry)["api_option"] is None


def test_api_option_is_not_offered_when_the_plan_model_is_unverified(tmp_path):
    from tests.v35_fixtures import access
    path = tmp_path / "data.sqlite"
    access(path, free=("chatgpt-free",), allowed=("OpenAI",), allow_api=True, api_monthly=10., api_billed=0.,
           api_billed_on=date.today().isoformat())
    _ratings(path, "gpt-6.2-sol", 0.95, 60)
    _ratings(path, "gpt-6-luna", 0.2, 60)
    result = recommend_entry(path, TASK, registry=_registry())
    assert result["recommendation"]["plan"] == "chatgpt-free" and result["api_option"] is None


def test_api_option_card_is_separate_and_bilingual(tmp_path, monkeypatch):
    import pandas as pd
    from src import entry_recommend
    from tests.test_v33_recommend_ui import new_session, recommend

    path = tmp_path / "history.sqlite"
    _plus_and_api(path)
    _ratings(path, "gemini-4-hydrogen", 0.2, 60)
    _ratings(path, "gpt-6.2-sol", 0.95, 60)
    registry = _registry()
    monkeypatch.setattr(entry_recommend, "load_registry", lambda: registry)
    for lang, title in (("zh", "API 选项（另付费用）"), ("en", "API option (extra cost)")):
        at = recommend(new_session(path, monkeypatch, lang), TASK) if lang == "zh" else new_session(path, monkeypatch, lang)
        if lang == "en":
            at.text_area(key="quick_task").set_value(TASK)
            at.run()
            next(b for b in at.button if b.label == "Recommend a model").click()
            at.run()
        result = at.session_state["quick_result"][1]
        assert result["recommendation"]["plan"] == "google-ai-plus" and result["api_option"]
        assert title in [h.value for h in at.subheader]


def test_subscription_upgrades_follow_verified_paths_only(tmp_path):
    from src.entry_feedback import note_gap, subscription_option
    from src.plan import get_plan
    from tests.v35_fixtures import access

    path = tmp_path / "data.sqlite"
    access(path, subs=("claude-pro",), consider_subscription=True, subscription_monthly=120.)
    with database(path) as db:
        from src.entry_feedback import schema
        schema(db)
        db.execute("INSERT INTO entry_gaps VALUES(date('now','-3 days'), 'claude-pro', 'code')")
    note_gap(path, {"quota_gaps": ["claude-pro"], "category": "code"})
    option = subscription_option(path, get_plan(path))
    assert option["plan"] == "claude-max" and option["price"] == 100 and option["days"] == 2
    assert option["from"] == "claude-pro" and option["events"] == 2 and option["source"].startswith("https://")
    access(path, subs=("claude-pro",), consider_subscription=True, subscription_monthly=80.)
    assert subscription_option(path, get_plan(path)) is None, "the extra monthly cost must fit the budget"
    # Google's free and paid plans name no verifiable capability difference, so no gap there suggests an upgrade.
    access(path, free=("google-ai-free",), consider_subscription=True, subscription_monthly=50.)
    note_gap(path, {"quota_gaps": ["google-ai-free"], "category": "code"})
    assert subscription_option(path, get_plan(path)) is None


def test_quota_gaps_are_reported_per_plan(tmp_path):
    from src.collectors.base import store as store_events
    from tests.v35_fixtures import access

    path = tmp_path / "data.sqlite"
    access(path, subs=("claude-pro",))
    save_plan(path, plan="subscription", quotas={"rows": [{"model": name, "messages": 1, "hours": 5}
                                      for name in ("Claude Opus 5.5", "Claude Sonnet 5.5", "Claude Haiku 5.5")]})
    registry = _registry()
    now = datetime.now(timezone.utc).isoformat()
    with database(path) as db:
        store_events(db, "Browser Claude", [dict(source_event_id=f"q-{m}", timestamp=now, model_id=m,
                                                 token_measurement="estimated")
                                            for m in ("claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5")])
    result = recommend_entry(path, "Write an email to my professor", registry=registry)
    assert result["quota_gaps"] == ["claude-pro"]


def test_usage_page_states_samples_assumption_and_source(tmp_path, monkeypatch):
    from src.entry_feedback import schema
    from tests.test_v33_usage import _app
    from tests.v35_fixtures import access

    path = tmp_path / "h.sqlite"
    access(path, subs=("claude-pro",), consider_subscription=True, subscription_monthly=120.)
    with database(path) as db:
        schema(db)
        db.executemany("INSERT INTO entry_gaps VALUES(date('now', ?), 'claude-pro', ?)",
                       [("-1 days", "code"), ("-1 days", "math"), ("-4 days", "code")])
        store_events(db, "Codex", [dict(source_event_id="u", timestamp=datetime.now(timezone.utc).isoformat(),
                                        model_id="gpt-5.4-mini-2026-03-17", input_tokens=10, output_tokens=10,
                                        total_tokens=20, token_measurement="measured")])
    at = _app(path, monkeypatch)
    text = " ".join([m.value for m in at.markdown] + [c.value for c in at.caption])
    assert "有 2 天（共 3 次任务）" in text and "$100" in text and "税前" in text
    assert "5 倍" in text and "观察性提示" in text and "2026-12-09" in text

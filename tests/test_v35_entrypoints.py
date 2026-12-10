from src.plan import get_plan, save_plan


def test_old_access_is_retained_and_new_zero_budget_is_explicit(tmp_path):
    path = tmp_path / "existing.sqlite"
    save_plan(path, subscriptions=["claude-pro"], api_vendors=["OpenAI"])
    old = get_plan(path)
    assert old["subscriptions"] == ["claude-pro"]
    assert old["access_config"]["version"] == 1
    assert old["access_config"]["allow_api"] is False
    save_plan(path, access_config={**old["access_config"], "configured": True, "api_monthly": 0})
    assert get_plan(path)["access_config"]["api_monthly"] == 0


def test_scope_and_zero_incremental_cost(tmp_path):
    from src.entry_recommend import recommend_entry
    from tests.v35_fixtures import access

    path = tmp_path / "data.sqlite"
    task = "Summarize a sample paragraph in two sentences."
    assert recommend_entry(path, task)["recommendation"]["kind"] == "free"   # U1: no answers yet, still a pick
    assert recommend_entry(path, task, host="chatgpt.com")["recommendation"]["model"] is None
    access(path, subs=("claude-pro",), free=("chatgpt-free",), allowed=("OpenAI",), api_monthly=0)
    result = recommend_entry(path, task, budget=0)
    assert result["recommendation"]["plan"] == "claude-pro"
    assert {row["plan"] for row in [result["recommendation"], *result["alternatives"]]} == {"claude-pro", "chatgpt-free"}
    assert all(row["cost"] == 0.0 for row in [result["recommendation"], *result["alternatives"]])
    assert all(row["cost_ratio"] is None for row in result["alternatives"])


def test_api_cap_never_relaxes_for_alternatives_or_manual_choice(tmp_path):
    from src.entry_recommend import recommend_entry
    from tests.v35_fixtures import api_access

    path = tmp_path / "data.sqlite"
    task = "Prove that a differentiable function with zero derivative is constant."
    api_access(path)
    from datetime import date

    from src.catalog import store

    registry = store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 12, 9))
    available = recommend_entry(path, task, registry=registry)
    assert available["recommendation"]["kind"] == "api"
    assert available["recommendation"]["cost_upper"] <= 10
    for spend, cap in [(10., None), (0., 0.)]:
        api_access(path, billed=spend, per_task=cap)
        result = recommend_entry(path, task, choose=available["recommendation"]["entry_id"], registry=registry)
        assert result["reason_code"] == "api_budget"
        assert result["recommendation"] is None and not result["alternatives"]


def test_snapshot_rules_agree_with_javascript(tmp_path):
    import json
    from pathlib import Path
    import shutil
    import subprocess

    import pytest

    from src.entry_recommend import recommend_entry
    from tests.v35_fixtures import access

    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is needed to run the extension rules: install Node.js 20+ (https://nodejs.org) and rerun")
    root = Path(__file__).resolve().parents[1]
    path = tmp_path / "settings.sqlite"
    access(path, subs=("claude-pro",), free=("chatgpt-free", "google-ai-free"))
    settings = get_plan(path)
    samples = [
        dict(task="给老师写一封邮件", host="claude.ai", current_model="Haiku"),
        dict(task="求极限并给出推导", host="chatgpt.com"),
        dict(task="What does this chart show?", host="gemini.google.com",
             attachments=[dict(kind="pdf", size=4000, pages=40, text_layer=False)]),
        dict(task="Explain", attachments=[dict(kind="unknown")]),
        dict(task="Search the web for current information", host="claude.ai"),
        dict(task="Summarize", attachments=[dict(kind="pdf", size=4000, pages=3, text_layer=True)]),
    ]
    script = """
    for (const file of ['shared_data','classify','entry_routes']) require('./extensions/chrome/' + file + '.js');
    const {samples, settings} = JSON.parse(require('fs').readFileSync(0, 'utf8'));
    process.stdout.write(JSON.stringify(samples.map(input => optimizerEntryRoutes.route(input, settings))));
    """
    output = subprocess.run([node, "-e", script], cwd=root, input=json.dumps(dict(samples=samples, settings=settings)),
                            check=True, text=True, capture_output=True)
    for sample, offline in zip(samples, json.loads(output.stdout), strict=True):
        local = recommend_entry(path, **sample, api=False)
        for key in ("recommendation", "alternatives", "category", "demand", "tools", "attachment_needs",
                    "excluded", "reason_code"):
            assert local[key] == offline[key], (sample, key)


def test_monthly_subscription_summary_requires_repeated_gaps_and_budget(tmp_path):
    from src.collectors.base import database
    from src.entry_feedback import note_gap, subscription_option
    from tests.v35_fixtures import access

    path = tmp_path / "settings.sqlite"
    access(path, free=("claude-free",), consider_subscription=True, subscription_monthly=25.)
    note_gap(path, {"quota_gaps": ["claude-free"], "category": "code"})
    note_gap(path, {"quota_gaps": ["claude-free"], "category": "code"})
    assert subscription_option(path, get_plan(path)) is None
    with database(path) as db:
        db.execute("INSERT INTO entry_gaps VALUES(date('now','-2 days'), 'claude-free', 'math')")
    assert subscription_option(path, get_plan(path))["days"] == 2
    assert subscription_option(path, get_plan(path), stale=True) is None
    access(path, free=("claude-free",), consider_subscription=True, subscription_monthly=0.)
    assert subscription_option(path, get_plan(path)) is None

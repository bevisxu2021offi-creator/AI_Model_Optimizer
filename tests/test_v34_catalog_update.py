"""V3.4 stage 2 (spec 2.5) and acceptance script E: update → diff report → pending → apply → rollback.

The fixture (tests/catalog_fixture.py) is the committed 2026-12-09 snapshot edited to read like a later week:
a new DeepSeek model, a price increase, a new shutdown date, two models past their shutdown, an aggregator
price conflict and a model seen only on an aggregator.
"""
import json
import sqlite3
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import pytest

from src.catalog import discovery, store, update
from src.quick_recommend import _eligible, recommendation, tier_prices
from src.state import load_registry
from tests.catalog_fixture import build

BUNDLED = "bundled/2026-12-09"
DAY = date(2027, 1, 15)


@pytest.fixture
def fresh(tmp_path, monkeypatch):
    """A state folder with no active.json: a new install."""
    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "state"))
    store._cached_frame.cache_clear()
    return tmp_path / "state"


@pytest.fixture
def state(fresh):
    """A computer still on the v3.3 list (it rolled back to it, or chose it)."""
    fresh.mkdir(parents=True, exist_ok=True)
    (fresh / "active.json").write_text(json.dumps({"active": "legacy", "history": [], "dismissed": []}), encoding="utf-8")
    return fresh


@pytest.fixture
def fixture(tmp_path):
    snapshot, sources, lists = build(tmp_path / "fixture")
    return snapshot, json.loads(sources.read_text(encoding="utf-8")), json.loads(lists.read_text(encoding="utf-8"))


def prepare(fixture):
    snapshot, sources, lists = fixture
    return update.run(from_snapshot=snapshot, sources=sources, lists=lists, on=DAY)


# ---------------------------------------------------------------- versions, apply, rollback

def test_a_new_install_uses_the_newest_bundled_catalog_and_can_roll_back_to_the_v33_list(fresh):
    assert store.active_ref() == BUNDLED
    frame = store.active_registry()
    assert "claude-opus-5-5" in frame.index and len(frame) > 8
    assert store.candidates() == []
    assert store.rollback() == "legacy"
    assert len(store.active_registry()) == 8
    assert store.candidates() == [], "the version the user rolled back from is not offered again"


def test_on_the_v33_list_the_app_offers_the_bundled_catalog(state):
    assert store.active_ref() == "legacy"
    frame = store.active_registry()
    assert list(frame.index) == list(pd.read_csv(store.legacy_path())["model_id"])
    assert store.candidates() == [BUNDLED]


def test_apply_and_rollback_switch_the_registry_and_keep_every_version(state):
    before = store.active_registry()
    assert store.apply(BUNDLED) == BUNDLED
    after = store.active_registry()
    assert len(after) > len(before) and "claude-opus-5-5" in after.index
    assert store.candidates() == []  # applied versions are not offered again
    assert store.rollback() == "legacy"
    pd.testing.assert_frame_equal(store.active_registry(), before)
    assert BUNDLED not in store.candidates(), "a version the user rolled back is not offered again"
    assert (store.bundled_dir() / "2026-12-09" / "catalog.json").exists()
    assert store.rollback() is None


def test_a_missing_or_strange_version_falls_back_to_the_v33_list(state):
    (state / "active.json").write_text(json.dumps({"active": "pending/../../etc", "history": []}), encoding="utf-8")
    assert store.active_ref() == "legacy"
    (state / "active.json").write_text(json.dumps({"active": "applied/2030-01-01", "history": []}), encoding="utf-8")
    assert store.active_ref() == "legacy"


# ---------------------------------------------------------------- the app's registry from a catalog

def test_registry_keeps_v33_ids_so_earlier_ratings_still_attach(state):
    frame = store.registry_frame(store.load(BUNDLED), date(2026, 12, 9))
    assert "gpt-5.4-mini-2026-03-17" in frame.index  # alias of gpt-5.4-mini in the catalog
    assert frame.at["gpt-5.4-mini-2026-03-17", "catalog_model_id"] == "gpt-5.4-mini"
    assert "deepseek-flash" in frame.index and "qwen3.7-plus-2026-05-26" in frame.index
    # Needs-review models never reach the app.
    assert "mistral-large-4" not in frame.index and "mistral-medium-3.5" not in frame.index


def test_ended_promotion_uses_the_standard_price(state):
    payload = store.load(BUNDLED)
    during = store.registry_frame(payload, date(2026, 12, 31)).loc["gemini-3.8-flash"]
    after = store.registry_frame(payload, date(2027, 1, 1)).loc["gemini-3.8-flash"]
    assert (during.input_usd_per_million, during.output_usd_per_million, during.price_kind) == (0.75, 3.75, "promotional")
    assert during.price_until == "2026-12-31"
    assert (after.input_usd_per_million, after.output_usd_per_million, after.price_kind) == (1.5, 7.5, "standard")


def test_retired_models_leave_the_registry_on_their_shutdown_day(state):
    payload = store.load(BUNDLED)
    assert "gpt-5-mini" in store.registry_frame(payload, date(2026, 12, 10)).index
    assert "gpt-5-mini" not in store.registry_frame(payload, date(2026, 12, 11)).index


def test_unknown_output_limit_does_not_exclude_but_a_small_known_one_does():
    registry = pd.DataFrame([
        dict(provider="X", display_name="Unknown limit", tools="", max_output_tokens=float("nan"), context_tokens=float("nan"),
             price_max_input_tokens=float("nan"), input_usd_per_million=1.0, output_usd_per_million=2.0,
             environment="X API", source="https://x", checked_on="2026-12-09"),
        dict(provider="X", display_name="Tiny", tools="", max_output_tokens=100, context_tokens=8000,
             price_max_input_tokens=float("nan"), input_usd_per_million=1.0, output_usd_per_million=2.0,
             environment="X API", source="https://x", checked_on="2026-12-09")], index=["unknown", "tiny"])
    assert [row["model"] for row in _eligible(registry, "Sum two numbers.", [])] == ["unknown"]


def test_long_prompts_are_priced_at_the_vendors_long_context_tier(state):
    frame = store.registry_frame(store.load(BUNDLED), date(2026, 12, 9))
    tiered = frame[frame.price_tiers.notna()]
    assert not tiered.empty
    model = tiered.index[0]
    tiers = sorted(json.loads(tiered.at[model, "price_tiers"]), key=lambda t: t["up_to_input_tokens"] is None)
    limit = tiers[0]["up_to_input_tokens"]
    assert tier_prices(frame.loc[model], 10) == (tiers[0]["input"], tiers[0]["output"])
    assert tier_prices(frame.loc[model], limit + 1) == (tiers[-1]["input"], tiers[-1]["output"])


# ---------------------------------------------------------------- script E: the update and its diff report

def test_script_e_diff_report_finds_each_kind_of_change(state, fixture):
    store.apply(BUNDLED)
    result = prepare(fixture)
    assert result["status"] == "pending" and result["ref"] == "pending/2027-01-15"
    report = result["diff"]
    assert [x["model_id"] for x in report["added"]] == ["deepseek-v5-pro"]
    assert report["added"][0]["price"] == (0.9, 2.7)
    assert [(x["model_id"], x["old"], x["new"]) for x in report["price_up"]] == [("deepseek-v4-pro", (1.32, 3.96), (1.65, 3.96))]
    assert report["price_down"] == []
    assert [(x["model_id"], x["date"], x["replacement"]) for x in report["deprecating"]] == [("gpt-5", "2027-06-30", "gpt-6-sol")]
    retired = {x["model_id"] for x in report["retired"]}
    assert {"gpt-5-mini", "gpt-5-nano"} <= retired
    assert [(x["model_id"], x["field"], x["official"], x["aggregator"], x["source"]) for x in report["conflicts"]] == [
        ("grok-4.7", "input", 2.0, 2.5, "OpenRouter")]
    assert [x["name"] for x in report["discovered"]] == ["openai/gpt-6.3-sol"]
    assert report["removed"] == []
    assert {x["model_id"] for x in report["needs_review"]} == {"mistral-large-4", "mistral-medium-3.5"}
    folder = state / "pending" / "2027-01-15"
    for name in ("catalog.json", "review.json", "diff.json", "diff.md", "snapshot/manifest.json"):
        assert (folder / name).exists(), name
    text = (folder / "diff.md").read_text(encoding="utf-8")
    assert "DeepSeek V5 Pro" in text and "以官方为准" in text and "gpt-6.3-sol" in text


def test_script_e_nothing_changes_until_apply_then_the_new_model_can_be_recommended(state, fixture, tmp_path):
    store.apply(BUNDLED)
    before = load_registry()
    prepare(fixture)
    pd.testing.assert_frame_equal(load_registry(), before)  # pending only
    assert store.candidates() == ["pending/2027-01-15"]
    applied = store.apply("pending/2027-01-15")
    assert applied == "applied/2027-01-15"
    assert not (state / "pending" / "2027-01-15").exists() and (state / "applied" / "2027-01-15" / "catalog.json").exists()
    registry = load_registry()
    assert "deepseek-v5-pro" in registry.index
    assert registry.at["deepseek-v4-pro", "input_usd_per_million"] == 1.65
    db = tmp_path / "history.sqlite"
    result = recommendation(db, "Write a Python function that sums sales by month.", choose="deepseek-v5-pro")
    assert result["recommendation"]["model"] == "deepseek-v5-pro"
    assert result["recommendation"]["price_source"].startswith("https://api-docs.deepseek.com/")
    # Rollback: exactly the registry from before the update; the applied folder stays on disk.
    assert store.rollback() == BUNDLED
    pd.testing.assert_frame_equal(load_registry(), before)
    assert "deepseek-v5-pro" not in load_registry().index
    assert (state / "applied" / "2027-01-15" / "catalog.json").exists()


def test_a_vendor_whose_pages_failed_keeps_its_current_records(state, fixture):
    snapshot, sources, lists = fixture
    store.apply(BUNDLED)
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
    for name in [n for n in manifest["pages"] if n.startswith("xai/")]:
        manifest["failed"][name] = {"url": manifest["pages"].pop(name)["url"], "error": "ConnectionError: offline"}
    (snapshot / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    report = prepare((snapshot, sources, lists))["diff"]
    assert set(report["carried_over"]) == {"grok-4.7", "grok-4.3", "grok-4.20-0309-reasoning"}
    assert not {x["model_id"] for x in report["needs_review"]} & set(report["carried_over"])
    assert "xai/pricing" in report["fetch_failures"]


def test_a_changed_page_structure_is_flagged_not_guessed(state, fixture):
    snapshot, sources, lists = fixture
    page = snapshot / "deepseek" / "pricing.md"
    page.write_text(page.read_text(encoding="utf-8").replace("| MODEL ", "| NAME ", 1), encoding="utf-8")
    report = prepare((snapshot, sources, lists))["diff"]
    flagged = {x["model_id"] for x in report["needs_review"]}
    assert {"deepseek-v4-pro", "deepseek-flash", "deepseek-v5-pro"} <= flagged
    assert "deepseek" in report["parser_failures"]


def test_offline_update_reports_the_bundled_snapshot_and_writes_nothing(state, monkeypatch):
    def offline(folder, *args, **kwargs):
        raise OSError("no network")
    monkeypatch.setattr(update.fetch, "snapshot", offline)
    result = update.run(lists={})
    assert result["status"] == "offline"
    assert (result["bundled"], result["bundled_date"]) == (BUNDLED, "2026-12-09")
    assert not [p for p in (state / "pending").glob("*")] if (state / "pending").exists() else True
    assert store.active_ref() == "legacy"


# ---------------------------------------------------------------- aggregators

def test_aggregator_names_match_official_ids():
    assert discovery.normal("anthropic/claude-sonnet-5.5") == discovery.normal("claude-sonnet-5-5")
    assert discovery.normal("openai/gpt-6-sol:batch") == "gpt-6-sol"


def test_aggregator_prices_from_another_vendors_resale_are_not_compared():
    record = store.load(BUNDLED)["models"]
    lists = {"litellm": {"dashscope/kimi-k3": {"litellm_provider": "dashscope", "mode": "chat",
                                               "input_cost_per_token": 1e-7, "output_cost_per_token": 1e-7}}}
    conflicts, _ = discovery.cross_check(record, lists, {"Moonshot AI": "moonshot", "Alibaba Cloud": "alibaba"}, DAY)
    assert conflicts == []


# ---------------------------------------------------------------- weekly check

def test_weekly_check_runs_once_a_week_and_can_be_turned_off(tmp_path):
    db = sqlite3.connect(tmp_path / "h.sqlite")
    calls = []
    runner = lambda: calls.append(1) or {"status": "pending"}  # noqa: E731
    now = datetime(2027, 1, 15, tzinfo=timezone.utc)
    assert update.cadence(db) == "Weekly"
    assert update.check_due(db, now, runner) == "pending"
    assert update.check_due(db, now + timedelta(days=3), runner) is None
    assert update.check_due(db, now + timedelta(days=8), runner) == "pending"
    update.cadence(db, "Off")
    assert update.check_due(db, now + timedelta(days=30), runner) is None
    assert len(calls) == 2


def test_offline_weekly_check_tries_again_next_time(tmp_path):
    db = sqlite3.connect(tmp_path / "h.sqlite")
    now = datetime(2027, 1, 15, tzinfo=timezone.utc)
    assert update.check_due(db, now, lambda: {"status": "offline"}) == "offline"
    assert update.check_due(db, now, lambda: {"status": "pending"}) == "pending"


# ---------------------------------------------------------------- command line

def test_run_py_catalog_commands(state, fixture, capsys):
    snapshot, sources, lists = fixture
    folder = snapshot.parent
    assert update.main(["update", "--from-snapshot", str(snapshot), "--sources", str(folder / "sources.json"),
                        "--aggregators", str(folder / "aggregators.json"), "--on", "2027-01-15"]) == 0
    out = capsys.readouterr().out
    assert "DeepSeek V5 Pro" in out and "catalog apply pending/2027-01-15" in out
    assert update.main(["apply"]) == 0 and store.active_ref() == "applied/2027-01-15"
    assert update.main(["rollback"]) == 0 and store.active_ref() == "legacy"
    assert update.main(["status"]) == 0


def test_local_catalog_state_is_never_committed_or_overwritten_by_an_update():
    import run
    text = open(".gitignore", encoding="utf-8").read()
    for path in ("data/catalog/pending/", "data/catalog/applied/", "data/catalog/active.json"):
        assert path in text
        assert run._kept(__import__("pathlib").Path(path.rstrip("/") + ("/x" if path.endswith("/") else "")))


# ---------------------------------------------------------------- Settings → 模型与价格

@pytest.fixture
def settings(tmp_path, monkeypatch, state):
    from streamlit.testing.v1 import AppTest
    from tests.test_pages import APP, open_page, run
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    at = run(AppTest.from_file(APP, default_timeout=120))
    at.reopen = lambda: open_page(at, "Settings")
    at.db_path = tmp_path / "history.sqlite"
    return at.reopen()


def _texts(at):
    return "\n".join(str(e.value) for kind in ("markdown", "caption", "success", "warning") for e in getattr(at, kind))


def _models_table(at):
    return next(frame.value for frame in at.dataframe if "checked_on" in frame.value.columns)


def test_settings_offers_the_update_and_apply_then_rollback_change_the_table(settings, fixture):
    text = _texts(settings)
    assert "正在使用 v3.3 的模型列表" in text and "有 " in text and " 项更新" in text
    assert len(_models_table(settings)) == 8
    next(b for b in settings.button if b.label == "应用").click()
    settings.run()
    text = _texts(settings)
    assert "已应用" in text and "官方页面 2026-12-09 读取" in text
    table = _models_table(settings)
    assert len(table) > 40 and "Claude Opus 5.5" in set(table.iloc[:, 0])
    assert any("下线" in str(note) or "限时价" in str(note) for note in table["note"])
    # A week later the update is prepared in the background; the user sees it and applies it.
    prepare(fixture)
    settings.reopen()
    assert "有 " in _texts(settings)
    next(b for b in settings.button if b.label == "应用").click()
    settings.run()
    assert "DeepSeek V5 Pro" in set(_models_table(settings).iloc[:, 0])
    next(b for b in settings.button if b.label == "回滚到上一个目录版本").click()
    settings.run()
    assert "已回滚" in _texts(settings)
    assert "DeepSeek V5 Pro" not in set(_models_table(settings).iloc[:, 0])


def test_ignoring_an_update_hides_it_and_changes_nothing(settings):
    next(b for b in settings.button if b.label == "忽略这次更新").click()
    settings.run()
    assert " 项更新" not in _texts(settings)
    assert store.active_ref() == "legacy" and len(_models_table(settings)) == 8


def test_weekly_check_toggle_is_saved(settings):
    toggle = next(x for x in settings.toggle if x.label == "每周自动检查官方价格页")
    assert toggle.value is True
    toggle.set_value(False)
    settings.run()
    db = sqlite3.connect(settings.db_path)
    assert update.cadence(db) == "Off"


def test_check_now_without_network_says_which_snapshot_is_in_use(settings, monkeypatch):
    monkeypatch.setattr(update, "run", lambda: {"status": "offline", "bundled": BUNDLED, "bundled_date": "2026-12-09"})
    next(b for b in settings.button if b.label == "立即检查官方价格页").click()
    settings.run()
    assert "2026-12-09" in _texts(settings) and "连不上官方页面" in _texts(settings)


def test_read_only_catalog_check_never_prepares_a_pending_version(fresh, fixture):
    snapshot, sources, lists = fixture
    result = update.run(from_snapshot=snapshot, sources=sources, lists=lists, on=DAY, read_only=True)
    assert result["status"] == "checked" and result["diff"]["changes"]
    assert not (fresh / "pending").exists()
    assert store.active_ref() == BUNDLED


def test_apply_and_rollback_rewrite_the_plan_tiers_and_extension_data(state, fixture, tmp_path, monkeypatch):
    """D5: nobody has to remember to regenerate shared/plan_tiers.json and shared_data.js after a catalog change."""
    from src.catalog import shared_files

    out = tmp_path / "shared"
    out.mkdir()
    monkeypatch.setenv("ROUTER_SHARED_OUT", str(out))
    tiers = out / "plan_tiers.json"
    store.apply(BUNDLED)
    assert tiers.read_text(encoding="utf-8") == shared_files.TIERS_FILE.read_text(encoding="utf-8")
    assert (out / "shared_data.js").read_text(encoding="utf-8") == shared_files.DATA_FILE.read_text(encoding="utf-8")
    prepare(fixture)
    store.apply("pending/2027-01-15")
    assert json.loads(tiers.read_text(encoding="utf-8"))["catalog"] == "applied/2027-01-15"
    store.rollback()
    assert json.loads(tiers.read_text(encoding="utf-8"))["catalog"] == BUNDLED

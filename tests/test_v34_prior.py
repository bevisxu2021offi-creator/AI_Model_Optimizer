"""V3.4 stage 3: the benchmark prior (spec 3), its sources, and the validation that chose it."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.benchmarks import artificial_analysis as aa, prior
from src.i18n import STRINGS
from src.quick_recommend import PRIOR_SOURCE, recommendation

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments/v3_4"


# ---------------------------------------------------------------- the mapping and the prior

def test_percentiles_and_quantile_mapping():
    assert prior.percentiles({"a": 1, "b": 3, "c": 2, "d": None}) == {"a": 0.0, "b": 1.0, "c": 0.5}
    assert prior.percentiles({"a": 5}) == {"a": 0.5}
    reference = prior.reference_quality()["code"]
    assert prior.to_quality("code", 0) == pytest.approx(reference.min())
    assert prior.to_quality("code", 1) == pytest.approx(reference.max())


def test_every_task_type_has_weights_that_sum_to_one_and_a_reason():
    spec = prior.category_map()
    from src.config import CATEGORIES
    assert set(spec["categories"]) == set(CATEGORIES)
    for name, entry in spec["categories"].items():
        assert sum(m["weight"] for m in entry["metrics"]) == pytest.approx(1), name
        assert entry["why"] and isinstance(entry["certain"], bool)


def test_model_map_points_at_entries_that_exist():
    entries = prior.model_map()["catalog"]
    board = prior.sources()["lmarena"]["scores"]["overall"]
    slugs = {m["slug"] for m in prior.sources()["artificial_analysis"]["models"]}
    for model, entry in entries.items():
        assert entry["lmarena"] is None or entry["lmarena"] in board, model
        assert entry["artificial_analysis"] is None or entry["artificial_analysis"] in slugs, model
        for side in ("lmarena", "artificial_analysis"):
            assert (entry[side] is None) == (entry[f"{side}_match"] is None), model


def test_benchmark_prior_marks_what_it_rests_on_and_lowers_confidence_when_it_should():
    models = ("claude-opus-5-5", "gpt-6-luna", "qwen4-max", "deepseek-flash", "gemini-3.1-flash-lite")
    found = prior.benchmark_prior("code", models)
    assert found["deepseek-flash"] is None  # no benchmark lists the build the API serves
    opus, luna = found["claude-opus-5-5"], found["gpt-6-luna"]
    assert opus["prior"] > luna["prior"]
    assert {b["source"] for b in opus["basis"]} == {"lmarena", "artificial_analysis"}
    assert all(b["date"] for b in opus["basis"])
    assert found["qwen4-max"]["reasons"] == ["unvalidated_source"] and found["qwen4-max"]["level"] == "low"
    assert "preview_build" in found["gemini-3.1-flash-lite"]["reasons"]
    knowledge = prior.benchmark_prior("knowledge", ("claude-opus-5-5",))["claude-opus-5-5"]
    assert "no_direct_metric" in knowledge["reasons"]
    chinese = prior.benchmark_prior("code", ("qwen4-max", "claude-opus-5-5"), chinese=True)
    assert "no_chinese_metric" in chinese["qwen4-max"]["reasons"]
    assert "chinese" in [m for b in chinese["claude-opus-5-5"]["basis"] for m in b["metrics"]]


def test_registry_ids_from_v33_resolve_to_catalog_models():
    assert prior.catalog_key("gpt-5.4-mini-2026-03-17") == "gpt-5.4-mini"
    assert prior.catalog_key("qwen3.7-plus-2026-05-26") == "qwen3.7-plus"
    assert prior.catalog_key("not-a-model") is None


# ---------------------------------------------------------------- the recommender

def test_default_prior_is_the_one_the_experiment_chose():
    decision = json.loads((EXP / "prior_compare_summary.json").read_text())["decision"]
    assert PRIOR_SOURCE == decision == "benchmark"


def test_cold_start_card_names_its_benchmark_and_date(tmp_path):
    pick = recommendation(tmp_path / "h.sqlite", "Write a Python function that sums sales by month.")["recommendation"]
    assert pick["confidence_reason"] == "benchmark"
    assert pick["prior_basis"][0]["source"] in ("lmarena", "artificial_analysis") and pick["prior_basis"][0]["date"]
    from src.ui.recommend import _explain
    assert "LMArena" in _explain(pick) or "Artificial Analysis" in _explain(pick)


def test_a_model_no_benchmark_lists_falls_back_to_price_and_says_so(tmp_path):
    result = recommendation(tmp_path / "h.sqlite", "Summarize this article in three bullet points.", choose="mistral-small-2603")
    pick = result["recommendation"]
    assert pick["model"] == "mistral-small-2603" and pick["prior_basis"] == [{"source": "price"}]
    assert pick["confidence"] == "low"
    from src.ui.recommend import _explain
    assert STRINGS["basis.no_benchmark"]["en"].strip() in _explain(pick) or "价格档次" in _explain(pick)


def test_price_prior_is_still_available_for_comparison(tmp_path):
    pick = recommendation(tmp_path / "h.sqlite", "Write a haiku about autumn rain.", prior_source="price")["recommendation"]
    assert pick["prior_basis"] == [{"source": "price"}] and pick["confidence"] == "low"


# ---------------------------------------------------------------- attribution

def test_every_page_credits_both_benchmark_sources():
    for language in ("zh", "en"):
        text = STRINGS["footer.benchmarks"][language]
        assert "LMArena" in text and "CC-BY-4.0" in text and "Artificial Analysis" in text and "artificialanalysis.ai" in text


def test_snapshots_carry_source_license_and_date():
    lm = prior.sources()["lmarena"]
    assert lm["license"] == "CC-BY-4.0" and lm["publish_date"] and "huggingface.co" in lm["source"]
    snapshot = prior.sources()["artificial_analysis"]
    assert snapshot["attribution"].startswith("Artificial Analysis") and snapshot["fetched_at"]
    assert snapshot["tier"] == "free"


# ---------------------------------------------------------------- the Artificial Analysis key

@pytest.fixture
def keychain(monkeypatch):
    stored = {}
    monkeypatch.setattr(aa.keyring, "set_password", lambda s, u, p: stored.__setitem__((s, u), p))
    monkeypatch.setattr(aa.keyring, "get_password", lambda s, u: stored.get((s, u)))
    monkeypatch.setattr(aa.keyring, "delete_password", lambda s, u: stored.pop((s, u)))
    return stored


def test_key_goes_only_to_the_keychain(keychain):
    aa.save_key("  aa_test_key_123  ")
    assert keychain == {(aa.SERVICE, aa.USER): "aa_test_key_123"} and aa.has_key()
    with pytest.raises(ValueError):
        aa.save_key("two words")
    aa.delete_key()
    assert not aa.has_key()


def test_download_pages_through_the_free_list_and_never_echoes_the_key(keychain, monkeypatch):
    aa.save_key("aa_secret")
    monkeypatch.setattr(aa.fetch, "_check", lambda url, agent: None)
    calls = []

    class Response:
        def __init__(self, status, body):
            self.status_code, self._body, self.headers = status, body, {}
            self.ok = status == 200

        def json(self):
            return self._body

    pages = {1: {"tier": "free", "intelligence_index_version": 5, "pagination": {"has_more": True},
                 "data": [{"id": "1", "slug": "m-1", "name": "M 1", "model_creator": {"name": "X"},
                           "evaluations": {"artificial_analysis_intelligence_index": 40}}]},
             2: {"tier": "free", "intelligence_index_version": 5, "pagination": {"has_more": False},
                 "data": [{"id": "2", "slug": "m-2", "name": "M 2", "evaluations": {}}]}}

    def get(url, params, headers, timeout):
        calls.append(headers["x-api-key"])
        return Response(200, pages[params["page"]])
    monkeypatch.setattr(aa.requests, "get", get)
    payload = aa.download(agent="test")
    assert [m["slug"] for m in payload["models"]] == ["m-1", "m-2"] and calls == ["aa_secret", "aa_secret"]
    assert payload["models"][0]["indexes"]["artificial_analysis_intelligence_index"] == 40
    assert "aa_secret" not in json.dumps(payload)
    monkeypatch.setattr(aa.requests, "get", lambda *a, **k: Response(401, {}))
    with pytest.raises(aa.ApiError) as problem:
        aa.download(agent="test")
    assert "aa_secret" not in str(problem.value)


def test_no_key_is_committed_anywhere():
    for path in [*ROOT.glob("data/benchmarks/**/*.json"), *ROOT.glob("src/benchmarks/*.py")]:
        assert "aa_" + "<redacted>" not in path.read_text(), path


# ---------------------------------------------------------------- the validation (spec 3.6)

def test_validation_reports_coverage_and_all_runs():
    summary = json.loads((EXP / "prior_compare_summary.json").read_text())
    assert summary["routerbench"]["models"] == 8 and summary["routerbench"]["errors"] == 40
    assert len(summary["tasks"]) == 4  # 2 priors × 2 priorities, all reported
    assert {"mcnemar_exact_p", "only_benchmark", "only_price"} <= set(summary["paired"]["Balanced"])
    tasks = pd.read_csv(EXP / "tier_tasks.csv")
    assert len(tasks) == 30 and set(tasks.language.value_counts()) == {15}
    tiers = pd.read_csv(EXP / "model_tiers.csv")
    assert set(tiers.tier) == {"strong", "balanced", "light"} and tiers.basis.notna().all()
    runs = pd.read_csv(EXP / "prior_compare_tasks.csv")
    assert len(runs) == 120


def test_settings_saves_the_key_to_the_keychain_and_never_shows_it(tmp_path, monkeypatch, keychain):
    from streamlit.testing.v1 import AppTest
    from tests.test_pages import APP, open_page, run
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = open_page(run(AppTest.from_file(APP, default_timeout=120)), "Settings")
    assert any("LMArena 排行榜" in c.value for c in at.caption)
    field = next(x for x in at.text_input if x.key == "aa-key")
    assert field.proto.type == field.proto.PASSWORD
    field.set_value("aa_from_settings")
    next(b for b in at.button if b.key == "aa-save").click()
    at.run()
    assert keychain[(aa.SERVICE, aa.USER)] == "aa_from_settings"
    shown = "\n".join(str(e.value) for kind in ("caption", "markdown", "success", "text") for e in getattr(at, kind))
    assert "aa_from_settings" not in shown and "已保存" in shown
    from src.collectors.base import database
    with database(tmp_path / "history.sqlite") as db:
        dump = "\n".join(db.iterdump())
    assert "aa_from_settings" not in dump

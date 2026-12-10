"""V3.3 stage B: multilingual kNN predictions, out-of-distribution checks and conformal bounds."""
import numpy as np
import pandas as pd
import pytest

from src.ml import conformal, embedding, knn


def unit(rows):
    rows = np.asarray(rows, dtype=np.float32)
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def test_knn_weights_close_neighbours_more_and_reports_nearest_similarity():
    train = unit([[1, 0, 0], [0.9, 0.1, 0], [0, 1, 0], [0, 0, 1]])
    quality = np.array([[1.0, 0.0], [0.8, 0.2], [0.0, 1.0], [0.5, 0.5]])
    cost = np.array([[1.0, 2.0], [1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    q, c, nearest = knn.knn_predict(train, quality, cost, unit([[1, 0.05, 0]]), k=3)
    assert q.shape == (1, 2) and c.shape == (1, 2)
    # The two close neighbours dominate the far one.
    assert q[0, 0] > 0.75 and q[0, 1] < 0.3
    assert nearest[0] == pytest.approx(float((unit([[1, 0.05, 0]]) @ train[0])[0]), abs=1e-5)
    # k larger than the training set uses every row and stays finite.
    q_all, _, _ = knn.knn_predict(train, quality, cost, unit([[0, 0, 1]]), k=50)
    assert np.isfinite(q_all).all()


def test_knn_exact_match_returns_that_rows_values():
    train = unit([[1, 0], [0, 1]])
    quality = np.array([[0.2, 0.9], [0.7, 0.1]])
    cost = np.array([[1.0, 1.0], [2.0, 2.0]])
    q, c, nearest = knn.knn_predict(train, quality, cost, unit([[0, 1]]), k=2)
    # Weight 1/(0 + 0.01) against 1/(1 + 0.01): the exact match carries about 99% of the weight.
    assert q[0] == pytest.approx([0.7, 0.1], abs=0.01)
    assert nearest[0] == pytest.approx(1.0)


def test_knn_snapshot_round_trip_keeps_predictions(tmp_path):
    rng = np.random.default_rng(0)
    train = unit(rng.normal(size=(40, 8)))
    quality = rng.uniform(size=(40, 3))
    cost = rng.uniform(size=(40, 3)) / 1000
    path = tmp_path / "knn.npz"
    knn.save_snapshot(path, train, quality, cost, ["a", "b", "c"], k=5, ood_threshold=0.4)
    loaded = knn.KnnPredictor(path)
    assert loaded.models == ["a", "b", "c"] and loaded.k == 5 and loaded.ood_threshold == pytest.approx(0.4)
    query = unit(rng.normal(size=(4, 8)))
    expected = knn.knn_predict(train, quality, cost, query, k=5)
    got = loaded.predict_embeddings(query)
    # int8 storage changes similarities only slightly.
    assert np.abs(got[0] - expected[0]).max() < 0.05
    assert np.abs(got[2] - expected[2]).max() < 0.02


def test_conformal_margin_is_the_finite_sample_quantile():
    predicted = pd.DataFrame({"m": np.zeros(9)})
    actual = pd.DataFrame({"m": np.arange(1, 10, dtype=float)})
    # n = 9, alpha = 0.2: rank ceil(10 * 0.8) = 8, the 8th smallest residual.
    assert conformal.margin(predicted, actual, alpha=0.2, side="upper")["m"] == 8
    # Lower side: residuals are predicted - actual = -1..-9, rank 8 is -2, clipped at zero.
    assert conformal.margin(predicted, actual, alpha=0.2, side="lower")["m"] == 0
    # Too few points for the requested coverage: the bound is infinite, not a made-up number.
    assert conformal.margin(predicted, actual, alpha=0.05, side="upper")["m"] == np.inf
    with pytest.raises(ValueError):
        conformal.margin(predicted, actual, alpha=1.5, side="upper")
    with pytest.raises(ValueError):
        conformal.margin(predicted, actual, alpha=0.1, side="middle")


def test_conformal_bounds_cover_exchangeable_data():
    rng = np.random.default_rng(3)
    truth = pd.DataFrame(rng.normal(size=(4000, 2)), columns=["x", "y"])
    guess = truth + rng.normal(scale=0.3, size=truth.shape)
    calibration, held_out = slice(0, 2000), slice(2000, None)
    bounds = conformal.bounds(guess.iloc[calibration], truth.iloc[calibration], guess.iloc[held_out],
                              alpha=0.1, side="upper")
    coverage = (truth.iloc[held_out] <= bounds).to_numpy().mean()
    assert 0.88 <= coverage <= 0.93
    lower = conformal.bounds(guess.iloc[calibration], truth.iloc[calibration], guess.iloc[held_out],
                             alpha=0.1, side="lower")
    assert 0.88 <= (truth.iloc[held_out] >= lower).to_numpy().mean() <= 0.93


def test_embeddings_are_off_in_hosted_mode_and_by_switch(monkeypatch):
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    monkeypatch.delenv("ROUTER_EMBEDDINGS", raising=False)
    assert not embedding.enabled()
    monkeypatch.setenv("ROUTER_EMBEDDINGS", "1")
    assert embedding.enabled()
    monkeypatch.delenv("ROUTER_HOSTED")
    monkeypatch.setenv("ROUTER_EMBEDDINGS", "0")
    assert not embedding.enabled()


def test_encode_returns_none_when_the_encoder_cannot_load(monkeypatch):
    monkeypatch.delenv("ROUTER_HOSTED", raising=False)
    monkeypatch.setenv("ROUTER_EMBEDDINGS", "1")
    monkeypatch.setattr(embedding, "_load", lambda: (_ for _ in ()).throw(OSError("offline")))
    embedding.encoder.cache_clear()
    try:
        assert embedding.encode(["你好"]) is None
    finally:
        embedding.encoder.cache_clear()


# --- The recommendation flow: embedding distance replaces the ASCII-share gate ---------------------------
# The 5-seed comparison (experiments/v3_3/prediction_compare.csv) found that per-prompt predictors (Ridge, kNN)
# rank models worse than the task type's mean, so the ranking keeps the category price prior and the embedding
# only decides whether the prompt is like anything in the benchmark.

ZH_TASK = "用 Python 写一个函数，读取 CSV 文件并按月份汇总销售额。"
EN_TASK = "Write a Python function that sums sales by month."


@pytest.fixture
def tiny_knn(tmp_path, monkeypatch):
    """A 3-prompt kNN snapshot and a switchable fake encoder."""
    from src import quick_recommend
    train = unit(np.eye(3, 8))
    path = tmp_path / "knn.npz"
    knn.save_snapshot(path, train, np.full((3, 2), 0.5), np.full((3, 2), 1e-4), ["a", "b"], k=2, ood_threshold=0.5)
    monkeypatch.setattr(quick_recommend, "knn_predictor", lambda: knn.KnnPredictor(path))
    state = {"vector": train[:1]}
    monkeypatch.setattr(embedding, "encode_ready", lambda texts: (
        None if state["vector"] is None else np.repeat(state["vector"], len(texts), axis=0)))
    return state


def test_chinese_prompt_near_the_benchmark_is_in_distribution(tmp_path, tiny_knn):
    from src.quick_recommend import recommendation
    result = recommendation(tmp_path / "zh.sqlite", ZH_TASK, prior_source="price")
    assert result["evidence_status"] == "matched"
    assert result["nearest_similarity"] == pytest.approx(1.0, abs=0.01)
    assert result["recommendation"]["confidence_reason"] == "prior_only"


def test_prompt_far_from_the_benchmark_says_evidence_is_insufficient(tmp_path, tiny_knn):
    from src.quick_recommend import recommendation
    near = recommendation(tmp_path / "far.sqlite", ZH_TASK, prior_source="price")
    tiny_knn["vector"] = unit([[0, 0, 0, 0, 0, 0, 0, 1]])
    far = recommendation(tmp_path / "far.sqlite", ZH_TASK, prior_source="price")
    assert far["evidence_status"] == "out_of_distribution" and far["nearest_similarity"] < 0.5
    assert far["recommendation"]["confidence"] == "low"
    assert far["recommendation"]["confidence_reason"] == "out_of_distribution"
    # Still a recommendation, from the same prior: distance changes how far to trust it, not the ranking.
    assert far["recommendation"]["model"] == near["recommendation"]["model"]


def test_without_embeddings_only_non_english_prompts_are_flagged(tmp_path, tiny_knn):
    from src.quick_recommend import recommendation
    tiny_knn["vector"] = None
    chinese = recommendation(tmp_path / "off.sqlite", ZH_TASK, prior_source="price")
    assert chinese["evidence_status"] == "embeddings_off"
    assert chinese["recommendation"]["confidence_reason"] == "embeddings_off"
    english = recommendation(tmp_path / "off.sqlite", EN_TASK, prior_source="price")
    assert english["recommendation"]["confidence_reason"] == "prior_only"


def test_every_confidence_reason_has_text_in_both_languages():
    from src.i18n import STRINGS
    for code in ("prior_only", "out_of_distribution", "embeddings_off", "ratings", "public"):
        assert {"zh", "en"} <= set(STRINGS[f"result.conf.{code}"])
    assert "证据不足" in STRINGS["result.conf.out_of_distribution"]["zh"]


# --- 6.2 in the app: the same margin() calibrates the prior's width and the cost reserve ----------------------

def test_prior_margin_is_the_conformal_quantile_of_leave_one_model_out_errors():
    from src.catalog_estimates import prior_margin, prior_residuals
    residuals = prior_residuals()
    assert len(residuals) == 55  # 11 reference models × 5 task types
    zeros = pd.DataFrame({"r": 0.0 * residuals})
    assert prior_margin(0.1) == pytest.approx(conformal.margin(zeros, pd.DataFrame({"r": residuals}), 0.1).r)
    assert prior_margin(0.05) >= prior_margin(0.1) >= prior_margin(0.2)


def test_width_shrinks_with_ratings_from_the_conformal_margin():
    from src.catalog_estimates import combine, prior_margin
    from src.config import CONFORMAL_ALPHA
    _, alone = combine(0.5, prior_margin(CONFORMAL_ALPHA))
    _, rated = combine(0.5, prior_margin(CONFORMAL_ALPHA), observations=20, total=10)
    assert alone == pytest.approx(prior_margin(CONFORMAL_ALPHA))
    assert rated < alone / 2


def _measured(db_path, outputs):
    from src.collectors.base import database, store
    with database(db_path) as db:
        store(db, "Codex", [dict(source_event_id=f"m{i}", timestamp=f"2026-12-01T00:{i:02d}:00Z", model_id="x",
                                 input_tokens=100, output_tokens=output, total_tokens=100 + output,
                                 token_measurement="measured") for i, output in enumerate(outputs)])


def test_cost_reserve_comes_from_your_measured_output_tokens(tmp_path):
    from src.quick_recommend import recommendation
    db = tmp_path / "reserve.sqlite"
    few = recommendation(db, EN_TASK)
    assert few["why"]["reserve"] is None
    assert few["recommendation"]["cost_upper"] == few["recommendation"]["cost"]
    _measured(db, [400 + 100 * i for i in range(19)])  # 400 … 2200 output tokens
    many = recommendation(db, EN_TASK)
    reserve = many["why"]["reserve"]
    assert reserve["records"] == 19 and reserve["alpha"] == pytest.approx(0.1)
    # Residuals output − 500 run −100 … 1700; the ⌈20 × 0.9⌉ = 18th smallest is 1600, so 500 + 1600.
    assert reserve["output_tokens"] == 2100
    assert many["recommendation"]["cost_upper"] > many["recommendation"]["cost"]


def test_budget_check_uses_the_cost_upper_bound(tmp_path):
    from src.quick_recommend import recommendation
    db = tmp_path / "budget.sqlite"
    _measured(db, [20000] * 19)
    reserved = recommendation(db, EN_TASK, priority="Best Quality")
    budget = reserved["recommendation"]["cost"] * 1.01  # covers the estimate, not the reserve
    again = recommendation(db, EN_TASK, priority="Best Quality", budget=budget)
    pick = again["recommendation"]
    assert pick["cost_upper"] <= budget or again["relaxed"] in {"budget", "budget_and_quality"}
    assert pick["model"] != reserved["recommendation"]["model"] or again["relaxed"]


# --- B2: one calibration function for the app's cost reserve and quality lower bound ----------------------

def test_app_margins_come_from_stored_calibration_residuals(tmp_path):
    models = ["a", "b"]
    path = tmp_path / "conformal.npz"
    cost = np.column_stack([np.arange(1, 10), np.arange(1, 10) * 2]).astype(float)
    np.savez(path, models=np.array(models), ridge_cost=cost, ridge_quality=cost / 100,
             knn_cost=cost, knn_quality=cost / 100)
    cost_margin, quality_margin = conformal.app_margins("Text ridge", 0.2, path)
    assert cost_margin.to_dict() == {"a": 8, "b": 16}
    assert quality_margin.to_dict() == pytest.approx({"a": 0.08, "b": 0.16})
    looser, _ = conformal.app_margins("Text ridge", 0.5, path)
    assert (looser <= cost_margin).all()


def test_shipped_calibration_covers_every_benchmark_model():
    from src.ml.prediction import PromptPredictor
    for name in ("Text ridge", "Embedding kNN"):
        cost_margin, quality_margin = conformal.app_margins(name, 0.10)
        assert sorted(cost_margin.index) == sorted(PromptPredictor().models)
        assert np.isfinite(cost_margin).all() and (cost_margin >= 0).all()
        assert ((quality_margin >= 0) & (quality_margin <= 1)).all()


def test_batch_page_offers_conformal_and_legacy_reserves(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    from pathlib import Path
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=120)
    at.run()
    from src import frame
    at.switch_page(frame.FILES["Batch Optimization"]).run()
    next(r for r in at.radio if r.label == "Evidence used for estimates").set_value("RouterBench text ML").run()
    reserve = next(s for s in at.selectbox if s.label == "Cost reserve")
    assert reserve.options == ["None", "Conformal bound (coverage 1 − α)", "V3.2 empirical quantile (0.90)"]
    reserve.set_value("Conformal").run()
    alpha = next(s for s in at.slider if s.label.startswith("Miss rate α"))
    assert alpha.value == pytest.approx(0.10)
    at.text_area[0].set_value("What is 17 * 23?\nWrite a haiku about autumn.").run()
    next(b for b in at.button if b.label == "Optimize assignments").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert "α = 0.10" in " ".join(x.value for x in [*at.success, *at.caption])
    # The quality lower bound is usually too conservative for 0/1 benchmark scores: infeasible, but no crash.
    next(c for c in at.checkbox if c.label.startswith("Use the conformal quality lower bound")).check().run()
    next(b for b in at.button if b.label == "Optimize assignments").click().run()
    assert not at.exception
    next(s for s in at.selectbox if s.label == "Cost reserve").set_value("V3.2").run()
    next(b for b in at.button if b.label == "Optimize assignments").click().run()
    assert not at.exception


def test_a_recommendation_never_waits_for_the_model_to_load(monkeypatch):
    calls = []
    monkeypatch.setenv("ROUTER_EMBEDDINGS", "1")
    monkeypatch.setattr(embedding, "ready", lambda: False)
    monkeypatch.setattr(embedding, "warm", lambda: calls.append("warm"))
    monkeypatch.setattr(embedding, "encode", lambda texts, batch_size=64: pytest.fail("must not block"))
    assert embedding.encode_ready(["你好"]) is None
    assert calls == ["warm"]


def test_opening_the_app_never_downloads_the_matching_model(monkeypatch):
    """D8: with no model on disk, the automatic warm-up does nothing; only a click (retry=True) downloads."""
    from src.ml import embedding
    monkeypatch.setenv("ROUTER_EMBEDDINGS", "1")
    monkeypatch.setattr(embedding.files, "installed", lambda: False)
    monkeypatch.setattr(embedding.files, "adopt_cache", lambda: False)
    monkeypatch.setattr(embedding, "ready", lambda: False)
    monkeypatch.setattr(embedding, "_warming", {"thread": None})
    started = []
    monkeypatch.setattr(embedding, "_install_and_load", lambda choice=None: started.append(choice))
    embedding.warm()
    embedding.encode_ready(["你好"])
    assert embedding._warming["thread"] is None and started == []
    embedding.warm("modelscope", retry=True)
    embedding._warming["thread"].join(5)
    assert started == ["modelscope"]

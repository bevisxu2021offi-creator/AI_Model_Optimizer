"""The benchmark prior (V3.4 spec 3): a model's starting quality from public benchmarks instead of its price.

For a task type, shared/category_benchmarks.json names the metrics (LMArena category ratings, the Artificial
Analysis Intelligence Index) and their weights. Each metric is turned into a percentile within today's catalog
(only models that have the metric), the percentiles are averaged with the weights of the metrics a model has,
and the percentile is mapped onto the task type's RouterBench quality distribution (quantile normalisation), so
the prior lives on the same scale as the quality floor and the ratings.

Width (how far off the prior may be): the split-conformal margin of the same mapping on RouterBench, leaving one
of the 8 RouterBench models that LMArena rated out at a time (experiments/v3_4/prior_compare.py), plus half the
disagreement between the two sources when a model has both. Artificial Analysis has no current score for any
RouterBench model, so its part cannot be checked there: a model known only from Artificial Analysis gets one
confidence level less. So do task types without a direct metric (certain=false), Chinese prompts for models with
no Chinese rating, and models matched to a preview build. The price prior stays only as the last resort for
models no benchmark lists, and the card says so.
"""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from src.benchmarks import artificial_analysis, lmarena
from src.catalog_estimates import confidence
from src.config import CONFORMAL_ALPHA, TRAINING_STATS_PATH
from src.ml.conformal import margin

ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT / "shared/category_benchmarks.json"
MODEL_MAP = ROOT / "data/benchmarks/model_map.json"
ROUTERBENCH_LMARENA = ROOT / "data/benchmarks/lmarena_routerbench_2026-10-15.json"
LEVELS = ("low", "medium", "high")


@lru_cache(maxsize=1)
def category_map():
    return json.loads(MAP_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def model_map():
    return json.loads(MODEL_MAP.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def sources():
    """{"lmarena": shipped snapshot, "artificial_analysis": this computer's own download or None}."""
    aa = artificial_analysis.latest_snapshot()
    return {"lmarena": lmarena.latest_snapshot(), "artificial_analysis": aa}


@lru_cache(maxsize=1)
def reference_quality():
    """{category: sorted RouterBench mean qualities of its 11 models}."""
    stats = pd.read_csv(TRAINING_STATS_PATH)
    return {c: np.sort(rows.quality.to_numpy(float)) for c, rows in stats.groupby("task_category")}


def percentiles(values):
    """{key: percentile in [0, 1]} by average rank; a single value sits at 0.5."""
    keys = [k for k, v in values.items() if v is not None and np.isfinite(v)]
    if not keys:
        return {}
    if len(keys) == 1:
        return {keys[0]: 0.5}
    ranks = pd.Series({k: values[k] for k in keys}).rank(method="average")
    return {k: float((ranks[k] - 1) / (len(keys) - 1)) for k in keys}


def to_quality(category, p, reference=None):
    reference = reference_quality()[category] if reference is None else reference
    return float(np.quantile(reference, p))


def raw_scores(source, metric, models, snapshot=None):
    """{catalog model: score or None} for one metric, through data/benchmarks/model_map.json."""
    entries = model_map()["catalog"]
    snapshot = snapshot if snapshot is not None else sources()[source]
    if snapshot is None:
        return {m: None for m in models}
    if source == "lmarena":
        table = snapshot["scores"].get(metric, {})
        return {m: (table.get(entries.get(m, {}).get("lmarena")) or {}).get("rating") for m in models}
    by_slug = {x["slug"]: x for x in snapshot["models"]}
    return {m: (by_slug.get(entries.get(m, {}).get("artificial_analysis")) or {}).get("indexes", {}).get(metric)
            for m in models}


@lru_cache(maxsize=4)
def routerbench_errors():
    """|RouterBench quality − benchmark prior| for each (task type, model), leave-one-model-out, and the same for
    the price prior on the same models. Only the 8 RouterBench models LMArena rated can be used."""
    stats = pd.read_csv(TRAINING_STATS_PATH)
    board = json.loads(ROUTERBENCH_LMARENA.read_text(encoding="utf-8"))["scores"]
    names = model_map()["routerbench"]["models"]
    rows = []
    for category, spec in category_map()["categories"].items():
        metric = next(m["metric"] for m in spec["metrics"] if m["source"] == "lmarena")
        part = stats[stats.task_category == category].copy()
        part["rating"] = [(board.get(metric, {}).get(names.get(m) or "") or {}).get("rating") for m in part.model_id]
        part = part.dropna(subset=["rating"]).reset_index(drop=True)
        for i in range(len(part)):
            rest = part.drop(index=i)
            p = percentiles(dict(zip(part.model_id, part.rating)))[part.model_id[i]]
            bench = to_quality(category, p, np.sort(rest.quality.to_numpy(float)))
            x, y = np.log10(rest.cost.to_numpy(float)), rest.quality.to_numpy(float)
            slope, _ = np.polyfit(x, y, 1)
            price = y.mean() + slope * (np.log10(part.cost[i]) - x.mean())
            rows.append({"task_category": category, "model_id": part.model_id[i], "metric": metric,
                         "quality": part.quality[i], "benchmark_prior": bench, "price_prior": float(price),
                         "benchmark_error": abs(part.quality[i] - bench), "price_error": abs(part.quality[i] - price)})
    return pd.DataFrame(rows)


@lru_cache(maxsize=8)
def benchmark_margin(alpha=CONFORMAL_ALPHA):
    errors = routerbench_errors().benchmark_error
    return float(margin(pd.DataFrame({"r": 0.0 * errors}), pd.DataFrame({"r": errors}), alpha)["r"])


def _lower(level, steps):
    return LEVELS[max(0, LEVELS.index(level) - steps)]


def benchmark_prior(category, models, chinese=False, alpha=CONFORMAL_ALPHA, snapshots=None):
    """{model: estimate or None}. estimate: prior, width, level (confidence before ratings), basis (sources and
    dates for the card), reasons (why confidence was lowered). None: no benchmark lists the model."""
    spec = category_map()["categories"][category]
    snapshots = snapshots or sources()
    metrics = list(spec["metrics"])
    if chinese:
        zh = category_map()["chinese"]
        metrics = [dict(m, weight=m["weight"] * (1 - zh["weight"])) for m in metrics] + [dict(zh["metric"], weight=zh["weight"])]
    per_metric = {}
    for m in metrics:
        scores = raw_scores(m["source"], m["metric"], models, snapshots.get(m["source"]))
        per_metric[(m["source"], m["metric"])] = (m["weight"], percentiles(scores))
    entries = model_map()["catalog"]
    base_margin = benchmark_margin(alpha)
    out = {}
    for model in models:
        have = {key: (w, ps[model]) for key, (w, ps) in per_metric.items() if model in ps}
        if not have:
            out[model] = None
            continue
        total = sum(w for w, _ in have.values())
        p = sum(w * q for w, q in have.values()) / total
        by_source = {}
        for (source, _), (w, q) in have.items():
            by_source.setdefault(source, []).append((w, q))
        source_q = {s: to_quality(category, sum(w * q for w, q in v) / sum(w for w, _ in v)) for s, v in by_source.items()}
        spread = abs(source_q["lmarena"] - source_q["artificial_analysis"]) if len(source_q) == 2 else 0.0
        width = base_margin + spread / 2
        reasons, steps = [], 0
        if not spec["certain"]:
            reasons.append("no_direct_metric")
        if chinese and ("lmarena", "chinese") not in have:
            reasons.append("no_chinese_metric")
        if "lmarena" not in by_source:
            reasons.append("unvalidated_source")
        entry = entries.get(model, {})
        if "preview" in (entry.get("lmarena_match"), entry.get("artificial_analysis_match")):
            reasons.append("preview_build")
        steps = len(reasons)
        if confidence(width) != confidence(base_margin):
            reasons.append("sources_disagree")  # shown on the card; the wider range already lowers the level
        basis = []
        for source in by_source:
            snap = snapshots[source]
            day = snap.get("publish_date") or (snap.get("fetched_at") or "")[:10]
            names = sorted({metric for (s, metric) in have if s == source})
            basis.append({"source": source, "metrics": names, "date": day})
        out[model] = {"prior": to_quality(category, p), "percentile": p, "width": width,
                      "level": _lower(confidence(width), steps), "basis": basis, "reasons": reasons}
    return out


@lru_cache(maxsize=256)
def catalog_key(model_id):
    """The catalog id for a registry id: itself, or the catalog model that lists it as an alias (v3.3 ids)."""
    entries = model_map()["catalog"]
    if model_id in entries:
        return model_id
    from src.catalog import store
    for ref in sorted(store.bundled_dir().glob("*/catalog.json"))[-1:]:
        for record in json.loads(ref.read_text(encoding="utf-8"))["models"]:
            if model_id in record.get("aliases", []) and record["model_id"] in entries:
                return record["model_id"]
    return None

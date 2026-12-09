"""V3.4 stage 3 validation: price prior vs benchmark prior (spec 3.6).

A. RouterBench holdout: for each task type, leave one RouterBench model out, predict its mean quality from the
   other models with each prior, and compare the absolute errors. Only models both priors cover can be used:
   LMArena rated 8 of the 11 RouterBench models (no Claude 1 / 2 / Instant); Artificial Analysis has no current
   Intelligence Index for any of them, so this part checks only the LMArena half of the benchmark prior.
B. 30 hand-labelled tasks (tier_tasks.csv, Chinese and English): recommend from today's catalog (bundled
   2026-12-09 version) with each prior and check whether the recommended model's tier (model_tiers.csv, from each
   vendor's own description) is one the label accepts.

Decision rule, fixed before the run: use the benchmark prior if, with the Balanced priority, it recommends an
acceptable tier for more of the 30 tasks than the price prior, and its RouterBench mean absolute error is not
worse by more than 0.01. Otherwise keep the price prior. Every run is reported; nothing is re-run to pick seeds.

    ROUTER_EMBEDDINGS=0 .venv/bin/python experiments/v3_4/prior_compare.py
    ROUTER_EMBEDDINGS=0 .venv/bin/python experiments/v3_4/prior_compare.py --tasks tier_tasks_holdout.csv --out holdout

Stage 4 (run 3 and the held-out run) adds task demand to the ranking; --out writes into a sub-folder so the
earlier runs stay as they were.
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ROUTER_EMBEDDINGS", "0")
os.environ["ROUTER_CATALOG_DIR"] = tempfile.mkdtemp(prefix="prior-compare-")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import binom, spearmanr  # noqa: E402

from src.benchmarks import prior  # noqa: E402
from src.catalog import store  # noqa: E402
from src.quick_recommend import recommendation  # noqa: E402

OUT = Path(__file__).resolve().parent
DAY = date(2026, 12, 9)
SEED = 20261209
BOOTSTRAP = 5000


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (float(centre - half), float(centre + half))


def routerbench():
    errors = prior.routerbench_errors()
    errors.to_csv(OUT / "prior_compare_routerbench.csv", index=False)
    stats = pd.read_csv(ROOT / "data/processed/training_category_statistics.csv")
    board = json.loads(prior.ROUTERBENCH_LMARENA.read_text())["scores"]
    names = prior.model_map()["routerbench"]["models"]
    by_type = []
    for category, part in errors.groupby("task_category"):
        rows = stats[(stats.task_category == category) & stats.model_id.isin(part.model_id)]
        rating = [board[part.metric.iloc[0]][names[m]]["rating"] for m in rows.model_id]
        by_type.append({"task_category": category, "metric": part.metric.iloc[0], "models": len(part),
                        "benchmark_mae": part.benchmark_error.mean(), "price_mae": part.price_error.mean(),
                        "spearman_rating_quality": spearmanr(rating, rows.quality).statistic,
                        "spearman_price_quality": spearmanr(rows.cost, rows.quality).statistic})
    rng = np.random.default_rng(SEED)
    models = errors.model_id.unique()
    diffs = []
    for _ in range(BOOTSTRAP):  # resample models (their errors across task types are not independent)
        pick = rng.choice(models, len(models))
        sample = pd.concat([errors[errors.model_id == m] for m in pick])
        diffs.append(sample.benchmark_error.mean() - sample.price_error.mean())
    return {"models": int(len(models)), "errors": int(len(errors)),
            "benchmark_mae": float(errors.benchmark_error.mean()), "price_mae": float(errors.price_error.mean()),
            "difference": float(errors.benchmark_error.mean() - errors.price_error.mean()),
            "difference_ci95": [float(np.quantile(diffs, .025)), float(np.quantile(diffs, .975))],
            "bootstrap": BOOTSTRAP, "seed": SEED, "by_task_type": by_type}


def tasks(task_file="tier_tasks.csv", out=None):
    out = out or OUT
    labels = pd.read_csv(OUT / task_file)
    tiers = pd.read_csv(OUT / "model_tiers.csv").set_index("model_id").tier
    registry = store.registry_frame(store.load("bundled/2026-12-09"), DAY)
    order = {"light": 0, "balanced": 1, "strong": 2}
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        for source in ("price", "benchmark"):
            for priority in ("Balanced", "Best Quality"):
                for task in labels.itertuples():
                    db = Path(folder) / f"{source}-{priority}-{task.id}.sqlite"
                    result = recommendation(db, task.task, priority=priority, prior_source=source, registry=registry)
                    choice = result["recommendation"]
                    model = registry.at[choice["model"], "catalog_model_id"]
                    tier = tiers.get(model)
                    accepted = task.acceptable_tiers.split("|")
                    rows.append({"prior": source, "priority": priority, "id": task.id, "language": task.language,
                                 "category": result["category"], "demand": result.get("demand"), "model": model, "tier": tier,
                                 "acceptable": task.acceptable_tiers, "hit": tier in accepted,
                                 "direction": "ok" if tier in accepted else
                                 ("over" if order[tier] > max(order[a] for a in accepted) else "under"),
                                 "cost_per_task": choice["cost"], "confidence": choice["confidence"],
                                 "basis": "+".join(b["source"] for b in choice.get("prior_basis", [])),
                                 "task": task.task})
    frame = pd.DataFrame(rows)
    frame.to_csv(out / "prior_compare_tasks.csv", index=False)
    summary = []
    for (source, priority), part in frame.groupby(["prior", "priority"]):
        hits = int(part.hit.sum())
        summary.append({"prior": source, "priority": priority, "tasks": len(part), "acceptable": hits,
                        "acceptable_ci95": wilson(hits, len(part)), "over": int((part.direction == "over").sum()),
                        "under": int((part.direction == "under").sum()),
                        "zh_acceptable": int(part[part.language == "zh"].hit.sum()),
                        "en_acceptable": int(part[part.language == "en"].hit.sum()),
                        "median_cost": float(part.cost_per_task.median()),
                        "confidence": part.confidence.value_counts().to_dict()})
    paired = {}
    for priority, part in frame.groupby("priority"):
        wide = part.pivot(index="id", columns="prior", values="hit")
        only_b, only_p = int((~wide.price & wide.benchmark).sum()), int((wide.price & ~wide.benchmark).sum())
        discordant = only_b + only_p
        # exact two-sided McNemar test: under "no difference" the discordant tasks split 50/50
        p_value = min(1.0, 2 * binom.cdf(min(only_b, only_p), discordant, 0.5)) if discordant else 1.0
        paired[priority] = {"both": int((wide.price & wide.benchmark).sum()), "only_benchmark": only_b,
                            "only_price": only_p, "neither": int((~wide.price & ~wide.benchmark).sum()),
                            "mcnemar_exact_p": float(p_value),
                            "same_model_for_every_task_of_a_type": bool(
                                part.groupby(["prior", "category"]).model.nunique().max() == 1)}
    return summary, paired


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="tier_tasks.csv")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    out = OUT / args.out if args.out else OUT
    out.mkdir(exist_ok=True)
    a = routerbench()
    b, paired = tasks(args.tasks, out)
    balanced = {row["prior"]: row["acceptable"] for row in b if row["priority"] == "Balanced"}
    adopt = balanced["benchmark"] > balanced["price"] and a["difference"] <= 0.01
    result = {"routerbench": a, "tasks": b, "paired": paired,
              "decision": "benchmark" if adopt else "price",
              "rule": "benchmark if Balanced acceptable(benchmark) > acceptable(price) and RouterBench MAE "
                      "difference <= 0.01, else price",
              "task_file": args.tasks, "sources": {"lmarena": prior.sources()["lmarena"]["publish_date"],
                          "artificial_analysis": (prior.sources()["artificial_analysis"] or {}).get("fetched_at")}}
    (out / "prior_compare_summary.json").write_text(json.dumps(result, indent=1, ensure_ascii=False, default=float) + "\n")
    print(json.dumps(result, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()

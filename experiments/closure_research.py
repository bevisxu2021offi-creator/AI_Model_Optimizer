"""Two supplementary analyses. Historical test labels reach only post-decision evaluation."""
import argparse
import json
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.run_v3 import OUT, load_data, rolling_batches
from src.ml.prediction import PromptPredictor
from src.optimizer import solve_assignment


def ablation():
    tasks, prompts, (train, _, test), actual_quality, actual_cost = load_data()
    _, raw_quality, raw_cost = PromptPredictor().predict(prompts.loc[test])
    models = list(actual_quality.columns)
    mlq = pd.DataFrame(raw_quality, index=test, columns=models, dtype=float)
    mlc = pd.DataFrame(raw_cost, index=test, columns=models)
    categories = tasks.task_category
    baseq = actual_quality.loc[train].groupby(categories.loc[train]).mean()
    basec = actual_cost.loc[train].groupby(categories.loc[train]).mean()
    margin = pd.Series(json.loads((OUT / "robustness.json").read_text())["cost_margin"])
    budgets = (pd.read_csv(OUT / "routing.csv").query("floor == .10 and multiplier == 1.5")
               .groupby("batch").budget.first())
    methods = {
        "Category IP": (False, False, False),
        "ML IP": (True, False, False),
        "Category IP + feedback": (False, True, False),
        "ML IP + feedback": (True, True, False),
        "ML IP + feedback + reserve": (True, True, True),
    }
    counts = {method: {} for method in methods}
    preferences = pd.Series(np.random.default_rng(10).uniform(-.22, .22, len(models)), index=models)
    rows = []
    for batch, ids in rolling_batches(test):
        cats = categories.loc[ids]
        cap = dict.fromkeys(models, len(ids) // 2)
        for method, (ml, learn, reserve) in methods.items():
            history = counts[method]
            q = mlq.loc[ids].copy() if ml else baseq.reindex(cats).set_axis(ids)
            c = mlc.loc[ids].copy() if ml else basec.reindex(cats).set_axis(ids)
            if reserve:
                c = c.add(margin, axis=1)
            if learn:
                for cat, group in cats.groupby(cats):
                    sums, weights = zip(*(history.get((cat, model), (0., 0.)) for model in models))
                    q.loc[group.index] = (8 * q.loc[group.index] + np.array(sums)) / (8 + np.array(weights))
            result = solve_assignment(ids, q, c, budgets.at[batch], .1, cap, "quality", time_limit=.35)
            row = dict(batch=batch, method=method, status=result.status, feasible=bool(result.assignments))
            if result.assignments:
                observed, cost = [], 0.
                for task, model in result.assignments.items():
                    score = np.clip(actual_quality.at[task, model]
                                    + preferences.at[model] * (1 if batch < 10 else -1), 0, 1)
                    observed.append(score)
                    cost += actual_cost.at[task, model]
                    if learn:
                        key = (cats.at[task], model)
                        total, weight = history.get(key, (0., 0.))
                        history[key] = (total + score, weight + 1)
                row.update(simulated_quality=np.mean(observed), actual_cost=cost,
                           actual_budget_violation=cost > budgets.at[batch])
            rows.append(row)
            # Only this policy's completed executions feed its next batch.
            counts[method] = {key: (.75 * a, .75 * b) for key, (a, b) in history.items()}
    pd.DataFrame(rows).to_csv(OUT / "closure_ablation.csv", index=False)


def token_audit(path):
    rows = []
    with tarfile.open(path, "r|gz") as archive:
        try:
            for file in archive:
                if not file.isfile() or not file.name.endswith(".json") or file.size > 20_000_000:
                    continue
                item = json.load(archive.extractfile(file))
                for record in item["records"]:
                    text = record.get("prompt")
                    a, b = record.get("prompt_tokens"), record.get("completion_tokens")
                    if not isinstance(text, str) or type(a) is not int or type(b) is not int:
                        continue
                    byte_prediction = (len(text.encode("utf-8")) + 3) // 4
                    rows.extend([(item["model_name"], "Input: bytes/4", a, byte_prediction),
                                 (item["model_name"], "Input: characters/4", a, (len(text)+3)//4),
                                 (item["model_name"], "Output: fixed planning assumption", b, 500)])
        except (EOFError, tarfile.ReadError):
            pass
    scores = pd.DataFrame(rows, columns=["model", "method", "recorded", "estimated"])
    if scores.empty:
        raise ValueError("The archive had no complete token-labeled records.")
    scores["absolute_error"] = (scores.estimated - scores.recorded).abs()
    scores["squared_error"] = scores.absolute_error.pow(2)
    scores["underestimated"] = scores.estimated < scores.recorded
    summary = scores.groupby(["method", "model"], as_index=False).agg(
        records=("recorded", "count"), mae=("absolute_error", "mean"),
        mse=("squared_error", "mean"), under_rate=("underestimated", "mean"))
    summary["rmse"] = summary.pop("mse").pow(.5)
    summary.to_csv(OUT / "closure_token_metrics.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-prefix", type=Path)
    args = parser.parse_args()
    if args.archive_prefix:
        token_audit(args.archive_prefix)
    ablation()

"""B1: Ridge vs multilingual-embedding kNN vs category mean, over 5 seeded splits, with bootstrap 95% CIs.

Run:  python experiments/v3_3/prediction_compare.py      (writes into experiments/v3_3/, never experiments/v3/)

Decision rule, fixed before the first run:
    kNN becomes the default predictor only if, on the VALIDATION split of every one of the 5 seeds,
    the paired bootstrap 95% CI of (kNN − Ridge) quality MAE lies entirely below 0, and the CI of
    (kNN − Ridge) quality Spearman never lies entirely below 0 (kNN is not significantly worse at ranking).
    Otherwise Ridge stays the default. Every seed is reported; none is dropped.

Each seed re-splits the prompts 70/15/15 by normalised text. Ridge uses the V3 recipe (hashed character
TF-IDF + prompt shape, alpha 2 for quality, 1 for log cost). kNN chooses k on the validation split by quality
MAE. "Category mean" uses each task's labelled benchmark category (as in V3), so it is an optimistic baseline.
Routing reuses V3's batch design: 20 batches of 150 test tasks, floors 0.10/0.25/0.50/0.55, budgets
0.8–3 × a reference minimum. The reference is the category-mean plan's minimum cost, shared by all methods.
"""
import json
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

from common import OUT, SEEDS, bootstrap_ci, embeddings, load_data, paired_ci, per_task, seeded_split
from experiments.run_v3 import FACTORS, FLOORS, rolling_batches
from src.ml.knn import neighbours, weighted
from src.ml.prediction import features, text_counts
from src.optimizer import solve_assignment

K_GRID = (5, 10, 20, 50, 100, 200)
METHODS = ("Category mean", "Text ridge", "Embedding kNN")


def ridge_predictions(prompts, train, others, quality, costs):
    texts = prompts.loc[train].tolist()
    counts = text_counts(texts)
    idf = (1 + np.log((1 + len(train)) / (1 + np.asarray((counts > 0).sum(0)).ravel()))).astype("float32")
    design = features(texts, counts, idf)
    ridge_q = Ridge(alpha=2, solver="lsqr").fit(design, quality.loc[train])
    ridge_c = Ridge(alpha=1, solver="lsqr").fit(design, np.log1p(10000 * costs.loc[train]))
    out = {}
    for name, ids in others.items():
        texts = prompts.loc[ids].tolist()
        x = features(texts, text_counts(texts), idf)
        out[name] = (ridge_q.predict(x).clip(0, 1),
                     np.maximum(0, np.expm1(np.clip(ridge_c.predict(x), 0, 15))) / 10000)
    return out


def knn_predictions(vectors, position, train, others, quality, costs):
    base = vectors[position[train]]
    q_train = quality.loc[train].to_numpy(np.float32)
    c_train = costs.loc[train].to_numpy(np.float64)
    neighbour = {name: neighbours(base, vectors[position[ids]], max(K_GRID)) for name, ids in others.items()}
    truth = quality.loc[others["validation"]].to_numpy()
    scores = {}
    for k in K_GRID:
        q, _ = weighted(*neighbour["validation"], q_train, c_train, k)
        scores[k] = per_task(q, truth)[0].mean()
    best = min(scores, key=scores.get)
    out = {name: weighted(*neighbour[name], q_train, c_train, best) for name in others}
    nearest = {name: neighbour[name][1][:, 0] for name in others}
    return out, best, scores, nearest


def category_predictions(tasks, train, others, quality, costs):
    labels = tasks.loc[train, "task_category"]
    mean_q, mean_c = quality.loc[train].groupby(labels).mean(), costs.loc[train].groupby(labels).mean()
    return {name: (mean_q.reindex(tasks.loc[ids, "task_category"]).to_numpy(),
                   mean_c.reindex(tasks.loc[ids, "task_category"]).to_numpy()) for name, ids in others.items()}


def routing(ids, plans, quality, costs, seed):
    rows = []
    for batch, members in rolling_batches(ids):
        members = list(members)
        frames = {name: (pd.DataFrame(q, index=ids, columns=quality.columns).loc[members],
                         pd.DataFrame(c, index=ids, columns=quality.columns).loc[members])
                  for name, (q, c) in plans.items()}
        cap = dict.fromkeys(quality.columns, len(members) // 2)
        for floor in FLOORS:
            reference = solve_assignment(members, *frames["Category mean"], None, floor, cap)
            if reference.cost is None:
                rows.append(dict(seed=seed, batch=batch, floor=floor, method="Reference minimum", feasible=False))
                continue
            for factor in FACTORS:
                budget = reference.cost * factor
                for name, (q, c) in frames.items():
                    result = solve_assignment(members, q, c, budget, floor, cap, "quality", time_limit=.15)
                    row = dict(seed=seed, batch=batch, floor=floor, multiplier=factor, method=name,
                               feasible=bool(result.assignments))
                    if result.assignments:
                        chosen = result.assignments.items()
                        actual_cost = sum(costs.at[t, m] for t, m in chosen)
                        observed = np.array([quality.at[t, m] for t, m in chosen])
                        row.update(actual_quality=observed.mean(), actual_cost=actual_cost, budget=budget,
                                   budget_violation=int(actual_cost > budget + 1e-12),
                                   below_floor=float((observed < floor).mean()))
                    rows.append(row)
    return rows


def main():
    start = time.perf_counter()
    tasks, prompts, fixed, quality, costs = load_data()
    vectors = embeddings(prompts.tolist())
    position = pd.Series(np.arange(len(prompts)), index=prompts.index)
    print(f"Embeddings ready: {vectors.shape} after {time.perf_counter() - start:.0f}s")
    metric_rows, diff_rows, k_rows, route_rows, nearest_rows = [], [], [], [], []
    for seed in SEEDS:
        train, val, test = seeded_split(prompts, seed)
        others = {"validation": val, "test": test}
        predictions = {
            "Category mean": category_predictions(tasks, train, others, quality, costs),
            "Text ridge": ridge_predictions(prompts, train, others, quality, costs),
        }
        knn_out, best_k, k_scores, nearest = knn_predictions(vectors, position, train, others, quality, costs)
        predictions["Embedding kNN"] = knn_out
        k_rows += [dict(seed=seed, k=k, validation_quality_mae=v, selected=k == best_k) for k, v in k_scores.items()]
        for split, ids in others.items():
            nearest_rows += [dict(seed=seed, split=split, nearest_similarity=v) for v in nearest[split]]
            truth_q, truth_c = quality.loc[ids].to_numpy(), costs.loc[ids].to_numpy()
            per = {}
            for method in METHODS:
                q, c = predictions[method][split]
                mae, rho, top = per_task(q, truth_q)
                cost_mae = np.abs(c - truth_c).mean(axis=1)
                per[method] = dict(quality_mae=mae, quality_spearman=rho, top_choice_quality=top, cost_mae=cost_mae)
                for metric, values in per[method].items():
                    mean, low, high = bootstrap_ci(values, seed)
                    metric_rows.append(dict(seed=seed, split=split, method=method, metric=metric, tasks=len(ids),
                                            k=best_k if method == "Embedding kNN" else None,
                                            mean=mean, ci_low=low, ci_high=high))
            for metric in per["Text ridge"]:
                mean, low, high = paired_ci(per["Embedding kNN"][metric], per["Text ridge"][metric], seed)
                diff_rows.append(dict(seed=seed, split=split, metric=metric, comparison="kNN − Ridge",
                                      mean=mean, ci_low=low, ci_high=high))
        route_rows += routing(test, predictions_for(predictions, "test"), quality, costs, seed)
        print(f"seed {seed}: k={best_k}, {time.perf_counter() - start:.0f}s")
    metrics, diffs = pd.DataFrame(metric_rows), pd.DataFrame(diff_rows)
    routes = pd.DataFrame(route_rows)
    metrics.to_csv(OUT / "prediction_compare.csv", index=False)
    diffs.to_csv(OUT / "prediction_differences.csv", index=False)
    pd.DataFrame(k_rows).to_csv(OUT / "knn_k_selection.csv", index=False)
    routes.to_csv(OUT / "routing_compare.csv", index=False)
    nearest = pd.DataFrame(nearest_rows)
    nearest.groupby(["seed", "split"]).nearest_similarity.describe(percentiles=[.01, .05, .5]).to_csv(
        OUT / "nearest_similarity.csv")
    decision = decide(diffs)
    (OUT / "prediction_decision.json").write_text(json.dumps(decision, indent=2, ensure_ascii=False) + "\n")
    plot(metrics, routes)
    print(json.dumps(decision, indent=2, ensure_ascii=False))
    print(f"Finished in {time.perf_counter() - start:.0f}s")


def predictions_for(predictions, split):
    return {method: predictions[method][split] for method in METHODS}


def decide(diffs):
    val = diffs[diffs.split.eq("validation")]
    mae = val[val.metric.eq("quality_mae")]
    rho = val[val.metric.eq("quality_spearman")]
    better = bool((mae.ci_high < 0).all())
    not_worse = bool(~(rho.ci_high < 0).any())
    return dict(rule="kNN default only if validation quality-MAE CI(kNN − Ridge) < 0 in all 5 seeds and "
                     "quality-Spearman CI(kNN − Ridge) is never entirely below 0",
                seeds=len(mae), mae_significantly_better_seeds=int((mae.ci_high < 0).sum()),
                spearman_significantly_worse_seeds=int((rho.ci_high < 0).sum()),
                default="Embedding kNN" if better and not_worse else "Text ridge")


def plot(metrics, routes):
    test = metrics[metrics.split.eq("test")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
    for ax, (metric, title) in zip(axes, [("quality_mae", "Quality MAE (lower is better)"),
                                          ("quality_spearman", "Per-task Spearman (higher is better)"),
                                          ("cost_mae", "Cost MAE, USD (lower is better)")]):
        data = test[test.metric.eq(metric)]
        for offset, method in enumerate(METHODS):
            rows = data[data.method.eq(method)].sort_values("seed")
            x = rows.seed + (offset - 1) * 0.22
            ax.errorbar(x, rows["mean"], yerr=[rows["mean"] - rows.ci_low, rows.ci_high - rows["mean"]],
                        fmt="o", capsize=3, label=method)
        ax.set(title=title, xlabel="Seed (test split, 95% bootstrap CI)")
        ax.set_xticks(list(SEEDS))
        ax.grid(alpha=.25)
    axes[0].legend(fontsize=8)
    fig.savefig(OUT / "prediction_compare.png", dpi=155)
    plt.close(fig)
    chosen = routes[routes.feasible & routes.method.isin(METHODS) & routes.floor.eq(.10)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    for method, data in chosen.groupby("method"):
        grouped = data.groupby("multiplier")
        axes[0].plot(grouped.actual_quality.mean(), "o-", label=method)
        axes[1].plot(grouped.budget_violation.mean(), "o-", label=method)
    axes[0].set(xlabel="Budget / reference minimum", ylabel="Observed mean quality", title="Routing, floor 0.10")
    axes[1].set(xlabel="Budget / reference minimum", ylabel="Over-budget rate", title="Routing, floor 0.10")
    for ax in axes:
        ax.grid(alpha=.25)
    axes[0].legend(fontsize=8)
    fig.savefig(OUT / "routing_compare.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()

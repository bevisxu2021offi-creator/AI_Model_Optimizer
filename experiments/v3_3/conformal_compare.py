"""B2: split-conformal cost upper bounds and quality lower bounds vs V3.2's empirical quantiles.

Run:  python experiments/v3_3/conformal_compare.py [Text ridge|Embedding kNN]

Same 5 seeded splits as prediction_compare.py. Half of each validation split (fixed permutation, seed 17
as in V3) is the calibration set for both methods:
    V3.2 empirical: pandas quantile of residuals, 0.90 for cost and 0.65 for quality, clipped at 0.
    Conformal:      src/ml/conformal.margin, rank ⌈(n+1)(1−α)⌉, α ∈ {0.05, 0.10, 0.20}.
Coverage is measured on the test split over every (task, model) pair. Routing reuses V3's batches, floors
and budget factors; the reference budget is the minimum cost of the no-margin plan.
"""
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import OUT, SEEDS, bootstrap_ci, embeddings, load_data, seeded_split
from experiments.run_v3 import FACTORS, FLOORS, rolling_batches
from prediction_compare import knn_predictions, ridge_predictions
from src.ml import conformal
from src.optimizer import solve_assignment

ALPHAS = (0.05, 0.10, 0.20)
LEGACY = dict(cost=0.90, quality=0.65)


def legacy_margin(predicted, actual, probability, side):
    residual = actual - predicted if side == "upper" else predicted - actual
    return residual.quantile(probability).clip(lower=0)


def coverage_rows(seed, predictor, cal, test, quality, costs):
    (cq, cc), (tq, tc) = cal, test
    rows = []
    settings = [("V3.2 empirical", None)] + [("Conformal", alpha) for alpha in ALPHAS]
    for method, alpha in settings:
        for target, side, pred_cal, truth_cal, pred_test, truth_test in [
                ("cost", "upper", cc, costs, tc, costs), ("quality", "lower", cq, quality, tq, quality)]:
            truth_cal, truth_test = truth_cal.loc[pred_cal.index], truth_test.loc[pred_test.index]
            if alpha is None:
                margin = legacy_margin(pred_cal, truth_cal, LEGACY[target], side)
                nominal = LEGACY[target]
            else:
                margin = conformal.margin(pred_cal, truth_cal, alpha, side)
                nominal = 1 - alpha
            bound = pred_test + margin if side == "upper" else pred_test - margin
            inside = (truth_test <= bound) if side == "upper" else (truth_test >= bound)
            mean, low, high = bootstrap_ci(inside.to_numpy().mean(axis=1), seed)
            rows.append(dict(seed=seed, predictor=predictor, method=method, alpha=alpha, target=target,
                             nominal_coverage=nominal, coverage=mean, ci_low=low, ci_high=high,
                             gap=mean - nominal, mean_margin=float(margin.mean())))
    return rows


def routing_rows(seed, predictor, cal, test, quality, costs, alpha=0.10):
    (cq, cc), (q, c) = cal, test
    truth_q, truth_c = quality.loc[cq.index], costs.loc[cc.index]
    legacy_c = legacy_margin(cc, truth_c, LEGACY["cost"], "upper")
    legacy_q = legacy_margin(cq, truth_q, LEGACY["quality"], "lower")
    conf_c = conformal.margin(cc, truth_c, alpha, "upper")
    conf_q = conformal.margin(cq, truth_q, alpha, "lower")
    plans = {
        "No margin": (c, None),
        "V3.2 empirical cost": (c + legacy_c, None),
        "V3.2 empirical cost + quality": (c + legacy_c, (q - legacy_q).clip(0, 1)),
        f"Conformal cost (α={alpha:g})": (c + conf_c, None),
        f"Conformal cost + quality (α={alpha:g})": (c + conf_c, (q - conf_q).clip(0, 1)),
    }
    rows = []
    for batch, members in rolling_batches(q.index):
        members = list(members)
        cap = dict.fromkeys(q.columns, len(members) // 2)
        for floor in FLOORS:
            reference = solve_assignment(members, q.loc[members], c.loc[members], None, floor, cap)
            if reference.cost is None:
                continue
            for factor in FACTORS:
                budget = reference.cost * factor
                for name, (plan_cost, bound) in plans.items():
                    result = solve_assignment(members, q.loc[members], plan_cost.loc[members], budget, floor, cap,
                                              "quality", None if bound is None else bound.loc[members],
                                              time_limit=.15)
                    row = dict(seed=seed, predictor=predictor, batch=batch, floor=floor, multiplier=factor,
                               method=name, feasible=bool(result.assignments))
                    if result.assignments:
                        chosen = result.assignments.items()
                        actual_cost = sum(costs.at[t, m] for t, m in chosen)
                        row.update(actual_quality=np.mean([quality.at[t, m] for t, m in chosen]),
                                   budget_violation=int(actual_cost > budget + 1e-12))
                    rows.append(row)
    return rows


def main(predictor_name="Text ridge"):
    start = time.perf_counter()
    tasks, prompts, _, quality, costs = load_data()
    vectors = embeddings(prompts.tolist()) if predictor_name == "Embedding kNN" else None
    position = pd.Series(np.arange(len(prompts)), index=prompts.index)
    cover, routes = [], []
    for seed in SEEDS:
        train, val, test = seeded_split(prompts, seed)
        order = np.random.default_rng(17).permutation(val)
        calibration = order[:len(order) // 2]
        others = {"validation": val, "calibration": pd.Index(calibration), "test": test}
        if predictor_name == "Text ridge":
            out = ridge_predictions(prompts, train, others, quality, costs)
        else:
            out = knn_predictions(vectors, position, train, others, quality, costs)[0]
        frame = lambda name, i: pd.DataFrame(out[name][i], index=others[name], columns=quality.columns)
        cal = (frame("calibration", 0), frame("calibration", 1))
        held = (frame("test", 0), frame("test", 1))
        cover += coverage_rows(seed, predictor_name, cal, held, quality, costs)
        routes += routing_rows(seed, predictor_name, cal, held, quality, costs)
        print(f"seed {seed}: {time.perf_counter() - start:.0f}s")
    slug = "ridge" if predictor_name == "Text ridge" else "knn"
    cover, routes = pd.DataFrame(cover), pd.DataFrame(routes)
    cover.to_csv(OUT / f"conformal_coverage_{slug}.csv", index=False)
    routes.to_csv(OUT / f"conformal_routing_{slug}.csv", index=False)
    summary = (routes.groupby("method")
               .agg(plans=("feasible", "size"), feasible_rate=("feasible", "mean"),
                    over_budget_rate=("budget_violation", "mean"), mean_quality=("actual_quality", "mean")))
    summary.to_csv(OUT / f"conformal_routing_summary_{slug}.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4), layout="constrained")
    for method, data in routes[routes.feasible & routes.floor.eq(.10)].groupby("method"):
        grouped = data.groupby("multiplier").budget_violation.mean()
        ax.plot(grouped.index, grouped, "o-", label=method)
    ax.set(xlabel="Budget / no-margin minimum", ylabel="Over-budget rate (floor 0.10)",
           title=f"Cost reserve: V3.2 empirical vs conformal ({predictor_name})")
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
    fig.savefig(OUT / f"conformal_overspend_{slug}.png", dpi=155)
    plt.close(fig)
    print(cover.groupby(["method", "alpha", "target"], dropna=False)[["nominal_coverage", "coverage", "gap"]].mean())
    print(summary)
    print(f"Finished in {time.perf_counter() - start:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Text ridge")

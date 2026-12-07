import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.optimizer import solve_assignment
from src.performance_estimator import task_model_matrices

COLUMNS = ["task_id", "task_category", "split", "model_id", "quality_score", "cost"]


def evaluate(assignments, scores, costs, threshold):
    selected = list(assignments.items())
    quality = np.array([scores.at[task, model] for task, model in selected])
    actual_cost = sum(costs.at[task, model] for task, model in selected)
    assert np.isfinite(quality).all() and np.isfinite(actual_cost)
    return {
        "actual_quality": quality.mean(),
        "actual_cost": actual_cost,
        "quality_violation_rate": (quality < threshold).mean(),
    }


def main():
    data = pd.read_csv(ROOT / "data/processed/task_model_performance.csv", usecols=COLUMNS)
    training = data[data["split"] == "train"]
    test = data[data["split"] == "test"]
    rng = np.random.default_rng(42)
    task_ids = rng.permutation(sorted(test["task_id"].unique()))[:3000]
    test = test[test["task_id"].isin(task_ids)]
    # Fit from training outcomes. Test task IDs and category labels define the batch.
    quality, lower, costs = task_model_matrices(test[["task_id", "task_category"]], training)
    tasks = list(quality.index)
    models = list(quality.columns)
    capacity = {model: len(tasks) // 2 for model in models}
    train_cost = training.groupby("model_id")["cost"].mean()
    budgets = np.quantile(train_cost, [0.15, 0.30, 0.50, 0.70, 0.85]) * len(tasks)

    rows = []
    assignments = {}
    for threshold in (0.50, 0.55):
        for budget in budgets:
            for method, mode, bound in (
                ("Binary IP", "cost", None),
                ("Robust IP", "cost", lower),
                ("Quality IP", "quality", None),
            ):
                result = solve_assignment(tasks, quality, costs, budget, threshold, capacity, mode, bound)
                row = dict(threshold=threshold, budget=budget, method=method, status=result.status,
                           feasibility=int(result.status == "Optimal"), expected_quality=result.expected_quality,
                           estimated_cost=result.cost, runtime_seconds=result.solver_seconds)
                if result.assignments:
                    assignments[len(rows)] = result.assignments
                rows.append(row)

    scores = test.pivot(index="task_id", columns="model_id", values="quality_score")
    observed_costs = test.pivot(index="task_id", columns="model_id", values="cost")
    for index, chosen in assignments.items():
        rows[index].update(evaluate(chosen, scores, observed_costs, rows[index]["threshold"]))
        rows[index]["model_selection"] = pd.Series(chosen).value_counts().to_dict()

    best = training.groupby("model_id")["quality_score"].mean().idxmax()
    cheapest = train_cost.idxmin()
    category_best = quality.idxmax(axis=1).to_dict()
    random_models = dict(zip(tasks, rng.choice(models, size=len(tasks))))
    oracle = scores.apply(lambda row: observed_costs.loc[row.name, row == row.max()].idxmin(), axis=1)
    baseline_rows = []
    for method, chosen in (
        ("Best Fixed Model", dict.fromkeys(tasks, best)),
        ("Cheapest Fixed Model", dict.fromkeys(tasks, cheapest)),
        ("Random", random_models),
        ("Category Best", category_best),
        ("Oracle", oracle.to_dict()),
    ):
        baseline_rows.append(dict(method=method, **evaluate(chosen, scores, observed_costs, 0.55)))

    output = ROOT / "experiments"
    summary = pd.DataFrame(rows)
    baseline = pd.DataFrame(baseline_rows)
    summary.to_csv(output / "results.csv", index=False)
    baseline.to_csv(output / "baseline_results.csv", index=False)

    figdir = output / "figures"
    figdir.mkdir(exist_ok=True)
    grid = summary.assign(setting=summary["method"] + " / Q=" + summary["threshold"].map("{:.2f}".format))
    feasibility = grid.pivot(index="setting", columns="budget", values="feasibility")
    fig, ax = plt.subplots(figsize=(7, 4))
    from matplotlib.colors import ListedColormap
    ax.imshow(feasibility, cmap=ListedColormap(["#edf1f5", "#1a775e"]), vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(feasibility.columns)), [f"${b:.2f}" for b in feasibility.columns])
    ax.set_yticks(range(len(feasibility.index)), feasibility.index)
    for i, row in enumerate(feasibility.to_numpy()):
        for j, value in enumerate(row):
            ax.text(j, i, "Optimal" if value else "Infeasible", ha="center", va="center",
                    color="white" if value else "#172a3e", fontsize=8)
    ax.set_xlabel("Estimated batch budget")
    fig.tight_layout()
    fig.savefig(figdir / "budget_sensitivity.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    nominal = summary[(summary["threshold"] == 0.55) & (summary["feasibility"] == 1)]
    for frame, color, offset in ((nominal, "#1a775e", -12),
                                 (baseline[baseline["method"] != "Category Best"], "#38587a", 7)):
        for row in frame.itertuples(index=False):
            ax.scatter(row.actual_cost, row.actual_quality, color=color, s=34)
            ax.annotate(row.method, (row.actual_cost, row.actual_quality), xytext=(0, offset),
                        textcoords="offset points", ha="center", fontsize=8)
    ax.set(xlabel="Observed batch cost (USD)", ylabel="Observed mean quality", xlim=(-0.7, 11), ylim=(0.24, 0.98))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(figdir / "quality_by_budget.png", dpi=160)
    plt.close(fig)
    print(summary.groupby(["threshold", "method"])["feasibility"].agg(["sum", "count"]))
    print(baseline.to_string(index=False))


if __name__ == "__main__":
    main()

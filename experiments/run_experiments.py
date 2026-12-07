import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data_processor import process
from src.greedy import constrained_greedy
from src.optimizer import solve_assignment
from src.performance_estimator import category_statistics, matrices

COLUMNS = ["task_id", "task_category", "split", "model_id", "quality_score", "cost"]
FLOORS = (0.50, 0.55)
MULTIPLIERS = (0.8, 1.0, 1.2, 1.5, 2.0, 3.0)
MARGINS = (0, 0.5, 1, 1.96, 3)
OUTPUT = ROOT / "experiments/v2"


class Batch:
    def __init__(self, frame, stats):
        categories = frame.groupby("task_id")["task_category"].first()
        self.quality, lower, self.cost = matrices(categories, stats)
        self.se = (self.quality - lower) / 1.96
        self.tasks = list(categories.index)
        self.capacity = dict.fromkeys(self.quality.columns, len(categories) // 2)
        self.scores = frame.pivot(index="task_id", columns="model_id", values="quality_score")
        self.observed_cost = frame.pivot(index="task_id", columns="model_id", values="cost")

    def solve(self, floor, budget=None, mode="cost", margin=0):
        bound = (self.quality - margin * self.se).clip(lower=0) if margin else None
        return solve_assignment(self.tasks, self.quality, self.cost, budget, floor,
                                self.capacity, mode, bound, time_limit=5 if mode == "quality" else None)

    def evaluate(self, chosen, floor, budget, margin=0):
        pairs = list(chosen.items())
        est = sum(self.cost.at[t, m] for t, m in pairs)
        actual = sum(self.observed_cost.at[t, m] for t, m in pairs)
        predicted = np.array([self.quality.at[t, m] for t, m in pairs])
        lower = np.array([self.quality.at[t, m] - margin * self.se.at[t, m] for t, m in pairs])
        scores = np.array([self.scores.at[t, m] for t, m in pairs])
        counts = Counter(chosen.values())
        excess = sum(max(0, count - self.capacity[m]) for m, count in counts.items())
        budget_violation = est > budget + 1e-9
        eligible_quality = (lower + 1e-12 < floor).mean()
        return dict(estimated_cost=est, actual_cost=actual, expected_quality=predicted.mean(),
                    actual_quality=scores.mean(), quality_violation_rate=(scores < floor).mean(),
                    estimated_quality_violation_rate=eligible_quality,
                    estimated_budget_violation=int(budget_violation),
                    observed_budget_violation=int(actual > budget + 1e-9),
                    capacity_violation_rate=excess / len(self.tasks),
                    feasibility=int(not (budget_violation or eligible_quality or excess)),
                    model_selection=json.dumps(counts, sort_keys=True))


def result_row(batch, result, floor, budget, margin=0):
    row = dict(status=result.status, feasibility=0, runtime_seconds=result.solver_seconds)
    if result.assignments:
        row.update(batch.evaluate(result.assignments, floor, budget, margin))
    return row


def select_margin(validation):
    rows = []
    for floor in FLOORS:
        minimum = validation.solve(floor)
        if minimum.cost is None:
            raise RuntimeError(f"Validation has no nominal solution at floor {floor}")
        budget = 1.5 * minimum.cost
        for margin in MARGINS:
            result = validation.solve(floor, budget, "quality", margin)
            rows.append(dict(threshold=floor, budget=budget, margin=margin,
                             **result_row(validation, result, floor, budget, margin)))
    frame = pd.DataFrame(rows)
    frame.to_csv(OUTPUT / "robustness_validation.csv", index=False)
    rankings = frame[frame.feasibility == 1].groupby("margin").agg(
        floors=("threshold", "count"), violation=("quality_violation_rate", "mean"),
        cost=("actual_cost", "mean"))
    return float(rankings[rankings.floors == len(FLOORS)]
                 .sort_values(["violation", "cost"], kind="stable").index[0])


def replay(test, seed=42):
    """Simulated full-feedback user replay over a seeded pseudo-time order."""
    rng = np.random.default_rng(seed)
    tasks = rng.permutation(test.tasks)
    preference = rng.uniform(-0.22, 0.22, size=test.scores.shape[1])
    outcomes = test.scores.loc[tasks].to_numpy()
    preference_at_time = np.where(np.arange(len(tasks))[:, None] < len(tasks) // 2,
                                  preference, -preference)
    outcomes = np.clip(outcomes + preference_at_time, 0, 1)
    prior = test.quality.loc[tasks].to_numpy()
    categories = test.quality.loc[tasks].apply(tuple, axis=1)
    history = {}
    rows = []
    for i, key in enumerate(categories):
        count, total, weight, weighted, last = history.get(key, (0, 0, 0, 0, i))
        decay = 0.5 ** ((i - last) / 150)
        weight, weighted = weight * decay, weighted * decay
        for method, estimate in (
            ("Public benchmark", prior[i]),
            ("Personal history", (10 * prior[i] + total) / (10 + count)),
            ("Recency-weighted", (10 * prior[i] + weighted) / (10 + weight)),
        ):
            choice = np.argmax(estimate)
            rows.append(dict(round=i + 1, block=i // 250 + 1, method=method,
                             simulated_quality=outcomes[i, choice],
                             observed_benchmark_cost=test.observed_cost.loc[tasks[i]].iloc[choice]))
        history[key] = (count + 1, total + outcomes[i], weight + 1, weighted + outcomes[i], i)
    return pd.DataFrame(rows)


def figures(summary, baseline, validation, personal):
    def save(name, xlabel, ylabel, draw):
        fig, ax = plt.subplots(figsize=(7, 3.7), layout="constrained")
        draw(ax)
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.grid(alpha=0.22)
        ax.legend(fontsize=8)
        fig.savefig(OUTPUT / "figures" / f"{name}.png", dpi=165)
        plt.close(fig)

    nominal = summary[summary.threshold == 0.55]
    feasible = nominal[nominal.feasibility == 1]
    def lines(frame, x, y, group="method"):
        def draw(ax):
            for label, rows in frame.groupby(group):
                ax.plot(rows[x], rows[y], "o-", label=str(label), markersize=4)
        return draw

    save("quality_by_budget", "Estimated budget (USD)", "Observed mean quality",
         lines(feasible, "budget", "actual_quality"))
    save("budget_sensitivity", "Budget / nominal minimum", "Feasible plan (1 = yes)",
         lines(nominal, "budget_multiplier", "feasibility"))
    save("personalization", "Simulated replay block (250 tasks)", "Mean simulated quality",
         lines(personal.groupby(["method", "block"], as_index=False).simulated_quality.mean(),
               "block", "simulated_quality"))
    save("robustness", "Standard-error multiplier", "Observed below-floor rate",
         lines(validation, "margin", "quality_violation_rate", "threshold"))
    save("robustness_cost", "Standard-error multiplier", "Observed batch cost (USD)",
         lines(validation, "margin", "actual_cost", "threshold"))
    def frontier(ax):
        ordered = feasible.sort_values(["actual_cost", "actual_quality"], ascending=[True, False])
        best = -np.inf
        keep = []
        for row in ordered.itertuples():
            if row.actual_quality > best + 1e-12:
                keep.append(row.Index)
                best = row.actual_quality
        for label, rows in feasible.groupby("method"):
            ax.scatter(rows.actual_cost, rows.actual_quality, label=label, s=20)
        edge = ordered.loc[keep]
        ax.plot(edge.actual_cost, edge.actual_quality, color="#151e2c", label="Non-dominated")
    save("pareto", "Observed batch cost (USD)", "Observed mean quality", frontier)
    save("fair_baseline", "Budget / nominal minimum", "Observed mean quality",
         lines(feasible[feasible.method.isin(["Quality IP", "Constrained Greedy"])],
               "budget_multiplier", "actual_quality"))


def main():
    data_path = ROOT / "data/processed/task_model_performance.csv"
    if not data_path.exists():
        process(ROOT / "data/raw/routerbench_0shot.pkl", data_path)
    data = pd.read_csv(data_path, usecols=COLUMNS)
    train = data[data.split == "train"]
    stats = category_statistics(train)
    rng = np.random.default_rng(42)

    def batch(split):
        frame = data[data.split == split]
        ids = np.random.default_rng(42).permutation(sorted(frame.task_id.unique()))[:3000]
        return Batch(frame[frame.task_id.isin(ids)], stats)

    selected_margin = select_margin(batch("validation"))
    test = batch("test")
    rows, references, minima = [], [], []
    best = train.groupby("model_id").quality_score.mean().idxmax()
    cheapest = train.groupby("model_id").cost.mean().idxmin()
    oracle = test.scores.apply(
        lambda row: test.observed_cost.loc[row.name, row == row.max()].idxmin(), axis=1)
    descriptive = {
        "Best Fixed Model": dict.fromkeys(test.tasks, best),
        "Cheapest Fixed Model": dict.fromkeys(test.tasks, cheapest),
        "Random": dict(zip(test.tasks, rng.choice(test.quality.columns, size=len(test.tasks)))),
        "Category Best": test.quality.idxmax(axis=1).to_dict(),
        "Oracle": oracle.to_dict(),
    }
    for floor in FLOORS:
        minimum = test.solve(floor)
        robust_min = test.solve(floor, margin=selected_margin)
        fixed_min = test.solve(floor, margin=1.96)
        minima.append(dict(threshold=floor, nominal_status=minimum.status,
                           nominal_minimum=minimum.cost, selected_margin=selected_margin,
                           robust_status=robust_min.status, robust_minimum=robust_min.cost,
                           fixed_robust_status=fixed_min.status, fixed_robust_minimum=fixed_min.cost))
        if minimum.cost is None:
            continue
        for factor in MULTIPLIERS:
            budget = minimum.cost * factor
            scenario = dict(threshold=floor, budget=budget, budget_multiplier=factor)
            for method, margin, result in (
                ("Binary IP", 0, minimum if factor >= 1 else test.solve(floor, budget)),
                ("Quality IP", 0, test.solve(floor, budget, "quality")),
                ("Tuned robust IP", selected_margin, test.solve(floor, budget, "quality", selected_margin)),
                ("Fixed robust IP", 1.96, test.solve(floor, budget, "quality", 1.96)),
                ("Constrained Greedy", 0, constrained_greedy(test.tasks, test.quality, test.cost,
                                                             budget, floor, test.capacity)),
            ):
                rows.append(dict(**scenario, method=method, margin=margin,
                                 **result_row(test, result, floor, budget, margin)))
            for name, chosen in descriptive.items():
                references.append(dict(**scenario, method=name, **test.evaluate(chosen, floor, budget)))
    summary, baseline = pd.DataFrame(rows), pd.DataFrame(references)
    summary.to_csv(OUTPUT / "results.csv", index=False)
    baseline.to_csv(OUTPUT / "baseline_results.csv", index=False)
    pd.DataFrame(minima).to_csv(OUTPUT / "minimum_budgets.csv", index=False)
    personal = replay(test)
    personal.to_csv(OUTPUT / "personalization.csv", index=False)
    figures(summary, baseline, pd.read_csv(OUTPUT / "robustness_validation.csv"), personal)
    print(pd.DataFrame(minima).to_string(index=False))
    print(summary.groupby("method").feasibility.agg(["sum", "count"]))
    print(personal.groupby("method").simulated_quality.mean())


if __name__ == "__main__":
    main()

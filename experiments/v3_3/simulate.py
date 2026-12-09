"""Spec 6.3 and 6.4 simulations on RouterBench (11 models, 2023–24): monthly budget pacing and learning from feedback.

Both use the same per-(task, model) quality and cost table and five seeds. All runs are reported; nothing is
filtered. Usage:  python experiments/v3_3/simulate.py   (about a minute; writes CSV and PNG next to this file)

6.3 pacing. A month is 30 days × 20 tasks drawn from the seed's held-out tasks. Predicted quality is the task
type's mean on the seed's history split (what the app uses before any rating). Policies:
  best_quality   always the highest predicted quality
  balanced       the app's balanced score 0.75 q + 0.25 (1 − c / max c)
  hard_stop      balanced until the budget is spent, then the cheapest model
  lambda_pacing  balanced − λ · c / per-task budget, λ updated daily (src/pacing.py, same code)
The budget is half of what `balanced` spends in that month, so it binds.

6.4 learning. A simulated user's true quality per (task type, model) is the held-out mean; each rating is the
0–1 score of a random held-out task of that type for the chosen model. The starting estimate is the app's price
prior (src/catalog_estimates.py: task-type mean shifted by price), deliberately not the truth. Policies:
  no_learning    greedy on the prior forever
  half_life      greedy on the prior updated by ratings with a 30-day half-life (the V3.2 method)
  thompson       Beta posteriors from the same evidence, Thompson sampling, at most 1 exploration in 5,
                 explored model at most 3× the greedy choice's cost (src/bandit.py, same code)
  thompson_1_in_10 / _1_in_20 / _no_cap   the same with other caps; all are reported
Regret per task = best balanced score for that task type − score of the chosen model (true means).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.bandit import EXPLORE_EVERY, thompson_pick  # noqa: E402
from src.catalog_estimates import PRIOR_WEIGHT  # noqa: E402
from src.pacing import STEP  # noqa: E402

OUT = ROOT / "experiments/v3_3"
DATA = ROOT / "data/processed/task_model_performance.csv"
SEEDS = (0, 1, 2, 3, 4)
DAYS, PER_DAY = 30, 20
USERS, HORIZON, HALF_LIFE_TASKS = 20, 300, 60
# Every cap that was tried is reported. "thompson" is the app's cap (1 in EXPLORE_EVERY).
THOMPSON = {"thompson": EXPLORE_EVERY, "thompson_1_in_10": 10, "thompson_1_in_20": 20, "thompson_no_cap": 1}  # 300 tasks over ~150 days at 2 a day: 30-day half-life ≈ 60 tasks


def load():
    frame = pd.read_csv(DATA, usecols=["task_id", "task_category", "model_id", "quality_score", "cost"])
    quality = frame.pivot_table(index="task_id", columns="model_id", values="quality_score")
    cost = frame.pivot_table(index="task_id", columns="model_id", values="cost")
    keep = quality.notna().all(axis=1) & cost.notna().all(axis=1)
    category = frame.drop_duplicates("task_id").set_index("task_id").task_category
    return quality[keep], cost[keep], category.reindex(quality.index[keep])


def balanced(q, c):
    return 0.75 * q + 0.25 * (1 - c / c.max())


# ------------------------------------------------------------------------------------------------ 6.3 pacing
def pacing_run(seed, quality, cost, category):
    rng = np.random.default_rng(seed)
    tasks = rng.permutation(quality.index)
    history, held = tasks[: len(tasks) // 2], tasks[len(tasks) // 2:]
    means = quality.loc[history].groupby(category.loc[history]).mean()
    month = rng.choice(held, DAYS * PER_DAY, replace=False)
    predicted = means.loc[category.loc[month]].to_numpy()
    q_true, c = quality.loc[month].to_numpy(), cost.loc[month].to_numpy()
    plain = np.array([balanced(p, k).argmax() for p, k in zip(predicted, c)])
    budget = 0.5 * c[np.arange(len(month)), plain].sum()
    rows = []
    for policy in ("best_quality", "balanced", "hard_stop", "lambda_pacing"):
        spent, lam, chosen = 0.0, 0.0, []
        for day in range(DAYS):
            today = 0.0
            for i in range(day * PER_DAY, (day + 1) * PER_DAY):
                p, k = predicted[i], c[i]
                if policy == "best_quality":
                    pick = p.argmax()
                elif policy == "balanced" or (policy == "hard_stop" and spent < budget):
                    pick = balanced(p, k).argmax()
                elif policy == "hard_stop":
                    pick = k.argmin()
                else:
                    per_task = budget / (DAYS * PER_DAY)
                    pick = (balanced(p, k) - lam * k / per_task).argmax()
                chosen.append(pick)
                spent += k[pick]
                today += k[pick]
            lam = max(0.0, lam + STEP * (today - budget / DAYS) / (budget / DAYS))
        chosen = np.array(chosen)
        realized = q_true[np.arange(len(month)), chosen]
        boot = [realized[rng.integers(0, len(realized), len(realized))].mean() for _ in range(1000)]
        rows.append(dict(seed=seed, policy=policy, spend_over_budget=spent / budget, over_budget=spent > budget,
                         mean_quality=realized.mean(), quality_ci_low=np.percentile(boot, 2.5),
                         quality_ci_high=np.percentile(boot, 97.5)))
    return rows


# ---------------------------------------------------------------------------------------------- 6.4 learning
def price_prior_table(quality, cost, category, tasks):
    """The app's starting estimate for each (task type, model): type mean shifted along the price fit."""
    q = quality.loc[tasks].groupby(category.loc[tasks]).mean()
    c = cost.loc[tasks].groupby(category.loc[tasks]).mean()
    prior = q.copy()
    for cat in q.index:
        x = np.log10(c.loc[cat].to_numpy())
        slope = np.polyfit(x, q.loc[cat].to_numpy(), 1)[0]
        prior.loc[cat] = np.clip(q.loc[cat].mean() + slope * (x - x.mean()), 0.01, 0.99)
    return prior, c


def learning_run(seed, quality, cost, category):
    rng = np.random.default_rng(1000 + seed)
    tasks = rng.permutation(quality.index)
    history, held = tasks[: len(tasks) // 2], tasks[len(tasks) // 2:]
    prior, mean_cost = price_prior_table(quality, cost, category, history)
    truth = quality.loc[held].groupby(category.loc[held]).mean()
    pools = {cat: quality.loc[held][category.loc[held].eq(cat)].to_numpy() for cat in truth.index}
    categories = list(truth.index)
    models = list(quality.columns)
    decay = 0.5 ** (1 / HALF_LIFE_TASKS)
    rows = []
    for user in range(USERS):
        for policy in ("no_learning", "half_life", *THOMPSON):
            local = np.random.default_rng(seed * 100 + user)
            weight = np.zeros((len(categories), len(models)))
            total = np.zeros_like(weight)
            regret, since_explore = 0.0, EXPLORE_EVERY
            for step in range(HORIZON):
                ci = local.integers(len(categories))
                cat = categories[ci]
                k = mean_cost.loc[cat].to_numpy()
                p = prior.loc[cat].to_numpy()
                estimate = (PRIOR_WEIGHT * p + total[ci]) / (PRIOR_WEIGHT + weight[ci])
                greedy = int(balanced(estimate, k).argmax())
                pick = greedy
                if policy in THOMPSON:
                    pick, explored = thompson_pick(estimate, PRIOR_WEIGHT + weight[ci], k, greedy, since_explore,
                                                   local, lambda q: balanced(q, k), THOMPSON[policy])
                    since_explore = 0 if explored else since_explore + 1
                best = balanced(truth.loc[cat].to_numpy(), k)
                regret += best.max() - best[pick]
                rows.append(dict(seed=seed, user=user, policy=policy, step=step, cumulative_regret=regret))
                if policy == "no_learning":
                    continue
                weight *= decay
                total *= decay
                rating = pools[cat][local.integers(len(pools[cat])), pick]
                weight[ci, pick] += 1
                total[ci, pick] += rating
    return rows


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    quality, cost, category = load()
    pace = pd.DataFrame([row for seed in SEEDS for row in pacing_run(seed, quality, cost, category)])
    pace.to_csv(OUT / "pacing_runs.csv", index=False)
    summary = pace.groupby("policy").agg(spend_over_budget=("spend_over_budget", "mean"),
                                         months_over_budget=("over_budget", "sum"),
                                         mean_quality=("mean_quality", "mean"))
    summary.to_csv(OUT / "pacing_summary.csv")
    print(pace.round(4).to_string(index=False))
    print(summary.round(4))

    learn = pd.DataFrame([row for seed in SEEDS for row in learning_run(seed, quality, cost, category)])
    final = learn[learn.step == HORIZON - 1]
    final.to_csv(OUT / "learning_final_regret.csv", index=False)
    stats = []
    for policy, rows in final.groupby("policy"):
        values = rows.cumulative_regret.to_numpy()
        rng = np.random.default_rng(0)
        boot = [values[rng.integers(0, len(values), len(values))].mean() for _ in range(1000)]
        stats.append(dict(policy=policy, runs=len(values), mean_final_regret=values.mean(),
                          ci_low=np.percentile(boot, 2.5), ci_high=np.percentile(boot, 97.5)))
    pd.DataFrame(stats).to_csv(OUT / "learning_summary.csv", index=False)
    print(pd.DataFrame(stats).round(3).to_string(index=False))

    curve = learn.groupby(["policy", "step"]).cumulative_regret.agg(["mean", "std", "count"]).reset_index()
    fig, ax = plt.subplots(figsize=(7, 4.2))
    colours = {"no_learning": "#8a8f98", "half_life": "#c2862a", "thompson": "#0f6b5c", "thompson_1_in_10": "#3b8f80",
               "thompson_1_in_20": "#7fb8ad", "thompson_no_cap": "#b04a3c"}
    for policy, rows in curve.groupby("policy"):
        half = 1.96 * rows["std"] / np.sqrt(rows["count"])
        ax.plot(rows.step + 1, rows["mean"], label=policy.replace("_", " "), color=colours[policy])
        ax.fill_between(rows.step + 1, rows["mean"] - half, rows["mean"] + half, color=colours[policy], alpha=.15)
    ax.set_xlabel("Rated tasks")
    ax.set_ylabel("Cumulative regret (balanced score)")
    ax.set_title(f"Learning from ratings: {len(SEEDS)} seeds × {USERS} users, mean ± 95% CI")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "learning_regret.png", dpi=150)


if __name__ == "__main__":
    main()

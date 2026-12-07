import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data_processor import ROUTERBENCH_SHA256, process
from src.greedy import constrained_greedy
from src.ml.prediction import SNAPSHOT, PromptPredictor, features, prompt_shape, text_counts
from src.optimizer import solve_assignment
from src.task_analyzer import analyze

OUT = ROOT / "experiments/v3"
FLOORS = (0.10, 0.25, 0.50, 0.55)
FACTORS = (0.8, 1.0, 1.2, 1.5, 2.0, 3.0)


def load_data():
    raw = ROOT / "data/raw/routerbench_0shot.pkl"
    with raw.open("rb") as handle:
        fingerprint = hashlib.file_digest(handle, "sha256").hexdigest()
    if fingerprint != ROUTERBENCH_SHA256:
        raise ValueError("RouterBench source hash does not match.")
    path = ROOT / "data/processed/task_model_performance.csv"
    if not path.exists():
        process(raw, path)
    lines = pd.read_csv(path, usecols=["task_id", "task_category", "model_id", "prompt",
                                      "split", "quality_score", "cost"])
    tasks = lines.groupby("task_id")[["prompt", "task_category", "split"]].first()
    prompts = tasks["prompt"].fillna("").astype(str)
    # Keep held-out IDs fixed. Remove training/validation text duplicates crossing splits.
    keys = prompts.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    test_keys = set(keys[tasks.split == "test"])
    val_keys = set(keys[tasks.split == "validation"])
    train = tasks.index[(tasks.split == "train") & ~keys.isin(test_keys | val_keys)]
    val = tasks.index[(tasks.split == "validation") & ~keys.isin(test_keys)]
    test = tasks.index[tasks.split == "test"]
    quality = lines.pivot(index="task_id", columns="model_id", values="quality_score")
    costs = lines.pivot(index="task_id", columns="model_id", values="cost")
    assert not quality.isna().any().any() and not costs.isna().any().any()
    assert quality.min().min() >= 0 and quality.max().max() <= 1 and costs.min().min() >= 0
    return tasks, prompts, (train, val, test), quality, costs


def train_and_evaluate(tasks, prompts, splits, quality, costs):
    train, val, test = splits
    texts = prompts.loc[train].tolist()
    counts = text_counts(texts)
    idf = (1 + np.log((1 + len(train)) / (1 + np.asarray((counts > 0).sum(0)).ravel()))).astype("float32")
    design = features(texts, counts, idf)
    labels = tasks.loc[train, "task_category"]
    category = LogisticRegression(max_iter=350, class_weight="balanced").fit(design, labels)
    ridge_q = Ridge(alpha=2, solver="lsqr").fit(design, quality.loc[train])
    ridge_c = Ridge(alpha=1, solver="lsqr").fit(design, np.log1p(10000 * costs.loc[train]))
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(idf=idf, models=quality.columns.to_numpy(dtype=str),
                   categories=category.classes_.astype(str))
    for key, model in [("category", category), ("quality", ridge_q), ("cost", ridge_c)]:
        payload[f"{key}_coef"] = model.coef_.astype("float32")
        payload[f"{key}_intercept"] = np.asarray(model.intercept_, dtype="float32")
    np.savez_compressed(SNAPSHOT, **payload)
    predictor = PromptPredictor()
    # Nonlinear baseline uses numeric prompt features only.
    shape = prompt_shape(texts)
    heldout_shape = prompt_shape(prompts.loc[test].tolist())
    tree = np.column_stack([
        HistGradientBoostingRegressor(max_iter=65, max_leaf_nodes=15, random_state=42)
        .fit(shape, quality.loc[train, m]).predict(heldout_shape) for m in quality.columns
    ]).clip(0, 1)

    def by_category(frame, ids, category_labels):
        means = frame.loc[train].groupby(labels).mean()
        return pd.DataFrame(means.reindex(category_labels).to_numpy(), index=ids, columns=frame.columns)

    by_split = {}
    class_rows, errors = [], []
    for split, ids in [("validation", val), ("test", test)]:
        actual = tasks.loc[ids, "task_category"]
        predicted, qhat, chat = predictor.predict(prompts.loc[ids])
        methods = {"Rules": [analyze(text)[0] for text in prompts.loc[ids]], "TF-IDF logistic": predicted}
        for name, predictions in methods.items():
            class_rows.append(dict(split=split, method=name, accuracy=accuracy_score(actual, predictions),
                                   macro_f1=f1_score(actual, predictions, average="macro"),
                                   weighted_f1=f1_score(actual, predictions, average="weighted")))
            if split == "test":
                categories = sorted(labels.unique())
                confusion = confusion_matrix(actual, predictions, labels=categories)
                pd.DataFrame(confusion, index=categories, columns=categories).to_csv(
                    OUT / f"confusion_{name.split()[0].lower()}.csv")
                pd.DataFrame(classification_report(actual, predictions, labels=categories,
                                                   output_dict=True, zero_division=0)).T.to_csv(
                    OUT / f"classes_{name.split()[0].lower()}.csv")
        predictions = {}
        for target, true, learned in [("quality", quality, qhat), ("cost", costs, chat)]:
            frames = {
                "Global mean": np.broadcast_to(true.loc[train].mean().to_numpy(), (len(ids), true.shape[1])),
                "Category mean": by_category(true, ids, actual).to_numpy(),
                "Predicted category mean": by_category(true, ids, predicted).to_numpy(),
                "Text ridge": learned,
            }
            if split == "test" and target == "quality":
                frames["Prompt-shape boosting"] = tree
            truth = true.loc[ids].to_numpy()
            for name, pred in frames.items():
                for group, mask in [("all", np.ones(len(ids), dtype=bool)),
                                    *((cat, np.asarray(actual == cat)) for cat in sorted(actual.unique()))]:
                    diff = pred[mask] - truth[mask]
                    top = truth[mask][np.arange(mask.sum()), pred[mask].argmax(axis=1)]
                    ranks_pred, ranks_true = rankdata(pred[mask], axis=1), rankdata(truth[mask], axis=1)
                    ranks_pred -= ranks_pred.mean(1, keepdims=True)
                    ranks_true -= ranks_true.mean(1, keepdims=True)
                    denom = np.linalg.norm(ranks_pred, axis=1) * np.linalg.norm(ranks_true, axis=1)
                    rank = np.divide((ranks_pred * ranks_true).sum(1), denom,
                                     out=np.full(len(diff), np.nan), where=denom > 0)
                    errors.append(dict(split=split, target=target, method=name, category=group, tasks=mask.sum(),
                                       mae=np.abs(diff).mean(), rmse=np.sqrt((diff**2).mean()),
                                       median_ae=np.median(np.abs(diff)), under_rate=(diff < 0).mean(),
                                       over_rate=(diff > 0).mean(), rank_spearman=np.nanmean(rank) if np.isfinite(rank).any() else None,
                                       top_choice_quality=top.mean() if target == "quality" else None))
            predictions[target] = {name: pd.DataFrame(arr, index=ids, columns=true.columns)
                                   for name, arr in frames.items()}
        by_split[split] = predictions
    pd.DataFrame(class_rows).to_csv(OUT / "classification.csv", index=False)
    pd.DataFrame(errors).to_csv(OUT / "prediction_metrics.csv", index=False)
    metadata = dict(source_sha256=ROUTERBENCH_SHA256, train_tasks=len(train), validation_tasks=len(val),
                    test_tasks=len(test), model_count=len(predictor.models), features="hashed character TF-IDF + prompt shape")
    (OUT / "snapshot.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return by_split


def rolling_batches(index):
    chosen = np.random.default_rng(42).permutation(sorted(index))[:3000]
    return list(enumerate(np.array_split(chosen, 20)))


def calibrate(predictions, cost, quality):
    pq, pc = predictions["quality"]["Text ridge"], predictions["cost"]["Text ridge"]
    # One-sided errors on a calibration partition; use remaining validation for selection.
    validation = np.random.default_rng(17).permutation(pq.index)
    calibration, selection = validation[:len(validation)//2], validation[len(validation)//2:]
    residual_c = cost.loc[calibration] - pc.loc[calibration]
    residual_q = pq.loc[calibration] - quality.loc[calibration]
    rows, bounds = [], {}
    for probability in (0, .50, .65, .80, .90):
        upper = residual_c.quantile(probability).clip(lower=0) if probability else pc.iloc[0] * 0
        lower = residual_q.quantile(probability).clip(lower=0) if probability else pq.iloc[0] * 0
        bounds[probability] = upper, lower
        for batch, ids in rolling_batches(selection):
            q, c = pq.loc[ids], pc.loc[ids]
            cap = dict.fromkeys(q.columns, len(ids)//2)
            minimum = solve_assignment(ids, q, c, None, .10, cap)
            if minimum.cost is None:
                continue
            budget = minimum.cost * 1.5
            result = solve_assignment(ids, q, c + upper, budget, .10, cap, "quality", time_limit=.2)
            actual = sum(cost.at[t, m] for t, m in result.assignments.items()) if result.assignments else np.nan
            rows.append(dict(quantile=probability, batch=batch, feasible=bool(result.assignments),
                             over_budget=int(actual > budget) if np.isfinite(actual) else np.nan,
                             coverage=float((cost.loc[ids] <= c + upper).to_numpy().mean())))
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "validation_robustness.csv", index=False)
    ranks = frame.groupby("quantile").agg(over=("over_budget", "mean"), feasible=("feasible", "sum"))
    eligible = ranks[(ranks.feasible >= .75 * ranks.loc[0, "feasible"]) & ranks.over.notna()]
    selected = eligible.sort_values(["over", "feasible"], ascending=[True, False], kind="stable").index[0]
    return float(selected), bounds


def routing(predictions, costs, quality, selected, bounds, train):
    pq, pc = predictions["quality"]["Text ridge"], predictions["cost"]["Text ridge"]
    cq, cc = predictions["quality"]["Category mean"], predictions["cost"]["Category mean"]
    upper, lower = bounds[selected]
    # Fixed .65 shows combined quality/cost sensitivity even when validation chose a zero cost margin.
    quality_margin = bounds[.65][1]
    rows = []
    rng = np.random.default_rng(91)
    best = quality.loc[train].mean().idxmax()
    cheap = costs.loc[train].mean().idxmin()
    for batch, ids in rolling_batches(pq.index):
        q, c, baseq, basec = pq.loc[ids], pc.loc[ids], cq.loc[ids], cc.loc[ids]
        cap = dict.fromkeys(q.columns, len(ids)//2)
        descriptive = {
            "Best fixed": dict.fromkeys(ids, best), "Cheapest fixed": dict.fromkeys(ids, cheap),
            "Category best": baseq.idxmax(axis=1).to_dict(),
            "Random": dict(zip(ids, rng.choice(q.columns, size=len(ids)))),
            "Oracle": quality.loc[ids].idxmax(axis=1).to_dict(),
        }
        for floor in FLOORS:
            minimum = solve_assignment(ids, q, c, None, floor, cap)
            if minimum.cost is None:
                reference = solve_assignment(ids, baseq, basec, None, floor, cap)
            else:
                reference = minimum
            if reference.cost is None:
                rows.append(dict(batch=batch, floor=floor, method="Reference minimum",
                                 status=reference.status, feasible=False))
                continue
            for multiplier in FACTORS:
                budget = reference.cost * multiplier
                methods = {
                    "Category IP": (baseq, basec, None),
                    "ML quality only": (q, basec, None),
                    "ML cost only": (baseq, c, None),
                    "ML IP": (q, c, None),
                    "ML cost-robust IP": (q, c + upper, None),
                    "ML cost and quality robust": (q, c + upper, (q - quality_margin).clip(0, 1)),
                    "Constrained greedy": (q, c, None),
                }
                for name, (scores, plan_cost, bound) in {**methods, **dict.fromkeys(descriptive, (q,c,None))}.items():
                    start = perf_counter()
                    if name in descriptive:
                        chosen, status = descriptive[name], "Descriptive"
                    else:
                        result = (constrained_greedy(ids, scores, plan_cost, budget, floor, cap)
                                  if name == "Constrained greedy" else
                                  solve_assignment(ids, scores, plan_cost, budget, floor, cap,
                                                   "quality", bound, time_limit=.15))
                        chosen, status = result.assignments, result.status
                    row = dict(batch=batch, floor=floor, multiplier=multiplier, budget=budget,
                               ml_minimum=minimum.cost, reference_minimum=reference.cost, method=name, status=status, feasible=False,
                               runtime_seconds=perf_counter()-start)
                    if chosen:
                        spend = sum(plan_cost.at[t,m] for t,m in chosen.items())
                        actual_cost = sum(costs.at[t,m] for t,m in chosen.items())
                        observed = np.array([quality.at[t,m] for t,m in chosen.items()])
                        eligibility = scores if bound is None else bound
                        quality_bad = sum(eligibility.at[t,m] < floor for t,m in chosen.items())
                        excess = sum(max(0, count-cap[m]) for m,count in Counter(chosen.values()).items())
                        row.update(planned_cost=spend, expected_quality=np.mean([scores.at[t,m] for t,m in chosen.items()]),
                                   actual_cost=actual_cost, actual_quality=observed.mean(),
                                   budget_violation=int(actual_cost > budget+1e-9),
                                   quality_violation=(observed<floor).mean(),
                                   plan_budget_violation=int(spend>budget+1e-9),
                                   plan_quality_violation=quality_bad/len(ids), capacity_violation=excess/len(ids),
                                   feasible=spend<=budget+1e-9 and not (quality_bad or excess),
                                   models=json.dumps(Counter(chosen.values()),sort_keys=True))
                    rows.append(row)
    return pd.DataFrame(rows)


def personalization(prediction, actual, tasks):
    order = np.random.default_rng(42).permutation(sorted(prediction.index))[:3000]
    preference = np.random.default_rng(10).uniform(-.22,.22,len(prediction.columns))
    rows = []
    for method in ("Public", "Equal history", "Recent history"):
        history = {}
        for i, key in enumerate(order):
            cat = tasks.at[key,"task_category"]
            prior = prediction.loc[key].to_numpy(copy=True)
            for m in range(len(prior)):
                scores = history.get((cat,m), [])
                if scores and method != "Public":
                    age = i-np.array([step for step,_ in scores])
                    weights = .5**(age/150) if method == "Recent history" else np.ones(len(scores))
                    prior[m] = (5*prior[m]+weights@np.array([score for _,score in scores]))/(5+weights.sum())
            choice = int(prior.argmax())
            value = float(np.clip(actual.at[key, prediction.columns[choice]]
                                   + preference[choice]*(1 if i<1500 else -1),0,1))
            history.setdefault((cat,choice),[]).append((i,value))
            rows.append(dict(method=method, step=i+1, block=i//250+1, simulated_quality=value))
    return pd.DataFrame(rows)


def plots(routes, personal):
    chosen = routes[routes.feasible & routes.floor.eq(.1)]
    comparisons = [("quality", "actual_quality", "Observed mean quality"),
                   ("overspend", "budget_violation", "Observed budget violation rate"),
                   ("feasibility", "feasible", "Planning feasibility rate")]
    methods = ["Category IP", "ML IP", "ML cost-robust IP", "ML cost and quality robust", "Constrained greedy"]
    for name, metric, ylabel in comparisons:
        fig, ax = plt.subplots(figsize=(7.5,4), layout="constrained")
        chart_data = routes[routes.floor.eq(.1)] if name == "feasibility" else chosen
        for method, data in chart_data[chart_data.method.isin(methods)].groupby("method"):
            groups = data.groupby("multiplier")[metric].mean()
            ax.plot(groups.index, groups, "o-", label=method)
        ax.set(xlabel="Budget / scenario reference minimum", ylabel=ylabel)
        ax.grid(alpha=.25)
        ax.legend(fontsize=8)
        fig.savefig(OUT/f"{name}.png",dpi=155)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(7.5,4), layout="constrained")
    for method, data in personal.groupby("method"):
        groups = data.groupby("block").simulated_quality.mean()
        ax.plot(groups.index, groups, "o-", label=method)
    ax.set(xlabel="Replay block (250 tasks)", ylabel="Simulated quality")
    ax.grid(alpha=.25)
    ax.legend()
    fig.savefig(OUT/"personalization.png",dpi=155)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    tasks, prompts, splits, quality, costs = load_data()
    predictions = train_and_evaluate(tasks, prompts, splits, quality, costs)
    selected, bounds = calibrate(predictions["validation"], costs, quality)
    (OUT/"robustness.json").write_text(json.dumps(dict(selected_quantile=selected,
        cost_margin=bounds[selected][0].to_dict(), quality_sensitivity_quantile=.65),indent=2)+"\n")
    routes = routing(predictions["test"], costs, quality, selected, bounds, splits[0])
    routes.to_csv(OUT/"routing.csv",index=False)
    personal = personalization(predictions["test"]["quality"]["Text ridge"].copy(),quality,tasks)
    personal.to_csv(OUT/"personalization.csv",index=False)
    plots(routes, personal)
    print(f"Finished with cost residual quantile {selected:g} and {len(routes):,} routing rows.")


if __name__ == "__main__":
    main()

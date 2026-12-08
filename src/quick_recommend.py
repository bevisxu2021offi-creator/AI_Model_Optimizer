"""Shared local recommendation flow for the app and paired browser."""
from functools import lru_cache

import pandas as pd

from src.collectors.base import database
from src.ml import embedding
from src.ml.knn import SNAPSHOT as KNN_SNAPSHOT, KnnPredictor
from src.ml.prediction import PromptPredictor
from src.model_updates.catalog import apply_verified
from src.optimizer import solve_assignment
from src.personalization import rating_evidence
from src.public_evidence import current_rows
from src.config import CATEGORIES, DEFAULT_BUDGET, DEFAULT_PREDICTOR, DEFAULT_QUALITY_FLOOR, TRAINING_STATS_PATH
from src.classifier import classify
from src.tokens import estimate_tokens
from src.state import browser_feedback, load_registry
from src.task_analyzer import analyze, difficulty

PRIORITIES = ("Balanced", "Best Quality", "Lowest Cost")
_DESTINATIONS = {"OpenAI": "https://chatgpt.com/", "Anthropic": "https://claude.ai/",
                 "Google": "https://gemini.google.com/", "DeepSeek": "https://chat.deepseek.com/",
                 "xAI": "https://grok.com/", "Alibaba Cloud": "https://chat.qwen.ai/",
                 "Mistral": "https://chat.mistral.ai/"}


@lru_cache(maxsize=1)
def predictor():
    return PromptPredictor()


def historical_provider(model_id):
    """Map a 2023–24 RouterBench model to the provider whose current models replace it, when there is one."""
    prefixes = {"gpt-": "OpenAI", "claude-": "Anthropic", "mistralai/": "Mistral"}
    return next((provider for prefix, provider in prefixes.items() if model_id.startswith(prefix)), None)


@lru_cache(maxsize=1)
def knn_predictor():
    return KnnPredictor() if KNN_SNAPSHOT.exists() else None


RIDGE_BASIS = "Historical RouterBench predictions"
KNN_BASIS = "Similar benchmark prompts (multilingual kNN)"
AVERAGE_BASIS = "Historical benchmark category averages"


def mostly_ascii(task):
    """True when most characters are ASCII. The Ridge model's character features were learned from English
    RouterBench prompts, so it is only used for such text; this no longer decides whether a prompt is in
    distribution (the embedding distance does)."""
    letters = [c for c in task if not c.isspace()]
    return bool(letters) and sum(ord(c) < 128 for c in letters) / len(letters) >= 0.8


def prompt_estimates(task, category):
    """Benchmark quality and cost estimates for predictor().models, and how far to trust them.

    Returns (status, basis, quality, cost, nearest similarity). status is
      matched              the prompt's multilingual embedding is close to benchmark prompts
      out_of_distribution  nothing in the benchmark is similar: evidence is insufficient
      embeddings_off       the local embedding model is off or unavailable (hosted mode, not installed)
    Insufficient or unknown evidence falls back to the task type's averages, and the caller shows why.
    """
    models = predictor().models
    vector = embedding.encode([task])
    neighbours = knn_predictor() if vector is not None else None
    similarity = None
    if neighbours is None:
        status, trusted = "embeddings_off", mostly_ascii(task)
    else:
        q, c, nearest = neighbours.predict_embeddings(vector)
        similarity = float(nearest[0])
        status = "matched" if similarity >= neighbours.ood_threshold else "out_of_distribution"
        trusted = status == "matched"
        if trusted and (DEFAULT_PREDICTOR == "Embedding kNN" or not mostly_ascii(task)):
            order = [neighbours.models.index(model) for model in models]
            return status, KNN_BASIS, q[0][order], c[0][order], similarity
    if trusted:
        _, scores, costs = predictor().predict([task])
        return status, RIDGE_BASIS, scores[0], costs[0], similarity
    averages = category_averages()
    return (status, AVERAGE_BASIS, [averages.get((category, m), (float("nan"), 0))[0] for m in models],
            [averages.get((category, m), (0, float("nan")))[1] for m in models], similarity)


@lru_cache(maxsize=1)
def category_averages():
    """{(category, model): (mean quality, mean cost)} from the bundled training statistics."""
    stats = pd.read_csv(TRAINING_STATS_PATH)
    return {(row.task_category, row.model_id): (float(row.quality), float(row.cost)) for row in stats.itertuples()}


def no_result_reason(rows, tools, budget, floor):
    """Why nothing qualified: needs_tools, no_evidence, budget, quality or budget_and_quality."""
    if not rows:
        return "needs_tools" if tools else "no_evidence"
    cheap = any(row["cost"] <= budget for row in rows)
    good = any(row["quality"] >= floor for row in rows)
    if good and not cheap:
        return "budget"
    if cheap and not good:
        return "quality"
    return "budget_and_quality"


def recommendation(db_path, task, priority="Balanced", budget=DEFAULT_BUDGET, floor=DEFAULT_QUALITY_FLOOR,
                   source="Automatic", demo=False, category=None):
    """Recommend one model. category overrides the detected task type (the user corrected it)."""
    if not isinstance(task, str) or not 0 < len(task.strip()) <= 6000:
        raise ValueError("Enter one task, up to 6,000 characters.")
    if priority not in PRIORITIES or source not in {"Automatic", "Current models", "Benchmark preview"}:
        raise ValueError("Choose an available recommendation option.")
    # The ML model only estimates quality and cost; classify() decides the task type.
    if category is not None and category not in CATEGORIES:
        raise ValueError("Choose an available recommendation option.")
    detected, confidence, method = classify(task)
    uncertain = category is None and method == "default"
    category = category or detected
    tools = analyze(task)[1]
    registry = load_registry()
    with database(db_path) as db:
        if not demo:
            registry = apply_verified(db, registry)
        published = current_rows(db, registry) if not demo else {}
        outcomes = pd.read_sql_query(
            """SELECT timestamp, task_category, model_id AS model_used, model_version, quality_score
               FROM usage_events WHERE quality_measurement IN ('observed','user_rating')""", db)
        personal = pd.concat([pd.read_sql_query("SELECT timestamp, task_category, model_used, quality_score FROM history", db),
                              browser_feedback(db)], ignore_index=True)
    versions = outcomes.model_used.map(registry.version)
    outcomes = outcomes[outcomes.model_version.isna() | outcomes.model_version.eq(versions)]
    evidence = rating_evidence(pd.concat([personal, outcomes], ignore_index=True), 30)
    rows, catalog = [], []
    evidence_status = similarity = None
    if not demo:
        for model, entry in registry.iterrows():
            history = evidence.loc[(category, model)] if (category, model) in evidence.index else None
            public = published.get((category, model))
            required = set(str(entry.tools).split("|"))
            input_estimate = estimate_tokens(task) or 1
            if (not set(tools) <= required or pd.isna(entry.max_output_tokens)
                    or entry.max_output_tokens < 500 or input_estimate + 500 > entry.context_tokens
                    or (pd.notna(entry.price_max_input_tokens) and input_estimate > entry.price_max_input_tokens)):
                continue
            price = (input_estimate * entry.input_usd_per_million + 500 * entry.output_usd_per_million) / 1e6
            if history is not None and history["weight"] > 0:
                quality = float(history["total"] / history["weight"])
                basis, samples = "Your rated outcomes", int(history["count"])
            elif public:
                quality, basis, samples = public["lower_score"], "Reviewed public benchmark", public["samples"]
            else:
                # A current model without outcome evidence for this task type: listed, never scored.
                catalog.append(dict(model=model, label=entry.display_name, provider=entry.provider, cost=float(price),
                                    destination=_DESTINATIONS.get(entry.provider)))
                continue
            if source == "Benchmark preview":
                continue
            rows.append(dict(model=model, label=entry.display_name, quality=quality, cost=float(price),
                             evidence=basis, samples=samples, environment=entry.environment,
                             destination=_DESTINATIONS.get(entry.provider), historical=False))
    if not rows and not tools and source != "Current models":
        # Per-prompt estimates only when the prompt resembles benchmark prompts; otherwise the task type's
        # averages, with evidence_status telling the page to say the evidence is insufficient.
        evidence_status, basis, scores, costs, similarity = prompt_estimates(task, category)
        for model, quality, price in zip(predictor().models, scores, costs):
            if pd.isna(quality) or pd.isna(price):
                continue
            key = (category, model)
            count = 0
            if key in evidence.index:
                row = evidence.loc[key]
                quality = (10 * quality + row["total"]) / (10 + row["weight"])
                count = int(row["count"])
            rows.append(dict(model=model, label=model, quality=float(quality), cost=float(price),
                             evidence=basis, samples=count,
                             environment="Benchmark replay", destination=None, historical=True))
    available = [row for row in rows if row["quality"] >= floor and row["cost"] <= budget]
    if not available:
        return {"recommendation": None, "category": category, "tools": tools, "category_uncertain": uncertain,
                "evidence_status": evidence_status, "nearest_similarity": similarity,
                "reason_code": no_result_reason(rows, tools, budget, floor),
                "reason": ("No verified recommendation can meet the tool, cost, and quality limits."
                           if rows else "No model has the required evidence or tools. Review Advanced Options or Models.")}
    utility = {r["model"]: r["quality"] for r in available}
    if priority == "Balanced":
        utility = {r["model"]: .75 * r["quality"] + .25 * (1 - r["cost"] / max(budget, 1e-12)) for r in available}
    model_ids = [r["model"] for r in available]
    frame = lambda values: pd.DataFrame([values], columns=model_ids)
    outcome = solve_assignment([0],frame([utility[m] for m in model_ids]),frame([r["cost"] for r in available]),
                               budget, floor, mode="cost" if priority=="Lowest Cost" else "quality",
                               robust_quality=frame([r["quality"] for r in available]))
    choice = next(r for r in available if r["model"] == outcome.assignments.get(0)) if outcome.assignments else None
    ranks = sorted(available, key=lambda r: (r["cost"], -r["quality"]) if priority=="Lowest Cost"
                   else (-utility[r["model"]], r["cost"]))
    if choice and choice["historical"]:
        family = historical_provider(choice["model"])
        catalog.sort(key=lambda row: (row["provider"] != family, row["cost"]))
    return {"recommendation":choice, "alternatives":[r for r in ranks if r != choice][:3],
            "current_alternatives": catalog if choice and choice["historical"] else [],
            "category":category, "category_uncertain": uncertain, "difficulty":difficulty(task), "length":len(task),
            "tools":tools, "evidence_status": evidence_status, "nearest_similarity": similarity,
            "reason_code": None if choice else "solver",
            "reason":"The optimizer could not return a feasible model." if not choice else None}

"""Shared local recommendation flow for the app and paired browser."""
from functools import lru_cache

import pandas as pd

from src.collectors.base import database
from src.ml.prediction import PromptPredictor
from src.model_updates.catalog import apply_verified
from src.optimizer import solve_assignment
from src.personalization import rating_evidence
from src.public_evidence import current_rows
from src.config import CATEGORIES, DEFAULT_BUDGET, DEFAULT_QUALITY_FLOOR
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
    categories, scores, costs = predictor().predict([task])
    if category is not None and category not in CATEGORIES:
        raise ValueError("Choose an available recommendation option.")
    category = category or str(categories[0])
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
    rows = []
    if source != "Benchmark preview" and not demo:
        for model, entry in registry.iterrows():
            history = evidence.loc[(category, model)] if (category, model) in evidence.index else None
            public = published.get((category, model))
            required = set(str(entry.tools).split("|"))
            input_estimate = max(1, (len(task.encode()) + 3) // 4)
            if (not set(tools) <= required or pd.isna(entry.max_output_tokens)
                    or entry.max_output_tokens < 500 or input_estimate + 500 > entry.context_tokens
                    or (pd.notna(entry.price_max_input_tokens) and input_estimate > entry.price_max_input_tokens)):
                continue
            if history is not None and history["weight"] > 0:
                quality = float(history["total"] / history["weight"])
                basis, samples = "Your rated outcomes", int(history["count"])
            elif public:
                quality, basis, samples = public["lower_score"], "Reviewed public benchmark", public["samples"]
            else:
                continue
            price = (input_estimate * entry.input_usd_per_million + 500 * entry.output_usd_per_million) / 1e6
            rows.append(dict(model=model, label=entry.display_name, quality=quality, cost=float(price),
                             evidence=basis, samples=samples, environment=entry.environment,
                             destination=_DESTINATIONS.get(entry.provider), historical=False))
    if not rows and not tools and source != "Current models":
        for model, quality, price in zip(predictor().models, scores[0], costs[0]):
            key = (category, model)
            count = 0
            if key in evidence.index:
                row = evidence.loc[key]
                quality = (10 * quality + row["total"]) / (10 + row["weight"])
                count = int(row["count"])
            rows.append(dict(model=model, label=model, quality=float(quality), cost=float(price),
                             evidence="Historical RouterBench predictions", samples=count,
                             environment="Benchmark replay", destination=None, historical=True))
    available = [row for row in rows if row["quality"] >= floor and row["cost"] <= budget]
    if not available:
        return {"recommendation": None, "category": category, "tools": tools,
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
    return {"recommendation":choice, "alternatives":[r for r in ranks if r != choice][:3],
            "category":category, "difficulty":difficulty(task), "length":len(task), "tools":tools,
            "reason_code": None if choice else "solver",
            "reason":"The optimizer could not return a feasible model." if not choice else None}

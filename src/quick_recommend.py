"""Shared local recommendation flow for the app and the paired browser.

The pick is always a model from today's catalog (data/model_registry.csv). Its quality estimate starts from
the price prior in src/catalog_estimates.py and is updated by your ratings and by reviewed public results.
Single tasks need no optimizer: the choice is a ranking. Integer programming stays on the Batch page.
"""
import re

import pandas as pd

from src.catalog_estimates import combine, confidence, price_fit, price_prior
from src.classifier import classify
from src.collectors.base import database
from src.config import CATEGORIES, DEFAULT_BUDGET, DEFAULT_QUALITY_FLOOR
from src.model_updates.catalog import apply_verified
from src.personalization import rating_evidence
from src.public_evidence import current_rows
from src.state import browser_feedback, load_registry
from src.task_analyzer import analyze, difficulty
from src.tokens import estimate_tokens

PRIORITIES = ("Balanced", "Best Quality", "Lowest Cost")
OUTPUT_TOKENS = 500
SIMILAR = 0.03  # quality differences smaller than this are shown as "similar"
# Where each provider's own chat site is: the button opens it, the user picks the model there.
SITES = {"OpenAI": ("ChatGPT", "https://chatgpt.com/"), "Anthropic": ("Claude", "https://claude.ai/"),
         "Google": ("Gemini", "https://gemini.google.com/"), "DeepSeek": ("DeepSeek", "https://chat.deepseek.com/"),
         "xAI": ("Grok", "https://grok.com/"), "Alibaba Cloud": ("Qwen", "https://chat.qwen.ai/"),
         "Mistral": ("Le Chat", "https://chat.mistral.ai/")}


def mostly_ascii(task):
    """True when most characters are ASCII, like the English prompts behind the reference data."""
    letters = [c for c in task if not c.isspace()]
    return bool(letters) and sum(ord(c) < 128 for c in letters) / len(letters) >= 0.8


def _personal(db, registry):
    outcomes = pd.read_sql_query(
        """SELECT timestamp, task_category, model_id AS model_used, model_version, quality_score
           FROM usage_events WHERE quality_measurement IN ('observed','user_rating')""", db)
    versions = outcomes.model_used.map(registry.version)
    outcomes = outcomes[outcomes.model_version.isna() | outcomes.model_version.eq(versions)]
    personal = pd.concat([pd.read_sql_query("SELECT timestamp, task_category, model_used, quality_score FROM history", db),
                          browser_feedback(db)], ignore_index=True)
    return rating_evidence(pd.concat([personal, outcomes], ignore_index=True), 30)


def _eligible(registry, task, tools):
    """Catalog rows that support the needed tools and fit the task, with the estimated cost per task."""
    tokens = estimate_tokens(task) or 1
    rows = []
    for model, entry in registry.iterrows():
        offered = set(str(entry.tools).split("|"))
        if (not set(tools) <= offered or pd.isna(entry.max_output_tokens) or entry.max_output_tokens < OUTPUT_TOKENS
                or tokens + OUTPUT_TOKENS > entry.context_tokens
                or (pd.notna(entry.price_max_input_tokens) and tokens > entry.price_max_input_tokens)):
            continue
        cost = (tokens * entry.input_usd_per_million + OUTPUT_TOKENS * entry.output_usd_per_million) / 1e6
        site, destination = SITES.get(entry.provider, (entry.provider, None))
        rows.append(dict(model=model, label=re.sub(r" \(.*\)$", "", entry.display_name), provider=entry.provider, site=site,
                         destination=destination, cost=float(cost), environment=entry.environment,
                         price_source=entry.source, price_checked=entry.checked_on, historical=False))
    return rows


def _estimate(rows, category, evidence, published, english):
    costs = [row["cost"] for row in rows]
    for row in rows:
        prior, sd = price_prior(category, row["cost"], costs)
        weight = total = 0.0
        ratings = public = 0
        key = (category, row["model"])
        if key in evidence.index:
            history = evidence.loc[key]
            weight, total, ratings = float(history["weight"]), float(history["total"]), int(history["count"])
        if published.get(key):
            # Reviewed public results enter at their conservative (Wilson lower bound) score.
            public = int(published[key]["samples"])
            weight += public
            total += public * float(published[key]["lower_score"])
        quality, width = combine(prior, sd, weight, total)
        level = confidence(width) if ratings or public else "low"
        reason = "ratings" if ratings else "public" if public else "prior_only" if english else "non_english"
        row.update(quality=quality, prior=prior, half_width=width, confidence=level, confidence_reason=reason,
                   ratings=ratings, public_samples=public)


def _rank(pool, priority):
    if priority == "Lowest Cost":
        return sorted(pool, key=lambda r: (r["cost"], -r["quality"]))
    if priority == "Best Quality":
        return sorted(pool, key=lambda r: (-r["quality"], r["cost"]))
    top = max(r["cost"] for r in pool) or 1
    return sorted(pool, key=lambda r: (-(.75 * r["quality"] + .25 * (1 - r["cost"] / top)), r["cost"]))


def _reason(choice, pool, priority):
    """A code and values for the one-line reason under the model name."""
    best = max(pool, key=lambda r: (r["quality"], -r["cost"]))
    if priority == "Lowest Cost" or choice["cost"] == min(r["cost"] for r in pool) and choice is not best:
        return "cheapest", {"count": len(pool)}
    if choice is best:
        return ("best_rated" if choice["ratings"] or choice["public_samples"] else "best_prior"), {}
    return "balanced", {"other": best["label"], "share": choice["cost"] / best["cost"]}


def compare(alternative, choice):
    if not (alternative["ratings"] or alternative["public_samples"] or choice["ratings"] or choice["public_samples"]):
        change = "unknown"  # both estimates come only from the price prior: no real comparison
    else:
        diff = alternative["quality"] - choice["quality"]
        change = "similar" if abs(diff) < SIMILAR else "better" if diff > 0 else "worse"
    return dict(alternative, quality_change=change, cost_ratio=alternative["cost"] / choice["cost"])


def recommendation(db_path, task, priority="Balanced", budget=DEFAULT_BUDGET, floor=DEFAULT_QUALITY_FLOOR,
                   demo=False, category=None, choose=None):
    """Recommend one catalog model. category overrides the detected task type; choose swaps in an alternative."""
    if not isinstance(task, str) or not 0 < len(task.strip()) <= 6000:
        raise ValueError("Enter one task, up to 6,000 characters.")
    if priority not in PRIORITIES or (category is not None and category not in CATEGORIES):
        raise ValueError("Choose an available recommendation option.")
    detected, _, method = classify(task)
    uncertain = category is None and method == "default"
    category = category or detected
    tools = analyze(task)[1]
    registry = load_registry()
    with database(db_path) as db:
        if not demo:
            registry = apply_verified(db, registry)
        published = current_rows(db, registry) if not demo else {}
        evidence = _personal(db, registry)
    rows = _eligible(registry, task, tools)
    base = {"category": category, "category_uncertain": uncertain, "tools": tools, "difficulty": difficulty(task),
            "length": len(task)}
    if not rows:
        return {**base, "recommendation": None, "alternatives": [], "relaxed": None,
                "reason_code": "needs_tools" if tools else "no_model"}
    _estimate(rows, category, evidence, published, mostly_ascii(task))
    cheap = [r for r in rows if r["cost"] <= budget]
    good = [r for r in rows if r["quality"] >= floor]
    pool = [r for r in cheap if r in good]
    relaxed = None
    if not pool:
        # Never a dead end: say which limit could not be met and recommend from what is left.
        relaxed = "quality" if cheap else "budget" if good else "budget_and_quality"
        pool = cheap or good or rows
    ranked = _rank(pool, priority)
    choice = next((r for r in ranked if r["model"] == choose), ranked[0])
    reason, values = _reason(choice, pool, priority)
    mean, slope, sd, correlation, models = price_fit()[category]
    return {**base, "recommendation": choice, "relaxed": relaxed, "reason_code": None,
            "reason": reason, "reason_values": values,
            "alternatives": [compare(r, choice) for r in ranked if r is not choice][:3],
            "why": {"catalog_size": len(rows), "reference_models": models, "price_correlation": correlation,
                    "budget": budget, "floor": floor}}

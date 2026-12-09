"""Shared local recommendation flow for the app and the paired browser.

The pick is always a model from today's catalog (data/model_registry.csv). Its quality estimate starts from
the price prior in src/catalog_estimates.py and is updated by your ratings and by reviewed public results.
Single tasks need no optimizer: the choice is a ranking. Integer programming stays on the Batch page.

Per-prompt predictors (Ridge, multilingual kNN) are not used for the ranking: over 5 seeds they ranked models
worse than the task type's mean (experiments/v3_3/prediction_compare.csv). The prompt's embedding only says
whether it resembles anything in the benchmark; when it does not, confidence is low and the card says why.
"""
from functools import lru_cache
import json
import math
import re

import numpy as np
import pandas as pd

from src.benchmarks.prior import benchmark_prior, catalog_key, model_map
from src.catalog_estimates import PRIOR_WEIGHT, combine, confidence, price_fit, price_prior
from src import bandit, pacing
from src.classifier import classify
from src.collectors.base import database
from src.config import CATEGORIES, CONFORMAL_ALPHA, DEFAULT_QUALITY_FLOOR
from src.ml import embedding
from src.ml.conformal import margin
from src.ml.knn import SNAPSHOT as KNN_SNAPSHOT, KnnPredictor
from src.model_updates.catalog import apply_verified
from src.personalization import rating_evidence
from src.plan import get_plan
from src.public_evidence import current_rows
from src.state import browser_feedback, load_registry
from src.access import usable
from src.task_analyzer import required_tools, demand, difficulty
from src.tokens import estimate_tokens

PRIORITIES = ("Balanced", "Best Quality", "Lowest Cost")
PRIOR_SOURCE = "benchmark"  # experiments/v3_4/prior_compare_summary.json: decision under the pre-set rule
OUTPUT_TOKENS = 500
# Where each provider's own chat site is: the button opens it, the user picks the model there.
SITES = {"OpenAI": ("ChatGPT", "https://chatgpt.com/"), "Anthropic": ("Claude", "https://claude.ai/"),
         "Google": ("Gemini", "https://gemini.google.com/"), "DeepSeek": ("DeepSeek", "https://chat.deepseek.com/"),
         "xAI": ("Grok", "https://grok.com/"), "Alibaba Cloud": ("Qwen", "https://chat.qwen.ai/"),
         "Mistral": ("Le Chat", "https://chat.mistral.ai/")}


def mostly_ascii(task):
    """True when most characters are ASCII, like the English prompts behind the reference data."""
    letters = [c for c in task if not c.isspace()]
    return bool(letters) and sum(ord(c) < 128 for c in letters) / len(letters) >= 0.8


@lru_cache(maxsize=1)
def knn_predictor():
    return KnnPredictor() if KNN_SNAPSHOT.exists() else None


def evidence_status(task):
    """(status, nearest similarity): matched, out_of_distribution, or embeddings_off (hosted, off, missing)."""
    vector = embedding.encode_ready([task])
    neighbours = knn_predictor() if vector is not None else None
    if neighbours is None:
        return "embeddings_off", None
    _, _, nearest = neighbours.predict_embeddings(vector)
    similarity = float(nearest[0])
    return ("matched" if similarity >= neighbours.ood_threshold else "out_of_distribution"), similarity


RESERVE_RECORDS = 50  # the most recent measured records used for the reserve


def output_reserve(db, alpha=CONFORMAL_ALPHA):
    """Conformal upper bound on output tokens from your own measured records, or None with too few of them.

    Residual = measured output − OUTPUT_TOKENS; the bound is OUTPUT_TOKENS + margin(), the same function as the
    prior's width. With fewer than ⌈1/α⌉ − 1 records the rank does not exist and there is no reserve.
    """
    rows = pd.read_sql_query(
        """SELECT output_tokens FROM usage_events WHERE token_measurement='measured' AND output_tokens > 0
           ORDER BY timestamp DESC LIMIT ?""", db, params=(RESERVE_RECORDS,))
    if rows.empty:
        return None
    residual = pd.DataFrame({"r": rows.output_tokens.astype(float) - OUTPUT_TOKENS})
    extra = float(margin(0.0 * residual, residual, alpha)["r"])
    if not math.isfinite(extra):
        return None
    return {"records": len(rows), "alpha": alpha, "output_tokens": int(OUTPUT_TOKENS + extra)}


def _since_explore(db, advance=None):
    """Recommendations since the last exploration (stored locally); advance=True/False records one more."""
    db.execute("CREATE TABLE IF NOT EXISTS ux_preferences(key TEXT PRIMARY KEY,value TEXT)")
    row = db.execute("SELECT value FROM ux_preferences WHERE key='since_explore'").fetchone()
    since = int(row[0]) if row else 0  # never explore on the first recommendations
    if advance is not None:
        db.execute("INSERT OR REPLACE INTO ux_preferences VALUES('since_explore',?)", (str(0 if advance else since + 1),))
    return since


def _personal(db, registry):
    outcomes = pd.read_sql_query(
        """SELECT timestamp, task_category, model_id AS model_used, model_version, quality_score
           FROM usage_events WHERE quality_measurement IN ('observed','user_rating')""", db)
    versions = outcomes.model_used.map(registry.version)
    outcomes = outcomes[outcomes.model_version.isna() | outcomes.model_version.eq(versions)]
    personal = pd.concat([pd.read_sql_query("SELECT timestamp, task_category, model_used, quality_score FROM history", db),
                          browser_feedback(db)], ignore_index=True)
    return rating_evidence(pd.concat([personal, outcomes], ignore_index=True), 30)


def tier_prices(entry, input_tokens):
    """(input, output) per million tokens for a request of this many input tokens: the vendor's input-length
    tier when the catalog has several (price_tiers), otherwise the row's single price."""
    tiers = entry.get("price_tiers") if hasattr(entry, "get") else None
    if isinstance(tiers, str) and tiers:
        ordered = sorted(json.loads(tiers), key=lambda t: t["up_to_input_tokens"] is None)
        chosen = next((t for t in ordered if t["up_to_input_tokens"] is None or input_tokens <= t["up_to_input_tokens"]),
                      ordered[-1])
        return float(chosen["input"]), float(chosen["output"])
    return float(entry.input_usd_per_million), float(entry.output_usd_per_million)


def _eligible(registry, task, tools, output_upper=OUTPUT_TOKENS):
    """Catalog rows that support the needed tools and fit the task, with the estimated cost per task and its
    upper bound (output_upper output tokens instead of OUTPUT_TOKENS)."""
    tokens = estimate_tokens(task) or 1
    rows = []
    for model, entry in registry.iterrows():
        offered = set(str(entry.tools).split("|"))
        # An unknown limit (the official page does not state it) does not exclude a model; a known one that is
        # too small does.
        if (not set(tools) <= offered
                or isinstance(entry.get("shuts_down_soon"), (bool, np.bool_)) and entry.get("shuts_down_soon")
                or (pd.notna(entry.max_output_tokens) and entry.max_output_tokens < OUTPUT_TOKENS)
                or (pd.notna(entry.context_tokens) and tokens + OUTPUT_TOKENS > entry.context_tokens)
                or (pd.notna(entry.price_max_input_tokens) and tokens > entry.price_max_input_tokens)):
            continue
        price_in, price_out = tier_prices(entry, tokens)
        cost = (tokens * price_in + OUTPUT_TOKENS * price_out) / 1e6
        upper = cost + (output_upper - OUTPUT_TOKENS) * price_out / 1e6
        site, destination = SITES.get(entry.provider, (entry.provider, None))
        rows.append(dict(model=model, label=re.sub(r" \(.*\)$", "", entry.display_name), provider=entry.provider, site=site,
                         destination=destination, cost=float(cost), cost_upper=float(upper), environment=entry.environment,
                         price_source=entry.source, price_checked=entry.checked_on, historical=False))
    return rows


def _estimate(rows, category, evidence, published, unsure, prior_source="price", chinese=False):
    """unsure: None, or why the prompt's evidence is weak (out_of_distribution / embeddings_off).
    prior_source: "benchmark" (public benchmarks, src/benchmarks/prior.py; the price prior only for models no
    benchmark lists) or "price" (the v3.3 price prior for every model)."""
    costs = [row["cost"] for row in rows]
    bench = {}
    if prior_source == "benchmark":
        keys = {row["model"]: catalog_key(row["model"]) for row in rows}
        # Percentiles against every mapped catalog model, not just this request's pool: a model's estimate must not
        # change because others were filtered out (shutting down, not in the user's subscriptions, too small).
        reference = tuple(sorted(set(model_map()["catalog"]) | {k for k in keys.values() if k}))
        found = benchmark_prior(category, reference, chinese)
        bench = {model: found.get(key) for model, key in keys.items() if key}
    for row in rows:
        known = bench.get(row["model"])
        if known:
            prior, prior_width = known["prior"], known["width"]
            row.update(prior_basis=known["basis"], prior_reasons=known["reasons"], prior_level=known["level"])
        else:
            prior, prior_width = price_prior(category, row["cost"], costs)
            row.update(prior_basis=[{"source": "price"}], prior_reasons=[], prior_level="low")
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
        quality, width = combine(prior, prior_width, weight, total)
        if known and not (ratings or public):
            # A benchmark prior is about the model, not about how close the prompt is to RouterBench.
            level, reason = known["level"], "benchmark"
        else:
            level = confidence(width) if (ratings or public) and unsure != "out_of_distribution" else "low"
            reason = ("out_of_distribution" if unsure == "out_of_distribution" else "ratings" if ratings
                      else "public" if public else unsure or "prior_only")
        row.update(quality=quality, prior=prior, half_width=width, weight=weight, confidence=level, confidence_reason=reason,
                   ratings=ratings, public_samples=public)


# V3.4: how much Balanced weighs quality, and the default floor, by how much model the task needs
# (task_analyzer.demand). Hard tasks: the highest estimated quality, cost only breaks ties (a wrong proof costs
# more than the cents saved). Easy tasks: every model above the floor is good enough, so the cheapest wins.
# The low-demand floor of 0.3 lets cheap models in when the user has not set a floor; a floor the user sets is
# always kept. Run 3 in experiments/v3_4 used .95 / .75 / .4 and is kept; these are the run 4 values.
DEMAND_WEIGHT = {"high": 1.0, "normal": .75, "low": 0.0}
DEMAND_FLOOR = {"high": DEFAULT_QUALITY_FLOOR, "normal": DEFAULT_QUALITY_FLOOR, "low": .3}


def _rank(pool, priority, pace=None, weight=.75):
    """pace: this month's λ and per-task budget (src/pacing.py). Balanced subtracts λ · cost / per-task budget.
    weight: the share of quality in the Balanced score (DEMAND_WEIGHT)."""
    if not pool:
        return []
    if priority == "Lowest Cost":
        return sorted(pool, key=lambda r: (r["cost"], -r["quality"]))
    if priority == "Best Quality":
        return sorted(pool, key=lambda r: (-r["quality"], r["cost"]))
    top = max(r["cost"] for r in pool) or 1
    penalty = (pace["lambda"] / pace["per_task"]) if pace and pace["lambda"] > 0 else 0.0
    return sorted(pool, key=lambda r: (-(weight * r["quality"] + (1 - weight) * (1 - r["cost"] / top)
                                         - penalty * r["cost"]),
                                       r["cost"], -r["quality"]))


def _reason(choice, pool, priority, budget=None, rows=()):
    """A code and values for the one-line reason under the model name."""
    best = max(pool, key=lambda r: (r["quality"], -r["cost"]))
    if priority == "Lowest Cost" or choice["cost"] == min(r["cost"] for r in pool) and choice is not best:
        return "cheapest", {"count": len(pool)}
    if choice is best and budget is not None and any(r["quality"] > best["quality"] for r in rows):
        # The best the budget allows is not the best there is: say so instead of calling it the strong tier.
        return "best_in_budget", {"budget": budget}
    if choice is best:
        return ("best_rated" if choice["ratings"] or choice["public_samples"] else "best_prior"), {}
    return "balanced", {"other": best["label"], "share": choice["cost"] / best["cost"]}


def _signals(row):
    """Evidence comparable within the same task category and operating mode."""
    signals = set()
    if row.get("comparison_available") is False:
        return signals
    if row.get("ratings"):
        signals.add(("ratings",))
    if row.get("public_samples"):
        signals.add(("public",))
    for basis in row.get("prior_basis", ()):
        if basis["source"] != "price":
            signals.update((basis["source"], metric, basis.get("date")) for metric in basis.get("metrics", ()))
    return signals


def compare(alternative, choice):
    change = "unknown"
    if (_signals(alternative) & _signals(choice)
            and all(math.isfinite(r.get("half_width", math.inf)) and r["half_width"] >= 0
                    for r in (alternative, choice))):
        gap = alternative["quality"] - choice["quality"]
        width = alternative["half_width"] + choice["half_width"]
        change = "better" if gap > width else "worse" if gap < -width else "similar"
    ratio = alternative["cost"] / choice["cost"] if choice["cost"] and alternative["cost"] else None
    return dict(alternative, quality_change=change, cost_ratio=ratio)


def recommendation(db_path, task, priority="Balanced", budget=None, floor=None,
                   demo=False, category=None, choose=None, prior_source=None, registry=None):
    """Recommend one catalog model. category overrides the detected task type; choose swaps in an alternative.

    budget: the most one task may cost. None means: the per-task share of the monthly budget when one is set in
    Settings, otherwise no hard cap (the estimated cost is still shown). floor: None means the default quality
    floor, which the page calls a default requirement rather than the user's own limit."""
    floor_set = floor is not None
    if not isinstance(task, str) or not 0 < len(task.strip()) <= 6000:
        raise ValueError("Enter one task, up to 6,000 characters.")
    if priority not in PRIORITIES or (category is not None and category not in CATEGORIES):
        raise ValueError("Choose an available recommendation option.")
    detected, _, method = classify(task)
    uncertain = category is None and method == "default"
    category = category or detected
    need = demand(task, category)
    weight = DEMAND_WEIGHT[need]
    floor = DEMAND_FLOOR[need] if floor is None else floor
    tools = required_tools(task)
    prior_source = prior_source or PRIOR_SOURCE
    registry = load_registry() if registry is None else registry
    with database(db_path) as db:
        if not demo:
            registry = apply_verified(db, registry)
        published = current_rows(db, registry) if not demo else {}
        evidence = _personal(db, registry)
        reserve = output_reserve(db)
    pace = None if demo else pacing.month_lambda(db_path)
    budget_source = "manual" if budget is not None else "monthly" if pace else "none"
    if budget is None and pace:
        budget = pace["per_task"]
    quota = {} if demo else pacing.blocked(db_path, registry)
    status, similarity = evidence_status(task)
    unsure = ("out_of_distribution" if status == "out_of_distribution"
              else "embeddings_off" if status == "embeddings_off" and not mostly_ascii(task) else None)
    rows = _eligible(registry, task, tools, reserve["output_tokens"] if reserve else OUTPUT_TOKENS)
    # Spec 2.4: only models the user can use (their subscriptions and API vendors); nothing ticked = all.
    mine = get_plan(db_path) if not demo else {"subscriptions": [], "api_vendors": []}
    access = usable(registry, mine["subscriptions"], mine["api_vendors"])
    if access is not None:
        rows = [dict(r, access=access[r["model"]]) for r in rows if r["model"] in access]
    quota_blocked = [{"model": r["model"], "label": r["label"], **quota[r["model"]]} for r in rows if r["model"] in quota]
    rows = [r for r in rows if r["model"] not in quota]
    base = {"pacing": pace, "quota_blocked": quota_blocked,"category": category, "category_uncertain": uncertain, "tools": tools, "difficulty": difficulty(task), "demand": need,
            "length": len(task), "evidence_status": status, "nearest_similarity": similarity,
            # P6: off / ready / installing / missing / failed, shown when a non-English prompt could not be matched
            "matching": embedding.status() if unsure == "embeddings_off" else None,
            "access": {"set": access is not None, "subscriptions": mine["subscriptions"],
                       "api_vendors": mine["api_vendors"]}}
    if not rows:
        return {**base, "recommendation": None, "alternatives": [], "relaxed": None, "exploring": False,
                "reason_code": "needs_tools" if tools else "no_usable_model" if access is not None else "no_model"}
    _estimate(rows, category, evidence, published, unsure, prior_source, chinese=not mostly_ascii(task))
    # The budget is checked against the cost upper bound (the reserve), so a long answer rarely overspends.
    cheap = rows if budget is None else [r for r in rows if r["cost_upper"] <= budget]
    good = [r for r in rows if r["quality"] >= floor]
    pool = [r for r in cheap if r in good]
    relaxed = None
    if not pool:
        # Never a dead end: say which limit could not be met and recommend from what is left.
        relaxed = "quality" if cheap else "budget" if good else "budget_and_quality"
        pool = cheap or good or rows
    ranked = _rank(pool, priority, pace, weight)
    # Alternatives come first from the pool, then from in-budget models under the floor (marked), so the card
    # always has something to compare with.
    outside = _rank([r for r in (cheap or rows) if r not in pool], priority, pace, weight)
    for row in rows:
        row["below_floor"] = row not in pool and row["quality"] < floor
    choice = next((r for r in ranked + outside if r["model"] == choose), ranked[0])
    exploring = False
    # Off unless turned on in Settings: in the simulation it did not beat the half-life average.
    if choose is None and priority == "Balanced" and not demo and len(ranked) > 1 and get_plan(db_path)["explore"]:
        # Thompson sampling over the pool, at most 1 in EXPLORE_EVERY, never more than EXPLORE_COST × the cost.
        top = max(r["cost"] for r in ranked) or 1
        penalty = (pace["lambda"] / pace["per_task"]) if pace and pace["lambda"] > 0 else 0.0
        costs = np.array([r["cost"] for r in ranked])
        strength = np.array([PRIOR_WEIGHT + r["weight"] for r in ranked])
        with database(db_path) as db:
            since = _since_explore(db)
            index, exploring = bandit.thompson_pick(
                [r["quality"] for r in ranked], strength, costs, 0, since, np.random.default_rng(),
                lambda q: weight * q + (1 - weight) * (1 - costs / top) - penalty * costs)
            _since_explore(db, advance=exploring)
        choice = ranked[index]
    reason, values = _reason(choice, pool, priority, budget, rows)
    mean, slope, sd, correlation, models = price_fit()[category]
    return {**base, "recommendation": choice, "relaxed": relaxed, "reason_code": None, "exploring": exploring,
            "reason": reason, "reason_values": values,
            "alternatives": [compare(r, choice) for r in ranked + outside if r is not choice][:3],
            "why": {"catalog_size": len(rows), "reference_models": models, "price_correlation": correlation,
                    "budget": budget, "budget_source": budget_source, "monthly_budget": pace["budget"] if pace else None,
                    "floor": floor, "floor_set": floor_set, "reserve": reserve, "alpha": CONFORMAL_ALPHA,
                    "prior_margin": choice["half_width"] if not (choice["ratings"] or choice["public_samples"]) else None}}

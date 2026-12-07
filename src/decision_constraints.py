"""Evidence-based filters and metadata-only similarity for local routing."""
from math import log1p

import pandas as pd


def quotas(capacities, limits):
    return {model: min(capacity, limits.get(model, capacity)) for model, capacity in capacities.items()}


def eligible_history(usage, category, environment, effort):
    frame = usage[usage.task_category.eq(category) & usage.environment.eq(environment)]
    return frame if effort is None else frame[frame.reasoning_mode.eq(effort)]


def latency_estimate(history, samples=5):
    durations = pd.to_numeric(history["duration"], errors="coerce").dropna()
    durations = durations[durations >= 0]
    return float(durations.quantile(.9)) if len(durations) >= samples else None


def similar_tasks(query_length, category, archived, limit=5):
    frame = archived[archived.category.eq(category) & archived.prompt_length.notna()].copy()
    frame["length_distance"] = frame.prompt_length.map(lambda n: abs(log1p(n)-log1p(query_length)))
    return frame.sort_values(["length_distance", "created_at"], ascending=[True, False]).head(limit)

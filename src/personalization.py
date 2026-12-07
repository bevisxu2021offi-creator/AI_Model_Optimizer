import pandas as pd


def rating_evidence(history, half_life_days=30, now=None):
    """Aggregate explicit feedback for the exact model and task category."""
    rows = history[history["quality_score"].between(0, 1)].copy()
    dates = pd.to_datetime(rows["timestamp"], utc=True, errors="coerce", format="mixed")
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    rows = rows[dates.notna() & (dates <= now)].copy()
    age = (now - dates.loc[rows.index]).dt.total_seconds() / 86400
    rows["weight"] = 0.5 ** (age / half_life_days)
    rows["weighted"] = rows["weight"] * rows["quality_score"]
    return rows.groupby(["task_category", "model_used"]).agg(
        count=("quality_score", "count"), weight=("weight", "sum"), total=("weighted", "sum"))

"""Spec 6.3: a monthly budget kept by a dual price, and subscription message quotas as capacity limits.

Monthly budget (primal–dual pacing, as in ParetoBandit's budget controller and PILOT's online knapsack):
λ is the Lagrange multiplier of "spend ≤ budget this month". Each day it moves by a subgradient step,
    λ ← max(0, λ + STEP · (spend that day − budget / days) / (budget / days)),
so it rises while you spend faster than the budget allows and falls back to 0 when you slow down. The single
task recommendation then subtracts λ · cost / per-task budget from the balanced score (q − λ·c with cost in
units of what one task may spend). The per-task budget is the monthly budget over the tasks expected this
month at the current rate.

Quotas: rows of {model (display name), messages, hours}. A model whose messages in the last `hours` hours
reached the limit is left out of the recommendation, and the result says which one and why.
"""
import calendar
from datetime import datetime, timedelta, timezone
import re

import pandas as pd

from src.collectors.base import database
from src.plan import get_plan
from src.state import load_registry
from src.usage_summary import row_estimate

STEP = 0.2


def _between(db, start, end, columns="*"):
    """Events with start <= timestamp <= end, compared as times (stored formats vary: Z, +00:00, no seconds)."""
    selected = "*" if columns == "*" else f"{columns}, timestamp"
    rows = pd.read_sql_query(f"SELECT {selected} FROM usage_events WHERE timestamp >= ?", db,
                             params=((start - timedelta(days=1)).date().isoformat(),))
    stamps = pd.to_datetime(rows.timestamp, utc=True, format="mixed", errors="coerce")
    keep = stamps.notna() & (stamps >= start) & (stamps <= end)
    return rows[keep].assign(when=stamps[keep])


def dual_price(daily_spend, budget, days_in_month, step=STEP):
    target = budget / days_in_month
    value = 0.0
    for spent in daily_spend:
        value = max(0.0, value + step * (spent - target) / target)
    return value


def month_lambda(db_path, now=None):
    """λ and the per-task budget for this month, or None when no monthly budget is set."""
    budget = get_plan(db_path)["monthly_budget"]
    if not budget:
        return None
    now = now or datetime.now(timezone.utc)
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    days = calendar.monthrange(now.year, now.month)[1]
    with database(db_path) as db:
        rows = _between(db, start, now)
    rows = rows.assign(day=rows.when.dt.day)
    registry = load_registry()
    rows["spend"] = [float(r["actual_cost"]) if pd.notna(r.get("actual_cost")) else (row_estimate(r, registry) or 0.0)
                     for r in rows.to_dict("records")]
    daily = rows.groupby("day").spend.sum().reindex(range(1, now.day + 1), fill_value=0.0)
    elapsed = (now.day - 1 + (now.hour * 3600 + now.minute * 60 + now.second) / 86400) / days
    expected = len(rows) / max(elapsed, 1 / (24 * days)) if len(rows) else days  # tasks this month at this rate
    return {"lambda": dual_price(daily.tolist(), budget, days), "per_task": budget / max(expected, 1),
            "spent": float(rows.spend.sum()), "budget": float(budget), "target": budget * elapsed}


def _key(text):
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def quota_use(db_path, rows, registry, now=None):
    """{model_id: {used, limit, hours}} for each quota row whose display name is in the catalog."""
    now = now or datetime.now(timezone.utc)
    names = {entry.display_name: model for model, entry in registry.iterrows()}
    result = {}
    with database(db_path) as db:
        for row in rows:
            model = names.get(row.get("model"))
            if model is None or not row.get("messages") or not row.get("hours"):
                continue
            seen = _between(db, now - timedelta(hours=float(row["hours"])), now, "model_id").model_id
            label = re.sub(r" \(.*\)$", "", registry.loc[model, "display_name"])
            wanted = {_key(model), _key(label)}
            result[model] = {"used": int(seen.map(_key).isin(wanted).sum()), "limit": int(row["messages"]),
                             "hours": int(row["hours"])}
    return result


def blocked(db_path, registry, now=None):
    """Models whose subscription quota is used up right now, with the counts."""
    plan = get_plan(db_path)
    if not plan["quotas"].get("rows"):
        return {}
    use = quota_use(db_path, plan["quotas"].get("rows", []), registry, now)
    return {model: value for model, value in use.items() if value["used"] >= value["limit"]}

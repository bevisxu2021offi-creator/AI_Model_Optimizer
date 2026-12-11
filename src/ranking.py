"""D3: the one ranking step every recommendation goes through: the Lab (whole catalog, quick_recommend) and the
home page, extension and hooks (the user's own entries, entry_recommend).

rank() keeps the rows that meet the quality floor and the budget, orders them by the user's priority, and, when
nothing meets both, says which limit was relaxed instead of leaving a dead end (relax=True) or returns nothing
so the caller can explain the exclusion (relax=False). compare() labels an alternative against the pick.
"""
import math

from src.config import DEFAULT_QUALITY_FLOOR

PRIORITIES = ("Balanced", "Best Quality", "Lowest Cost")
# V3.4: how much Balanced weighs quality, and the default floor, by how much model the task needs
# (task_analyzer.demand). Hard tasks: the highest estimated quality, cost only breaks ties (a wrong proof costs
# more than the cents saved). Easy tasks: every model above the floor is good enough, so the cheapest wins.
# The low-demand floor of 0.3 lets cheap models in when the user has not set a floor; a floor the user sets is
# always kept. Run 3 in experiments/v3_4 used .95 / .75 / .4 and is kept; these are the run 4 values.
DEMAND_WEIGHT = {"high": 1.0, "normal": .75, "low": 0.0}
DEMAND_FLOOR = {"high": DEFAULT_QUALITY_FLOOR, "normal": DEFAULT_QUALITY_FLOOR, "low": .3}


def order(pool, priority, pace=None, weight=.75):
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



def rank(rows, priority, floor, *, budget=None, pace=None, weight=.75, relax=True):
    """Returns ranked (the pool in order), outside (the rest in order, for alternatives), pool and relaxed.
    The budget is checked against each row's cost upper bound, so a long answer rarely overspends."""
    cheap = rows if budget is None else [r for r in rows if r["cost_upper"] <= budget]
    good = [r for r in rows if r["quality"] >= floor]
    pool = [r for r in cheap if r in good]
    relaxed = None
    if not pool and relax and rows:
        # Never a dead end: say which limit could not be met and recommend from what is left.
        relaxed = "quality" if cheap else "budget" if good else "budget_and_quality"
        pool = cheap or good or rows
    outside = order([r for r in (cheap or rows) if r not in pool], priority, pace, weight)
    return {"ranked": order(pool, priority, pace, weight), "outside": outside, "pool": pool, "relaxed": relaxed}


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



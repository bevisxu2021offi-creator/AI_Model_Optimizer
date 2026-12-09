"""The user's plan and budget (Settings → My plan and budget): pay-as-you-go API, subscription, or both."""
import json

from src.collectors.base import database

PLANS = ("api", "subscription", "both")


def _table(db):
    db.execute("CREATE TABLE IF NOT EXISTS plan_settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)")


def get_plan(path):
    with database(path) as db:
        _table(db)
        values = {row["key"]: json.loads(row["value"]) for row in db.execute("SELECT * FROM plan_settings")}
    return {"plan": values.get("plan", "api"), "monthly_budget": values.get("monthly_budget"),
            "quotas": values.get("quotas", {}), "explore": bool(values.get("explore", False))}


def save_plan(path, **values):
    if "plan" in values and values["plan"] not in PLANS:
        raise ValueError("Choose an available plan.")
    budget = values.get("monthly_budget")
    if budget is not None and not (isinstance(budget, (int, float)) and budget >= 0):
        raise ValueError("The monthly budget must be zero or more.")
    with database(path) as db:
        _table(db)
        for key, value in values.items():
            db.execute("INSERT OR REPLACE INTO plan_settings VALUES(?,?)", (key, json.dumps(value)))

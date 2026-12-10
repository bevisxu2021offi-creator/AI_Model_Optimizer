"""The user's plan and budget (Settings → My plan and budget): pay-as-you-go API, subscription, or both."""
import json

from src.collectors.base import database
from src.recommend_settings import default_access, validate_access

PLANS = ("api", "subscription", "both")


def _table(db):
    db.execute("CREATE TABLE IF NOT EXISTS plan_settings(key TEXT PRIMARY KEY, value TEXT NOT NULL)")


def get_plan(path):
    with database(path) as db:
        _table(db)
        values = {row["key"]: json.loads(row["value"]) for row in db.execute("SELECT * FROM plan_settings")}
    access = values.get("access_config")
    if access is None:   # U3: an answer to the old "how do you pay" question becomes "pay per use: yes / no"
        access = dict(default_access(), allow_api=values.get("plan") in ("api", "both"))
    return {"plan": values.get("plan", "api"), "monthly_budget": values.get("monthly_budget"),
            "access_config": access,
            "quotas": values.get("quotas", {}), "explore": bool(values.get("explore", False)),
            # U19: "spare" (default) keeps the strongest model for when the evidence says it is needed; "always"
            "strongest": values.get("strongest", "spare"),
            # V3.4 spec 2.4: which subscriptions and API vendors the user has (yes / no only, never a key)
            "subscriptions": values.get("subscriptions", []), "api_vendors": values.get("api_vendors", [])}


def save_plan(path, **values):
    if "access_config" in values:
        validate_access(values["access_config"])
    if "plan" in values and values["plan"] not in PLANS:
        raise ValueError("Choose an available plan.")
    budget = values.get("monthly_budget")
    if budget is not None and not (isinstance(budget, (int, float)) and budget >= 0):
        raise ValueError("The monthly budget must be zero or more.")
    if "subscriptions" in values:
        from src.access import plans
        if not set(values["subscriptions"]) <= set(plans()):
            raise ValueError("Choose subscriptions from the list.")
    if values.get("strongest", "spare") not in ("spare", "always"):
        raise ValueError("Choose how to use the strongest model.")
    if "api_vendors" in values and not all(isinstance(v, str) for v in values["api_vendors"]):
        raise ValueError("Choose API vendors from the list.")
    with database(path) as db:
        _table(db)
        for key, value in values.items():
            db.execute("INSERT OR REPLACE INTO plan_settings VALUES(?,?)", (key, json.dumps(value)))

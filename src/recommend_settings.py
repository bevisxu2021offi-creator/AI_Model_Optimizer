"""Versioned product preferences. Credentials and drafts are outside this schema."""
from datetime import date
import math


def default_access():
    return {
        "version": 1, "configured": False, "region": None, "free_entries": [],
        "allow_api": False, "api_monthly": None, "api_per_task": None, "api_billed": None,
        "api_billed_on": None, "consider_subscription": False, "subscription_monthly": None,
    }


def validate_access(config):
    if not isinstance(config, dict) or config.keys() != default_access().keys() or config["version"] != 1:
        raise ValueError("Unsupported recommendation settings.")
    for key in ("configured", "allow_api", "consider_subscription"):
        if not isinstance(config[key], bool):
            raise ValueError("Unsupported recommendation settings.")
    from src.web_routes import WEB
    if config["region"] is not None and config["region"] not in WEB["user_regions"]:
        raise ValueError("Unsupported region.")
    entries = config["free_entries"]
    if not isinstance(entries, list) or any(entry not in {s["free"] for s in WEB["sites"].values()} for entry in entries):
        raise ValueError("Choose free entries from the list.")
    for key in ("api_monthly", "api_per_task", "api_billed", "subscription_monthly"):
        value = config[key]
        if value is not None and (type(value) not in (float, int) or not math.isfinite(value) or value < 0):
            raise ValueError("Budgets and billed costs must be zero or more.")
    confirmed = config["api_billed_on"]
    if confirmed is not None and (not isinstance(confirmed, str) or date.fromisoformat(confirmed) > date.today()):
        raise ValueError("Invalid billing confirmation date.")
    return config

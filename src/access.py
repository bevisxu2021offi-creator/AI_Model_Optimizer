"""Which models this user can actually use (V3.4 spec 2.4, P10): Settings → My plan.

The user ticks the subscriptions they pay for and the vendors whose API they have a key for. Only "has / does
not have" is stored (plan_settings, keys "subscriptions" and "api_vendors"); no key is ever asked for or kept.
Subscription contents come from data/catalog/subscriptions.json, read from each vendor's plan page. Nothing
ticked means "not told yet": every model stays in, and the Recommend page asks.
"""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBSCRIPTIONS = ROOT / "data/catalog/subscriptions.json"


@lru_cache(maxsize=1)
def subscriptions():
    return json.loads(SUBSCRIPTIONS.read_text(encoding="utf-8"))


def plans():
    return subscriptions()["plans"]


def vendors(registry):
    """API vendors in the catalog, in catalog order."""
    return list(dict.fromkeys(registry["provider"]))


def _catalog_id(registry, model):
    if "catalog_model_id" in registry.columns:
        value = registry.at[model, "catalog_model_id"]
        if isinstance(value, str) and value:
            return value
    return model


def usable(registry, chosen_plans, api_vendors):
    """{registry model id: [how the user can use it]} or None when nothing is ticked (all models stay in).

    How: ("subscription", plan id) or ("api", vendor)."""
    if not chosen_plans and not api_vendors:
        return None
    included = {}
    for plan in chosen_plans:
        for entry in plans().get(plan, {}).get("models", []):
            included.setdefault(entry["model"], []).append(("subscription", plan))
    found = {}
    for model in registry.index:
        ways = list(included.get(_catalog_id(registry, model), []))
        if registry.at[model, "provider"] in api_vendors:
            ways.append(("api", registry.at[model, "provider"]))
        if ways:
            found[model] = ways
    return found

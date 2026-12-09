"""Aggregator lists (OpenRouter, LiteLLM): only for discovering new model names and cross-checking prices.

Nothing here ever enters the catalog. The official page always wins (spec 2.1): when an aggregator's price for
a model differs from the official one by more than TOLERANCE, the difference is listed in the diff report as a
conflict, and a model an aggregator lists that the catalog does not know is listed as "seen elsewhere, check
the official page" — never added.
"""
import json
from datetime import date, datetime, timezone

from src.catalog import fetch, schema

OPENROUTER = "https://openrouter.ai/api/v1/models"
LITELLM = "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
LITELLM_LIMIT = 32_000_000  # the LiteLLM file is a few MB
TOLERANCE = 0.02  # relative price difference that counts as a conflict
RECENT_DAYS = 120  # OpenRouter models newer than this are listed as discoveries
# aggregator vendor name → our vendor key (data/catalog/sources.json)
OPENROUTER_VENDORS = {"openai": "openai", "anthropic": "anthropic", "google": "google", "deepseek": "deepseek",
                      "qwen": "alibaba", "moonshotai": "moonshot", "z-ai": "zhipu", "minimax": "minimax",
                      "x-ai": "xai", "mistralai": "mistral"}
LITELLM_VENDORS = {"openai": "openai", "anthropic": "anthropic", "gemini": "google", "deepseek": "deepseek",
                   "dashscope": "alibaba", "moonshot": "moonshot", "zai": "zhipu", "minimax": "minimax",
                   "xai": "xai", "mistral": "mistral"}


def normal(name):
    """Compare names the way the aggregators spell them: claude-sonnet-5.5 == claude-sonnet-5-5."""
    return name.lower().split(":", 1)[0].rsplit("/", 1)[-1].replace(".", "-").replace("_", "-")


def fetch_lists(agent=None):
    """{"openrouter": json | None, "litellm": json | None, "errors": {...}}; robots.txt is checked for both."""
    agent = agent or fetch.sources()["user_agent"]
    result = {"errors": {}}
    for name, url, limit in (("openrouter", OPENROUTER, fetch.LIMIT), ("litellm", LITELLM, LITELLM_LIMIT)):
        try:
            text, _ = fetch.get(url, agent, limit)
            result[name] = json.loads(text)
        except Exception as error:  # noqa: BLE001 - offline, disallowed or malformed: the update goes on without it
            result[name] = None
            result["errors"][name] = f"{type(error).__name__}: {error}"
    return result


def _openrouter_rows(data):
    for model in (data or {}).get("data", []):
        vendor, _, slug = model.get("id", "").partition("/")
        if vendor not in OPENROUTER_VENDORS or ":" in slug:  # :batch, :free and the like are variants
            continue
        pricing = model.get("pricing") or {}
        try:
            prices = (float(pricing["prompt"]) * 1e6, float(pricing["completion"]) * 1e6)
        except (KeyError, TypeError, ValueError):
            prices = None
        outputs = (model.get("architecture") or {}).get("output_modalities") or ["text"]
        yield {"source": "OpenRouter", "vendor": OPENROUTER_VENDORS[vendor], "name": model["id"], "key": normal(slug),
               "prices": prices, "created": model.get("created"), "text": "text" in outputs,
               "url": f"https://openrouter.ai/{model['id']}"}


def _litellm_rows(data):
    for name, value in (data or {}).items():
        if not isinstance(value, dict) or value.get("mode") not in (None, "chat", "responses"):
            continue
        vendor = LITELLM_VENDORS.get(value.get("litellm_provider"))
        if vendor is None:
            continue
        try:
            prices = (float(value["input_cost_per_token"]) * 1e6, float(value["output_cost_per_token"]) * 1e6)
        except (KeyError, TypeError, ValueError):
            prices = None
        yield {"source": "LiteLLM", "vendor": vendor, "name": name, "key": normal(name), "prices": prices,
               "created": None, "text": True, "url": LITELLM}


def _official(record, on):
    """(input, output) of the standard international USD price on day `on`, first input-length tier."""
    if not record["price_schedule"]:
        return None
    try:
        price = schema.price_at(record, on)
    except (ValueError, LookupError):
        return None
    return (price["input"], price["output"]) if price else None


def _differs(a, b):
    return abs(a - b) > TOLERANCE * max(a, b, 1e-9)


def cross_check(records, lists, vendors, on=None):
    """(conflicts, discovered). vendors: {provider display name: vendor key} from sources.json."""
    on = on or datetime.now(timezone.utc).date()
    known = {}
    for record in records:
        vendor = vendors.get(record["provider"])
        for name in [record["model_id"], *record.get("aliases", [])]:
            known[(vendor, normal(name))] = record
    rows = [*_openrouter_rows(lists.get("openrouter")), *_litellm_rows(lists.get("litellm"))]
    conflicts, discovered, seen = [], [], set()
    for row in rows:
        record = known.get((row["vendor"], row["key"]))
        if record is None:
            recent = row["created"] and (on - datetime.fromtimestamp(row["created"], timezone.utc).date()).days <= RECENT_DAYS
            if row["source"] == "OpenRouter" and recent and row["text"] and row["key"] not in seen:
                seen.add(row["key"])
                discovered.append({"name": row["name"], "vendor": row["vendor"], "source": row["source"],
                                   "url": row["url"], "listed_on": datetime.fromtimestamp(row["created"], timezone.utc).date().isoformat(),
                                   "prices": row["prices"]})
            continue
        official = _official(record, on) if record["verification"] == "verified" else None
        if official is None or row["prices"] is None:
            continue
        for field, mine, theirs in zip(("input", "output"), official, row["prices"]):
            if _differs(mine, theirs):
                conflicts.append({"model_id": record["model_id"], "display_name": record["display_name"],
                                  "field": field, "official": round(mine, 6), "aggregator": round(theirs, 6),
                                  "source": row["source"], "aggregator_name": row["name"], "url": row["url"],
                                  "official_url": record["source_url"]})
    discovered.sort(key=lambda item: item["listed_on"], reverse=True)
    return conflicts, discovered

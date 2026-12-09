"""Spec 7.3: organization API usage from OpenAI and Anthropic, read with admin keys kept in the system keychain.

The keys are stored only with `keyring` (macOS Keychain, Windows Credential Locker, Secret Service on Linux).
They are never written to the database, to logs, or into error messages, and the settings page never shows them.

Endpoints (checked against the official docs on 2026-12-08):
* Anthropic, Usage and Cost Analytics API (beta; replaces the legacy usage_report / cost_report for new
  integrations): GET /v1/organizations/analytics/usage and /analytics/cost, header
  anthropic-beta: analytics-usage-cost-2026-08-24, x-api-key = Admin API key. Grouped by model and day; cost
  `amount` is a decimal string in cents. One record per (day, model) holds the tokens and the billed cost.
* OpenAI: GET /v1/organization/usage/completions, Bearer admin key, group_by=model, bucket_width=1d.
  The costs endpoint is not used: its per-model fields could not be confirmed in the docs, so OpenAI records
  carry measured tokens and the app estimates their price from the catalog, marked as an estimate.
Not verified against a live account (no admin key on this machine): only against the documented shapes.
"""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request

import keyring

from src.collectors.base import database, store

SERVICE = "AI Optimizer"
PROVIDERS = {"openai": "OpenAI API", "anthropic": "Anthropic API"}
ANTHROPIC_BETA = "analytics-usage-cost-2026-08-24"
ANTHROPIC_VERSION = "2026-10-21"
ANTHROPIC = "https://api.anthropic.com/v1/organizations/analytics/"
OPENAI = "https://api.openai.com/v1/organization/usage/completions"


class MissingKey(Exception):
    pass


class ApiError(Exception):
    pass


def _user(provider):
    if provider not in PROVIDERS:
        raise ValueError("Choose OpenAI or Anthropic.")
    return f"{provider}-admin"


def save_key(provider, key):
    key = (key or "").strip()
    if not key:
        raise ValueError("Paste the admin key first.")
    keyring.set_password(SERVICE, _user(provider), key)


def has_key(provider):
    return bool(keyring.get_password(SERVICE, _user(provider)))


def delete_key(provider):
    try:
        keyring.delete_password(SERVICE, _user(provider))
    except Exception:  # already gone
        pass


def http_get(url, headers, params):
    query = urllib.parse.urlencode(params, doseq=True)
    request = urllib.request.Request(f"{url}?{query}", headers={**headers, "User-Agent": "AI-Optimizer"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:  # the message names the status only, never the headers
        raise ApiError(f"HTTP {error.code} from {urllib.parse.urlsplit(url).netloc}") from None
    except urllib.error.URLError as error:
        raise ApiError(f"Could not reach {urllib.parse.urlsplit(url).netloc}: {error.reason}") from None


def _pages(get, url, headers, params):
    page = None
    while True:
        body = get(url, headers, {**params, **({"page": page} if page else {})})
        yield body
        if not body.get("has_more") or not body.get("next_page"):
            return
        page = body["next_page"]


def _event_id(provider, day, model):
    return hashlib.sha256(f"{provider}|{day}|{model}".encode()).hexdigest()


def _anthropic(key, start, end, get):
    headers = {"x-api-key": key, "anthropic-version": ANTHROPIC_VERSION, "anthropic-beta": ANTHROPIC_BETA}
    params = {"starting_at": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "ending_at": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "time_bucket_width": "1d", "group_by[]": "model", "limit": 1000}
    rows = {}
    for body in _pages(get, ANTHROPIC + "usage", headers, params):
        for row in body.get("data", []):
            usage, model, day = row.get("usage") or {}, (row.get("group") or {}).get("model"), row["starting_at"]
            creation = usage.get("cache_creation") or {}
            rows[(day, model)] = dict(
                source_event_id=_event_id("anthropic", day, model), timestamp=day, model_id=model,
                input_tokens=usage.get("uncached_input_tokens"), cached_input_tokens=usage.get("cache_read_input_tokens"),
                cache_creation_tokens=sum(v or 0 for v in creation.values()) if creation else None,
                output_tokens=usage.get("output_tokens"), total_tokens=usage.get("total_tokens"),
                token_measurement="measured", environment="API",
                data_confidence="Anthropic Usage and Cost Analytics API")
    for body in _pages(get, ANTHROPIC + "cost", headers, params):
        for row in body.get("data", []):
            key_ = (row["starting_at"], (row.get("group") or {}).get("model"))
            if key_ in rows and (row.get("cost") or {}).get("amount") is not None:
                rows[key_].update(actual_cost=float(row["cost"]["amount"]) / 100, cost_measurement="billed")
    return list(rows.values())


def _openai(key, start, end, get):
    headers = {"Authorization": f"Bearer {key}"}
    params = {"start_time": int(start.timestamp()), "end_time": int(end.timestamp()), "bucket_width": "1d",
              "group_by": "model", "limit": 31}
    rows = []
    for body in _pages(get, OPENAI, headers, params):
        for bucket in body.get("data", []):
            day = datetime.fromtimestamp(bucket["start_time"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            for result in bucket.get("results", []):
                model = result.get("model")
                tokens_in, tokens_out = result.get("input_tokens") or 0, result.get("output_tokens") or 0
                rows.append(dict(source_event_id=_event_id("openai", day, model), timestamp=day, model_id=model,
                                 input_tokens=tokens_in, output_tokens=tokens_out,
                                 cached_input_tokens=result.get("input_cached_tokens"),
                                 total_tokens=tokens_in + tokens_out, token_measurement="measured",
                                 environment="API", data_confidence="OpenAI organization usage API"))
    return rows


def sync(db_path, provider, days=30, now=None, get=http_get):
    """Fetch the last `days` days and store one record per (day, model). Returns the number of new records."""
    key = keyring.get_password(SERVICE, _user(provider))
    if not key:
        raise MissingKey(provider)
    end = (now or datetime.now(timezone.utc)).replace(minute=0, second=0, microsecond=0)
    start = (end - timedelta(days=days)).replace(hour=0)
    rows = (_anthropic if provider == "anthropic" else _openai)(key, start, end, get)
    with database(db_path) as db:
        before = db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
        store(db, PROVIDERS[provider], rows, update=True)
        return db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0] - before

"""Versioned updates for documented, exact-snapshot public prices."""
import json
import re
from datetime import datetime, timezone
import requests

from src.model_updates import providers

MODEL_ID = "gpt-5.4-mini-2026-03-17"
SOURCE = "https://developers.openai.com/api/docs/models/gpt-5.4-mini.md"
RATES = {"Input": "input_usd_per_million", "Cached input": "cached_input_usd_per_million",
         "Output": "output_usd_per_million"}
LIMITS = {"context_tokens": r"^- ([\d,]+) context window$",
          "max_output_tokens": r"^- ([\d,]+) max output tokens$",
          "price_max_input_tokens": r"^- Maximum input tokens: ([\d,]+)$"}


def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS catalog_checks (
        id INTEGER PRIMARY KEY, checked_at TEXT NOT NULL, model_id TEXT NOT NULL,
        source TEXT NOT NULL, status TEXT NOT NULL, values_json TEXT
    )""")


def parse_official(markdown):
    details, delimiter, remainder = markdown.partition("## Pricing")
    if not delimiter or f"Default snapshot: `{MODEL_ID}`" not in details:
        raise ValueError("Exact default snapshot has changed. Manual review required.")
    pricing = remainder.split("\n## ", 1)[0]
    rates = {}
    for label, field in RATES.items():
        hits = re.findall(rf"^\| {re.escape(label)} \| \$([\d.]+) \| 1M tokens \|$", pricing, re.M)
        if len(hits) != 1 or not 0 < float(hits[0]) < 100_000:
            raise ValueError("The pricing table could not be verified.")
        rates[field] = float(hits[0])
    for field, pattern in LIMITS.items():
        match = re.search(pattern, details, re.M)
        if match is None:
            raise ValueError("A required token limit is missing.")
        rates[field] = int(match[1].replace(",", ""))
    if max(rates["max_output_tokens"], rates["price_max_input_tokens"]) > rates["context_tokens"]:
        raise ValueError("Token limits are inconsistent.")
    return rates


def fetch_public(url):
    with requests.get(url, headers={"Accept": "text/markdown"}, timeout=10,
                      allow_redirects=False, stream=True) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError("The source redirected. Manual review required.")
        return response.raw.read(256_000, decode_content=True).decode()


def check(db, fetch=None, *, model=MODEL_ID, url=SOURCE, parse=parse_official):
    schema(db)
    status, result = "verified", None
    try:
        result = parse(fetch() if fetch is not None else fetch_public(url))
        if any(not 0 < value < 100_000_000 for value in result.values()):
            raise ValueError("Invalid public catalog value.")
    except (OSError, ValueError, KeyError, IndexError, requests.RequestException) as error:
        status = f"stale: {error}"
        result = None
    db.execute("INSERT INTO catalog_checks(checked_at,model_id,source,status,values_json) VALUES(?,?,?,?,?)",
               (datetime.now(timezone.utc).isoformat(), model, url, status,
                json.dumps(result, sort_keys=True) if result else None))
    return status


def check_all(db):
    feeds = {
        MODEL_ID: (SOURCE, parse_official),
        "gemini-3.1-flash-lite": ("https://aistudio.google.com/docs/models/gemini-3.1-flash-lite.md", providers.gemini),
        "claude-haiku-4-5-20251001": ("https://platform.claude.com/docs/en/models/haiku-4-5/overview.md",
                                    lambda doc: providers.claude(doc, "claude-haiku-4-5-20251001")),
        "claude-sonnet-5-5": ("https://platform.claude.com/docs/en/models/sonnet-5-5/overview.md",
                             lambda doc: providers.claude(doc, "claude-sonnet-5-5")),
        "deepseek-flash": ("https://api-docs.deepseek.com/quick_start/pricing.md", providers.deepseek),
    }
    return {model: check(db, model=model, url=url, parse=parse) for model, (url, parse) in feeds.items()}


def apply_verified(db, frame):
    """Newer verified values from these per-model checks, for the v3.3 list only: a V3.4 catalog version
    (src/catalog/) is read from the official pages as a whole and is not patched model by model."""
    from src.catalog import store
    if store.active_ref() != store.LEGACY:
        return frame
    schema(db)
    for record in db.execute(
        "SELECT c.* FROM catalog_checks c JOIN (SELECT MAX(id) AS id FROM catalog_checks "
        "WHERE status='verified' GROUP BY model_id) latest USING(id)"
    ):
        model = record["model_id"]
        if model in frame.index:
            for field, value in json.loads(record["values_json"]).items():
                frame.loc[model, field] = value
            frame.loc[model, "checked_on"] = record["checked_at"][:10]
    return frame


def schedule(db, cadence=None):
    db.execute("""CREATE TABLE IF NOT EXISTS catalog_schedule (
        id INTEGER PRIMARY KEY CHECK(id=1), cadence TEXT NOT NULL
    )""")
    if cadence is not None:
        if cadence not in {"Off", "Daily", "Weekly"}:
            raise ValueError("Unknown update schedule.")
        db.execute("INSERT OR REPLACE INTO catalog_schedule VALUES (1, ?)", (cadence,))
    row = db.execute("SELECT cadence FROM catalog_schedule WHERE id=1").fetchone()
    return row[0] if row else "Off"


def check_due(db, now=None):
    cadence = schedule(db)
    if cadence == "Off":
        return None
    schema(db)
    latest = db.execute("SELECT checked_at FROM catalog_checks ORDER BY id DESC LIMIT 1").fetchone()
    now = now or datetime.now(timezone.utc)
    limit = 86400 if cadence == "Daily" else 7 * 86400
    if latest and (now - datetime.fromisoformat(latest[0])).total_seconds() < limit:
        return None
    return check_all(db)

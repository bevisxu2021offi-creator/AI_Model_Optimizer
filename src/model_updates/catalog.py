"""Versioned updates for documented, exact-snapshot public prices."""
import json
import re
from datetime import datetime, timezone
import requests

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


def check(db, fetch=None):
    schema(db)
    status, result = "verified", None
    try:
        if fetch is None:
            with requests.get(SOURCE, headers={"Accept": "text/markdown"}, timeout=10,
                              allow_redirects=False, stream=True) as response:
                response.raise_for_status()
                if response.status_code != 200:
                    raise ValueError("The source redirected. Manual review required.")
                markdown = response.raw.read(256_000, decode_content=True).decode()
        else:
            markdown = fetch()
        result = parse_official(markdown)
    except (OSError, ValueError, requests.RequestException) as error:
        status = f"stale: {error}"
    db.execute("INSERT INTO catalog_checks(checked_at,model_id,source,status,values_json) VALUES(?,?,?,?,?)",
               (datetime.now(timezone.utc).isoformat(), MODEL_ID, SOURCE, status,
                json.dumps(result, sort_keys=True) if result else None))
    return status


def apply_verified(db, frame):
    schema(db)
    record = db.execute(
        "SELECT checked_at, values_json FROM catalog_checks WHERE model_id=? AND status='verified' "
        "ORDER BY id DESC LIMIT 1", (MODEL_ID,)).fetchone()
    if record and MODEL_ID in frame.index:
        for field, value in json.loads(record["values_json"]).items():
            frame.loc[MODEL_ID, field] = value
        frame.loc[MODEL_ID, "checked_on"] = record["checked_at"][:10]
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
    return check(db)

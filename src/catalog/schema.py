"""The catalog record (V3.4 spec 2.3) and the rules that read it.

A record keeps everything the official pages say about one model. Unknown values are None, never a guess:
`open_weights: None` means the page did not say. Prices live in `price_schedule`, a list of dated entries:

    {"effective_from": "2027-01-01" | None, "effective_to": "2026-12-31" | None,
     "currency": "USD" | "CNY", "region": "international" | "cn" | ...,
     "kind": "standard" | "promotional",
     "tiers": [{"up_to_input_tokens": 100000 | None, "input": .., "output": .., "cached_input": ..,
                "cache_write": .., "off_peak": {"input": .., "output": ..}, "peak_hours_utc": {...}}]}

Prices are per million tokens. A promotional entry must carry its end date; after it, the standard entry
applies. Tiers are by the input tokens of the whole request (every vendor here bills the whole request at the
tier it falls in). Where a vendor has peak and off-peak prices, the tier's own prices are the peak ones and
`off_peak` holds the lower ones; without a time, the peak price is used so estimates do not undershoot.

`lifecycle` is what the vendor says today (active, legacy, deprecated, retired); `status()` turns it and the
retirement date into one of current / legacy / deprecating / retired for a given day.
"""
from datetime import date, datetime

LIFECYCLES = ("active", "legacy", "deprecated", "retired")
STATUSES = ("current", "legacy", "deprecating", "retired")
VERIFICATION = ("verified", "needs_review")
FIELDS = ("model_id", "provider", "display_name", "aliases", "api_model", "release_date", "deprecation_date",
          "retirement_date", "replacement", "lifecycle", "context_tokens", "max_input_tokens", "max_output_tokens",
          "reasoning", "modalities", "tools", "open_weights", "regions", "consumer_access", "benchmarks",
          "price_schedule", "batch", "source_url", "sources", "checked_on", "verification", "notes")
PRICE_KEYS = ("input", "output")


def _day(value):
    if value is None or isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    return date.fromisoformat(value)


MODALITIES = frozenset({"text", "image", "pdf", "audio", "video", "file"})


def normalized_modalities(value):
    """Read old catalog records without turning an ambiguous format into a specific file capability."""
    if value is None:
        return None
    return {direction: list(dict.fromkeys(kind for kind in value.get(direction, ()) if kind in MODALITIES))
            for direction in ("input", "output")}



def validate(record):
    """Problems with one record, as plain sentences; [] when it is complete."""
    problems = [f"missing field {name}" for name in FIELDS if name not in record]
    if problems:
        return problems
    modalities = record["modalities"]
    if modalities is not None and (not isinstance(modalities, dict)
            or set(modalities) != {"input", "output"}
            or any(not isinstance(values, list) or any(kind not in MODALITIES for kind in values)
                   for values in modalities.values())):
        problems.append("modalities must list verified input and output formats, or be unknown")
    if not record["source_url"] or not str(record["source_url"]).startswith("https://"):
        problems.append("source_url must be an https address of the official page")
    try:
        _day(record["checked_on"]) or problems.append("checked_on is missing")
    except (TypeError, ValueError):
        problems.append("checked_on is not a date")
    if record["lifecycle"] not in LIFECYCLES:
        problems.append(f"lifecycle must be one of {LIFECYCLES}")
    if record["verification"] not in VERIFICATION:
        problems.append(f"verification must be one of {VERIFICATION}")
    if record["verification"] == "verified" and not record["price_schedule"]:
        problems.append("a verified record needs at least one price")
    for entry in record["price_schedule"]:
        if entry.get("kind") == "promotional" and not entry.get("effective_to"):
            problems.append("a promotional price needs an end date (effective_to)")
        if not entry.get("currency") or not entry.get("tiers"):
            problems.append("each price entry needs a currency and tiers")
            continue
        for tier in entry["tiers"]:
            for key in PRICE_KEYS:
                value = tier.get(key)
                if not isinstance(value, (int, float)) or not 0 <= value < 10_000:
                    problems.append(f"{key} price {value!r} is not a number per million tokens")
    for key in ("release_date", "deprecation_date", "retirement_date"):
        try:
            _day(record[key])
        except (TypeError, ValueError):
            problems.append(f"{key} is not a date")
    return problems


def _active(entry, day):
    start, end = _day(entry.get("effective_from")), _day(entry.get("effective_to"))
    return (start is None or start <= day) and (end is None or day <= end)


def _peak(tier, when):
    hours = tier.get("peak_hours_utc")
    if not hours or not isinstance(when, datetime):
        return True
    return when.weekday() in hours["weekdays"] and any(start <= when.hour < end for start, end in hours["hours"])


def price_at(record, when, input_tokens=None, currency="USD", region=None):
    """The prices that apply on `when` (a date, or a UTC datetime for peak hours), or None if none does.

    region None prefers the international price list; promotional entries win over standard ones while they last."""
    day = _day(when)
    entries = [e for e in record["price_schedule"] if e["currency"] == currency and _active(e, day)
               and (region is None or e.get("region") == region)]
    entries.sort(key=lambda e: (e.get("region") != "international", e["kind"] != "promotional"))
    if not entries:
        return None
    tiers = sorted(entries[0]["tiers"], key=lambda t: t["up_to_input_tokens"] is None)
    tokens = input_tokens or 0
    tier = next((t for t in tiers if t["up_to_input_tokens"] is None or tokens <= t["up_to_input_tokens"]), tiers[-1])
    prices = {k: v for k, v in tier.items() if k not in ("off_peak", "peak_hours_utc")}
    if tier.get("off_peak") and not _peak(tier, when):
        prices.update(tier["off_peak"])
    return dict(prices, kind=entries[0]["kind"], effective_to=entries[0].get("effective_to"))


def status(record, when):
    day = _day(when)
    retire = _day(record.get("retirement_date"))
    if record["lifecycle"] == "retired" or retire is not None and day >= retire:
        return "retired"
    if record["lifecycle"] == "deprecated":
        return "deprecating"
    return "legacy" if record["lifecycle"] == "legacy" else "current"


def recommendable(record, when):
    """Verified, not retired, and priced on that day."""
    return (record["verification"] == "verified" and status(record, when) != "retired"
            and price_at(record, when) is not None)


def new_record(model_id, provider, display_name, source_url, checked_on, **values):
    """A record with every field present; unknown values stay None (or empty lists)."""
    record = {name: None for name in FIELDS}
    record.update(model_id=model_id, provider=provider, display_name=display_name, api_model=model_id,
                  aliases=[], tools=[], consumer_access=[], benchmarks=[], price_schedule=[], sources={}, notes=[],
                  lifecycle="active", source_url=source_url, checked_on=str(checked_on), verification="verified")
    record.update(values)
    record["modalities"] = normalized_modalities(record["modalities"])
    return record


def entry(tiers, currency="USD", region="international", kind="standard", effective_from=None, effective_to=None):
    return {"effective_from": effective_from, "effective_to": effective_to, "currency": currency, "region": region,
            "kind": kind, "tiers": tiers}


def tier(input, output, cached_input=None, up_to=None, **extra):
    return {"up_to_input_tokens": up_to, "input": input, "output": output, "cached_input": cached_input, **extra}

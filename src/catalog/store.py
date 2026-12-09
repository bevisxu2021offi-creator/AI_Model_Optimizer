"""Which catalog version the app uses, the updates waiting for review, apply and rollback (V3.4 spec 2.5).

Versions:
    legacy              the v3.3 list in data/model_registry.csv (what the app used before V3.4)
    bundled/<id>        shipped with the code: data/catalog/versions/<id>/
    pending/<id>        written by `run.py catalog update`, waiting for the user: <state>/pending/<id>/
    applied/<id>        a pending update the user applied (moved, never edited): <state>/applied/<id>/

<state> is data/catalog/ (ROUTER_CATALOG_DIR overrides it, e.g. in tests). <state>/active.json names the version
in use and the ones it replaced, newest last; rollback steps back through that list. Replaced versions are never
deleted. With no active.json (a new install, or a v3.3 install upgraded) the newest bundled version is in use and
legacy is the version before it, so Settings can roll back to the v3.3 list. (Stage 2 kept legacy until the user
applied the bundled catalog; stage 4 changed this because a new install then recommended from 8 old models.)
"""
import json
import os
import shutil
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.catalog import fetch, schema

LEGACY = "legacy"
REGISTRY_COLUMNS = ["provider", "version", "environment", "reasoning", "input_usd_per_million", "output_usd_per_million",
                    "context_tokens", "max_output_tokens", "source", "checked_on", "display_name",
                    "cached_input_usd_per_million", "tools", "availability", "subscription_requirements",
                    "price_max_input_tokens"]
SHUTDOWN_NOTICE = 30  # days before a model's shutdown date from which it is no longer recommended
WEB = {"web_search", "google_search"}
FILES = {"apply_patch", "file_editing"}


def state_dir():
    return Path(os.environ.get("ROUTER_CATALOG_DIR") or fetch.CATALOG_DIR)


def bundled_dir():
    return fetch.CATALOG_DIR / "versions"


def legacy_path():
    from src.config import REGISTRY_PATH
    return REGISTRY_PATH


# ------------------------------------------------------------------ versions

def _folder(ref):
    kind, _, name = ref.partition("/")
    base = {"bundled": bundled_dir(), "pending": state_dir() / "pending", "applied": state_dir() / "applied"}.get(kind)
    if base is None or not name or "/" in name or name.startswith("."):
        raise ValueError(f"unknown catalog version {ref!r}")
    return base / name


def legacy_payload():
    """The v3.3 CSV as catalog records, so it can be diffed against and rolled back to."""
    frame = pd.read_csv(legacy_path())
    records = []
    for row in frame.to_dict("records"):
        number = lambda name: None if pd.isna(row.get(name)) else int(row[name])  # noqa: E731
        record = schema.new_record(row["model_id"], row["provider"], row["display_name"], row["source"], row["checked_on"],
                                   lifecycle="legacy" if row.get("availability") == "Legacy API" else "active",
                                   context_tokens=number("context_tokens"), max_output_tokens=number("max_output_tokens"),
                                   price_schedule=[schema.entry([schema.tier(
                                       float(row["input_usd_per_million"]), float(row["output_usd_per_million"]),
                                       None if pd.isna(row.get("cached_input_usd_per_million")) else float(row["cached_input_usd_per_million"]))])],
                                   tools=[] if pd.isna(row.get("tools")) else str(row["tools"]).split("|"),
                                   max_input_tokens=number("price_max_input_tokens"))
        records.append(record)
    return {"version": LEGACY, "fetched_at": None, "models": records}


def load(ref):
    if ref == LEGACY:
        return legacy_payload()
    return json.loads((_folder(ref) / "catalog.json").read_text())


def _active_file():
    return state_dir() / "active.json"


def active_state():
    path = _active_file()
    if path.exists():
        return json.loads(path.read_text())
    shipped = sorted(p.name for p in bundled_dir().glob("*") if (p / "catalog.json").exists())
    if not shipped:
        return {"active": LEGACY, "history": [], "dismissed": []}
    return {"active": f"bundled/{shipped[-1]}", "history": [LEGACY], "dismissed": []}


def _save_state(state):
    path = _active_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=1) + "\n")
    temporary.replace(path)
    _cached_frame.cache_clear()


def active_ref():
    ref = active_state()["active"]
    try:
        if ref != LEGACY:
            _folder(ref)
            if not (_folder(ref) / "catalog.json").exists():
                return LEGACY  # a version that disappeared (e.g. a moved install): fall back, never crash
    except ValueError:
        return LEGACY
    return ref


def _version_day(ref):
    return ref.partition("/")[2][:10] if ref != LEGACY else "0000-00-00"


def candidates():
    """Versions newer than the active one that the user has not applied or dismissed, newest first."""
    state = active_state()
    seen = {state["active"], *state["history"], *state.get("dismissed", [])}
    found = [f"pending/{p.name}" for p in sorted((state_dir() / "pending").glob("*")) if (p / "catalog.json").exists()]
    found += [f"bundled/{p.name}" for p in sorted(bundled_dir().glob("*")) if (p / "catalog.json").exists()]
    newer = [ref for ref in found if ref not in seen and _version_day(ref) >= _version_day(active_ref())]
    return sorted(newer, key=_version_day, reverse=True)


def apply(ref):
    """Make ref the active version. A pending update is moved to applied/ first; the old version stays on disk."""
    if ref.startswith("pending/"):
        source = _folder(ref)
        target = state_dir() / "applied" / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            shutil.rmtree(target)
        shutil.move(str(source), str(target))
        ref = f"applied/{source.name}"
    load(ref)  # refuse a broken version before switching to it
    state = active_state()
    state["history"].append(state["active"])
    state["active"] = ref
    state["applied_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _save_state(state)
    return ref


def rollback():
    """Back to the version used before the last apply; None when there is nothing to go back to."""
    state = active_state()
    if not state["history"]:
        return None
    state.setdefault("dismissed", []).append(state["active"])  # do not offer the rolled-back version again
    state["active"] = state["history"].pop()
    _save_state(state)
    return state["active"]


def dismiss(ref):
    state = active_state()
    state.setdefault("dismissed", []).append(ref)
    _save_state(state)


# ------------------------------------------------------------------ diff

def _price_pair(record, on):
    prices = schema.price_at(record, on) if record["price_schedule"] else None
    return (prices["input"], prices["output"]) if prices else None


def diff(old, new, on=None, conflicts=None):
    """What changes when `new` replaces `old`, judged on day `on`:
    added, removed, price_up, price_down, deprecating (newly has a shutdown date), retired, needs_review,
    and conflicts (official vs aggregator prices, passed in by the update)."""
    on = on or datetime.now(timezone.utc).date()
    before = {r["model_id"]: r for r in old["models"]}
    for record in old["models"]:
        for alias in record.get("aliases", []):
            before.setdefault(alias, record)
    after = {r["model_id"]: r for r in new["models"]}
    report = {"added": [], "removed": [], "price_up": [], "price_down": [], "deprecating": [], "retired": [],
              "needs_review": [], "conflicts": list(conflicts or [])}
    matched = set()
    for model_id, record in after.items():
        previous = next((before[k] for k in [model_id, *record.get("aliases", [])] if k in before), None)
        if record["verification"] != "verified":
            report["needs_review"].append({"model_id": model_id, "display_name": record["display_name"],
                                           "reasons": record["notes"]})
            if previous:
                matched.add(previous["model_id"])
            continue
        if previous is None:
            report["added"].append({"model_id": model_id, "display_name": record["display_name"],
                                    "provider": record["provider"], "price": _price_pair(record, on)})
            continue
        matched.add(previous["model_id"])
        old_price, new_price = _price_pair(previous, on), _price_pair(record, on)
        if old_price and new_price and old_price != new_price:
            change = {"model_id": model_id, "display_name": record["display_name"], "old": old_price, "new": new_price}
            (report["price_up"] if sum(new_price) > sum(old_price) else report["price_down"]).append(change)
        status = schema.status(record, on)
        # Retired: the old version still listed it as usable when its pages were read.
        if status == "retired" and schema.status(previous, previous["checked_on"]) != "retired":
            report["retired"].append({"model_id": model_id, "display_name": record["display_name"],
                                      "date": record["retirement_date"]})
        elif record.get("retirement_date") and record.get("retirement_date") != previous.get("retirement_date"):
            report["deprecating"].append({"model_id": model_id, "display_name": record["display_name"],
                                          "date": record["retirement_date"], "replacement": record.get("replacement")})
    for model_id, record in {r["model_id"]: r for r in old["models"]}.items():
        if model_id not in matched:
            report["removed"].append({"model_id": model_id, "display_name": record["display_name"]})
    report["changes"] = sum(len(v) for k, v in report.items() if k != "needs_review")
    return report


# ------------------------------------------------------------------ the app's registry

def _reasoning(record):
    value = record.get("reasoning") or {}
    if not value.get("supported"):
        return None
    return {False: "thinking (always on)", True: "thinking / non-thinking"}.get(value.get("can_disable"), "thinking")


def _availability(record, on):
    status = schema.status(record, on)
    if status == "legacy":
        return "Legacy API"
    if status == "deprecating":
        return f"Shuts down {record['retirement_date']}" if record.get("retirement_date") else "Deprecated API"
    return "Documented API"


def registry_frame(payload, on):
    """The app's model table for day `on`: recommendable models only, today's prices (promotions included, ended
    promotions not), the cheapest input-length tier as the headline price and every tier in `price_tiers`."""
    legacy = pd.read_csv(legacy_path()).set_index("model_id")
    rows = {}
    for record in payload["models"]:
        if not schema.recommendable(record, on):
            continue
        prices = schema.price_at(record, on)
        entries = [e for e in record["price_schedule"] if e["currency"] == "USD" and schema._active(e, on)]
        entries.sort(key=lambda e: (e.get("region") != "international", e["kind"] != "promotional"))
        tiers = [{k: t.get(k) for k in ("up_to_input_tokens", "input", "output")} for t in entries[0]["tiers"]]
        # Keep the v3.3 id where the new record lists it as an alias, so earlier ratings still attach to it.
        key = next((a for a in record.get("aliases", []) if a in legacy.index), record["model_id"])
        old = legacy.loc[key] if key in legacy.index else None
        tools = set(record.get("tools") or [])
        tool_text = "|".join(x for x, names in (("web", WEB), ("file editing", FILES)) if tools & names or x in tools)
        if not tool_text and old is not None and pd.notna(old["tools"]):
            # The vendor's pricing and model pages do not list tools; keep what the v3.3 list checked by hand.
            tool_text = old["tools"]
        rows[key] = {
            "provider": record["provider"],
            "version": old["version"] if old is not None else (record.get("api_model") or record["model_id"]),
            "environment": old["environment"] if old is not None else f"{record['provider']} API",
            "reasoning": _reasoning(record),
            "input_usd_per_million": prices["input"], "output_usd_per_million": prices["output"],
            "context_tokens": record.get("context_tokens"), "max_output_tokens": record.get("max_output_tokens"),
            "source": record["source_url"], "checked_on": record["checked_on"],
            "display_name": record["display_name"], "cached_input_usd_per_million": prices.get("cached_input"),
            "tools": tool_text, "availability": _availability(record, on),
            "subscription_requirements": f"{record['provider']} API access",
            "price_max_input_tokens": record.get("max_input_tokens"),
            "price_tiers": json.dumps(tiers) if len(tiers) > 1 else None,
            "price_kind": prices["kind"], "price_until": prices.get("effective_to"),
            "catalog_model_id": record["model_id"],
            # Not recommended in its last SHUTDOWN_NOTICE days: no new habit on a model that is going away.
            "shuts_down_soon": bool(record.get("retirement_date")) and
                               (date.fromisoformat(record["retirement_date"]) - on).days <= SHUTDOWN_NOTICE}
    frame = pd.DataFrame.from_dict(rows, orient="index")
    frame.index.name = "model_id"
    for column in ("context_tokens", "max_output_tokens", "price_max_input_tokens"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


@lru_cache(maxsize=8)
def _cached_frame(ref, stamp, day):
    return registry_frame(load(ref), date.fromisoformat(day))


def active_registry(on=None):
    """The registry for the active version (legacy: the v3.3 CSV exactly as before)."""
    ref = active_ref()
    if ref == LEGACY:
        return pd.read_csv(legacy_path()).set_index("model_id")
    path = _folder(ref) / "catalog.json"
    day = (on or datetime.now(timezone.utc).date()).isoformat()
    return _cached_frame(ref, path.stat().st_mtime_ns, day).copy()


def summary():
    """For Settings: the version in use, when its pages were read, and what is waiting."""
    ref = active_ref()
    payload = load(ref)
    waiting = candidates()
    return {"active": ref, "fetched_at": payload.get("fetched_at"), "models": len(payload["models"]),
            "verified": sum(r["verification"] == "verified" for r in payload["models"]),
            "candidates": waiting, "can_rollback": bool(active_state()["history"])}

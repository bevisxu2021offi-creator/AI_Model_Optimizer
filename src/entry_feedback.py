"""Local feedback about an entry. Self-reported adoption stays separate from verified execution."""
import json
from statistics import median
from pathlib import Path
import re
from uuid import uuid4

from src.collectors.base import database

FEEDBACK = ("useful", "not_useful", "used", "unavailable", "satisfied", "redone", "good", "okay", "poor", "unused")


def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS entry_recommendations (
        id TEXT PRIMARY KEY, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        category TEXT NOT NULL, entry_id TEXT NOT NULL, kind TEXT NOT NULL, attachment_types TEXT NOT NULL,
        cost_low REAL NOT NULL, cost_high REAL NOT NULL
    )""")
    # One row per recommendation request: derived fields only, never the task text or file names.
    db.execute("""CREATE TABLE IF NOT EXISTS entry_attempts (
        id TEXT PRIMARY KEY, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, category TEXT NOT NULL,
        attachment_types TEXT NOT NULL, available INTEGER NOT NULL, reason_code TEXT,
        elapsed_ms REAL NOT NULL, actions INTEGER NOT NULL
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS entry_gaps (
        day TEXT NOT NULL, plan TEXT NOT NULL, category TEXT NOT NULL, PRIMARY KEY(day, plan, category)
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS entry_feedback (
        id TEXT NOT NULL REFERENCES entry_recommendations(id), dimension TEXT NOT NULL,
        value TEXT NOT NULL, PRIMARY KEY(id, dimension)
    )""")

    db.execute("""CREATE TABLE IF NOT EXISTS entry_executions (
        id TEXT PRIMARY KEY REFERENCES entry_recommendations(id) ON DELETE CASCADE,
        event_id INTEGER NOT NULL UNIQUE REFERENCES usage_events(event_id) ON DELETE CASCADE,
        linked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")


def record(path, result):
    pick = result["recommendation"]
    identifier = str(uuid4())
    with database(path) as db:
        schema(db)
        db.execute("""INSERT INTO entry_recommendations
                      (id,category,entry_id,kind,attachment_types,cost_low,cost_high) VALUES (?,?,?,?,?,?,?)""",
                   (identifier, result["category"], pick["entry_id"], pick["kind"],
                    ",".join(sorted(set(result["attachment_needs"]))), pick["cost"], pick["cost_upper"]))
    return identifier


def attempt(path, result, elapsed_ms, actions):
    """Log one request: whether it produced an executable entry, the local compute time and the user's actions."""
    if not (isinstance(elapsed_ms, (int, float)) and elapsed_ms >= 0 and type(actions) is int and actions >= 1):
        raise ValueError("Invalid attempt timing.")
    with database(path) as db:
        schema(db)
        db.execute("""INSERT INTO entry_attempts(id,category,attachment_types,available,reason_code,elapsed_ms,actions)
                      VALUES(?,?,?,?,?,?,?)""",
                   (str(uuid4()), result["category"], ",".join(sorted(set(result["attachment_needs"]))),
                    int(result["recommendation"] is not None), result.get("reason_code"), float(elapsed_ms), actions))


def outcome_summary(path, minimum=20):
    """Descriptive counts for the last 30 days. Rates appear only with at least `minimum` answers behind them."""
    with database(path) as db:
        schema(db)
        tries = db.execute("""SELECT available, elapsed_ms, actions FROM entry_attempts
                              WHERE created_at >= datetime('now','-30 days')""").fetchall()
        row = db.execute("""SELECT COUNT(*) AS total, COUNT(u.id) AS used, COUNT(x.id) AS unavailable,
                COUNT(d.id) AS redone,
                COALESCE(SUM(u.id IS NOT NULL AND x.id IS NULL), 0) AS usable
                FROM entry_recommendations r
                LEFT JOIN entry_feedback u ON r.id=u.id AND u.dimension='used'
                LEFT JOIN entry_feedback x ON r.id=x.id AND x.dimension='unavailable'
                LEFT JOIN entry_feedback d ON r.id=d.id AND d.dimension='redone'
                WHERE r.created_at >= datetime('now','-30 days')""").fetchone()
    answered = row["usable"] + row["unavailable"]
    return {"attempts": len(tries), "executable": sum(t["available"] for t in tries),
            "median_ms": median(t["elapsed_ms"] for t in tries) if tries else None,
            "median_actions": median(t["actions"] for t in tries) if tries else None,
            "total": row["total"], "used": row["used"], "unavailable": row["unavailable"], "redone": row["redone"],
            "availability": row["usable"] / answered if answered >= minimum else None,
            "redo_rate": row["redone"] / row["total"] if row["total"] >= minimum else None}


def cost_comparison(path):
    """Linked recommendations grouped by task category, attachment types, entry and how the cost was measured.

    Only user-linked usage records count. Billed, estimated and included (subscription) costs stay apart."""
    with database(path) as db:
        schema(db)
        rows = db.execute("""SELECT r.category, r.attachment_types, r.entry_id, r.kind, r.cost_low, r.cost_high,
                u.actual_cost, u.estimated_cost, u.cost_measurement
                FROM entry_recommendations r JOIN entry_executions e ON e.id=r.id
                JOIN usage_events u ON u.event_id=e.event_id""").fetchall()
    groups = {}
    for row in rows:
        if row["kind"] != "api":
            measurement, value = "subscription", 0.
        elif row["actual_cost"] is not None:
            measurement, value = row["cost_measurement"] or "reported", float(row["actual_cost"])
        elif row["estimated_cost"] is not None:
            measurement, value = "estimated", float(row["estimated_cost"])
        else:
            continue
        key = (row["category"], row["attachment_types"], row["entry_id"], row["kind"], measurement)
        groups.setdefault(key, []).append((value, row["cost_low"], row["cost_high"]))
    return [{"category": key[0], "attachments": key[1], "entry_id": key[2], "kind": key[3], "measurement": key[4],
             "n": len(values), "within_estimate": sum(low <= value <= high for value, low, high in values),
             "median_actual": median(value for value, _, _ in values),
             "estimate_low": min(low for _, low, _ in values), "estimate_high": max(high for _, _, high in values)}
            for key, values in sorted(groups.items())]


def feedback(path, identifier, entry_id, value):
    if value not in FEEDBACK or not isinstance(identifier, str) or not isinstance(entry_id, str):
        raise ValueError("Unknown feedback.")
    dimension = ("helpfulness" if value in ("useful", "not_useful")
                 else "outcome" if value in ("good", "okay", "poor", "unused") else value)
    with database(path) as db:
        schema(db)
        if not db.execute("SELECT 1 FROM entry_recommendations WHERE id=? AND entry_id=?",
                          (identifier, entry_id)).fetchone():
            raise ValueError("Recommendation not found.")
        db.execute("""INSERT INTO entry_feedback VALUES (?,?,?)
                      ON CONFLICT(id,dimension) DO UPDATE SET value=excluded.value""",
                   (identifier, dimension, value))


def _entry_matches(entry_id, event):
    if entry_id.startswith("api:"):
        return (entry_id[4:] == event["model_id"] and "API" in (event["environment"] or "").upper()
                and bool(event["session_id"]))
    from src.entry_recommend import WEB

    host, _, label = entry_id.split(":", 2)
    site = WEB["sites"].get(host, {}).get("site")
    if not site or event["source"] != f"Browser {site}" or not event["session_id"]:
        return False
    if label == site:
        return True
    if event["model_id"] == label:
        return True
    observed = (event["data_confidence"] or "").partition("displayed label: ")[2]
    normalized = re.sub(r"[^a-z0-9]+", "-", observed.lower()).strip("-")
    family = {"Opus", "Sonnet", "Haiku", "Fable"}
    return normalized == label or label in family and label.lower() in normalized.split("-")


def link_usage(path, identifier, event_id):
    """Link a user-selected event. Amounts and timestamps do not imply adoption."""
    if not isinstance(identifier, str) or type(event_id) is not int:
        raise ValueError("Choose one recommendation and one usage record.")
    with database(path) as db:
        schema(db)
        # Lock the write before verifying availability so concurrent retries cannot relink the same event.
        db.execute("BEGIN IMMEDIATE")
        recommendation = db.execute("SELECT entry_id, created_at FROM entry_recommendations WHERE id=?",
                                    (identifier,)).fetchone()
        if recommendation is None:
            raise ValueError("Recommendation not found.")
        event = db.execute("""SELECT *, julianday(timestamp)>=julianday(?) AS after_recommendation
                           FROM usage_events WHERE event_id=?""", (recommendation["created_at"], event_id)).fetchone()
        if not event or not event["after_recommendation"] or not _entry_matches(recommendation["entry_id"], event):
            raise ValueError("The usage record does not confirm this recommended entry.")
        previous = db.execute("SELECT id,event_id FROM entry_executions WHERE id=? OR event_id=?",
                              (identifier, event_id)).fetchone()
        if previous:
            if previous["id"] == identifier and previous["event_id"] == event_id:
                return
            raise ValueError("The recommendation or usage record is already linked.")
        db.execute("INSERT INTO entry_executions(id,event_id) VALUES(?,?)", (identifier, event_id))


def unlinked(path):
    with database(path) as db:
        schema(db)
        return [dict(row) for row in db.execute("""SELECT r.id, r.rowid AS number, r.entry_id, r.created_at
                   FROM entry_recommendations r LEFT JOIN entry_executions e ON e.id=r.id
                   WHERE r.created_at >= datetime('now','-30 days') AND e.id IS NULL
                   ORDER BY r.rowid DESC LIMIT 50""")]


def pending(path, exclude):
    with database(path) as db:
        schema(db)
        rows = db.execute("""SELECT r.id, r.entry_id, r.category FROM entry_recommendations r
              LEFT JOIN entry_feedback f ON r.id=f.id AND f.dimension='outcome'
              WHERE f.id IS NULL ORDER BY r.rowid DESC LIMIT 20""").fetchall()
    return next((row for row in rows if row["id"] not in exclude), None)


def summary(path):
    with database(path) as db:
        schema(db)
        return db.execute("""SELECT COUNT(*) AS total, COUNT(f.id) AS self_reported,
                COUNT(o.id) AS rated, COALESCE(SUM(o.value='good'), 0) AS good,
                COUNT(d.id) AS redone, COUNT(e.id) AS matched
                FROM entry_recommendations r
                LEFT JOIN entry_feedback f ON r.id=f.id AND f.dimension='used'
                LEFT JOIN entry_feedback o ON r.id=o.id AND o.dimension='outcome' AND o.value!='unused'
                LEFT JOIN entry_feedback d ON r.id=d.id AND d.dimension='redone'
                LEFT JOIN entry_executions e ON r.id=e.id
                WHERE r.created_at >= datetime('now','-30 days')""").fetchone()


WEB_SITES = json.loads((Path(__file__).resolve().parents[1] / "shared/web_entries.json").read_text("utf-8"))["sites"]
UPGRADES = json.loads((Path(__file__).resolve().parents[1] / "data/catalog/plan_upgrades.json").read_text("utf-8"))


def note_gap(path, result):
    """One row per day, plan and task category in which every model of a permitted plan hit its configured quota."""
    plans = set(result.get("quota_gaps") or ())
    if result.get("claude_free_gap"):
        plans.add("claude-free")
    if not plans:
        return
    with database(path) as db:
        schema(db)
        db.executemany("INSERT OR IGNORE INTO entry_gaps VALUES(date('now'), ?, ?)",
                       [(plan, result["category"]) for plan in sorted(plans)])


def subscription_option(path, settings, stale=False):
    """The cheapest verified upgrade within the extra monthly budget, after repeated gaps on 2+ of the last 30 days."""
    config = settings["access_config"]
    if stale or not config["configured"] or not config["consider_subscription"]:
        return None
    owned = set(settings["subscriptions"]) | set(config["free_entries"])
    with database(path) as db:
        schema(db)
        found = []
        for upgrade in UPGRADES["paths"]:
            chain = next(site["plans"] for site in WEB_SITES.values() if upgrade["to"] in site["plans"])
            higher = chain[chain.index(upgrade["to"]):]
            if (upgrade["from"] not in owned or owned & set(higher) or config["region"] != upgrade["region"]
                    or (config["subscription_monthly"] or 0) < upgrade["monthly_usd"]):
                continue
            days, events = db.execute("""SELECT COUNT(DISTINCT day), COUNT(*) FROM entry_gaps WHERE plan=?
                                         AND day >= date('now','-29 days')""", (upgrade["from"],)).fetchone()
            if days >= 2:
                found.append({"plan": upgrade["to"], "from": upgrade["from"], "price": upgrade["monthly_usd"],
                              "days": days, "events": events, "allowance": upgrade["allowance"],
                              "source": upgrade["source"], "checked_on": UPGRADES["checked_on"]})
    return min(found, key=lambda row: row["price"]) if found else None

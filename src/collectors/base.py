import hashlib
import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path


TOKEN_FIELDS = ("input_tokens", "output_tokens", "cached_input_tokens",
                "cache_creation_tokens", "reasoning_tokens", "total_tokens")
FIELDS = ("source_event_id", "session_id", "task_id", "timestamp", "model_id", "model_version",
          "environment", "reasoning_mode", "task_category", *TOKEN_FIELDS, "token_measurement",
          "actual_cost", "estimated_cost", "cost_measurement", "duration", "retry_count",
          "success_status", "quality_score", "quality_measurement", "data_confidence")


@contextmanager
def database(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE IF NOT EXISTS data_sources (
                source TEXT PRIMARY KEY, path TEXT NOT NULL, enabled INTEGER NOT NULL,
                last_sync TEXT, status TEXT
            );
            CREATE TABLE IF NOT EXISTS usage_events (
                event_id INTEGER PRIMARY KEY, source TEXT NOT NULL,
                source_event_id TEXT NOT NULL, session_id TEXT, task_id TEXT,
                timestamp TEXT, model_id TEXT, model_version TEXT, environment TEXT,
                reasoning_mode TEXT, task_category TEXT,
                input_tokens INTEGER, output_tokens INTEGER, cached_input_tokens INTEGER,
                cache_creation_tokens INTEGER, reasoning_tokens INTEGER, total_tokens INTEGER,
                token_measurement TEXT, actual_cost REAL, estimated_cost REAL, cost_measurement TEXT,
                duration REAL, retry_count INTEGER, success_status INTEGER, quality_score REAL,
                quality_measurement TEXT, data_confidence TEXT,
                UNIQUE(source, source_event_id)
            );
            CREATE TABLE IF NOT EXISTS sync_state (
                source TEXT NOT NULL, path TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(source, path)
            );
            CREATE INDEX IF NOT EXISTS usage_timestamp ON usage_events(timestamp);
        """)
        yield db


def digest(value):
    return hashlib.sha256(value).hexdigest()


def store(db, source, records, *, update=False):
    columns = ", ".join(("source", *FIELDS))
    placeholders = ", ".join("?" for _ in range(len(FIELDS) + 1))
    conflict = "DO NOTHING"
    if update:
        conflict = "DO UPDATE SET " + ", ".join(
            f"{field}=COALESCE(excluded.{field}, usage_events.{field})"
            for field in FIELDS if field not in {"source_event_id", "quality_score", "quality_measurement"}
        )
    cursor = db.executemany(
        f"INSERT INTO usage_events ({columns}) VALUES ({placeholders}) "
        f"ON CONFLICT(source, source_event_id) {conflict}",
        [(source, *(row.get(field) for field in FIELDS)) for row in records],
    )
    return cursor.rowcount


def token_metadata(record):
    values = {field: integer(record.get(field)) for field in TOKEN_FIELDS}
    if any(value is not None for value in values.values()):
        values["token_measurement"] = "measured"
    return values


def integer(value):
    return value if type(value) is int and value >= 0 else None


def object_fields(value):
    return value if isinstance(value, dict) else {}


def parse_lines(payload):
    for raw in payload.splitlines():
        try:
            value = json.loads(raw)
        except (ValueError, UnicodeError):
            continue
        if isinstance(value, dict):
            yield value


def files_for(path):
    if path.is_file() and path.suffix == ".jsonl":
        yield path
    elif path.is_dir():
        for item in sorted(path.rglob("*.jsonl")):
            if item.is_file() and item.resolve().is_relative_to(path):
                yield item


def sync_source(db, source, parser):
    entry = db.execute("SELECT * FROM data_sources WHERE source=?", (source,)).fetchone()
    if not entry or not entry["enabled"]:
        return 0
    root = Path(entry["path"])
    changes = count = errors = 0
    for path in files_for(root):
        count += 1
        try:
            payload = path.read_bytes()
            signature = digest(payload)
            previous = db.execute("SELECT digest FROM sync_state WHERE source=? AND path=?",
                                  (source, str(path))).fetchone()
            if previous and previous["digest"] == signature:
                continue
            changes += store(db, source, parser(payload, path), update=True)
            db.execute("INSERT OR REPLACE INTO sync_state VALUES (?, ?, ?)",
                       (source, str(path), signature))
        except (OSError, ValueError):
            errors += 1
    status = f"{count} log files, {errors} read errors" if count else "No JSONL files found"
    db.execute("UPDATE data_sources SET last_sync=?, status=? WHERE source=?",
               (datetime.now(timezone.utc).isoformat(), status, source))
    return changes

import hashlib
import json
import sqlite3
import os
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path


TOKEN_FIELDS = ("input_tokens", "output_tokens", "cached_input_tokens",
                "cache_creation_tokens", "reasoning_tokens", "total_tokens")
FIELDS = ("source_event_id", "session_id", "task_id", "timestamp", "model_id", "model_version",
          "environment", "reasoning_mode", "task_category", *TOKEN_FIELDS, "token_measurement",
          "token_estimate_method", "actual_cost", "estimated_cost", "cost_measurement", "duration", "retry_count",
          "success_status", "quality_score", "quality_measurement", "data_confidence")


@contextmanager
def database(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    existed = path.exists()
    path.touch(mode=0o600, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        if existed and db.execute("PRAGMA user_version").fetchone()[0] < 3:
            legacy = db.execute("SELECT 1 FROM sqlite_master WHERE name IN ('history','sync_state')").fetchone()
            if legacy:
                backup = path.with_name(path.stem + ".pre-v3.sqlite")
                try:
                    backup.touch(mode=0o600, exist_ok=False)
                except FileExistsError:
                    pass
                else:
                    try:
                        with closing(sqlite3.connect(backup)) as destination:
                            db.backup(destination)
                    except sqlite3.Error:
                        backup.unlink(missing_ok=True)
                        raise
        db.executescript("""
            CREATE TABLE IF NOT EXISTS history (
                task_id TEXT PRIMARY KEY, timestamp TEXT, task_category TEXT, task_difficulty TEXT,
                model_recommended TEXT, model_used TEXT, success INTEGER, quality_score REAL,
                user_satisfaction REAL, revisions INTEGER, actual_cost REAL, completion_time REAL, feedback TEXT
            );
            CREATE TABLE IF NOT EXISTS browser_feedback (
                id TEXT PRIMARY KEY, timestamp TEXT, task_category TEXT, model_used TEXT, quality_score REAL
            );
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
                token_measurement TEXT, token_estimate_method TEXT, actual_cost REAL, estimated_cost REAL, cost_measurement TEXT,
                duration REAL, retry_count INTEGER, success_status INTEGER, quality_score REAL,
                quality_measurement TEXT, data_confidence TEXT,
                UNIQUE(source, source_event_id)
            );
            CREATE TABLE IF NOT EXISTS sync_state (
                source TEXT NOT NULL, path TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(source, path)
            );
            CREATE INDEX IF NOT EXISTS usage_timestamp ON usage_events(timestamp);
            CREATE TABLE IF NOT EXISTS log_cursors (
                source TEXT NOT NULL, path TEXT NOT NULL, inode TEXT NOT NULL,
                size INTEGER NOT NULL, mtime INTEGER NOT NULL, offset INTEGER NOT NULL,
                anchor TEXT NOT NULL, parser_state TEXT NOT NULL, PRIMARY KEY(source,path)
            );
            CREATE TABLE IF NOT EXISTS source_options (
                source TEXT PRIMARY KEY, task_learning INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS usage_features (
                source TEXT NOT NULL, source_event_id TEXT NOT NULL, derived TEXT NOT NULL,
                PRIMARY KEY(source, source_event_id)
            );
            CREATE TABLE IF NOT EXISTS usage_tombstones (
                source TEXT NOT NULL, source_event_id TEXT NOT NULL, PRIMARY KEY(source, source_event_id)
            );
            CREATE TRIGGER IF NOT EXISTS preserve_usage_deletion BEFORE DELETE ON usage_events BEGIN
                INSERT OR IGNORE INTO usage_tombstones VALUES (OLD.source, OLD.source_event_id);
                DELETE FROM usage_features WHERE source=OLD.source AND source_event_id=OLD.source_event_id;
            END;
        """)
        # Columns added after a release: older databases get them here (SQLite appends the column).
        columns = {row[1] for row in db.execute("PRAGMA table_info(usage_events)")}
        if "token_estimate_method" not in columns:
            db.execute("ALTER TABLE usage_events ADD COLUMN token_estimate_method TEXT")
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
    rows = list(records)
    cursor = db.executemany(
        f"INSERT INTO usage_events ({columns}) SELECT {placeholders} "
        "WHERE NOT EXISTS (SELECT 1 FROM usage_tombstones WHERE source=? AND source_event_id=?) "
        f"ON CONFLICT(source, source_event_id) {conflict}",
        [(source, *(row.get(field) for field in FIELDS), source, row["source_event_id"]) for row in rows],
    )
    db.executemany(
        """INSERT OR REPLACE INTO usage_features
           SELECT ?, ?, ? WHERE EXISTS (
             SELECT 1 FROM usage_events WHERE source=? AND source_event_id=?
           )""",
        [(source, row["source_event_id"], json.dumps(row["derived"]), source, row["source_event_id"])
         for row in rows if row.get("derived")],
    )
    return cursor.rowcount


def derive_prompt(text):
    from src.classifier import classify
    from src.task_analyzer import required_tools, difficulty

    if not isinstance(text, str) or not text.strip():
        return {}
    category, tools = classify(text)[0], required_tools(text)
    return {"category": category, "difficulty": difficulty(text), "prompt_length": len(text),
            "required_tools": tools}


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


def anchor(handle, offset):
    handle.seek(max(0, offset - 256))
    return digest(handle.read(min(256, offset)))


def file_delta(path, previous):
    with path.open("rb") as handle:
        stat = os.fstat(handle.fileno())
        identity = f"{stat.st_dev}:{stat.st_ino}"
        if previous and (identity, stat.st_size, stat.st_mtime_ns) == (
                previous["inode"], previous["size"], previous["mtime"]):
            return None
        offset = 0
        parser_state = {}
        if (previous and identity == previous["inode"] and stat.st_size > previous["size"]
                and anchor(handle, previous["offset"]) == previous["anchor"]):
            offset = previous["offset"]
            parser_state = json.loads(previous["parser_state"])
        handle.seek(offset)
        payload = handle.read(stat.st_size - offset)
        last_line = payload.rfind(b"\n") + 1
        next_offset = offset + last_line
        return (payload[:last_line], identity, stat.st_size, stat.st_mtime_ns, next_offset,
                anchor(handle, next_offset), parser_state)


def sync_source(db, source, parser):
    entry = db.execute("SELECT * FROM data_sources WHERE source=?", (source,)).fetchone()
    if not entry or not entry["enabled"]:
        return 0
    enabled = db.execute("SELECT task_learning FROM source_options WHERE source=?", (source,)).fetchone()
    analyze_tasks = bool(enabled and enabled[0])
    root = Path(entry["path"])
    changes = count = errors = 0
    for path in files_for(root):
        count += 1
        try:
            previous = db.execute("SELECT * FROM log_cursors WHERE source=? AND path=?",
                                  (source, str(path))).fetchone()
            delta = file_delta(path, previous)
            if delta is None:
                continue
            payload, identity, size, mtime, offset, signature, state = delta
            changes += store(db, source, parser(payload, path, state, analyze_tasks), update=True)
            db.execute("INSERT OR REPLACE INTO log_cursors VALUES (?,?,?,?,?,?,?,?)",
                       (source, str(path), identity, size, mtime, offset, signature, json.dumps(state)))
        except (OSError, ValueError, TypeError):
            errors += 1
    status = f"{count} log files, {errors} read errors" if count else "No JSONL files found"
    db.execute("UPDATE data_sources SET last_sync=?, status=? WHERE source=?",
               (datetime.now(timezone.utc).isoformat(), status, source))
    return changes

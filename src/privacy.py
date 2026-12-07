"""Explicit UTC usage deletion and an offline backup recovery command."""
import argparse
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path


def delete_usage(db, source=None, event_id=None, start=None, end=None):
    clauses, params = [], []
    for column, value in (("source", source), ("event_id", event_id)):
        if value is not None:
            clauses.append(f"{column}=?")
            params.append(value)
    if start is not None and end is not None and start > end:
        raise ValueError("The start date must precede the end date.")
    if start is not None:
        clauses.append("julianday(timestamp) >= julianday(?)")
        params.append(start.isoformat())
    if end is not None:
        clauses.append("julianday(timestamp) < julianday(?)")
        params.append((end + timedelta(days=1)).isoformat())
    query = "DELETE FROM usage_events"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    return db.execute(query, params).rowcount


def recover(backup, output):
    backup, output = Path(backup), Path(output)
    if not backup.is_file():
        raise ValueError("Select an existing backup.")
    if output.exists() or output.is_symlink():
        raise ValueError("Recovery requires a new destination. The active database is preserved.")
    with closing(sqlite3.connect(f"{backup.resolve().as_uri()}?mode=ro", uri=True)) as source:
        if source.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("The backup failed integrity validation.")
        output.touch(mode=0o600, exist_ok=False)
        try:
            with closing(sqlite3.connect(output)) as destination:
                source.backup(destination)
        except sqlite3.Error:
            output.unlink(missing_ok=True)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("backup")
    parser.add_argument("output")
    options = parser.parse_args()
    recover(options.backup, options.output)
    print(f"Recovered to {options.output}. Select this file explicitly to use it.")

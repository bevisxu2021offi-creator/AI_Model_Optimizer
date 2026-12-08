"""Synthetic sample events exercised through the production parser and storage."""
import json
import os
from pathlib import Path

from src.collectors import claude_code, codex
from src.collectors.base import database, store
from src.config import DEMO_TASKS_PATH
from src.paths import demo_path

ROOT = Path(__file__).resolve().parents[1]
DEMO_PATH = demo_path()


def demo_tasks(language="en"):
    """Demo task presets in the interface language; demo/tasks.json (English) is the fallback."""
    localized = DEMO_TASKS_PATH.with_name(f"tasks.{language}.json")
    return json.loads((localized if localized.exists() else DEMO_TASKS_PATH).read_text(encoding="utf-8"))


def demo_enabled():
    return os.environ.get("ROUTER_DEMO") == "1"


def sample_usage(path):
    count = 0
    with database(path) as db:
        for name, fixture, parser in [("Claude Code", "claude.jsonl", claude_code.records),
                                      ("Codex", "codex.jsonl", codex.records)]:
            source = ROOT / "demo/fixtures" / fixture
            count += store(db, f"Demo {name}", parser(source.read_bytes(), source))
    return count


def reset_demo():
    # Use a fixed path set by the application. Never accept the real DB environment override.
    if not demo_enabled() or DEMO_PATH.is_symlink():
        raise RuntimeError("Reset requires the isolated demo database.")
    with database(DEMO_PATH) as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for name in ("usage_events", "usage_tombstones", "history", "recommendations", "tasks",
                     "data_sources", "sync_state", "log_cursors", "usage_features", "source_options"):
            if name in tables:
                db.execute(f"DELETE FROM {name}")
    sample_usage(DEMO_PATH)

"""O9: a local record of errors, and a problem report the person can paste into a GitHub issue.

Only the error's type and where it happened in our code (file, line, function) are kept: never its message,
which can quote a prompt, a file name or a key. The log stays in the data folder, keeps the last MAX entries,
and leaves this computer only when the person copies the report themselves.
"""
import json
import platform
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

from src.paths import data_dir

ROOT = Path(__file__).resolve().parents[1]
MAX = 200


def _file():
    return data_dir() / "problems.jsonl"


def record(where, problem):
    """where: a fixed label such as "page:Settings" or "bridge"; problem: the exception. Never raises."""
    try:
        frames = [f"{Path(frame.filename).resolve().relative_to(ROOT).as_posix()}:{frame.lineno} {frame.name}"
                  for frame in traceback.extract_tb(problem.__traceback__)
                  if Path(frame.filename).resolve().is_relative_to(ROOT)][-6:]
        entry = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "where": str(where)[:60],
                 "type": type(problem).__name__, "frames": frames}
        path = _file()
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        path.write_text("\n".join([*lines, json.dumps(entry)][-MAX:]) + "\n", encoding="utf-8")
    except Exception:  # noqa: BLE001 - recording a problem must never cause one
        pass


def recent(limit=20):
    path = _file()
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()[-limit:] if line.strip()]


def report(versions):
    """Plain text for a GitHub issue. versions: {"app": ..., "extension": ..., "catalog": ...}."""
    lines = ["AI Optimizer problem report", "",
             *(f"- {name}: {value}" for name, value in versions.items()),
             f"- system: {platform.system()} {platform.release()}, Python {sys.version.split()[0]}", "",
             "Recent errors (type and code location only; no prompts, file names or keys):"]
    entries = recent()
    for entry in entries:
        lines.append(f"- {entry['at']} {entry['where']} {entry['type']}")
        lines += [f"    {frame}" for frame in entry["frames"]]
    if not entries:
        lines.append("- none recorded")
    return "\n".join(lines) + "\n"

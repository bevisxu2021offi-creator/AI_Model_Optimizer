"""Find the local logs of Claude Code, Codex and Gemini CLI (spec 7.2) so Settings can enable them in one click.

The folders were checked on macOS on 2026-12-08 (each existed and held the tool's JSONL logs):
  Claude Code  ~/.claude/projects      (CLAUDE_CONFIG_DIR moves ~/.claude)
  Codex        ~/.codex/sessions       (CODEX_HOME moves ~/.codex)
  Gemini CLI   ~/.gemini/tmp
The same paths under the user's home folder are used on Windows (%USERPROFILE%) and Linux. Those two were
not checked on a real machine: 未验证.
"""
import os
from pathlib import Path

from src.collectors.base import files_for

TOOLS = (("Claude Code", "CLAUDE_CONFIG_DIR", ".claude", "projects"),
         ("Codex", "CODEX_HOME", ".codex", "sessions"),
         ("Gemini CLI", None, ".gemini", "tmp"))


def discover(home=None, environ=None):
    home = Path(home) if home else Path.home()
    environ = os.environ if environ is None else environ
    found = []
    for source, variable, folder, logs in TOOLS:
        base = Path(environ[variable]).expanduser() if variable and environ.get(variable) else home / folder
        path = base / logs
        exists = path.is_dir()
        found.append({"source": source, "path": str(path), "exists": exists,
                      "files": sum(1 for _ in files_for(path)) if exists else 0})
    return found


def enable(db, source, path):
    """Turn a discovered source on. The next sync reads it; only metadata is stored."""
    db.execute("""INSERT INTO data_sources(source, path, enabled, last_sync, status) VALUES(?,?,1,NULL,NULL)
                  ON CONFLICT(source) DO UPDATE SET path=excluded.path, enabled=1""", (source, str(path)))

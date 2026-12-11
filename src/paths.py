"""Where user data lives. Kept outside the project so moving or reinstalling it keeps history."""
import os
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEGACY_HISTORY = ROOT / "data/personal_history.sqlite"
NOTICE = ".legacy-migration-notice"


def data_dir():
    """ROUTER_DATA_DIR, else the platform's per-user application data folder."""
    override = os.environ.get("ROUTER_DATA_DIR")
    if override:
        return Path(override).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/AI Optimizer"
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        return (Path(appdata) if appdata else Path.home() / "AppData/Roaming") / "AI Optimizer"
    xdg = os.environ.get("XDG_DATA_HOME")
    return (Path(xdg) if xdg else Path.home() / ".local/share") / "ai-optimizer"


def demo_path():
    """The classroom demo's own database, kept apart from personal history."""
    return data_dir() / "demo.sqlite"


def migrate_legacy_history(target, legacy=LEGACY_HISTORY):
    """Copy the old in-project database to target once. The old file is left in place."""
    target, legacy = Path(target), Path(legacy)
    if target.exists() or not legacy.exists():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(target.parent, 0o700)
    handle, name = tempfile.mkstemp(prefix=".migrating-", suffix=".sqlite", dir=target.parent)
    os.close(handle)
    partial = Path(name)
    try:
        # The backup API also captures committed pages still in the legacy WAL file.
        with closing(sqlite3.connect(f"{legacy.resolve().as_uri()}?mode=ro", uri=True)) as source, \
                closing(sqlite3.connect(partial)) as dest:
            source.backup(dest)
        os.chmod(partial, 0o600)
        try:
            os.link(partial, target)  # atomic and never overwrites a concurrent winner
        except FileExistsError:
            return False
    finally:
        partial.unlink(missing_ok=True)
    (target.parent / NOTICE).write_text(str(legacy), encoding="utf-8")
    return True


def history_path():
    """ROUTER_HISTORY_PATH wins; otherwise data_dir()/personal_history.sqlite, migrated from data/ if needed."""
    override = os.environ.get("ROUTER_HISTORY_PATH")
    if override:
        return Path(override).expanduser()
    path = data_dir() / "personal_history.sqlite"
    migrate_legacy_history(path)
    return path


def pop_migration_notice(path):
    """Return the legacy path once after a migration, then forget it."""
    marker = Path(path).parent / NOTICE
    try:
        legacy = marker.read_text(encoding="utf-8")
    except OSError:
        return None
    marker.unlink(missing_ok=True)
    return legacy

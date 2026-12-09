"""Hosted (shared, online) mode: one throwaway database per browser session, no local-machine features."""
import os
import secrets
import sys
import time

from src.config import ROOT
from src.paths import data_dir

SESSION_KEY = "hosted_session_id"
SESSION_TTL_SECONDS = 24 * 3600


def hosted(secrets_source=None):
    """ROUTER_HOSTED=1 in the environment, or hosted = true in Streamlit secrets."""
    if os.environ.get("ROUTER_HOSTED", "").strip().lower() in {"1", "true", "yes"}:
        return True
    try:
        if secrets_source is None:
            import streamlit as st
            secrets_source = st.secrets
        values = [secrets_source.get("hosted", False), secrets_source.get("ROUTER_HOSTED", False)]
    except Exception:  # no secrets.toml, or not running inside Streamlit
        return False
    return any(value is True or str(value).strip().lower() in {"1", "true", "yes"} for value in values)


def sessions_dir():
    return data_dir() / "sessions"


def session_database(session_state):
    """A per-visitor SQLite path. The random id lives only in this browser session's state."""
    if SESSION_KEY not in session_state:
        session_state[SESSION_KEY] = secrets.token_hex(16)
        prune_sessions()
    return sessions_dir() / f"{session_state[SESSION_KEY]}.sqlite"


def prune_sessions(max_age=SESSION_TTL_SECONDS):
    """Delete trial databases nobody has touched for a day, so a public server does not fill up."""
    cutoff = time.time() - max_age
    for path in sessions_dir().glob("*.sqlite*"):
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
        except OSError:
            pass


def demo_launch_supported(is_hosted):
    """Return (supported, reason). The demo runs as a second local server through run.py."""
    if is_hosted:
        return False, "The offline demo runs on your own computer. Install the app locally to try it."
    if not (ROOT / "run.py").exists():
        return False, "run.py is missing from this installation."
    return True, ""


def background_sync_supported():
    """macOS launch agent, Windows Task Scheduler, Linux systemd timer or cron (python run.py sync enable)."""
    return sys.platform in {"darwin", "win32"} or sys.platform.startswith("linux")


def sync_instructions(language=None):
    """How to turn on background sync on this computer's system only (V3.4 P8)."""
    from src.i18n import STRINGS, lang
    system = "linux" if sys.platform.startswith("linux") else sys.platform
    key = f"set.logs.background.{system}" if background_sync_supported() else "set.logs.no_background"
    entry = STRINGS[key]
    return entry.get(language or lang()) or entry["en"]

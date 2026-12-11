"""Keep a single opt-in extension pairing across app restarts, and the one-click pairing requests.

One-click pairing (spec 4.6): the extension POSTs /pair-request; the web app asks "Allow this browser to
connect?"; on "Allow" the token is created here and handed to the extension once through /pair-status.
"""
import json
import re
import secrets
from datetime import datetime, timedelta, timezone
import sys
from pathlib import Path
from threading import Thread
from uuid import uuid4

from src.collectors.base import database
from src.config import BRIDGE_PORT

REQUEST_MINUTES = 5
RELEASE = Path(__file__).resolve().parents[1] / "extensions/chrome/release.json"


def shipped_extension():
    """The extension version this copy of the app ships (extensions/chrome/release.json)."""
    return json.loads(RELEASE.read_text(encoding="utf-8"))["version"]


def note_extension(path, version):
    """O8: remember the version the paired extension last reported (a version string only)."""
    if not isinstance(version, str) or not re.fullmatch(r"\d{1,4}(\.\d{1,4}){0,3}", version):
        return
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS extension_seen(id INTEGER PRIMARY KEY CHECK(id=1), version TEXT)")
        db.execute("INSERT INTO extension_seen VALUES(1,?) ON CONFLICT(id) DO UPDATE SET version=excluded.version",
                   (version,))


def seen_extension(path):
    """The version the paired extension last reported, or None."""
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS extension_seen(id INTEGER PRIMARY KEY CHECK(id=1), version TEXT)")
        row = db.execute("SELECT version FROM extension_seen WHERE id=1").fetchone()
    return row[0] if row else None


def version_gap(path):
    """{"extension": seen, "app": shipped} when the paired extension is not the one this app ships, else None.
    The extension reloads itself when its own folder changes, so a gap means it runs from another, older or
    newer, copy: `python run.py update` and reloading the extension from this folder closes it."""
    seen, shipped = seen_extension(path), shipped_extension()
    return {"extension": seen, "app": shipped} if seen and seen != shipped else None


def _pairing_table(db):
    db.execute("CREATE TABLE IF NOT EXISTS browser_pairing(id INTEGER PRIMARY KEY CHECK(id=1), extension TEXT, token TEXT)")


def _requests_table(db):
    db.execute("""CREATE TABLE IF NOT EXISTS pair_requests(request_id TEXT PRIMARY KEY, extension TEXT NOT NULL,
                  created_at TEXT NOT NULL, status TEXT NOT NULL, token TEXT)""")


def pairing(path, extension=None):
    with database(path) as db:
        _pairing_table(db)
        if extension is not None:
            if not re.fullmatch(r"[a-p]{32}", extension):
                raise ValueError("Paste the 32-letter ID shown by Chrome.")
            db.execute("""INSERT INTO browser_pairing VALUES(1,?,?) ON CONFLICT(id) DO UPDATE
                       SET extension=excluded.extension, token=excluded.token WHERE extension<>excluded.extension""",
                       (extension,secrets.token_urlsafe(32)))
        row = db.execute("SELECT extension, token FROM browser_pairing WHERE id=1").fetchone()
        return tuple(row) if row else None


def clear_pairing(path):
    with database(path) as db:
        _pairing_table(db)
        db.execute("DELETE FROM browser_pairing")


def _now(now):
    return now or datetime.now(timezone.utc)


def _fresh(row, now):
    return datetime.fromisoformat(row["created_at"]) > _now(now) - timedelta(minutes=REQUEST_MINUTES)


def request_pairing(path, extension, now=None):
    """A pending request for this extension: the open one if there is one, otherwise a new one."""
    with database(path) as db:
        _requests_table(db)
        for row in db.execute("SELECT * FROM pair_requests WHERE extension=? AND status='pending'", (extension,)):
            if _fresh(row, now):
                return row["request_id"]
        request_id = str(uuid4())
        db.execute("INSERT INTO pair_requests VALUES(?,?,?,?,NULL)",
                   (request_id, extension, _now(now).isoformat(), "pending"))
        return request_id


def pending_requests(path, now=None):
    with database(path) as db:
        _requests_table(db)
        rows = db.execute("SELECT * FROM pair_requests WHERE status='pending' ORDER BY created_at").fetchall()
    return [dict(row) for row in rows if _fresh(row, now)]


def decide(path, request_id, allow, now=None):
    """Allow: pair this extension (keeping its token if it was already paired). Deny: mark the request denied."""
    with database(path) as db:
        _requests_table(db)
        row = db.execute("SELECT * FROM pair_requests WHERE request_id=? AND status='pending'", (request_id,)).fetchone()
        if row is None or not _fresh(row, now):
            raise ValueError("This connection request has expired. Ask again from the extension.")
        extension = row["extension"]
    token = pairing(path, extension)[1] if allow else None
    with database(path) as db:
        db.execute("UPDATE pair_requests SET status=?, token=? WHERE request_id=?",
                   ("approved" if allow else "denied", token, request_id))


def pair_status(path, request_id, extension, now=None):
    """What the extension sees. The token is handed over once, then forgotten here."""
    with database(path) as db:
        _requests_table(db)
        row = db.execute("SELECT * FROM pair_requests WHERE request_id=? AND extension=?",
                         (request_id, extension)).fetchone()
        if row is None:
            return {"status": "unknown"}
        if row["status"] == "pending" and not _fresh(row, now):
            return {"status": "expired"}
        if row["status"] == "approved":
            db.execute("UPDATE pair_requests SET status='delivered', token=NULL WHERE request_id=?", (request_id,))
            return {"status": "approved", "token": row["token"]}
        return {"status": row["status"]}


class BrowserBridge:
    """The loopback bridge. It runs whenever the local app runs, paired or not, so the extension can ask."""

    # Raise when start()/stop() change. It is part of the app's cache key, so an app that keeps running while
    # its code is updated builds a new bridge instead of reusing one made by the old code.
    API = 3

    def __init__(self, path):
        self.path = path
        self.server = None
        self.identity = None
        self.port = None

    def start(self, app_port=None, port=BRIDGE_PORT):
        """Listen on port, or the next free one of the ten the extension scans. Returns {port, replaced}.

        * A bridge left in this process (Streamlit reloads changed modules after an update) is closed first.
        * An older AI Optimizer install in another folder holding the port is stopped (src/instances.py).
        * Anything else is left alone and the next port is used. OSError when all ten are taken.
        """
        from src import instances
        from src.collectors.browser_bridge import ThreadingLoopbackServer, handler_for
        from src.extension_id import EXTENSION_ID

        if self.identity == (app_port, port):
            return {"port": self.port, "replaced": None}
        self.stop()
        running = sys.__dict__.setdefault("_ai_optimizer_bridges", {})  # survives module reloads
        stale = running.get(port)
        if stale is not None and stale is not self:
            stale.stop()
        replaced = None
        handler = handler_for(self.path, EXTENSION_ID, None, product=True, app_port=app_port)
        for candidate in range(port, port + 10):
            try:
                self.server = ThreadingLoopbackServer(("127.0.0.1", candidate), handler)
            except OSError:
                if candidate != port:
                    continue
                replaced = instances.stop_older(candidate)
                if not replaced:
                    continue
                self.server = ThreadingLoopbackServer(("127.0.0.1", candidate), handler)
            self.port = candidate
            running[candidate] = self
            self.identity = app_port, port
            Thread(target=self.server.serve_forever, daemon=True).start()
            return {"port": candidate, "replaced": replaced}
        raise OSError(f"Ports {port}–{port + 9} are all in use.")

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
            running = sys.__dict__.get("_ai_optimizer_bridges", {})
            if running.get(self.port) is self:
                del running[self.port]
        self.identity = None

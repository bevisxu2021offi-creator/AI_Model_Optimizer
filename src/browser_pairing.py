"""Keep a single opt-in extension pairing across app restarts, and the one-click pairing requests.

One-click pairing (spec 4.6): the extension POSTs /pair-request; the web app asks "Allow this browser to
connect?"; on "Allow" the token is created here and handed to the extension once through /pair-status.
"""
import re
import secrets
from datetime import datetime, timedelta, timezone
from http.server import ThreadingHTTPServer
from threading import Thread
from uuid import uuid4

from src.collectors.base import database
from src.config import BRIDGE_PORT

REQUEST_MINUTES = 5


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

    def __init__(self, path):
        self.path = path
        self.server = None
        self.identity = None

    def start(self, app_port=None, port=BRIDGE_PORT):
        from src.collectors.browser_bridge import handler_for
        from src.extension_id import EXTENSION_ID

        if self.identity == (app_port, port):
            return
        self.stop()
        self.server = ThreadingHTTPServer(("127.0.0.1", port),
                                          handler_for(self.path, EXTENSION_ID, None, product=True, app_port=app_port))
        self.identity = app_port, port
        Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.identity = None

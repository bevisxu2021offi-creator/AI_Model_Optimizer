"""Keep a single opt-in extension pairing across app restarts."""
import re
import secrets
from http.server import ThreadingHTTPServer
from threading import Thread

from src.collectors.base import database
from src.config import BRIDGE_PORT
from src.collectors.browser_bridge import handler_for


def pairing(path, extension=None):
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS browser_pairing(id INTEGER PRIMARY KEY CHECK(id=1), extension TEXT, token TEXT)")
        if extension is not None:
            if not re.fullmatch(r"[a-p]{32}", extension):
                raise ValueError("Paste the 32-letter ID shown by Chrome.")
            db.execute("""INSERT INTO browser_pairing VALUES(1,?,?) ON CONFLICT(id) DO UPDATE
                       SET extension=excluded.extension, token=excluded.token WHERE extension<>excluded.extension""",
                       (extension,secrets.token_urlsafe(32)))
        row = db.execute("SELECT extension, token FROM browser_pairing WHERE id=1").fetchone()
        return tuple(row) if row else None


class BrowserBridge:
    def __init__(self, path):
        self.path = path
        self.server = None
        self.identity = None

    def start(self, config, port=BRIDGE_PORT):
        if self.identity == (config, port):
            return
        self.stop()
        self.server = ThreadingHTTPServer(("127.0.0.1", port), handler_for(self.path, *config, product=True))
        self.identity = config, port
        Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        self.identity = None


def clear_pairing(path):
    with database(path) as db:
        db.execute("DELETE FROM browser_pairing")

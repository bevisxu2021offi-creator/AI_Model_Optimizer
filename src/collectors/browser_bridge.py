"""Opt-in, write-only loopback receiver for a paired browser extension."""
import argparse
import hmac
import json
import re
import secrets
from datetime import datetime, timezone
from uuid import uuid4
from http.server import BaseHTTPRequestHandler, HTTPServer

from src.collectors.base import database, store
from src.collectors.history_import import records
from src.config import BRIDGE_PORT, CATEGORIES, RATING_SCORES
from src.paths import history_path

LIMIT = 8192
PROVIDERS = {"ChatGPT", "Claude", "Gemini"}

ALLOWED = {"source_event_id", "timestamp", "session_id", "task_category", "input_tokens",
           "output_tokens", "total_tokens", "duration", "retry_count", "displayed_model",
           "token_estimate_method"}


def handler_for(db_path, extension, token, product=False):
    origin = f"chrome-extension://{extension}"

    class Handler(BaseHTTPRequestHandler):
        def respond(self, code, payload=None):
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            if self.headers.get("Origin") == origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
            if self.command == "OPTIONS" and code == 204:
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.end_headers()
            if payload:
                self.wfile.write(json.dumps(payload).encode())

        def valid_origin(self):
            return (self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
                    and self.headers.get("Origin") == origin
                    and (self.path == "/events" or product and self.path in {"/status", "/recommend", "/usage", "/feedback"}))

        def do_OPTIONS(self):
            self.respond(204 if self.valid_origin() else 403)

        def do_POST(self):
            credential = self.headers.get("Authorization", "")
            if not self.valid_origin() or not hmac.compare_digest(credential, f"Bearer {token}"):
                self.respond(403)
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= LIMIT:
                    self.respond(413)
                    return
                self.connection.settimeout(3)
                payload = json.loads(self.rfile.read(size))
                if product and self.path != "/events":
                    if self.path == "/status":
                        self.respond(200, {"connected": True})
                    elif self.path == "/recommend":
                        from src.quick_recommend import recommendation

                        if not isinstance(payload, dict):
                            raise ValueError
                        self.respond(200, recommendation(db_path, payload.get("task"), payload.get("priority", "Balanced")))
                    elif self.path == "/feedback":
                        if not isinstance(payload, dict):
                            raise ValueError
                        from src.state import load_registry

                        model, category, rating = (payload.get(key) for key in ("model", "category", "rating"))
                        if (not isinstance(model, str) or model not in load_registry().index
                                or category not in CATEGORIES or rating not in RATING_SCORES):
                            raise ValueError
                        with database(db_path) as db:
                            db.execute("INSERT INTO browser_feedback VALUES(?,?,?,?,?)",
                                       (str(uuid4()), datetime.now(timezone.utc).isoformat(), category, model,
                                        RATING_SCORES[rating]))
                        self.respond(200, {"saved": True})
                    else:
                        import pandas as pd
                        from src.usage_report import display, metrics, window

                        with database(db_path) as db:
                            data = pd.read_sql_query("SELECT * FROM usage_events", db)
                        self.respond(200, {label: display(label, value)
                                           for label, value in metrics(window(data, "Today")).items()})
                    return
                if not isinstance(payload, dict):
                    raise ValueError
                provider = payload.pop("provider", "")
                if provider not in PROVIDERS or set(payload) - ALLOWED:
                    raise ValueError
                if not re.fullmatch(r"[a-f0-9]{64}", payload.get("source_event_id", "")):
                    raise ValueError
                if not re.fullmatch(r"[a-f0-9]{64}", payload.get("session_id", "")):
                    raise ValueError
                if payload.get("task_category") not in CATEGORIES:
                    raise ValueError
                method = payload.get("token_estimate_method")
                if method is not None and not (isinstance(method, str) and re.fullmatch(r"[a-z0-9-]{1,40}", method)):
                    raise ValueError
                # Visible UI labels are not exact model IDs and cannot train quality profiles.
                shown = payload.pop("displayed_model", None)
                if shown is not None and (not isinstance(shown, str) or len(shown) > 80):
                    raise ValueError
                payload.update(environment=f"{provider} web", token_measurement="estimated",
                               data_confidence=f"Browser metadata; displayed label: {shown}" if shown else "Browser metadata")
                valid = list(records(json.dumps([payload]).encode(), "json"))
                with database(db_path) as db:
                    count = store(db, f"Browser {provider}", valid)
                self.respond(200, {"imported": count})
            except (ValueError, TypeError, TimeoutError):
                self.respond(400)

        def log_message(self, format, *args):
            # Log status at the sender. Avoid printing headers or body.
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("extension_id")
    parser.add_argument("--port", type=int, default=BRIDGE_PORT)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-p]{32}", args.extension_id):
        parser.error("Enter the 32-letter ID displayed by Chrome after loading the extension.")
    path = history_path()
    token = secrets.token_urlsafe(32)
    with HTTPServer(("127.0.0.1", args.port), handler_for(path, args.extension_id, token)) as server:
        print(f"Listening at http://127.0.0.1:{args.port}. Paste this pairing code in the extension: {token}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()

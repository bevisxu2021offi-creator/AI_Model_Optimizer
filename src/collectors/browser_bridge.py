"""Opt-in, write-only loopback receiver for a paired browser extension."""
import argparse
import hmac
import json
import re
import secrets
from datetime import datetime, timezone
from uuid import uuid4
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
import os
import socket
import socketserver
import sys

from src.collectors.base import database, store
from src.collectors.history_import import records
from src.config import BRIDGE_PORT, CATEGORIES, RATING_SCORES
from src.paths import history_path

LIMIT = 8192


class _NoNameLookup:
    """http.server looks up the bound address's host name (socket.getfqdn), which can hang for many seconds when
    DNS is slow or broken (seen on GitHub's macOS runners) and froze the first page. A loopback server needs no name."""

    # On Windows SO_REUSEADDR lets a second process bind a port that is already taken, so an older install
    # holding the bridge port went unnoticed and both answered. Windows binds exclusively instead.
    allow_reuse_address = os.name != "nt"

    def handle_error(self, _request, _client_address):
        from src import problems  # O9: type and code location only; the request is never logged

        problems.record("bridge", sys.exc_info()[1])

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


class LoopbackServer(_NoNameLookup, HTTPServer):
    pass


class ThreadingLoopbackServer(_NoNameLookup, ThreadingHTTPServer):
    pass
PROVIDERS = {"ChatGPT", "Claude", "Gemini"}

ALLOWED = {"source_event_id", "timestamp", "session_id", "task_category", "input_tokens",
           "output_tokens", "total_tokens", "duration", "retry_count", "displayed_model",
           "token_estimate_method"}


PAIRING_PATHS = {"/hello", "/pair-request", "/pair-status"}
PRODUCT_PATHS = {"/status", "/recommend", "/usage", "/feedback", "/entry-settings", "/entry-recommend",
                 "/entry-feedback", "/web-ratings"}


def entry_settings(db_path, payload):
    """The read-only settings snapshot the extension keeps (no keys, no history), plus the extension version this
    app ships (O8). Records the version the extension reports."""
    from src import browser_pairing, pacing
    from src.catalog.extension_snapshot import active_snapshot
    from src.plan import get_plan
    from src.state import load_registry

    browser_pairing.note_extension(db_path, payload.get("version") if isinstance(payload, dict) else None)
    saved = get_plan(db_path)
    config = saved["access_config"]
    offline = {key: config[key] for key in ("version", "configured", "region", "free_entries", "allow_api")}
    registry = load_registry()
    quota = pacing.blocked(db_path, registry) if saved["quotas"].get("rows") else {}
    blocked = [registry.at[model, "catalog_model_id"] if "catalog_model_id" in registry else model for model in quota]
    return {"access_config": offline, "subscriptions": saved["subscriptions"], "blocked": blocked,
            "strongest": saved["strongest"], "api_catalog": active_snapshot(),
            "extension_version": browser_pairing.shipped_extension()}


def handler_for(db_path, extension, token, product=False, app_port=None):
    """token=None: the app's bridge. The pairing is read from the database on every request, so allowing a
    browser in the web app takes effect at once, and /hello, /pair-request and /pair-status answer the
    expected extension (the fixed ID) without a token. A fixed token: the stand-alone bridge in main()."""
    dynamic = token is None
    asking = f"chrome-extension://{extension}"

    def credentials():
        if not dynamic:
            return extension, token
        from src.browser_pairing import pairing

        return pairing(db_path) or (extension, None)

    class Handler(BaseHTTPRequestHandler):
        def allowed_origin(self):
            origin = self.headers.get("Origin")
            if dynamic and product and self.path in PAIRING_PATHS:
                return origin == asking
            return origin == f"chrome-extension://{credentials()[0]}"

        def respond(self, code, payload=None):
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            if self.allowed_origin():
                self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin"))
                self.send_header("Vary", "Origin")
            if self.command == "OPTIONS" and code == 204:
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.end_headers()
            if payload:
                self.wfile.write(json.dumps(payload).encode())

        def valid_origin(self):
            paths = {"/events"} | (PRODUCT_PATHS if product else set()) | (PAIRING_PATHS if dynamic and product else set())
            return (self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
                    and self.path in paths and self.allowed_origin())

        def pairing_step(self, payload):
            from src import browser_pairing

            if self.path == "/hello":
                saved = browser_pairing.pairing(db_path)
                return {"app": "AI Optimizer", "app_port": app_port, "paired": bool(saved and saved[0] == extension)}
            if self.path == "/pair-request":
                return {"request_id": browser_pairing.request_pairing(db_path, extension)}
            if not isinstance(payload, dict) or not isinstance(payload.get("request_id"), str):
                raise ValueError
            return browser_pairing.pair_status(db_path, payload["request_id"], extension)

        def do_OPTIONS(self):
            self.respond(204 if self.valid_origin() else 403)

        def do_POST(self):
            if not self.valid_origin():
                self.respond(403)
                return
            if self.path not in PAIRING_PATHS:
                expected = credentials()[1]
                credential = self.headers.get("Authorization", "")
                if expected is None or not hmac.compare_digest(credential, f"Bearer {expected}"):
                    self.respond(403)
                    return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= LIMIT:
                    self.respond(413)
                    return
                self.connection.settimeout(3)
                payload = json.loads(self.rfile.read(size))
                if self.path in PAIRING_PATHS:
                    self.respond(200, self.pairing_step(payload))
                    return
                if product and self.path != "/events":
                    if self.path == "/status":
                        self.respond(200, {"connected": True})
                    elif self.path == "/recommend":
                        from src.entry_recommend import recommend_entry

                        if not isinstance(payload, dict):
                            raise ValueError
                        result = recommend_entry(db_path, payload.get("task"), payload.get("priority", "Balanced"))
                        result.update(reason="best_prior", reason_values={}, relaxed=None, exploring=False,
                                      evidence_status="unconfirmed" if not result["recommendation"] else "local")
                        self.respond(200, result)
                    elif self.path == "/entry-settings":
                        self.respond(200, entry_settings(db_path, payload))
                    elif self.path == "/entry-recommend":
                        from src import entry_feedback
                        from src.entry_recommend import recommend_entry

                        fields = {"task", "priority", "attachments", "host", "level", "intent", "output", "current_model",
                                  "limit_hits"}
                        if not isinstance(payload, dict) or payload.keys() - fields:
                            raise ValueError
                        if "task" not in payload:
                            raise ValueError
                        result = recommend_entry(db_path, **payload)
                        entry_feedback.note_gap(db_path, result)
                        if result["recommendation"]:
                            result["feedback_id"] = entry_feedback.record(db_path, result)
                        self.respond(200, result)
                    elif self.path == "/entry-feedback":
                        from src.entry_feedback import feedback

                        if not isinstance(payload, dict) or set(payload) != {"identifier", "entry_id", "value"}:
                            raise ValueError
                        feedback(db_path, **payload)
                        self.respond(200, {"saved": True})
                    elif self.path == "/web-ratings":
                        from src import web_ratings

                        if not isinstance(payload, dict) or set(payload) != {"ratings"}:
                            raise ValueError
                        web_ratings.save(db_path, payload["ratings"])
                        self.respond(200, {"saved": True})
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
    with LoopbackServer(("127.0.0.1", args.port), handler_for(path, args.extension_id, token)) as server:
        print(f"Listening at http://127.0.0.1:{args.port}. Paste this pairing code in the extension: {token}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()

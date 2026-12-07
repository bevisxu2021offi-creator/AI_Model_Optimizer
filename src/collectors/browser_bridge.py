"""Opt-in, write-only loopback receiver for a paired browser extension."""
import argparse
import hmac
import json
import os
import re
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from src.collectors.base import database, store
from src.collectors.history_import import records

ROOT = Path(__file__).resolve().parents[2]
LIMIT = 8192
PROVIDERS = {"ChatGPT", "Claude", "Gemini"}
CATEGORIES = {"code", "math", "knowledge", "reasoning", "general"}
ALLOWED = {"source_event_id", "timestamp", "session_id", "task_category", "input_tokens",
           "output_tokens", "total_tokens", "duration", "retry_count", "displayed_model"}


def handler_for(db_path, extension, token):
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
                    and self.headers.get("Origin") == origin and self.path == "/events")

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
    parser.add_argument("--port", type=int, default=8515)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-p]{32}", args.extension_id):
        parser.error("Enter the 32-letter ID displayed by Chrome after loading the extension.")
    path = Path(os.environ.get("ROUTER_HISTORY_PATH", ROOT / "data/personal_history.sqlite"))
    token = secrets.token_urlsafe(32)
    with HTTPServer(("127.0.0.1", args.port), handler_for(path, args.extension_id, token)) as server:
        print(f"Listening at http://127.0.0.1:{args.port}. Paste this pairing code in the extension: {token}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()

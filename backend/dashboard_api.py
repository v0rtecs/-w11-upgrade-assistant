"""Read-only dashboard API, loopback only. Python 3.9+ standard library.
Never expose directly to LAN/Internet. Use HTTPS reverse proxy and separate
operator authentication for any remote/mobile access.
"""
import hmac
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from dashboard_snapshot import snapshot
from reboot_history import read_reboot_history
from urllib.parse import urlsplit, parse_qs, unquote
from contextlib import closing

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        supplied = self.headers.get("Authorization", "")
        expected = "Bearer " + self.server.dashboard_token
        if not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
            return self.respond(401, {"error": "unauthorized"})
        try:
            url = urlsplit(self.path)
            parts = url.path.split("/")
            history = len(parts) == 6 and parts[:4] == ["", "api", "v1", "devices"] and parts[5] == "reboots"
            if url.path != "/api/v1/dashboard" and not history:
                return self.respond(404, {"error": "not_found"})
            if history:
                computer_id = unquote(parts[4], errors="strict")
                query = parse_qs(url.query, keep_blank_values=True, strict_parsing=True, max_num_fields=4)
                limits = query.get("limit", ["50"])
                if (set(query) - {"limit"} or len(limits) != 1 or
                    not limits[0].isascii() or not limits[0].isdigit() or len(limits[0]) > 3 or
                    not 1 <= int(limits[0]) <= 200 or not 1 <= len(computer_id) <= 128 or
                    "/" in computer_id or any(ord(ch) < 32 for ch in computer_id)):
                    return self.respond(400, {"error": "invalid_request"})
        except (ValueError, UnicodeError):
            return self.respond(400, {"error": "invalid_request"})
        try:
            from pathlib import Path
            with closing(sqlite3.connect(Path(self.server.db_path).as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
                # Existing dashboard token is fleet-wide; never issue it to local CSA operators.
                data = {"computer_id": computer_id, "reboots": read_reboot_history(db, computer_id, int(limits[0]))} if history else snapshot(db)
        except (sqlite3.Error, ValueError):
            return self.respond(503, {"error": "snapshot_unavailable"})
        return self.respond(200, data)

    def do_POST(self):
        return self.respond(405, {"error": "method_not_allowed"})

    def respond(self, status, data):
        body = json.dumps(data, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass

def serve():
    token = os.environ.get("W11_DASHBOARD_TOKEN", "")
    if len(token) < 32:
        raise SystemExit("Set W11_DASHBOARD_TOKEN to a random 32+ character secret")
    db_path = os.path.abspath(os.environ.get("W11_DB_PATH", "w11-heartbeats.sqlite3"))
    if not os.path.isfile(db_path):
        raise SystemExit("Database does not exist; start heartbeat receiver first")
    server = ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("W11_DASHBOARD_PORT", "8766"))), DashboardHandler)
    server.dashboard_token = token
    server.db_path = db_path
    print("Dashboard API listening on loopback only; do not expose directly")
    server.serve_forever()

if __name__ == "__main__":
    serve()

"""HTTP integration tests: temporary SQLite database, loopback only."""
import http.client
import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from dashboard_api import DashboardHandler, load_operator_config
from operator_scope import Operator
from boot_events import init_db, record_heartbeat, parse_utc

class DashboardHTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        path = str(Path(self.tmp.name) / "test.sqlite3")
        db = sqlite3.connect(path)
        try:
            init_db(db)
            for cid, minute in (("A", "02"), ("B", "04")):
                for boot, observed in (("09:00", "10:00"), ("10:"+minute, "10:05")):
                    stamp = lambda t: "2026-12-08T"+t+":00Z"
                    record_heartbeat(db, dict(computer_id=cid, probe_status="ok",
                        boot_id=stamp(boot), observed_at_utc=stamp(observed)), stamp(observed))
            db.commit()
        finally:
            db.close()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), DashboardHandler)
        self.server.db_path = path
        self.server.dashboard_token = "test-only-" + "x"*32
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def request(self, path, token=True, method="GET"):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            headers = {"Authorization": "Bearer "+(self.server.dashboard_token if token is True else token)} if token else {}
            conn.request(method, path, headers=headers)
            response = conn.getresponse()
            return response.status, json.loads(response.read()), response.getheader("Cache-Control")
        finally:
            conn.close()

    def test_scoped_http(self):
        reader = "r"*32
        admin = "a"*32
        self.server.operator_credentials = ((reader, Operator("site_reader", frozenset({"site-a"}))),
                                            (admin, Operator("it_admin")))
        self.server.device_assignments = {"A": "site-a", "B": "site-b"}
        status, body, _ = self.request("/api/v1/dashboard", reader)
        self.assertEqual(status, 200)
        self.assertEqual([d["computer_id"] for d in body["devices"]], ["A"])
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["online"] + body["no_recent_contact"], 1)
        self.assertEqual(self.request("/api/v1/devices/A/reboots", reader)[0], 200)
        self.assertEqual(self.request("/api/v1/devices/B/reboots", reader)[0], 404)
        self.assertEqual(self.request("/api/v1/devices/C/reboots", reader)[0], 404)
        self.assertEqual(self.request("/api/v1/devices/B/reboots", admin)[0], 200)
        self.assertEqual(self.request("/api/v1/dashboard")[0], 401)
        self.assertEqual(self.request("/api/v1/dashboard", "unknown")[0], 401)

    def test_config_rejects_duplicate_tokens(self):
        path = Path(self.tmp.name) / "operators.json"
        entry = {"token": "r"*32, "role": "site_reader", "sites": ["site-a"]}
        path.write_text(json.dumps({"assignments": {"A": "site-a"}, "operators": [entry, entry]}), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_operator_config(path)
        path.write_text(json.dumps({"assignments": {"A": "site-a"}, "operators": [entry]}), encoding="utf-8")
        credentials, assignments = load_operator_config(path)
        self.assertEqual(credentials[0][1].sites, frozenset({"site-a"}))
        self.assertEqual(assignments, {"A": "site-a"})

    def test_authentication(self):
        self.assertEqual(self.request("/api/v1/devices/A/reboots", False)[0], 401)

    def test_isolation_and_cache(self):
        for cid, minute in (("A", "02"), ("B", "04")):
            status, body, cache = self.request("/api/v1/devices/"+cid+"/reboots?limit=1")
            self.assertEqual(status, 200)
            self.assertEqual(cache, "no-store")
            self.assertEqual(body["computer_id"], cid)
            self.assertEqual(len(body["reboots"]), 1)
            self.assertEqual(parse_utc(body["reboots"][0]["boot_id"]),
                             parse_utc("2026-12-08T10:"+minute+":00Z"))

    def test_invalid_queries(self):
        for query in ("limit=0", "limit=201", "limit=1&limit=2", "limit=", "other=1"):
            with self.subTest(query=query):
                self.assertEqual(self.request("/api/v1/devices/A/reboots?"+query)[0], 400)

    def test_unknown_and_read_only(self):
        self.assertEqual(self.request("/api/v1/devices/A/unknown")[0], 404)
        self.assertEqual(self.request("/api/v1/devices/A/reboots", method="POST")[0], 405)

if __name__ == "__main__":
    unittest.main()

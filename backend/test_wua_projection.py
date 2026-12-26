import sqlite3
import unittest
from datetime import datetime, timezone, timedelta
from wua_snapshot_store import init_store, save_snapshot
from wua_projection import project_wua

class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.addCleanup(self.conn.close)
        init_store(self.conn)
        self.now = datetime(2026, 12, 26, tzinfo=timezone.utc)
        save_snapshot(self.conn, "a", {
            "schema_version": 1, "sampled_at_utc": self.now.isoformat(),
            "wua_busy": True, "wua_reboot_required": False}, self.now)

    def test_online(self):
        self.assertEqual(project_wua(self.conn, "a", online=True, now=self.now)["state"], "busy")

    def test_offline(self):
        self.assertEqual(project_wua(self.conn, "a", online=False, now=self.now),
                         {"state": "not_verifiable", "sampled_at_utc": None})

    def test_expired(self):
        self.assertEqual(project_wua(self.conn, "a", online=True,
                         now=self.now + timedelta(seconds=181))["state"], "unknown")

    def test_other_device(self):
        self.assertEqual(project_wua(self.conn, "b", online=True, now=self.now)["state"], "unknown")

if __name__ == "__main__":
    unittest.main()

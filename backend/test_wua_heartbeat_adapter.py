import sqlite3
import unittest
from datetime import datetime, timedelta, timezone
from wua_heartbeat_adapter import ingest_wua
from wua_snapshot_store import init_store, read_snapshot

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        init_store(self.db)
        self.db.commit()
        self.now = datetime(2026, 12, 29, 18, tzinfo=timezone.utc)

    def tearDown(self):
        self.db.close()

    def envelope(self, age=0, busy=True):
        return {"device_id": "untrusted", "wua_activity": {
            "schema_version": 1,
            "sampled_at_utc": (self.now-timedelta(seconds=age)).isoformat(),
            "wua_busy": busy, "wua_reboot_required": False}}

    def ingest(self, envelope, historical=False):
        return ingest_wua(self.db, "authenticated", envelope,
                          historical=historical, now=self.now)

    def test_authenticated_identity(self):
        self.assertTrue(self.ingest(self.envelope()))
        self.assertIsNotNone(read_snapshot(self.db, "authenticated", self.now))
        self.assertIsNone(read_snapshot(self.db, "untrusted", self.now))

    def test_history_and_order(self):
        self.assertTrue(self.ingest(self.envelope(10, False)))
        self.assertFalse(self.ingest(self.envelope(), historical=True))
        self.assertFalse(self.ingest(self.envelope(), historical=None))
        self.assertFalse(self.ingest(self.envelope(20)))
        self.assertFalse(self.ingest(self.envelope(10)))
        self.assertFalse(read_snapshot(self.db, "authenticated", self.now)["wua_busy"])

    def test_missing_and_invalid(self):
        self.assertTrue(self.ingest(self.envelope(10)))
        for envelope in ({}, None, self.envelope(181), self.envelope(-1)):
            self.assertFalse(self.ingest(envelope))
        self.assertTrue(read_snapshot(self.db, "authenticated", self.now)["wua_busy"])

    def test_rollback(self):
        self.assertTrue(self.ingest(self.envelope()))
        self.db.rollback()
        self.assertIsNone(read_snapshot(self.db, "authenticated", self.now))

    def test_database_error_propagates(self):
        self.db.execute("DROP TABLE wua_snapshot")
        with self.assertRaises(sqlite3.OperationalError):
            self.ingest(self.envelope())

    def test_missing_identity(self):
        with self.assertRaises(ValueError):
            ingest_wua(self.db, "", self.envelope(), historical=False, now=self.now)

if __name__ == "__main__":
    unittest.main()

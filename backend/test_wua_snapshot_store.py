import sqlite3
import unittest
from datetime import datetime, timedelta, timezone
from wua_snapshot_store import init_store, save_snapshot, read_snapshot

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        init_store(self.db)
        self.now = datetime(2026, 12, 24, 18, tzinfo=timezone.utc)

    def tearDown(self):
        self.db.close()

    def sample(self, age=0, busy=True):
        return dict(schema_version=1,
                    sampled_at_utc=(self.now-timedelta(seconds=age)).isoformat(),
                    wua_busy=busy, wua_reboot_required=False)

    def test_order_and_duplicate(self):
        self.assertTrue(save_snapshot(self.db, "a", self.sample(10, False), self.now))
        self.assertFalse(save_snapshot(self.db, "a", self.sample(20), self.now))
        self.assertFalse(save_snapshot(self.db, "a", self.sample(10), self.now))
        self.assertFalse(read_snapshot(self.db, "a", self.now)["wua_busy"])
        self.assertTrue(save_snapshot(self.db, "a", self.sample(), self.now))

    def test_expiry(self):
        save_snapshot(self.db, "a", self.sample(), self.now)
        self.assertIsNotNone(read_snapshot(self.db, "a", self.now+timedelta(seconds=180)))
        self.assertIsNone(read_snapshot(self.db, "a", self.now+timedelta(seconds=181)))

    def test_invalid_and_isolation(self):
        self.assertFalse(save_snapshot(self.db, "a", self.sample(181), self.now))
        self.assertFalse(save_snapshot(self.db, "a", self.sample(-1), self.now))
        self.assertFalse(save_snapshot(self.db, "a", {}, self.now))
        self.assertTrue(save_snapshot(self.db, "a", self.sample(), self.now))
        self.assertIsNone(read_snapshot(self.db, "b", self.now))
        self.assertTrue(save_snapshot(self.db, "b", self.sample(20, False), self.now))
        self.assertTrue(read_snapshot(self.db, "a", self.now)["wua_busy"])

    def test_transaction_rollback(self):
        self.db.commit()
        save_snapshot(self.db, "a", self.sample(), self.now)
        self.db.rollback()
        self.assertIsNone(read_snapshot(self.db, "a", self.now))

if __name__ == "__main__":
    unittest.main()

import sqlite3
import unittest
from boot_events import init_db, record_heartbeat
from reboot_history import read_reboot_history

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        init_db(self.db)
        for cid in ("A", "B"):
            for boot, observed in (("09:00", "10:00"), ("10:02", "10:03")):
                self.send(cid, boot, observed)

    def tearDown(self):
        self.db.close()

    def send(self, cid, boot, observed, metric=None):
        stamp = lambda t: "2026-12-08T" + t + ":00Z"
        record_heartbeat(self.db, dict(computer_id=cid, probe_status="ok",
            boot_id=stamp(boot), observed_at_utc=stamp(observed),
            boot_metric=metric), stamp(observed))

    def test_pending_and_timeout(self):
        for now, expected in (("10:12", "pending"), ("10:13", "unavailable")):
            rows = read_reboot_history(self.db, "A", now="2026-12-08T"+now+":00Z")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["boot_metric_status"], expected)
            self.assertIsNone(rows[0]["boot_duration_ms"])

    def test_late_metric_and_isolation(self):
        self.send("A", "10:02", "10:15", dict(probe_status="ok",
            boot_id="2026-12-08T10:02:00Z", boot_duration_ms=48000))
        self.assertEqual(read_reboot_history(self.db, "A")[0]["boot_duration_ms"], 48000)
        self.assertEqual(read_reboot_history(self.db, "A")[0]["boot_metric_status"], "available")
        self.assertIsNone(read_reboot_history(self.db, "B")[0]["boot_duration_ms"])

    def test_limit(self):
        self.send("A", "10:20", "10:21")
        rows = read_reboot_history(self.db, "A", limit=1)
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["boot_id"].startswith("2026-12-08T10:20"))
        for bad in (0, 201, True):
            with self.assertRaises(ValueError):
                read_reboot_history(self.db, "A", limit=bad)

if __name__ == "__main__":
    unittest.main()

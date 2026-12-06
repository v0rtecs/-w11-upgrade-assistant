import sqlite3
import unittest
from boot_events import init_db, record_heartbeat

class BootMetricTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        init_db(self.db)
        self.boot = "2026-12-06T10:02:00Z"
        self.send("2026-12-06T10:00:00Z", boot="2026-12-06T09:00:00Z")
        self.send("2026-12-06T10:03:00Z")

    def tearDown(self):
        self.db.close()

    def send(self, observed, boot=None, metric=None):
        return record_heartbeat(self.db, dict(computer_id="test", probe_status="ok",
            boot_id=boot or self.boot, observed_at_utc=observed, boot_metric=metric), observed)

    def duration(self):
        return self.db.execute("SELECT boot_duration_ms FROM reboot_observations").fetchone()[0]

    def metric(self, duration=48000, boot=None):
        return dict(probe_status="ok", boot_id=boot or self.boot, boot_duration_ms=duration)

    def test_late_metric(self):
        self.assertIsNone(self.duration())
        self.send("2026-12-06T10:04:00Z", metric=self.metric())
        self.assertEqual(self.duration(), 48000)

    def test_wrong_boot(self):
        self.send("2026-12-06T10:04:00Z", metric=self.metric(48000, "2026-12-06T09:00:00Z"))
        self.assertIsNone(self.duration())

    def test_invalid_duration(self):
        self.send("2026-12-06T10:04:00Z", metric=self.metric(True))
        self.assertIsNone(self.duration())

    def test_first_valid_wins(self):
        self.send("2026-12-06T10:04:00Z", metric=self.metric())
        self.send("2026-12-06T10:05:00Z", metric=self.metric(90000))
        self.assertEqual(self.duration(), 48000)

if __name__ == "__main__":
    unittest.main()

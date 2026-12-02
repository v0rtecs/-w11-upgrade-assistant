import unittest
from reboot_metrics import reboot_metrics

class RebootMetricsTests(unittest.TestCase):
    def test_normal(self):
        r = reboot_metrics("2026-12-01T10:00:00Z", "2026-12-02T18:01:00Z",
                           "2026-12-02T18:00:00Z", "2026-12-02T18:02:00Z",
                           "2026-12-02T18:01:50Z")
        self.assertEqual(r["heartbeat_gap_seconds"], 120)
        self.assertEqual(r["boot_to_observation_seconds"], 50)
        self.assertIsNone(r["boot_duration_ms"])

    def test_same_boot(self):
        self.assertIsNone(reboot_metrics("2026-12-02T18:01:00Z",
            "2026-12-02T19:01:00+01:00", None, None, None))

    def test_missing_previous_boot(self):
        self.assertIsNone(reboot_metrics(None, "2026-12-02T18:01:00Z",
                                         None, None, None))

    def test_clock_anomalies(self):
        r = reboot_metrics("2026-12-01T10:00:00Z", "2026-12-02T18:01:00Z",
                           "2026-12-02T18:03:00Z", "2026-12-02T18:02:00Z",
                           "2026-12-02T18:00:50Z")
        self.assertIsNone(r["heartbeat_gap_seconds"])
        self.assertIsNone(r["boot_to_observation_seconds"])

if __name__ == "__main__":
    unittest.main()

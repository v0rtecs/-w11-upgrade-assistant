import unittest
from datetime import datetime, timedelta, timezone
from wua_activity import normalize_activity, activity_label

class WuaActivityTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 22, 19, tzinfo=timezone.utc)

    def sample(self, age=0, busy=False, reboot=False):
        return dict(schema_version=1,
                    sampled_at_utc=(self.now-timedelta(seconds=age)).isoformat(),
                    wua_busy=busy, wua_reboot_required=reboot)

    def test_age_boundaries(self):
        for age, valid in [(0, True), (180, True), (181, False), (-1, False)]:
            with self.subTest(age=age):
                self.assertEqual(normalize_activity(self.sample(age), self.now) is not None, valid)

    def test_labels(self):
        for busy, reboot, label in [(True, True, "busy"), (False, True, "reboot_required"),
                                    (False, False, "idle"), (None, False, "unknown"),
                                    (None, True, "reboot_required"), (False, None, "unknown")]:
            with self.subTest(busy=busy, reboot=reboot):
                self.assertEqual(activity_label(self.sample(busy=busy, reboot=reboot), self.now), label)

    def test_invalid_fields(self):
        for key, value in [("schema_version", True), ("schema_version", 2),
                           ("wua_busy", 1), ("wua_reboot_required", "false"),
                           ("sampled_at_utc", "invalid"), ("sampled_at_utc", "2026-12-22T19:00:00")]:
            with self.subTest(key=key, value=value):
                sample = self.sample()
                sample[key] = value
                self.assertIsNone(normalize_activity(sample, self.now))

    def test_missing_fields(self):
        for key in self.sample():
            sample = self.sample()
            del sample[key]
            self.assertIsNone(normalize_activity(sample, self.now))
        self.assertEqual(activity_label(None, self.now), "unknown")

if __name__ == "__main__":
    unittest.main()

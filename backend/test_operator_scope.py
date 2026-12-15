import unittest
from operator_scope import Operator, may_read, scoped_snapshot

class OperatorScopeTests(unittest.TestCase):
    def setUp(self):
        self.assignments = {"A": "site-a", "B": "site-b"}
        self.reader = Operator("site_reader", frozenset({"site-a"}))

    def test_site_isolation(self):
        self.assertTrue(may_read(self.reader, "A", self.assignments))
        self.assertFalse(may_read(self.reader, "B", self.assignments))
        self.assertFalse(may_read(self.reader, "C", self.assignments))

    def test_unknown_roles_denied(self):
        for role in ("agent", "", "unknown"):
            self.assertFalse(may_read(Operator(role), "A", self.assignments))

    def test_admin_can_read_unassigned(self):
        self.assertTrue(may_read(Operator("it_admin"), "C", self.assignments))

    def test_aggregates_do_not_leak(self):
        data = {"generated_at_utc": "2026-12-15T00:00:00Z", "stale_after_seconds": 180,
                "devices": [{"computer_id": "A", "status": "online"},
                            {"computer_id": "B", "status": "no_recent_contact"}],
                "total": 2, "online": 1, "no_recent_contact": 1}
        result = scoped_snapshot(data, self.reader, self.assignments)
        self.assertEqual([d["computer_id"] for d in result["devices"]], ["A"])
        self.assertEqual((result["total"], result["online"], result["no_recent_contact"]), (1, 1, 0))
        self.assertEqual(data["total"], 2)

if __name__ == "__main__":
    unittest.main()

import unittest

from decisions import compare_inventory, query, readiness, review


class Checks(unittest.TestCase):
    def test_inventory_handles_missing_and_null_separately(self):
        for expected, actual in [({}, {"A": None}), ({"A": None}, {}),
                                 ({"A": None}, {"A": None}), ({"A": 0}, {"A": None})]:
            with self.subTest(expected=expected, actual=actual):
                self.assertEqual(compare_inventory(expected, actual), ["A"])
        self.assertEqual(compare_inventory({"A": 0}, {"A": 0}), [])

    def test_active_is_insufficient(self):
        self.assertEqual(readiness("active", False, 2, 1), "wait_for_dependency")
        self.assertEqual(readiness("inactive", True, 2, 1), "check_startup")
        self.assertEqual(readiness("active", True, 2, 1), "review_config")
        self.assertEqual(readiness("active", True, None, None), "review_config")
        self.assertEqual(readiness("active", True, 1, True), "review_config")
        self.assertEqual(readiness("active", True, 2, 2), "probe_service")

    def test_closed_by_default(self):
        sample = {"ready": True, "last_check": 1, "samples": 5, "summary": "ok"}
        for name, field in zip(("status", "diagnostics", "history", "report"), sample):
            self.assertEqual(query("operator", name, sample), {field: sample[field]})
            with self.assertRaises(PermissionError):
                query("viewer", name, sample)
        with self.assertRaises(PermissionError):
            query("operator", "write", sample)

    def test_report_gate(self):
        row = dict(findings="ok", source="fixture", decision="approve")
        self.assertTrue(review(row)["export_allowed"])
        for decision in ("hold", "pending", "approve later", "", None):
            self.assertFalse(review(dict(row, decision=decision))["export_allowed"])
        for key in row:
            for empty in ("", " ", None):
                result = review({**row, key: empty})
                self.assertEqual(result["missing"], [key])
                self.assertFalse(result["export_allowed"])
        self.assertFalse(review({})["export_allowed"])

from datetime import datetime
from pathlib import Path
import tempfile
import unittest

from checks import query, readiness, restore_check, review, sample_snapshot


class Checks(unittest.TestCase):
    def test_correct_total_can_hide_two_wrong_rows(self):
        with tempfile.TemporaryDirectory() as work:
            snapshot = Path(work) / "copy.db"
            sample_snapshot(snapshot)
            t = datetime.fromisoformat("2026-01-10T10:00:00Z")
            self.assertEqual(restore_check(snapshot, {"A": 40, "B": 60}, t), ["A", "B"])
            self.assertEqual(restore_check(snapshot, {"A": 50, "B": 50}, t), [])
            self.assertEqual(restore_check(snapshot, {"A": 50, "D": 50}, t), ["B", "D"])
            with self.assertRaises(FileExistsError):
                sample_snapshot(snapshot)

    def test_active_is_insufficient(self):
        self.assertEqual(readiness("active", False, 2, 1), "wait_for_dependency")
        self.assertEqual(readiness("inactive", True, 2, 1), "check_startup")
        self.assertEqual(readiness("active", True, 2, 1), "review_config")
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
        row = dict(findings="ok", source="fixture", decision="hold")
        self.assertTrue(review(row)["export_allowed"])
        for empty in ("", " ", None):
            self.assertEqual(review(dict(row, source=empty))["missing"], ["source"])
        self.assertFalse(review({})["export_allowed"])

from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
import tempfile
import unittest

from checks import export_report, restore_check, restore_snapshot, sample_snapshot, verify_restored
from startup import Scenario, diagnose


class Startup(unittest.TestCase):
    def test_loopback_request_sequence(self):
        paths = ["/dependency", "/status", "/ready"]
        scenarios = [
            (Scenario(dependency=False), "wait_for_dependency", 1),
            (Scenario(process="inactive"), "check_startup", 2),
            (Scenario(version=1), "review_config", 2),
            (Scenario(version=None), "review_config", 2),
            (Scenario(ready=False), "not_ready", 3),
            (Scenario(), "ready", 3),
        ]
        for scenario, result, count in scenarios:
            with self.subTest(scenario=scenario):
                self.assertEqual(diagnose(scenario), {"result": result, "requests": paths[:count]})


class Files(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_document_release_and_no_overwrite(self):
        report = {"findings": "Überprüfung", "source": "Fixture", "decision": "hold"}
        output = self.work / "report.txt"
        for blocked in (report, dict(report, source=" ", decision="approve")):
            with self.assertRaises(PermissionError):
                export_report(blocked, output)
            self.assertFalse(output.exists())
        approved = dict(report, decision="approve")
        export_report(approved, output)
        with self.assertRaises(FileExistsError):
            export_report(dict(approved, findings="changed"), output)
        self.assertEqual(output.read_text(encoding="utf-8"),
                         "Findings: Überprüfung\nSource: Fixture\nDecision: approve\n")


class Recovery(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.snapshot = self.work / "copy.db"
        sample_snapshot(self.snapshot)
        self.cutoff = datetime.fromisoformat("2026-01-10T10:00:00Z")

    def test_restore_survives_removal_of_backup(self):
        directory = self.work / "fresh"
        database = restore_snapshot(self.snapshot, directory)
        with self.assertRaises(FileExistsError):
            restore_snapshot(self.snapshot, directory)
        self.snapshot.unlink()
        self.assertEqual(verify_restored(database, {"A": 50, "B": 50}, self.cutoff), [])
        later = datetime.fromisoformat("2026-01-10T10:00:01Z")
        self.assertEqual(verify_restored(database, {"A": 50, "B": 50}, later), ["C"])

    def test_correct_total_can_hide_two_wrong_rows(self):
        self.assertEqual(restore_check(self.snapshot, {"A": 40, "B": 60}, self.cutoff), ["A", "B"])
        self.assertEqual(restore_check(self.snapshot, {"A": 50, "D": 50}, self.cutoff), ["B", "D"])
        with self.assertRaises(FileExistsError):
            sample_snapshot(self.snapshot)

    def test_unexpected_sql_null(self):
        with closing(sqlite3.connect(self.snapshot)) as db:
            db.execute("UPDATE orders SET amount = NULL WHERE id = 'A'")
            db.commit()
        for expected in ({"B": 50}, {"A": None, "B": 50}):
            self.assertEqual(restore_check(self.snapshot, expected, self.cutoff), ["A"])

    def test_reject_broken_backup(self):
        self.snapshot.write_bytes(b"not an SQLite file")
        with self.assertRaises(sqlite3.DatabaseError):
            restore_check(self.snapshot, {}, self.cutoff)

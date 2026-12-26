"""Exercise the CLI in independent interpreters, including its abrupt exit."""
import json
import sqlite3
import subprocess
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

import recovery as run


class RestartTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name) / "synthetic run"
        self.db = self.directory / run.DATABASE
        self.manifest = self.directory / run.MANIFEST

    def command(self, mode, expected):
        result = subprocess.run(
            [sys.executable, "-B", run.__file__, mode, self.directory],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if expected == 1:
            self.assertIn("STOP |", result.stderr)
        return result

    def contents(self):
        with closing(sqlite3.connect(self.db.as_uri() + "?mode=rw", uri=True)) as db:
            return list(db.execute("SELECT * FROM results ORDER BY trial, model"))

    def test_abrupt_exit_then_two_independent_restarts(self):
        interrupted = self.command("--interrupt", 75)
        self.assertIn("checkpoint 101/160", interrupted.stdout)
        original = self.contents()
        self.assertEqual(original, list(map(run.sample, run.PLAN[:101])))
        manifest = self.manifest.read_bytes()
        self.assertEqual(json.loads(manifest), [[*r[:2], run.digest(r)] for r in original])

        first = self.command("--resume", 0)
        self.assertIn("Added 59 | unchanged 101", first.stdout)
        complete = self.contents()
        self.assertEqual(complete[:101], original)
        self.assertEqual(complete[101:], list(map(run.sample, run.PLAN[101:])))
        retry = self.command("--resume", 0)
        self.assertIn("Added 0 | unchanged 101", retry.stdout)
        self.assertEqual(self.contents(), complete)
        self.assertEqual(self.manifest.read_bytes(), manifest)

    def test_corrupted_manifest_stops_before_append(self):
        self.command("--interrupt", 75)
        before = self.contents()
        entries = json.loads(self.manifest.read_bytes())
        for damaged in (b"[", json.dumps(entries[1:]).encode(),
                        json.dumps([entries[1], *entries[1:]]).encode(),
                        json.dumps([["A", 1, "0" * 64], *entries[1:]]).encode()):
            with self.subTest(prefix=damaged[:20]):
                self.manifest.write_bytes(damaged)
                self.command("--resume", 1)
                self.assertEqual(self.contents(), before)
                self.assertEqual(self.manifest.read_bytes(), damaged)
        self.manifest.unlink()
        self.command("--resume", 1)
        self.assertFalse(self.manifest.exists())
        self.assertEqual(self.contents(), before)

    def test_changed_original_on_disk_stops_before_append(self):
        self.command("--interrupt", 75)
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute(run.FAULTS["changed"])
        before = self.contents()
        self.assertIn("changed original", self.command("--resume", 1).stderr)
        self.assertEqual(self.contents(), before)

    def test_no_overwrite_or_implicit_creation(self):
        self.directory.mkdir()
        self.db.write_bytes(b"existing data")
        self.manifest.write_bytes(b"existing notes")
        self.command("--interrupt", 1)
        self.assertEqual(self.db.read_bytes(), b"existing data")
        self.assertEqual(self.manifest.read_bytes(), b"existing notes")

    def test_missing_and_unrelated_database(self):
        self.command("--interrupt", 75)
        self.contents()  # Let SQLite finish crash recovery before replacing the file.
        self.db.unlink()
        self.command("--resume", 1)
        self.assertFalse(self.db.exists())
        with closing(sqlite3.connect(self.db)) as db:
            run.checkpoint(db)  # Same schema and data, no demo application ID.
        before = self.db.read_bytes()
        self.assertIn("does not belong", self.command("--resume", 1).stderr)
        self.assertEqual(self.db.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()

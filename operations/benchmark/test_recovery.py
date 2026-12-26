import sqlite3
import unittest

import recovery as run


class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.original = run.checkpoint(self.db)

    def contents(self):
        return list(self.db.execute("SELECT * FROM results ORDER BY model, trial"))

    def test_complete_replay_and_measurement(self):
        before = self.contents()
        self.assertEqual(len(before), 101)
        self.assertEqual(run.resume(self.db, self.original), 59)
        rows = run.inspect_rows(self.db, self.original, complete=True)
        self.assertEqual(len(rows), 160)
        self.assertTrue(set(before).issubset(rows.values()))
        self.assertEqual(run.resume(self.db, self.original), 0)
        self.assertEqual(self.contents(), sorted(rows.values()))
        self.assertEqual(list(run.summarize(rows)), [
            ("A", 10, 30, 82), ("B", 10, 30, 92),
            ("C", 10, 30, 102), ("D", 10, 30, 112),
        ])

    def assert_rejected(self, reason):
        before = self.contents()
        with self.assertRaisesRegex(run.AuditError, reason):
            run.resume(self.db, self.original)
        self.assertEqual(self.contents(), before)

    def test_missing_original_is_not_regenerated(self):
        with self.db:
            self.db.execute(run.FAULTS["missing"])
        self.assert_rejected("lost original")

    def test_changed_timing(self):
        with self.db:
            self.db.execute(run.FAULTS["changed"])
        self.assert_rejected("changed original")

    def test_unplanned_key(self):
        with self.db:
            self.db.execute(run.FAULTS["unexpected"])
        self.assert_rejected("unexpected trial")

    def test_incomplete_manifest(self):
        self.original.popitem()
        self.assert_rejected("manifest")

    def test_duplicate_key(self):
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute(run.INSERT, run.sample(("A", 1)))

    def test_non_contiguous_partial_retry(self):
        with self.db:
            self.db.execute(run.INSERT, run.sample(("D", 40)))
        self.assertEqual(run.resume(self.db, self.original), 58)
        self.assertEqual(len(self.contents()), 160)

    def test_final_audit_rolls_back_whole_batch(self):
        self.db.execute("""CREATE TRIGGER damage AFTER INSERT ON results
            WHEN NEW.trial = 40 BEGIN
            UPDATE results SET reply = 'broken' WHERE trial = 35;
            END""")
        self.assert_rejected("invalid resumed trial")


if __name__ == "__main__":
    unittest.main()

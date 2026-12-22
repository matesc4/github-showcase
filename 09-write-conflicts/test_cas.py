from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest

from cas import create_demo, read, run, save


class TestVersions(unittest.TestCase):
    def test_orders(self):
        self.assertEqual(run("A"), ((2, "Luna"), {"B": "Nova"}))
        self.assertEqual(run("B"), ((2, "Nova"), {"A": "Luna"}))

    def test_parallel_attempts(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "demo.sqlite"
            create_demo(path)
            barrier = Barrier(2, timeout=10)

            def attempt(title):
                with closing(sqlite3.connect(path, timeout=10)) as db:
                    version, _ = read(db)
                    barrier.wait()
                    return save(db, version, title)

            titles = ["Luna", "Nova"]
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(attempt, titles))
            self.assertEqual(results.count(True), 1)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(read(db), (2, titles[results.index(True)]))
                self.assertFalse(save(db, 1, "Stale"))
                self.assertTrue(save(db, 2, "Luna + Nova"))
                self.assertEqual(read(db), (3, "Luna + Nova"))


if __name__ == "__main__":
    unittest.main()

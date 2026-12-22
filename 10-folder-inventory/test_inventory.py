import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from inventory import is_link, walk


class InventoryTests(unittest.TestCase):
    def test_limit_within_one_folder(self):
        with TemporaryDirectory() as temp:
            for index in range(5):
                (Path(temp) / str(index)).write_bytes(b"demo")
            short = walk(temp, 2)
            self.assertEqual((short.visits, short.files, short.size), (2, 2, 8))
            self.assertTrue(short.limited)
            self.assertFalse(short.complete)
            self.assertTrue(walk(temp, 5).complete)

    def test_permission_error_and_continued_count(self):
        scan = os.scandir
        with TemporaryDirectory() as temp:
            base = Path(temp)
            (base / "Sub").mkdir()
            (base / "A.txt").write_bytes(b"one")

            def access(path):
                if Path(path).name == "Sub":
                    raise PermissionError()
                return scan(path)

            with patch("inventory.os.scandir", side_effect=access):
                result = walk(base)
            self.assertFalse(result.complete)
            self.assertEqual(result.files, 1)
            self.assertEqual(result.errors, ["PermissionError"])

    def test_mock_reparse_point_and_symbolic_link(self):
        flags = stat.FILE_ATTRIBUTE_REPARSE_POINT
        self.assertTrue(is_link(SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=flags)))
        self.assertTrue(is_link(SimpleNamespace(st_mode=stat.S_IFLNK)))
        self.assertFalse(is_link(SimpleNamespace(st_mode=stat.S_IFDIR)))

    def test_empty_tree_and_limits(self):
        with TemporaryDirectory() as temp:
            self.assertTrue(walk(temp, 0).complete)
            self.assertFalse(walk(Path(temp) / "missing").complete)
            for invalid in (-1, 501, 2.5, True):
                with self.assertRaises(ValueError):
                    walk(temp, invalid)


if __name__ == "__main__":
    unittest.main()

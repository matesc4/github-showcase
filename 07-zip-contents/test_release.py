from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from release import build, verify


class ReleaseTests(unittest.TestCase):
    def test_release_and_valid_archives_with_wrong_contents(self):
        with TemporaryDirectory() as folder:
            original = Path(folder) / "release.zip"
            build(original)
            self.assertEqual(len(verify(original)), 4)
            with ZipFile(original) as archive:
                files = [(name, archive.read(name)) for name in archive.namelist()]
            for case, entries in {
                "missing": files[:-1],
                "extra": files + [("tmp.txt", b"sample")],
                "duplicate": files + [files[0]],
                "changed": [(files[0][0], b"changed")] + files[1:],
            }.items():
                with self.subTest(case=case):
                    path = Path(folder) / (case + ".zip")
                    with ZipFile(path, "x") as archive:
                        for index, (name, data) in enumerate(entries):
                            if case == "duplicate" and index == len(files):
                                with self.assertWarns(UserWarning):
                                    archive.writestr(name, data)
                            else:
                                archive.writestr(name, data)
                    with ZipFile(path) as archive:
                        self.assertIsNone(archive.testzip())
                    with self.assertRaises(ValueError):
                        verify(path)

"""Run the isolated, synthetic examples with the Python standard library."""
from pathlib import Path
import subprocess
import sys
import unittest


class Operations(unittest.TestCase):
    def test_examples(self):
        for case in ("benchmark", "controls", "dns", "monitoring"):
            with self.subTest(case=case):
                subprocess.run([sys.executable, "-B", "-m", "unittest", "-v"],
                               cwd=Path(__file__).resolve().parents[1] / "operations" / case,
                               check=True, timeout=30)

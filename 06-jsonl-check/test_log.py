import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

from check_log import scan


class LogTests(unittest.TestCase):
    def test_positions_and_recovery(self):
        data = ('{"a":1}\r\n{"é":?}\n{"a":{"n":1,"\\u006e":2}}\n'
                '[{"k":1},{"k":2}]\n{"x":"\u2028"}\n\ntrue').encode()
        self.assertEqual(list(scan(io.BytesIO(data), 100)), [
            dict(line=2, byte=7, error="syntax"),
            dict(line=3, byte=13, error="duplicate"),
            dict(line=6, byte=1, error="syntax"),
            dict(lines=7, valid=4, invalid=3),
        ])

    def test_bound_and_discard(self):
        data = b'1234\r\n' + b"x"*100000 + b'\n"\xff"\ntrue\n'
        self.assertEqual(list(scan(io.BytesIO(data), 4)), [
            dict(line=2, byte=5, error="long"), dict(line=3, byte=2, error="utf8"),
            dict(lines=4, valid=2, invalid=2),
        ])
        self.assertEqual(list(scan(io.BytesIO(b""), 4)), [dict(lines=0, valid=0, invalid=0)])

    def test_numeric_extensions_and_escaped_strings(self):
        data = b'NaN\n[Infinity]\n-Infinity\n"NaN"\n{"a\\"b":1,"a\\"b":2}\n'
        rows = list(scan(io.BytesIO(data), 64))
        self.assertEqual([r["error"] for r in rows[:-1]], ["syntax"]*3+["duplicate"])
        self.assertEqual(rows[-1], dict(lines=5, valid=1, invalid=4))

    def test_over_nested_line_does_not_hide_next_record(self):
        data = b"["*5000 + b"]"*5000 + b"\ntrue"
        rows = list(scan(io.BytesIO(data), 20000))
        self.assertEqual(rows[0], dict(line=1, byte=129, error="depth"))
        self.assertEqual(rows[-1], dict(lines=2, valid=1, invalid=1))

    def test_depth_limit_ignores_quoted_brackets(self):
        value = "[" * 128 + json.dumps('"[' * 500) + "]" * 128
        rows = list(scan(io.BytesIO(value.encode()), 5000))
        self.assertEqual(rows, [dict(lines=1, valid=1, invalid=0)])

    def test_cli_and_stream(self):
        def run(*args, data=b""):
            return subprocess.run([sys.executable, "-B", "check_log.py", *args],
                                  cwd=Path(__file__).parent, input=data, capture_output=True, timeout=5)

        self.assertEqual(run(data=b"true\n").returncode, 0)
        self.assertEqual(run("--max-bytes", "0").returncode, 2)
        result = run("sample.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout.splitlines()[-1]), dict(lines=5, valid=3, invalid=2))
        self.assertNotIn(b"service", result.stdout)

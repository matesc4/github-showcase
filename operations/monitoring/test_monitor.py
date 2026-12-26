import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import monitor


class MonitoringTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def test_cycle(self):
        self.assertEqual(monitor.read_cycle(monitor.FIXTURE), [200, 503, None, 200, 200])

    def test_invalid_fixtures(self):
        path = self.directory / "bad.jsonl"
        for body in ("", "{}", "{", '{"minute":1,"http_status":200}',
                     '{"minute":0,"http_status":500}', '{"minute":0,"http_status":200.0}'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                path.write_text(body, encoding="utf-8")
                monitor.read_cycle(path)

    def test_metric_contract(self):
        for status, ready in [(200, "1"), (503, "0"), (None, None)]:
            with self.subTest(status=status):
                body = monitor.render(status, 123)
                self.assertTrue(body.endswith("\n"))
                samples = dict(row.split() for row in body.splitlines() if not row.startswith("#"))
                expected = {"lab_gateway_export_timestamp_seconds": "123",
                            "lab_gateway_observed": "0" if status is None else "1"}
                if ready is not None:
                    expected["lab_gateway_ready"] = ready
                self.assertEqual(samples, expected)
                for name in samples:
                    self.assertIn(f"# TYPE {name} gauge\n", body)

    def test_timer_replaces_previous_snapshot(self):
        target = self.directory / "lab_gateway.prom"
        with patch("sys.argv", ["monitor.py", "--output-dir", str(self.directory)]):
            for now, status in [(300, 200), (360, 503), (420, None), (480, 200)]:
                with patch("monitor.time.time", return_value=now):
                    monitor.main()
                self.assertEqual(target.read_bytes(), monitor.render(status, now).encode("ascii"))

    def test_replace_failure_preserves_previous_snapshot(self):
        monitor.publish(self.directory, "previous\n")
        with patch.object(Path, "replace", side_effect=OSError), self.assertRaises(OSError):
            monitor.publish(self.directory, "new\n")
        target = self.directory / "lab_gateway.prom"
        self.assertEqual(list(self.directory.iterdir()), [target])
        self.assertEqual(target.read_bytes(), b"previous\n")

    def test_dashboard_queries(self):
        dashboard = json.loads(Path("grafana.json").read_text(encoding="utf-8"))
        ready, observed, age = [panel["targets"][0]["expr"] for panel in dashboard["panels"]]
        self.assertIn("lab_gateway_ready", ready)
        self.assertIn("lab_gateway_observed == 1", ready)
        self.assertIn("lab_gateway_observed", observed)
        self.assertEqual(age, "(time() - lab_gateway_export_timestamp_seconds)")
        for query in (ready, observed):
            self.assertIn(age + " <= 90", query)
            self.assertIn(age + " >= 0", query)

    def test_dashboard_translations_keep_the_same_behavior(self):
        english, german = [json.loads(Path(name).read_text(encoding="utf-8"))
                           for name in ("grafana.json", "grafana.de.json")]
        self.assertNotEqual(english.pop("uid"), german.pop("uid"))
        self.assertNotEqual(english.pop("title"), german.pop("title"))
        for original, translated in zip(english["panels"], german["panels"]):
            for key in ("title", "description"):
                self.assertTrue(translated[key].strip())
                self.assertNotEqual(original.pop(key), translated.pop(key))
        self.assertEqual(english, german)

    def test_empty_grafana_frame_is_a_gap_not_zero(self):
        import integration
        response = {"results": {k: {"frames": [{"data": {"values": v}}]}
                                for k, v in zip("ABC", [[], [[1000], [0]], [[1000], [1]]])}}
        with patch("integration.api", return_value=response):
            values = integration.panel_values("example", {}, [{}, {}, {}], 1)
        self.assertEqual(values, [None, 0, 1])

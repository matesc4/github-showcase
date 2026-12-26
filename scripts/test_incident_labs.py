"""Run offline suites separately and compare the public view with saved observations."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1] / "11-incident-triage"
VM = ROOT / "argocd-lab" / "k3s-vm"
EVIDENCE = ROOT / "failover-lab" / "evidence"


class IncidentLabs(unittest.TestCase):
    def python(self, *args):
        result = subprocess.run(
            [sys.executable, "-B", *args], cwd=ROOT, timeout=90,
            stdin=subprocess.DEVNULL, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stderr

    def test_offline_suites(self):
        for folder, minimum in (("argocd-lab", 28), ("argocd-lab/k3s-vm", 6), ("failover-lab", 10)):
            with self.subTest(folder=folder):
                output = self.python("-m", "unittest", "discover", "-s", folder)
                count = re.search(r"Ran ([0-9]+) tests in ", output)
                self.assertIsNotNone(count, output)
                self.assertGreaterEqual(int(count[1]), minimum)
                self.assertNotIn("skipped=", output)

    def test_cluster_receipt_and_timeline(self):
        self.python(str(VM / "verify_cluster.py"))
        receipt = json.loads((VM / "receipt.json").read_bytes())
        events = receipt["observation"]["events"]
        portfolio = (ROOT.parent / "index.html").read_text("utf-8")
        self.assertIn(events[1]["revision"][:10], portfolio)
        labels = {"blue": "cfg-a", "green": "cfg-b", "violet": "Patch"}
        self.assertEqual(re.findall(r"\['(G\d)','([^']+)','([^']+)'", portfolio),
                         [(stage, labels[desired], labels[event["value"]])
                          for stage, desired, event in zip(
                              ("G1", "G2", "G2", "G2", "G3"),
                              ("blue", "green", "green", "green", "blue"), events, strict=True)])
        html = (ROOT / "labs/index.html").read_text("utf-8")
        self.assertIn(f'<code>{receipt["run_id"]}</code>', html)
        self.assertEqual(re.findall(r"<code>([a-z]+)</code><small>RV ([0-9]+)</small>", html),
                         [(e["value"], e["rv"]) for e in events])
        for event in (events[0], events[1], events[-1]):
            self.assertIn(f'<b>{event["stage"]} · {event["value"]}</b>'
                          f'<code>{event["revision"][:12]}</code>', html)

    def test_failover_view(self):
        html = (ROOT / "labs/index.html").read_text("utf-8")
        runs, _ = json.JSONDecoder().raw_decode(html.split("const runs=", 1)[1])
        self.assertEqual(len(runs), 10)
        measurements = (ROOT.parent / "Messung.html").read_text("utf-8")
        points = re.findall(r'--x:([\d.]+)%"></td><td class="value"><span lang="de">([\d,]+)'
                            r'</span><span lang="en">([\d.]+)</span>', measurements)
        self.assertEqual(len(points), len(runs))
        for (x, de, en), run in zip(points, runs, strict=True):
            self.assertAlmostEqual(float(x), (run["first"] - 96) * 25)
            self.assertEqual(en, f'{run["first"]:.1f}')
            self.assertEqual(de, en.replace(".", ","))
        for offset, system, label in ((0, "windows", "Windows"), (5, "linux", "Ubuntu · WSL")):
            data = json.loads((EVIDENCE / f"failover-{system}.json").read_bytes())
            self.assertEqual(data["system"], system)
            self.assertEqual(len(data["runs"]), 5)
            for index, record in enumerate(data["runs"]):
                with self.subTest(system=system, run=index + 1):
                    self.check_run(record, runs[offset + index], f"{label} / {index + 1}")

    def check_run(self, record, view, label):
        self.assertTrue(record["passed"] and record["cleanup"]["all_started_processes_exited"])
        rows, events, metrics = record["samples"], record["events"], record["metrics"]
        self.assertEqual([r["seq"] for r in rows], list(range(32)))
        self.assertTrue(all(0 <= r["start_ns"] <= r["end_ns"] for r in rows))
        self.assertTrue(all(a["end_ns"] <= b["start_ns"] for a, b in zip(rows, rows[1:])))
        self.assertEqual((metrics["failed_samples"], metrics["probe_interval_ms"]), (1, 50))
        self.assertEqual([(r["status"], r["backend"]) for r in rows],
                         [("ok", "primary")] * 6 + [("upstream_error", None)] + [("ok", "standby")] * 25)
        exit_ns = events["primary_exit_confirmed_ns"]
        self.assertLessEqual(rows[5]["end_ns"], events["injection_ns"])
        self.assertLessEqual(events["injection_ns"], exit_ns)
        self.assertLessEqual(exit_ns, rows[6]["start_ns"])

        def ms(timestamp):
            return round((timestamp - exit_ns) / 1e6, 3)

        samples = [[code, ms(row["start_ns"]), ms(row["end_ns"])]
                   for code, row in zip("A" * 6 + "!" + "B" * 25, rows, strict=True)]
        gap = max(b["start_ns"] - a["start_ns"] for a, b in zip(rows, rows[1:]))
        self.assertEqual(view, dict(tag=label, samples=samples, inj=ms(events["injection_ns"]),
                                    first=ms(rows[7]["end_ns"]), third=ms(rows[9]["end_ns"]),
                                    gap=round(gap / 1e6, 3)))
        self.assertEqual(view["first"], metrics["first_standby_after_confirmed_exit_ms"])
        self.assertEqual(view["third"], metrics["three_standby_after_confirmed_exit_ms"])
        self.assertEqual(view["gap"], metrics["max_start_gap_ms"])

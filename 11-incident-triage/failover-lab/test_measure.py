import unittest

from measure import ATTEMPTS, BASELINE, PERIOD_NS, assess


def fixture():
    rows = []
    for seq in range(ATTEMPTS):
        primary = seq < BASELINE
        rows.append(dict(seq=seq, start_ns=seq * PERIOD_NS, end_ns=seq * PERIOD_NS + 1_000_000,
                         status="ok", backend="primary" if primary else "standby"))
    injection = rows[BASELINE - 1]["end_ns"] + 1_000_000
    return rows, injection, injection + 1_000_000


class ObservationTests(unittest.TestCase):
    def test_zero_client_failures(self):
        self.assertEqual(assess(*fixture())["failed_samples"], 0)

    def test_one_visible_failure_and_confirmation_latency(self):
        rows, injection, exit_time = fixture()
        rows[BASELINE].update(status="upstream_error", backend=None)
        metrics = assess(rows, injection, exit_time)
        self.assertEqual(metrics["failed_samples"], 1)
        self.assertEqual(metrics["first_standby_after_confirmed_exit_ms"], 98.0)
        self.assertEqual(metrics["three_standby_after_confirmed_exit_ms"], 198.0)

    def test_inflight_primary_not_counted_as_recovery(self):
        rows, injection, _ = fixture()
        exit_time = rows[BASELINE]["start_ns"] + 100
        rows[BASELINE]["backend"] = "primary"
        metrics = assess(rows, injection, exit_time)
        self.assertGreater(metrics["first_standby_after_confirmed_exit_ms"], 50)

    def test_primary_on_request_started_after_exit_is_invalid(self):
        rows, injection, exit_time = fixture()
        rows[BASELINE]["backend"] = "primary"
        with self.assertRaisesRegex(ValueError, "primary_after_exit"):
            assess(rows, injection, exit_time)

    def test_foreign_payload_is_invalid(self):
        rows, injection, exit_time = fixture()
        rows[-1]["backend"] = "other"
        with self.assertRaisesRegex(ValueError, "invalid_backend"):
            assess(rows, injection, exit_time)

    def test_no_stable_run(self):
        rows, injection, exit_time = fixture()
        for row in rows[BASELINE::2]:
            row.update(status="timeout", backend=None)
        with self.assertRaisesRegex(ValueError, "missing_stable_standby"):
            assess(rows, injection, exit_time)

    def test_coverage_gap(self):
        rows, injection, exit_time = fixture()
        for row in rows[BASELINE:]:
            row["start_ns"] += 300_000_000
            row["end_ns"] += 300_000_000
        with self.assertRaisesRegex(ValueError, "insufficient_probe_coverage"):
            assess(rows, injection, exit_time)

    def test_clocks_out_of_order(self):
        rows, injection, exit_time = fixture()
        rows[3]["end_ns"] = rows[3]["start_ns"] - 1
        with self.assertRaisesRegex(ValueError, "invalid_sample_order"):
            assess(rows, injection, exit_time)

    def test_truncated_probe(self):
        rows, injection, exit_time = fixture()
        with self.assertRaisesRegex(ValueError, "incomplete_sample_count"):
            assess(rows[:-1], injection, exit_time)

    def test_unstable_preflight(self):
        rows, injection, exit_time = fixture()
        rows[2].update(status="upstream_error", backend=None)
        with self.assertRaisesRegex(ValueError, "unstable_baseline"):
            assess(rows, injection, exit_time)

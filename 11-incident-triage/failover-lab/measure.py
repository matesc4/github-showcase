"""Accept only a complete, time-ordered observation of this process experiment."""

PERIOD_NS = 50_000_000
ATTEMPTS = 32
BASELINE = 6
SERIES = 3
MAX_GAP_NS = 5 * PERIOD_NS
PROBE_TIMEOUT_MS = 200
ROUTER_TIMEOUT_MS = 100


def assess(samples, injection_ns, exit_ns):
    if len(samples) != ATTEMPTS:
        raise ValueError("incomplete_sample_count")
    if not 0 <= injection_ns <= exit_ns:
        raise ValueError("invalid_event_order")
    previous_start = None
    previous_end = 0
    largest_gap = 0
    for index, row in enumerate(samples):
        start, end = row["start_ns"], row["end_ns"]
        if row["seq"] != index or start < previous_end or end < start:
            raise ValueError("invalid_sample_order")
        if previous_start is not None:
            gap = start - previous_start
            if gap <= 0 or gap > MAX_GAP_NS:
                raise ValueError("insufficient_probe_coverage")
            largest_gap = max(largest_gap, gap)
        previous_start, previous_end = start, end
        if row["status"] == "ok":
            if row["backend"] not in ("primary", "standby"):
                raise ValueError("invalid_backend")
        elif row["status"] not in ("upstream_error", "timeout") or row["backend"] is not None:
            raise ValueError("invalid_response")
        if start >= exit_ns and row["backend"] == "primary":
            raise ValueError("primary_after_exit")
        if end < injection_ns and row["backend"] != "primary":
            raise ValueError("unstable_baseline")
    baseline = samples[:BASELINE]
    if any(row["backend"] != "primary" or row["end_ns"] > injection_ns for row in baseline):
        raise ValueError("missing_primary_baseline")
    after_exit = [row for row in samples if row["start_ns"] >= exit_ns]
    if not after_exit or after_exit[0]["start_ns"] - exit_ns > MAX_GAP_NS:
        raise ValueError("missing_post_exit_coverage")
    first = None
    stable = None
    streak = 0
    for row in after_exit:
        if row["backend"] == "standby":
            streak += 1
            if first is None:
                first = row["end_ns"]
            if streak == SERIES and stable is None:
                stable = row["end_ns"]
        else:
            streak = 0
    if stable is None or streak < SERIES:
        raise ValueError("missing_stable_standby")
    return {
        "total_samples": len(samples),
        "failed_samples": sum(row["status"] != "ok" for row in samples),
        "timeout_samples": sum(row["status"] == "timeout" for row in samples),
        "probe_interval_ms": PERIOD_NS // 1_000_000,
        "probe_timeout_ms": PROBE_TIMEOUT_MS,
        "router_timeout_ms": ROUTER_TIMEOUT_MS,
        "max_start_gap_ms": round(largest_gap / 1e6, 3),
        "first_standby_after_confirmed_exit_ms": round((first - exit_ns) / 1e6, 3),
        "three_standby_after_confirmed_exit_ms": round((stable - exit_ns) / 1e6, 3),
    }

"""Replay a synthetic minute of gateway monitoring. No network or host probes."""

import argparse
import json
from pathlib import Path
import tempfile
import time

FIXTURE = Path(__file__).with_name("cycle.jsonl")


def read_cycle(path):
    statuses = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if (not isinstance(row, dict) or set(row) != {"minute", "http_status"}
                or type(row["minute"]) is not int or row["minute"] != len(statuses)):
            raise ValueError("Expected consecutive minutes starting at zero")
        status = row["http_status"]
        if status is not None and (type(status) is not int or status not in (200, 503)):
            raise ValueError("Expected 200, 503 or null")
        statuses.append(status)
    if not statuses:
        raise ValueError("Empty cycle")
    return statuses


def render(status, now):
    gauges = [
        ("export_timestamp_seconds", "Unix time of this synthetic export.", now),
        ("observed", "Whether this minute contains a simulated response.", int(status is not None)),
    ]
    if status is not None:
        gauges.append(("ready", "Whether the simulated response was HTTP 200.", int(status == 200)))
    lines = []
    for suffix, help_text, value in gauges:
        name = "lab_gateway_" + suffix
        lines.extend([f"# HELP {name} {help_text}", f"# TYPE {name} gauge", f"{name} {value}"])
    return "\n".join(lines) + "\n"


def publish(directory, body):
    # The collector only sees the complete snapshot after replacement.
    directory.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=directory, delete=False)
    temp = Path(handle.name)
    try:
        with handle:
            handle.write(body.encode("ascii"))
        temp.replace(directory / "lab_gateway.prom")
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minute", type=int, help="override cycle position for offline replay")
    parser.add_argument("--output-dir", type=Path, help="write a collector snapshot instead of stdout")
    args = parser.parse_args()
    cycle = read_cycle(FIXTURE)
    now = int(time.time())
    minute = now // 60 % len(cycle) if args.minute is None else args.minute
    if not 0 <= minute < len(cycle):
        parser.error(f"minute must be between 0 and {len(cycle) - 1}")
    body = render(cycle[minute], now)
    if args.output_dir is None:
        print(body, end="")
    else:
        publish(args.output_dir, body)


if __name__ == "__main__":
    main()

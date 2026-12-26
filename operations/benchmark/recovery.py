"""Offline recovery drill. All responses and timings are synthetic."""
import argparse
import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from statistics import median

MODELS = "ABCD"
PLAN = tuple((model, number) for number in range(1, 41) for model in MODELS)
STOP = 101
INSERT = "INSERT INTO results VALUES (?, ?, ?, ?, ?)"


class AuditError(ValueError):
    """The stored data do not support continuing this run."""


def sample(key):
    model, number = key
    warm = number <= 10
    delay = 80 + 10 * MODELS.index(model) + number % 5 + 300 * warm
    return model, number, "warmup" if warm else "measure", f"reply-{model}-{number}", delay


def digest(row):
    data = json.dumps(row, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(data.encode("ascii")).hexdigest()


def checkpoint(db):
    """Commit a partial run and return its independent in-memory manifest."""
    db.execute("""CREATE TABLE results (
        model TEXT NOT NULL, trial INTEGER NOT NULL, phase TEXT NOT NULL,
        reply TEXT NOT NULL, elapsed_ms INTEGER NOT NULL,
        PRIMARY KEY (model, trial)
    )""")
    with db:
        db.executemany(INSERT, map(sample, PLAN[:STOP]))
    return {row[:2]: digest(row) for row in db.execute("SELECT * FROM results")}


def inspect_rows(db, original, *, complete=False):
    if set(original) != set(PLAN[:STOP]):
        raise AuditError("incomplete or unexpected checkpoint manifest")
    rows = {row[:2]: row for row in db.execute("SELECT * FROM results")}
    for key, expected in original.items():
        if key not in rows:
            raise AuditError(f"lost original {key}")
        if digest(rows[key]) != expected:
            raise AuditError(f"changed original {key}")
    if rows.keys() - set(PLAN):
        raise AuditError("unexpected trial outside the run plan")
    # Only the deterministic demo can regenerate a reference for later rows.
    for key in rows.keys() - original.keys():
        if rows[key] != sample(key):
            raise AuditError(f"invalid resumed trial {key}")
    if complete and len(rows) != len(PLAN):
        raise AuditError("run incomplete")
    return rows


def resume(db, original):
    """Validate and append in one transaction. Repeating this operation is safe."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        stored = inspect_rows(db, original)
        pending = [key for key in PLAN if key not in stored]
        db.executemany(INSERT, map(sample, pending))
        inspect_rows(db, original, complete=True)
    return len(pending)


def summarize(rows):
    for model in MODELS:
        group = [r for r in rows.values() if r[0] == model]
        measured = [r[4] for r in group if r[2] == "measure"]
        yield model, len(group) - len(measured), len(measured), median(measured)


FAULTS = {
    "changed": "UPDATE results SET elapsed_ms = 1 WHERE model = 'A' AND trial = 1",
    "missing": "DELETE FROM results WHERE model = 'A' AND trial = 1",
    "unexpected": "INSERT INTO results VALUES ('X', 1, 'warmup', 'extra', 1)",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fault", choices=FAULTS, help="damage the synthetic checkpoint")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as db:
        original = checkpoint(db)
        print(f"Synthetic run | checkpoint {len(original)}/{len(PLAN)}", flush=True)
        if args.fault:
            with db:
                db.execute(FAULTS[args.fault])
        try:
            added = resume(db, original)
            repeated = resume(db, original)
            rows = inspect_rows(db, original, complete=True)
        except (AuditError, sqlite3.Error) as exc:
            print(f"STOP | {exc}", file=sys.stderr)
            return 1
        print(f"Added {added} | retry added {repeated} | unchanged {len(original)}")
        print(f"Verified {len(rows)}/{len(PLAN)} | synthetic latency excludes warm-ups")
        print("Model   Warm-ups   Measured   Median (ms)")
        for model, warm, measured, latency in summarize(rows):
            print(f"{model:<5} {warm:>10} {measured:>10} {latency:>13.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Offline recovery drill. All responses and timings are synthetic."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from statistics import median

MODELS = "ABCD"
PLAN = tuple((model, number) for number in range(1, 41) for model in MODELS)
STOP = 101
INSERT = "INSERT INTO results VALUES (?, ?, ?, ?, ?)"
DATABASE = "results.sqlite3"
MANIFEST = "checkpoint.json"
APP_ID = 0x52454331  # REC1, identifies this demo's SQLite format.
INTERRUPTED = 75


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


def save_manifest(path, original):
    entries = [[*key, original[key]] for key in PLAN[:STOP]]
    with path.open("x", encoding="ascii") as output:
        json.dump(entries, output, indent=2)
        output.write("\n")
        output.flush()
        os.fsync(output.fileno())


def load_manifest(path):
    """Expect one entry per original trial in plan order, including its digest."""
    try:
        entries = json.loads(path.read_text(encoding="ascii"))
    except (ValueError, RecursionError) as exc:
        raise AuditError("unreadable checkpoint manifest") from exc
    if not isinstance(entries, list) or len(entries) != STOP:
        raise AuditError("incomplete or unexpected checkpoint manifest")
    original = {}
    for key, entry in zip(PLAN[:STOP], entries):
        if (not isinstance(entry, list) or len(entry) != 3
                or type(entry[1]) is not int or tuple(entry[:2]) != key
                or not isinstance(entry[2], str) or not re.fullmatch("[0-9a-f]{64}", entry[2])):
            raise AuditError(f"invalid checkpoint manifest entry for {key}")
        original[key] = entry[2]
    return original


def open_database(path):
    # SQLite's default mode would silently create a missing database.
    if path.is_symlink() or not path.is_file():
        raise AuditError("expected a regular SQLite file")
    return sqlite3.connect(path.absolute().as_uri() + "?mode=rw", uri=True)


def interrupt_run(directory):
    """Only invoked by --interrupt. Deliberately skip connection cleanup."""
    directory.mkdir(mode=0o700)
    path = directory / DATABASE
    path.touch(exist_ok=False)
    with closing(open_database(path)) as db:
        db.execute(f"PRAGMA application_id = {APP_ID}")
        original = checkpoint(db)
        save_manifest(directory / MANIFEST, original)
        db.execute("BEGIN IMMEDIATE")
        db.execute(INSERT, sample(PLAN[STOP]))
        print(f"Interrupted | checkpoint {len(original)}/{len(PLAN)} | "
              f"response {STOP + 1} uncommitted", flush=True)
        os._exit(INTERRUPTED)


def resume_run(directory):
    original = load_manifest(directory / MANIFEST)
    with closing(open_database(directory / DATABASE)) as db:
        if db.execute("PRAGMA application_id").fetchone()[0] != APP_ID:
            raise AuditError("database does not belong to this demo")
        added = resume(db, original)
        rows = inspect_rows(db, original, complete=True)
        print(f"Added {added} | unchanged {len(original)}")
        print_report(rows)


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


def print_report(rows):
    print(f"Verified {len(rows)}/{len(PLAN)} | synthetic latency excludes warm-ups")
    print("Model   Warm-ups   Measured   Median (ms)")
    for model, warm, measured, latency in summarize(rows):
        print(f"{model:<5} {warm:>10} {measured:>10} {latency:>13.1f}")


def in_memory(fault):
    with closing(sqlite3.connect(":memory:")) as db:
        original = checkpoint(db)
        print(f"Synthetic run | checkpoint {len(original)}/{len(PLAN)}", flush=True)
        if fault:
            with db:
                db.execute(FAULTS[fault])
        added = resume(db, original)
        repeated = resume(db, original)
        rows = inspect_rows(db, original, complete=True)
        print(f"Added {added} | retry added {repeated} | unchanged {len(original)}")
        print_report(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fault", choices=FAULTS, help="damage the in-memory checkpoint")
    mode.add_argument("--interrupt", type=Path, metavar="NEW_DIR",
                      help="save a checkpoint and exit abruptly with code 75")
    mode.add_argument("--resume", type=Path, metavar="DIR",
                      help="audit and finish an interrupted run on disk")
    args = parser.parse_args()
    try:
        if args.interrupt:
            interrupt_run(args.interrupt)
        elif args.resume:
            resume_run(args.resume)
        else:
            in_memory(args.fault)
    except (AuditError, sqlite3.Error, OSError) as exc:
        print(f"STOP | {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

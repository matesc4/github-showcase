"""Run the recovery, startup and export exercises with Python 3.11+."""
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import tempfile

from decisions import compare_inventory, query, readiness, review
from startup import Scenario, diagnose


def inventory(connection, cutoff):
    """Compare UTC-aware instants, including the boundary."""
    rows = connection.execute("SELECT id, created, amount FROM orders")
    return {key: amount for key, when, amount in rows
            if datetime.fromisoformat(when) <= cutoff}


def _read_only(path):
    return sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True)


def _backup_to_new_file(source, path):
    with path.open("xb"):
        pass
    with closing(sqlite3.connect(path)) as destination:
        source.backup(destination)


def sample_snapshot(path):
    with closing(sqlite3.connect(":memory:")) as source:
        source.execute("CREATE TABLE orders(id TEXT PRIMARY KEY, created TEXT, amount INTEGER)")
        source.executemany("INSERT INTO orders VALUES(?,?,?)", [
            ("A", "2026-01-10T09:00:00Z", 50),
            ("B", "2026-01-10T11:00:00+01:00", 50),
            ("C", "2026-01-10T10:00:01Z", 30)])
        source.commit()
        _backup_to_new_file(source, path)


def restore_snapshot(snapshot, directory):
    """Restore from a read-only backup into a new directory. Close both handles."""
    with closing(_read_only(snapshot)) as source:
        directory.mkdir()
        restored = directory / "orders.sqlite"
        _backup_to_new_file(source, restored)
    return restored


def verify_restored(path, expected, cutoff):
    with closing(_read_only(path)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("integrity check failed")
        actual = inventory(db, cutoff)
    return compare_inventory(expected, actual)


def restore_check(path, expected, cutoff):
    with tempfile.TemporaryDirectory() as work:
        restored = restore_snapshot(path, Path(work) / "restored")
        return verify_restored(restored, expected, cutoff)


def export_report(sections, destination):
    """Write a new plain-text report only after an explicit release."""
    fields = dict(sections)
    if not review(fields)["export_allowed"]:
        raise PermissionError("report incomplete or not approved")
    report = "\n".join(f"{key.title()}: {fields[key]}" for key in ("findings", "source", "decision"))
    with destination.open("x", encoding="utf-8") as output:
        output.write(report + "\n")
    return destination


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        snapshot = Path(work) / "snapshot.sqlite"
        sample_snapshot(snapshot)
        cutoff = datetime.fromisoformat("2026-01-10T10:00:00Z")
        mismatch = restore_check(snapshot, {"A": 40, "B": 60}, cutoff)
        report = {"findings": f"Mismatched orders: {', '.join(mismatch)}",
                  "source": "Recovery drill", "decision": "hold"}
        destination = Path(work) / "report.txt"
        try:
            export_report(report, destination)
        except PermissionError:
            print("Hold blocked export:", not destination.exists())
        export_report(dict(report, decision="approve"), destination)
        print(destination.read_text(encoding="utf-8"))
        print(json.dumps({
            "restore_mismatch": mismatch,
            "startup": diagnose(Scenario(version=1)),
            "startup_after_update": diagnose(Scenario()),
            "read_only": query("operator", "status", {"ready": True, "other": 17}),
        }, indent=2))

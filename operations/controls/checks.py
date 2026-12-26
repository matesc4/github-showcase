"""Small offline checks inspired by a private Linux/WSL setup. Python 3.11+."""
from datetime import datetime
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile


def inventory(connection, cutoff):
    """Use UTC-aware timestamps and compare individual records, including the boundary."""
    rows = connection.execute("SELECT id, created, amount FROM orders")
    return {key: amount for key, when, amount in rows
            if datetime.fromisoformat(when) <= cutoff}


def restore_check(path, expected, cutoff):
    with closing(sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("integrity check failed")
        actual = inventory(db, cutoff)
    return sorted(k for k in set(expected) | set(actual) if expected.get(k) != actual.get(k))


def sample_snapshot(path):
    with path.open("xb"):
        pass
    source = sqlite3.connect(":memory:")
    source.execute("CREATE TABLE orders(id TEXT PRIMARY KEY, created TEXT, amount INTEGER)")
    source.executemany("INSERT INTO orders VALUES(?,?,?)", [
        ("A", "2026-01-10T09:00:00Z", 50), ("B", "2026-01-10T11:00:00+01:00", 50),
        ("C", "2026-01-10T10:00:01Z", 30)])
    source.commit()
    dest = sqlite3.connect(path)
    try:
        source.backup(dest)
    finally:
        dest.close()
        source.close()


def readiness(service, dependency, expected_version, observed_version):
    if not dependency:
        return "wait_for_dependency"
    if service != "active":
        return "check_startup"
    return "probe_service" if observed_version == expected_version else "review_config"


def query(profile, tool, snapshot):
    """An offline allow-list model. The caller provides a pre-authenticated role."""
    fields = {"status": "ready", "diagnostics": "last_check", "history": "samples",
              "report": "summary"}
    if profile != "operator" or tool not in fields:
        raise PermissionError("not allowed")
    return {fields[tool]: snapshot[fields[tool]]}


def review(sections, required=("findings", "source", "decision")):
    missing = [k for k in required if not isinstance(sections.get(k), str) or not sections[k].strip()]
    return {"export_allowed": not missing, "missing": missing}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        copy = Path(work) / "snapshot.sqlite"
        sample_snapshot(copy)
        print(json.dumps({
            "restore_mismatch": restore_check(copy, {"A": 40, "B": 60},
                                              datetime.fromisoformat("2026-01-10T10:00:00Z")),
            "startup": readiness("active", True, 2, 1),
            "read_only": query("operator", "status", {"ready": True, "other": 17}),
            "document": review({"findings": "Probe failed", "source": "Fixture 1"})
        }, indent=2))

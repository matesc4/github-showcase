"""Two editors, two SQLite connections, one temporary title."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile


def create_demo(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE card (id INTEGER PRIMARY KEY, version INTEGER, title TEXT)")
        db.execute("INSERT INTO card VALUES (1, 1, 'Sol')")


def read(db):
    return db.execute("SELECT version, title FROM card WHERE id = 1").fetchone()


def save(db, base, title):
    """Match and update in one statement. The caller retains the original draft."""
    with db:
        result = db.execute(
            "UPDATE card SET version = version + 1, title = ? WHERE id = 1 AND version = ?",
            (title, base),
        )
    return result.rowcount == 1


def run(first="A"):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "demo.sqlite"
        create_demo(path)
        with closing(sqlite3.connect(path)) as a, closing(sqlite3.connect(path)) as b:
            drafts = {"A": (a, read(a)[0], "Luna"), "B": (b, read(b)[0], "Nova")}
            order = ("A", "B") if first == "A" else ("B", "A")
            pending = {}
            for author in order:
                db, version, title = drafts[author]
                if not save(db, version, title):
                    pending[author] = title
            return read(a), pending


if __name__ == "__main__":
    for who in ("A", "B"):
        (version, stored), unsaved = run(who)
        print(f"{who} -> v{version} / {stored}   |   Draft / Entwurf = {unsaved}")

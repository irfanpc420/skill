"""SQLite reference implementation. Inputs are trusted, already authorized local IDs."""
import sqlite3
from contextlib import closing


def setup(path):
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
        CREATE TABLE workshops(id INTEGER PRIMARY KEY, seats INTEGER NOT NULL CHECK(seats>=0));
        CREATE TABLE bookings(id INTEGER PRIMARY KEY, workshop INTEGER REFERENCES workshops,
                              actor TEXT NOT NULL, UNIQUE(workshop,actor));
        CREATE TABLE requests(actor TEXT, token TEXT, workshop INTEGER, outcome TEXT,
                              booking INTEGER REFERENCES bookings, PRIMARY KEY(actor,token));
        CREATE TABLE outbox(booking INTEGER PRIMARY KEY REFERENCES bookings);
        INSERT INTO workshops VALUES (1,1),(2,1);
        """)


def reserve(path, actor, workshop, token):
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        stored = db.execute("SELECT workshop,outcome,booking FROM requests "
                            "WHERE actor=? AND token=?", (actor, token)).fetchone()
        if stored:
            return stored[1:] if stored[0] == workshop else ("key_conflict", None)
        existing = db.execute("SELECT id FROM bookings WHERE workshop=? AND actor=?",
                              (workshop, actor)).fetchone()
        if existing:
            result = ("existing", existing[0])
        elif db.execute("UPDATE workshops SET seats=seats-1 WHERE id=? AND seats>0",
                        (workshop,)).rowcount:
            new_id = db.execute("INSERT INTO bookings(workshop,actor) VALUES (?,?)",
                                (workshop, actor)).lastrowid
            db.execute("INSERT INTO outbox VALUES (?)", (new_id,))
            result = ("created", new_id)
        elif db.execute("SELECT 1 FROM workshops WHERE id=?", (workshop,)).fetchone():
            result = ("sold_out", None)
        else:
            return ("missing", None)
        db.execute("INSERT INTO requests VALUES (?,?,?,?,?)", (actor, token, workshop, *result))
        return result

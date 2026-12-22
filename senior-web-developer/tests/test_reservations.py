import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

from examples.reservations import reserve, setup


class BookingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "fixture.sqlite"
        setup(self.path)
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)

    def race(self, actors):
        start = Barrier(len(actors))
        def attempt(actor):
            start.wait(timeout=5)
            return reserve(self.path, actor, 1, "first")
        with ThreadPoolExecutor(max_workers=len(actors)) as workers:
            return list(workers.map(attempt, actors))

    def snapshot(self):
        return self.db.execute("SELECT seats,(SELECT count(*) FROM bookings),"
                               "(SELECT count(*) FROM outbox) FROM workshops WHERE id=1").fetchone()

    def test_last_seat(self):
        results = self.race(["Ada", "Ravi", "Lee", "Mira"])
        self.assertEqual(sorted(r[0] for r in results), ["created"] + ["sold_out"] * 3)
        self.assertEqual(self.snapshot(), (0, 1, 1))

    def test_duplicate_and_conflicting_keys(self):
        self.assertEqual(self.race(["Ada", "Ada"]), [("created", 1)] * 2)
        self.assertEqual(reserve(self.path, "Ada", 2, "first"), ("key_conflict", None))
        self.assertEqual(reserve(self.path, "Ada", 1, "retry"), ("existing", 1))
        self.assertEqual(self.snapshot(), (0, 1, 1))

    def test_outbox_error_rolls_back_entire_transaction(self):
        self.db.execute("CREATE TRIGGER fail BEFORE INSERT ON outbox BEGIN "
                        "SELECT RAISE(ABORT, 'fixture failure'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            reserve(self.path, "Ada", 1, "first")
        self.assertEqual(self.snapshot(), (1, 0, 0))
        self.assertEqual(self.db.execute("SELECT count(*) FROM requests").fetchone()[0], 0)

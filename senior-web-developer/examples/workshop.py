"""Loopback-only, disposable browser-to-SQLite workshop. Synthetic actors only."""
from contextlib import closing, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import secrets
import sqlite3
import tempfile
from threading import Thread
from urllib.parse import urlsplit

if __package__:
    from .reservations import setup, reserve
else:
    from reservations import setup, reserve


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, data, status=200, html=False):
        body = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def actor(self):
        if self.headers.get("Host") != urlsplit(self.server.origin).netloc:
            return None
        return self.server.tickets.get(self.path)

    def do_GET(self):
        actor = self.actor()
        if not actor:
            return self.reply({}, 404)
        if self.headers.get("Accept") != "application/json":
            return self.reply(Path(__file__).with_name("workshop.html").read_bytes(), html=True)
        with closing(sqlite3.connect(self.server.db)) as db:
            row = db.execute("SELECT id FROM bookings WHERE actor=? AND workshop=1", (actor,)).fetchone()
            seats, = db.execute("SELECT seats FROM workshops WHERE id=1").fetchone()
        self.reply({"booking": row[0] if row else None, "seats": seats})

    def do_POST(self):
        actor = self.actor()
        if not actor or self.headers.get("Origin") != self.server.origin:
            return self.reply({}, 403)
        token = self.headers.get("Idempotency-Key", "")
        if not re.fullmatch(r"[0-9a-f-]{36}", token) or self.headers.get("Content-Length", "0") != "0":
            return self.reply({}, 400)
        state, number = reserve(self.server.db, actor, 1, token)
        self.reply({"booking": number, "state": state}, 409 if state == "sold_out" else 200)


@contextmanager
def lab():
    with tempfile.TemporaryDirectory() as temp, ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.db = Path(temp) / "workshop.sqlite"
        setup(server.db)
        server.origin = "http://127.0.0.1:" + str(server.server_port)
        server.tickets = {"/" + secrets.token_hex(16): actor for actor in ("one", "two")}
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    with lab() as app:
        for ticket in app.tickets:
            print(app.origin + ticket)
        input("Open one link per attendee. Press Enter to discard this session.\n")

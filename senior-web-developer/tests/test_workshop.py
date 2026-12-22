import os
import sqlite3
import unittest
from contextlib import closing
from playwright.sync_api import sync_playwright, expect
from examples.workshop import lab
from scripts.journey import collect_entry


class WorkshopTests(unittest.TestCase):
    def test_lost_reply_and_second_attendee(self):
        with lab() as app, sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
            first, second = [app.origin + p for p in app.tickets]
            a = browser.new_page(viewport={"width": 360, "height": 800})
            b = browser.new_page(viewport={"width": 1440, "height": 900})
            keys = []
            metrics = []
            a.on("requestfinished", lambda r: collect_entry(r, metrics))

            def lose_first_reply(route):
                if route.request.method != "POST":
                    return route.continue_()
                keys.append(route.request.headers["idempotency-key"])
                if len(keys) == 1:
                    response = route.fetch()
                    self.assertEqual(response.status, 200)
                    return route.abort()
                route.continue_()

            a.route(first, lose_first_reply)
            for page, url in [(a, first), (b, second)]:
                page.goto(url)
                expect(page.get_by_role("status")).to_have_text("One seat available")
            a.get_by_role("button").press("Enter")
            expect(a.get_by_role("status")).to_have_text("Connection interrupted")
            a.get_by_role("button", name="Try again").click()
            expect(a.get_by_role("status")).to_have_text("Confirmed #1")
            self.assertEqual(len(keys), 2)
            self.assertEqual(keys[0], keys[1])
            b.get_by_role("button").click()
            expect(b.get_by_role("status")).to_have_text("Sold out")
            a.reload()
            expect(a.get_by_role("status")).to_have_text("Confirmed #1")
            with closing(sqlite3.connect(app.db)) as db:
                row = db.execute("SELECT seats,(SELECT count(*) FROM bookings),"
                                 "(SELECT count(*) FROM outbox) FROM workshops WHERE id=1").fetchone()
                self.assertEqual(row, (0, 1, 1))
            self.assertTrue(any(row["response"]["content"]["mimeType"] == "application/json"
                                for row in metrics))
            self.assertNotIn(first, str(metrics))
            self.assertNotIn(keys[0], str(metrics))
            browser.close()

"""Browser checks use local in-memory responses, with no running app required."""
import argparse
import os
import unittest

from playwright.sync_api import sync_playwright
from scripts.check_page import SIZES, inspect_page, local_url

URL = "http://127.0.0.1:3000/"
GOOD = """<!doctype html><html lang="en"><head><title>Schedule</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
</head><body><main>Choose a workshop</main></body></html>"""


class BrowserChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = sync_playwright().start()
        cls.addClassCleanup(cls.engine.stop)
        cls.browser = cls.engine.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
        cls.addClassCleanup(cls.browser.close)

    def render(self, html, status=200, width=360):
        page = self.browser.new_page(viewport={"width": width, "height": 800})
        self.addCleanup(page.close)
        page.route("**/*", lambda route: route.fulfill(
            status=status if route.request.url == URL else 404,
            content_type="text/html", body=html))
        return inspect_page(page, URL)

    def test_clean_page(self):
        for width, _ in SIZES:
            self.assertTrue(self.render(GOOD, width=width)["passed"])

    def test_narrow_layout(self):
        html = GOOD.replace("<main>", '<main style="width:650px">')
        self.assertGreater(self.render(html)["overflow"], 1)
        self.assertTrue(self.render(html, width=1440)["passed"])

    def test_missing_metadata_and_errors(self):
        result = self.render('<img src="/missing.png"><script>throw Error("test")</script>')
        for key in ("missing_lang", "missing_title", "missing_viewport",
                    "broken_images", "exceptions"):
            self.assertTrue(result[key], key)
        self.assertFalse(result["passed"])

    def test_error_status(self):
        self.assertFalse(self.render(GOOD, status=404)["passed"])

    def test_url_validation(self):
        self.assertEqual(local_url(URL), URL)
        for invalid in ("file:///tmp/test", "https://example.org", "http://a@localhost/"):
            with self.assertRaises(argparse.ArgumentTypeError):
                local_url(invalid)

    def test_form_preferences(self):
        from scripts.journey import perform, validate
        page = self.browser.new_page()
        self.addCleanup(page.close)
        page.set_content('<input type="checkbox" checked><select><option>A</option><option>B</option></select>')
        steps = [["uncheck", "input"], ["unchecked", "input"], ["select", "select", "B"]]
        validate({"steps": steps})
        for step in steps:
            perform(page, step)
        self.assertEqual(page.locator("select").input_value(), "B")
        self.assertFalse(page.locator("input").is_checked())

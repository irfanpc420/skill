import json
from pathlib import Path
import unittest
import os
from playwright.sync_api import sync_playwright
from scripts.tool import replay


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    @classmethod
    def setUpClass(cls):
        cls.engine = sync_playwright().start()
        cls.addClassCleanup(cls.engine.stop)
        cls.browser = cls.engine.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
        cls.addClassCleanup(cls.browser.close)
        cls.html = Path("examples/form.html").read_text(encoding="utf-8")

    def check(self, html):
        return replay(self.browser, html, self.case, timeout=800)

    def test_dom_replacement(self):
        self.assertTrue(self.check(self.html)["passed"])

    def test_ambiguous(self):
        result = self.check(self.html + "<button>Save draft</button>")
        self.assertEqual(result, {"passed": False, "step": 2, "phase": "resolve"})

    def test_truncated_input(self):
        self.assertEqual(self.check(self.html.replace("32", "4"))["phase"], "readback")

    def test_stale(self):
        html = self.html.replace("Waiting", "Saved Evening train")
        self.assertEqual(self.check(html)["phase"], "stale_status")

    def test_lost_confirmation(self):
        result = self.check(self.html.replace("Saved ", "Failed "))
        self.assertEqual(result["phase"], "confirm")
        self.assertNotIn("Evening train", str(result))

    def test_frame(self):
        import html
        self.case["steps"] = [dict(s, frame="Draft") for s in self.case["steps"]]
        page = '<iframe title="Draft" srcdoc="' + html.escape(self.html) + '"></iframe>'
        self.assertTrue(self.check(page)["passed"])

    def test_unsupported_action(self):
        self.case["steps"][0]["action"] = "navigate"
        with self.assertRaises(ValueError):
            self.check(self.html)

    def test_success_before_loss(self):
        self.case["verify_after_click"] = True
        html = self.html.replace(' + input.value }', ' + input.value; input.value = "" }')
        self.assertEqual(self.check(html), {"passed":False,"step":2,"phase":"post_click"})

    def test_reread_retained(self):
        self.case["verify_after_click"] = True
        self.assertTrue(self.check(self.html)["passed"])

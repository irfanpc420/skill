import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_rerender(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        import os
        case["guard_fills"] = True
        case["steps"].insert(1, dict(action="fill", name="Note", value="retry"))
        html = Path("examples/form.html").read_text() + '<label>Note<input oninput="document.querySelector(\'input\').value=\'lost\'"></label>'
        with lab.sync_playwright() as engine:
            browser = engine.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
            self.assertEqual(lab.replay(browser, html, case), dict(passed=False, step=3, phase="pre_click"))
            browser.close()

    def test_refill(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        import os
        case["guard_fills"] = True
        case["steps"].insert(0, dict(action="fill", name="Title", value="old"))
        with lab.sync_playwright() as engine:
            browser = engine.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
            self.assertTrue(lab.replay(browser, Path("examples/form.html").read_text(), case)["passed"])
            browser.close()

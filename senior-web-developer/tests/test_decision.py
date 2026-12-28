import unittest
from scripts import journey as lab


class DecisionTests(unittest.TestCase):
    def test_dom(self):
        import os
        with lab.sync_playwright() as engine:
            browser = engine.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
            page = browser.new_page(viewport={"width":360, "height":800})
            page.set_content('<input id="name" aria-expanded="true">')
            steps = [["attribute", "#name", "aria-expanded", "true"], ["editable", "#name"], ["in_viewport", "#name"]]
            lab.validate(dict(steps=steps))
            for step in steps:
                lab.perform(page, step)
            browser.close()

    def test_bad_arity(self):
        with self.assertRaises(ValueError):
            lab.validate(dict(steps=[["attribute", "#name", "x"]]))

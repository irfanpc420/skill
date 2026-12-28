import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_allowlist(self):
        assets, _ = tool.snapshot(self.case, Path("examples").resolve())
        self.assertEqual(set(assets), {"sw.js", "index.html", "offline-register.js", "style.css"})

    def test_reserved_and_external(self):
        for path in ["../app.js", "sw.js", "STYLE.css", ".env", "/api/profile", "styles.css?x=1"]:
            with self.assertRaises(ValueError):
                tool.run(dict(self.case, public=self.case["public"]+[path]), Path("examples"))

    def test_budget(self):
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, max_bytes=512), Path("examples"))

    def test_order_independent(self):
        self.assertEqual(tool.run(self.case, Path("examples")),
                         tool.run(dict(self.case, public=self.case["public"][::-1]), Path("examples")))

    def test_revision_on_css_edit(self):
        import tempfile
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"source"
            shutil.copytree("examples", path)
            old = tool.run(self.case, path)
            (path/"style.css").write_text("p { color: green }", encoding="utf-8")
            self.assertNotEqual(old["version"], tool.run(self.case, path)["version"])

    def test_offline_reload(self):
        from functools import partial
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
        from playwright.sync_api import sync_playwright, expect
        import os
        import tempfile
        import threading

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tool.run(self.case, Path("examples"), root/"field")
            handler = partial(SimpleHTTPRequestHandler, directory=str(root))
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    with sync_playwright() as p:
                        browser = p.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
                        context = browser.new_context()
                        page = context.new_page()
                        page.set_default_timeout(6000)
                        page.goto(f"http://127.0.0.1:{server.server_port}/field/")
                        page.wait_for_function("!!navigator.serviceWorker.controller")
                        context.set_offline(True)
                        page.reload()
                        expect(page.locator("h1")).to_have_text("Field notes")
                        expect(page.locator("html")).to_have_css("color", "rgb(37, 67, 56)")
                        exposed = page.evaluate("""async () => {
                            try { await fetch('index.html?private=1'); return true }
                            catch { return false }
                        }""")
                        self.assertFalse(exposed)
                        browser.close()
                finally:
                    server.shutdown()
                    thread.join(3)

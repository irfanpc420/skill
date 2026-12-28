import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from PIL import Image
from playwright.sync_api import sync_playwright, expect

from scripts import review, tool


def load(name="case"):
    path = Path("examples") / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=tool.unique)


class Plans(unittest.TestCase):
    def test_examples(self):
        for name in ("case", "orbit", "reef", "panorama", "film"):
            tool.validate(load(name))

    def test_strict_release(self):
        d = load()
        for variant in (d, dict(d, sample=False), dict(d, url="https://example.org")):
            with self.assertRaises(ValueError):
                tool.validate(variant, True)
        tool.validate(dict(d, sample=False, url="https://example.org/visit"), True)

    def test_link_schemes(self):
        for url in ("javascript:alert(1)", "http://example.org", "https://user:pwd@example.org"):
            with self.assertRaises(ValueError):
                tool.validate(dict(load(), url=url))

    def test_stop_keys(self):
        for key, val in (("id", "threshold"), ("at", 0), ("at", float("nan")),
                         ("paths", ["absent"]), ("paths", ["vaults"]), ("typo", "x")):
            d = load()
            d["stops"][1][key] = val
            with self.assertRaises(ValueError):
                tool.validate(d)

    def test_timing(self):
        for curve in ([[0, 0]], [[0, 0], [.5, .7], [.6, .4], [1, 1]],
                      [[0, 0], [.4, .4], [.4, .5], [1, 1]]):
            with self.assertRaises(ValueError):
                tool.validate(dict(load("film"), curve=curve))

    def test_escaped_text(self):
        d = load()
        d["stops"][0]["title"] = "</script><img src=x>"
        self.assertNotIn("</script><img", tool.page(d))

    def test_bad_asset(self):
        with self.assertRaises(ValueError):
            tool.asset(Path.cwd(), "../README.md", (".md",))

    def test_budget_and_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                tool.build(load(), root, root/"small", 0)
            self.assertFalse((root/"small").exists())
            with self.assertRaises(ValueError):
                tool.build(load(), root, root)

    def test_wrong_panorama(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new("RGB", (60, 60)).save(root/"morning.webp")
            with self.assertRaisesRegex(ValueError, "2:1"):
                tool.build(load("panorama"), root, root/"site")


class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        cls.browser = cls.pw.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.out = self.root/"tour"

    def open_page(self, name, **kwargs):
        p = self.browser.new_page(**kwargs)
        self.addCleanup(p.close)
        def respond(route):
            if route.request.url == "http://localhost/":
                route.fulfill(body=tool.page(tool.validate(load(name))), content_type="text/html")
            else:
                route.abort()
        p.route("**/*", respond)
        p.goto("http://localhost/")
        return p

    def test_desktop(self):
        tool.build(load(), self.root, self.out)
        self.assertEqual(review.review(self.browser, self.out)["stops"], 4)

    def test_mobile(self):
        tool.build(load("reef"), self.root, self.out)
        self.assertEqual(review.review(self.browser, self.out, width=375, height=760, reduced=True)["stops"], 4)

    def test_touch_branch(self):
        p = self.open_page("case", has_touch=True, viewport={"width": 390, "height": 844},
                           reduced_motion="reduce")
        p.get_by_role("button", name="The entry arch").tap()
        p.get_by_text("Go to Lake Terrace", exact=False).tap()
        expect(p.locator("#stage")).to_have_attribute("data-stop", "terrace")

    def test_panorama(self):
        d = load("panorama")
        for i, stop in enumerate(d["stops"]):
            Image.new("RGB", (320, 160), (90*i, 100, 20)).save(self.root/stop["image"])
        tool.build(d, self.root, self.out)
        self.assertEqual(review.review(self.browser, self.out, reduced=True)["unique_files"], 4)

    def test_film_decode(self):
        d = dict(load("film"), count=12)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=240x160:d=1",
                        "-c:v", "libvpx-vp9", "-speed", "6", str(self.root/"light.webm")], check=True)
        tool.build(d, self.root, self.out)
        self.assertEqual(len(list(self.out.glob("*.webp"))), 24)
        self.assertEqual(review.review(self.browser, self.out, width=390, height=844,
                                       reduced=True)["unique_files"], 5)

    def test_no_javascript(self):
        p = self.open_page("orbit", java_script_enabled=False)
        expect(p.locator("article")).to_be_visible()
        expect(p.locator("article h2")).to_have_count(4)

    def test_missing_frame_and_guide(self):
        p = self.open_page("film")
        expect(p.locator("#status")).to_contain_text("unavailable")
        p.locator("#index").click()
        p.get_by_text("Read text guide", exact=True).click()
        expect(p.locator("dialog h3")).to_have_count(4)
        self.assertEqual(p.evaluate("[filmTime(.28),filmTime(.34)]"), [.34,.34])


class References(unittest.TestCase):
    def test_import_corrupt(self):
        from scripts import study
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"incoming"
            with self.assertRaisesRegex(ValueError, "mismatch"):
                study.import_study("phase", out, lambda _: b"incomplete")
            self.assertFalse(out.exists())

    def test_examples_match_pins(self):
        import hashlib
        from scripts import study
        for local, name in zip(("case", "reef", "orbit", "panorama", "film"),
                               ("vesper", "pelagia", "aphelion", "meridian", "phase")):
            digest = hashlib.sha256(Path("examples", local+".json").read_bytes()).hexdigest()
            self.assertEqual(study.INDEX["studies"][name]["project.json"], digest)

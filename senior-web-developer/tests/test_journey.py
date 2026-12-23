import tempfile
import unittest
from pathlib import Path
from PIL import Image
from scripts.journey import compare, validate


class JourneyTests(unittest.TestCase):
    def test_schema(self):
        validate({"steps": [["count", "button", 1], ["reload"]]})
        for step in [["eval", "script"], ["fill", "input"], ["count", "li", -1]]:
            with self.assertRaises(ValueError):
                validate({"steps": [step]})

    def test_pixel_threshold(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b, diff = (Path(directory) / name for name in ("a.png", "b.png", "diff.png"))
            image = Image.new("RGB", (2, 1))
            image.save(a)
            image.putpixel((0, 0), (16, 0, 0))
            image.putpixel((1, 0), (0, 17, 0))
            image.save(b)
            self.assertEqual(compare(a, b, diff), 0.5)

    def test_form_assertions(self):
        validate({"steps": [["accessible_name", "input", "Display name"],
                            ["enabled", "button"], ["checked", "#consent"],
                            ["value", "input", "Ada"], ["hidden", ".error"]]})

    def test_reject_malformed_value(self):
        with self.assertRaises(ValueError):
            validate({"steps": [["value", "input", 42]]})

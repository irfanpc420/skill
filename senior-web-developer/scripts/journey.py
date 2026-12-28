"""Exercise a local UI contract and compare final viewport images."""
import argparse
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import Error, expect, sync_playwright

if __package__:
    from .check_page import local_url
else:
    from check_page import local_url

SIZES = {"phone": (360, 800), "tablet": (768, 1024), "desktop": (1440, 900)}
OPS = {"attribute": 3, "in_viewport": 1, "editable": 1, "click": 1, "fill": 2, "press": 2, "text": 2, "focus": 1,
       "visible": 1, "count": 2, "reload": 0, "check": 1, "value": 2, "accessible_name": 2,
       "disabled": 1, "enabled": 1, "hidden": 1, "checked": 1, "select": 2, "unchecked": 1, "uncheck": 1}


def validate(spec):
    if not isinstance(spec, dict) or set(spec) != {"steps"}:
        raise ValueError("Expected a steps object")
    if not isinstance(spec["steps"], list) or not spec["steps"]:
        raise ValueError("Empty journey")
    for step in spec["steps"]:
        if (not isinstance(step, list) or not step or not isinstance(step[0], str)
                or OPS.get(step[0]) != len(step) - 1):
            raise ValueError("Invalid step")
        if step[0] == "count":
            if type(step[2]) is not int or step[2] < 0 or not isinstance(step[1], str):
                raise ValueError("Invalid count")
        elif not all(isinstance(s, str) for s in step):
            raise ValueError("Expected string arguments")


def perform(page, step):
    op, *args = step
    if op == "reload":
        response = page.reload()
        if not response or not response.ok:
            raise AssertionError("Reload failed")
        return
    element = page.locator(args[0])
    if op == "attribute":
        expect(element).to_have_attribute(args[1], args[2])
    elif op == "in_viewport":
        expect(element).to_be_in_viewport(ratio=1)
    elif op == "editable":
        expect(element).to_be_editable()
    elif op == "text":
        expect(element).to_have_text(args[1])
    elif op == "value":
        expect(element).to_have_value(args[1])
    elif op == "accessible_name":
        expect(element).to_have_accessible_name(args[1])
    elif op == "hidden":
        expect(element).to_be_hidden()
    elif op == "disabled":
        expect(element).to_be_disabled()
    elif op == "enabled":
        expect(element).to_be_enabled()
    elif op == "checked":
        expect(element).to_be_checked()
    elif op == "visible":
        expect(element).to_be_visible()
    elif op == "focus":
        expect(element).to_be_focused()
    elif op == "count":
        expect(element).to_have_count(args[1])
    elif op == "unchecked":
        expect(element).not_to_be_checked()
    elif op == "select":
        element.select_option(value=args[1])
        expect(element).to_have_value(args[1])
    elif op in ("click", "fill", "press", "check", "uncheck"):
        getattr(element, op)(*args[1:])


def compare(reference, current, diff):
    with Image.open(reference) as before, Image.open(current) as after:
        if before.size != after.size:
            raise ValueError("Baseline dimensions differ")
        delta = ImageChops.difference(before.convert("RGB"), after.convert("RGB"))
        r, g, b = delta.split()
        mask = ImageChops.lighter(ImageChops.lighter(r, g), b).point(
            lambda x: 255 if x > 16 else 0)
        mask.save(diff)
        return mask.histogram()[255] / (mask.width * mask.height)


def collect_entry(request, entries):
    """Keep only buckets used by the companion HAR reader, never request content."""
    response = request.response()
    if not response:
        return
    elapsed = request.timing["responseEnd"]
    try:
        size = request.sizes()["responseBodySize"]
    except Error:
        size = -1
    mime = {"document": "text/html", "script": "application/javascript",
            "stylesheet": "text/css", "image": "image/unknown",
            "font": "font/unknown"}.get(request.resource_type, "application/octet-stream")
    if request.resource_type in ("xhr", "fetch"):
        content_type = response.headers.get("content-type", "").partition(";")[0].lower()
        if content_type == "application/json" or content_type.endswith("+json"):
            mime = "application/json"
    entries.append({"time": elapsed, "response": {"status": response.status,
                    "bodySize": size, "content": {"mimeType": mime}}})


def exercise(browser, args, spec, name):
    width, height = SIZES[name]
    context = browser.new_context(viewport={"width": width, "height": height},
                                  reduced_motion="reduce", locale="en-US",
                                  timezone_id="UTC", service_workers="block")
    page = context.new_page()
    page.set_default_timeout(6000)
    entries = []
    if args.metrics:
        page.on("requestfinished", lambda request: collect_entry(request, entries))
    errors = []
    page.on("pageerror", lambda _: errors.append("exception"))
    page.on("response", lambda r: errors.append("server") if r.status >= 500 else None)
    phase = "navigation"
    report = {"viewport": name, "passed": False}
    try:
        if args.fixture:
            html = (Path(__file__).resolve().parents[1] / "examples/form.html").read_text(
                encoding="utf-8")
            page.route("**/*", lambda r: r.fulfill(body=html, content_type="text/html"))
        response = page.goto(args.url)
        if not response or not response.ok:
            raise AssertionError("Unexpected HTTP response")
        for index, step in enumerate(spec["steps"], 1):
            phase = f"{index} {step[0]}"
            perform(page, step)
        phase = "render"
        page.evaluate("() => document.fonts.ready.then(() => true)")
        overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        image = args.out / (name + ".png")
        page.screenshot(path=str(image), animations="disabled", caret="hide")
        report.update(overflow=overflow, errors=len(errors))
        ratio = 0
        if args.baseline:
            phase = "comparison"
            ratio = compare(args.baseline / image.name, image, args.out / (name + "-diff.png"))
            report["changed_fraction"] = round(ratio, 7)
        report["passed"] = overflow <= 1 and not errors and ratio <= args.tolerance
    except (Error, AssertionError) as exc:
        report.update(failed_at=phase, error=type(exc).__name__)
    finally:
        context.close()
    if args.metrics:
        fragment = {"log": {"version": "1.2", "entries": entries}}
        (args.out / (name + ".metrics.json")).write_text(
            json.dumps(fragment, indent=2) + "\n", encoding="utf-8")
        report["finished_requests"] = len(entries)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", type=local_url)
    group.add_argument("--fixture", action="store_true")
    parser.add_argument("--spec", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--tolerance", type=float, default=0.001)
    parser.add_argument("--chromium", default=os.getenv("SKILL_CHROMIUM"))
    parser.add_argument("--headed", action="store_true", help="Show Chromium during replay")
    parser.add_argument("--metrics", action="store_true", help="Write minimal HAR-shaped metrics")
    args = parser.parse_args()
    if not 0 <= args.tolerance <= 1:
        parser.error("Tolerance must be a fraction between 0 and 1")
    if args.fixture:
        args.url = "http://127.0.0.1/"
        args.spec = args.spec or Path(__file__).resolve().parents[1] / "examples/form.json"
    if not args.spec:
        parser.error("Provide --spec for an application URL")
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        validate(spec)
        args.out.mkdir(parents=True, exist_ok=False)
        with sync_playwright() as engine:
            browser = engine.chromium.launch(executable_path=args.chromium, headless=not args.headed)
            results = [exercise(browser, args, spec, name) for name in SIZES]
            browser.close()
        report = json.dumps(results, indent=2)
        (args.out / "report.json").write_text(report + "\n", encoding="utf-8")
        print(report)
        return 0 if all(row["passed"] for row in results) else 1
    except (OSError, ValueError, Error) as exc:
        print(f"{type(exc).__name__}: check spec, browser, baseline and new output folder.",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

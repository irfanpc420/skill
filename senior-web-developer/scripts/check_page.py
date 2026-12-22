"""Smoke-test a trusted local page at three viewport sizes."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

SIZES = ((360, 800), (768, 1024), (1440, 900))


def local_url(value):
    try:
        url = urlsplit(value)
        if (url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
                and url.username is None and url.password is None
                and url.port != 0 and "\\" not in value):
            return value
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use an HTTP loopback URL without credentials.")


def inspect_page(page, url, ready=None, screenshots=None):
    errors = []
    page.on("pageerror", lambda error: errors.append(type(error).__name__))
    response = page.goto(url, wait_until="load", timeout=15000)
    if ready:
        page.locator(ready).first.wait_for(state="visible", timeout=10000)
    page.evaluate("() => document.fonts.ready.then(() => true)")
    result = page.evaluate("""() => ({
        width: window.innerWidth,
        overflow: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
        missing_title: !document.title.trim(),
        missing_lang: !document.documentElement.lang.trim(),
        missing_viewport: !document.querySelector('meta[name="viewport"]')?.content.trim(),
        broken_images: Array.from(document.images).filter(
            img => img.currentSrc && img.complete && !img.naturalWidth
        ).length
    })""")
    result["http"] = response.status if response else None
    if screenshots:
        page.screenshot(path=str(screenshots / f"{result['width']}.png"),
                        animations="disabled", timeout=10000)
    result["exceptions"] = len(errors)
    result["passed"] = (response is not None and response.ok
                        and result["overflow"] <= 1
                        and not any(result[key] for key in (
                            "missing_title", "missing_lang", "missing_viewport",
                            "broken_images", "exceptions")))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", type=local_url)
    parser.add_argument("--ready", help="Wait for a visible CSS selector after page load")
    parser.add_argument("--screenshots", type=Path, help="New directory for viewport PNGs")
    parser.add_argument("--chromium", help="Optional path to a trusted Chromium executable")
    args = parser.parse_args()
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("Install Playwright for Python and Chromium. See README.md.", file=sys.stderr)
        return 2
    results = []
    try:
        if args.screenshots:
            args.screenshots.mkdir(parents=True, exist_ok=False)
        with sync_playwright() as engine:
            browser = engine.chromium.launch(executable_path=args.chromium)
            for width, height in SIZES:
                page = browser.new_page(viewport={"width": width, "height": height})
                try:
                    results.append(inspect_page(page, args.url, args.ready, args.screenshots))
                finally:
                    page.close()
            browser.close()
    except (Error, OSError) as exc:
        print(f"{type(exc).__name__}: check Chromium, URL, readiness and output path.",
              file=sys.stderr)
        return 2
    print(json.dumps(results, indent=2))
    return 0 if all(item["passed"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())

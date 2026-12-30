"""Replay exact role-based actions in a fresh Chromium context on a trusted local fixture."""
import argparse
import json
import os
from pathlib import Path

from playwright.sync_api import Error, expect, sync_playwright


def validate(case):
    if type(case.get("guard_fills", False)) is not bool:
        raise ValueError("guard_fills must be a boolean")
    if type(case.get("verify_after_click", False)) is not bool:
        raise ValueError("verify_after_click must be a boolean")
    steps = case["steps"]
    if not isinstance(steps, list) or not steps:
        raise ValueError("Expected actions")
    for step in steps:
        op = step["action"]
        keys = {"action", "name"} | ({"value"} if op == "fill" else {"status"})
        if (op not in ("fill", "click") or not keys <= step.keys()
                or step.keys() - keys - {"frame"}
                or not all(isinstance(v, str) and v for v in step.values())):
            raise ValueError("Invalid action")
        if op == "click" and not step["status"].strip():
            raise ValueError("Use a visible status message")


def replay(browser, html, case, timeout=3000):
    validate(case)
    context = browser.new_context(service_workers="block")
    try:
        origin = "https://fixture.invalid/"
        def serve(route):
            if route.request.url == origin and route.request.is_navigation_request():
                route.fulfill(body=html, content_type="text/html", headers={
                    "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; "
                    "style-src 'unsafe-inline'; frame-src 'self'; form-action 'none'; base-uri 'none'"
                })
            else:
                route.abort()
        context.route("**/*", serve)
        page = context.new_page()
        page.set_default_timeout(timeout)
        page.goto(origin)
        pending = {}
        for index, step in enumerate(case["steps"], 1):
            op = step["action"]
            phase = "resolve"
            try:
                scope = page
                if "frame" in step:
                    frame = page.get_by_title(step["frame"], exact=True)
                    expect(frame).to_have_count(1, timeout=timeout)
                    scope = frame.content_frame
                target = scope.get_by_role("textbox" if op == "fill" else "button",
                                           name=step["name"], exact=True)
                expect(target).to_have_count(1, timeout=timeout)
                if op == "fill":
                    phase = "fill"
                    target.fill(step["value"])
                    phase = "readback"
                    expect(target).to_have_value(step["value"], timeout=timeout)
                    if case.get("guard_fills") or case.get("verify_after_click"):
                        pending[step.get("frame"), step["name"]] = (target, step["value"])
                else:
                    status = scope.get_by_role("status")
                    expect(status).to_have_count(1, timeout=timeout)
                    if " ".join(status.inner_text().split()) == " ".join(step["status"].split()):
                        return dict(passed=False, step=index, phase="stale_status")
                    if pending:
                        phase = "pre_click"
                        for field, expected in pending.values():
                            if field.count() != 1 or not field.is_visible() or field.input_value() != expected:
                                return dict(passed=False, step=index, phase=phase)
                    phase = "click"
                    target.click()
                    phase = "confirm"
                    expect(status).to_have_text(step["status"], timeout=timeout)
                    expect(status).to_be_visible(timeout=timeout)
                    if case.get("verify_after_click"):
                        phase = "post_click"
                        for field, expected in pending.values():
                            if field.count() != 1 or not field.is_visible() or field.input_value() != expected:
                                return dict(passed=False, step=index, phase=phase)
                    pending.clear()
            except (Error, AssertionError):
                return dict(passed=False, step=index, phase=phase)
        return dict(passed=True, completed=len(case["steps"]))
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--html", type=Path, help="Defaults to form.html beside the case")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        html = (args.html or args.case.with_name("form.html")).read_text(encoding="utf-8-sig")
        validate(case)
        with sync_playwright() as engine:
            browser = engine.chromium.launch(headless=not args.headed,
                                             executable_path=os.getenv("SKILL_CHROMIUM"))
            result = replay(browser, html, case)
            browser.close()
        print(json.dumps(result, indent=2))
        return 0 if result["passed"] else 1
    except (Error, ValueError, TypeError, AttributeError, KeyError, OSError) as exc:
        if isinstance(exc, Error):
            parser.error("Chromium failed to start or load the fixture. Check SKILL_CHROMIUM and Playwright")
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    raise SystemExit(main())

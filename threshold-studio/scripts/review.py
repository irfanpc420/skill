"""Exercise generated local sites with Chromium, with no URL or external network input."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect


def review(browser, folder, out=None, width=1280, height=760, reduced=False):
    origin = "http://localhost/"
    errors, requests = [], []
    context = browser.new_context(viewport={"width": width, "height": height},
                                  reduced_motion="reduce" if reduced else "no-preference",
                                  has_touch=width < 600, service_workers="block")
    try:
        page = context.new_page()
        page.set_default_timeout(5500)
        page.on("pageerror", lambda err: errors.append(str(err)))

        def respond(route):
            url = route.request.url
            key = urlsplit(url).path.lstrip("/") or "index.html"
            path = (folder/key).resolve()
            if not url.startswith(origin) or not path.is_relative_to(folder) or not path.is_file():
                errors.append("Unexpected resource " + key)
                route.abort()
                return
            requests.append(key)
            route.fulfill(path=path)

        context.route("**/*", respond)
        page.goto(origin)
        data = json.loads(page.locator("#project").text_content())
        stops = data["stops"]
        stage = page.locator("#stage")

        def wait(i):
            expect(stage).to_have_attribute("data-stop", stops[i]["id"])
            page.wait_for_function("!frame && Math.abs(target - stops[current].at)<0.002")
            if data["mode"] in ("film", "panorama"):
                page.wait_for_function("canvas.dataset.frame===wanted && !pending.size")
            expect(page.locator("#intro h1")).to_have_text(stops[i]["title"])
            if page.evaluate("document.documentElement.scrollWidth > innerWidth+1"):
                raise ValueError("Horizontal overflow")
            if page.evaluate("""() => ['#intro','#go','header','footer','#spot'].some(key=>{
                const r=document.querySelector(key).getBoundingClientRect()
                return r.top < 0 || r.bottom > innerHeight+1 || r.right > innerWidth+1
            })"""):
                raise ValueError("Control outside viewport")
            if page.evaluate("""() => {
                const box=s=>document.querySelector(s).getBoundingClientRect()
                return box('#go').bottom>box('footer').top || box('#intro').top<box('header').bottom
            }"""):
                raise ValueError("Overlapping control regions")

        for i, stop in enumerate(stops):
            if i:
                page.locator("#next").click()
            wait(i)
            if out:
                page.screenshot(path=out/f"{width}-{stop['id']}.jpg", quality=85)
        page.locator("#go").click()
        expect(page.locator("dialog")).to_be_visible()
        page.keyboard.press("Escape")
        page.keyboard.press("ArrowLeft")
        wait(len(stops)-2)
        page.evaluate("window.scrollTo(0,0)")
        wait(0)
        page.locator("#spot").click()
        page.get_by_text("Save this stop", exact=True).click()
        page.keyboard.press("Escape")
        expect(page.locator("#spot")).to_be_focused()
        if data["mode"] == "panorama":
            page.keyboard.press("d")
            page.wait_for_function("yaw===(stops[current].yaw||0)+20")
        page.goto(origin+"#"+stops[-1]["id"])
        wait(len(stops)-1)
        page.reload()
        wait(len(stops)-1)
        page.locator("#list").click()
        expect(page.locator("#body")).to_contain_text(stops[0]["title"])
        with page.expect_download() as event:
            page.get_by_text("Download your list ↓").click()
        if stops[0]["detail"] not in event.value.path().read_text(encoding="utf-8"):
            raise ValueError("Export omitted saved stop")
        page.keyboard.press("Escape")
        page.locator("#index").click()
        page.get_by_text("Read text guide", exact=True).click()
        expect(page.locator("#body")).to_contain_text(stops[-1]["detail"])
        if errors:
            raise ValueError(errors)
        return dict(width=width, height=height, reduced_motion=reduced,
                    stops=len(stops), unique_files=len(set(requests)), mode=data["mode"])
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("SKILL_CHROMIUM"))
        report = [review(browser, args.site.resolve(), args.out, *size)
                  for size in [(1280, 760, False), (390, 844, True)]]
        browser.close()
    (args.out/"checks.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

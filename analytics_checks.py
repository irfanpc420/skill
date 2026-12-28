"""Independent checks for the analytics pack. Requires Playwright Chromium."""
from datetime import datetime, timedelta, timezone
import json
import os
import random
import sqlite3

from analytics import ROOT, SKILLS, build, load, review, sample


def check(ok, message):
    if not ok:
        raise ValueError(message)


def reference(seed):
    """Generate messy user histories and use relational joins as an independent oracle."""
    rng = random.Random(seed)
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc)
    stop = 21 * 24
    until = (epoch + timedelta(hours=stop)).isoformat()
    rows = []
    db = sqlite3.connect(":memory:")
    try:
        db.execute("create table history (uid text, t integer, event text)")
        for uid in range(200):
            for _ in range(rng.randrange(1, 24)):
                t = rng.randrange(stop+1)
                name = rng.choice(["open", "save", "send", "edit"])
                record = dict(id=str(len(rows)), user=str(uid), event=name,
                              at=(epoch + timedelta(hours=t)).isoformat())
                rows.append(record)
                if rng.random() < 0.1:
                    rows.append(record.copy())
                if t < stop:
                    db.execute("insert into history values(?,?,?)", (str(uid), t, name))
        rng.shuffle(rows)
        f = load(SKILLS["funnel"]).analyze(
            dict(until=until, steps=["open", "save", "send"], window_hours=72), rows)
        expected = db.execute("""
            with first as (select uid, min(t) as t from history where event='open' group by uid)
            select count(distinct a.uid), count(distinct b.uid), count(distinct c.uid)
            from first a
            left join history b on a.uid=b.uid and b.event='save' and b.t>a.t and b.t<a.t+72
            left join history c on b.uid=c.uid and c.event='send' and c.t>b.t and c.t<a.t+72
            where a.t+72<=?
        """, (stop,)).fetchone()
        check(tuple(s["reached"] for s in f["stages"]) == expected, f"SQL funnel {seed}")
        days = [1, 2, 7, 14, 21]
        r = load(SKILLS["retention"]).analyze(
            dict(until=until, entry="save", return_event="edit", days=days), rows)
        for cell in r["summary"]:
            expected = db.execute("""
                with first as (select uid, min(t)/24 as day from history where event='save' group by uid)
                select count(distinct a.uid), count(distinct b.uid)
                from first a left join history b
                on a.uid=b.uid and b.event='edit' and b.t/24=a.day+?
                where a.day+? < 21
            """, (cell["day"], cell["day"])).fetchone()
            check((cell["eligible"], cell["returned"]) == expected, f"SQL retention {seed}")
    finally:
        db.close()


def run(folder):
    from playwright.sync_api import sync_playwright

    for seed in range(10):
        reference(seed)
    source, output = folder / "sample exports", folder / "product review"
    sample(source)
    build(source, output, True)
    report = json.loads((output / "report.json").read_text(encoding="utf-8"))
    check(report["revenue"]["closing_cents"] == 606000, "Revenue")
    check(report["experiment"]["decision"] == "above_threshold", "Experiment")
    html = (output / "index.html").read_text(encoding="utf-8")
    check(html == (ROOT / "assets/product-review.html").read_text(encoding="utf-8"), "Refresh sample HTML")
    check("00:00:00 UTC" in html and "u001" not in html, "Header or raw user ID")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("SKILL_CHROMIUM"))
        try:
            for width in (390, 1200):
                page = browser.new_page(viewport={"width": width, "height": 830}, offline=True)
                page.set_content(html)
                check(page.evaluate("document.body.scrollWidth") == width, "Page overflow")
                check(page.locator(".rate").last.inner_text() == "36.7%", "Conversion")
                page.check("#mode")
                check(page.locator(".count").last.is_visible()
                      and page.locator(".count").last.inner_text() == "44", "Count toggle")
                page.locator("summary").first.click()
                check(page.locator("details table").first.is_visible(), "Drop-off disclosure")
                page.close()
        finally:
            browser.close()

    settings = source / "settings.json"
    config = json.loads(settings.read_text(encoding="utf-8"))
    for key, field, value in [
        ("events", "max_gap_hours", 2),
        ("funnel", "until", "2026-04-15T00:00:01Z"),
        ("retention", "return_event", "typo"),
        ("revenue", "expected_opening", "5400.01"),
    ]:
        changed = {**config, key: {**config[key], field: value}}
        settings.write_text(json.dumps(changed), encoding="utf-8")
        target = folder / ("rejected-" + key)
        try:
            build(source, target)
        except ValueError:
            check(not target.exists(), "Partially published rejected data")
        else:
            raise ValueError(f"Bad {key} data accepted")
    config["experiment"]["planned_n"] += 1
    settings.write_text(json.dumps(config), encoding="utf-8")
    check(review(source)["experiment"]["decision"] == "hold", "Unfinished experiment")
    return "10 SQL comparisons (2000 user histories), four rejected inputs, experiment hold and two viewports"

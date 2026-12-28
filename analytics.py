"""Build an offline product review from three independent CSV exports."""
import argparse
import csv
from html import escape
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SKILLS = {
    "events": "event-log-auditor",
    "funnel": "conversion-funnel-engineer",
    "retention": "cohort-retention-analyst",
    "experiment": "ab-test-analyst",
    "revenue": "recurring-revenue-analyst",
}


def load(name):
    spec = spec_from_file_location(name, ROOT / name / "scripts/tool.py")
    tool = module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def sample(folder):
    folder.mkdir()
    settings = {}
    for key, name in SKILLS.items():
        source = ROOT / name / "examples"
        settings[key] = json.loads((source / "case.json").read_text(encoding="utf-8"))
        data = source / load(name).FILE
        dest = folder / data.name
        if dest.exists() and dest.read_bytes() != data.read_bytes():
            raise ValueError("Example event files disagree")
        shutil.copyfile(data, dest)
    (folder / "settings.json").write_text(json.dumps(settings, indent=2)+"\n", encoding="utf-8")


def review(folder):
    tools = {key: load(name) for key, name in SKILLS.items()}
    settings = json.loads((folder / "settings.json").read_text(encoding="utf-8-sig"),
                          object_pairs_hook=tools["events"].unique)
    if not isinstance(settings, dict) or settings.keys() != SKILLS.keys():
        raise ValueError("Use the five sections from --init")
    data, reports = {}, {}
    for key, tool in tools.items():
        if tool.FILE not in data:
            data[tool.FILE] = tool.read_csv(folder / tool.FILE)
        reports[key] = tool.analyze(settings[key], data[tool.FILE])
        if key == "events" and reports[key]["status"] != "ready":
            raise ValueError("Event quality hold. Review the event-log-auditor output before publishing")
    e, f, r = (reports[key] for key in ("events", "funnel", "retention"))
    if not e["audit"] == f["audit"] == r["audit"]:
        raise ValueError("Use the same event cutoff in all three analyses")
    labels = {s["step"] for s in f["stages"]} | {r["entry"], r["return_event"]}
    if not labels <= e["counts"].keys():
        raise ValueError("Analysis requests an undeclared event")
    a = e["audit"]
    stages = [s["reached"] for s in f["stages"]]
    if (a["rows"] != a["retries"] + a["excluded"] + sum(e["counts"].values())
            or stages != sorted(stages, reverse=True)
            or stages[0] + f["pending"] + f["no_entry"] != a["users"]
            or sum(c["size"] for c in r["cohorts"]) + r["no_entry"] != a["users"]):
        raise ValueError("Event totals do not reconcile")
    return reports


def percent(v):
    return "—" if v is None else f"{v:.1%}"


def money(n):
    return f"{'-' if n < 0 else ''}{abs(n)//100:,}.{abs(n)%100:02}"


def bar(name, fraction, value):
    return (f'<div class="bar"><span>{escape(name)}</span><i><b style="width:{(fraction or 0)*100:.4f}%">'
            f'</b></i><strong>{value}</strong></div>')


def dashboard(reports, demo):
    e, f, r, x, m = (reports[key] for key in SKILLS)
    a = e["audit"]
    last = f["stages"][-1]
    bars = "".join(bar(s["step"], s["cumulative"],
                       f'<span class="count">{s["reached"]:,}</span>'
                       f'<span class="rate">{percent(s["cumulative"])}</span>') for s in f["stages"])
    funnel = "".join(f'<tr><th>{escape(s["step"])}</th><td>{s["reached"]}</td><td>{s["lost"]}</td>'
                     f'<td>{percent(s["rate"])}</td></tr>' for s in f["stages"][1:])
    heads = "".join(f'<th>D{v["day"]}</th>' for v in r["summary"])
    weighted = "".join(f'<td>{percent(v["rate"])}<small>{v["returned"]} / {v["eligible"]}</small></td>'
                       for v in r["summary"])
    rows = ""
    for cohort in r["cohorts"]:
        n = cohort["size"]
        cells = ""
        for k in cohort["returned"]:
            if k is None:
                cells += '<td aria-label="Pending">—</td>'
            else:
                cells += (f'<td style="background:rgba(46,171,140,{k/n*.5:.3f})">'
                          f'{percent(k/n)}<small>{k} / {n}</small></td>')
        rows += f'<tr><th>{cohort["date"]}</th>{cells}</tr>'
    arms = "".join(bar(name.capitalize(), data["rate"], percent(data["rate"]))
                   for name, data in x["arms"].items())
    if x["reasons"]:
        evidence = "Review " + ", ".join(reason.replace("_", " ") for reason in x["reasons"]) + "."
    else:
        lo, hi = x["interval_pp"]
        evidence = f'Lift {x["lift_pp"]:+.2f} pp · 95% interval {lo:+.2f} to {hi:+.2f} pp.'
    changes = "".join(f'<tr><th>{key.capitalize()}</th><td>{v["accounts"]}</td>'
                      f'<td>{money(v["delta_cents"])}</td></tr>' for key,v in m["movements"].items())
    css = (ROOT / "assets/analytics.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Product review · Skill Hub</title><style>{css}</style>
<header><nav>SKILL HUB &nbsp; / &nbsp; ANALYTICS <span>{'SAMPLE DATA' if demo else 'LOCAL REVIEW'}</span></nav>
<h1>Product review</h1><p>Events before {a["until"].replace("+00:00"," UTC").replace("T"," ",1)} · Independent experiment and revenue snapshots</p>
</header><main>
<section><h2>Conversion</h2><h3>{percent(last["cumulative"])}</h3>
<p>{last["reached"]} of {f["stages"][0]["reached"]} eligible users completed within {f["window_hours"]}h. {f["pending"]} pending.</p>
<input id="mode" type="checkbox"><label for="mode"> Show user counts</label>{bars}
<details><summary>Step losses</summary><div class="scroll"><table><thead><tr><th>Step</th><th>Reached</th><th>Lost</th><th>Pass</th></tr></thead>
<tbody>{funnel}</tbody></table></div></details></section>
<section><h2>Experiment</h2><h3>{x["decision"].replace("_"," ").capitalize()}</h3>
<p>{evidence}</p>{arms}
<p>{x["n"]} of {x["planned_n"]} units · Minimum lift {x["min_lift_pp"]} percentage points (pp)</p>
<small>Check randomization and guardrails before rollout.</small></section>
<section class="wide"><h2>Return by cohort</h2>
<p>First {escape(r["entry"])} → {escape(r["return_event"])} on the indicated UTC day. A dash means pending.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Retention matrix">
<table><thead><tr><th>Entry date</th>{heads}</tr></thead><tbody><tr class="total"><th>Eligible</th>{weighted}</tr>{rows}</tbody></table></div></section>
<section><h2>Monthly recurring revenue · {m["currency"]}</h2><h3>{money(m["closing_cents"])}</h3>
<p>Opened at {money(m["opening_cents"])} · Change {money(m["closing_cents"]-m["opening_cents"])}</p>
<p>Gross retention <b>{percent(m["grr"])}</b> · Net retention <b>{percent(m["nrr"])}</b></p>
<details open><summary>Account movements</summary><div class="scroll"><table><thead><tr><th>Movement</th><th>Accounts</th><th>Change</th></tr></thead>
<tbody>{changes}</tbody></table></div></details></section>
<section><h2>Event quality</h2><h3>{a["accepted"]:,} events</h3><p>{a["rows"]} rows · {a["retries"]} retries · {a["excluded"]} outside cutoff</p>
<p>{a["users"]} distinct users · Longest gap {e["gap"]["hours"]:.2f}h</p>
<div class="scroll"><table><thead><tr><th>Event</th><th>Count</th></tr></thead><tbody>
{''.join(f'<tr><th>{escape(k)}</th><td>{v}</td></tr>' for k,v in e["counts"].items())}
</tbody></table></div></section></main></html>"""


def build(folder, output, demo=False):
    reports = review(folder)
    html = dashboard(reports, demo)
    output.mkdir()
    (output / "report.json").write_text(json.dumps(reports, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init", type=Path, help="Create an editable sample directory and exit")
    parser.add_argument("--inputs", type=Path, help="Directory from --init with your exports")
    parser.add_argument("--out", type=Path, help="New directory for report.json and index.html")
    args = parser.parse_args()
    try:
        if args.init:
            if args.inputs or args.out:
                parser.error("Use --init on its own")
            sample(args.init)
        elif not args.out:
            parser.error("Specify --init or --out")
        elif args.inputs:
            build(args.inputs, args.out)
        else:
            with TemporaryDirectory() as tmp:
                folder = Path(tmp) / "sample"
                sample(folder)
                build(folder, args.out, True)
    except (OSError, ValueError, csv.Error, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

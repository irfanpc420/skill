# Web Vitals Analyst

Analyze real user monitoring exports for Core Web Vitals, separate missing interactions from measured zeros and identify poorly sampled page segments.

> $web-vitals-analyst Measure p75 LCP, INP and CLS by page and device class.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply `vital_samples` with unique `id`, `page`, `device` and optional numeric `lcp_ms`, `inp_ms`, `cls`. Missing or null means unknown. Use raw CLS units. Set `min_samples` per metric per segment.

The good thresholds are inclusive at 2500 ms, 200 ms and 0.1. Poor starts above 4000 ms, 500 ms and 0.25. Treat sparse rows as insufficient even if their observed values are fast. Consult the [field metrics reference](https://web.dev/articles/vitals) before changing policy.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

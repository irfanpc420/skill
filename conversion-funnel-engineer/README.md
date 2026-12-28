# Conversion Funnel Engineer

Measure ordered user conversion, diagnose stage losses and completion latency, and handle reversed, retried and incomplete paths within a fixed elapsed window.

[Agent workflow](SKILL.md) · [Try the exercise](SKILL.md#local-exercise)

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../events.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/events.csv) first. Use `id,user,at,event`. Keep IDs as strings. A globally unique event ID can repeat only with the same user, UTC instant and event. Use timestamps like `2026-04-02T09:10:00+06:00`. Set `until` to an exclusive instant. Future rows are validated and counted separately. Check `audit` for ties and input order before interpreting the results.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Sample check

Baseline counts are 120, 96, 64 and 44. Activation loses 32. One hour makes the late visitor eligible. Seven of 121 qualify as finishers because publishes must occur before minute 60.

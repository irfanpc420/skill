# Android Startup Engineer

Investigate Android cold, warm or hot startup regressions from AndroidX Macrobenchmark JSON and correlate results with Perfetto traces.

> $android-startup-engineer Compare matched startup runs, isolate the slow launch phase and verify one code change on the same device.

## Try it locally

Use Python 3.10+ with the standard library. On Windows replace `python3` with `py -3`. Run from this directory.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Choose one exact name, className and params in selection. The embedded reports use AndroidX benchmark structure. For exported files keep selection and max_increase_ms in case.json and pass --reports before.json after.json. The metric defaults to timeToInitialDisplayMs. The tool compares raw runs, reports the median, median absolute deviation and nearest-rank p90, and holds if the device or fingerprint is missing or differs, or either side has fewer than five runs.

The example rises from 436 ms to 485 ms against a 25 ms allowance. The decision uses the median only. The p90 needs manual review. Matching build metadata cannot prove equivalent thermal or compilation state.

A successful exit indicates a completed analysis. Inspect the JSON findings before making a decision.

## Install

Copy this complete folder to `~/.agents/skills/android-startup-engineer` or the active Hermes profile's skills directory and start a fresh session.

[Agent workflow](SKILL.md) · [Input](examples/case.json) · [Source](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

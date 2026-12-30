# Forecast Backtest Analyst

Backtest matched nonnegative demand forecasts against a baseline, measuring weighted absolute percentage error, bias and time leakage.

> $forecast-backtest-analyst Check forecast leakage and compare errors by horizon.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Every `forecast_rows` item contains `series`, `origin`, `cutoff`, `target`, `actual`, `baseline` and `candidate`. Use integer time buckets and nonnegative integer quantities. Repeated forecasts for a target across different origins must agree on actual demand.

WAPE is total absolute error divided by total actual volume. MAE and bias are in demand units. Rows are forecast decisions, so a target predicted at multiple horizons contributes multiple times. This comparison cannot detect leaked features inside a training pipeline.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

---
name: forecast-backtest-analyst
description: "Backtest matched nonnegative demand forecasts against a baseline, measuring weighted absolute percentage error, bias and time leakage."
---

# Forecast Backtest Analyst

Use predictions saved at the original decision time. Require the training cutoff to precede the target and stay at or before the forecast origin. Align candidate, baseline and observed demand on the same target.

Report error by horizon before pooling. Positive bias means overforecast. A zero-demand slice has no percentage denominator. Review absolute error there. Retain the previous model when important horizons deteriorate.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).

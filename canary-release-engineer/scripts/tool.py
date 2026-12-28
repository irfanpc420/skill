"""Evaluate paired nonoverlapping rollout windows against a reliability policy."""
import math


def fraction(x):
    if type(x) not in (int, float) or not 0 <= x <= 1:
        raise ValueError("Expected a fraction")
    return x


def positive(x):
    if type(x) is not int or x < 1:
        raise ValueError("Expected a positive integer")
    return x


def rate(group):
    n, bad = group["requests"], group["errors"]
    if type(n) is not int or type(bad) is not int or not 0 <= bad <= n:
        raise ValueError("Bad request counts")
    if not n:
        return None
    p, z = bad/n, 1.96
    center = p + z*z/(2*n)
    radius = z * math.sqrt((p*(1-p) + z*z/(4*n))/n)
    scale = 1 + z*z/n
    return dict(observed=p, lower=max(0, (center-radius)/scale),
                upper=min(1, (center+radius)/scale))


def run(case):
    policy = case["policy"]
    minimum = positive(policy["min_requests"])
    streak = positive(policy["consecutive"])
    cap = fraction(policy["max_error_rate"])
    gap = fraction(policy["max_increase"])
    windows = case["windows"]
    if not isinstance(windows, list) or not windows:
        raise ValueError("Expected windows")
    last, rows, clear, alarm = None, [], 0, 0
    stop = None
    for window in windows:
        start, end = window["start"], window["end"]
        if (type(start) is not int or type(end) is not int or start >= end
                or last is not None and start < last):
            raise ValueError("Use ordered, disjoint time intervals")
        gap_before = 0 if last is None else start-last
        if start != last:
            clear = alarm = 0
        last = end
        a, b = window["control"], window["candidate"]
        control, trial = rate(a), rate(b)
        if min(a["requests"], b["requests"]) < minimum:
            state = "low_traffic"
        elif trial["lower"] > cap or trial["lower"] - control["upper"] > gap:
            state = "breach"
        elif trial["upper"] <= cap and trial["upper"] - control["lower"] <= gap:
            state = "clear"
        else:
            state = "uncertain"
        clear = clear + 1 if state == "clear" else 0
        alarm = alarm + 1 if state == "breach" else 0
        if alarm >= streak and stop is None:
            stop = end
        rows.append(dict(gap_before=gap_before, clear_streak=clear, breach_streak=alarm,
                         observed_delta=trial["observed"]-control["observed"] if trial and control else None,
                         end=end, control=control, candidate=trial, state=state))
    return dict(windows=rows, first_stop_at=stop,
                recommendation="rollback_review" if stop is not None else
                ("advance_review" if clear >= streak else "hold"))


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input")
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected an object")
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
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
    main()

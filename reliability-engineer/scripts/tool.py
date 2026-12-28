"""Calculate request-based SLO consumption from sanitized observations."""
import math
from fractions import Fraction


def run(case):
    target, limit, events = case["target"], case["limit_ms"], case["events"]
    if not events or not 0 < target < 1 or not math.isfinite(limit) or limit <= 0:
        raise ValueError("Invalid objective or no events")
    groups = {}
    for name, duration, status in events:
        if (not isinstance(name, str) or not name or type(status) is not int or
                not 100 <= status <= 599 or type(duration) not in (int,float) or
                not math.isfinite(duration) or duration < 0):
            raise ValueError("Invalid observation")
        groups.setdefault(name, []).append((duration, status))
    def summarize(rows):
        times = sorted(t for t, _ in rows)
        n = len(rows)
        bad = sum(t > limit or s >= 500 for t,s in rows)
        allowed = int(n * (1 - Fraction(str(target))))
        needed = max(0, math.ceil(bad/(1-Fraction(str(target)))) - n)
        return dict(clean_requests_needed=needed, allowed_bad=allowed, remaining_bad=allowed-bad, met=bad <= allowed,
                    p99_ms=times[math.ceil(n*.99)-1], requests=n, slow=sum(t > limit for t in times),
                    server_errors=sum(s >= 500 for _,s in rows), bad=bad,
                    p95_ms=times[math.ceil(n*.95)-1],
                    burn=round(bad/n/(1-target),4))
    ordered = sorted(((name,summarize(rows)) for name,rows in groups.items()),
                     key=lambda item:(-item[1]["bad"],item[0]))
    return {"total":summarize([r for rows in groups.values() for r in rows]),
            "operations":dict(ordered)}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

"""Explain request latency across overlapping spans."""
from graphlib import TopologicalSorter
import math


def run(case):
    spans, children = {}, {}
    for s in case["spans"]:
        key, parent = s["id"], s["parent"]
        if (not isinstance(key, str) or not key or key in spans
                or (parent is not None and (not isinstance(parent, str) or not parent))):
            raise ValueError("Invalid span identity")
        start, end = s["start"], s["end"]
        if any(type(t) not in (int, float) or not math.isfinite(t)
               for t in (start, end)) or end < start:
            raise ValueError("Check span timestamps")
        spans[key] = s
        children.setdefault(parent, []).append(key)
    if not spans:
        raise ValueError("Empty trace")
    graph = {k: children.get(k, []) for k in spans}
    TopologicalSorter(graph).prepare()
    detached, clipped, output = [], [], []
    for key, s in spans.items():
        if s["parent"] is not None and s["parent"] not in spans:
            detached.append(key)
        a, b = s["start"], s["end"]
        intervals = []
        for child in graph[key]:
            x, y = spans[child]["start"], spans[child]["end"]
            if x < a or y > b:
                clipped.append(child)
            if min(b, y) > max(a, x):
                intervals.append((max(a, x), min(b, y)))
        cursor, covered, gaps = a, 0, []
        for x, y in sorted(intervals):
            if x > cursor:
                gaps.append([cursor, x])
            covered += max(0, y - max(x, cursor))
            cursor = max(cursor, y)
        if cursor < b:
            gaps.append([cursor, b])
        events = sorted((t, step) for x, y in intervals for t, step in ((x, 1), (y, -1)))
        peak = active = overlap = 0
        previous = a
        for t, step in events:
            if active >= 2:
                overlap += t-previous
            active += step
            peak = max(active, peak)
            previous = t
        output.append({"parallel_ms": overlap, "peak_children": peak, "gaps_ms": gaps, "id": key, "name": s["name"], "duration_ms": b-a,
                       "covered_ms": covered, "uncovered_ms": max(0, b-a-covered)})
    return {"spans": output, "orphans": sorted(detached), "clipped": sorted(clipped),
            "roots": sorted(children.get(None, []))}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

"""Inspect PostgreSQL plans for costly estimation errors."""
import math


def number(obj, key):
    x = obj.get(key)
    if x is not None and (type(x) not in (int, float) or not math.isfinite(x) or x < 0):
        raise ValueError("Invalid " + key)
    return x


def run(case):
    doc = case["plan"]
    if not isinstance(doc, list) or len(doc) != 1:
        raise ValueError("Expected one statement in FORMAT JSON")
    stack = [("0", doc[0]["Plan"])]
    rows = []
    while stack:
        path, node = stack.pop()
        estimate = number(node, "Plan Rows")
        actual = number(node, "Actual Rows")
        loops = number(node, "Actual Loops")
        runtime = number(node, "Actual Total Time")
        row = {"path": path, "node": node["Node Type"], "loops": loops,
               "inclusive_ms": runtime * loops if runtime is not None and loops else None,
               "temp_blocks_read": number(node, "Temp Read Blocks"),
               "temp_blocks_written": number(node, "Temp Written Blocks"),
               "factor": None, "estimate": "unknown"}
        if loops and actual is not None and estimate is not None:
            row["estimate"] = ("low" if actual > estimate else
                               "high" if actual < estimate else "matched")
            if min(actual, estimate) > 0:
                row["factor"] = round(max(actual, estimate) / min(actual, estimate), 3)
            elif actual != estimate:
                row["zero_mismatch"] = True
        hits, reads = (number(node, "Shared " + key + " Blocks") for key in ("Hit", "Read"))
        row["shared_hit_fraction"] = (hits/(hits+reads) if hits is not None and reads is not None
                                      and hits+reads else None)
        row["shared_reads"] = reads
        row["rows_across_loops"] = actual*loops if actual is not None and loops else None
        rows.append(row)
        children = node.get("Plans", [])
        for index in reversed(range(len(children))):
            stack.append((f"{path}.{index}", children[index]))
    return {"nodes": rows, "check_first": [r["path"] for r in rows
            if r.get("zero_mismatch") or (r["factor"] or 0) >= 10]}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, nargs="?")
    parser.add_argument("--files", type=Path, nargs=1, metavar="SOURCE")
    args = parser.parse_args()
    try:
        if bool(args.case) == bool(args.files):
            parser.error("Choose a JSON case or --files")
        if args.files:
            case = {}
            for field, source in zip(["plan"], args.files):
                raw = source.read_text(encoding="utf-8-sig")
                case[field] = json.loads(raw)
        else:
            case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

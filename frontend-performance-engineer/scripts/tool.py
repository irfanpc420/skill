"""Measure per-type transfer budgets from HAR captures."""
def category(mime):
    key = mime.partition(";")[0].strip().lower()
    if key in {"text/javascript", "application/javascript", "application/x-javascript",
               "application/ecmascript", "text/ecmascript"}:
        return "script"
    if key.startswith("image/"):
        return "image"
    if key.startswith("font/") or key in {"application/font-woff", "application/font-woff2"}:
        return "font"
    if key.endswith("+json") or key == "application/json":
        return "json"
    return {"text/html": "html", "text/css": "style"}.get(key, "other")


def run(case):
    log = case["har"]["log"] if "har" in case else case["log"]
    if not isinstance(log["entries"], list) or not log["entries"]:
        raise ValueError("Expected nonempty HAR entries")
    buckets = {k: {"known_bytes": 0, "unknown": 0, "requests": 0}
               for k in ("script", "image", "font", "html", "style", "json", "other", "total")}
    largest = []
    for index, entry in enumerate(log["entries"], 1):
        response = entry["response"]
        n = response.get("bodySize", -1)
        if type(n) is not int or n < -1:
            raise ValueError("Invalid HAR bodySize")
        group = category(response.get("content", {}).get("mimeType", ""))
        if n >= 0:
            largest.append({"entry": index, "category": group, "bytes": n})
        for name in (group, "total"):
            row = buckets[name]
            row["requests"] += 1
            row["known_bytes"] += max(n, 0)
            row["unknown"] += n < 0
    verdicts = {}
    for key, limit in case.get("budgets", {}).items():
        if key not in buckets or type(limit) is not int or limit < 0:
            raise ValueError("Use a known category and a nonnegative byte cap")
        row = buckets[key]
        verdicts[key] = ("over" if row["known_bytes"] > limit else
                         "incomplete" if row["unknown"] else "within")
    request_verdicts = {}
    for key, cap in case.get("max_requests", {}).items():
        if key not in buckets or type(cap) is not int or cap < 0:
            raise ValueError("Use a known category and a nonnegative request cap")
        request_verdicts[key] = "over" if buckets[key]["requests"] > cap else "within"
    largest.sort(key=lambda row: -row["bytes"])
    return {"request_budgets": request_verdicts, "largest_known": largest[:5], "buckets": buckets, "budgets": verdicts}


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
            for field, source in zip(["har"], args.files):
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

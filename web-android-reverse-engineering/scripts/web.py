"""Offline source map position lookup and aggregate HAR timing."""
import math
from collections import Counter
from urllib.parse import urlsplit

DIGITS = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")}


def vlq(segment):
    number = shift = 0
    for char in segment:
        digit = DIGITS[char]
        number |= (digit & 31) << shift
        if digit < 32:
            yield -(number >> 1) if number & 1 else number >> 1
            number = shift = 0
        else:
            shift += 5
            if shift > 35:
                raise ValueError("oversized VLQ")
    if shift:
        raise ValueError("unfinished VLQ")


def lookup(data, line, column):
    """Input/output lines start at 1, columns at 0. Use preceding segment on that line."""
    if data.get("version") == 3 and "sections" in data:
        return indexed_lookup(data, line, column)
    if (data.get("version") != 3 or line < 1 or column < 0
            or not isinstance(data["sources"], list)):
        raise ValueError("expected regular v3 map and valid position")
    src = original_line = original_col = symbol = 0
    for n, row in enumerate(data["mappings"].split(";"), 1):
        generated = 0
        match = None
        for encoded in row.split(",") if row else ():
            fields = list(vlq(encoded))
            if len(fields) not in (1, 4, 5) or fields[0] < 0:
                raise ValueError("invalid segment")
            generated += fields[0]
            if n == line and generated > column:
                break
            if len(fields) == 1:
                match = None
                continue
            src += fields[1]
            original_line += fields[2]
            original_col += fields[3]
            if not 0 <= src < len(data["sources"]) or min(original_line, original_col) < 0:
                raise ValueError("invalid original position")
            if len(fields) == 5:
                symbol += fields[4]
                if not 0 <= symbol < len(data["names"]):
                    raise ValueError("invalid name index")
            if n == line:
                path = data["sources"][src]
                leaf = urlsplit(path.replace("\\", "/")).path.split("/")[-1] if path else None
                match = dict(source_index=src, source_file=leaf, original_line=original_line + 1,
                             original_column=original_col, generated_segment=generated,
                             exact=generated == column)
        if n == line:
            return {"position": match}
    return {"position": None}


def indexed_lookup(data, line, column):
    """Resolve one level of embedded maps without fetching external sources."""
    if line < 1 or column < 0 or "mappings" in data or not isinstance(data["sections"], list):
        raise ValueError("invalid indexed map")
    chosen = None
    last = (-1, -1)
    for i, item in enumerate(data["sections"]):
        offset = (item["offset"]["line"], item["offset"]["column"])
        if (any(type(x) is not int or x < 0 for x in offset) or offset <= last
                or "url" in item or "sections" in item["map"]):
            raise ValueError("expected ordered inline sections")
        last = offset
        if offset <= (line - 1, column):
            chosen = i, item["map"], offset
    if chosen is None:
        return {"position": None}
    index, inner, (row, col) = chosen
    shift = col if line - 1 == row else 0
    match = lookup(inner, line - row, column - shift)["position"]
    if match:
        match["section_index"] = index
        match["generated_segment"] += shift
    return {"position": match}


def summary(data):
    rows = data["log"]["entries"]
    if not isinstance(rows, list):
        raise ValueError("missing entries")
    groups = Counter()
    status = Counter()
    timings = []
    distributions = {}
    phases = {name: [] for name in ("blocked", "dns", "connect", "send", "wait", "receive")}
    sizes = 0
    known = 0
    for row in rows:
        response = row["response"]
        code = response["status"]
        status[f"{code // 100}xx" if type(code) is int and 100 <= code < 600 else "other"] += 1
        mime = response.get("content", {}).get("mimeType", "").split(";")[0].lower()
        group = mime.split("/")[0]
        if "javascript" in mime:
            group = "script"
        elif "json" in mime:
            group = "json"
        elif mime == "text/css":
            group = "style"
        elif group not in ("image", "text", "font", "video", "audio"):
            group = "other"
        groups[group] += 1
        for name, samples in phases.items():
            duration = row.get("timings", {}).get(name)
            if type(duration) in (int, float) and math.isfinite(duration) and duration >= 0:
                samples.append(duration)
        value = row.get("time")
        if type(value) in (int, float) and math.isfinite(value) and value >= 0:
            timings.append(value)
            distributions.setdefault(group, []).append(value)
        size = response.get("bodySize")
        if type(size) is int and size >= 0:
            sizes += size
            known += 1
    timings.sort()
    def percentile(p):
        return timings[math.ceil(p * len(timings)) - 1] if timings else None
    breakdown = {k: {"known": len(v), "p95_ms": sorted(v)[math.ceil(.95*len(v))-1] if v else None}
                 for k, v in phases.items()}
    by_type = {}
    for kind, count in groups.items():
        series = sorted(distributions.get(kind, []))
        by_type[kind] = dict(unknown=count-len(series), timed=len(series),
                             p95_ms=series[math.ceil(.95*len(series))-1] if series else None)
    return dict(timing_by_type=by_type, phases=breakdown, entries=len(rows), types=dict(groups), status_classes=dict(status),
                known_body_bytes=sizes, known_body_count=known, timed=len(timings),
                p50_ms=percentile(.50), p95_ms=percentile(.95))

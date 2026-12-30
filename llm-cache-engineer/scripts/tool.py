"""Measure observed prompt cache reuse by resolved model and provider."""


def count(n):
    if type(n) is not int or n < 0:
        raise ValueError("Expected a nonnegative token count")
    return n


def totals(rows):
    # A single Orion turn may combine covered and unknown provider calls.
    rows = [(r[0], r[1], r[2] if len(r) > 2 else r[0] if r[1] is not None else 0)
            for r in rows]
    measured = [(covered, c) for _, c, covered in rows if c is not None]
    denominator = sum(p for p, _ in measured)
    cached = sum(c for _, c in measured)
    volume = sum(p for p, _, _ in rows)
    unknown = volume - denominator
    return dict(token_coverage=denominator/volume if volume else None,
                reuse_bounds=[cached/volume, (cached+unknown)/volume] if volume else None,
                requests=len(rows), prompt_tokens=sum(p for p, _, _ in rows),
                unknown_prompt_tokens=unknown, measured_requests=len(measured), unknown_requests=len(rows)-len(measured),
                measured_prompt_tokens=denominator, cached_tokens=cached,
                measured_hit_requests=sum(c > 0 for _, c in measured),
                reuse_fraction=cached/denominator if denominator else None)


def run(case):
    rows = case["responses"] if "responses" in case else [case]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Need at least one completed response")
    groups, all_rows, previous, changes = {}, [], {}, []
    for i, row in enumerate(rows, 1):
        model, provider = row.get("model"), row.get("provider")
        session = row.get("session")
        prefix = row.get("prefix_id")
        for v in (model, provider, session, prefix):
            if v is not None and (not isinstance(v, str) or not v.strip()):
                raise ValueError("Invalid metadata")
        usage = row["usage"]
        prompt = count(usage["prompt_tokens"])
        details = usage.get("prompt_tokens_details")
        cached = None if details is None else details.get("cached_tokens")
        covered = count(usage.get("covered_prompt_tokens", prompt if cached is not None else 0))
        if covered > prompt or (cached is None and covered):
            raise ValueError("Coverage needs reported cache data and cannot exceed prompt")
        if cached is not None and count(cached) > covered:
            raise ValueError("Cached count exceeds prompt coverage")
        key = model, provider
        groups.setdefault(key, []).append((prompt, cached, covered))
        all_rows.append((prompt, cached, covered))
        if session:
            current = model, provider, prefix
            if session in previous:
                changed = [label for label, a, b in zip(("model", "provider", "prefix"),
                           previous[session], current) if a and b and a != b]
                if changed:
                    changes.append(dict(response=i, changed=changed))
            previous[session] = current
    return dict(total=totals(all_rows), changes=changes,
                routes=[dict(model=m, provider=p, **totals(items))
                        for (m, p), items in groups.items()])


def orion_log(lines):
    """Parse only turn metering records, ignoring chat IDs and unrelated text."""
    import re

    records = []
    pattern = re.compile(r"^(?:orion: )?\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2} app: chat -?\d+: turn usage (.+)$")
    for index, line in enumerate(lines, 1):
        match = pattern.match(line)
        if not match:
            continue
        fields = {}
        for key, val in re.findall(r"(?:^|\s)([a-z_]+)=(\S+)", match[1]):
            if key in fields:
                raise ValueError(f"Duplicate usage field at line {index}")
            fields[key] = val

        def integer(key):
            raw = fields.get(key, "")
            if not raw.isascii() or not raw.isdecimal() or len(raw) > 18:
                raise ValueError(f"Check {key} at line {index}")
            return int(raw)

        usage = {"prompt_tokens": integer("prompt")}
        split = fields.get("cache_reported", "0")
        if split not in ("0", "1"):
            raise ValueError(f"Check cache_reported at line {index}")
        coverage = {integer(k) for k in ("cache_prompt","cache_covered") if k in fields}
        if len(coverage) > 1:
            raise ValueError(f"Conflicting coverage at line {index}")
        if coverage:
            usage["covered_prompt_tokens"] = coverage.pop()
        if split == "1":
            usage["prompt_tokens_details"] = {"cached_tokens": integer("cached")}
        records.append(dict(usage=usage, model=fields.get("model"), provider=fields.get("provider")))
    if not records:
        raise ValueError("No timestamped Orion turn usage lines")
    return {"responses": records}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input")
    parser.add_argument("--orion-log", action="store_true", help="Read timestamped Orion turn usage lines")
    args = parser.parse_args()
    try:
        with args.case.open(encoding="utf-8-sig") as source:
            case = orion_log(source) if args.orion_log else json.load(source)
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

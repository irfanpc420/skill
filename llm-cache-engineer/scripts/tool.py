"""Measure observed prompt cache reuse by resolved model and provider."""


def count(n):
    if type(n) is not int or n < 0:
        raise ValueError("Expected a nonnegative token count")
    return n


def totals(rows):
    measured = [(p, c) for p, c in rows if c is not None]
    denominator = sum(p for p, _ in measured)
    cached = sum(c for _, c in measured)
    volume = sum(p for p, _ in rows)
    unknown = volume - denominator
    return dict(token_coverage=denominator/volume if volume else None,
                reuse_bounds=[cached/volume, (cached+unknown)/volume] if volume else None,
                requests=len(rows), prompt_tokens=sum(p for p, _ in rows),
                measured_requests=len(measured), unknown_requests=len(rows)-len(measured),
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
        if cached is not None and count(cached) > prompt:
            raise ValueError("Cached count exceeds prompt")
        key = model, provider
        groups.setdefault(key, []).append((prompt, cached))
        all_rows.append((prompt, cached))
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

"""Audit named placeholders and fallback keys across locales."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and value.strip(), "Use nonempty text identifiers")
    return value


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def placeholders(text):
    from collections import Counter
    from string import Formatter

    result = Counter()
    for _, key, fmt, conv in Formatter().parse(label(text)):
        if key is not None:
            require(
                key.isidentifier() and not fmt and not conv,
                "Only simple named placeholders are supported",
            )
            result[key] += 1
    return result


def run(case):
    source, locales, parents = (
        case["source_strings"],
        case["locales"],
        case["fallbacks"],
    )
    require(
        source and locales and parents.keys() <= locales.keys(),
        "Check source, locale and fallback names",
    )
    expected = {label(k): placeholders(v) for k, v in source.items()}
    report = {}
    for locale in locales:
        chain = []
        current = label(locale)
        while current is not None:
            require(
                current in locales and current not in chain, "Unknown or cyclic parent"
            )
            chain.append(current)
            current = parents.get(current)
        missing, bad, inherited = [], [], {}
        for key, required in expected.items():
            origin = next((s for s in chain if key in locales[s]), None)
            if origin is None:
                missing.append(key)
                continue
            if origin != locale:
                inherited[key] = origin
            text = locales[origin][key]
            if (
                not isinstance(text, str)
                or not text.strip()
                or placeholders(text) != required
            ):
                bad.append(key)
        report[locale] = dict(
            missing=missing,
            mismatch=bad,
            inherited=inherited,
            extra=sorted(locales[locale].keys() - source.keys()),
        )
    return dict(
        hold=any(r["missing"] or r["mismatch"] for r in report.values()), locales=report
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input, up to 8 MiB")
    args = parser.parse_args()
    try:
        with args.case.open("rb") as source:
            raw = source.read(8388609)
        require(len(raw) <= 8388608, "Input exceeds 8 MiB")
        data = json.loads(
            raw.decode("utf-8-sig"),
            object_pairs_hook=distinct,
            parse_constant=invalid_number,
        )
        require(isinstance(data, dict), "Expected an object")
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except KeyError as exc:
        parser.error(f"Missing field {exc}")
    except (TypeError, IndexError, AttributeError, OverflowError, RecursionError):
        parser.error("Invalid field type, size or nesting. Check examples/case.json")
    except (OSError, ValueError) as exc:
        parser.error("".join(c if c.isprintable() else " " for c in str(exc))[:220])


if __name__ == "__main__":
    main()

"""Compare literal code and arithmetic across rendered messages."""

from html.parser import HTMLParser
import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, name, minimum=0):
    require(
        type(value) is int and value >= minimum,
        f"{name} must be an integer >= {minimum}",
    )
    return value


def rows(value):
    require(isinstance(value, list) and value, "Expected a nonempty list")
    return value


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


class Message(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.text, self.errors = [], [], set()

    def handle_starttag(self, tag, attrs):
        if tag not in "b strong i em u s a pre code".split():
            self.errors.add("unsupported_tag")
        if "code" in self.stack or ("pre" in self.stack and tag != "code"):
            self.errors.add("markup_in_code")
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            self.errors.add("unbalanced")

    def handle_data(self, text):
        self.text.append(text)

    def handle_comment(self, data):
        self.errors.add("unsupported_comment")


def run(case):
    mode = case["surface"]
    require(mode in ("cli", "telegram"), "Choose cli or telegram")
    limit = number(case.get("limit_utf16", 4096), "limit_utf16", 1)
    visible, details = [], []
    for index, chunk in enumerate(rows(case["chunks"]), 1):
        require(isinstance(chunk, str), "Each chunk must be text")
        parser = Message()
        if mode == "telegram":
            parser.feed(chunk)
            parser.close()
            if parser.stack:
                parser.errors.add("unbalanced")
            chunk = "".join(parser.text)
        size = len(chunk.encode("utf-16-le")) // 2
        if mode == "telegram" and size > limit:
            parser.errors.add("over_limit")
        details.append(dict(part=index, units=size, errors=sorted(parser.errors)))
        visible.append(chunk)
    text, offset, missing = "".join(visible), 0, []
    for i, literal in enumerate(rows(case["literal_checks"]), 1):
        require(isinstance(literal, str) and literal, "Expected nonempty literal text")
        pos = text.find(literal, offset)
        if pos < 0:
            missing.append(i)
        else:
            offset = pos + len(literal)
    return dict(
        hold=bool(missing or any(c["errors"] for c in details)),
        missing_or_reordered=missing,
        chunks=details,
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

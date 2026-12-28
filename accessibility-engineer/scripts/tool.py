"""Trace label and ARIA relationships in local HTML."""
from html.parser import HTMLParser


class Relationships(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = {}
        self.references = []
        self.issues = []

    def issue(self, rule, line):
        self.issues.append({"rule": rule, "line": line})

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        line = self.getpos()[0]
        key = values.get("id")
        if key:
            if key in self.ids:
                self.issue("duplicate_id", line)
            self.ids.setdefault(key, (tag, (values.get("type") or "").lower()))
        if tag == "img" and "alt" not in values:
            self.issue("missing_alt", line)
        if tag == "label" and "for" in values:
            self.references.append(("for", values["for"], line))
        for attr in ("aria-owns", "aria-flowto", "aria-labelledby", "aria-describedby", "aria-controls",
                     "aria-errormessage", "aria-activedescendant", "aria-details"):
            if attr in values:
                tokens = (values[attr] or "").split()
                if len(tokens) != len(set(tokens)):
                    self.issue("duplicate_reference_" + attr, line)
                if attr == "aria-activedescendant" and len(tokens) > 1:
                    self.issue("multiple_active_descendants", line)
                if attr == "aria-owns" and key in tokens:
                    self.issue("self_ownership", line)
                for ref in tokens or [""]:
                    self.references.append((attr, ref, line))
        if "tabindex" in values:
            try:
                if int(values["tabindex"] or "") > 0:
                    self.issue("positive_tabindex", line)
            except ValueError:
                self.issue("invalid_tabindex", line)


def run(case):
    report = Relationships()
    report.feed(case["html"])
    report.close()
    for attr, target, line in report.references:
        if target not in report.ids:
            report.issue("unresolved_" + attr, line)
        elif attr == "for":
            tag, kind = report.ids[target]
            labelable = {"button", "input", "meter", "output", "progress", "select", "textarea"}
            if (tag not in labelable and "-" not in tag) or (tag == "input" and kind == "hidden"):
                report.issue("non_labelable_target", line)
    return {"issues": sorted(report.issues, key=lambda x: (x["line"], x["rule"])),
            "references": len(report.references), "unique_ids": len(report.ids)}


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
            for field, source in zip(["html"], args.files):
                raw = source.read_text(encoding="utf-8-sig")
                case[field] = raw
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

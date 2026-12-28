"""Review npm lockfiles without installing dependencies."""
def inventory(doc):
    if doc["lockfileVersion"] not in (2, 3) or not isinstance(doc["packages"], dict):
        raise ValueError("Expected an npm v2 or v3 lockfile")
    rows = {}
    for path, meta in doc["packages"].items():
        if not path or "node_modules/" not in path:
            continue
        if not isinstance(meta, dict):
            raise ValueError("Invalid package metadata")
        rows[path] = meta
    return rows


def run(case):
    a, b = inventory(case["before"]), inventory(case["after"])
    provenance = []
    changed, hooks, copies = [], [], {}
    fields = ("name", "version", "integrity", "resolved", "hasInstallScript", "link",
              "dev", "optional", "dependencies", "peerDependencies", "optionalDependencies")
    for path, row in sorted(b.items()):
        old = a.get(path, {})
        if row.get("hasInstallScript") and (not old.get("hasInstallScript")
                or any(old.get(k) != row.get(k) for k in ("version", "integrity", "resolved"))):
            hooks.append(path)
        if path in a:
            if old.get("integrity") and not row.get("integrity"):
                provenance.append([path, "integrity_removed"])
            if old.get("version") and old.get("version") == row.get("version") and any(
                    old.get(k) != row.get(k) for k in ("resolved", "integrity")):
                provenance.append([path, "same_version_source_change"])
            reasons = [key for key in fields if old.get(key) != row.get(key)]
            if reasons:
                changed.append({"path": path, "fields": reasons, "before": old.get("version"),
                                "after": row.get("version")})
        name = row.get("name") or path.rsplit("node_modules/", 1)[-1]
        if row.get("version") and not row.get("link"):
            copies.setdefault(name, set()).add(row["version"])
    return {"source_review": provenance, "added": sorted(b.keys()-a.keys()), "removed": sorted(a.keys()-b.keys()),
            "changed": changed, "review_install_scripts": hooks,
            "multiple_versions": {k: sorted(v) for k, v in copies.items() if len(v) > 1}}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, nargs="?")
    parser.add_argument("--files", type=Path, nargs=2, metavar="SOURCE")
    args = parser.parse_args()
    try:
        if bool(args.case) == bool(args.files):
            parser.error("Choose a JSON case or --files")
        if args.files:
            case = {}
            for field, source in zip(["before","after"], args.files):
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

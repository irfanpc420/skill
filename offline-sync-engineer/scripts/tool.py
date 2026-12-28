"""Reconcile concurrent edits without losing deletions."""
import json

MISSING = object()


def same(a, b):
    if a is MISSING or b is MISSING:
        return a is b
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)


def run(case):
    docs = [case[name] for name in ("base", "local", "remote")]
    if not all(isinstance(x, dict) for x in docs):
        raise ValueError("Use JSON objects for record snapshots")
    conflicts = []
    decisions = case.get("resolutions", {})
    used = set()
    if not isinstance(decisions, dict) or any(v not in ("local", "remote") for v in decisions.values()):
        raise ValueError("Use local or remote per conflicting pointer")

    def merge(base, local, remote, path):
        if same(local, remote) or same(remote, base):
            return local
        if same(local, base):
            return remote
        if all(isinstance(x, dict) for x in (base, local, remote)):
            result = {}
            for key in sorted(base.keys() | local.keys() | remote.keys()):
                pointer = path + "/" + key.replace("~", "~0").replace("/", "~1")
                value = merge(base.get(key, MISSING), local.get(key, MISSING),
                              remote.get(key, MISSING), pointer)
                if value is not MISSING:
                    result[key] = value
            return result
        if path in decisions:
            used.add(path)
            return local if decisions[path] == "local" else remote
        conflicts.append({"path": path, "kind": "delete_vs_edit" if
                          local is MISSING or remote is MISSING else "concurrent_edit"})
        return MISSING

    document = merge(*docs, "")
    if decisions.keys()-used:
        raise ValueError("Resolution no longer matches a conflict")
    return {"resolved": sorted(used), "conflicts": conflicts, "merged": None if conflicts else document}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, nargs="?")
    parser.add_argument("--files", type=Path, nargs=3, metavar="SOURCE")
    args = parser.parse_args()
    try:
        if bool(args.case) == bool(args.files):
            parser.error("Choose a JSON case or --files")
        if args.files:
            case = {}
            for field, source in zip(["base","local","remote"], args.files):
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

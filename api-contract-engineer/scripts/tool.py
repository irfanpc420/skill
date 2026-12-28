"""Compare common OpenAPI changes from the perspective of existing callers."""
METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}


def parameters(path, op):
    # Operation parameters override path-level parameters by (in, name).
    result = {}
    for param in path.get("parameters", []) + op.get("parameters", []):
        if "$ref" in param:
            continue
        name = param["name"]
        if param["in"] == "header":
            name = name.lower()
        result[param["in"], name] = param
    return result


def run(case):
    before, after = case["before"], case["after"]
    findings = []
    for spec in (before, after):
        if not spec["openapi"].startswith("3."):
            raise ValueError("Expected OpenAPI 3")
    if before.get("components") != after.get("components"):
        findings.append(["review", "*", "component definitions changed"])
    for route, path in before["paths"].items():
        new_path = after["paths"].get(route, {})
        for method in sorted(METHODS.intersection(path)):
            label = method.upper() + " " + route
            old, new = path[method], new_path.get(method)
            if new is None:
                findings.append(["break", label, "operation removed"])
                continue
            def issue(detail, level="review"):
                findings.append([level, label, detail])
            if any(x.get("parameters") != y.get("parameters") for x, y in ((path, new_path), (old, new))):
                issue("parameters changed")
                previous = parameters(path, old)
                for key, param in sorted(parameters(new_path, new).items()):
                    prior = previous.get(key, {})
                    if param.get("required") and not prior.get("required"):
                        issue("new required parameter: " + " ".join(key), "break")
                    old_values = prior.get("schema", {}).get("enum")
                    allowed = param.get("schema", {}).get("enum")
                    if prior and allowed and (not old_values or any(v not in allowed for v in old_values)):
                        issue("narrower parameter enum: " + " ".join(key), "break")
            if old.get("security", before.get("security")) != new.get("security", after.get("security")):
                issue("authorization changed")
            for status, response in old["responses"].items():
                if status not in new["responses"]:
                    issue("response removed: " + status, "break")
                elif response != new["responses"][status]:
                    issue("response changed: " + status)
                    prev = response.get("content", {})
                    curr = new["responses"][status].get("content", {})
                    for media in sorted(prev.keys() - curr.keys()):
                        issue(f"response media missing: {status} {media}")
                    media = "application/json"
                    if media in prev and media in curr:
                        a, b = (m[media].get("schema", {}) for m in (prev, curr))
                        if all(isinstance(s, dict) and s.get("type") == "object" for s in (a, b)):
                            for field in sorted(set(a.get("required", [])) - set(b.get("required", []))):
                                issue(f"response guarantee lost: {status} {field}", "break")
            left, right = (op.get("requestBody", {}) for op in (old, new))
            if left == right:
                continue
            if right.get("required") and not left.get("required"):
                issue("request body became required", "break")
            for media in sorted(set(left.get("content", {})) - set(right.get("content", {}))):
                issue("request media removed: " + media, "break" if right.get("content") else "review")

            def schema(body):
                return body.get("content", {}).get("application/json", {}).get("schema", {})
            a, b = schema(left), schema(right)
            for key in sorted(set(b.get("required", [])) - set(a.get("required", []))):
                issue("new required input: " + key, "break")
            for key, field in a.get("properties", {}).items():
                other = b.get("properties", {}).get(key)
                if other and other.get("enum") and (not field.get("enum") or any(
                        v not in other["enum"] for v in field["enum"])):
                    issue("narrower input enum: " + key, "break")
                if not other:
                    issue("input removed or unconstrained: " + key)
                elif field.get("type") != other.get("type"):
                    issue("input type changed: " + key)
            issue("review changed request schema and media types")
    return {"findings": findings, "breaking": sum(f[0] == "break" for f in findings)}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

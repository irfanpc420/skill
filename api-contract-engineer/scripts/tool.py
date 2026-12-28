"""Compare OpenAPI 3 documents from the perspective of existing HTTP clients."""
import re
from urllib.parse import unquote

METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}


class Document:
    """Resolve only contract positions. Never follow links or interpret example data."""
    def __init__(self, spec, side):
        if not spec["openapi"].startswith("3."):
            raise ValueError("Expected OpenAPI 3")
        self.spec = spec
        self.side = side
        self.remaining = 50000

    def pointer(self, ref):
        if not isinstance(ref, str) or not ref.startswith("#/"):
            raise ValueError(f"{self.side}: bundle external references and anchors as local #/ pointers")
        node = self.spec
        try:
            if re.search(r"%(?![0-9A-Fa-f]{2})", ref):
                raise ValueError
            for token in unquote(ref[2:], errors="strict").split("/"):
                if re.search(r"~(?![01])", token):
                    raise ValueError
                token = token.replace("~1", "/").replace("~0", "~")
                if isinstance(node, list):
                    if not re.fullmatch(r"0|[1-9][0-9]*", token):
                        raise ValueError
                    token = int(token)
                node = node[token]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ValueError(f"{self.side}: invalid or missing local reference {ref[:180]!r}") from exc
        return node

    def expand(self, obj, kind, stack=(), depth=0):
        self.remaining -= 1
        if self.remaining < 0 or depth > 80:
            raise ValueError(f"{self.side}: reference expansion limit, compare smaller path groups")
        if kind == "schema" and isinstance(obj, bool):
            return {"_unsupported_boolean_schema": obj}
        if not isinstance(obj, dict):
            raise ValueError(f"{self.side}: expected an object for {kind}")
        if "$ref" in obj:
            ref = obj["$ref"]
            target = self.pointer(ref)
            if id(target) in stack:
                if kind == "schema":
                    return {"_recursive_schema": ref}
                raise ValueError(f"{self.side}: cyclic {kind} reference")
            # 3.0 ignores siblings on Reference Objects. 3.1 schema siblings
            # are conjunctive, so merging them as an override would lose rules.
            if (kind == "schema" and not self.spec["openapi"].startswith("3.0.")
                    and set(obj) - {"$ref", "description", "summary", "title"}):
                raise ValueError(f"{self.side}: review 3.1 schema $ref siblings before comparing")
            if kind == "path" and set(obj) - {"$ref", "description", "summary"}:
                raise ValueError(f"{self.side}: conflicting path reference siblings")
            return self.expand(target, kind, stack + (id(target),), depth + 1)

        def child(value, category):
            return self.expand(value, category, stack, depth+1)

        out = obj.copy()
        if kind in ("path", "operation") and "parameters" in obj:
            out["parameters"] = [child(p, "parameter") for p in obj["parameters"]]
        if kind == "path":
            for method in METHODS.intersection(obj):
                out[method] = child(obj[method], "operation")
        elif kind == "operation":
            if "requestBody" in obj:
                out["requestBody"] = child(obj["requestBody"], "body")
            out["responses"] = {code: child(v, "response") for code, v in obj["responses"].items()
                                if not code.startswith("x-")}
        elif kind in ("body", "response", "parameter"):
            if "content" in obj:
                out["content"] = {k: child(v, "media") for k, v in obj["content"].items()}
        elif kind == "schema":
            if "properties" in obj:
                out["properties"] = {k: child(v, "schema") for k, v in obj["properties"].items()}
            if "items" in obj:
                out["items"] = child(obj["items"], "schema")
        if kind in ("parameter", "media") and "schema" in obj:
            out["schema"] = child(obj["schema"], "schema")
        return out


def parameters(path, op):
    result = {}
    for param in path.get("parameters", []) + op.get("parameters", []):
        name = param["name"]
        if param["in"] == "header":
            name = name.lower()
        result[param["in"], name] = param
    return result


def narrower(old, new):
    allowed = new.get("enum")
    return allowed is not None and ("enum" not in old or any(v not in allowed for v in old["enum"]))


def compare_schema(a, b, issue, status=None, prefix=""):
    if a == b:
        return
    if any(any(k in s for k in ("_recursive_schema", "_unsupported_boolean_schema",
                                 "allOf", "anyOf", "oneOf", "not")) for s in (a, b)):
        issue("manual schema review: " + (prefix or "root"))
        if any("_recursive_schema" in s or "_unsupported_boolean_schema" in s for s in (a, b)):
            return
    left, right = (set(s.get("required", [])) for s in (a, b))
    if status is None:
        for key in sorted(right - left):
            issue("new required input: " + prefix + key, "break")
        if narrower(a, b):
            issue("narrower input enum: " + (prefix.rstrip(".") or "root"), "break")
    else:
        for key in sorted(left - right):
            issue(f"response guarantee lost: {status} {prefix}{key}", "break")
    for name, old in sorted(a.get("properties", {}).items()):
        other = b.get("properties", {}).get(name)
        if other is None:
            if status is None:
                issue("input removed or unconstrained: " + prefix + name)
            continue
        if old.get("type") != other.get("type"):
            issue(("input" if status is None else "response") + " type changed: " + prefix + name)
        if old.get("type") == other.get("type") or not (old.get("type") and other.get("type")):
            compare_schema(old, other, issue, status, prefix + name + ".")
    if "items" in a and "items" in b:
        compare_schema(a["items"], b["items"], issue, status, prefix.rstrip(".") + "[].")


def media_checks(old, new, issue, status=None):
    left, right = (v.get("content", {}) for v in (old, new))
    for media in sorted(left.keys() - right.keys()):
        if status is None:
            issue("request media removed: " + media, "break" if right else "review")
        else:
            issue(f"response media missing: {status} {media}")
    for media in sorted(left.keys() & right.keys()):
        mime = media.lower().partition(";")[0].strip()
        if mime == "application/json" or mime.endswith("+json"):
            def report(detail, level="review"):
                issue(detail if media == "application/json" else f"{detail} ({media})", level)
            compare_schema(left[media].get("schema", {}), right[media].get("schema", {}), report, status)


def run(case):
    before, after = case["before"], case["after"]
    docs = Document(before, "before"), Document(after, "after")
    findings = []
    if before.get("components") != after.get("components"):
        findings.append(["review", "*", "component definitions changed"])
    for route in before["paths"]:
        if route.startswith("x-"):
            continue
        path, new_path = (d.expand(d.spec["paths"].get(route, {}), "path") for d in docs)
        for method in sorted(METHODS.intersection(path)):
            label = method.upper() + " " + route
            old, new = path[method], new_path.get(method)
            if new is None:
                findings.append(["break", label, "operation removed"])
                continue

            def issue(detail, level="review"):
                findings.append([level, label, detail])

            previous, current = parameters(path, old), parameters(new_path, new)
            if previous != current:
                issue("parameters changed")
                for key, param in sorted(current.items()):
                    prior = previous.get(key, {})
                    if param.get("required") and not prior.get("required"):
                        issue("new required parameter: " + " ".join(key), "break")
                    if prior and narrower(prior.get("schema", {}), param.get("schema", {})):
                        issue("narrower parameter enum: " + " ".join(key), "break")
            if old.get("security", before.get("security")) != new.get("security", after.get("security")):
                issue("authorization changed")
            for status, response in old["responses"].items():
                if status not in new["responses"]:
                    issue("response removed: " + status, "break")
                elif response != new["responses"][status]:
                    issue("response changed: " + status)
                    media_checks(response, new["responses"][status], issue, status)
            left, right = (op.get("requestBody", {}) for op in (old, new))
            if left != right:
                if right.get("required") and not left.get("required"):
                    issue("request body became required", "break")
                media_checks(left, right, issue)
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

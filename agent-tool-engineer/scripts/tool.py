"""Check OpenAI-style chat tool turns offline without dispatching any calls."""
import json
import math


def same(a, b):
    # Python bool is an int subclass. JSON true cannot satisfy an enum of 1.
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    return a == b


def conforms(value, schema):
    if type(schema) is bool:
        return schema
    if not isinstance(schema, dict):
        raise ValueError("Invalid property schema")
    if "const" in schema and not same(value, schema["const"]):
        return False
    if "enum" in schema:
        if not isinstance(schema["enum"], list) or not schema["enum"]:
            raise ValueError("Expected a nonempty enum")
        if not any(same(value, option) for option in schema["enum"]):
            return False
    if any(k in schema for k in ("$ref","allOf","anyOf","oneOf","not","if")):
        raise ValueError("Resolve schema references or composition before transcript validation")
    if type(value) in (float, int):
        for key, op in (("minimum", lambda x,y: x >= y), ("maximum", lambda x,y: x <= y),
                        ("exclusiveMinimum",lambda x,y: x > y),("exclusiveMaximum",lambda x,y: x < y)):
            if key in schema and (type(schema[key]) not in (float,int) or not op(value,schema[key])):
                return False
    suffix = "Length" if isinstance(value,str) else "Items" if isinstance(value,list) else None
    if suffix:
        lo, hi = schema.get("min"+suffix,0), schema.get("max"+suffix, len(value))
        if type(lo) is not int or type(hi) is not int or lo < 0 or hi < 0:
            raise ValueError("Invalid length bound")
        if not lo <= len(value) <= hi:
            return False
    kinds = {"string": str, "number": (int, float), "integer": int, "boolean": bool,
             "array": list, "object": dict, "null": type(None)}
    kind = schema.get("type")
    if isinstance(kind, list):
        return any(conforms(value, dict(schema, type=k)) for k in kind)
    if kind is not None and (not isinstance(kind, str) or kind not in kinds):
        raise ValueError("Invalid schema type")
    if kind in kinds:
        allowed = kinds[kind]
        if type(value) not in (allowed if isinstance(allowed, tuple) else (allowed,)):
            return False
    if isinstance(value, float) and not math.isfinite(value):
        return False
    if isinstance(value, dict):
        fields = schema.get("properties", {})
        if set(schema.get("required", [])) - value.keys():
            return False
        if schema.get("additionalProperties") is False and value.keys() - fields.keys():
            return False
        return all(conforms(v, fields.get(k, schema.get("additionalProperties", {}))) for k, v in value.items())
    if isinstance(value, list):
        return all(conforms(v, schema.get("items", {})) for v in value)
    return True


def arguments(raw):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError("Duplicate key")
        return dict(items)

    def invalid(_):
        raise ValueError("Nonstandard number")

    if not isinstance(raw, str):
        raise ValueError("Arguments must be JSON text")
    value = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)
    if not isinstance(value, dict):
        raise ValueError("Expected an object")
    return value


def run(case):
    required, seen, pending, errors = {}, set(), {}, []
    schemas = {}
    for tool in case["tools"]:
        f = tool["function"]
        name = f["name"]
        keys = f.get("parameters", {}).get("required", [])
        if (tool["type"] != "function" or not isinstance(name, str) or not name
                or name in required or not isinstance(keys, list)
                or not all(isinstance(k, str) for k in keys)):
            raise ValueError("Invalid tool declaration")
        required[name] = set(keys)
        schemas[name] = f.get("parameters", {})
    rows = case["messages"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty conversation")

    def issue(position, code):
        errors.append({"message": position, "code": code})

    answered = set()
    results = 0
    for i, row in enumerate(rows, 1):
        role = row["role"]
        if role not in ("system", "developer", "assistant", "user", "tool"):
            raise ValueError("Invalid role")
        calls = row.get("tool_calls", [])
        if calls is None:
            calls = []
        if not isinstance(calls, list) or (calls and role != "assistant"):
            raise ValueError("Invalid tool turn")
        if role == "tool":
            key = row.get("tool_call_id")
            if key not in pending:
                issue(i, "duplicate_result" if key in answered else
                      ("late_result" if key in seen else "orphan_result"))
            else:
                del pending[key]
                answered.add(key)
                results += 1
            continue
        if pending:
            issue(i, "interrupted_batch")
            pending.clear()
        for call in calls:
            key, f = call.get("id"), call["function"]
            if not isinstance(key, str) or not key.strip() or call["type"] != "function":
                issue(i, "invalid_call")
                continue
            if key in seen:
                issue(i, "duplicate_id")
                continue
            seen.add(key)
            pending[key] = i
            name = f.get("name")
            if name not in required:
                issue(i, "undeclared_tool")
            try:
                obj = arguments(f.get("arguments"))
            except ValueError:
                issue(i, "invalid_arguments")
                continue
            if required.get(name, set()) - obj.keys():
                issue(i, "missing_required")
            elif name in schemas and not conforms(obj, schemas[name]):
                issue(i, "argument_schema")
    for position in pending.values():
        issue(position, "missing_result")
    return dict(valid=not errors, distinct_calls=len(seen), matched_results=results, issues=errors)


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

"""Reassemble saved Chat Completions SSE deltas. Never execute a reconstructed tool."""
import json


def strict(raw):
    def obj(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Duplicate key")
        return dict(pairs)

    def bad(_):
        raise ValueError("Nonstandard number")
    return json.loads(raw, object_pairs_hook=obj, parse_constant=bad)


def events(text):
    block = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line == "data":
            block.append("")
        elif line.startswith("data:"):
            block.append(line[5:].removeprefix(" "))
        elif not line and block:
            yield "\n".join(block)
            block = []
    if block:
        raise ValueError("Unterminated SSE event")


def index(n):
    if type(n) is not int or not 0 <= n < 256:
        raise ValueError("Invalid stream index")
    return n


def assemble(raw):
    done = False
    streams = {}
    completion = None
    for data in events(raw):
        if done:
            raise ValueError("Data after terminal marker")
        if data == "[DONE]":
            done = True
            continue
        row = strict(data)
        if "id" in row:
            cid = row["id"]
            if not isinstance(cid, str) or not cid.strip() or completion not in (None, cid):
                raise ValueError("Mixed or invalid completion IDs")
            completion = cid
        if "error" in row:
            raise ValueError("Provider error")
        for choice in row["choices"]:
            i = index(choice["index"])
            state = streams.setdefault(i, {"calls": {}, "finished": False})
            if state["finished"]:
                raise ValueError("Delta after finish")
            delta = choice["delta"]
            parts = delta.get("tool_calls")
            if parts is None:
                parts = []
            if not isinstance(parts, list):
                raise ValueError("Expected an array of tool call fragments")
            for part in parts:
                j = index(part["index"])
                entry = state["calls"].setdefault(j, {"id": "", "name": "", "arguments": ""})
                if part.get("type", "function") != "function":
                    raise ValueError("Unsupported call type")
                if part.get("id") is not None:
                    cid = part["id"]
                    if not isinstance(cid, str) or not cid.strip() or entry["id"] not in ("", cid):
                        raise ValueError("Inconsistent call ID")
                    entry["id"] = cid
                f = part.get("function", {})
                for key in ("name", "arguments"):
                    if f.get(key) is not None:
                        if not isinstance(f[key], str):
                            raise ValueError("Expected text fragments")
                        entry[key] += f[key]
            finish = choice.get("finish_reason")
            if finish is not None:
                if finish != ("tool_calls" if state["calls"] else "stop"):
                    raise ValueError("Truncated or unexpected finish")
                state["finished"] = True
    if not done or not streams or sorted(streams) != list(range(len(streams))):
        raise ValueError("Incomplete stream")
    results = []
    for i, state in sorted(streams.items()):
        calls = []
        ids = set()
        if not state["finished"]:
            raise ValueError("Missing finish")
        for j, item in sorted(state["calls"].items()):
            if j != len(calls) or not item["id"] or item["id"] in ids or not item["name"].strip():
                raise ValueError("Missing or duplicate call")
            if not isinstance(strict(item["arguments"]), dict):
                raise ValueError("Arguments must form a JSON object")
            ids.add(item["id"])
            calls.append({"id": item["id"], "type": "function",
                          "function": {"name": item["name"], "arguments": item["arguments"]}})
        results.append({"index": i, "tool_calls": calls})
    return results


def run(case):
    result = assemble(case["sse"])
    return {"choices": len(result), "calls_per_choice": [len(r["tool_calls"]) for r in result]}


def export(case, out):
    with out.open("x", encoding="utf-8") as stream:
        json.dump(assemble(case["sse"]), stream, indent=2)


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path, help="Write private reconstructed calls")
    args = parser.parse_args()
    try:
        raw = args.case.read_text(encoding="utf-8-sig")
        case = {"sse": raw} if args.case.suffix == ".sse" else strict(raw)
        result = run(case)
        if args.out:
            export(case, args.out)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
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

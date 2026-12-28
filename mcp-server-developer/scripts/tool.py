"""Replay a small, offline MCP stdio server using JSON-RPC 2.0 and protocol 2025-06-18."""
import json
import sys

VERSION = "2025-06-18"
TOOL = {"name": "measure_text", "description": "Count Unicode code points and UTF-8 bytes locally",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}},
                        "required": ["text"], "additionalProperties": False}}


TOOL["outputSchema"] = {
    "type": "object", "required": ["codepoints", "utf8_bytes"], "additionalProperties": False,
    "properties": {k: {"type": "integer", "minimum": 0} for k in ("codepoints", "utf8_bytes")}
}


class Server:
    def __init__(self):
        self.phase = "new"

    def reply(self, request):
        if not isinstance(request, dict):
            request = {}
        rid = request.get("id")
        valid_id = type(rid) in (str, int)
        base = {"jsonrpc": "2.0", "id": rid if valid_id else None}

        def error(code, message):
            return dict(base, error={"code": code, "message": message})

        method = request.get("method")
        if (request.get("jsonrpc") != "2.0" or not isinstance(method, str)
                or ("id" in request and not valid_id)):
            return error(-32600, "Invalid request")
        params = request.get("params", {})
        if "id" not in request:
            if (method == "notifications/initialized" and self.phase == "negotiated"
                    and isinstance(params, dict)):
                self.phase = "ready"
            return None
        if not isinstance(params, dict):
            return error(-32602, "Invalid params")
        if method == "ping":
            result = {}
        elif method == "initialize":
            if self.phase != "new":
                return error(-32600, "Already initialized")
            client = params.get("clientInfo", {})
            if (not isinstance(params.get("protocolVersion"), str)
                    or not isinstance(params.get("capabilities"), dict) or not isinstance(client, dict)
                    or not all(isinstance(client.get(k), str) for k in ("name", "version"))):
                return error(-32602, "Missing initialize fields")
            self.phase = "negotiated"
            result = {"protocolVersion": VERSION, "capabilities": {"tools": {}},
                      "serverInfo": {"name": "local-text-lab", "version": "1.0.0"}}
        elif self.phase != "ready":
            return error(-32002, "Initialize first")
        elif method == "tools/list":
            result = {"tools": [TOOL]}
        elif method == "tools/call":
            args = params.get("arguments")
            if (params.get("name") != TOOL["name"] or not isinstance(args, dict)
                    or set(args) != {"text"} or not isinstance(args.get("text"), str)):
                return error(-32602, "Unknown tool or invalid arguments")
            text = args["text"]
            if len(text) > 10000:
                result = {"isError": True, "content": [{"type": "text", "text": "Text limit exceeded"}]}
            else:
                counts = dict(codepoints=len(text), utf8_bytes=len(text.encode("utf-8")))
                result = {"structuredContent": counts, "content": [{"type": "text", "text": json.dumps(counts)}]}
        else:
            return error(-32601, "Method not found")
        return dict(base, result=result)


def serve():
    server = Server()
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line.decode("utf-8"))
            response = server.reply(request)
        except (ValueError, RecursionError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response), flush=True)


def run(case):
    server = Server()
    replies = [server.reply(request) for request in case["requests"]]
    return dict(phase=server.phase, replies=[r for r in replies if r is not None])


if __name__ == "__main__" and sys.argv[1:] == ["--stdio"]:
    serve()
    sys.exit(0)


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)

    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = run(case)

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

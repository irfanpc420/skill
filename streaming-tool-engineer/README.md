# Streaming Tool Engineer

Repair Chat Completions stream adapters using captured server-sent events. Use for fragmented JSON arguments, multiple choices, lost finish markers or duplicate call IDs.

> $streaming-tool-engineer Replay my sanitized SSE, locate the first corrupt turn, repair the assembler and prove that incomplete streams dispatch nothing.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py examples/stream.sse --out ../calls.json
```

## How to read the result

Read a UTF-8 .sse capture or the example JSON envelope. Supply decoded Chat Completions events with choices indexed from zero, complete IDs, name and argument deltas, finish_reason and the terminal [DONE] marker. This strict fixture dialect joins name fragments. Providers that repeat complete names need their own normalization. Responses API events use a different protocol.

The sample finishes call 1 before call 0. The result preserves call order and reconstructs two lookup calls. The default output reports counts only. Optional --out writes an array of choices with complete tool_calls to a fresh local file. Treat this output as private. It contains arguments. The checker does not execute tools or validate their full schemas.

For a regression exercise remove the terminal marker. Require a nonzero exit and no new calls file. Keep raw captures out of source control.

## Reconstruct Chat Completions tool calls

From this folder run `python3 scripts/tool.py capture.sse` on a private UTF-8 export. The default output gives counts. Add `--out calls.json` only for a fresh private file containing arguments. For JSON input use [this envelope](examples/case.json). The checker never dispatches tools.

1. Decode bytes incrementally. Separate network chunks from blank-line-delimited SSE events. Join data lines within each event. Keep usage-only chunks separate from calls.
2. Buffer by request, choice index and tool index. Append argument fragments in arrival order for that slot. Keep IDs stable. Parse each complete argument object once. Emit by tool index even when another call finishes first.
3. Reject mixed completion IDs, duplicate calls, a missing finish or a missing terminal `[DONE]` in this dialect. On interruption discard partial buffers, reconnect separately and reconcile prior effects before retry. Dispatch nothing from an incomplete turn.
4. Choose one completed choice. Verify tool names, argument schemas, permissions and receipt IDs before dispatch. Playback proves structure only. Reproduce split UTF-8, interleaved calls and truncation in the project's decoder.

This adapter concatenates name fragments. Normalize providers that repeat entire names upstream. Responses API events need a separate parser.

## Install

Keep the folder intact. Use `~/.agents/skills/streaming-tool-engineer` for Codex, `~/.claude/skills/streaming-tool-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Interleaved SSE](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

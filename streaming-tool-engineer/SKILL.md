---
name: streaming-tool-engineer
description: "Repair Chat Completions stream adapters using captured server-sent events. Use for fragmented JSON arguments, multiple choices, lost finish markers or duplicate call IDs."
---

# Streaming Tool Engineer

1. Reproduce through the real decoder with synthetic values. Separate byte decoding, SSE event boundaries, provider choice deltas and tool dispatch. An arbitrary network chunk may split UTF-8 or contain several complete events.
2. Use an incremental UTF-8 decoder. Preserve the order of data fields inside each event. Distinguish a final usage-only chunk from a tool invocation. Verify the host's documented completion contract.
3. Buffer by choice and tool index within one request. Keep opaque call identifiers stable. Parse assembled arguments once. Validate the final object against the declared tool schema and the current permissions before any execution.
4. Reject incomplete turns on timeout, cancellation or a length-limited finish. Discard partial buffers on retry. Choose a single accepted model choice. A retry of a model stream must not replay committed tools.
5. Compare normalized calls from the packaged replay with the project adapter. Force interleaved fragments, split a non-ASCII argument across byte boundaries in the transport test and interrupt the final event. Assert zero dispatch on failure. Correlate replies by ID in a separate transcript check.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

Read a UTF-8 .sse capture or the example JSON envelope. Supply decoded Chat Completions events with choices indexed from zero, complete IDs, name and argument deltas, finish_reason and the terminal [DONE] marker. This strict fixture dialect joins name fragments. Providers that repeat complete names need their own normalization. Responses API events use a different protocol.

The sample finishes call 1 before call 0. The result preserves call order and reconstructs two lookup calls. The default output reports counts only. Optional --out writes an array of choices with complete tool_calls to a fresh local file. Treat this output as private. It contains arguments. The checker does not execute tools or validate their full schemas.

For a regression exercise remove the terminal marker. Require a nonzero exit and no new calls file. Keep raw captures out of source control.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Detect replayed provider fragments

Capture each retry in a separate SSE file. The parser compares completion IDs across events, including usage chunks. On mismatch discard the mixed buffer and inspect the reconnect boundary. An omitted ID leaves identity unproven. Use the transcript checker on the resulting calls before any dispatch.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Insert two different completion IDs across the bundled SSE events. Retry with one consistent ID.

**Expected evidence** · The mixed stream fails before export. The consistent stream assembles two calls in index order. Dispatch nothing.

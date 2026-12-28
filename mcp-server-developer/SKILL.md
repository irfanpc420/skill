---
name: mcp-server-developer
description: "Implement MCP tools and diagnose JSON-RPC initialization, discovery and tool-call failures. Use for local stdio adapters, protocol fixtures and host interoperability."
---

# MCP Server Developer

1. Confirm the client's transport, protocol revision and capability requirements. Use the supported official SDK in production when available. Enumerate the smallest set of tools needed for the workflow and define exact input and result schemas.
2. Start the included local server with the documented stdio command. Feed the sample messages or connect a compatible host. Keep stdout dedicated to protocol messages, one JSON object per line. Put diagnostics on stderr and exclude user arguments.
3. Check initialize, protocol selection and the initialized notification. Only advertise capabilities the implementation handles. A client that cannot support the selected revision must disconnect. Verify that notifications receive no replies and request IDs keep their original type.
4. Validate arguments at the server boundary. Enforce permissions independently of tool descriptions. Use protocol errors for invalid requests and distinct tool results for domain failures. Avoid exposing file paths, keys or raw upstream errors.
5. Inspect the host's discovery view and invoke the synthetic tool. Then exercise pre-initialization calls, malformed JSON, unknown tools, oversized input and process shutdown. Check cancellation, retry policy and write idempotency separately before adding external effects.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

The tool supports two modes. A JSON case replays requests in memory. The --stdio command runs a persistent newline-delimited JSON-RPC server until EOF. Set the host command to your Python executable and its arguments to the absolute path of scripts/tool.py followed by --stdio. Start a fresh host session after editing its configuration.

The reference server implements a small MCP 2025-06-18 subset with ping, initialize, notifications/initialized, tools/list and tools/call. The sole measure_text tool counts Unicode code points and UTF-8 bytes. Café has four code points and five bytes. A request above 10,000 code points returns a tool-level error. The fixture uses no network or credentials.

The server is for local development. It omits streaming HTTP, authorization, concurrent dispatch, cancellation and schema negotiation across multiple protocol versions. Check compatibility with the actual host before release. [Protocol specification](https://modelcontextprotocol.io/specification/2025-06-18)

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Check structured tool consumers

Discover `outputSchema` from tools/list. Verify the structured result against both required integer fields, then compare with the text JSON fallback for older consumers. Run a multibyte input so a byte count accidentally substituted for code points becomes visible. For `isError`, surface the diagnostic and skip success decoding.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Discover the text tool, call it with Café and then send 10001 characters over local stdio.

**Expected evidence** · The first result has four code points and five bytes in both representations. The second is a tool error without successful structured output.

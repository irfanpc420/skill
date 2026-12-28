# MCP Server Developer

Implement MCP tools and diagnose JSON-RPC initialization, discovery and tool-call failures. Use for local stdio adapters, protocol fixtures and host interoperability.

> $mcp-server-developer Build a minimal MCP tool with validated arguments, connect it to the host and verify initialization, discovery and failure behavior.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py --stdio
```

## How to read the result

The tool supports two modes. A JSON case replays requests in memory. The --stdio command runs a persistent newline-delimited JSON-RPC server until EOF. Set the host command to your Python executable and its arguments to the absolute path of scripts/tool.py followed by --stdio. Start a fresh host session after editing its configuration.

The reference server implements a small MCP 2025-06-18 subset with ping, initialize, notifications/initialized, tools/list and tools/call. The sole measure_text tool counts Unicode code points and UTF-8 bytes. Café has four code points and five bytes. A request above 10,000 code points returns a tool-level error. The fixture uses no network or credentials.

The server is for local development. It omits streaming HTTP, authorization, concurrent dispatch, cancellation and schema negotiation across multiple protocol versions. Check compatibility with the actual host before release. [Protocol specification](https://modelcontextprotocol.io/specification/2025-06-18)

## Install

Keep the folder intact. Use `~/.agents/skills/mcp-server-developer` for Codex, `~/.claude/skills/mcp-server-developer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Working stdio server](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

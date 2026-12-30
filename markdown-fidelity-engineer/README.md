# Markdown Fidelity Engineer

Detect changed code, arithmetic and shell comments in CLI output and Telegram HTML, including literals split across message parts.

> $markdown-fidelity-engineer Verify that a formatter preserves operators, shell comments and chunk boundaries.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Capture original Markdown and final rendered chunks before testing a formatter. Build a list of literals from fenced code, inline code and critical plain text. Include repeated snippets in order.

- Compare original characters after decoding one layer of HTML entities. Preserve whitespace, multiplication signs, shell comment markers and Unicode.
- Check each Telegram chunk independently for broken or nested formatting in code and excessive UTF-16 units. Then compare the joined visible output.
- Fix rendering with a code-aware tokenizer. Split large code blocks with balanced tags on each side. Keep untrusted snippets as data and never execute them.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply `literal_checks` as an ordered list of nonempty exact strings that must survive. Select `surface` as `cli` or `telegram`. `chunks` contains output strings in delivery order, with explicit separators where required. `limit_utf16` defaults to 4096 for Telegram.

## Scope

Extract literals independently from the source. Repeated checks require separate non-overlapping matches. A match can cross a chunk boundary. Findings refer to one-based indices without echoing the source. Telegram accepts this test subset of tags only: b, strong, i, em, u, s, a, pre and code. This conservative fixture disallows all nested markup in code except code directly inside pre. This checks the selected literals and tag structure, not complete Markdown equivalence or Telegram server acceptance.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

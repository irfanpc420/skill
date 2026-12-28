---
name: word-template-engineer
description: "Fill existing Word DOCX templates across styled text runs, tables, headers and footers. Use for letters, repeated forms and local document assembly."
---

# Word Template Engineer

Start with an approved unsigned, macro-free DOCX and a private field mapping. Use `--file template.docx --out filled.docx` for real documents. Without a file, the case supplies a short in-memory template. Confirm the intended recipient and approved version. Keep the original untouched.

## Merge contract

1. Use literal tokens such as {{client}} and {{order}}. Names begin with an ASCII letter followed by up to 63 letters, digits or underscores. Values must be printable single-line strings. Use text for postal codes, IDs and dates. Treat all values as literal data.
2. Keep each token within one ordinary paragraph. A token can span multiple styled text runs. Replacement text takes the first participating run style. Other text retains the existing runs. Body tables, headers and footers are included. Repeated fields use the same value.
3. Avoid placeholders in links, fields, text boxes, tracked revisions, comments, footnotes and content controls. Complex markup in a token paragraph can stop the merge. Move the token into plain runs in a reviewed template copy. Never discard annotations to force completion.
4. Supply exactly the keys required by supported parts. Missing, unused or recursively templated values block the output. Compare the number of replacements against an approved count, including repeated headers. A shared header may appear on many pages while occupying one XML part.

## Delivery checks

Open and render the result. Check long names, scripts requiring font fallback, row wraps and header spacing. Inspect existing document metadata, comments, external links and hidden text before sharing. This tool preserves unrelated package parts and performs no sanitization. Never use it to distribute files automatically. For batch work, dry-run every mapping first, require unique output paths, verify recipient-to-file assignment and retain a count-only log.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out letter.docx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Split a client token across bold and plain runs and repeat it in a header. Put the order token in a table.

**Expected evidence** · Three replacements use two fields. The client inherits the first run style and order 0007 keeps every zero. Missing data blocks publication.

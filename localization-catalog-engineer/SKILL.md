---
name: localization-catalog-engineer
description: "Verify web translation catalogs containing named brace placeholders, escaped literals and locale fallback chains before publishing strings."
---

# Localization Catalog Engineer

Freeze the source catalog at one revision. Compare exact placeholder names and multiplicities while allowing reordering. Check direct translations separately from inherited strings. Review blank values with native speakers.

Validate the fallback graph before resolving keys. Keep source-language inheritance visible in the report. Smoke-test actual interpolation, bidirectional text, plurals and expansion in the application.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).

# Localization Catalog Engineer

Verify web translation catalogs containing named brace placeholders, escaped literals and locale fallback chains before publishing strings.

> $localization-catalog-engineer Audit named placeholders and fallback keys across locales.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply flat `source_strings`, a `locales` map of locale to translation map and `fallbacks` pointing to parent locales. Only simple named placeholders such as `{name}` and doubled literal braces are supported. Formatting directives, nested access and ICU plural expressions need a different parser.

Missing keys without a fallback, blank strings and mismatches set hold. Extra keys and inherited keys remain visible for review. Placeholder values and translated strings stay out of the output.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

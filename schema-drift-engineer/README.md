# Schema Drift Engineer

Compare two batches of flat JSON records for missing columns, optionality, nulls and changes of observed type before ETL.

> $schema-drift-engineer Compare field types, missing values and new nulls in JSON exports.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use nonempty lists `prior_rows` and `current_rows` of flat JSON objects. Objects and arrays inside a field are opaque types. The tool reports per-field counts, added and removed keys and changes in type coverage.

A newly nullable field can break a required downstream join. If only the frequency of an already observed null changes, compare the counts against a separate quality threshold. A clean sample cannot guarantee future compatibility.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

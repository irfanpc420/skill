# Redirect Map Engineer

Review exported same-site URL migrations for redirect loops, missing landing pages and avoidable hops before deploying a site redesign.

> $redirect-map-engineer Trace redirects to final routes and identify broken chains.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply `redirects` as a map of exact absolute paths, `published` as terminal paths and `entry_paths` as the old incoming paths. Set `max_hops` to an integer. Conflicting published and redirected paths are rejected.

The tool evaluates every rule source as well as the entry list. The last repeated node closes a loop. There is no HTTP access, wildcard matching, percent decoding or query normalization. Use already-resolved paths from one host.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

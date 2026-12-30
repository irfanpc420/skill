# Feature Flag Engineer

Check exported feature flag decisions against stable buckets, exclusion lists, staged percentage increases and emergency stop policy.

> $feature-flag-engineer Audit progressive rollout cohorts and emergency shutoff behavior.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Each `flag_stages` row includes a unique `id`, integer `basis_points` from 0 to 10000, boolean `disabled`, `excluded` IDs and `decisions`. Decision rows include `subject`, integer `bucket` from 0 to 9999 and boolean `enabled`.

An eligible bucket must be strictly below the threshold. The initial bucket is the stable reference. Different samples can be compared but only repeated IDs reveal drift. The audit does not infer the underlying allocation function.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

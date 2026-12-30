# Backup Restore Auditor

Audit recovery drills for recovery point and time objectives, incremental backup continuity and application-level evidence.

> $backup-restore-auditor Measure restore time, data loss and missing recovery checks.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use integer epoch seconds for `incident`, `verified_at` and ordered `backup_chain` rows. Start with a full snapshot at `end`. Each following delta must start at the previous end and advance it. Record actual restored segments only. Provide `max_loss_s`, `max_restore_s`, the `required_checks` list and `checks` mapping names to booleans.

A discontinuity invalidates the loss estimate. The calculator reports a drill outcome from evidence supplied by the operator. It cannot independently prove that a backup can be restored.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

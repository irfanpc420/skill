# Inventory Ledger Auditor

Replay inventory movements per SKU and reservation, detect duplicate movement IDs and find the first oversell or inconsistent closing count.

> $inventory-ledger-auditor Reconcile on-hand stock, reservations and shipments.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Set `opening_stock` and `closing_stock` to maps of identical SKU keys and nonnegative integer quantities. Start with zero reservations. Each ordered `movements` row has a unique `id`, `sku`, positive integer `qty` and `kind`. Use receive, reserve, ship or release. The last three require `order`.

The replay skips duplicates and infeasible movements, records their one-based positions and continues from the last valid state. Reconcile differences only after investigating rejected events. This model assumes one warehouse and no partial opening holds.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.

"""Build an import graph from the directory containing top-level packages."""
import argparse
import json
from pathlib import Path
import tokenize
from tool import run

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
parser.add_argument("changed", nargs="*")
args = parser.parse_args()
root = args.root.resolve(strict=True)
modules, packages = {}, []
for source in sorted(root.rglob("*.py")):
    parts = source.relative_to(root).with_suffix("").parts
    if any(p.startswith(".") or p in {"venv","build","dist","node_modules"} for p in parts):
        continue
    if not source.resolve().is_relative_to(root) or not source.is_file():
        continue
    name = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
    if not name:
        continue
    if name in modules:
        parser.error("Ambiguous module name " + name)
    if parts[-1] == "__init__":
        packages.append(name)
    with tokenize.open(source) as f:
        modules[name] = f.read()
print(json.dumps(run(dict(modules=modules, packages=packages, changed=args.changed)), indent=2))

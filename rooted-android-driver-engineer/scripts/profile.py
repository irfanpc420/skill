"""Compile a bounded, read-only KernelSU action from a measurement specification."""
import argparse
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .module_tool import archive, verify
else:
    from module_tool import archive, verify

BATTERY = "/sys/class/power_supply/battery/"
SOURCES = {
    "battery_pct": (BATTERY + "capacity", 0, 100),
    "battery_deci_c": (BATTERY + "temp", -800, 1500),
    "voltage_uv": (BATTERY + "voltage_now", 0, 20000000),
    "current_ua": (BATTERY + "current_now", -50000000, 50000000),
    "pulse_count": ("/sys/bus/platform/devices/irfan_pulse/count", 0, 2147483647),
    "available_kib": ("/proc/meminfo", 0, 2147483647),
}
for index in range(16):
    SOURCES[f"cpu_policy{index}_khz"] = (
        f"/sys/devices/system/cpu/cpufreq/policy{index}/scaling_cur_freq", 0, 10000000)


def number(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Expected integer in [{low}, {high}]")
    return value


def render(spec):
    if not isinstance(spec, dict) or set(spec) != {"id", "revision", "samples", "interval_s", "metrics"}:
        raise ValueError("Unexpected profile schema")
    key = spec["id"]
    if not isinstance(key, str) or not re.fullmatch("[a-z][a-z0-9_]{2,39}", key):
        raise ValueError("Invalid ID")
    rev = number(spec["revision"], 1, 2147483647)
    n = number(spec["samples"], 1, 10)
    delay = number(spec["interval_s"], 1, 5)
    fields = spec["metrics"]
    if not isinstance(fields, dict) or not 1 <= len(fields) <= 12:
        raise ValueError("Use 1 to 12 metrics")
    props = (f"id=irfan_probe_{key}\nname=Device report - {key}\nversion=r{rev}\n"
             f"versionCode={rev}\nauthor=Skill Hub\n"
             f"description=Action collects {n} local samples. No boot task or device writes.\n")
    lines = ["#!/system/bin/sh", "set -eu", "sample=1",
             "printf 'sample,metric,value,status\\n'", f'while [ "$sample" -le {n} ]; do']
    for metric, bounds in sorted(fields.items()):
        if metric not in SOURCES or not isinstance(bounds, list) or len(bounds) != 2:
            raise ValueError("Expected a catalog metric and [low, high]")
        path, low, high = SOURCES[metric]
        lo = number(bounds[0], low, high)
        hi = number(bounds[1], lo, high)
        # Only catalog paths and validated numbers reach the shell.
        extract = '/^MemAvailable:/ && $3=="kB" {v=$2;exit}' if metric == "available_kib" else 'NR==1 && NF==1 {v=$1;exit}'
        lines.extend([
            '  value=unknown',
            f'  if [ -r {path} ]; then',
            f"""    value=$(awk '{extract} END {{if(v ~ /^-?[0-9]+$/ && v >= {low} && v <= {high}) printf "%.0f\\n",v+0; else print "unknown"}}' {path} 2>/dev/null) || value=unknown""",
            '  fi',
            '  case "$value" in',
            '    unknown) status=missing ;;',
            f'    *) if [ "$value" -lt {lo} ] || [ "$value" -gt {hi} ]; then status=outside; else status=ok; fi ;;',
            '  esac',
            f"""  printf '%s,{metric},%s,%s\\n' "$sample" "$value" "$status" """.rstrip()])
    lines.extend(["  sample=$((sample+1))", f'  if [ "$sample" -le {n} ]; then sleep {delay}; fi', "done"])
    return props, "\n".join(lines) + "\n"


def summarize(spec, stream, details=False):
    """Validate captured rows against the exact reviewed profile."""
    import csv
    render(spec)
    reader = csv.reader(stream, strict=True)
    if next(reader, []) != ["sample", "metric", "value", "status"]:
        raise ValueError("Expected action output header")
    values = {key: [] for key in spec["metrics"]}
    outliers = dict.fromkeys(values, 0)
    warnings = {key: [] for key in values}
    seen = set()
    for index, key, raw, status in reader:
        if key not in values or not index.isascii() or not index.isdecimal():
            raise ValueError("Unknown metric or sample")
        sample = number(int(index), 1, spec["samples"])
        if (sample, key) in seen:
            raise ValueError("Duplicate measurement")
        seen.add((sample, key))
        if status in ("missing", "outside"):
            warnings[key].append({"sample": sample, "status": status})
        if (raw, status) == ("unknown", "missing"):
            continue
        if not re.fullmatch("-?[0-9]+", raw):
            raise ValueError("Invalid measurement")
        value = number(int(raw), *SOURCES[key][1:])
        lo, hi = spec["metrics"][key]
        outside = not lo <= value <= hi
        if status != ("outside" if outside else "ok"):
            raise ValueError("Status disagrees with profile")
        values[key].append(value)
        outliers[key] += outside
    if len(seen) != spec["samples"] * len(values):
        raise ValueError("Truncated sample series")
    result = {key: dict(minimum=min(v, default=None), maximum=max(v, default=None),
                      missing=spec["samples"]-len(v), outside=outliers[key])
              for key, v in values.items()}
    if details:
        for key, rows in warnings.items():
            ordered = sorted(rows, key=lambda row: row["sample"])
            result[key]["warnings"] = ordered
            runs = []
            for row in ordered:
                n = row["sample"]
                if not runs or runs[-1]["last"]+1 != n or runs[-1]["status"] != row["status"]:
                    runs.append(dict(first=n, status=row["status"]))
                runs[-1]["last"] = n
            result[key]["episodes"] = runs
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    import csv
    parser.add_argument("out", type=Path, nargs="?", help="New project folder")
    parser.add_argument("--summarize", type=Path, help="Check an existing CSV instead of building")
    parser.add_argument("--details", action="store_true", help="List affected sample numbers")
    args = parser.parse_args()
    if args.details and not args.summarize:
        parser.error("--details requires --summarize")
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        if bool(args.summarize) == bool(args.out):
            parser.error("Choose either an output folder or --summarize CSV")
        if args.summarize:
            with args.summarize.open(encoding="utf-8-sig", newline="") as stream:
                print(json.dumps(summarize(spec, stream, args.details), indent=2))
            return
        props, action = render(spec)
        payload = archive(props, action)
        args.out.mkdir(parents=True, exist_ok=False)
        for filename, content in (("action.sh", action), ("module.prop", props),
                                  ("profile.json", json.dumps(spec, indent=2) + "\n")):
            (args.out / filename).write_bytes(content.encode("utf-8"))
        target = args.out / (spec["id"] + ".zip")
        target.write_bytes(payload)
        verify(target, payload)
        print(target, hashlib.sha256(payload).hexdigest())
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

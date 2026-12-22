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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("out", type=Path, help="New project folder")
    args = parser.parse_args()
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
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
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

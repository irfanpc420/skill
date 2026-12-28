"""Resolve semantic color aliases and measure WCAG relative luminance."""
import re


def luminance(value):
    channels = [int(value[i:i+2], 16)/255 for i in (1, 3, 5)]
    linear = [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in channels]
    return sum(a*b for a, b in zip(linear, [0.2126, 0.7152, 0.0722]))


def run(case):
    colors = case["colors"]
    resolved = {}
    def resolve(key, chain=()):
        if key in resolved:
            return resolved[key]
        if key in chain or len(chain) >= 64:
            raise ValueError("Circular or excessive alias chain")
        if not re.fullmatch("[a-z][a-z0-9_]*", key):
            raise ValueError("Invalid token name")
        value = colors[key]
        if value.startswith("@"):
            value = resolve(value[1:], chain + (key,))
        if not re.fullmatch("#[a-fA-F0-9]{6}", value):
            raise ValueError("Use opaque sRGB colors")
        resolved[key] = value.upper()
        return resolved[key]

    for key in sorted(colors):
        resolve(key)
    checks = []
    for fg, bg, threshold in case["pairs"]:
        if not 1 <= threshold <= 21:
            raise ValueError("Invalid threshold")
        a, b = sorted([luminance(resolved[fg]), luminance(resolved[bg])])
        ratio = (b+.05)/(a+.05)
        alternatives = []
        if ratio < threshold:
            background = luminance(resolved[bg])
            for token, color in sorted(resolved.items()):
                x, y = sorted([background, luminance(color)])
                contrast = (y + .05) / (x + .05)
                if contrast >= threshold:
                    alternatives.append({"foreground": token, "ratio": round(contrast, 3)})
        checks.append(dict(pair=[fg, bg], ratio=round(ratio, 3), passes=ratio >= threshold,
                           alternatives=alternatives))
    css = "\n".join(f"  --{k.replace('_', '-')}: {v};" for k,v in resolved.items())
    kt = "\n".join(f"val token_{k} = Color(0xFF{v[1:]})" for k,v in resolved.items())
    themes = {}
    for name, overrides in case.get("themes", {}).items():
        if not isinstance(overrides, dict) or overrides.keys()-colors.keys():
            raise ValueError("Override declared tokens only")
        variant = run(dict(colors={**colors, **overrides}, pairs=case["pairs"]))
        variant["regressions"] = [b["pair"] for a, b in zip(checks, variant["contrast"])
                                  if a["passes"] and not b["passes"]]
        themes[name] = variant
    return {"themes": themes, "css": ":root {\n" + css + "\n}", "compose": kt, "contrast": checks}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

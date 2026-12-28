"""Read raw Android dumpsys gfxinfo framestats blocks and localize late frame clusters."""
import csv
import math


def windows(text):
    block = None
    for line in text.splitlines():
        if line.strip() == "---PROFILEDATA---":
            if block is None:
                block = []
            else:
                if block:
                    yield block
                block = None
        elif block is not None and line.strip():
            block.append(line.strip().rstrip(","))
    if block is not None:
        raise ValueError("Incomplete profiler output")


def run(case):
    hz = case.get("hz", 60)
    if type(hz) not in (int, float) or not 1 <= hz <= 360:
        raise ValueError("Check fallback refresh rate")
    results = []
    for window, lines in enumerate(windows(case["dump"]), 1):
        source = csv.DictReader(lines)
        missing = {"Flags", "IntendedVsync", "FrameCompleted"} - set(source.fieldnames or [])
        if missing:
            raise ValueError(f"Missing framestats columns in block {window}: " + ", ".join(sorted(missing)))
        frames, exclusions, bursts, active = [], {"flagged": 0, "invalid": 0}, [], None
        last = None
        for index, row in enumerate(source, 1):
            try:
                if int(row["Flags"]):
                    exclusions["flagged"] += 1
                    active = None
                    continue
                start, end = int(row["IntendedVsync"]), int(row["FrameCompleted"])
                if start <= 0 or end <= start or end >= 2**63-1 or last and start <= last:
                    raise ValueError("Invalid timestamps")
                deadline = int(row.get("FrameDeadline") or 0)
            except (ValueError, TypeError):
                exclusions["invalid"] += 1
                active = None
                continue
            known = start < deadline < 2**63-1
            budget = deadline-start if known else 1e9/hz
            duration = end-start
            late = duration > budget
            stages = {}
            for key in ("Vsync", "DrawStart", "SyncQueued", "SwapBuffers"):
                raw = row.get(key, "")
                if raw and raw.isdecimal() and start <= int(raw) <= end:
                    stages[key] = round((int(raw)-start)/1e6, 3)
            item = dict(row=index, duration_ms=round(duration/1e6, 3), late=late,
                        overrun_ms=round(max(0, duration-budget)/1e6, 3),
                        basis="deadline" if known else "fallback", offsets_ms=stages)
            frames.append(item)
            if late:
                if active is None or start-last > 2.5*budget:
                    active = dict(first=index, last=index, length=0)
                    bursts.append(active)
                active.update(last=index, length=active["length"]+1)
            else:
                active = None
            last = start
        times = sorted(f["duration_ms"] for f in frames)
        basis = {}
        for label in ("deadline", "fallback"):
            group = [f for f in frames if f["basis"] == label]
            basis[label] = dict(count=len(group),
                                late_fraction=sum(f["late"] for f in group)/len(group) if group else None,
                                overrun_ms=round(math.fsum(f["overrun_ms"] for f in group), 3))
        results.append(dict(by_basis=basis, window=window, valid=len(frames), excluded=exclusions,
                            late=sum(f["late"] for f in frames),
                            estimated=sum(f["basis"] == "fallback" for f in frames),
                            p95_ms=times[math.ceil(.95*len(times))-1] if times else None,
                            bursts=bursts, worst=sorted(frames, key=lambda f: -f["overrun_ms"])[:5]))
    if not results:
        raise ValueError("Expected PROFILEDATA blocks")
    return {"windows": results}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--hz", type=float, help="Fallback display refresh")
    parser.add_argument("--raw", action="store_true", help="Read a raw framestats dump")
    args = parser.parse_args()
    try:
        raw = args.case.read_text(encoding="utf-8-sig")
        case = {"dump": raw} if args.raw else json.loads(raw)
        if args.hz is not None:
            case["hz"] = args.hz
        result = run(case)

        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()

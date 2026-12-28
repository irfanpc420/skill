"""Generate a deterministic Kotlin UI reducer and run an event trace."""
import re


def run(case):
    states = case["states"]
    if not states or len(set(states)) != len(states) or case["initial"] not in states:
        raise ValueError("Check states and initial state")
    edges = {}
    events = set()
    for start, event, end in case["transitions"]:
        if start not in states or end not in states or (start, event) in edges:
            raise ValueError("Unknown state or conflicting transition")
        events.add(event)
        edges[start, event] = end
    if not events or any(not re.fullmatch("[A-Z][A-Za-z0-9]*", v) for v in [*states, *events]):
        raise ValueError("Use PascalCase names")
    # Breadth-first event sequences double as minimal regression inputs.
    routes = {case["initial"]: []}
    queue = [case["initial"]]
    for src in queue:
        for name in sorted(events):
            dst = edges.get((src, name))
            if dst and dst not in routes:
                routes[dst] = routes[src] + [name]
                queue.append(dst)
    state = case["initial"]
    history = []
    for event in case["trace"]:
        if event not in events:
            raise ValueError("Unknown replay event")
        target = edges.get((state, event))
        history.append([state, event, target or state, target is not None])
        state = target or state
    code = ["enum class UiState { " + ", ".join(states) + " }",
            "enum class UiEvent { " + ", ".join(sorted(events)) + " }",
            "fun reduce(state: UiState, event: UiEvent): UiState = when (state to event) {"]
    for (start, event), end in edges.items():
        code.append(f"    UiState.{start} to UiEvent.{event} -> UiState.{end}")
    code.extend(["    else -> state", "}"])
    covered = {(src, event) for src, event, _, ok in history if ok}
    missing = [{"from": src, "event": event, "to": dst, "trace": routes[src] + [event]}
               for (src, event), dst in edges.items() if src in routes and (src, event) not in covered]
    rejected = [{"step": i, "state": src, "event": event,
                 "available": sorted(e for s, e in edges if s == src)}
                for i, (src, event, _, accepted) in enumerate(history, 1) if not accepted]
    goals = case.get("goals", [])
    if not isinstance(goals, list) or set(goals)-set(states):
        raise ValueError("Unknown reducer goal")
    recovery = {s: [] for s in goals}
    pending = list(recovery)
    incoming = {s: [] for s in states}
    for (src, event), dst in sorted(edges.items()):
        incoming[dst].append((src, event))
    for dst in pending:
        for src, event in incoming[dst]:
            if src not in recovery:
                recovery[src] = [event] + recovery[dst]
                pending.append(src)
    return dict(goal_paths=recovery, trapped=sorted(routes.keys()-recovery.keys()) if goals else [],
                ignored_events=rejected, final=state, trace=history, unreachable=sorted(set(states)-routes.keys()),
                uncovered_transitions=missing, shortest_traces=routes,
                kotlin="\n".join(code))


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

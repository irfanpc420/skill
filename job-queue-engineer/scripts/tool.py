"""Replay a job lifecycle with fencing by delivery generation."""
def run(case):
    lease, limit = case["lease"], case["attempts"]
    if any(type(n) is not int or n < 1 for n in (lease, limit)) or limit > 30:
        raise ValueError("Invalid lease or attempt limit")
    jobs, trace = {}, []
    last = 0
    for now, action, key, gen in case["events"]:
        if type(now) is not int or now < last or not isinstance(key, str) or type(gen) is not int:
            raise ValueError("Expected ordered events with integer timestamps and generations")
        last = now
        item = jobs.get(key)
        if item and item["state"] == "leased" and now >= item["until"]:
            item["state"] = "dead" if item["generation"] >= limit else "ready"
        result = "ignored"
        if action == "enqueue":
            if not item:
                jobs[key] = {"generation": 0, "state": "ready", "until": now}
                result = "created"
        elif action == "claim":
            if item and item["state"] == "ready" and now >= item["until"]:
                item.update(state="leased", until=now + lease, generation=item["generation"] + 1)
                result = "claimed"
        elif action in ("ack", "fail", "renew"):
            if not item or item["state"] != "leased" or gen != item["generation"]:
                result = "stale"
            elif action == "renew":
                item["until"] = now + lease
                result = "renewed"
            elif action == "ack":
                item["state"] = result = "done"
            elif gen == limit:
                item["state"] = result = "dead"
            else:
                item.update(state="ready", until=now + min(300, 2 ** (gen-1)))
                result = "deferred"
        else:
            raise ValueError("Unknown event")
        trace.append([now, key, result, jobs.get(key, {}).get("generation")])
    now = case.get("as_of", last)
    if type(now) is not int or now < last:
        raise ValueError("Snapshot precedes the last event")
    backlog = {"leased": [], "dead": [], "delayed": [], "ready": [], "done": []}
    for key, item in sorted(jobs.items()):
        state = item["state"]
        if state == "leased" and item["until"] <= now:
            state = "dead" if item["generation"] >= limit else "ready"
        if state == "ready" and item["until"] > now:
            state = "delayed"
        backlog[state].append(key)
    timers = [{"job": k, "at": jobs[k]["until"], "reason": reason}
              for state, reason in (("leased", "lease_expiry"), ("delayed", "retry"))
              for k in backlog[state]]
    timers.sort(key=lambda timer: (timer["at"], timer["job"]))
    return {"timers": timers, "trace": trace, "jobs_at_last_event_per_key": jobs,
            "as_of": now, "backlog": backlog}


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

"""Find cyclic import groups and their transitive callers with the Python AST."""
import ast


def run(case):
    modules = case["modules"]
    packages = set(case.get("packages", []))
    edges = {k:set() for k in modules}
    if not set(case["changed"]) <= modules.keys():
        raise ValueError("Unknown changed module")
    for name, source in modules.items():
        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            raise ValueError("Parse failed in " + name) from exc
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                parts = name.split(".")
                prefix = parts[:len(parts)-node.level+int(name in packages)] if node.level else []
                base = ".".join(prefix + ([node.module] if node.module else []))
                imports = [base] + [base + "." + a.name for a in node.names]
            else:
                continue
            for target in imports:
                if target in modules and target != name:
                    edges[name].add(target)
    reverse = {k:set() for k in edges}
    for source, refs in edges.items():
        for ref in refs:
            reverse[ref].add(source)

    # One hop toward the closest changed dependency per affected module.
    queue = sorted(set(case["changed"]))
    next_hop = dict.fromkeys(queue)
    for current in queue:
        for caller in sorted(reverse[current]):
            if caller not in next_hop:
                next_hop[caller] = current
                queue.append(caller)

    # Iterative Kosaraju avoids recursion limits on long dependency chains.
    finish, seen = [], set()
    for start in edges:
        stack = [(start, False)]
        while stack:
            key, done = stack.pop()
            if done:
                finish.append(key)
            elif key not in seen:
                seen.add(key)
                stack.append((key, True))
                stack.extend((dep, False) for dep in edges[key])
    visited, groups = set(), []
    for start in reversed(finish):
        if start in visited:
            continue
        group = {start}
        stack = [start]
        while stack:
            for node in reverse[stack.pop()]:
                if node not in visited and node not in group:
                    group.add(node)
                    stack.append(node)
        visited.update(group)
        if len(group) > 1:
            groups.append(sorted(group))
    rules = case.get("forbidden_imports", [])
    violations = []
    for source, target in rules:
        if source not in edges or target not in edges:
            raise ValueError("Unknown module in boundary rule")
        parents = {source: None}
        pending = [source]
        for caller in pending:
            for dep in sorted(edges[caller]):
                if dep not in parents:
                    parents[dep] = caller
                    pending.append(dep)
            if target in parents:
                break
        if source != target and target in parents:
            path = [target]
            while path[-1] != source:
                path.append(parents[path[-1]])
            violations.append(path[::-1])
    return {"violations": violations, "edges":{k:sorted(v) for k,v in edges.items()}, "cycles":sorted(groups),
            "affected":sorted(next_hop), "next_dependency":next_hop}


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

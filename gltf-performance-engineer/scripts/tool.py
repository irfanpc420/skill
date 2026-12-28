"""Measure scene-aware glTF/GLB geometry budgets without loading referenced resources."""
import json
import struct


def document(path):
    if path.stat().st_size > 512*1024**2:
        raise ValueError("Asset too large")
    if path.suffix.lower() != ".glb":
        return json.loads(path.read_text(encoding="utf-8-sig"))
    with path.open("rb") as f:
        head = f.read(20)
        if len(head) != 20:
            raise ValueError("Truncated header")
        magic, version, length, size, kind = struct.unpack("<4sIII4s", head)
        if (magic != b"glTF" or version != 2 or kind != b"JSON" or length != path.stat().st_size
                or size % 4 or size+20 > length or size > 32*1024**2):
            raise ValueError("Invalid GLB container")
        return json.loads(f.read(size).decode("utf-8"))


def integer(n):
    if type(n) is not int or not 0 <= n < 2**32:
        raise ValueError("Invalid index or count")
    return n


def run(case):
    doc = case["asset_data"] if "asset_data" in case else case
    if doc["asset"]["version"] != "2.0":
        raise ValueError("Expected glTF 2.0")
    scene = integer(case.get("scene_index", doc.get("scene", 0)))
    stack = list(doc["scenes"][scene].get("nodes", []))
    seen, meshes, rows = set(), set(), []

    def count(accessor):
        return integer(doc["accessors"][integer(accessor)]["count"])

    while stack:
        idx = integer(stack.pop())
        if idx in seen:
            raise ValueError("Cycle or multiple parents")
        seen.add(idx)
        node = doc["nodes"][idx]
        stack.extend(node.get("children", []))
        if "mesh" not in node:
            continue
        mesh = integer(node["mesh"])
        meshes.add(mesh)
        instancing = node.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        instances = 1
        if instancing is not None:
            counts = {count(v) for v in instancing["attributes"].values()}
            if len(counts) != 1 or min(counts) < 1:
                raise ValueError("Mismatched instance data")
            instances = counts.pop()
        for p, prim in enumerate(doc["meshes"][mesh]["primitives"]):
            vertices = count(prim["attributes"]["POSITION"])
            n = count(prim["indices"]) if "indices" in prim else vertices
            mode = integer(prim.get("mode", 4))
            if mode > 6 or mode == 4 and n % 3:
                raise ValueError("Invalid primitive")
            triangles = n//3 if mode == 4 else max(0, n-2) if mode in (5, 6) else 0
            rows.append(dict(node=idx, mesh=mesh, primitive=p, instances=instances,
                             triangles=triangles*instances, vertex_entries=vertices*instances))
    totals = dict(triangles=sum(r["triangles"] for r in rows),
                  primitive_submissions=len(rows), distinct_meshes=len(meshes),
                  vertex_entries=sum(r["vertex_entries"] for r in rows))
    over = []
    for key, limit in case.get("budgets", {}).items():
        if totals[key] > integer(limit):
            over.append(key)
    costs = {}
    for row in rows:
        entry = costs.setdefault(row["mesh"], dict(mesh=row["mesh"], triangles=0, submissions=0))
        entry["triangles"] += row["triangles"]
        entry["submissions"] += 1
    ranked = sorted(costs.values(), key=lambda r: (-r["triangles"], r["mesh"]))
    return dict(mesh_costs=ranked, scene=scene, totals=totals, over=sorted(over),
                heaviest=sorted(rows, key=lambda r: -r["triangles"])[:10])


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--scene", type=int)
    parser.add_argument("--max-triangles", type=int)
    args = parser.parse_args()
    try:
        case = document(args.case)
        if args.scene is not None:
            case["scene_index"] = args.scene
        if args.max_triangles is not None:
            case.setdefault("budgets", {})["triangles"] = args.max_triangles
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

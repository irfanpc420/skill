# glTF Performance Engineer

Inspect glTF 2.0 or GLB scene costs for web viewers and mobile games. Use for repeated mesh instances, primitive budgets and geometry regressions.

> $gltf-performance-engineer Inspect the shipped scene, locate expensive primitives and confirm a geometry reduction without losing visual quality.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py examples/case.json --scene 1 --max-triangles 8
```

## How to read the result

Supply .gltf or .glb directly, or wrap an asset_data object in the sample budget format. Select --scene for a zero-based scene index. The default is the declared scene or scene zero. The GLB reader inspects only the initial JSON chunk. No external buffer, image or URL is opened.

Triangle lists use index count divided by three or POSITION count for nonindexed geometry. Strips and fans use count minus two. Points and lines contribute no triangles. EXT_mesh_gpu_instancing multiplies geometry by instance count. The logical primitive count omits renderer-specific passes and batching. Vertex entries may include shared attributes more than once. Culling, degenerates, texture residency and actual GPU time require a renderer.

The sample is a synthetic metadata fixture. One regular quad and four instances of the same mesh total ten triangles across two logical submissions. Scene one selects a different strip with two triangles.

## Install

Keep the folder intact. Use `~/.agents/skills/gltf-performance-engineer` for Codex, `~/.claude/skills/gltf-performance-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Scene geometry budget](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

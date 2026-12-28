---
name: gltf-performance-engineer
description: "Inspect glTF 2.0 or GLB scene costs for web viewers and mobile games. Use for repeated mesh instances, primitive budgets and geometry regressions."
---

# glTF Performance Engineer

1. Obtain the actual exported file, startup scene and device budget. Record renderer version, enabled extensions, camera path and target screen size. Keep the authoring source intact. Compare before and after using identical scene selection.
2. Run the local inventory. Distinguish unique mesh storage from geometry submitted across visible instances. Compare logical primitive count with a renderer capture. Review materials, transparency, skinning, shadows and additional passes separately.
3. Inspect the highest-cost node and primitive in the editor. For repeated geometry test instancing. For too much visible geometry test screen-space LOD or simplification while preserving UV seams and silhouettes. If vertices dominate, inspect attribute splits. Compression alone need not reduce processed vertices.
4. Re-export a candidate. Validate it with a dedicated glTF validator, compare corresponding camera frames and check skin deformation and materials. Measure frame time and loading on a representative low-end device.
5. Keep scene, mesh and primitive indices in the report. Record which limits the static estimate crosses and which runtime measurements support the optimization. Flag unsupported extension semantics explicitly.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

Supply .gltf or .glb directly, or wrap an asset_data object in the sample budget format. Select --scene for a zero-based scene index. The default is the declared scene or scene zero. The GLB reader inspects only the initial JSON chunk. No external buffer, image or URL is opened.

Triangle lists use index count divided by three or POSITION count for nonindexed geometry. Strips and fans use count minus two. Points and lines contribute no triangles. EXT_mesh_gpu_instancing multiplies geometry by instance count. The logical primitive count omits renderer-specific passes and batching. Vertex entries may include shared attributes more than once. Culling, degenerates, texture residency and actual GPU time require a renderer.

The sample is a synthetic metadata fixture. One regular quad and four instances of the same mesh total ten triangles across two logical submissions. Scene one selects a different strip with two triangles.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Select a mesh for LOD work

Use `mesh_costs` to rank repeated geometry across all visible-scene nodes in the file, including GPU instance counts. Check the matching primitive rows before simplifying. Compare the same scene and camera on target hardware. A high triangle share suggests an LOD experiment, while high submissions warrant a batching experiment. Visibility and GPU time require runtime traces.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Compare both example scenes. Identify the mesh that should get the first LOD experiment and explain repeated use.

**Expected evidence** · Scene zero charges ten triangles and two primitive submissions to mesh zero. Scene one charges two triangles to mesh one.

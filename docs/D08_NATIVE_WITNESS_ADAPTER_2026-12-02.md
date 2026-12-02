# D08 — Blender 5.3 evaluated-mesh witness adapter

**Status:** isolated host-tested adapter and native runner prepared; Blender-native execution **NOT RUN**. No product integration.

## Purpose and boundary

The adapter reads a probe object's evaluated mesh using evaluated_get(depsgraph) and to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph), then always calls to_mesh_clear() in finally. It is read-only: it does not change objects, mesh data, modifier settings, node groups, or links.

The named probe modifier must be the object's final Geometry Nodes modifier. The adapter captures the final evaluated output of that modifier. It does **not** inspect or rewire internal Geometry Nodes stages. To compare Boolean output and post-cleanup output, the native fixture must provide separate probe objects whose final GN outputs expose those respective stages. No probe fixture was created or executed in this environment.

## Captured evidence

- POINT coordinates and normals;
- EDGE endpoint identities, birth values, seam and sharp flags;
- FACE ordered vertex/edge loops, material index, smooth flag and normals;
- CORNER loop-to-vertex/edge correspondence and corner normals;
- all supported generic mesh attributes on POINT/EDGE/FACE/CORNER domains, with unsupported types rejected by default;
- every UV layer, material slot names and object world matrix;
- separate topology, geometry, payload and full-snapshot SHA-256 digests.

Identity and birth attribute names are explicit inputs. Missing, wrong-domain, duplicate, unsupported, non-finite or internally inconsistent data fails closed. Stable POINT and EDGE identities are mandatory for birth certification. A positive POINT birth is accepted only when it has exactly two incident EDGE records and both carry the same birth ID. Same-ID EDGE endpoint rebind is reported only when stable identity attributes exist in both snapshots.

## Host-only results

Environment: CPython 3.13.5, Linux x86_64.

- 17/17 host tests PASS under each PYTHONHASHSEED 0, 1, 42 and 12345: **68/68 executions**.
- 0 failures, 0 errors, 0 skips.
- Python compilation: **3/3 PASS**.
- Fixture IDs W01–W17 are recorded in evidence/d08_native_witness_fixture_manifest.json.
- Host run record: evidence/d08_native_witness_host_results.txt.
- Source/test/runner/fixture/log hashes: evidence/d08_native_witness_adapter_manifest.json.

The tests cover exact POINT/EDGE birth pairs, same-ID endpoint rebind, topology-vs-coordinate digest separation, UV/material/arbitrary attribute capture, fail-closed handling, face-loop order and to_mesh_clear() on both success and failure. They use duck-typed host objects and do not prove Blender API compatibility.

## Native blocker

The required executable /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent, and /workspace is not mounted. Exact Blender 5.3.0 build 02f0899d78e3 was therefore not available. The native runner tests/blender_53_d08_native_witness.py was syntax-compiled but **not run**. No native mesh, Boolean, cleanup, UV, normal, seam, island, GUI, or timing result is claimed.

## Exact native invocation after runtime restoration

Use two independently prepared probe objects, one exposing the Boolean output and one exposing the post-cleanup output as the final GN modifier. For each object, supply the exact POINT/EDGE identity and birth attribute names from the recovered updater manifest. Example:

    blender -b --factory-startup --disable-autoexec --threads 2 \
      --python-exit-code 17 --python tests/blender_53_d08_native_witness.py -- \
      --object D08_Boolean_Probe --modifier D08_Boolean_Output \
      --point-id-attribute zb_point_id --edge-id-attribute zb_edge_id \
      --point-birth-attribute zb_point_birth --edge-birth-attribute zb_edge_birth \
      --out evidence/d08_boolean_snapshot.json

The illustrative attribute names above are placeholders, not asserted product attributes. They must be replaced with verified names from the actual D08 candidate. First verify blender --version contains Blender 5.3.0 and build 02f0899d78e3. Then run the unchanged 40-case 0.1.0 geometry baseline before any native optimization probe.

## Frozen baseline and safety

- Main/tag: 367aacffa24b4267b82b87262c35d538a687687f.
- Released z_bend.py: 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Research branch: impl/research-0.1.0-d08-batch-collapse, exact merge base remains 0.1.0.
- No product source, release asset, public input ID, R40–R43, pre.5, TEST17, TEST20/22/23/24, or Z UV Pack change.
- No Actions, CI, hosted runner, paid resource, release, PR, merge or promotion.

## Next step

When the pinned runtime is restored: verify its exact version/build; create two non-destructive probe objects from the recovered D08 candidate; capture actual Boolean and post-cleanup meshes; validate POINT/EDGE births and same-ID endpoint rebind; then run the unchanged 40-case 0.1.0 geometry baseline first if not already run in that environment. Native A/B and performance remain separate gates.

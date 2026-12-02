# D08 saved input-object snapshot provenance — 2026-12-02

**Status:** host-only contract and report-binding tests PASS; Blender-native execution NOT RUN. No product changes.

## Purpose

The previous four-probe runner recorded `input_object_snapshot_sha256` in its four reports and aggregate summary, but did not save the original source-object snapshot. That made the digest internally consistent but not independently reproducible from retained evidence.

This isolated revision saves exactly one `input_object.snapshot.json` from the first source object. The remaining three probe objects must produce the same canonical source snapshot digest, including object transform. The runner adds the fixed filename, canonical digest and raw file SHA-256 to every report and the aggregate summary. It refuses any non-empty output directory, so each run must use a fresh evidence folder.

The saved snapshot uses the existing strict witness schema and contains source POINT/EDGE/FACE/CORNER topology, coordinates, normals, UV layers, material slots, all supported named attributes, unsupported-attribute list and `matrix_world`. Strict attribute/normal capture remains fail-closed. The new host validator independently recomputes raw file SHA-256, canonical snapshot SHA-256, topology, geometry and payload digests; it checks counts/domains, dense snapshot-local source indices, 4×4 transform, finite values and report/summary binding.

## Host-only verification

Environment: CPython 3.13.5, Linux x86_64, glibc 2.41.

- 26/26 tests PASS for each `PYTHONHASHSEED` 0, 1, 42 and 12345: **104/104 executions**.
- 0 failures, 0 errors, 0 skips.
- `py_compile`: **5/5 PASS** (two modules, two host test files, updated Blender runner).
- Synthetic fixture: 3 points, 2 edges, no faces/corners, two named user attributes and a 4×4 object transform. Four synthetic reports exercise Slice/Planar Support × Boolean/post-cleanup.
- Negative cases include missing/symlinked files, raw-byte tampering, canonical-content tampering after raw-hash refresh, topology/geometry/payload digest mismatch, invalid domains/counts, unsupported attributes, non-finite values, missing transform matrices and report/summary hash disagreement.

Exact SHA-256 values are in `research/d08_input_snapshot_manifest.json`, `research/D08_INPUT_SNAPSHOT_SHA256SUMS.txt` and `evidence/d08_input_snapshot_host_results.json`. The full test log is `evidence/host_test_runs.txt`.

## Native blocker and limits

`/workspace` is absent and the prescribed executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is unavailable. Blender 5.3.0 build `02f0899d78e3` was not launched. The runner was syntax-compiled only; no real `.blend`, original mesh snapshot, Boolean output, cleanup, seam certificate, 40-case geometry rerun, GUI or performance measurement was produced. The host fixture is not product geometry.

The new file closes the evidence-provenance design gap only when the runner is executed in the pinned Blender runtime. It does not create stable cross-snapshot POINT/EDGE IDs and does not resolve the owner-only seam/manifold policy.

## Preservation and next step

Main/tag remain `367aacffa24b4267b82b87262c35d538a687687f`; released `z_bend.py` remains 545888 bytes with SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`. R40–R43, 46 public input IDs, pre.5, TEST17, historical TEST20/22/23/24, and Z UV Pack were not changed. Workflow blobs match main; no Actions/CI, paid compute, PR, release, merge or promotion was used.

Next: verify the exact Blender 5.3.0 build, run the unchanged 40-case 0.1.0 geometry baseline first, then execute the four-object probe runner and run the new wrapper audit against the emitted `input_object.snapshot.json`.

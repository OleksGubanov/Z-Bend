# D08 research after frozen 0.1.0

Status: research only. Product source and release asset remain unchanged.

## Exact baseline inspected

- Base commit: 367aacffa24b4267b82b87262c35d538a687687f
- Source Git blob: 1b972f313b8d2697274e28d194aad6d59c8f344c
- Source SHA-256: 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- Release asset: z_bend.py, 545888 bytes, same SHA-256.
- Required runtime: Blender 5.3.0 build 02f0899d78e3.

## D08 path audited in the frozen source

| Function | Lines | Responsibility |
|---|---:|---|
| build_axis_cut | 2880–3120 | Analytical Mesh Circle(3) cutter; FLOAT DIFFERENCE + INTERSECT; remove cutter faces; strip face-less remnants; exact station projection; R26 Merge at 1e-6; partition/origin postconditions |
| build_cut_birth | 3163–3238 | Re-derive POINT birth by nearest prior POINT and coordinate; re-derive EDGE birth from nearest prior EDGE plus both endpoint-on-segment checks; ambiguous lineage remains -1 |
| cleanup_cut_candidate | 3239–3255 | Necessary filter: positive point birth and exactly two incident edge IDs equal to that birth |
| cleanup_classify | 3256–3271 | Protect source/coincident points; classify candidates, non-candidates and unknowns |
| build_cleanup_one | 3331–3493 | Serial one-point collapse; incidence, seam/sharp, planar face, collinearity, strict-interior and UV checks; exact POINT/EDGE/FACE/CORNER identity maps; transfer named attributes; accept only after count/coordinate/correspondence certificates |
| build_cleanup_slice_vertices | 3494–3527 | Repeat one safe collapse at a time and stop when no safe candidate remains |
| build_cut_boundary_agreement | 3528–3570 | Current cut-born open edges; equal counts; nearest midpoint plus unordered endpoint comparison in both directions |
| build_peel_pair | 3571–3631 | Clean both halves independently; commit both only when their seams agree; otherwise keep both raw only if raw seam agrees |
| build_axis_repeat | 3646–3791 | Ordered immutable cut plan; completed left parts accumulated as instances; realize once before per-island end weld; final seam and plane checks |
| build_island_slicing | 4392–4485 | Original Mesh Islands split and sliced independently; accumulate without cross-island weld |

## Safe research order

1. FLOAT partition: profile the actual Difference/Intersect pair and downstream cleanup separately. Keep cutter, solver, stations, EPS, provenance and all postconditions unchanged.
2. POINT/EDGE birth: preserve the conservative unknown=-1 path. Any faster lookup must prove the same actual predecessor edge and both endpoint-on-segment relations; Boolean-interpolated integer IDs are not provenance.
3. Paired cleanup/seam: current source compares edge counts and geometric endpoints in both directions. The host oracle also tests unique one-to-one matching to expose ambiguous duplicate matches. This is a research check, not a product change.
4. Batch collapse: batch only closed, pairwise-disjoint one-rings, affected edges/faces/corners, unique destinations and disjoint retained-edge maps. Preserve ascending source-index order. Anything uncertain remains on the unchanged serial path. Require whole-batch POINT/EDGE/FACE/CORNER, UV and attribute certificates.
5. Island accumulator: current Repeat + Join does not weld across islands. An instance accumulator is only a candidate if it preserves order, sticky validity, topology and all named data in Blender 5.3.

## Prepared fixtures and host checks

The separate manifest contains 40 planned native cases: standard/dense curved quad sheets × 1/4/8/16 disconnected islands × 1/4/8/12/24 cuts. The station list avoids source grid columns. Timing contract: two warmups and six interleaved pairs; dirty depsgraph evaluation only, with graph build and mesh extraction measured separately.

Local CPython 3.13.5 host oracle run: 36/36 PASS, 0 FAIL, 0 SKIP. py_compile passed for the host oracle, its tests and the native harness. These are mathematical/identity models, not Blender geometry or GN certification.

## Native blocker

The required executable path /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender was checked and is absent. No Blender process was started and no other version was substituted. Therefore the native fixture matrix, corrected full geometry rerun, D08 timing and GUI layout are NOT RUN. The 40 cases remain PLANNED_NOT_EXECUTED. No 16–32 ms claim is made.

Next: when the exact local binary is available, verify its version/build first; run a baseline self-control; profile the 40-case matrix; then add one isolated candidate at a time with A/B against this exact 0.1.0. Pair D08 A/B with whole-root socket/Selective/Preview/R42 gates. Keep pre.5 and TEST17 only for their existing unchanged cases.

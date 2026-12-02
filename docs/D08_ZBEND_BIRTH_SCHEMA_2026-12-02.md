# D08 — frozen 0.1.0 birth-attribute schema binding

Status: isolated host-only schema bridge. Blender 5.3.0 native observation NOT RUN. Product unchanged.

## Frozen source
- main/tag: 367aacffa24b4267b82b87262c35d538a687687f / v0.1.0
- z_bend.py: 545888 bytes; blob 1b972f313b8d2697274e28d194aad6d59c8f344c
- SHA-256: 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- D08 birth constants: source lines 3121–3125; build_cut_birth: 3164–3239; cleanup_cut_candidate: 3241–3255.

## Actual private attribute schema
| Stage | Domain | Attribute | Type |
|---|---|---|---|
| Slice | POINT | Z_Bend_SliceBirth | INT |
| Slice | POINT | Z_Bend_SliceBirthX | FLOAT |
| Slice | EDGE | Z_Bend_EdgeBirth | INT |
| Planar support | POINT | Z_Bend_SupportBirth | INT |
| Planar support | POINT | Z_Bend_SupportBirthStation | FLOAT |
| Planar support | EDGE | Z_Bend_EdgeBirth | INT |

POINT birth: 0 is pre-stage, positive values are chronological Boolean steps, -1 is unproven. The station field is retained with the point birth. EDGE birth is inherited only when both output endpoints lie on the same sampled predecessor segment; a new positive step is assigned only to an edge whose endpoints lie on the actual current cut plane and whose midpoint is away from the sampled predecessor segment; otherwise it remains -1.

The exact cleanup candidate is local: positive POINT birth, exactly two incident EDGE records, and both EDGE births equal to that point birth. No new global manifold or seam rule was added.

## Identity correction
The D08 birth stage does not write persistent mesh POINT-ID or EDGE-ID attributes. The witness adapter falls back to evaluated-mesh indices; these are valid only within one snapshot. They cannot prove same-ID EDGE endpoint rebind across snapshots. The earlier adapter helper required stable IDs and was therefore incompatible with the actual 0.1.0 birth schema. The new bridge in the archive supplies exact birth names, validates station data, certifies local incidence and explicitly reports the identity scope. Do not invent point_id/edge_id attributes.

## Host evidence
- CPython 3.13.5.
- 18/18 tests per PYTHONHASHSEED 0, 1, 42, 12345: 72/72 PASS.
- py_compile: 2/2 PASS.
- module SHA-256: 6431781d30ed0072eb7b8c9803b98b02dcb1ff7656e44e714567130939fd92c0
- tests SHA-256: 33eb95e86463ab5d9ff49aab001c72016a08b9de41ef67ae5c0c612752c442ce
- fixture manifest SHA-256: 3af5c3698d8160dfe89ef011f77f7c3a108a66cbc1914e04003b5a8525af3b5d
- results SHA-256: d0462e34c38f406b0876556f56129ca13721167c1198ff628655073450aee098
- evidence manifest SHA-256: e23716c098f9755b5bd26edd30ccf555f79fcb97d5be338941681575fd624624

Source, tests, fixture manifest, result log and evidence manifest are in the archive. Archive SHA-256: 61234779099e1fa41d446919ab6fab8d4310294cb77d00cccf5a845a86b1eced (8661 bytes). Full report is included in the archive.

## Native blocker
/workspace is absent and /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent/not executable. Blender 5.3.0 build 02f0899d78e3 was not run. The 40-case baseline, native Boolean birth/Sample Nearest, paired cleanup/seam, FLOAT partition, 1/4/8/16 native performance and GUI layout remain NOT RUN. No 16–32 ms claim.

No product source, 46 public input IDs, R40–R43, main, tag, release asset, pre.5, TEST17, historical TEST20/22/23/24 or Z UV Pack changed. No Actions, CI, PR, release, merge or promotion.

Next: when exact Blender 5.3.0 is restored, run the unchanged 40-case baseline first; then capture actual slice and Planar support birth attributes on separate Boolean and post-cleanup probes.
# D08 — independent closed-one-ring batch-collapse study

**Status:** host-only prescribed-topology model. Native Blender gate NOT RUN. No product change.

## Baseline

- Frozen main/tag: `367aacffa24b4267b82b87262c35d538a687687f` / `v0.1.0`.
- `z_bend.py`: 545888 bytes; Git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- This is an isolated research branch created directly from the frozen baseline. Only research artifacts are added.
- R40–R43 are unchanged. R42 remains input-only 0.02 normalization for two conflicting positive public inputs before conversion/allocation; no geometry/Snap/Mapping reserve and no new incompatible-Freeze policy.

## Model

A candidate requires positive POINT birth, exactly two incident EDGE records with matching birth, one incident face in this model, strict interior collinearity within EPS=1e-6, and identical source EDGE payloads.

A batch requires pairwise-disjoint closed one-rings over POINT, EDGE and FACE domains plus unique replacement edges. Conflicts are rejected from one batch and deterministically first-fit colored into separate batches.

Sequential execution re-certifies each candidate using persistent IDs after every rewrite. Batch execution applies disjoint loop rewrites in one topology rebuild and performs one global structural certificate while retaining one local certificate per candidate.

Retained modeled POINT/EDGE/FACE/CORNER payloads are compared exactly. Removed generated POINT/CORNER payloads are retained in an audit ledger. This is not a claim about Blender attribute interpolation or transfer.

## Results

- 18/18 unit tests PASS; 3/3 py_compile PASS.
- Disjoint 1/4/8/16 candidate fixtures: one batch each; canonical model output equals sequential execution.
- Overlap fixture: single batch rejected; deterministic coloring produces two batches; staged result equals sequential result.
- Coincident-coordinate 1/4/8/16 island fixtures: zero cross-island edges; batch result equals sequential.
- 200 randomized seeds with candidate counts 1–16 and shuffled sequential order: zero model mismatches.
- At 16 candidates, the model uses one global certificate and one topology rebuild versus 16 sequential rebuilds/certificates.
- Final CPython medians (batch/sequential): 1 candidate 0.404/0.387 ms (0.96x, batch slightly slower); 4 candidates 1.490/1.870 ms (1.26x); 8 candidates 3.099/4.718 ms (1.52x); 16 candidates 6.199/13.613 ms (2.20x). The sequential reference performs one initial copy, then in-place per-candidate re-certification/rebuild. An earlier timing with a full copy at every sequential step was discarded as biased. These are host-model timings only.

## Limitations and blocker

The required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` with exact build `02f0899d78e3` is absent; `/workspace` is not mounted.

NOT_RUN: unchanged 40-case geometry rerun; native Boolean POINT/EDGE correspondence; paired cleanup/seam certification; actual GN batch cleanup; native 1/4/8/16 island accumulator and performance; GUI layout. No universal V01–V16 certification or 16–32 ms claim.

The model does not certify Blender's UV, normal, material, seam/sharp, arbitrary-attribute or triangulation transfer. The one-face boundary fixture is intentionally narrow.

## Next native step

When the exact Blender 5.3.0 build is available, run the unchanged 40-case 0.1.0 geometry baseline first. Then instrument the accepted cleanup on identical Boolean outputs. Consider batching only if actual closed one-rings are disjoint and native A/B preserves topology, UV, normals, materials, sharp/seam flags, arbitrary attributes, warnings, Selective/Only Selective, all 46 public input IDs and final triangulation. Otherwise keep sequential cleanup.


## D08 conflict-index follow-up — 2026-12-01

The host-only comparison of pairwise, exact bitset-only and spatial+bitset conflict graph builders is documented in docs/D08_CONFLICT_INDEX_2026-12-01.md. Exact fixture hashes are in research/d08_conflict_index_fixture_hashes.txt. Pairwise remains faster for the usual 1–12 candidates; spatial bucketing adds overhead over bitset-only. No product code was changed or promoted.

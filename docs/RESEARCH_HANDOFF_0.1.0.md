# Z-Bend 0.1.0 — live research handoff

## Frozen baseline

- Main and tag `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- `z_bend.py`: 545888 bytes; Git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- R40–R43 remain frozen. R42 is input-only 0.02 normalization for two conflicting positive inputs before conversion/allocation; zero opposite input does not trigger it. No geometry/Snap/Mapping reserve and no new incompatible-length Freeze policy.
- Release geometry coverage is 26 planned scopes across two local runs, not one all-green run. Corrected editing rerun 115/115 PASS; unchanged A/B 132/132 pre.5 and 132/132 TEST17; generator 57/57; Final Position 57/57; Selective stack 10/10; Preview 28/28; R42 30/30; host 36/36. Eleven historical non-strict TEST13 observations remain observations, not PASS.

## Independent research branches

Observed heads:
- `impl/research-0.1.0-d08`: `d3446ac18a10070c5f3f8d86718ea966eb964a81`.
- `impl/research-0.1.0-d08-r2`: `d88a6d5cae75fee9e177d266565050ebd64dec6d`.
- `impl/research-0.1.0-d08-bucket-order`: `a2856b11b72f3ce0b6dc74b430c80e69a9464ddd`.
- `impl/research-0.1.0-d08-f32-birth`: `9a97049f9089082b56a284bdabf0739be4c40d0b`.
- `impl/research-0.1.0-d08-evidence-map`: `0265e1979759146ca276226806eabad8436e6af8`.
- Current independent study: `impl/research-0.1.0-d08-batch-collapse`, created directly from frozen baseline. It adds only research code, fixtures, tests, evidence and documentation.

The seam-policy question remains OPEN: require unique one-to-one EDGE correspondence, or accept any perfect matching/equal edge multiplicities. No product semantic choice has been made.

## Current D08 batch-collapse study

See `docs/D08_BATCH_COLLAPSE_CHECKPOINT.md`, `research/d08_batch_collapse_manifest.json` and `evidence/d08_batch_collapse_host.json`.

Host-only results: 18/18 unit tests PASS, 3/3 py_compile PASS, 200 randomized commutativity seeds, disjoint 1/4/8/16 candidate fixtures, overlapping-ring rejection and coincident-coordinate 1/4/8/16 island fixtures. Canonical modeled outputs match sequential execution. The Python microbenchmark is reference-model timing only, not Blender/modifier performance.

The complete source/test/runner/fixture package is attached to this conversation as `ZBend_D08_BATCH_COLLAPSE_2026-12-01.tar.xz`; archive SHA-256: `bd425224357584615b539b977c4c6b4395ee82f74dfa75efe43abba4b9f2ccbc`.

## Native gate and write safety

Required Blender 5.3.0 build `02f0899d78e3` is absent at the specified path. Native geometry rerun, Boolean birth probe, paired cleanup/seam certification, native island performance and GUI layout remain NOT_RUN. No universal V01–V16 certification or 16–32 ms claim.

The three workflows on main were inspected and are identical on this new branch: native workflow ignores push to `impl/**`; nightly workflow is scoped to `qa/nightly-stabilization-5.3`; TEST20 workflow PR base is `impl/test17-fast-cleanup`. No PR targets this branch. Existing draft PRs #1–#3 were left untouched. Commit message uses `[skip ci]`. No Actions, CI, paid compute, release, merge or promotion. Main, tag, release asset, pre.5, TEST17 and historical TEST20/22/23/24 remain untouched. Z UV Pack was not touched.

## Next step

With the exact pinned Blender binary, run the unchanged 40-case 0.1.0 baseline first. Then instrument accepted cleanup on identical Boolean outputs and measure actual closed-one-ring overlap. Only consider a native batch A/B if topology, UV, normals, materials, sharp/seam state, arbitrary attributes, warnings, Selective/Only Selective, all 46 public socket IDs and final triangulation remain identical; otherwise retain sequential cleanup.

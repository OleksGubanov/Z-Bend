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
- Current independent study: `impl/research-0.1.0-d08-batch-collapse`, created directly from frozen baseline. It adds only isolated research artifacts; the full source/test/runner bundle is attached to the conversation.

The seam-policy question remains OPEN: require unique one-to-one EDGE correspondence, or accept any perfect matching/equal edge multiplicities. No product semantic choice has been made.

## Current D08 batch-collapse study

See `docs/D08_BATCH_COLLAPSE_CHECKPOINT.md`, `research/d08_batch_collapse_manifest.json` and `evidence/d08_batch_collapse_host.json`.

Host evidence (CPython 3.13.5, Linux x86_64): 18/18 unit tests PASS; 3/3 py_compile PASS; 200 randomized commutativity seeds; disjoint 1/4/8/16 candidate fixtures; overlapping-ring rejection; coincident-coordinate 1/4/8/16 island fixtures with zero cross-island edges. Canonical model outputs match sequential execution. Final CPython medians (batch/sequential): 0.404/0.387 ms at 1 candidate, 1.490/1.870 ms at 4, 3.099/4.718 ms at 8, 6.199/13.613 ms at 16. A preliminary timing that copied the full mesh at every sequential step was discarded as biased. These timings are strictly reference-model results, not Blender or modifier timing.

The complete source/test/runner/fixture package is attached as `ZBend_D08_BATCH_COLLAPSE_2026-12-01.tar.xz`; archive SHA-256: `91781f67a186e8eb0b741b1460ad9aac4f3f46d5bf8b00d833fd19d37ac45dd8`.

## Native gate and write safety

Required Blender 5.3.0 build `02f0899d78e3` is absent at the specified path. Native geometry rerun, Boolean birth probe, paired cleanup/seam certification, native island performance and GUI layout remain NOT_RUN. No universal V01–V16 certification or 16–32 ms claim.

The three workflows on main were inspected and are identical on this new branch: native workflow ignores push to `impl/**`; nightly workflow is scoped to `qa/nightly-stabilization-5.3`; TEST20 workflow PR base is `impl/test17-fast-cleanup`. No PR targets this branch. Existing draft PRs #1–#3 were left untouched. Commit message uses `[skip ci]`. No Actions, CI, paid compute, release, merge or promotion. Main, tag, release asset, pre.5, TEST17 and historical TEST20/22/23/24 remain untouched. Z UV Pack was not touched.

## Next step

With the exact pinned Blender binary, run the unchanged 40-case 0.1.0 baseline first. Then instrument accepted cleanup on identical Boolean outputs and measure actual closed-one-ring overlap. Only consider a native batch A/B if topology, UV, normals, materials, sharp/seam state, arbitrary attributes, warnings, Selective/Only Selective, all 46 public socket IDs and final triangulation remain identical; otherwise retain sequential cleanup.


## 2026-12-01 — D08 host revalidation and native blocker

- Revalidated six supplied D08 research archives: archive hashes and **59/59 internal checksum entries** pass.
- Re-ran six host suites on CPython 3.13.5: **151 test executions PASS**, **27 Python files compile**, and six host runners exit 0. These are host-only model checks; not Blender geometry or product performance.
- Exact fixture-manifest hashes, archive SHA-256 values, rerun metrics and current native blockers: [D08 host revalidation](D08_HOST_REVALIDATION_2026-12-01.md) and [machine-readable evidence](../evidence/d08_host_revalidation_2026-12-01.json).
- Rechecked main/tag/release asset identity and the three workflow blobs. Current branch pre-write head was `a37d7cf07edd80fc2aa026cbb98b85f1519a1809`; branch remained 2 ahead / 0 behind the exact release. The commit is documentation/evidence only and uses `[skip ci]`.
- Required Blender 5.3.0 build `02f0899d78e3` remains absent at the prescribed path. Native 40-case rerun, FLOAT Boolean partition, actual POINT/EDGE correspondence, paired cleanup/seam certification, native island accumulator/performance and GUI layout remain NOT RUN.
- Open owner decision `D08-SEAM-UNIQUE-EDGE-POLICY` remains unresolved; no semantic changes. Existing PRs #1–#3 and other research branches were left untouched. The branch `impl/research-0.1.0-d08` is excluded because its diff modifies product source and workflows.
- **Next step:** verify the exact Blender build when available; run the unchanged 40-case 0.1.0 baseline first, then the native D08 probes and A/B gates. No release, merge or promotion is authorized.

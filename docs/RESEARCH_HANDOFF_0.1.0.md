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


## 2026-12-01 — D08 conflict graph: spatial buckets vs exact bitsets

- Continued only on impl/research-0.1.0-d08-batch-collapse. Pre-write branch head lease was verified at 124d332c5319ea83c222ee82bd7bfca9f423a705 (compare to branch alias: identical, 0 ahead / 0 behind); the branch remains based directly on frozen 0.1.0.
- Added isolated host research code, runner and tests. Module SHA-256: 5166b1304cb7c2cce49b22813c26d9027036a689ad35cdf2376684dfe384b572. Runner: d776979d4ee0c6aa8755565ef6a052d3704b97bb2c35e05c2383a878c2d53412. Tests: e7195e372beb464ccf32c81a52efa17d9d38c577853ebd4dead9fcfe62d3ba74.
- Added exact 33-fixture SHA list at research/d08_conflict_index_fixture_hashes.txt (SHA-256 78d8de3e51eb2bf092842c21b06abf5558ae54e389a321182feb1bed9b63ac6e). Full manifest SHA-256 9bbdd454a7b7c10f8a3ed0e5b355705a9172c0382e0a71e792e8c19a39549050; host evidence SHA-256 a2a0a3670357effcf9d5fb53e9800d62bd502e8cde536ab3e6b7cba3fddf8eb9.
- Previous batch-collapse regression 18/18 PASS; new conflict-index suite 17/17 PASS; py_compile 6/6. 300 randomized positions +500 dense/sparse adversarial fixtures and 100 input-order shuffles had zero adjacency or coloring mismatches against the pairwise reference. Benchmarked 33 fixtures across sparse, dense-chain and single-bucket patterns at 1/4/8/12/16/24/32/48/64/96/128 candidates.
- CPython graph-build medians: pairwise wins at 1–12 candidates; bitset-only is near parity at 24 and wins more consistently at 32–48+ (about 4.9–7.3× at 128). Spatial+bitset was slower than bitset-only in every tested pattern. No product adoption or adaptive threshold is recommended for the typical 1–12 / occasional 24 workload.
- Standalone report: docs/D08_CONFLICT_INDEX_2026-12-01.md. Exact fixture hashes: research/d08_conflict_index_fixture_hashes.txt. Machine-readable evidence/d08_conflict_index_summary.json records all 33 benchmark medians. Product code and public sockets remain unchanged.
- Workflow files were re-fetched from main and target and blob SHAs matched. blender-5_3-native.yml ignores impl/** pushes; nightly-local-runtime.yml only targets qa/nightly-stabilization-5.3; test20-symmetry.yml only targets PRs to impl/test17-fast-cleanup. No PR targets this branch. Existing PRs #1–#3 and other research branches were left untouched. Writes use [skip ci]; no Actions, CI, paid resources, release, merge or promotion.
- Exact Blender 5.3.0 build 02f0899d78e3 remains unavailable at the prescribed path. Corrected 40-case geometry rerun, all native D08 gates, dirty-modifier performance and GUI layout remain NOT RUN. No V01–V16 or 16–32 ms claim. D08-SEAM-UNIQUE-EDGE-POLICY remains OPEN.
- Next step: if Blender 5.3.0 appears, verify the exact build and run the unchanged 40-case 0.1.0 geometry baseline first. Safe host-only follow-up: valence-scaled closed-one-ring cost analysis; do not introduce the current index into product code.


## 2026-12-01 — D08 closed-one-ring valence scaling

- Continued on `impl/research-0.1.0-d08-batch-collapse`; pre-write branch lease verified at `e4751b2b8a77b581ba93dd4aaaa8d13e7f9f28e8`; main remained `367aacffa24b4267b82b87262c35d538a687687f`. No open PR targets this branch; PRs #1–#3 retain their unrelated base branches.
- Added 162 deterministic host fixtures: ring sizes 4/8/16/32/64/128 × candidate counts 1/4/8/12/16/24/32/64/128 × disjoint/chain/clique4 patterns. Exact fixture hash list SHA-256: `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`.
- Reran batch-collapse 18/18, conflict-index 17/17 and new valence suite 7/7: **42/42 PASS**; py_compile 7/7. 250 randomized valence/overlap seeds and 100 input-order shuffles; pairwise, bitset and spatial+bitset graphs matched on 162/162 fixtures.
- Paired/interleaved CPython graph-only timing (3 warmups; 21 repetitions at <=32 candidates, 11 above): stable bitset crossover was 32 candidates for rings 4/8 and 64 for rings 16/32/64/128. Pairwise won all 1–16 candidate fixtures; bitset won 2/18 at 24, 9/18 at 32, and all 18 at 64/128. Spatial+bitset was slower than bitset-only on all 162 fixtures. This is synthetic host evidence only; certification, coloring, mesh mutation and GN are excluded. No product adoption.
- Compact branch manifest `research/d08_valence_cost_branch_manifest.json`; fixture list `research/d08_valence_cost_fixture_hashes.txt`; summary `evidence/d08_valence_cost_summary.json`; report `docs/D08_VALENCE_COST_2026-12-01.md`.
- Full source/test/runner/manifest/evidence archive attached in this conversation; SHA-256 `5d1ce0ea21aa71665cc36b0a9213856c78868a9d08aaa097bd04d6dd1463745b`. New module SHA `b3477de99529d220701cd58b8bf54936292fe10de0891be7bb955cfc6e0cee68`; runner `fc2665a1cad13cbd0f810515aab8e55e5c64979b57d3926922b4469a24c9f8bb`; tests `f08b5f429773a8074d2e122fd2352d8ddc2b0182b0eaede16badf0ed605dd0b6`.
- Blender 5.3.0 build `02f0899d78e3` remains unavailable; native 40-case baseline and all native D08/GUI gates remain NOT_RUN. R40–R43 and the seam edge-uniqueness question remain unchanged.
- Workflow blobs match main/target; native workflow ignores impl/** pushes, nightly is scoped to qa/nightly-stabilization-5.3, TEST20 PR base is impl/test17-fast-cleanup. Writes use [skip ci]; no Actions, CI, paid compute, release, merge or promotion.
- **Next step:** host-only end-to-end timing of candidate certification + graph build + deterministic coloring; if exact Blender 5.3.0 appears, verify build identity and run unchanged 40-case 0.1.0 baseline first.

## 2026-12-01 — correction of D08 valence artifact pointers

- A SHA audit after the previous checkpoint found that the branch-side fixture list and two compact JSON files had been manually transcribed with content mismatches. Those entries are superseded by this correction; the previous commit remains in history for traceability.
- The branch-side `research/d08_valence_cost_fixture_hashes.txt` is now explicitly a pointer. The exact 162-line canonical list is in the attached archive member with SHA-256 `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`. The archive SHA-256 is `5d1ce0ea21aa71665cc36b0a9213856c78868a9d08aaa097bd04d6dd1463745b`.
- Corrected branch manifest SHA-256: `4b1c2405db12e83910a0d24884fea1e4fe0de1f4132a75a19c98afc8d5fb03cf`; corrected summary SHA-256: `686c8c89b7c8ed909b7bdb9f9e316f7814ad88a3468d215de19927abb7a5dd7f`.
- The extracted archive was checksum-verified and all 42 host tests were rerun: PASS. Main, tag and product source remain unchanged.

## 2026-12-01 — D08 valence record SHA audit

- Recomputed the branch summary/manifest content hashes and synchronized their references. Correct branch manifest SHA-256: `4b1c2405db12e83910a0d24884fea1e4fe0de1f4132a75a19c98afc8d5fb03cf`; summary SHA-256: `686c8c89b7c8ed909b7bdb9f9e316f7814ad88a3468d215de19927abb7a5dd7f`.
- Branch-side fixture path is pointer-only. Exact 162-line fixture list remains in the attached archive member, SHA-256 `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`. Final archive SHA-256: `5d1ce0ea21aa71665cc36b0a9213856c78868a9d08aaa097bd04d6dd1463745b`.
- This supersedes the manually transcribed compact JSON hashes from the immediately preceding checkpoint. Product source and frozen release remain unchanged.

## 2026-12-01 — final D08 archive checksum

- Rebuilt the downloadable package after synchronizing the branch summary/manifest; verified the archive's internal SHA256SUMS and reran all 42 host tests after extraction.
- Final archive SHA-256: `5d1ce0ea21aa71665cc36b0a9213856c78868a9d08aaa097bd04d6dd1463745b`. The branch pointer and sidecar checksum now reference this exact archive. The canonical 162-fixture list is the archive member with SHA-256 `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`.
- Correct branch manifest SHA-256 `4b1c2405db12e83910a0d24884fea1e4fe0de1f4132a75a19c98afc8d5fb03cf`; summary SHA-256 `686c8c89b7c8ed909b7bdb9f9e316f7814ad88a3468d215de19927abb7a5dd7f`.


## 2026-12-01 — D08 full host pipeline: Pairwise vs exact Bitset

Pre-write lease: research branch was exactly `643ead9de6b8b298e2132b81131b86c1ce29bc5d`, identical to the target branch ref; frozen product base remains `367aacffa24b4267b82b87262c35d538a687687f`. Writes were made sequentially with a branch-head comparison after each commit. The current handoff update is on the same isolated `impl/research-0.1.0-d08-batch-collapse` branch.

### Added research artifacts

- `research/d08_pipeline_cost.py` — host reference path for discovery, certification, pairwise/bitset graph and deterministic first-fit.
- `research/run_d08_pipeline_cost.py` — reproducible paired CPython benchmark runner.
- `tests/test_d08_pipeline_cost.py` — exact pipeline parity, randomized and fail-closed tests.
- `research/d08_pipeline_cost_manifest.json` — frozen baseline, runtime, matrix, pointer/member hashes and aggregate results.
- `evidence/d08_pipeline_cost_summary.json` — compact aggregate results.
- `docs/D08_PIPELINE_COST_2026-12-01.md` — human-readable findings.
- Pointer files for the full 162 fixture hashes and per-fixture timing CSV. Full members are in archive `ZBend_D08_PIPELINE_COST_2026-12-01.tar.xz`.

### Verified host results

- Full suite: **58/58 PASS**, 28.025 s; Python compilation **6/6 PASS**.
- 162/162 matrix fixtures: exact graph, coloring and full-pipeline parity.
- 200 additional randomized full-pipeline seeds: no mismatch.
- 20 candidate-order permutations: deterministic first-fit batches preserved.
- Fail-closed checks: bad EDGE birth witness and positive-birth loose point rejected by both paths; zero-birth point excluded; no input mesh mutation; EPS remains `1e-6`.
- Matrix: ring sizes 4/8/16/32/64/128; candidate counts 1/4/8/12/16/24/32/64/128; patterns disjoint/chain/clique4.

### Full-pipeline medians (ms)

Values are medians across 18 fixture medians per candidate count. Pairwise/Bitset ratio above 1 means Bitset was faster.

| Candidates | Pairwise | Bitset | Pairwise / Bitset | Bitset wins |
|---:|---:|---:|---:|---:|
| 1 | 0.0335 | 0.0541 | 0.599× | 0/18 |
| 4 | 0.1308 | 0.1830 | 0.730× | 1/18 |
| 8 | 0.3327 | 0.3946 | 0.737× | 1/18 |
| 12 | 0.5117 | 0.7055 | 0.762× | 0/18 |
| 16 | 0.8883 | 1.0910 | 0.812× | 3/18 |
| 24 | 1.4277 | 1.6981 | 0.861× | 3/18 |
| 32 | 2.2358 | 2.8292 | 0.954× | 6/18 |
| 64 | 7.2409 | 6.5979 | 1.086× | 17/18 |
| 128 | 24.0238 | 18.9918 | 1.267× | 18/18 |

At 128 candidates, separate stage medians were discovery 0.056 ms, certification 15.609 ms, pairwise graph 10.220 ms, bitset graph 2.927 ms, pairwise coloring 9.702 ms, bitset coloring 0.033 ms. The full-pipeline advantage shrinks to 1.267× because candidate certification dominates the indexed path. At the expected 1–12 workload Pairwise wins all fixtures; no adaptive switch or product change is justified.

### Archive and exact evidence

- Archive SHA-256: `03cf8976915bc14152965ad81fef1c288e0362127260bcfad4a78ab3bca885d2`.
- Full fixture manifest member SHA-256: `630453d8c318beef9dda1304e7d8dc2d0699fc55547232e93988a8ed21bb6658`.
- Full per-fixture timing CSV member SHA-256: `fc0168f2ba9599c65c6803f1c60e78b34ddc40a637ccef6136044c14d4b46569`.
- The archive was re-extracted; all internal SHA entries passed and the extracted suite reran **58/58 PASS**.

### Native blocker and preservation

The exact Blender binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. Native geometry rerun, Boolean partition, POINT/EDGE birth correspondence, paired seam certification, GN island accumulator and native performance remain `NOT_RUN`. No other Blender was substituted.

No product source, public socket, R40–R43, main, v0.1.0, release asset, pre.5 or historical TEST20/22/23/24 changed. No workflow was changed; the three workflows in main and target were byte-identical before writes, target-branch PR search returned none, and all repository commits use `[skip ci]`. No Actions, CI, release, merge or promotion was used.

### Next concrete step

Investigate a reusable point-to-edge / point-to-face incidence index for candidate certification. Require exact `Candidate` equality and identical fail-closed behavior against the current `certify_candidate` on the full 162-fixture matrix plus randomized cases. Benchmark certification-only and full pipeline separately. Keep it host-only and isolated; do not modify product code. When the exact Blender 5.3.0 build becomes available, the first native task remains the unchanged 40-case baseline.


### Final integrity record for the 2026-12-01 pipeline study

- Added branch artifact SHA list: `evidence/D08_PIPELINE_COST_BRANCH_SHA256SUMS.txt`; it covers the new source, runner, tests, pointer files, manifest, archive checksum and report. Each listed Git blob was checked against the local artifact bytes.
- The full fixture hash list and full 162-row timing CSV are intentionally pointer-only in the branch; their exact archive-member hashes and the archive SHA are recorded in `research/d08_pipeline_cost_manifest.json`. This avoids duplicating the full research payload in the branch while retaining a verified, reproducible archive.
- Research archive: `ZBend_D08_PIPELINE_COST_2026-12-01.tar.xz`, SHA-256 `03cf8976915bc14152965ad81fef1c288e0362127260bcfad4a78ab3bca885d2`.
- Final pre-handoff branch head was `e2d758c18227643c66f9c969a446534767f9d40b`; the branch ref was identical to that SHA before this handoff write.


## 2026-12-01 23:27 +0200 — local workspace recheck and task pause

This pass revalidated the frozen refs before deciding whether another safe D08 host experiment could be executed:

- `main` and `v0.1.0` still point to `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py` remains blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- This research branch remains directly based on the exact release (24 commits ahead, 0 behind); pre-write head was `1044856a95612621f71053cf5522ffe84f2745b7`. No open PR targets it.

### Current execution blocker

The prescribed local path `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent, and `/workspace` is not mounted. CPython 3.13.5 is available, but there is no local repository checkout or D08 batch-collapse source package in the current runtime.

The branch contains only the archive checksum pointer `research/archives/D08_BATCH_COLLAPSE_2026-12-01.tar.xz.sha256`; the archive itself and the required model/test sources (`research/d08_batch_collapse.py`, `tests/test_d08_batch_collapse.py`) are not present in the branch tree or available conversation/library files. The existing conflict-index and pipeline modules therefore cannot be re-executed from this runtime. No new host tests, native tests, benchmark or GUI test was run in this pass. This is a blocker, not a PASS.

The previously recorded 58/58 host suite, 162/162 pipeline fixtures, 200 randomized seeds and 6/6 compile checks remain prior branch evidence only; they were not rerun here. The 40-case native geometry matrix, actual FLOAT/POINT/EDGE correspondence, paired cleanup/seam certification, GN island accumulator, native performance and GUI layout remain NOT_RUN.

### Workflow preflight

Main and target workflow blobs were re-fetched and are identical:

- `blender-5_3-native.yml`: `4f13b96ed6227e347e80a6e243297bb8201df65c`; push ignores `impl/**`, PR bases are `main` and `qa/blender-5.3-modular-meshes`.
- `nightly-local-runtime.yml`: `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`; push is restricted to `qa/nightly-stabilization-5.3` and its workflow path.
- `test20-symmetry.yml`: `51f4969774fb5e0775411e9f5f6245fe1e0c1256`; PR base is `impl/test17-fast-cleanup`.

No workflow, Actions setting, product source, public socket, R40–R43 rule, release asset, pre.5 or historical TEST20/22/23/24 was changed. No Actions, CI, runner, release, merge, promotion, download, package install or paid resource was used.

### Resume sequence

1. Restore the local checkout and the exact D08 research archive in the scratch workspace; verify the archive SHA-256 `91781f67a186e8eb0b741b1460ad9aac4f3f46d5bf8b00d833fd19d37ac45dd8`.
2. Verify the official Blender executable reports version 5.3.0 and build `02f0899d78e3`; do not substitute another version.
3. Run the unchanged 40-case geometry baseline against exact 0.1.0 with the corrected R42 fixture before any candidate.
4. Then continue the host incidence-index study with exact `Candidate` equality and fail-closed parity against `certify_candidate` over the 162-fixture matrix plus randomized cases; benchmark certification and the full pipeline separately.
5. Feed only real Boolean output into the native FLOAT, POINT/EDGE, paired cleanup/seam and 1/4/8/16-island probes. Keep the unique-edge policy unresolved pending owner choice; no product semantics change.

Task status: paused for this runtime because neither the pinned Blender build nor the local research package is available. The existing hourly schedule was not changed.


## 2026-12-02 — reusable incidence index and static GN layout revalidation

Pre-write lease and immutable baseline rechecked:
- Research branch head before this write: `fa08c61c01c7fec38e6466d5c520679045db037d`; branch is directly based on `367aacffa24b4267b82b87262c35d538a687687f`.
- `main` and `v0.1.0` both remain exactly at `367aacffa24b4267b82b87262c35d538a687687f` (0 ahead / 0 behind).
- Released `z_bend.py`: blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; main/tag blob IDs match.

### New D08 incidence-index host study
- Added isolated POINT→EDGE / POINT→FACE incidence index with exact Candidate payload parity against the scan oracle. Stale or foreign index falls back to the scan oracle; no topology or payload mutation.
- 45 fixtures: single island 1/4/8/12/16/24/32/64/128 candidates × 0/64/256/1024 background quads, plus coincident 4/8/16-island fixtures with 1/4/8 candidates per island.
- Exact fixture manifest SHA-256: `be07a51d419c49ff5acb2fa0ce39dd9ea6c69e7d6d5e4cac5b1286d02408587c`; archive SHA-256: `cbfc1540eb08fa98e77ff9cbd4270b23b3e993d8308ed5b1e20646b1d05d2ab5`.
- Combined host suites: **50/50 PASS** (batch collapse 18/18, conflict index 17/17, incidence index 15/15); `py_compile` **7/7 PASS**. 200 single-island randomized seeds, 100 coincident-island seeds, 30 order shuffles; all 45 fixture Candidate, graph and coloring results matched exactly.
- Paired CPython full pipeline includes discovery + certification + conflict graph + first-fit. Index build cost dominates at 1–12; 16 is mixed; full index wins all four background fixtures at 24/32/64/128. At 128 candidates, full Pairwise scan/index medians 28.167/8.920 ms; Bitset scan/index 26.411/7.080 ms. Host model only; no product threshold or change recommended.
- Full report: [D08 incidence index](D08_INCIDENCE_INDEX_2026-12-02.md). The archive includes the source, runner, tests, full 45-row manifest, per-fixture CSV and SHA list.

### Related D08 birth and island host revalidation
- Re-extracted and re-ran POINT/EDGE correspondence + multi-cut suites: **69/69 PASS**, `py_compile` 6/6. The host ledger covers 48 sequences, 312 cut events, 1,248 generated points, 1,248 seam edges, 1,440 rail pieces and coincident 1/4/8/16 islands. This is not a Blender Sample Nearest observation.
- Multicut archive SHA-256: `32a5a7c705b4c7ec0dedd2b4fbc78900f0edc4238bbc3a11ddb31044193ea5f6`; point/edge archive SHA-256: `bedd04e62d0a181f690f7c6c8a5734657eb328e4f36615b0c4c21932491ab968`.
- D08 birth and seam host rules remain observational research only. The unique-edge seam policy remains OPEN; no semantic choice was made.

### Static GN layout audit
- Re-extracted and re-ran static source-layout audit: **8/8 tests PASS**, 3/3 compile; 3,000 deterministic DAGs, 1,000 wire-clearance cases, 600 frame placements, 12,000 routes conserved; estimated blocked-wire count 10,288→5,741 (44.2%).
- This is a CPython port of the frozen layout heuristics. It is not actual Blender UI geometry or GUI acceptance.
- Archive SHA-256: `b823c795f121090685d437a5397ed3a96122d312b457d15eaaa5e4d9189f0bc4`; report: [static GN layout audit](D08_GN_LAYOUT_STATIC_AUDIT_2026-12-01.md).

### Native blocker, workflow preflight and preservation
- Required Blender binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched. Corrected 40-case geometry rerun, native FLOAT partition, actual POINT/EDGE correspondence, paired cleanup/seam certification, native island accumulator/performance and GUI layout remain NOT RUN.
- The three workflow blobs are identical between main and target: native `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`; PR bases main/qa only), nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (qa-only), TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR base impl/test17 only). Open PRs #1–#3 target other branches.
- All new commits use `[skip ci]`; no Actions, CI, paid compute, release, merge or promotion.
- No product source, public socket, R40–R43, main/tag/release asset, pre.5, TEST17 or historical TEST20/22/23/24 changed. Z UV Pack was not touched.

### Next concrete step
When the exact Blender 5.3.0 build becomes available, verify its version/build and run the unchanged 40-case 0.1.0 geometry baseline first. Then run native POINT/EDGE birth correspondence on actual Boolean output, paired cleanup/seam certificates, FLOAT partition and 1/4/8/16 island accumulator/performance. Keep the seam uniqueness question open until the owner decides. Host-only incidence/layout checkpoints are complete; native track remains blocked. The existing hourly schedule is unchanged.


## 2026-12-02 — D08 high-valence / non-manifold host stress

Pre-write expected branch head: `a0b0177c496da3e5bf3c4fecef447366a5801e70`; compare to research branch was identical. Immutable release baseline rechecked: main and v0.1.0 both remain exactly at `367aacffa24b4267b82b87262c35d538a687687f` (0 ahead / 0 behind). Released z_bend.py remains 545888 bytes, blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.

### High-valence / non-manifold / degenerate topology

- Added an isolated CPython host study extending the POINT→EDGE/FACE incidence index; product source and GN graph are unchanged.
- Benchmark matrix: 60 fixtures, hub valence 8/32/128/512/2048, face multiplicity 1/3, valid candidate counts 1/8/16/24/32/64; 2 warmups + 9 interleaved paired repetitions.
- Adversarial manifest: 540 fixtures (20 positive high-valence candidates, 5 duplicate-face cases, 3 non-manifold/degenerate cases, 12 coincident-island cases, 500 deterministic randomized topology cases).
- Combined existing + new host suites: **61/61 PASS**; Python compilation **11/11 PASS**; 500 randomized seeds; exact Candidate result/exception parity with the scan oracle; zero mismatches; no source mesh mutation.
- POINT→EDGE and POINT→FACE membership maps matched the independent scan on all enumerated high-valence stress meshes.
- Benchmark fixture manifest SHA-256: `dc9103d3ca517bcddef7e6ba9747f97d1c38ad69c5b0279f68115dd923765332`.
- Adversarial fixture manifest SHA-256: `d9a9b63b20f3f557439a455b77a8a115e276cf8496f2ecbe47b2d4348764b3ec`.
- Full archive SHA-256: `583c72dd908e01b609d47ad21fd72b1c2ee144e69312ca52085f4c99df5d60df`; report `docs/D08_HIGH_VALENCE_2026-12-02.md`; compact evidence `evidence/d08_high_valence_checkpoint.json`; archive pointer `research/archives/D08_HIGH_VALENCE_2026-12-02.tar.xz.sha256`.

### Paired host timing (full index build + certification)

| Candidates | Scan median | Build index + certify median | Index wins |
|---:|---:|---:|---:|
| 1 | 0.0439 ms | 0.3036 ms | 0/10 |
| 8 | 0.3908 ms | 0.5953 ms | 0/10 |
| 16 | 1.0818 ms | 0.9952 ms | 6/10 |
| 24 | 1.7778 ms | 1.3216 ms | 10/10 |
| 32 | 2.5284 ms | 1.7003 ms | 10/10 |
| 64 | 7.4705 ms | 3.2996 ms | 10/10 |

The index loses consistently at 1–8, is mixed at 16, and wins all ten fixtures at 24/32/64 in this synthetic matrix. The roadmap's typical 1–12 workload therefore remains on the scan path in any future design; no product threshold or code change is justified by this host benchmark.

### Oracle boundary discovered — no semantic change

- A positive candidate with >2 incident edges is rejected by the existing predicate; a two-edge candidate with >1 incident face is also rejected.
- A candidate can still certify when a different edge in its closed one-ring is shared by four faces; the current host oracle does not enforce global manifoldness or edge→face multiplicity.
- A candidate can certify on a zero-area face if its own source segment passes the existing collinearity test; whole-face area is not checked by the host oracle.
- Repeated loop-vertex behavior remains exactly that of the existing oracle.

These are parity observations, not production-safety claims. Open semantic boundary recorded as **D08-ORACLE-MANIFOLD-SCOPE**: whether any future approved candidate contract should additionally reject non-manifold edge multiplicity or degenerate incident face loops. No policy change is assumed; continue only diagnostic research until owner approval.

### Native blocker and preservation

The required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched. Corrected 40-case geometry rerun, native FLOAT partition, actual Boolean POINT/EDGE correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator/performance and GUI layout remain NOT RUN.

Workflow preflight: native workflow blob `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` are identical between main and research branch. Native push ignores `impl/**`; nightly is qa-only; TEST20 PR trigger targets only `impl/test17-fast-cleanup`. No open PR targets this research branch. All writes use `[skip ci]`; no Actions, CI, paid compute, release, merge or promotion.

Main, v0.1.0, release asset, pre.5, TEST17, historical TEST20/22/23/24, 46 public sockets, R40–R43 and Z UV Pack were not changed.

### Next concrete step

Continue safe host-only diagnostics by building an optional edge→face incidence counter and reporting non-manifold multiplicity in candidate closed one-rings without changing Candidate acceptance. When the exact Blender 5.3.0 build is restored, first verify version/build and run the unchanged 40-case 0.1.0 geometry baseline; only then proceed to native D08 probes. The existing hourly schedule is unchanged.


## 2026-12-02 — diagnostic-only EDGE→FACE incidence

Pre-write expected branch head: `b1350888c026fa156794bb6577594603ae62aa6c`; branch lease was identical. Main and v0.1.0 remain exactly at `367aacffa24b4267b82b87262c35d538a687687f`; released source SHA-256 remains `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.

- Added a separate optional EDGE→FACE incidence diagnostic. It reports boundary/manifold/non-manifold/loose/missing-domain edges in a certified candidate's closed one-ring. It does not alter Candidate acceptance, repair topology or modify product source.
- 120 deterministic fixtures; exact edge→face map parity with the independent scan on 120/120. Manifest SHA-256: `672cd9634f75d24ed361ee0e5059bf80628ff0a6bb2d48f2dac06be951df9ab7`.
- New edge-face tests: 11/11 PASS; combined D08 host suites: **72/72 PASS**; Python compile **14/14 PASS**; 100 randomized small-topology seeds. The companion high-valence suite retains 500 randomized seeds, 540 adversarial fixtures and 60 paired benchmark fixtures.
- Three intentionally constructed candidate rings were flagged with one non-manifold edge shared by four faces; the unchanged Candidate oracle still certified them. A consecutive repeated vertex makes the diagnostic unsupported and returns no partial map. These are diagnostic observations only.
- Report: [D08 EDGE→FACE diagnostic](D08_EDGE_FACE_DIAGNOSTIC_2026-12-02.md). Checkpoint: `evidence/d08_topology_diagnostic_checkpoint.json`.
- Full package SHA-256: `587f987cfd94ffc942eb03ceba2b76f830528b0fdccae0cf89b450c2add58035`; archive pointer: `research/archives/D08_TOPOLOGY_DIAGNOSTICS_2026-12-02.tar.xz.sha256`.

The open semantic boundary remains **D08-ORACLE-MANIFOLD-SCOPE**. No stricter topology policy is assumed. Any change to Candidate eligibility for non-manifold edges or degenerate incident faces requires explicit owner approval.

Native Blender remains blocked: the exact 5.3.0 build `02f0899d78e3` is absent at the required local path and `/workspace` is not mounted. No native Boolean/GN, corrected 40-case geometry rerun, FLOAT partition, actual POINT/EDGE correspondence, paired seam certification, native island accumulator/performance or GUI layout was run.

Workflow preflight remains unchanged: native workflow ignores pushes to `impl/**`, nightly is qa-only, TEST20 PR trigger targets only `impl/test17-fast-cleanup`; the three workflow blobs match main. No open PR targets this branch. All writes use `[skip ci]`; no Actions, CI, paid compute, release, merge or promotion. Main/tag, release asset, pre.5, TEST17, TEST20/22/23/24, 46 public sockets, R40–R43 and Z UV Pack remain untouched.

Next: when the pinned Blender 5.3.0 build is restored, verify its version/build and run the unchanged 40-case 0.1.0 geometry baseline first. Then apply the diagnostic-only edge→face counter to real Boolean output and proceed with native D08 probes; do not promote the diagnostic into candidate rejection without owner approval.


## 2026-12-02 — host-only D08 and static-layout revalidation

Pre-write expected branch HEAD: `22b053f31d866acf2e6ce4bbe39113edad9203ea`. Frozen main and `v0.1.0` were rechecked at `367aacffa24b4267b82b87262c35d538a687687f`; the released source blob and SHA-256 remain unchanged. The research branch remains directly based on the release. No PR targets this branch.

- Re-extracted and checksum-verified the topology, pipeline-cost, valence-cost and static-layout research packages.
- Current host runs: topology/incidence/high-valence/EDGE→FACE **72/72 PASS**, 13/13 Python compile; pipeline/conflict/full-pipeline/valence **58/58 PASS**, 9/9 compile; static layout **8/8 PASS**, 5/5 compile.
- Full-pipeline host benchmark: 162/162 fixtures; candidate discovery, graph, coloring and full pipeline remained exactly equivalent. Pairwise/bitset median ratio is 0.561× at 1 candidate, 0.715× at 12, 0.909× at 32, 1.036× at 64 and 1.168× at 128; typical small candidate sets still favour pairwise in this host model.
- Separate 162-fixture graph-only valence study: bitset median speedup 1.96× at 64 and 3.82× at 128; spatial-bitset remained slower than plain bitset in all 162 fixtures. No product threshold is inferred.
- Static layout port: 3,000 deterministic DAGs / 546,031 edges, 1,000 wire cases, 600 frame placements and 12,000 routes conserved; synthetic blocked-wire estimate 10,288→5,741 (44.197%). This is not actual Blender UI geometry.
- Exact package, fixture-manifest, fresh output and local test-log hashes are recorded in [D08 host revalidation](D08_HOST_REVALIDATION_2026-12-02.md). The report also records a redundant layout-runner timeout; an earlier runner invocation completed in 5.378 s and the separate 8/8 layout test suite passed.

### Native gate remains blocked

The prescribed binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched or substituted. The corrected 40-case geometry rerun, native FLOAT partition, actual Boolean POINT/EDGE birth correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator/performance and real GUI layout remain **NOT RUN**. Host models do not replace those gates.

Open semantic boundaries remain unchanged: `D08-ORACLE-MANIFOLD-SCOPE` is diagnostic only, and the unique seam-correspondence policy remains unresolved pending owner decision. No stricter candidate eligibility or product semantics were inferred.

No product source, 46 public input IDs, R40–R43, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24 was changed. No workflow, PR, Actions run, release, merge or promotion was created. Z UV Pack was not touched.

### Next concrete step

When the exact Blender 5.3.0 binary is restored, verify its version/build hash and run the unchanged 40-case 0.1.0 geometry baseline first. Then capture real Boolean FLOAT/POINT/EDGE evidence, paired cleanup/seam certificates and native 1/4/8/16-island timings; finish with the real GUI layout gate. Continue only on the isolated research branch and A/B against exact 0.1.0. No merge, release or promotion without new explicit owner authorization.



## 2026-12-02 — sequential read-only incidence-index reuse

Pre-write expected branch HEAD: `b68f96e761cf563097d28fa5b512836160b099b7`; branch is directly based on frozen `0.1.0`, 37 commits ahead / 0 behind. Rechecked before this write: `main` and `v0.1.0` both remain `367aacffa24b4267b82b87262c35d538a687687f`; released `z_bend.py` remains 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.

### Read-only batch reuse experiment

- Exact scan-oracle parity for 24 deterministic fixtures, 1/4/8/16 islands and 1/4/8/16 candidate batches; 480 raw interleaved timing samples (one warmup, five repetitions, four strategies).
- Legacy topology/incidence/high-valence/EDGE→FACE host suite: **72/72 PASS**; new index-reuse suite: **11/11 PASS**; Python compilation **16/16 PASS**.
- 100 randomized batch partitions. Verified fallback after topology mutation; preflight lease discards indexed results and rescans if the final snapshot check fails. Old index is rejected after `collapse_batch` creates a new mesh; a fresh index matches scan on remaining candidates.
- Full-pipeline median ms by batch count, ordered scan / rebuild-each / verify-each / preflight-once: 1 batch `4.0985 / 2.1148 / 2.0681 / 2.1414`; 4 `4.0148 / 5.4838 / 2.2418 / 2.1350`; 8 `3.9420 / 9.3965 / 2.4242 / 2.2062`; 16 `4.0834 / 16.0390 / 2.9990 / 2.2755`.
- Preflight-once median per-fixture speedup vs scan: 1.84× / 1.77× / 1.58× / 1.67× at 1/4/8/16 batches. Candidate-count medians: 16 → 0.91× (no gain), 32 → 1.32×, 64 → 2.10×, 128 → 3.13×. Host CPython only; no product threshold inferred.
- Fixture manifest SHA-256 `4131b953b5314f799e45cbf72998513ffe25147188aa4b7ca4b8baa518e4c974`; summary `16a061ea46afa69e8190ae3c619df34a8971d470b4379219f8eaf6fad8b8ddc0`; raw CSV `1204a38df39fa97ab4eb80327237b4be9756921b1edf1b4bbb545ed2658161f7`.
- New module `research/d08_index_reuse.py` SHA-256 `8a8a8e90319f069bcbca19b3d4165983cbfb19f97ea25e07b3d71a58f783f3ea`; runner `fce943dbb5d8988f74259a6358368060e04d2ecf77c25a4a4c7e544a1dd5f2f0`; tests `b98cd68c7fe0fdec59ef4c27f2513f769a21fd5ee900e45637cb89b499e6b0c0`.
- Reproducible package archive: `ZBend_D08_INDEX_REUSE_2026-12-02.tar.xz`, SHA-256 `5266f647c7aca03539d01d06fd1eacde033b3cdc1ad9cd3da56af579860acbe6`; archive pointer committed under `research/archives/`.

This experiment covers only read-only candidate partitions on one unchanged topology snapshot. It is not sequential mesh collapse, Boolean/GN, or native Blender evidence. Reusing an old index after topology mutation is explicitly rejected; no incremental update has yet been implemented.

### Execution notes and native blocker

The first 56-fixture / nine-repeat benchmark exceeded the 300 s cap and was discarded; the final 24-fixture / five-repeat benchmark completed. One combined unittest invocation hit the execution cap; legacy and new suites were rerun separately and passed.

The required Blender binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Corrected 40-case geometry rerun, native FLOAT partition, actual Boolean POINT/EDGE birth correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator/performance and GUI layout remain **NOT RUN**.

### Workflow preflight and preservation

Main and target workflow blobs match: native `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`; PR bases main/qa only), nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (qa-only), TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR base `impl/test17-fast-cleanup`). No open PR targets this research branch. All writes use `[skip ci]`; no Actions, CI, paid compute, release, merge or promotion.

No product source, 46 public socket IDs, R40–R43, main/tag/release asset, pre.5, TEST17 or historical TEST20/22/23/24 changed. `D08-ORACLE-MANIFOLD-SCOPE` remains diagnostic-only; seam uniqueness remains open. Z UV Pack was not touched.

### Next concrete step

Continue host-only with an experimental exact incidence-index delta after a disjoint `collapse_batch`, comparing it against full rebuild and scan on 1/4/8/16 islands. Old indexes remain invalid after topology mutation; if every changed EDGE/FACE incidence cannot be proven, discard the delta and rebuild. Once the exact Blender 5.3.0 build is restored, verify its version/build and run the unchanged 40-case 0.1.0 geometry baseline before native D08 probes. Existing hourly schedule unchanged.


## 2026-12-02 — D08 incremental EDGE→FACE incidence delta (host-only)

Pre-write expected branch HEAD: `6ce90b9cb9ccc7fac58163bc87948b1eee4aa8e6`; the branch is directly based on frozen `0.1.0`. Main and tag were rechecked at `367aacffa24b4267b82b87262c35d538a687687f`. No open PR targets this branch.

### Implementation and artifacts

- Added an isolated exact EDGE→FACE incidence-delta model after sequential disjoint topology batches. It carries removed/added FACE records, removed/added EDGE IDs, base/new revisions and before/after 256-bit incidence witnesses.
- The updater validates the revision, exact removed FACE records, EDGE domain, residual incidences on removed edges and the after-witness before mutating the index. Incomplete/stale deltas fail closed; loose edges remain represented.
- The complete source/test/runner/fixture/benchmark/report package is `ZBend_D08_INCIDENCE_DELTA_2026-12-02.tar.xz`, SHA-256 `c26cc3cf36028ab2294e4b1bd3d5b920d1b96b121b964fe3ddc76e55da66e45f`. It includes an internal `SHA256SUMS`; all ten entries passed extraction-time verification.
- Module SHA-256 `f28cc9fdced84b672c2a333cd5cf730f56b595be1011e4213a4dc51d3ba05fe2`; tests `f93ef128b143f148a6da9cf29394b5c77b662a034dffb07192b97f1571466178`; runner `7d076b429ad99675340afaa50a6fa93cc575099837c98514a58c38116252409c`.
- Fixture list SHA-256 `ae6ebfe9e23aca8a7300d67345c722521e0c35a0ffc12dc6b098d0865386db7b`; manifest `4719c917ebb13240c737d1a4f70d7df0c79883f279fb2ebb2bfce7f7e482707b`; benchmark JSON `b3e71bf9585f6930eb43dd6d861036838e869a632ee3ecebf2cf954b928ff261`; checkpoint `71184708eefb63ec258bc90b43e3530c79792ce254be82e77896cc4d88f26ac0`.

### Host results

- CPython 3.13.5 / Linux x86_64: **14/14 PASS**, 0 FAIL, 0 ERROR, 0 SKIP; 15.101 s. Python compile: **3/3 PASS**.
- 16/16 fixtures: 1/4/8/16 islands × 1/4/8/16 sequential batch rounds. Another 120 randomized sequences with independently shuffled EDGE/FACE input order passed. Every intermediate delta index matched the independent edge-by-edge scan and full rebuild; all three strategies produced identical final indexes.
- Paired timing: 2 warmups + 7 interleaved repetitions per strategy and fixture. Median across the 16 fixture medians: scan `5.671973 ms`, rebuild `4.717685 ms`, delta `1.692671 ms`. Delta won against both scan and rebuild in 12/16 fixtures; a single batch usually does not amortize the initial index build.
- Largest synthetic case: 16 islands × 16 rounds = 256 operations; scan/rebuild/delta medians `329.3767 / 91.5880 / 17.5531 ms` (18.76× vs scan; 5.22× vs rebuild). These are CPython incidence-model timings only, not Blender/GN or product performance.

### Native blocker and limitations

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` was checked and is absent; `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched; no alternate version was used.

The model builds its complete delta from before/after host snapshots and contains no geometry, FLOAT Boolean, Sample Nearest, UV, normals, materials, sharp/seam flags or user-attribute transfer. A real collapse operation must emit trustworthy complete changed-domain witnesses before any native implementation can be considered.

Still NOT RUN: corrected 40-case geometry rerun; native FLOAT partition and actual POINT/EDGE birth correspondence; paired cleanup/seam certification on Boolean output; actual GN island accumulator and native 1/4/8/16 performance; real GUI layout. No universal V01–V16 certification or 16–32 ms claim.

### Workflow and preservation

Workflow blobs on main and target match: native `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`, PR bases main/qa only); nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (qa-only); TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR base `impl/test17-fast-cleanup`). All new writes use `[skip ci]`; no Actions/CI, PR, release, merge, promotion or paid resource was used.

No product source, 46 public input IDs, R40–R43, main, tag, release asset, pre.5, TEST17, historical TEST20/22/23/24 or Z UV Pack was changed.

### Next concrete step

When the exact Blender 5.3.0 binary is available, verify its version/build and run the unchanged 40-case 0.1.0 geometry baseline first. Then instrument the actual D08 batch mutation to emit exact changed POINT/EDGE/FACE records and compare delta vs full rebuild/scan on identical Boolean output, before the full attribute/topology and GUI gates. Keep the seam/manifold policy open pending an owner decision.

## 2026-12-02 — independent EDGE→FACE incidence-delta contract audit

Pre-write expected branch HEAD: `e391475060e0b679d8559b525b5927e9e2080c88`; branch is directly based on frozen 0.1.0 (39 commits ahead / 0 behind before this write). Rechecked immediately before writing: `main`, tag `v0.1.0`, and tag target remain `367aacffa24b4267b82b87262c35d538a687687f`; release asset `z_bend.py` remains 545888 bytes. No open PR targets this research branch (three unrelated PRs remain open).

### Workflow preflight

Main and target workflow blobs match exactly:
- Native workflow `4f13b96ed6227e347e80a6e243297bb8201df65c`: push ignores `impl/**`; PR bases are main/qa only; manual dispatch was not used.
- Nightly runtime workflow `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`: push is limited to `qa/nightly-stabilization-5.3`.
- TEST20 workflow `51f4969774fb5e0775411e9f5f6245fe1e0c1256`: PR base is `impl/test17-fast-cleanup`; manual dispatch was not used.
All new commits use `[skip ci]`; no workflow, PR, Actions run, release, merge or promotion was created.

### Read-only cross-branch inventory

The existing independent D08 research branches remain separate and unchanged:
- `impl/research-0.1.0-d08-bucket-order` at `a2856b11b72f3ce0b6dc74b430c80e69a9464ddd`: host-only exact adjacency, midpoint bucket and unique-seam certificate studies; native gate blocked.
- `impl/research-0.1.0-d08-f32-birth` at `9a97049f9089082b56a284bdabf0739be4c40d0b`: host-only FLOAT32/nearest/tie/birth and static GN-layout audits; native gate blocked.
- `impl/research-0.1.0-d08-evidence-map` at `0265e1979759146ca276226806eabad8436e6af8`: host evidence matrix; native gate blocked.
- `impl/research-0.1.0-d08-r2` at `d88a6d5cae75fee9e177d266565050ebd64dec6d`: host seam/spatial/layout oracles; native gate blocked.
No code was copied between these branches. `D08-ORACLE-MANIFOLD-SCOPE` remains an owner decision; no stricter manifold or degenerate-face eligibility policy is assumed.

### New independent host-only contract oracle

Added `D08_INCIDENCE_DELTA_CONTRACT_SOURCE_2026-12-02`, a second independent EDGE→FACE delta contract model. It is not the archived delta updater, not Blender/GN code and not a product candidate. It exercises exact removed/added FACE/EDGE records, revision and witness leases, same-key EDGE ID rebinding, changed-key ID reuse, loose edges, non-manifold multiplicity, incomplete deltas, unsupported repeated loops and atomic failure.

Final local results on CPython 3.13.5 / Linux x86_64:
- Unit tests: **16/16 PASS**, 0 FAIL/ERROR/SKIP.
- `py_compile`: **3/3 PASS**.
- Deterministic matrix: **16/16** combinations, 1/4/8/16 islands × 1/4/8/16 mutation rounds.
- Randomized: **256 sequences**, **2,176 deltas**, zero mismatches against independent full rebuild after every mutation.
- The first test draft had four harness/fixture failures; those were corrected. Only the final 16/16 run is counted.

Source/test archive:
- `research/archives/D08_INCIDENCE_DELTA_CONTRACT_SOURCE_2026-12-02.tar.xz`
- SHA-256: `01e3df7897376797f95a44975860dd2ee74778e77fa1e923d25dc9b96fb3ddfa`
- The archive contains source, tests, runner, static and per-fixture manifests, dynamic evidence JSON, logs and source SHA256SUMS.

### Limits and next concrete step

This contract audit does not verify the archived updater implementation and has no coordinates, FLOAT Boolean, POINT/EDGE birth, UV, normals, materials, seam/sharp flags, arbitrary Blender attributes, GN evaluation, evaluated modifier or GUI. The required Blender executable at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. No alternate Blender was used.

Still NOT RUN: unchanged 40-case 0.1.0 geometry rerun; native FLOAT partition; real POINT/EDGE birth correspondence; paired cleanup/seam certification; native 1/4/8/16-island accumulator/performance; GUI layout. No universal V01–V16 certification or 16–32 ms claim.

Next host-only step: source-audit the archived delta updater against this independent contract, especially exact changed-domain completeness, EDGE ID rebind and independent after-witness provenance. Once the pinned Blender 5.3.0 build is available, run the unchanged 40-case 0.1.0 geometry baseline first, then instrument identical real Boolean outputs. Keep seam/manifold policy separate and pending owner decision. No product change, release, merge or promotion.

### Post-commit archive re-extraction verification (local CPython 3.13.5)

The committed source archive was extracted into a clean temporary directory and retested from the extracted contents: **16/16 unit tests PASS**, **3/3 py_compile PASS**, and the runner regenerated the packaged dynamic evidence JSON byte-for-byte. Local `git hash-object` of the archive is `82940d616681849b513f1c46256aa113aa540436`, matching the committed Git blob; archive SHA-256 remains `01e3df7897376797f95a44975860dd2ee74778e77fa1e923d25dc9b96fb3ddfa`. This validates packaging/reproducibility only; it does not exercise Blender or the archived production updater.


## D08 fixture hash-seed determinism audit (2026-12-02)

A separate host-only reproducibility defect was found in the archived D08 index-reuse fixture generator, not in product code. In `research/d08_batch_collapse.py:324`, `build_grid` iterates the unordered `edges` set while consuming its seeded RNG to assign EDGE seam/sharp/crease payloads. Identical fixture seeds therefore produced different canonical mesh signatures under `PYTHONHASHSEED=0,1,42,12345`.

An isolated one-line candidate patch sorts that iteration. It is stored at:
- `research/patches/D08_FIXTURE_HASHSEED_DETERMINISM.patch`
- Patch SHA-256: `fbc3a42eb04ddd61b09d4151c6240df4fc355e0ac6bb3a6957db923ee65c61e6`
- Original module SHA-256: `b200df0b87cc211d62212906cdef9bdea2f6837cc87e760e4b9096ac03585d11`
- Patched temporary-copy module SHA-256: `9543d83808e73b7b4e4d3139f8b3ea39ca7ebe06c801ea67601b97a7511be080`

The unpatched fixture manifest SHA differed across all four hash seeds; all six canonical mesh-signature hashes also differed. Candidate-ID and 1/4/8/16 partition hashes were stable. With the sorted-iteration candidate, all six mesh signatures and the full 24-fixture manifest were identical across all four seeds; stable manifest SHA-256 is `61ade39fb6240c21d0bb77fd8b4c4ead92ac8cd02da1bb6d5873d3adfb0d7b47`.

Host-only tests on the patched temporary copy:
- Topology/incidence/index-reuse: **83/83 PASS** under hash seeds 0 and 1; 16/16 Python files compile.
- Pipeline-cost/valence: **58/58 PASS** under hash seeds 0 and 1; 9/9 Python files compile.
- Patch dry-run: PASS.
- Repeated benchmark: 24 fixtures, 480 timings, exact candidate parity and unchanged input meshes.

Patched read-only index-reuse medians:
- 4 islands: scan 0.54255 ms, preflight-once 0.54090 ms (1.00×).
- 8 islands: scan 1.59813 ms, preflight-once 1.10318 ms (1.45×).
- 16 islands: scan 5.48674 ms, preflight-once 2.30021 ms (2.39×).

This is a host Python model over an unchanged topology snapshot, not Blender/GN, Boolean, sequential collapse, native accumulator or product performance. Four islands are effectively break-even. No product threshold is proposed.

Evidence:
- `docs/D08_FIXTURE_HASHSEED_DETERMINISM_2026-12-02.md`
- `evidence/d08_fixture_hashseed_rerun_2026-12-02.json`
- Evidence JSON SHA-256: `0d9098ff229bb3bc56ef08052f14cdc9c840eb9188c7124d7d5d24d5f9409b05`

The patch remains a candidate artifact only. It was applied solely to a temporary extracted research copy; no product source, release asset, pre.5 or historical TEST20/22/23/24 changed.

### Updated next concrete step

1. Keep the fixture-order patch isolated until the archived research updater is independently audited.
2. Source-audit the archived EDGE→FACE delta updater against the independent contract; that binary archive was not extracted in this run.
3. When the exact Blender 5.3.0 build `02f0899d78e3` is available, run the unchanged 40-case 0.1.0 baseline first.
4. Then resume native FLOAT partition, real POINT/EDGE birth, paired cleanup/seam and 1/4/8/16-island measurements. Keep GUI and owner-only semantic gates open.


## 2026-12-02 — D08 delta provenance contract harness (host-only)

- Pre-write expected branch HEAD: 6f388f802208af623cb2c2f8bdf08208cd4f54f7; it matched the research branch exactly. Frozen merge base remains 367aacffa24b4267b82b87262c35d538a687687f.
- Added an independent reference-contract model, tests, deterministic fixture runner, compressed manifest, summary, and report. This is not a source audit of the previously archived D08 updater: the binary updater archive was not extracted in this pass.
- Contract: full before/after vertex, EDGE ID+endpoint, and FACE ID+ordered-cycle snapshots; revision-bound before witness; full removed/added V/E/F records; independent actual_after snapshot; exact reconstructed-snapshot equality; after witness recomputed from actual_after. Self-consistent but incomplete deltas are rejected.
- Coverage: same-key EDGE ID rebind, changed-key reuse of an EDGE ID, FACE ID reuse, loose edges, non-manifold multiplicity without a new policy, isolated vertex-domain changes, duplicate records/IDs, stale/forged witnesses, revision mismatch, and rejection atomicity.
- Results: 20/20 unit tests PASS under each of PYTHONHASHSEED 0, 1, 42, 12345 (80 successful test executions); 3/3 Python compilation; 256 deterministic sequences and 2,176 intermediate delta applications across 1/4/8/16 islands and 1/4/8/16 rounds. Every delta result matched an independent full EDGE→FACE scan. Encoded fixture manifest SHA-256: e73f915822c6eb9eb3fc74d5f6e63808097450e1ee5d9e05a3627ca1b1cb7835.
- Report: docs/D08_DELTA_PROVENANCE_HOST_AUDIT_2026-12-02.md. Source: research/d08_delta_provenance_audit.py. Tests: tests/test_d08_delta_provenance.py. Runner: research/run_d08_delta_provenance.py. Manifest and summary: evidence/d08_delta_provenance_manifest.json.zlib.b64 and evidence/d08_delta_provenance_summary.json.
- Native blocker unchanged: /workspace is not mounted; pinned Blender 5.3.0 build 02f0899d78e3 is unavailable. The 40-case baseline, native FLOAT/POINT/EDGE/Boolean/seam/island gates, GUI layout, and Blender performance benchmarks remain NOT RUN. No host result substitutes for those gates.
- Main and v0.1.0 still match frozen SHA 367aacffa24b4267b82b87262c35d538a687687f; released z_bend.py blob remains 1b972f313b8d2697274e28d194aad6d59c8f344c. Workflow blobs on main and target matched (native 4f13b96..., nightly 35617e3..., TEST20 51f4969...); native push ignores impl/**, nightly is qa-only, TEST20 PR base is impl/test17-fast-cleanup. No open PR targets this branch. All writes use [skip ci]; no Actions/CI/release/PR/merge/promotion.
- No product code, 46 public input IDs, R40–R43, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack was modified.
- Next: after local workspace and exact Blender 5.3.0 are restored, run the unchanged 40-case 0.1.0 baseline first; then extract and audit the archived updater against this independent contract, followed by real Boolean-output POINT/EDGE/FACE correspondence and native A/B. Keep the manifold/seam policy open for the owner.


## 2026-12-02 — D08 incidence-delta updater source audit (host-only)

- Pre-write expected branch HEAD: cf1862b51e7c53484e25655ee0ffd8d4cab3d3b9; branch compared identical immediately before handoff update. Frozen merge base remains 367aacffa24b4267b82b87262c35d538a687687f.
- Recovered the updater source module from the archived XZ prefix. The archive itself is corrupt: Git blob 051ba2e93d36b682e1793353cd8f5019adbd46fe, 14,747 bytes, actual SHA-256 a5b6ab7ebf931eb3cadc99b3f6529d62d135d69b4215a3ed18aea1297e2cd692; sidecar claims c26cc3cf36028ab2294e4b1bd3d5b920d1b96b121b964fe3ddc76e55da66e45f. `xz -t` fails. Decoder recovered 73,685 uncompressed prefix bytes before failing at input offset 13,568; nine complete members recovered. Module SHA f28cc9fdced84b672c2a333cd5cf730f56b595be1011e4213a4dc51d3ba05fe2 matches its embedded manifest.
- Re-ran recovered source: 14/14 unit tests PASS, 3/3 py_compile PASS. Recovered 16-fixture manifest SHA-256: 4719c917ebb13240c737d1a4f70d7df0c79883f279fb2ebb2bfce7f7e482707b; fixture-hash list SHA-256: ae6ebfe9e23aca8a7300d67345c722521e0c35a0ffc12dc6b098d0865386db7b. Re-ran the 16-case 1/4/8/16 islands × 1/4/8/16 batches host benchmark (2 warmups, 7 interleaved repetitions): exact final digest parity 16/16; median of fixture medians scan 4.7730005 ms, rebuild 3.7242185 ms, delta 1.6703585 ms; delta won 12/16 against each alternative. Host-only, not Blender.
- Two adversarial correctness gaps reproduced: (1) mutate an untouched public `edge_to_faces` entry without updating stored digest; valid delta is accepted, then independent scan parity fails. (2) omit an added FACE and forge `after_digest` from the same incomplete predicted state; delta is accepted and differs from intended actual-after. The API does not enforce independent after-witness provenance.
- Scope limitation: the updater models EDGE IDs and FACE-to-EDGE incidence only; no POINT domain, endpoint keys, coordinates, or birth mapping. It rejects EDGE ID overlap between removed/added sets, so same-ID endpoint rebind is not represented. Do not integrate.
- Full report: docs/D08_INCIDENCE_DELTA_SOURCE_AUDIT_2026-12-02.md. Exact source, test, runner, fixture, and archive hashes plus reproduction details are recorded there.
- Native blocker unchanged: /workspace is absent; exact Blender 5.3.0 build 02f0899d78e3 is unavailable. The 40-case geometry baseline, native FLOAT/POINT/EDGE/Boolean/seam/island gates, and GUI layout remain NOT RUN.
- Main, v0.1.0 and released source remain frozen; their z_bend.py blob is still 1b972f313b8d2697274e28d194aad6d59c8f344c. All three workflow blobs match main/target. Native workflow excludes impl/** pushes, nightly is qa-only, TEST20 PR base is impl/test17-fast-cleanup; no PR targets this branch. This pass uses [skip ci]; no Actions/CI/release/merge/promotion.
- No product code, 46 public input IDs, R40–R43, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack was modified.
- Next: recover/regenerate the complete archive with matching SHA sidecar; formalize immutable index ownership and independently sourced after-state witness; add EDGE ID/endpoint/POINT birth cases. When exact Blender 5.3.0 is restored, run unchanged 40-case 0.1.0 baseline first. Keep the manifold/seam policy open for the owner.


## 2026-12-02 — D08 immutable incidence index and actual-after witness (host-only)

- Pre-write expected branch HEAD: `2c70a29566678361a244c48530af0d92ce3bb799`; checked immediately before writing. Frozen merge base remains `367aacffa24b4267b82b87262c35d538a687687f`, 58 commits ahead / 0 behind before this pass.
- Added a separate reference-contract prototype; it does not import or modify `z_bend.py` and does not replace the recovered updater.
- Index state is deeply immutable (frozen V/E/F records, nested tuples, tuple-only views). Delta has no producer-supplied `after_digest`; application requires an independently scanned actual-after mesh object and exact V/E/F equality.
- Added endpoint-aware same-ID EDGE rebind as exact remove+add records, plus POINT/EDGE birth correspondence: only positive POINT birth with exactly two incident EDGE IDs, both carrying the same birth ID, is accepted. Unknown/mismatched/over-valent points are not promoted. Loose edges, isolated points and non-manifold incidence multiplicity are retained.
- Host results: 21/21 tests PASS under each PYTHONHASHSEED 0/1/42/12345 (84 executions); 3/3 py_compile; 256 deterministic sequences; 1,856 delta applications across 1/4/8/16 islands and 1/4/8/16 mutation rounds; zero actual-after scan or birth-pair mismatches. Manifest is byte-identical under all four seeds; decompressed SHA-256 `dd7345e23b09f30300ae7066d85d48a362ed36733d69e0b6a9091a65527e7fad`.
- Bundle: `research/archives/D08_IMMUTABLE_INCIDENCE_WITNESS_2026-12-02.tar.gz`; SHA-256 `929d6abd18221e27c9fa3084e9d7d8f681d60211d353448f993f2ff301fe89a0`. Local `gzip -t` and `tar -tzf` both PASS. Human-readable summary: `docs/D08_IMMUTABLE_INCIDENCE_WITNESS_2026-12-02.md`.
- This is a correctness oracle with a full O(V+E+F) actual-state scan per mutation, not a performance candidate. Pure Python cannot cryptographically prove that a caller passed a real Blender mesh; the future native adapter must read the evaluated Boolean/cleanup result directly.
- Runtime blocker unchanged: `/workspace` absent; pinned Blender 5.3.0 build `02f0899d78e3` unavailable. No 40-case geometry rerun or native FLOAT/Boolean/POINT/EDGE/seam/island/GUI/performance gate was run.
- Workflow blobs remain identical on main/target: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`; triggers were inspected. Native push excludes `impl/**`; no PR targets this branch. Commit uses `[skip ci]`; no Actions/CI, paid service, release, PR, merge or promotion.
- Main/tag and release asset remain frozen; no product code, public socket IDs, R40–R43, pre.5, TEST17, TEST20/22/23/24, or Z UV Pack changed.
- Next: create a Blender 5.3.0 native adapter from actual evaluated mesh data, rerun the two adversarial cases against the recovered updater, then run the unchanged 40-case 0.1.0 geometry baseline before any native optimization test.


## 2026-12-02 — automation checkpoint: exact native runtime unavailable

- Fresh pre-write refs: `main` and `v0.1.0` both resolve to `367aacffa24b4267b82b87262c35d538a687687f`. Released `z_bend.py` blob remains `1b972f313b8d2697274e28d194aad6d59c8f344c`; release identity remains 545888 bytes / SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Research branch pre-write HEAD: `776607793dfe05b69bc7c68a42b68df33e34612a`; frozen merge base is the exact 0.1.0 commit (59 ahead / 0 behind). No open PR targets this branch. The branch diff remains limited to research docs, tests, tools, manifests and evidence; no product source or release file is changed.
- Local environment recheck: `/workspace` is absent; `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent/not executable. No Blender process was started; no 4.3.2 substitution. This prevents the corrected 40-case geometry rerun and every native D08/GUI/performance gate.
- Workflow blobs were re-fetched on main and this target branch and match:
- .github/workflows/blender-5_3-native.yml: blob 4f13b96ed6227e347e80a6e243297bb8201df65c; on: |   workflow_dispatch: |   push: |     branches-ignore: |     paths: |   pull_request: |     branches: |     paths:
- .github/workflows/nightly-local-runtime.yml: blob 35617e3d9c406dc9aa77cf5155efbf0183bcef6e; on: |   push: |     branches: [qa/nightly-stabilization-5.3] |     paths: [.github/workflows/nightly-local-runtime.yml]
- .github/workflows/test20-symmetry.yml: blob 51f4969774fb5e0775411e9f5f6245fe1e0c1256; on: |   pull_request: |     branches: ['impl/test17-fast-cleanup'] |     paths: ['z_bend.py', 'tests/**', '.github/workflows/test20-symmetry.yml'] |   workflow_dispatch:
  No Actions, workflow dispatch, CI, runner, release, merge or promotion was invoked. Any future commit remains `[skip ci]`.
- No new test PASS is claimed in this checkpoint. Existing host-only results and their exact manifests remain as recorded above; they do not substitute for native geometry or timing.
- **Pause condition:** there is no remaining native work executable in this environment, and repeating host models would not close the blocked gates. Keep this task paused until the prescribed workspace and exact Blender 5.3.0 build `02f0899d78e3` are available; do not alter the hourly schedule.
- **Next concrete step after restoration:** verify the executable version/build hash first; run the unchanged 40-case 0.1.0 geometry baseline with the corrected fixture; then run the two updater adversarial cases against an independently read evaluated Boolean mesh, followed by native POINT/EDGE correspondence, paired cleanup/seam certification, 1/4/8/16-island accumulator and dirty-modifier timing. GUI layout remains a separate real-display gate. Preserve the current owner-only manifold/seam policy question and all R40–R43 semantics.


## 2026-12-02 — D08 evaluated-mesh witness adapter prepared (host-only)

- Pre-write target research-branch HEAD was 951e1471f428809f7c19ddd8b875830bc19a9193; merge base remains frozen 0.1.0 367aacffa24b4267b82b87262c35d538a687687f (60 ahead / 0 behind before this pass). Work was staged from that exact HEAD on impl/d08-native-witness-stage-2026-12-02; the primary research branch is to be advanced only with an expected-SHA fast-forward lease.
- Added read-only research/d08_blender53_native_witness.py. It captures the final evaluated mesh of a named last Geometry Nodes modifier via evaluated_get, to_mesh(preserve_all_data_layers=True, depsgraph=...), and to_mesh_clear() in finally. It records POINT/EDGE/FACE/CORNER topology, coordinates, normals, UV layers, generic supported attributes, material slots, smooth/seam/sharp flags and world matrix. It refuses missing/wrong-domain/duplicate IDs, unsupported attributes and non-finite data by default.
- Added tests/blender_53_d08_native_witness.py with strict Blender 5.3.0 / build 02f0899d78e3 verification, plus tests/test_d08_blender53_native_witness.py host contract tests. Birth certification requires stable POINT/EDGE identities and both birth attributes; positive POINT birth is accepted only with exactly two incident EDGE records carrying the same birth ID. Same-ID endpoint rebind is reported only when both snapshots have stable IDs.
- Important scope limit: the adapter does not inspect or rewire internal GN nodes. The desired Boolean output and post-cleanup output must each be exposed by a separate non-destructive probe object's final GN modifier. The illustrative CLI attribute names in the report are placeholders; exact names must come from the recovered updater/manifest.
- Host-only results on CPython 3.13.5: 17/17 tests PASS under each PYTHONHASHSEED 0, 1, 42, 12345 (68/68 total; 0 failures/errors/skips); py_compile 3/3 PASS. Fixture IDs W01–W17: evidence/d08_native_witness_fixture_manifest.json. Run record: evidence/d08_native_witness_host_results.txt.
- SHA-256: adapter 85ab47aebed6fd6d83ef305b007b473f1f166f55bc561e69557a12bf311c7716; host tests bf07e351f17a64d069ad75cf2f4c8f73b2d22b6ececd4eb9364d1f85b7c12673; native runner 88fbc8e5ff9569896d9afb3a010ef5ed27402d88a64155af6a52ca4f5980013c; fixture manifest 98e7d233be02140a496fa3c20fa2807396631bfda9d2d6b14c5b95152aeea73a; host results badc72414b9bb13aefd84d26d2502d5ad2409107d8f71ba7e6b8111479707e7c; evidence manifest 0490a965c69896d761c89ba6da8961339f5cfff79c5c1c652a674950f2fdaa53; report e6339dc06ef3750a5849d7bf4b4e698be33c3ee2b9f6b54aa4970c5a12dd8832.
- Runtime blocker unchanged: /workspace and the exact pinned Blender executable are absent. Native runner was syntax-compiled but NOT RUN. No Blender API compatibility, actual Boolean output, cleanup/seam, 40-case geometry, GUI or performance PASS is claimed.
- Rechecked frozen z_bend.py blob on main, tag and research branch: 1b972f313b8d2697274e28d194aad6d59c8f344c; release source remains 545888 bytes / SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5. Three workflow blobs match main/target (native 4f13b96ed6227e347e80a6e243297bb8201df65c, nightly 35617e3d9c406dc9aa77cf5155efbf0183bcef6e, TEST20 51f4969774fb5e0775411e9f5f6245fe1e0c1256); native push ignores impl/**, nightly is QA-branch/path-only, TEST20 is PR-base-specific. No PR targets the research branch. All commits use [skip ci]; no Actions, CI, runner, paid service, release, PR, merge or promotion.
- No product source, 46 public input IDs, R40–R43, pre.5, TEST17, TEST20/22/23/24 or Z UV Pack changed. The owner-only manifold/seam policy remains open; this adapter introduces no new policy.
- Next: when the exact local runtime is restored, verify version/build; run the unchanged 40-case 0.1.0 geometry baseline first; then prepare separate non-destructive Boolean-output and post-cleanup probe objects, replace placeholder attribute names with verified D08 names, capture both snapshots, and run the two adversarial updater cases plus exact POINT/EDGE birth and endpoint-rebind checks. Native performance and GUI gates remain separate.


## 2026-12-02 — frozen 0.1.0 D08 birth schema binding (host-only)

- Pre-write research branch HEAD checked against expected SHA: `6df1ec43dd1fddddd429681b50fd417ce760df7f`; main and v0.1.0 remain `367aacffa24b4267b82b87262c35d538a687687f`.
- Re-read release record, AGENTS, R40–R43, optimization roadmap, local pipeline, current handoff and native witness report. Main/target workflow blobs remain identical: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Triggers were inspected; this commit is on `impl/**`, with `[skip ci]`. Open draft PRs #1–#3 target other branches; none targets this research branch. No PR or workflow was changed.
- Frozen source inspection (blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`) resolved exact D08 attributes: Slice POINT `Z_Bend_SliceBirth` INT and `Z_Bend_SliceBirthX` FLOAT; Slice EDGE `Z_Bend_EdgeBirth` INT; Planar support POINT `Z_Bend_SupportBirth` INT and `Z_Bend_SupportBirthStation` FLOAT; Planar support shares EDGE `Z_Bend_EdgeBirth` INT. Source constants lines 3121–3125; birth graph lines 3164–3239; cleanup predicate lines 3241–3255.
- The D08 birth stage writes no persistent mesh POINT/EDGE identity attributes. Witness fallback array indices are valid within one evaluated snapshot only. The old `certify_point_edge_birth` helper's stable-ID precondition therefore did not match the frozen release. Added isolated schema bridge and 18-case host suite in `D08_ZBEND_BIRTH_SCHEMA_2026-12-02.tar.gz`; no product or adapter source changed.
- Host: CPython 3.13.5; 18/18 tests PASS for each hash seed 0/1/42/12345 (72/72); py_compile 2/2 PASS. Fixture manifest SHA-256 `3af5c3698d8160dfe89ef011f77f7c3a108a66cbc1914e04003b5a8525af3b5d`; source `6431781d30ed0072eb7b8c9803b98b02dcb1ff7656e44e714567130939fd92c0`; tests `33eb95e86463ab5d9ff49aab001c72016a08b9de41ef67ae5c0c612752c442ce`; result log `d0462e34c38f406b0876556f56129ca13721167c1198ff628655073450aee098`; evidence manifest `e23716c098f9755b5bd26edd30ccf555f79fcb97d5be338941681575fd624624`. Archive SHA-256 `61234779099e1fa41d446919ab6fab8d4310294cb77d00cccf5a845a86b1eced`, 8661 bytes; gzip/tar integrity PASS.
- Native blocker rechecked: `/workspace` absent and prescribed Blender binary absent/not executable. Blender 5.3.0 build `02f0899d78e3` NOT RUN. Corrected 40-case baseline, actual Boolean birth/Sample Nearest, paired cleanup/seam, FLOAT partition, native island performance and GUI remain NOT_RUN.
- No product source, public socket IDs, R40–R43, main/tag/release asset, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack changed. No Actions, CI, paid compute, release, PR, merge or promotion.
- Next: after exact Blender 5.3.0 returns, run unchanged 40-case baseline first; then capture Slice and Planar-support birth attributes on separate Boolean and post-cleanup probe objects. Keep cross-snapshot EDGE rebind uncertified until stable identities are genuinely available.


## 2026-12-02 — D08 frozen birth-profile bridge (host-only)

- Pre-write branch lease: `impl/research-0.1.0-d08-batch-collapse` at `ece2a24d665c858668ecd62e6910170f288aee93`; merge base remains exact frozen 0.1.0 `367aacffa24b4267b82b87262c35d538a687687f`. No open PR targets this branch.
- Re-read `RELEASE_0.1.0.md`, `AGENTS.md`, `REQUIREMENTS.md` R40–R43, `OPTIMIZATION_ROADMAP.md`, `LOCAL_PIPELINE.md`, current D08 handoff and native witness adapter. Main/tag/source identity unchanged.
- Added an isolated bridge for the actual frozen birth schema: Slice POINT `Z_Bend_SliceBirth` INT + station `Z_Bend_SliceBirthX` FLOAT; Planar support POINT `Z_Bend_SupportBirth` INT + station `Z_Bend_SupportBirthStation` FLOAT; both use EDGE `Z_Bend_EdgeBirth` INT.
- The D08 birth stage has no persistent POINT/EDGE identity attributes. The new bridge deliberately configures no fabricated identity fields, validates station/birth payloads, and certifies the existing within-snapshot predicate using snapshot-local indices. It labels that scope and refuses to claim cross-snapshot EDGE rebind. The native runner has separate `boolean` and `post_cleanup` stages; run each stage/profile on a separate non-destructive probe object.
- Host results on CPython 3.13.5: 23/23 tests for each hash seed 0/1/42/12345 = 92/92 executions; 0 failures/errors/skips. py_compile 3/3 PASS. Canonical fixture manifest SHA-256: `3f41faf975e7e9722e3dc38f6c445757f80ba693b62081e5dc1b52ac18e6ee29`.
- The bridge, host tests, native runner, manifest, host evidence and report are tracked as individual text files. The initial local archive was only a temporary packaging check and was not retained in the repository; see the integrity-correction entry below.
- Runtime blocker unchanged: `/workspace` absent and pinned Blender `5.3.0 / 02f0899d78e3` unavailable. Native runner syntax only; no actual Blender API, Boolean/post-cleanup, 40-case geometry, seam, GUI or performance PASS is claimed.
- Main and tag remain `367aacffa24b4267b82b87262c35d538a687687f`; release blob remains `1b972f313b8d2697274e28d194aad6d59c8f344c`. Workflow blobs match main/target: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push ignores `impl/**`; nightly is qa-only; TEST20 PR base is `impl/test17-fast-cleanup`. No PR targets this branch. Commit uses `[skip ci]`; no Actions, CI, paid compute, PR, release, merge or promotion.
- No product source, 46 public input IDs, R40–R43, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack changed. The owner-only seam/manifold policy remains open.
- **Next:** after exact Blender 5.3.0 returns, run the unchanged 40-case 0.1.0 geometry baseline first. Then run Slice and Planar-support Boolean and post-cleanup probes separately. Cross-snapshot EDGE rebind remains uncertified unless stable identities are genuinely present.


## 2026-12-02 — D08 birth bridge artifact integrity correction

- A post-commit integrity audit found the previously uploaded compressed archive blob did not match the locally generated archive Git blob SHA. The archive and its sidecar have been removed from the branch; no invalid archive is retained as evidence.
- The bridge source, 23-case host tests and strict Blender 5.3 runner are now tracked as individual text files so their contents can be reviewed and their SHA-256 values checked directly. The manifest, host summary, report and checksum list are also individual files.
- The original local package was extracted and tested successfully before upload (8 members, 92/92 host test executions, 3/3 compile, gzip integrity), but that archive is not a repository artifact and its SHA is not used as a downloadable link.
- Native Blender remains NOT RUN because the pinned 5.3.0 build is unavailable. All earlier claims about main/tag/product immutability remain unchanged.
- Next: exact Blender 5.3.0 availability check; then unchanged 40-case baseline, followed by separate Slice/Planar-support Boolean and post-cleanup probes. No cross-snapshot rebind claim without stable IDs.


## 2026-12-02 — D08 bridge tracked-source verification

- A follow-up audit removed the mismatched compressed package and sidecar; the bridge source, host tests, strict native runner, fixture manifest, evidence and report are now individually tracked.
- Re-fetched source/test/runner/manifest blob IDs match local `git hash-object`: module `7199982b3d4e3d2f0d0ceda62818ddd191d09ea8`, tests `78f967de52fc0360d52380ed6d6bddbc492e1808`, runner `d42533f8b3208753cca9759674cf2b220fd6e9c3`, manifest `e3d2a46d4840fabbb40c5c33bf0512183defb499`.
- The exact tracked test file was synchronized to the local host checkout and rerun: 23/23 PASS for each hash seed 0/1/42/12345 (92/92 total); py_compile 3/3 PASS. Updated test SHA-256: `1298f37ee0c744dc7dc9eaed9967d0c408383a2e2f9d3a78248533cc66a66b88`.
- The branch head at this verification point is `6bbdecb836fdadcb1a54ee08d27f0112e38cd82a`; frozen merge base remains `367aacffa24b4267b82b87262c35d538a687687f`. No product files changed.
- Exact Blender 5.3.0 build `02f0899d78e3` remains unavailable; native probes and geometry/performance/GUI gates remain NOT RUN.

## 2026-12-02 — final D08 birth bridge integrity checkpoint

- Final branch HEAD: `6bbdecb836fdadcb1a54ee08d27f0112e38cd82a`; compare to frozen 0.1.0: 75 ahead / 0 behind, merge base exact `367aacffa24b4267b82b87262c35d538a687687f`.
- The earlier compressed archive claim is superseded: archive and sidecar are absent from the branch. Source/test/runner/manifest are individually tracked, and their Git blob IDs match the local `git hash-object` results. Exact host tests and compile were rerun from the matching tracked source files.
- Current `main` and `v0.1.0` remain frozen; `z_bend.py` blob on main/tag/research is `1b972f313b8d2697274e28d194aad6d59c8f344c`. All three workflow blobs remain identical on main/target; no open PR targets this branch. No Actions/CI/release/merge/promotion.
- Native Blender 5.3.0 build `02f0899d78e3` remains unavailable. Native geometry, Boolean, seam, GUI and performance gates remain NOT RUN.


## 2026-12-02 — D08 paired Boolean/post-cleanup probe contract (host-only)

- Pre-write branch lease: `impl/research-0.1.0-d08-batch-collapse` at `0ef5575b716ae2e17ada9208e4a6eaa03cff5db0`; exact frozen baseline and main/tag remain `367aacffa24b4267b82b87262c35d538a687687f`.
- Added a strict four-object probe manifest and host pair contract for Slice/Boolean, Slice/post-cleanup, Planar Support/Boolean, and Planar Support/post-cleanup. The pinned Blender runner verifies source SHA, saved .blend SHA, manifest SHA, runtime version/build, four distinct mesh objects, exactly one GN modifier per object, and identical original mesh plus object-transform snapshots. It writes four full evaluated snapshots plus per-stage reports and an aggregate-only pair summary.
- The runner is read-only. Stage labels are declarative in the manifest; it verifies the named final modifier and does not inspect or rewrite internal node-tree semantics. It does not claim cross-snapshot POINT/EDGE correspondence.
- Host: CPython 3.13.5. 31/31 tests PASS for each hash seed 0/1/42/12345 = 124/124 executions; 0 failures/errors/skips. py_compile 3/3 PASS. A local ZIP packaging round-trip was extracted and checked (3 member hashes and 31 tests); the ZIP is not a repository artifact. The runtime printed a spreadsheet warmup warning on subprocess startup; all test processes exited 0 and unittest reported OK.
- Fixture manifest SHA-256: `cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50`.
- Source SHA-256: pair contract `498c6d815b0e5fe14f75a17058f0b27139d2f47b61d8e8544b5edd71f2637cb5`; host tests `9b2a964be4537bc852ecb145a3e11f7b8a9a2b6e3818fc7ce256d989d8f0457a`; native runner `d5696b5fc8b528537f35142127f9407669dd3d4450f62637247a9b4350a5630f`; fixture manifest `cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50`; report `a30cad8defed8d8ff1d3d30a51d89cb0af347d8d36d7baf98bea421a54a1d07d`.
- Blender 5.3.0 build `02f0899d78e3` remains unavailable at the prescribed local path; native runner NOT RUN. No Boolean, cleanup, geometry, seam, GUI, or performance PASS is claimed. Stage deltas are aggregate-only; cross-snapshot EDGE rebind is NOT_COMPARABLE without stable identities. Owner-only seam/manifold policy remains unresolved and was not selected.
- Workflow audit before writes: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` match main. Native push excludes `impl/**`; nightly targets only its qa branch; TEST20 pull_request base is `impl/test17-fast-cleanup`. Existing open PRs #1–#3 target other branches; none targets this branch. No Actions or CI run was started.
- Repository write correction: one evidence-file Contents API call omitted the explicit branch argument and temporarily advanced main to `56a7e19e39c6642990e4512a6b77f4c121423d0f` (one evidence JSON only). It was immediately force-with-lease reset using that exact expected SHA to `367aacffa24b4267b82b87262c35d538a687687f`. Final main/tag comparison is identical; the temporary commit is unreferenced. No product source, release asset, workflow, or historical test file was changed. Future Contents writes explicitly pass the research branch.
- No product source, 46 public input IDs, R40–R43, main/tag/release asset, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack changed. No release, merge, promotion, PR, or Actions.
- Next: after exact Blender 5.3.0 returns, run the unchanged 40-case 0.1.0 geometry baseline first. Then prepare/save the four-object .blend named by the manifest, run the paired runner, and inspect all full snapshots. Do not choose a seam/manifold policy without the owner.


## 2026-12-02 — D08 paired-probe artifact integrity verifier (host-only)

- Created isolated child research branch impl/research-0.1.0-d08-pair-artifact-audit from research parent HEAD 3a800b862679f5a40e006dc1b35cd6fee558e156. Its merge base with main/tag is the exact frozen 0.1.0 commit 367aacffa24b4267b82b87262c35d538a687687f. This pass did not write to the parent research branch.
- Artifact commit: 6596a612d053829ea21f0d23b1ae0631ed2bddf4. It adds research/d08_pair_artifact_audit.py, its tests, a fixture manifest, host evidence, a report and an adapter-identity clarification.
- The audit closes an evidence gap in the four-probe runner: it reopens each report/snapshot, recomputes the canonical snapshot hash and internal topology/geometry/payload hashes, validates the actual frozen 0.1.0 birth attribute schema, recomputes the local two-matching-incident-EDGE certificate, and rebuilds aggregate-only stage deltas. It rejects traversal, symlinks, missing artifacts, non-standard JSON numbers, source/.blend hash mismatch, and metadata/certificate tampering.
- Host results: CPython 3.13.5; 9/9 tests for each hash seed 0, 1, 42, 12345 = 36/36 executions; 0 failures/errors/skips; py_compile 2/2 PASS. Fixtures are synthetic audit-contract records, not evaluated Boolean output and not product geometry.
- Exact SHA-256: audit module e7c5e77c2400f02ccd890ddcb2a549bfe7af68582868cd245db18692df6e1329; tests a5248708fef786f9115999b2a1c1084e72c577246b4b8dd4cd86f6298f2a7970; fixture manifest 6e0dc2e78b4d221a69eb3a009550fc355eeddaf238b99ee4f419ed1da4e67275; results 743a058154d546945ce42b7e1d6570c05541bc052a7e46235a2548a1ad02979e. Full file hashes and fixture cases are in research/d08_pair_artifact_audit_manifest.json and evidence/d08_pair_artifact_audit_results.json.
- Tracked Git blob IDs were re-fetched and matched the locally computed blob IDs for all eight added files. Main/tag z_bend.py blob remains 1b972f313b8d2697274e28d194aad6d59c8f344c; release asset remains 545888 bytes with SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5. Research branch is 86 ahead / 0 behind, merge base exact 0.1.0.
- Native runtime check repeated: /workspace is absent and the required Blender binary is not executable/available. Blender 5.3.0 build 02f0899d78e3 was NOT RUN. Geometry rerun, native Boolean/cleanup probes, seam certification, FLOAT partition, native 1/4/8/16-island performance and GUI layout remain NOT RUN.
- Explicit audit limitation: the existing probe runner does not save input_object.snapshot.json. The audit only checks that input_object_snapshot_sha256 is consistent across reports/summary; it does not independently recompute that input digest. Cross-snapshot POINT/EDGE identity remains NOT_COMPARABLE; seam policy remains UNRESOLVED_OWNER_DECISION.
- Workflow preflight on main and this target: native 4f13b96ed6227e347e80a6e243297bb8201df65c, nightly 35617e3d9c406dc9aa77cf5155efbf0183bcef6e, TEST20 51f4969774fb5e0775411e9f5f6245fe1e0c1256; all blobs identical. Native push excludes impl/** and PR base is main/qa only; nightly only targets qa/nightly-stabilization-5.3; TEST20 PR base is impl/test17-fast-cleanup. No PR targets this branch. Both commits use [skip ci]; no Actions/CI were started.
- No product source, public socket, R40–R43 behavior, main, v0.1.0, release asset, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack changed. No PR, release, merge or promotion.
- Next concrete step: add an input snapshot file to a separate read-only runner revision and verify all four probe objects share that exact input snapshot. When the pinned Blender 5.3.0 binary returns, run the unchanged 40-case 0.1.0 geometry baseline first, then the four Boolean/post-cleanup probes. Do not infer a new seam/manifold policy or persistent IDs.


## 2026-12-02 — D08 artifact-audit contract correction

A static comparison against the actual research/d08_birth_pair_contract.py found that the pair summary uses singular delta keys: point_count_delta, edge_count_delta, face_count_delta and corner_count_delta. The first audit implementation (commit 6596a612d053829ea21f0d23b1ae0631ed2bddf4) assumed plural keys and is superseded; do not use that version as the final verifier.

The verifier and synthetic summary fixtures were corrected to the exact pair-contract keys in commit ba68f56108b94c26e24cd3f1f82412c48830cb8e. The corrected tests were rerun: 9/9 PASS under each PYTHONHASHSEED 0, 1, 42 and 12345 (36/36 executions), plus py_compile 2/2 PASS. All eight tracked artifact blobs were re-fetched and matched their local Git blob IDs after correction.

Final SHA-256: module a60e8506620f23cc0578985acce8abb0a04b5b430c9a6eee1fe4b6c274667f56; tests 4825bad928dccd8b7b4984d45e8259ff4f86fde37447679c1f666cf6e3a608d4; fixture manifest 1014e46374dfe0d596df3b89e4746db88cef37327b0606b12fd48270d758abd7; results c966f435f022cd270a9d8709c23ceaa5342825455020f468184a3304b2a57232. The exact fixture manifest is research/d08_pair_artifact_audit_manifest.json.

The audit still reports only ARTIFACT_INTEGRITY_PASS on synthetic host fixtures. It does not claim Blender geometry validation. The missing input_object.snapshot.json remains an explicit provenance limitation; the pinned Blender 5.3.0 binary is still unavailable. No product or protected historical file changed.


## 2026-12-02 — D08 saved input-object snapshot provenance

- **Expected pre-write branch head:** `86e0680ffcf926e88ba65868d6848b4cdf4a5bd8`; branch comparison was required to be identical before constructing this commit.
- **Branch:** `impl/research-0.1.0-d08-pair-artifact-audit`; merge base remains frozen `v0.1.0` commit `367aacffa24b4267b82b87262c35d538a687687f`.
- **Frozen source:** `z_bend.py` 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`. No product-source change.

### Work completed

The four-object read-only probe runner now serializes one `input_object.snapshot.json` from the first original object. It binds its canonical snapshot digest and raw-file SHA-256 into all four reports and the aggregate summary. The other three source objects must have the same canonical snapshot digest, including `matrix_world`. Existing output snapshot paths are not overwritten.

Added `research/d08_input_snapshot_contract.py` for strict host validation of the original source snapshot and `research/d08_pair_input_snapshot_audit.py` to verify the saved file and its binding to Slice/Planar Support × Boolean/Post Cleanup reports before delegating to the existing pair auditor. The validator recomputes raw file SHA-256, canonical snapshot SHA-256, topology/geometry/payload digests, counts/domains and transform shape. It rejects unsupported source attributes, non-finite values, missing/symlinked artifacts and report/summary disagreement.

### Host evidence

- CPython 3.13.5; Linux x86_64; glibc 2.41.
- 25/25 PASS for each `PYTHONHASHSEED` 0, 1, 42 and 12345: **100/100 executions**, zero failures/errors/skips.
- `py_compile`: 5/5 PASS (two modules, two host test files, updated Blender runner).
- Synthetic fixture only: 3 POINT, 2 EDGE, 0 FACE, 0 CORNER; two user attributes; 4 synthetic reports. No native mesh was evaluated.
- Exact SHA-256 manifest: `research/d08_input_snapshot_manifest.json`; results: `evidence/d08_input_snapshot_host_results.json`; checksum list: `research/D08_INPUT_SNAPSHOT_SHA256SUMS.txt`; test log: `evidence/host_test_runs.txt`; compile log: `evidence/py_compile.txt`.
- Technical report: `docs/D08_INPUT_SNAPSHOT_PROVENANCE_2026-12-02.md`.

### Native blocker and limitations

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not run. Therefore the runner was syntax-compiled only; no real input snapshot, Boolean/post-cleanup probes, corrected 40-case geometry rerun, paired seam certification, GUI layout or performance benchmark was produced. Do not treat host fixtures as geometry PASS or as proof of performance. Stable cross-snapshot POINT/EDGE identity remains unproven; the seam/manifold policy remains an owner decision.

### Workflow / concurrency preflight

Before repository write, the three workflow blobs were checked on main and this target branch and were byte-identical. No workflow file is part of this change. Open PRs were reviewed; none targets this branch. The commit message must include `[skip ci]`. No Actions/CI, paid compute, release, merge or promotion is authorized.

### Preservation

No changes to main, tag/release asset, `pre.5`, TEST17, historical TEST20/22/23/24, R40–R43, 46 public input identifiers, or Z UV Pack. No geometry, UV, material, normal, attribute, topology, warning or input semantics were changed.

### Next concrete step

On restoration of the exact Blender 5.3.0 build `02f0899d78e3`: (1) verify version/build and exact source SHA; (2) run the unchanged 40-case geometry baseline first; (3) execute the four-object runner and retain `input_object.snapshot.json`; (4) run `d08_pair_input_snapshot_audit.py` against that output; (5) only then continue native POINT/EDGE correspondence and paired cleanup/seam certification. Do not infer a seam policy or benchmark result.


## 2026-12-02 — D08 input snapshot contract correction

After the first host run, the source snapshot validator was tightened to require `matrix_world` rather than treating it as optional. The runner always supplies the original object's transform; accepting a missing matrix would have weakened the intended input provenance contract. A dedicated negative test now covers that case.

The final host suite was rerun after this change:
- 26/26 PASS for each `PYTHONHASHSEED` 0, 1, 42 and 12345: **104/104 executions**.
- 0 failures, 0 errors, 0 skips.
- `py_compile`: 5/5 PASS, including the final runner revision.
- The runner now rejects any non-empty output directory before writing, preventing stale report/snapshot mixing.

Updated exact SHA-256 values are recorded in the same manifest and checksum list. Blender 5.3.0 build `02f0899d78e3` remains unavailable; no native geometry claim is made. The next step remains the pinned-runtime 40-case baseline followed by the four probes and wrapper audit.

## 2026-12-02 — D08 strict birth-snapshot guard (host-only)

- **Expected pre-write branch head:** `9113011b831e6413c83c438d2839c6b4d92a9c72`. The branch lease was rechecked immediately before the artifact commit; actual matched. Artifact commit: `92ff83831c327df613359913f77086e464e99ddb`.
- Added read-only `research/d08_birth_snapshot_guard.py` and `tests/test_d08_birth_snapshot_guard.py`. The guard audits the four fixed Slice/Planar Support × Boolean/Post Cleanup snapshot/report pairs after the existing pair runner. It recomputes each canonical snapshot SHA-256, validates raw birth attribute types without int/bool coercion, verifies dense snapshot-local POINT/EDGE indices and per-record identity flags, checks endpoint references, recertifies the exact local positive-POINT-birth / exactly-two-matching-incident-EDGE predicate, and requires exact report equality with the frozen bridge.
- This is a stricter evidence gate, not a product fix: the existing bridge can normalize malformed host INT values through `int(...)`; the guard rejects float/bool payloads instead. It does not change the bridge, native runner, or any geometry behavior. For frozen 0.1.0, identity remains snapshot-local and cross-snapshot EDGE rebind remains NOT_COMPARABLE.
- Host results on CPython 3.13.5: **40/40 tests PASS** for each `PYTHONHASHSEED` 0, 1, 42 and 12345 = **160/160 executions**, zero failures/errors/skips. `py_compile` 3/3 PASS. The synthetic fixture covers both birth profiles and both stages; 3 POINT, 2 EDGE, 0 FACE, 0 CORNER, one positive birth. The report-equivalence test used the exact frozen bridge source blob `7199982b3d4e3d2f0d0ceda62818ddd191d09ea8`.
- Exact SHA-256: guard `43f2b475fc892b0c5dea5caa6e5325bda090ff1d2d2b31604704c0d48606a1a1`; tests `fafcbce04b2f0d4920211c52a5db66e8116a6ea8af6c7fdeacfcfead8112400d`; manifest `311f935944ceb69ec272bcc71bc5f904c34dc19ac62395464132336da278ec87`; results `f8c51f8dccad58250dc030bde44bfd2fce1885fb0e22affadd8d8e2a34c084b0`. Full checksum list: `research/D08_BIRTH_SNAPSHOT_GUARD_SHA256SUMS.txt`; host logs: `evidence/host_test_runs.txt` and `evidence/py_compile.txt`; report: `docs/D08_BIRTH_SNAPSHOT_GUARD_2026-12-02.md`.
- Tracked blobs were re-fetched and matched for all eight added files. Research branch after artifact commit: 92 ahead / 0 behind, merge base exact `367aacffa24b4267b82b87262c35d538a687687f`. Main/tag source blob remains `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Pinned Blender executable remains unavailable; `/workspace` is absent. Blender 5.3.0 build `02f0899d78e3` was NOT RUN. No real Boolean, cleanup, geometry, UV/material/normal transfer, seam, GUI or performance PASS is claimed. No 40-case geometry rerun or FLOAT/island benchmark was substituted by host tests.
- Pre-write workflow audit: all three workflow blobs match main/target (native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`). Native push excludes `impl/**`; nightly is qa-only; TEST20 PR base is `impl/test17-fast-cleanup`. Existing PRs #1–#3 target other branches; none targets this branch. Commits use `[skip ci]`; no Actions/CI, paid compute, PR, release, merge or promotion.
- No changes to product source, main/tag/release asset, 46 public input identifiers, R40–R43, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack.
- **Next:** when the exact Blender 5.3.0 build returns, verify it and run the unchanged 40-case 0.1.0 geometry baseline first. Then run the four existing probes and, in order, the pair-artifact auditor, input-snapshot auditor and this birth-snapshot guard. Only after those gates should native FLOAT partition, paired cleanup/seam certification and 1/4/8/16-island measurements resume. Do not infer a seam policy or cross-snapshot IDs.
 

## 2026-12-02 — D08 exact-index type audit (host-only, isolated child branch)

- **Expected pre-write branch head:** `9050f2a1ee1f24d09d81b99fb9133a867088cac8`. The isolated child branch `impl/research-0.1.0-d08-exact-index-guard` was created from parent research head `27d65b4d7246f574a22cb15046e418e8a64e6c63`; merge base remains frozen 0.1.0 `367aacffa24b4267b82b87262c35d538a687687f`. No write was made to the parent research branch.
- Reviewed upstream input-snapshot contract blob `6b377b65fb30cd4d02b54a40e2627d4f78b10f99` and tests blob `78c51b790f7dcc0eaa5ec4378fd3bfc6a21e6cad`. Found a host evidence-contract gap: bool can pass equality-based dense POINT/EDGE/CORNER/FACE ordinals and identities, and `isinstance(value, int)` CORNER/FACE topology references because Python bool subclasses int. The existing EDGE endpoint and count paths explicitly reject bool and are not included in the finding.
- Added an isolated exact-index guard prototype and 19 host tests (18 rejection cases plus one valid triangle control). The prototype is **not integrated** into `d08_input_snapshot_contract.validate_input_snapshot`; the upstream validator is unchanged. A separate 12/12 language-semantics reproduction demonstrates the legacy predicates; it is not claimed as execution of the upstream validator.
- Local CPython 3.13.5: **19/19 PASS** under each `PYTHONHASHSEED` 0, 1, 42, 12345 = **76/76 executions**, zero failures/errors/skips. `py_compile` 2/2 PASS. Fixture: 3 POINT, 3 EDGE, 1 FACE, 3 CORNER.
- Exact SHA-256: prototype `3f98fa354c579f3c898a7f2803e0d6054bb8cdf629c8bcf35c34b54b67f0bdcb`; tests `73ad82436f7963dd89b07435fa2d5fc3dc625cbf2bdc544201dcd398ce92fc1c`. Exact Git blob IDs for the report, manifest, results, logs, and checksum list are recorded in `research/D08_EXACT_INDEX_GUARD_GIT_BLOBS.txt`; its own current blob is `f9146d173c93bc9e56e474f59c67e9fb420a0720`.
- Pre-write audit: main and v0.1.0 remain identical to `367aacffa24b4267b82b87262c35d538a687687f`; native workflow blob `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` match main and child target. Native push excludes `impl/**`; nightly pushes only to `qa/nightly-stabilization-5.3`; TEST20 PR target is `impl/test17-fast-cleanup`. Existing open PRs #1–#3 target other branches. All commits use `[skip ci]`; no Actions/CI was started.
- Blender 5.3.0 build `02f0899d78e3` remains unavailable at the required local path; `/workspace` is absent. Native geometry, 40-case rerun, FLOAT partition, POINT/EDGE correspondence, paired seam certification, GUI, and 1/4/8/16-island performance remain NOT RUN / NOT COMPARABLE as previously recorded.
- No product source, 46 public inputs, R40–R43, main/tag/release asset, pre.5, TEST17, historical TEST20/22/23/24, workflows, or Z UV Pack changed. No release, merge, promotion, PR, Actions, or paid compute.
- **Next:** integrate the exact-index checks into the existing input-snapshot contract on this child branch only, add 18 negative regression cases to the existing suite, and rerun the combined host suite under all four hash seeds. Then resume native D08 only after the pinned Blender 5.3.0 binary and unchanged 40-case baseline are available.


## 2026-12-03 — exact schema version in D08 index guard

- Pre-write branch lease was verified at `f6aa5fedef36c85f7a32f2abc4bc1305a4c707ff`; sequential writes used current blob SHA values. Frozen product baseline remains `367aacffa24b4267b82b87262c35d538a687687f`.
- Standalone research guard now requires `type(schema_version) is int` and value 1, rejecting `True`, `1.0`, and `"1"`; existing exact topology index checks remain.
- Host results: 22/22 tests under each of PYTHONHASHSEED 0, 1, 42, 12345 (88 executions); py_compile 2/2. CPython 3.13.5. Guard SHA-256 `98b06ad5dfb3876dc6dfcffb1d204d26024b490b0a47450c4fdbbabdf798862d`; tests SHA-256 `b2e3d01eb8f6f0b7b900dfc90c6d0bde78e030fffefd5a638d0908012f2206e2`.
- Standalone guard hardening only. Integration into `d08_input_snapshot_contract.validate_input_snapshot` is pending; no integrated contract PASS claimed.
- Blender 5.3.0 build `02f0899d78e3` is absent at the required path; native geometry, D08 and performance gates remain NOT_RUN.
- Next: integrate guard into snapshot contract with error translation, add contract regressions and run combined host suite; then exact Blender 5.3.0 unchanged 40-case baseline before native probes.
- No product source, release, workflows, historical fixtures or Z UV Pack changed. No Actions/CI/release/merge/promotion. `[skip ci]`.

# Z-Bend 0.1.0 — live research handoff

Status: isolated host-only research checkpoint. A seam-matching kernel and static layout property model have been tested in CPython; native D08 profiling, full geometry rerun and GUI layout remain blocked by the unavailable pinned Blender executable. No product candidate is proposed for manual QA.

## Immutable release identity

- `main`: `367aacffa24b4267b82b87262c35d538a687687f`
- `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`
- `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Release asset: `z_bend.py`, 545888 bytes
- Historical `pre.5`, TEST20, TEST22, TEST23 and TEST24 refs were not modified.

## Branch integrity

A previous branch named `impl/research-0.1.0-d08` was inspected but left untouched. Its checkpoint commit `d3446ac18a10070c5f3f8d86718ea966eb964a81` has the frozen main as parent, but its tree is not the frozen release tree: 163 paths are absent and 19 paths differ, including `z_bend.py` (blob `abfba0c40689c9627f5e685a3d5af35d3777c1e1`, 451479 bytes, instead of frozen blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes). It was not used as the candidate base.

A clean independent branch `impl/research-0.1.0-d08-r2` was created directly from exact commit `367aacffa24b4267b82b87262c35d538a687687f`. This branch is research/evidence only. The frozen product source is not edited.

## Requirements and prior evidence

Read on the frozen main: `docs/RELEASE_0.1.0.md`, `AGENTS.md`, `docs/REQUIREMENTS.md` R40–R43, `docs/OPTIMIZATION_ROADMAP.md`, `docs/LOCAL_PIPELINE.md`, plus the D08 source builders and existing handoff.

R42 remains unchanged: 0.02 only normalizes two conflicting positive public inputs before conversion/allocation; if the opposite input is zero, no pair reserve is applied. No reserve is applied to geometry, Snap or Mapping. Preserve actual stations, 1:1 Freeze, shared station, full straightening, validity and non-overlap. Do not invent a policy for incompatible full-Freeze lengths.

The 26 planned geometry scopes passed across two runs, not one single all-green pipeline execution. Corrected editing 115/115; unchanged A/B 132/132 against pre.5 and 132/132 against TEST17; generator 57/57; Final Position 57/57; Selective stack 10/10; Preview 28/28; R42 30/30; host 36/36. The initial 25/1 run had only the obsolete R42 oracle failure, later corrected independently. Eleven historical non-strict TEST13 observations remain `OBSERVED_DEFECT`, not PASS. GUI layout and dedicated performance benchmarks remain open. Do not claim universal V01–V16 certification.

## Work completed in this checkpoint

1. Audited exact D08 source stages and recorded the FLOAT / provenance / cleanup / seam / island critical path in `docs/D08_RESEARCH.md`.
2. Added pure-Python host oracles for POINT and EDGE birth decisions, exact cleanup candidate eligibility, unique one-to-one seam matching, disjoint one-ring batch eligibility, and sticky island accumulation.
3. Added a 40-case fixture manifest: standard/dense sheets × 1/4/8/16 islands × 1/4/8/12/24 cuts. Status remains `PLANNED_NOT_EXECUTED`.
4. Ran CPython 3.13.5 host tests: 47/47 PASS, 0 FAIL, 0 SKIP. `py_compile` PASS.
5. Audited generator layout code and the actual GUI layout harness; documented the remaining GUI gate in `docs/ARCHITECTURE_LAYOUT_RESEARCH.md`.
6. Added an isolated alternating-cycle seam-uniqueness kernel; 8/8 tests and exhaustive 66,066 graph comparisons passed. Synthetic Python graph-kernel timing shows the candidate slower at one edge, then 1.25×–30.41× faster at 4–64 vertices; this is not Blender timing.
7. Added source-derived static layout property tests; 7/7 passed across 5,000 DAGs and 1,000 center-layout cases. The real GUI gate remains open.

Host evidence hashes:

- Fixture manifest: `35b690afd9a0214fe986ac68e589537a48809b78d6785d56a6cde8b1dcc5447c`
- Host test log: `a971d9960fdbcb47d788068bf824e40cce4b006fb30415bee832ae56b5a52c08`
- Host oracle: `81a4ccc1848b7ce27ff3128ab35df2b3960e57d775e5046ee4bd86b8d8887268`
- Host test source: `63bdfbdfc2fd090a10162f549279c78e19238d833a15ec0c850e79457f7c5a35`
- Seam candidate source SHA-256: `9cd770b98014b96fd35a3b815ceefe68157345ceebf9644b0e92e36c35f76f7b` (Git blob `1b211440ec9d515573322555d4e133f2e69d4e06`)
- Seam candidate tests SHA-256: `4c4e816b25128f1b05aeaa4d1823968955c36024784020883de6bee5d4dfb27f` (Git blob `40664b2fef2f36edbaa901c39f509ab3fe1c1fb0`)
- Seam evidence JSON Git blob: `3af1aa8b397e793704a60550b59a0910595b92f2`
- Seam log Git blob: `dc00b8054d00878d3345d772063711f5abff2baf`
- Layout model SHA-256: `8a0c9b124ec8a2a74d0d4085a0693922104223ba577d911b32095a930872ac8e` (Git blob `e5d54e15d5192aa9e990e37304e390a104ddf7e9`)
- Layout tests SHA-256: `39c91d5c0df0d6746cc79b6401926b5e3dd1ad201efdb1d459e70cfc83a37001` (Git blob `d2675844b0fb9f9e1e3cdd7727b219fb2b1e8926`)
- Layout evidence Git blob: `c9af7a9bdf50a2c29c16889d04dae397bb9241ed`
- Layout log Git blob: `978ea8079fb358e41687821bd97f9583d50547b8`

## Runtime blocker

Required executable: `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`.

The path was checked in the available runtime and is absent; `/workspace` is not mounted. No Blender process was started. No 4.3.2 or other substitute was used. Therefore native 40-case D08 matrix, corrected full geometry rerun, whole-root A/B, native timing and GUI layout are all `NOT RUN`. The 40 fixture cases remain planned, not passed.

## Workflow and cost guard

Main workflow triggers were read before writing:

- `blender-5_3-native.yml`: push explicitly ignores `impl/**`; PR triggers target `main` and `qa/blender-5.3-modular-meshes`; manual `workflow_dispatch` exists but was not invoked.
- `nightly-local-runtime.yml`: push only on `qa/nightly-stabilization-5.3` when that workflow file changes.
- `test20-symmetry.yml`: PR target only `impl/test17-fast-cleanup`; manual `workflow_dispatch` exists but was not invoked.

No PR was opened, no Actions workflow was invoked, no release operation was performed, and no download, package install or paid resource was used. New commit message uses `[skip ci]`. Main and target workflow blobs were identical; the native workflow excludes `impl/**` pushes, the nightly workflow is scoped to `qa/nightly-stabilization-5.3`, and TEST20 PR triggers target a different base branch. Existing draft PRs #1–3 and the separate D11 branch were not modified.

## Next concrete step

When the exact local Blender 5.3.0 build `02f0899d78e3` is available: verify version/build first; run the 40-case baseline self-control; record actual Difference/Intersect, birth, cleanup, seam and island timing; then test one isolated optimization candidate at a time against exact 0.1.0. Follow with full 46-socket, Selective/Only Selective, Preview, warning, R42 and corrected geometry gates, then the real GUI layout test. No merge, release, promotion or manual-QA substitution without new explicit owner authorization.


## Host-only layout adjacency reuse checkpoint (30.11.2026)

Parent branch head before this checkpoint: `ace5ca7f8b47449f9948a9052dd5f4f72955fbb8`. Baseline remains exact `main`/`v0.1.0` `367aacffa24b4267b82b87262c35d538a687687f`; released source blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.

Added an isolated host-only candidate that reuses the `incoming`/`outgoing` maps already built by `layout_columns` in `layout_centers`, avoiding a second adjacency-map construction. No product source, GN graph, socket, modifier default, release asset or historical test ref was changed.

Evidence and SHA-256:
- Fixture manifest `research/layout_adjacency_reuse_manifest.json`: `9845035e6f1e5e19c4b3c72d3416af9d3ca91039183e955fbf082dea85763095`.
- Research module `research/layout_adjacency_reuse.py`: `6b71e8ff54b87033d37b2a25e414c95e735863f9b4a8cfae50138b644940f593`.
- Tests `tests/test_layout_adjacency_reuse.py`: `6ded44c1b23cb14f370d924a8f8795b508504f9b79668ca63e2199c96d71d3b7`.
- Results `evidence/layout_adjacency_reuse.json`: `65b18204d5487e202b68786b85987f5677bf159d1a4f1d186ab64888eda087ab`.
- Log `evidence/layout_adjacency_reuse.log`: `7c831e8aac112f8731cae1253db17fbc37133e616c20433b72d9202df6fdea54`.

Host results: 6/6 PASS, 0 FAIL/ERROR/SKIP; compile PASS; 1,000 deterministic DAGs had exact column/depth/center equality and exact incoming/outgoing map equality. Eight synthetic graph benchmarks used 2 warmup pairs and 11 interleaved measured pairs. Median of per-case paired ratios 1.057915x; range 0.991836x–1.136942x; 7/8 faster and one slightly slower. This is only a CPython layout-kernel measurement, not Blender generation or GN evaluation. Candidate remains research-only.

Runtime was rechecked at this pass: required `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Native D08 40-case matrix, corrected full geometry rerun, native A/B/performance and real GUI layout remain `NOT RUN`; no substitute Blender was used.

Workflow preflight: all three workflow blobs in main and target are identical. Native workflow push excludes `impl/**` and PR target is `qa/blender-5.3-modular-meshes`; nightly workflow is restricted to `qa/nightly-stabilization-5.3` plus its own file path; TEST20 workflow PR target is `impl/test17-fast-cleanup`. This commit uses `[skip ci]`; no Actions/CI was dispatched. The research branch has no open PR. Existing PRs #1–3 and other implementation branches were left untouched.

Next concrete step: when exact Blender 5.3.0 build `02f0899d78e3` is present, run the unchanged 40-case D08 baseline matrix and corrected full geometry pipeline first. Then compare the adjacency-reuse layout candidate against the exact 0.1.0 graph with standard and narrow GUI profiles, retaining exact logical links/socket IDs and screenshots. Do not promote on host timing alone.


## Host-only D08 midpoint spatial index checkpoint (30.11.2026)

Expected branch parent before this checkpoint: 558c6a984e7dba6d6a31052355d491bad4991c93. Baseline remains the exact frozen main/v0.1.0 commit 367aacffa24b4267b82b87262c35d538a687687f; source blob 1b972f313b8d2697274e28d194aad6d59c8f344c, 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.

Added an isolated midpoint spatial-hash candidate for the strict host unique-seam bijection oracle. Exact endpoint matching remains the final witness; unsafe numeric ranges fall back to the linear oracle; each island is certified independently. This is not the frozen product seam algorithm and is not a GN implementation.

Actual host results:
- 9/9 tests PASS, 0 failures/errors/skips; py_compile PASS.
- 2,000 deterministic and 1,000 broad-scale randomized adjacency sets exactly match the linear reference.
- 20/20 island/cut matrix cases pass: 1/4/8/16 islands × 1/4/8/12/24 cuts.
- 20 paired Python benchmarks, 2 warmups + 6 interleaved measured pairs each: median of per-case paired speedups 3.630199x; range 0.939479x–11.535252x; 16 faster and 4 slower. Small 8-edge-per-island cases are slightly slower; large 96-edge-per-island cases show the largest synthetic host-kernel gains.
- Scope is Python adjacency construction + the same strict matching checker only. No Blender Boolean output or product runtime was measured.

Fixture manifest SHA-256: e6636a2f67b1acbecabfffa98ea0131a7f9671b9b995be039250637af199be15.
Module/test/benchmark/evidence hashes and per-case measurements are recorded in evidence/d08_seam_spatial_index.json and evidence/d08_seam_spatial_index.log.

The pinned official Blender 5.3.0 build 02f0899d78e3 is still absent at /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender; /workspace is not mounted. Native D08, geometry rerun, 1/4/8/16 actual island benchmarks and GUI gates remain NOT RUN, not PASS. No alternate Blender version was used.

Before this write, main/tag and the target branch were checked against their expected refs; workflow files/triggers in main and target were identical. The branch has no open PR. Commit must use [skip ci]; do not create a PR, run Actions, merge, release or promote. Product source and historical fixtures remain untouched.

Next concrete step: when the exact pinned Blender build is available, run the 40-case unchanged 0.1.0 baseline first, then feed actual D08 Boolean seam edges into this isolated certificate A/B. Compare full adjacency witnesses and validity for 1/4/8/16 islands; only then decide whether any GN implementation experiment is justified. Continue to keep this host candidate out of z_bend.py.


Implementation/evidence commit for the midpoint spatial-index candidate: a1a1d70f646d5ad0c2bbf72d4615e4e0a4f7d4b0. This handoff reference is kept in a separate documentation-only checkpoint; the candidate remains unpromoted and product source remains unchanged.


## Host-only D08 streaming preflight checkpoint (30.11.2026)

Expected branch parent before this checkpoint: c206d97b6df230f322fa0746a45cab32a4f96580. Research baseline remains exact frozen main/v0.1.0 commit 367aacffa24b4267b82b87262c35d538a687687f; source blob 1b972f313b8d2697274e28d194aad6d59c8f344c, released asset 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.

Added research/d08_seam_spatial_streaming.py, an isolated memory-bounded numeric preflight for the prior host midpoint spatial index. It streams the exact same scaled-coordinate safety check without materializing three full-input lists. Bucket construction, 27-cell search, sorted candidate IDs, endpoint witness and linear fallback are unchanged. No z_bend.py, public input, geometry or historical fixture changes.

Actual host evidence:
- 5/5 unittest cases PASS; 0 FAIL/ERROR/SKIP.
- 10,000 deterministic randomized exact-adjacency comparisons matched the prior midpoint spatial index.
- EPS boundary, negative cells, scaled-coordinate limit and nextafter boundary, non-finite/unsafe fallback, empty/mismatched inputs and 1/4/8/16-island independence passed.
- py_compile PASS for module, test and benchmark.
- 12 paired timing cases (1/4/8/16 islands × 128/512/2048 edges per island), 2 warmups + 11 interleaved pairs: median per-case paired ratio 1.081227x, range 1.043971x–1.138921x; 12 faster, 0 slower in this run.
- At 2048 edges per island, tracemalloc temporary peak estimate (peak minus retained output) fell from about 1.532 MiB to 0.489 MiB, approximately 68.04%, for each island count. Total peak still grows with retained per-island adjacency output.
- Python runtime CPython 3.13.5 on Linux x86_64. Benchmark is a host microbenchmark of the prior host index, not Blender or product timing.

Fixture manifest SHA-256: fadd8c3d302b09592241a10d5da197b31e01e54b9d4e82bf5afd792d0b122278. Candidate/test/benchmark SHA-256 and evidence blobs are recorded in docs/D08_RESEARCH.md and evidence/d08_seam_spatial_streaming.json.

Runtime gate rechecked: /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. Exact Blender 5.3.0 build 02f0899d78e3 native geometry rerun, FLOAT Boolean seam A/B, attribute/topology checks, 1/4/8/16 native island timings and GUI layout remain NOT RUN, not PASS. No substitute Blender used.

Workflow preflight immediately before write:
- .github/workflows/blender-5_3-native.yml: main/target blob 4f13b96ed6227e347e80a6e243297bb8201df65c; push ignores impl/**, PR only targets main and qa/blender-5.3-modular-meshes; workflow_dispatch only, not invoked.
- .github/workflows/nightly-local-runtime.yml: main/target blob 35617e3d9c406dc9aa77cf5155efbf0183bcef6e; push only targets qa/nightly-stabilization-5.3 and its own workflow path.
- .github/workflows/test20-symmetry.yml: main/target blob 51f4969774fb5e0775411e9f5f6245fe1e0c1256; PR only targets impl/test17-fast-cleanup; workflow_dispatch only, not invoked.
- All three workflow blobs are identical between main and target. This commit uses [skip ci]; no Actions/CI was dispatched. Branch search found no PR for this research branch. Existing PRs #1–3 and active D11 work were not modified.

Next concrete step: when the exact pinned Blender 5.3.0 build is available, run the unchanged 40-case 0.1.0 baseline and corrected geometry pipeline first. Then feed actual D08 Boolean seam edges into the old and streaming host index adapters, compare exact adjacency witnesses and unique seam validity for 1/4/8/16 islands, and only then consider a native GN implementation experiment. Keep this candidate out of z_bend.py; no merge, release, promotion or manual handoff.


## Independent D08 linear-oracle checkpoint (30.11.2026)

Expected branch parent before write: 241a22965de8e0945653174c3ee53e06d02a1542. Frozen baseline remains main/v0.1.0 367aacffa24b4267b82b87262c35d538a687687f; released source SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.

Added tests/test_d08_seam_spatial_linear_oracle.py and a deterministic fixture manifest plus JSON/log evidence. The test compares both the unchanged midpoint spatial index and the streaming preflight candidate directly against the unchanged linear adjacency oracle:
- 3/3 test methods PASS; 0 FAIL/ERROR/SKIP.
- 20,000 seeded randomized fixtures.
- 50,000 near-scaled-limit adversarial fixtures (25,000 positive, 25,000 negative), with exact ULP-stepped offsets and direct/reversed endpoints.
- 25 EPS-axis boundary pairs.
- 70,025 fixture sets and 140,050 candidate-vs-linear result comparisons.
- CPython 3.13.5; test 9.552 s, process 10.33 s; py_compile PASS.
- Test SHA-256 536e0829c41d7c56a721de66cbb670250656eb61028a1f5a0b79cf725fad856e; manifest SHA-256 e1adcae41641cca405b627c92a69d8f803ade8598d9ad9a080cfbd9dc82889d8; evidence JSON SHA-256 59951ef92d34a76b9a97dcd210ba0835866a7016391ffeec1a7b1bf4d960aa61; log SHA-256 fb78bfaa16c1d064722e56da97a50982f4e1762a73b2da669b98828a019fc23d.

One initial fixture draft had an invalid expected result: a requested radial 1.05*EPS offset at large X was rounded to a represented displacement <=EPS. The draft was rejected and replaced with exact ULP-stepped positive/negative fixtures. This was not a candidate/oracle mismatch and is excluded from final counts.

No z_bend.py, public socket, product geometry, modifier behavior, release asset, pre.5 or historical TEST20/22/23/24 was changed. This evidence does not certify actual Blender FLOAT seams or product output.

Native blocker rechecked in this run: exact Blender 5.3.0 build 02f0899d78e3 executable is absent at /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender; /workspace is not mounted. Native geometry rerun, 40-case D08 matrix, product A/B and GUI layout remain NOT RUN.

Workflow preflight immediately before write:
- blender-5_3-native.yml: main/target blob 4f13b96ed6227e347e80a6e243297bb8201df65c; push ignores impl/**; PR targets only main and qa/blender-5.3-modular-meshes; workflow_dispatch not invoked.
- nightly-local-runtime.yml: main/target blob 35617e3d9c406dc9aa77cf5155efbf0183bcef6e; push is scoped to qa/nightly-stabilization-5.3 and its workflow path.
- test20-symmetry.yml: main/target blob 51f4969774fb5e0775411e9f5f6245fe1e0c1256; PR targets only impl/test17-fast-cleanup; workflow_dispatch not invoked.
- All three workflow blobs are identical between main and target. No PR exists for this research branch. Commit message uses [skip ci]; no Actions, CI, runner or paid service was used.

Next step: when the exact pinned Blender 5.3.0 build is available, run the unchanged 40-case 0.1.0 baseline and corrected full geometry pipeline first. Then feed actual FLOAT Boolean seam edges into both host index adapters and compare them against the linear oracle for 1/4/8/16 islands. Keep the streaming candidate out of product source until native A/B proves complete geometry and attribute equivalence.


## D08 island-isolation oracle addendum (30.11.2026)

Extended the independent linear-oracle suite with overlapping identical seam coordinates across 1/4/8/16 original islands. Per-island checks remain one-to-one; a pooled graph would create cross-island ambiguity. One deliberately broken island remains invalid in both forward and reverse sticky-validity accumulation.

Final host result: 4/4 tests PASS, 0 FAIL/ERROR/SKIP; 29 island-local pairs, four pooled-overlap configurations, four broken-island configurations; 140,137 candidate-vs-linear adjacency comparisons. Successful final-code runs: 9.707 s / 10.58 s and 9.313 s / 10.00 s. py_compile PASS.

Updated SHA-256: test 5f5831db1d9866cf5f5e5add6fe40516cfbac4dc516b1d3a5fd6378823450a40; manifest 4f2209fec475f206d35ce30d86e2a908ccd701662490df98d4d7e29e318135c7; evidence JSON b2da56d3d5c63b45a7396e56cb741b2f547c0180ed1ea1fabe6c861d73d45ee8; log aedd893f572964a302a94b481aa4474945153c2a91f737d19c08b0fddbc8394d.

Native Blender 5.3.0 remains unavailable; all native geometry, product A/B and GUI gates remain NOT RUN. No product source, public socket, release asset or historical test reference changed.


## D08 evidence precision note (30.11.2026)

The island test validates per-island adjacency and a host-level sticky Boolean fold only. It does not execute the unique perfect-matching certificate or the actual Geometry Nodes island accumulator. The local scratch harness stubbed only the unused has_unique_perfect_matching import; the committed repository test uses the unchanged real certificate module.

Final test source was renamed to test_04_overlapping_island_adjacency_is_not_pooled. Final-code run: 4/4 PASS, 10.012 s test suite / 10.83 s process, py_compile PASS. SHA-256: test 058e1ef2cc6fa4707cb79a33983ee08d2bdd4d010a6d16760e4a60397410988b; manifest 304a6102f1e7e9b12dfaad0cbd7f691f1715bceff5ea37a12099b35ca1462669; evidence JSON ee0f1ed9bb403d4e2651abbf1eea11a92775eb221b73f649c4349d00f5af48c7; log 54190cfa0f398c8e984dabd998d80ec2a812a024ebf98d40cbee63fec8161c66.

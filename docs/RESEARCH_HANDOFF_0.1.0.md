# Z-Bend 0.1.0 — D08 bucket-order research handoff

## Branch and immutable baseline

- Branch: `impl/research-0.1.0-d08-bucket-order`.
- Created directly from exact frozen release commit `367aacffa24b4267b82b87262c35d538a687687f`.
- Stable tag `v0.1.0` and `main` remain identical at that commit.
- Released source blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- This branch is independent of `impl/research-0.1.0-d08-r2`; that branch was not modified in this pass.
- Artifact commit: `5f47cfb560d098feb9836ea00cdfd72a8699b1eb` ([commit](https://github.com/OleksGubanov/Z-Bend/commit/5f47cfb560d098feb9836ea00cdfd72a8699b1eb)).

## Workflow and write preflight

Immediately before the artifact write, main and target workflow blobs matched:

- `.github/workflows/blender-5_3-native.yml`: `4f13b96ed6227e347e80a6e243297bb8201df65c`. Push ignores `impl/**`; pull requests target only `main` and `qa/blender-5.3-modular-meshes`; manual dispatch was not used.
- `.github/workflows/nightly-local-runtime.yml`: `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`. Push is limited to `qa/nightly-stabilization-5.3` and that workflow file path.
- `.github/workflows/test20-symmetry.yml`: `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Pull requests target only `impl/test17-fast-cleanup`; manual dispatch was not used.

Target branch had no open PR. The artifact commit used `[skip ci]`; it did not modify workflows, create a PR, invoke Actions, or touch the release. No paid service or cloud runner was used.

## Latest D08 host checkpoint

Candidate: `research/d08_seam_bucket_single.py`. It adds a direct-offset single-bucket fast path to the existing host-only midpoint seam prefilter. Zero buckets return empty; one already-sorted bucket is read without allocation/sort; two or more disjoint buckets are concatenated and sorted. Exact endpoint witnesses, numeric fallback, EPS and island partitioning remain unchanged.

Host tests on CPython 3.13.5:

- Existing bucket-order suite: 8/8 PASS.
- New fast-path suite: 9/9 PASS.
- Total: 17/17 across separate test processes; `py_compile` PASS.
- New suite includes 20,000 randomized exact-adjacency cases, 20 island/cut matrix cases for 1/4/8/16 islands, EPS/nextafter and unsafe fallback cases, plus zero/one/multiple bucket and dense same-cell checks.

Paired host benchmark:

- 8 cases: 5 sparse 1/4/8/16-island cases plus 3 dense same-midpoint cases.
- Median baseline/direct-fastpath paired speedup: 1.149348x; range 1.001754x–1.202530x; 8/8 faster.
- Median list-sort/direct-fastpath paired speedup: 1.110653x; 7/8 faster, 1/8 slower (dense 128-edge case).
- Temporary peak difference at 16 islands × 512 edges: 592 bytes; not material.
- This is CPython adjacency construction, not Blender, Geometry Nodes, FLOAT Boolean, modifier timing or product A/B.

Artifact SHA-256:

- Candidate: `078eb21e74b549164732d4dac670fa060d7db3a4145bcd6c3656737f72260817`.
- Test: `1a44b65b79fe9d2f25f3207a7482d2b6f427090508fec80235ab267d51cf9843`.
- Benchmark: `f1701f0c3e7b839c031ee5a6adf50f7befd88121b9f0203ec80704b09e8a7447`.
- Fixture manifest: `c8d4e10225fd1e1513e2007e3fb7eedd2528b519b2ef4e3301b67aa652e7f9cf`.
- Evidence JSON Git blob SHA-1: `d5585efb9d655be74c5eb1ad570399433b40a8a9`.

## Native blocker and next step

The exact `Blender 5.3.0 build 02f0899d78e3` binary remains absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No other Blender version was used.

Native FLOAT partition, actual POINT/EDGE birth correspondence, paired cleanup/seam certification on Boolean output, actual island accumulator, corrected 40-case geometry rerun, native 1/4/8/16 timing and GUI layout remain **NOT RUN**. No geometry, UV, materials, normals, attributes, topology, warnings, 46 sockets, Selective/Only Selective or R42 preservation claim is made. No universal V01–V16 certification is claimed.

Next concrete step: when the pinned Blender binary is available, verify its version/build hash; run the unchanged 40-case 0.1.0 baseline first; then feed actual FLOAT Boolean seam edges into the streaming and direct-offset candidates. Compare exact adjacency and unique-bijection validity per island, then inspect POINT/EDGE birth correspondence and paired cleanup. Keep the frozen release and `r2` branch untouched.


## Latest D08 paired seam certificate audit (30.11.2026)

Static audit of the exact frozen source found that `build_cut_boundary_agreement` (source lines 3528–3568) uses equal seam-edge counts plus bidirectional per-edge nearest-endpoint membership. It does not build an injective edge-ID correspondence. A constructed duplicate-edge fixture [A,A,B] vs [A,B,B] passes two-way membership but has no perfect matching. This is a theoretical ambiguity class, not an observed failure in Blender Boolean output; no product change is authorized from this result.

The existing research oracle `research/d08_seam_certificate.py` was tested against an independent exhaustive permutation oracle:

- New host test: 5/5 PASS, 0 FAIL/ERROR/SKIP.
- 1,440 randomized square graphs, sizes 1–6.
- `py_compile`: PASS.
- Exact research module Git blob: `1b211440ec9d515573322555d4e133f2e69d4e06`.
- Test SHA-256: `59cffd5d6120e7601b2bba2dd65856a1da8cc54a6faa982f35b81082e0ce14ce`; Git blob `f1365c305cf146db1ff77b4bbf9c72805562fce5`.
- Fixture manifest SHA-256: `7cfd7c0c89f6400c3f3dc896b48960739887522925bef4614cd354f85a62638e`.
- Evidence: `evidence/d08_seam_certificate_host.json`, SHA-256 `eba2ec5a1c814087d692dc93a8e5c780a925416f79fb227154dd43214b32578c`.

Research note: [D08_SEAM_CERTIFICATE_RESEARCH.md](D08_SEAM_CERTIFICATE_RESEARCH.md). It records the static source lines, counterexample, exact test/fixture evidence and unresolved owner choice. A unique correspondence check can reject ambiguous duplicates even when both seam multisets are geometrically equal; do not promote it to product behavior without an explicit decision.

Commits in this checkpoint:
- Test: [0761ce9](https://github.com/OleksGubanov/Z-Bend/commit/0761ce960666f94863bf32cc8fe17a03c65af9e7).
- Fixture manifest: [375ad84](https://github.com/OleksGubanov/Z-Bend/commit/375ad843191b329716a2fa87b414359ba8c14740).
- Host evidence: [c5001bf](https://github.com/OleksGubanov/Z-Bend/commit/c5001bf9d845e4d0d892d02a34a71eeb35c68b94).
- Research note: [c96ad22](https://github.com/OleksGubanov/Z-Bend/commit/c96ad2238fa172fbe8b77842575b2e01f18a93bc).

Open owner decision: for future seam acceptance, require a unique one-to-one EDGE correspondence (reject ambiguous duplicate geometry), or accept any perfect matching / equal edge multiplicities? Product remains unchanged pending native evidence and owner direction.

## Current native blocker and next step

This turn rechecked the exact pinned binary path; `/workspace` is not mounted and Blender 5.3.0 build `02f0899d78e3` is unavailable. No other Blender version was used. The corrected 40-case geometry rerun, actual FLOAT Boolean seam fixtures, POINT/EDGE birth verification, paired cleanup/seam certification, native island accumulator and 1/4/8/16 timing, and GUI layout remain NOT RUN.

Next: when the exact binary is present, verify its version/build hash, run the unchanged 40-case 0.1.0 baseline, then execute native duplicate/overlap and near-coincident seam fixtures against both the current membership predicate and the strict research oracle. Capture full geometry/data/warning evidence. Do not change product semantics, main, v0.1.0, release assets, pre.5, TEST17 or historical TEST20/22/23/24. Keep the separate `r2` branch untouched.

Digest correction: manifest SHA-256 is `7cfd7c0c89f6400c3f3dc896b48960739887522925bef4614cd354f85a62638e` (3740 bytes, no trailing newline); corrected evidence SHA-256 is `eba2ec5a1c814087d692dc93a8e5c780a925416f79fb227154dd43214b32578c` (2995 bytes). Correction commit: [2fdce94](https://github.com/OleksGubanov/Z-Bend/commit/2fdce94efddf3a825ecb1db8d29efcc712e0577f).


## D08 degree-one seam certificate candidate — 30 November 2026

Research-only host result; no product implementation or policy change.

- Exact A/B baseline: release/main/tag \`367aacffa24b4267b82b87262c35d538a687687f\`; \`z_bend.py\` SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`, 545888 bytes.
- Candidate: \`research/d08_seam_certificate_peel.py\`; SHA-256 \`205006ed2c0d555a13dd8a2a2586264922f85bce308c802f0383b5d640bab4d3\`; Git blob \`63b1f306da69696e1eae5591222b5e8ad1e9e28d\`.
- Test: \`tests/test_d08_seam_certificate_peel.py\`; SHA-256 \`0e9eb85e70b830e9a08fdf874f41ce830ef6377be5c0e98721d0ef1e62aa2bbf\`.
- Benchmark: \`research/bench_d08_seam_certificate_peel.py\`; SHA-256 \`1959e36f0bf8849d97e63e838c68e5dcc7aac0a7f982f8ba32e2db54cd3afc92\`.
- Fixture manifest: \`research/d08_seam_certificate_peel_manifest.json\`; SHA-256 \`3e9ef693e7b5b8bedaad727f07abf97ad204d1ad32065e6fd103bbe63109681b\`.
- Evidence: \`evidence/d08_seam_certificate_peel_host.json\`; SHA-256 \`ad9ed143bdebcd58816de286b77191e336608cdf314fc1368bede4c2e432ee09\`.
- Research note: \`docs/D08_SEAM_CERTIFICATE_PEEL_RESEARCH.md\`; SHA-256 \`e50c179e3231cc372ac9a030be0d0610b4b63b549ec5bfb1a8f6dd4058ca576d\`.

Host verification on CPython 3.13.5: py_compile exit 0; 6/6 tests PASS; 66,066 exhaustive square graphs (n=1..4) against independent permutation enumeration and the existing Kuhn oracle; 27,000 seeded random graphs (n=1..9) against the existing oracle; 4,096-vertex-per-side iterative sparse chain. The disconnected 1/4/8/16 island fixtures passed.

Matching-only synthetic benchmark: 12/12 graph cases produced identical booleans. Median of per-case paired median speedups 1.7795x, range 1.274x–2.949x. This excludes adjacency construction and all Blender/GN work; it is not a full modifier or ms claim.

Proof: a unique perfect matching always contains a forced degree-one edge on at least one side; repeated forced-pair removal is exact. A nonempty residual with a perfect matching and no degree-one vertices contains an alternating cycle and therefore another perfect matching. Candidate complexity is O(V+E) after adjacency construction, versus the reference Kuhn O(VE) matching stage.

Native blocker: \`/workspace\` is not mounted and the pinned Blender 5.3.0 build \`02f0899d78e3\` binary is absent at the required path. No alternative Blender was used. The corrected 40-case geometry rerun, real Boolean seam verification, FLOAT partition, POINT/EDGE birth correspondence, paired cleanup, native 1/4/8/16 island accumulator/performance, and GUI layout remain NOT RUN.

Owner decision about whether the product should require unique edge correspondence remains OPEN. This candidate preserves the current strict research oracle only; it does not choose product semantics. Next: with the exact Blender 5.3.0 binary, run the unchanged 40-case 0.1.0 baseline first, then A/B current membership vs spatial bucket + Kuhn vs spatial bucket + peel on captured real Boolean seams. Keep birth correspondence and paired cleanup behind those fixtures.

Artifact commit: [8b4a12c](https://github.com/OleksGubanov/Z-Bend/commit/8b4a12c151a7d6ba20ef7cf9e082e3787b974a8f). This handoff update is a separate documentation-only commit. Main, v0.1.0, release asset, pre.5, TEST17 and historical TEST20/22/23/24 remain untouched.


## D08 sample-guard follow-up — 2026-12-01 (host-only)

**Baseline:** exact 0.1.0 `367aacffa24b4267b82b87262c35d538a687687f`; released `z_bend.py` SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes. `main` and tag source still match the frozen baseline.

**Candidate:** `research/d08_seam_bucket_sample_guard.py` samples four left-side edges. If sampled midpoint-bucket occupancy exceeds 75% of the sampled Cartesian pair count, it chooses the exact linear adjacency builder; otherwise it chooses the existing direct-offset spatial bucket builder. Both paths retain the same `EPS=1e-6` endpoint witness. This only selects a host research construction path; it does not alter adjacency or uniqueness policy and is not product code.

**Host evidence (CPython 3.13.5, Linux x86_64):**
- 8/8 unit tests PASS in an in-memory harness; candidate/test/benchmark source strings were executed directly, while unchanged helper modules were represented by source-derived stubs copied from inspected branch files. No local checkout was available. Syntax `compile()` checks PASS.
- 20,000 randomized geometric adjacency fixtures: 0 mismatches against linear exact endpoint adjacency.
- 66,066 exhaustive square bipartite graphs (sizes 1–4) plus 27,000 seeded random graphs (sizes 1–9): 0 Kuhn/peel mismatches.
- 20 island/cut cases (1/4/8/16 islands × 1/4/8/12/24 cuts), 25 EPS/`nextafter` boundary pairs, clustered midpoint occupancy 1/4/16/32/64/128, and 32-edge duplicate ambiguity.
- 11 paired full-pipeline synthetic benchmark cases, 2 warmups and 9 rotating interleaved repetitions. Median of per-case paired speedups vs linear adjacency + Kuhn: direct bucket + Kuhn **4.439×** (9/11 faster), sample guard + Kuhn **4.016×** (9/11), sample guard + degree-one peel **4.051×** (10/11). On sparse 1/4/8/16-island fixtures the sample-guard + peel path measured 4.051×/3.987×/4.075×/4.115×. Dense single-cell 128-edge fallback remained slightly slower than linear baseline (0.972×); dense 32-edge duplicates with peel measured 1.081×. This is not Blender timing.

**Artifacts and hashes:**
- Candidate SHA-256 `8df8268989b4e411ad873468167f926fccf06ee464ea1aa1881fc762c6e0079f`; blob `340129d937e9adb5fdb6c6ea082b606794bc063b`.
- Tests SHA-256 `036073cdae38e446fe3a37dbc766484d2ff21053db62a955a03f78e9a56a769b`; blob `b1da04c5ef03605e3927b9ea3142e3279c29da9f`.
- Benchmark SHA-256 `79b2e9e1a9ec4b2754e76d887cf4c15282c9c1c7111426484497f3072870e27c`; blob `1642f95c2a167de334345940c6ff24bd5458d198`.
- Fixture manifest SHA-256 `018d0f39ca95fe8b4a1e5e55320a23466df5f4bd0cd6eb1c363f30f19f2e9aa2`; blob `4227728760acb34c0d371b038edf89a44c8e0c10`.
- Evidence JSON SHA-256 `9165044ed91dd87276256e917a81eae38df645d75c13b03ee1cf9ccdc7705e63`; blob `21ce371d31e704d7144fbbb36373d14f7d25ec27`.
- Research note SHA-256 `edd7809708a251cb610491aac42a5d78f69af0e0d01608d627343ef886ad2ea7`; blob `05bcad98727caebf9ddf900000257eb9eb2fc0f4`.

Final artifact commits: candidate `80626877ca2dfaad723a2348ffaa5a29a1a5b8d5`, tests `80b724920408750e827a929bdefe0002ac685367`, benchmark `7baed9c1e285f7a287b8ff57e24b10775592d8d7`, final manifest `87bbdf1407e99b0d3efc324474abcaff8ef56082`, final evidence `56825dfd23c5d49e8a62610aa486abdd2024ecb3`, final note `03ff1df85a935374c134e877bf1901f824c2cd39`. Current branch head before this handoff update was `03ff1df85a935374c134e877bf1901f824c2cd39`.

**Workflow/immutability preflight:** expected head checked before each repository write. `main` compares identical to the release commit; tag source blob remains `1b972f313b8d2697274e28d194aad6d59c8f344c`. The three inspected workflows are unchanged between baseline and target: native workflow push ignores `impl/**`; nightly runtime is restricted to `qa/nightly-stabilization-5.3`; TEST20 workflow is PR-only to `impl/test17-fast-cleanup`. No open PR exists for this branch. Every commit message contains `[skip ci]`; no Actions, PR, merge, release or promotion was invoked.

**Separate architecture/layout research:** `impl/research-0.1.0-d08-r2` was inspected but not modified. Its source-derived layout model reports 7/7 host properties, 5,000 random DAGs and 1,000 center layouts; adjacency-map reuse reports 6/6 tests and eight synthetic benchmarks with median 1.058×. The actual Blender GUI layout gate remains NOT RUN.

**Native blocker:** `/workspace` is not mounted and `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent. Blender 5.3.0 build `02f0899d78e3` was not run or substituted. Corrected 40-case geometry rerun, FLOAT partition, real POINT/EDGE birth correspondence, paired cleanup/seam certification on Boolean output, native 1/4/8/16 island accumulator and GUI layout remain NOT RUN. No geometry/data-preservation or full-modifier timing claim is made.

**Next:** when the pinned binary is available, verify its exact build, run the unchanged 40-case 0.1.0 baseline, then compare linear, direct-bucket and sample-guard seam adjacency plus Kuhn/peel on real Boolean output. Only then continue FLOAT partition, birth correspondence, paired cleanup and native island accumulation. Keep this branch research-only; do not merge or promote without owner authorization.

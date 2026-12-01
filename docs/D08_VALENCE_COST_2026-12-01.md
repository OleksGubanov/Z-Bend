# D08 closed-one-ring valence scaling — 2026-12-01

**Scope:** isolated CPython host research on the cost of constructing the D08 candidate conflict graph as the certified closed one-ring grows. No Blender Boolean, Geometry Nodes, BMesh or product code was run or changed.

## Frozen baseline and branch lease

- Main / tag `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; Git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Research branch: `impl/research-0.1.0-d08-batch-collapse`; pre-correction head `91de9216ffcc878bd2a728db459a12bc2e3441d0`.
- No PR targets this branch; existing PRs #1–#3 have other base branches and were left untouched.

## Fixtures and tests

The matrix covers ring sizes 4/8/16/32/64/128, candidate counts 1/4/8/12/16/24/32/64/128, and disjoint/chain/clique4 overlap patterns: **162 deterministic fixtures**. Each candidate has one positive-birth POINT, exactly two same-birth incident EDGE IDs, one incident FACE, collinearity within EPS `1e-6`, equal source-edge payloads, and exactly `r` closed POINT and EDGE IDs. These are synthetic topology/provenance models, not production meshes or native Boolean output.

- Batch-collapse 18/18 PASS; conflict-index 17/17 PASS; valence-cost 7/7 PASS.
- Total **42/42 host tests PASS**; Python compilation **7/7 PASS**.
- 250 randomized valence/overlap seeds; 100 candidate-order shuffles.
- Pairwise, bitset-only and spatial+bitset masks matched on **162/162** fixtures; zero mismatches.
- Non-finite coordinate case retained the all-candidate fail-closed fallback.

## Paired CPython graph-build benchmark

Only graph construction is timed after candidate certification; candidate certification, coloring, topology mutation and GN evaluation are excluded. Methods are interleaved with rotating order, three warmups per method, 21 repetitions for candidate counts up to 32 and 11 above. Runtime: CPython 3.13.5, Linux x86_64.

| Closed ring | First candidate count where bitset wins for all three patterns and remains ahead |
|---:|---:|
| 4 | 32 |
| 8 | 32 |
| 16 | 64 |
| 32 | 64 |
| 64 | 64 |
| 128 | 64 |

At candidate counts 1–16, pairwise wins all 18 fixtures per count. At 24 candidates, bitset wins 2/18; at 32, 9/18; at 64 and 128, 18/18.

- 64 candidates: bitset speedup 1.25×–3.27×, median 1.96×.
- 128 candidates: 2.88×–7.79×, median 3.82×.
- Spatial+bitset was slower than bitset-only on all 162 fixtures: 1.32×–2.23×, median 1.64×.

The crossover depends on ring size and overlap. The usual 1–12 workload remains pairwise-favorable in this host model. No product switch or adaptive threshold is recommended.

## Evidence and archive

The branch-side `research/d08_valence_cost_fixture_hashes.txt` is a pointer only. The exact 162-line fixture list is the archive member with SHA-256 `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`.

- Compact branch manifest SHA-256: `aeee9a4573fbb45d31d2993de28c8e7bd24220a72e43c086afe70f50ef54ff76`.
- Branch summary SHA-256: `52d0a7017087089f5ec2bf34cf9d277158f62933670e5f9fcc626a3924be07ea`.
- Full local manifest SHA-256: `75e5cf2175a1cdc88db392b611f8b57da8725ac60b5d062789ff37390b7ec195`.
- Full raw host evidence SHA-256: `c53024a6f94678608df078553c2e88b3bdc2b9632ea77933924712abdc12ff7f`.
- Attached archive SHA-256: `4c59a16c0c98830dd427bdc98a3bc7203664f6d9a99ed273f6d9c3c03cab3dd7`.

## Native blockers

The required Blender 5.3.0 build `02f0899d78e3` is absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No other Blender version was used.

NOT RUN: corrected 40-case 0.1.0 geometry rerun, native FLOAT Boolean partition, actual POINT/EDGE birth correspondence, paired cleanup/seam certification, native island accumulator, 1/4/8/16 island performance, dirty-modifier benchmarks and GUI layout. No V01–V16 certification and no 16–32 ms claim.

`D08-SEAM-UNIQUE-EDGE-POLICY` remains OPEN. No edge-matching policy was selected. R40–R43, all 46 public socket IDs, R42 input-only reserve, product geometry and release assets remain unchanged.

## Safety preflight

Workflow blobs on main and target matched: `blender-5_3-native.yml` `4f13b96ed6227e347e80a6e243297bb8201df65c`; `nightly-local-runtime.yml` `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`; `test20-symmetry.yml` `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native workflow ignores impl/** pushes and PRs target main/qa; nightly targets only qa/nightly-stabilization-5.3; TEST20 PR target is impl/test17-fast-cleanup. No PR targets this branch. No Actions/CI were triggered. Correction commit uses [skip ci].

## Next step

Measure the full host pipeline (candidate certification + graph build + deterministic coloring) to determine whether the graph-only crossover survives end-to-end overhead. Native work remains gated: when the exact Blender binary is available, verify build 02f0899d78e3 and run the unchanged 40-case 0.1.0 geometry baseline first.

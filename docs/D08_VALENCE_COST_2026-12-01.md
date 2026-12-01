# D08 closed-one-ring valence scaling — 2026-12-01

**Scope:** isolated CPython host research; no Blender Boolean, Geometry Nodes, BMesh or product code was run or changed.

- Baseline: `367aacffa24b4267b82b87262c35d538a687687f`, `v0.1.0`; released source SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- 162 synthetic fixtures: ring sizes 4/8/16/32/64/128 × candidate counts 1/4/8/12/16/24/32/64/128 × disjoint/chain/clique4. Exact 162-line fixture list is an archive member with SHA-256 `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`; branch-side file is an explicit pointer.
- Candidate contract in the host model: positive-birth POINT, exactly two same-birth incident EDGE IDs, one incident FACE, collinearity within EPS 1e-6, matching source-edge payloads, exactly r closed POINT and EDGE IDs. Synthetic topology only, not native Boolean output.
- Tests: batch-collapse 18/18, conflict-index 17/17, valence-cost 7/7; total 42/42 PASS. py_compile 7/7. 250 randomized valence/overlap seeds, 100 order shuffles, zero mismatches across pairwise/bitset/spatial graphs on 162/162 fixtures.

## Paired CPython graph-build timing

Only graph construction is timed after candidate certification; certification, coloring, mesh mutation and GN evaluation are excluded. Interleaved rotating method order, three warmups, 21 repetitions for counts <=32 and 11 above. CPython 3.13.5 / Linux x86_64.

| Ring size | Stable bitset win begins at candidate count |
|---:|---:|
| 4 | 32 |
| 8 | 32 |
| 16 | 64 |
| 32 | 64 |
| 64 | 64 |
| 128 | 64 |

Pairwise wins all fixtures at 1–16 candidates; bitset wins 2/18 at 24, 9/18 at 32, and 18/18 at 64/128. Bitset speedup: 1.25–3.27x (median 1.96x) at 64 candidates; 2.88–7.79x (median 3.82x) at 128. Spatial+bitset was slower than bitset-only on all 162 fixtures (1.32–2.23x, median 1.64x). Typical 1–12 workload remains pairwise-favorable. No product switch or adaptive threshold is recommended.

## Exact evidence

- Branch manifest SHA-256: `4b1c2405db12e83910a0d24884fea1e4fe0de1f4132a75a19c98afc8d5fb03cf`
- Branch summary SHA-256: `686c8c89b7c8ed909b7bdb9f9e316f7814ad88a3468d215de19927abb7a5dd7f`
- Full local manifest SHA-256: `75e5cf2175a1cdc88db392b611f8b57da8725ac60b5d062789ff37390b7ec195`
- Full raw host evidence SHA-256: `c53024a6f94678608df078553c2e88b3bdc2b9632ea77933924712abdc12ff7f`
- Attached archive SHA-256: `4c59a16c0c98830dd427bdc98a3bc7203664f6d9a99ed273f6d9c3c03cab3dd7`

## Blockers and safety

Required Blender 5.3.0 build `02f0899d78e3` is absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. Native 40-case geometry rerun, FLOAT Boolean, POINT/EDGE correspondence, paired cleanup/seam certification, island accumulator/performance, dirty-modifier benchmarks and GUI layout remain NOT RUN. No V01–V16 or 16–32 ms claim. `D08-SEAM-UNIQUE-EDGE-POLICY` remains OPEN. R40–R43, 46 public sockets, R42 semantics, product source, main, tag and release asset are unchanged. Workflows match main/target; no PR targets this branch. No Actions/CI, paid compute, release, merge or promotion.

Next: benchmark the full host pipeline (candidate certification + graph + coloring); when the exact Blender binary is available, verify build identity and run the unchanged 40-case 0.1.0 baseline first.

# D08 unique seam matching — degree-one peel candidate

Status: **host-only oracle PASS; Blender 5.3.0 native verification blocked**. Research-only; no product behavior change.

## Immutable baseline and branch

- Stable release, `main`, and `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; blob `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Research branch: `impl/research-0.1.0-d08-bucket-order`, directly based on the release.
- Expected branch head before this write: `9a533b843115058d50e780e9294579595522c39c`.
- No product source, release asset, tag, historical test, workflow, or public socket changed.

## Finding

The existing strict host oracle uses recursive Kuhn augmentation (`O(VE)`) and then an alternating-cycle check. A unique perfect matching has a simpler characterization: repeatedly remove a degree-one vertex from either side together with its only neighbor.

Why this is exact:

1. If a perfect matching exists, a degree-one vertex's sole incident edge is forced in every perfect matching.
2. Remove that forced left/right pair and repeat on the residual graph.
3. If a nonempty residual graph has no degree-one vertex but has a perfect matching, every left vertex has at least one unmatched edge after contracting matched pairs. The resulting finite directed graph has a directed cycle, which is an alternating cycle and therefore yields another perfect matching.
4. Thus a graph has exactly one perfect matching iff forced-pair peeling removes all pairs.

The candidate is iterative, deduplicates row IDs like the existing oracle, validates right IDs, and uses reverse adjacency plus a queue. Its bound is `O(V+E)` time and memory after adjacency construction. It returns the same boolean contract as the existing oracle: `False` means either no perfect matching or more than one.

Candidate: `research/d08_seam_certificate_peel.py`. It remains separate from the frozen `z_bend.py`.

## Host verification

Runtime: CPython 3.13.5, Linux-6.18.57-x86_64-with-glibc2.41.

- `py_compile`: PASS (exit 0).
- New unittest suite: **6/6 PASS**, no failures, errors or skips.
- Exhaustive square bipartite graphs, sizes 1–4: **66,066** compared to an independent permutation oracle and the existing Kuhn oracle.
- Seeded random graphs, sizes 1–9: **27,000** compared to the existing Kuhn oracle.
- Iterative sparse forced chain: 4,096 vertices per side.
- Disconnected graph fixtures: 1/4/8/16 islands, unique-chain and ambiguous-cycle cases.
- Geometry adapter checks retain the exact existing endpoint predicate and `EPS=1e-6`.

Command:
`python3 -m py_compile research/d08_seam_certificate_peel.py tests/test_d08_seam_certificate_peel.py research/bench_d08_seam_certificate_peel.py && python3 -m unittest -v tests.test_d08_seam_certificate_peel`

## Paired host microbenchmark

Matching-only benchmark; both functions receive the same prebuilt adjacency, so this isolates the certificate algorithm and excludes spatial candidate construction, endpoint distance checks, Blender, Geometry Nodes and mesh evaluation.

Synthetic matrix: 1/4/8/16 disconnected islands; 16 vertices per side per island; unique-chain, ambiguous-cycle and dense-ambiguous families; nine paired repetitions per case (50 loops/sample for sparse families, 20 for dense).

- 12/12 cases returned identical booleans.
- Median of the 12 per-case paired median speedups: **1.78×**.
- Range: **1.274×–2.949×**.
- Per-case timings and repetitions are in `evidence/d08_seam_certificate_peel_host.json`.

These are CPython graph-oracle measurements only. They do not imply a Blender or full-modifier speedup, and they do not establish the 16–32 ms target.

## Native blocker and next step

The pinned binary `Blender 5.3.0 build 02f0899d78e3` is absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No other Blender version was used.

Still NOT RUN: corrected 40-case geometry rerun, native FLOAT partition, actual POINT/EDGE birth correspondence, seam candidate against real Boolean output, paired cleanup, native 1/4/8/16 island accumulator and timing, GUI layout. No geometry/UV/material/normal/attribute/topology/warning/socket/Selective/R42 preservation claim is made.

Next: with the exact binary, run the unchanged 40-case 0.1.0 baseline first. Then compare current membership, existing spatial bucket adjacency + Kuhn, and spatial bucket adjacency + peel on real Boolean seams. Keep the owner decision about unique correspondence separate; this candidate does not decide product policy. Continue with birth correspondence and paired cleanup only after real native seam fixtures are captured.

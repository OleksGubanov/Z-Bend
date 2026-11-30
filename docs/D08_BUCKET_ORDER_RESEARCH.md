# D08 bucket-order candidate — isolated research

Status: host-only exact-adjacency PASS; native Blender 5.3.0 gate blocked. This branch is based directly on the frozen 0.1.0 release and contains research helpers only.

## Baseline and scope

- Release commit: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Host comparison target: unchanged research streaming midpoint index, blob `f4ae2c372f1b328956d3fa5f4fb656dddda6481e`.
- No product source, public socket, geometry, release asset or historical test was changed.

## Candidate

The streaming midpoint index currently gathers IDs from 27 neighbor buckets with `set.update`, then calls `sorted(set)`. The candidate uses `list.extend` for each bucket and one in-place `list.sort`.

The replacement is exact under the current bucket construction:

1. Each right edge is enumerated once and appended to exactly one midpoint bucket.
2. The 27 neighbor-cell offsets are unique.
3. Neighbor buckets are therefore disjoint by right-edge ID.
4. Each bucket is already ascending because IDs are appended in `enumerate(right)` order.
5. Concatenating all 27 lists cannot introduce duplicates; one in-place sort produces the same ascending ID sequence as `sorted(set)`.
6. The exact direct/reversed endpoint predicate remains the final witness. Numeric preflight, unsafe fallback, EPS and per-island isolation are unchanged.

An alternative `heapq.merge` over the 27 sorted bucket lists was also implemented and checked for exact output. A preliminary pilot was inconsistent and slower in 7/8 sparse cases; it is not selected.

## Host tests

`tests/test_d08_seam_bucket_order.py`:

- 8/8 PASS, 0 FAIL, 0 ERROR, 0 SKIP.
- 20,000 seeded randomized edge-set comparisons against the independent linear oracle.
- 20 matrix cases: 1/4/8/16 islands × 1/4/8/12/24 cuts.
- Candidate-ID uniqueness/order checks at 1/4/16/64/256 right edges.
- 25 nextafter EPS-axis boundary pairs, negative-cell boundaries, non-finite and unsafe fallback, empty/mismatched inputs, dense same-cell fixture, deterministic repeated calls.
- `py_compile` PASS.
- Runtime: CPython 3.13.5, Linux x86_64; test suite 22.857 s.

## Paired host benchmark

`research/bench_d08_seam_bucket_sort.py` compares only the selected list-sort candidate with the unchanged set+sorted streaming host baseline.

- Sparse matrix: 1/4/8/16 islands × 128/512 edges per island.
- 2 warmup pairs + 7 alternating measured pairs per case.
- Median of per-case paired speedups: **1.043140×**.
- Range: **0.985897×–1.074231×**; 7/8 cases faster, 1/8 slower (the 4-island × 128-edge case regressed).
- Dense same-midpoint-cell stress: 64 and 128 edges, 2 warmups + 3 measured pairs; 1.0176× and 1.0772× (small three-pair sample; not conclusive).
- Memory check at 16 islands × 512 edges: peak difference only 184 bytes; no material memory reduction.

This is a small CPython adjacency-construction result, not Blender, Geometry Nodes, Boolean, modifier or GUI timing. Two broader preliminary three-way benchmark attempts exceeded the 60-second execution cap and were not counted. The final exact-source rerun had one regression at 4 islands × 128 edges (0.985897×); the other seven sparse cases were faster. The final reduced protocol is recorded in the evidence JSON.

## Exact artifacts

- Candidate SHA-256: `94f563bc68d0a79425ce94d99f1f3e340b9b0cebc4c9c8020066cd1476a894aa`.
- Test SHA-256: `d8a681be12b4dc6cb50dc177779b5e207b9b1cc792836fa847eccb4dd7f7f899`.
- Benchmark SHA-256: `aba8cc6cd2fb61fab4de43e18c1a2716004cb731fc0085ec1012adea8fbfa17b`.
- Fixture manifest SHA-256: `2cb40763294f1ddf835f9f8625c6f62d12dd3d07bfb9bb9007781e4dcf015679`.
- Evidence JSON SHA-256: `85e309dd59834b1735e6c24bc4db3364cd0d05e3b00e09d91c4dbd3d03efceaf`.

## Native blocker and next step

The exact `Blender 5.3.0 build 02f0899d78e3` executable is absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No other Blender version was used.

When the pinned binary becomes available: run the unchanged 40-case 0.1.0 D08 baseline first, then feed actual FLOAT Boolean seam edges into the baseline and candidate adapters. Compare exact adjacency witnesses and unique seam validity for 1/4/8/16 islands. Only after native A/B should any GN implementation candidate be considered. Do not promote this host candidate based on Python timings.

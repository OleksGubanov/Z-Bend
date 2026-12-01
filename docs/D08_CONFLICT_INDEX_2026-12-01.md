# D08 conflict graph indexing — 2026-12-01

**Scope:** isolated CPython host research. No Geometry Nodes, Blender Boolean or product modification.

## Frozen baseline

- Main / v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f
- Released z_bend.py: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- Research branch base: 367aacffa24b4267b82b87262c35d538a687687f; pre-write head lease verified at 124d332c5319ea83c222ee82bd7bfca9f423a705 (3 ahead, 0 behind).
- New research source SHA-256: module 5166b1304cb7c2cce49b22813c26d9027036a689ad35cdf2376684dfe384b572; runner d776979d4ee0c6aa8755565ef6a052d3704b97bb2c35e05c2383a878c2d53412; tests e7195e372beb464ccf32c81a52efa17d9d38c577853ebd4dead9fcfe62d3ba74.

## Method

Compared three deterministic graph builders:

1. Pairwise reference set intersections.
2. Exact inverted persistent-ID membership bitsets for POINT, EDGE and FACE.
3. Uniform 2D point-coordinate buckets as conservative broad phase, followed by the exact bitset filter.

Any true POINT/EDGE/FACE conflict implies a shared persistent POINT ID. Since one ID has one coordinate, both candidates enter the same bucket. Buckets may add false-positive pairs, but exact ID membership decides conflicts. Unsafe, non-finite or non-numeric coordinates disable the broad phase and fall back to all candidates. First-fit coloring remains in sorted persistent-ID order.

## Tests and fixtures

- Previous D08 batch-collapse regression: **18/18 PASS**.
- New conflict-index suite: **17/17 PASS**.
- py_compile: **6/6 files PASS**.
- 300 randomized-position fixtures + 500 dense/sparse adversarial fixtures; all graph masks and batch assignments exactly matched the pairwise reference.
- 100 shuffled input orders preserved identical coloring.
- 33 benchmark fixtures: sparse, dense-overlap chain and single-bucket layouts, each at 1/4/8/12/16/24/32/48/64/96/128 candidates.
- Coincident 1/4/8/16 island fixtures remained isolated by persistent IDs. Non-finite and non-numeric fallback tests passed.

Exact per-fixture SHA-256 list: research/d08_conflict_index_fixture_hashes.txt; file SHA-256 78d8de3e51eb2bf092842c21b06abf5558ae54e389a321182feb1bed9b63ac6e.
Full manifest SHA-256: 9bbdd454a7b7c10f8a3ed0e5b355705a9172c0382e0a71e792e8c19a39549050.
Host evidence SHA-256: a2a0a3670357effcf9d5fb53e9800d62bd502e8cde536ab3e6b7cba3fddf8eb9. The branch also contains evidence/d08_conflict_index_summary.json with all 33 benchmark medians.

## CPython graph-build medians

Milliseconds, 25 warmed repetitions; graph construction only. These are not Blender or modifier timings.

| Pattern | Candidates | Pairwise | Bitset only | Spatial + bitset |
|---|---:|---:|---:|---:|
| Sparse | 12 | 0.0173 | 0.0430 | 0.0782 |
| Sparse | 24 | 0.0708 | 0.0847 | 0.1561 |
| Sparse | 48 | 0.3524 | 0.2456 | 0.4217 |
| Sparse | 64 | 0.6459 | 0.2872 | 0.4934 |
| Sparse | 128 | 3.1163 | 0.6222 | 1.0319 |
| Dense chain | 12 | 0.0176 | 0.0320 | 0.0754 |
| Dense chain | 24 | 0.0710 | 0.0684 | 0.1737 |
| Dense chain | 48 | 0.3660 | 0.1616 | 0.3635 |
| Dense chain | 64 | 0.6859 | 0.2333 | 0.4871 |
| Dense chain | 128 | 3.1584 | 0.5276 | 1.0777 |
| Single bucket | 12 | 0.0169 | 0.0274 | 0.0633 |
| Single bucket | 24 | 0.0703 | 0.0557 | 0.1207 |
| Single bucket | 48 | 0.3318 | 0.1362 | 0.2670 |
| Single bucket | 64 | 0.6449 | 0.1862 | 0.3798 |
| Single bucket | 128 | 3.2088 | 0.4408 | 0.7920 |

**Finding:** pairwise is faster at the usual 1–12 candidates. At 24, bitset-only is near parity and fixture-dependent. Bitset-only gains at 32–48+ and reaches about 4.9–7.3× at 128. Spatial + bitset is slower than bitset-only in every tested pattern. No index or adaptive threshold is recommended for product adoption from this host-only evidence.

## Native blockers

The required /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. No other Blender version was used.

NOT RUN: corrected 40-case 0.1.0 geometry rerun; native FLOAT Boolean partition; actual POINT/EDGE birth correspondence; paired cleanup/seam certification; GN island accumulator; native 1/4/8/16 island tests and performance; dirty-modifier benchmarks; GUI layout. No V01–V16 certification and no 16–32 ms claim. Host tests do not certify Blender UV, normals, materials, sharp/seam flags, arbitrary attribute transfer or triangulation.

D08-SEAM-UNIQUE-EDGE-POLICY remains OPEN; no policy or product semantics changed.

## Safety preflight

The three workflow files on main and target were re-fetched and blob SHAs matched. blender-5_3-native.yml ignores impl/** pushes; nightly-local-runtime.yml only targets qa/nightly-stabilization-5.3; test20-symmetry.yml only targets PRs to impl/test17-fast-cleanup. No PR targets this research branch; existing PRs #1–#3 were left untouched. Writes use [skip ci]; no Actions, CI, paid resources, release, merge or promotion ran.

**Next step:** when exact Blender 5.3.0 build 02f0899d78e3 is available, verify it and run the unchanged 40-case 0.1.0 geometry baseline first. For safe host-only work, next investigate valence-scaled closed-one-ring cost; do not promote the current index into product code.

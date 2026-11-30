# D08 seam bucket sample guard — host-only research

Status: **8/8 host tests PASS; 20,000 exact-adjacency stress fixtures PASS; native Blender 5.3.0 BLOCKED**. Research only. No product source or behavior changed.

## Immutable baseline

- Release/main/tag: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; blob `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Research branch: `impl/research-0.1.0-d08-bucket-order`, based directly on the release.
- The candidate composes the existing direct-offset midpoint bucket prefilter and the exact endpoint predicate. It does not touch `z_bend.py`.

## Candidate

`research/d08_seam_bucket_sample_guard.py` samples the first four left-side seam edges. If their combined midpoint-neighborhood occupancy exceeds 75% of the sampled Cartesian pair count, it selects the exact linear adjacency builder. Otherwise it selects the direct-offset spatial bucket builder. Both branches use the same endpoint predicate and `EPS=1e-6`; the sample is only a performance-path selector.

The heuristic is deliberately conservative in scope:
- A dense sample may trigger a slower but exact linear fallback.
- A sparse sample followed by a dense tail may miss the fallback and lose some performance.
- Neither case changes adjacency, matching or acceptance.
- Invalid numeric inputs retain the linear reference behavior.

## Host verification

Runtime: CPython 3.13.5, Linux-6.18.57-x86_64-glibc2.41. The candidate, test and benchmark sources were executed in an in-memory harness; unchanged helper modules were represented by source-derived stubs copied from the inspected branch files. No local repository checkout was available.

- `compile()` syntax checks on candidate, test and benchmark source strings: PASS.
- Unit tests: **8/8 PASS**, no failures, errors or skips.
- Random exact-adjacency stress: **20,000** fixtures, zero mismatches against the linear endpoint oracle.
- Island/cut matrix: **20** cases, 1/4/8/16 islands × 1/4/8/12/24 cuts.
- EPS boundary: 25 axis-pair fixtures, including `nextafter` on both sides of EPS.
- Certificate equivalence: 66,066 exhaustive square bipartite graphs (sizes 1–4) and 27,000 seeded random graphs (sizes 1–9), zero mismatches between Kuhn and degree-one peel.
- Cluster occupancy: 128-edge fixtures at 1/4/16/32/64/128 edges per midpoint cell.
- Duplicate ambiguous seam: 32 identical edges, both Kuhn and peel reject unique correspondence.

## Paired full-host-pipeline benchmark

Each call includes adjacency construction **and** the uniqueness certificate. The baseline is linear exact endpoint adjacency + Kuhn. The other paths are direct bucket + Kuhn, sample-guard + Kuhn, and sample-guard + degree-one peel. Each of 11 synthetic cases used two warmups and nine rotating interleaved paired repetitions.

| Fixture | Baseline vs sample-guard + peel |
|---|---:|
| Sparse unique, 1 island × 32 edges | 4.051× |
| Sparse unique, 4 islands × 32 edges | 3.987× |
| Sparse unique, 8 islands × 32 edges | 4.075× |
| Sparse unique, 16 islands × 32 edges | 4.115× |
| Clustered unique, 1 edge/cell | 16.426× |
| Clustered unique, 4 edges/cell | 12.032× |
| Clustered unique, 16 edges/cell | 5.854× |
| Clustered unique, 32 edges/cell | 3.378× |
| Clustered unique, 64 edges/cell | 1.833× |
| Clustered unique, 128 edges/cell | 0.972× |
| Dense duplicate ambiguous, 32 edges | 1.081× |

Median of the 11 per-case paired median speedups:
- Direct bucket + Kuhn: **4.439×** (9/11 faster).
- Sample guard + Kuhn: **4.016×** (9/11 faster).
- Sample guard + peel: **4.051×** (10/11 faster).

The sample guard avoids the direct spatial candidate's worst dense-cell overhead in the 128-edge single-cell case by falling back to the linear builder. The fallback remains slightly slower than the linear baseline in this run due to sampling overhead; it is a mitigation, not a proven universal win. The degree-one peel helps the dense duplicate-ambiguous case, but is not consistently faster on sparse unique graphs. No timing here includes Blender or Geometry Nodes.

## Exact artifact hashes

- Candidate SHA-256: `8df8268989b4e411ad873468167f926fccf06ee464ea1aa1881fc762c6e0079f`; Git blob `340129d937e9adb5fdb6c6ea082b606794bc063b`.
- Tests SHA-256: `036073cdae38e446fe3a37dbc766484d2ff21053db62a955a03f78e9a56a769b`; Git blob `b1da04c5ef03605e3927b9ea3142e3279c29da9f`.
- Benchmark SHA-256: `79b2e9e1a9ec4b2754e76d887cf4c15282c9c1c7111426484497f3072870e27c`; Git blob `1642f95c2a167de334345940c6ff24bd5458d198`.
- Fixture manifest SHA-256: `018d0f39ca95fe8b4a1e5e55320a23466df5f4bd0cd6eb1c363f30f19f2e9aa2`; Git blob `4227728760acb34c0d371b038edf89a44c8e0c10`.
- Evidence JSON SHA-256: `9165044ed91dd87276256e917a81eae38df645d75c13b03ee1cf9ccdc7705e63`; Git blob `21ce371d31e704d7144fbbb36373d14f7d25ec27`.

## Native blocker and next step

The exact `Blender 5.3.0 build 02f0899d78e3` binary is not present at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No Blender version was substituted and no native test was run.

Still NOT RUN: corrected 40-case 0.1.0 geometry rerun, FLOAT partition, real POINT/EDGE birth correspondence, paired cleanup/seam certification on actual Boolean output, native 1/4/8/16 island accumulator and timings, GUI layout. No geometry/data preservation or product performance claim is made.

Next: after the exact binary is available, verify its version/build hash, run the unchanged 40-case 0.1.0 baseline, then feed real Boolean seam edges through linear, direct bucket and sample-guard adjacency with Kuhn/peel. Only after that native evidence should FLOAT partition, birth correspondence and paired cleanup be prototyped.

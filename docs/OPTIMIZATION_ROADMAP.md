# Z-Bend performance work — immutable 0.1.0 baseline

Historical baseline: 29.11.2026 — author accepted TEST 16/G3-68 after manual checks of the production window at 6/7/8 segments and complex Planar supports. Release pre.5 as immutable geometry reference. Typical workload 1–12 cuts, occasionally 24. No universal guarantee on invalid input; do not expand malformed input policy.

## Current baseline (30.11.2026)
Owner accepted TEST24 and authorized stable 0.1.0. Version-only promotion; freeze its exact source and release asset. All new experiments must A/B against 0.1.0 for Result, all previews, stacked Selective and R42 straight/freeze/snap, keeping previous equivalence references for unchanged cases. Do not alter main, release assets or tags without explicit owner approval. [Release validation](RELEASE_0.1.0.md).

## Invariants and gates
Keep exact cut plan, native FLOAT triangle, original island isolation, EPS=1e-6, POINT/EDGE birth evidence, both-side seam certificate, final weld only within original island, UV/attribute/seam/sharp protections, mapping, support and triangulation behavior. No legacy fallback or performance-based switch to TEST 15. Changes must be separate experiment branches; compare against exact 0.1.0 (and pre.5 for unchanged historical cases) in native Blender 5.3.0 before manual tests. A/B must compare coordinates within EPS, topology, per-corner UV/normals, material/smooth, sharp/seam, arbitrary named user attributes, original points/edges, final (not just sliced) triangles in Beauty, Symmetric, Symmetric Alternate, disconnected islands, and all public modes including supports. Keep 57/57 generator, 115 editing, 38 architecture, 32 A/B, 24 protections, paired seam, isolation/cutters and host gates. Benchmark plan counts 1/4/8/12/24 with six warmed interleaved repetitions, multiple complexity levels and island counts; separate timing from build and mesh extraction.

## Work order
1. Fast necessary condition: a POINT born on this step with exactly two incident EDGE IDs equal to it. Scalar Switch bypasses entire half cleanup if none (still validate new boundary and final weld). Lazy gate only certificates impossible to reach; never remove a certificate on candidate path. Ensure private diagnostics remain meaningful.
2. Store each completed left part as an identity instance, accumulate references, realize once immediately before per-island end weld. Compare index-sensitive triangulation and data transfer; reject/modify if results differ.
3. Batch independent candidate collapses: disjoint affected faces and closed one-rings, deterministic selection and exact point/edge/face/corner ID mapping. One transfer and certificate per batch. No global weld or unproved concurrency. Compare exact output to pre.5; if unsafe leave separate collapse as existing rule.
4. Investigate Split to Instances by original Mesh Island + For Each Geometry Element (Instance domain verified in 5.3). Preserve isolation and sticky validity; prove actual speed before adoption.
5. Reduce spatial searches only with reused exact correspondence witnesses (do not trust Boolean interpolated IDs). Earlier extra birth-witness write had no clear benefit; whole pair shared cleanup often slower than separate halves, so not first priorities.

Scoped pre-study temporary prototypes with native pure D08 evaluation, original and support-dissolved public window, 1/4/8/12/24 cuts. Early exit and instance accumulator matched reference canonical geometry, tested UVs/normals and edge flags in ten scenarios; no full root certification yet. Approximate sample times on same support-dissolved window (ms): 8 cuts TEST 15=74.5, TEST 16=102.6, A+B=92.5; 12 cuts 102.4/150.1/135.5. Improvement still insufficient; batch is promising. Actual production model not available as mesh. 

## TEST 17 / G3-69 — first optimization candidate

Separate branch `impl/test17-fast-cleanup`, based on immutable pre.5. Implements work order 1 and 2 together. The quick decision tests only current/unknown birth points in each unwelded half; unknown birth always goes through the exact classifier. Known non-candidates retain diagnostic class and birth, not just mesh shape. Full candidate checks and seam fallback remain unchanged. Boolean Switches avoid certificate evaluation when no candidate/continuation exists; empty equal seams do not run spatial searches. The completed left pieces accumulate as identity instances; realize only immediately before the existing end weld. No public sockets or settings changed.

Added native public A/B harness `tests/blender_53_pre5_equivalence.py` (120 cases across eight authored inputs, including partial/full planar dissolution, custom bounds, 1/6/7/8/12/24 segments, supports and all three triangulation methods). Canonical records compare multiplicity, coordinates/UV/normals/user FLOAT attributes to 7 decimal places, oriented faces, edge flags, material, smooth, schema and warnings. Added D08-only timing harness `tests/blender_53_optimization_benchmark.py` (two meshes, 1/4/8/12/24 actual plan rows, warm interleaved repetitions with exact source hashes).

No promotion until regression gate and manual evaluation. Continue with independent candidate batches after this test is reviewed.

TEST 17 completed native regression/equivalence gate: 120/120 public A/B, 57/57 original generator partitioned, and all focused guards. Median D08 window time reduction 9.5–12.5%; partial dissolve maximal 19.6% at 24 cuts, neutral at four. [Results](TEST17_FAST_CLEANUP.md). Ready for manual evaluation; main remains pre.5.

## TEST23 / working freeze boundary (30.11.2026)
Author accepts TEST22 as working and requests final Preview/Selective correction before freezing for production. TEST23/G3-75 is output-only, no new performance claims. Maintain exact freeze candidate until owner approval; after freeze use isolated research branches, start with local D08 profiling and full A/B, no Actions or paid resources. [Current gate and next steps](TEST23_SELECTIVE_PREVIEW.md).

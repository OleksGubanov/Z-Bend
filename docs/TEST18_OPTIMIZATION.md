# TEST 18 / G3-70 — combined optimization experiment

The author asked to review subsequent optimization directions together. The released pre.5 is immutable. This candidate is not a stable release.

## Implementation

* C: batch all currently safe degree-two points only if the closed one-rings and affected faces of **every potential class-2 point** are mutually disjoint and no pair of destinations shares an edge. Integer-address cloud rows prove vertex ID uniqueness (bounded by the exact float32 index representation). Keep the chosen lower-index endpoint, original four-domain maps and exact transfer/certificate. For interacting points use serial order; if an attempted batch fails use the existing serial helper. No different cutter or global welding.
* D: one-time original point island partition to instances (canonical branch); check instance count, each selected island label and nonempty mesh. If the indexed retrieval isn't certified, use the original per-island extraction. Accumulate finished sliced, bent, final and cutter geometries by identity instances, realize only at the output boundary. No cross-island merge; preserve sticky validity. This is not a claim of parallel For Each evaluation.
* E: initialize pre-stage zero-origin points to class 0 and evaluate full existing classifier only over the nonzero origin selection. All unknowns get the same full proof as before. No change to the birth classifier's edge/point semantics or numerical tolerance.

All three are compile-time internal experiment switches; no new public settings. No change to the cutter, guide, mapping, weld EPS, support or triangulation decisions. These changes are conservative, not a general proof for arbitrary invalid input.

## Native gate

Exact official Blender 5.3.0 build 02f0899d78e3. The first smoke fixture for shared-face/adjacent conflicts was replaced with an actual planar two-face strip on X=0 and the serial fixture expectation is now checked first. No generator change was needed for this fixture correction.

[Native run 2](https://github.com/OleksGubanov/Z-Bend/actions/runs/46314556210) (generator source SHA256 `540d2c263458748ec82ae1b24e72bb951d9b6d8cfff173f957d2a855c5b3279b`).

| Native/host suite | Passed |
|---|---:|
| independent batch and serial conflicts | 6/6 |
| original island isolation | 8/8 |
| cleanup protection | 24/24 |
| local raw/clean A/B | 32/32 |
| paired seam certificate | 5/5 |
| actual cutter geometry | 10/10 |
| architecture | 38/38 |
| edit and roundtrip | 115/115 |
| distinct generator cases | 57/57 |
| host | 23/23 |

All above jobs exited successfully. [Log-derived case index](diagnostics/results/test-18/native-log-index.json). Full 132/132 pre.5 root equivalence and all 32 timing signatures matched; actual timings generally slower than TEST 17, so no manual draft. See TEST 19 for isolated ablations.

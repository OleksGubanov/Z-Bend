# D08 — binary32 birth-witness arithmetic audit

Status: isolated host-only diagnostic; no product changes and no Blender claims.

## Frozen reference

- Main/tag commit: `367aacffa24b4267b82b87262c35d538a687687f`
- `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Size: 545888 bytes
- Tag: `v0.1.0`

## Question

The frozen D08 edge classifier projects an output endpoint onto one selected predecessor segment, reconstructs the closest point as `q = a + span * t`, then measures `distance(output, q)`. The isolated candidate computes the algebraically equivalent local residual `(output - a) - span * t` and measures its length. Both keep the same selected predecessor, clamp, actual cut-plane test and EPS `1e-6`.

The host model does not implement `GeometryNodeSampleNearest` selection or tie behavior. It supplies the same explicit predecessor index to both arithmetic variants.

## Host evidence

Runtime: CPython 3.13.5, Linux x86_64. One deterministic run took 31.221816 s.

- 14/14 unit tests PASS; 0 FAIL/ERROR/SKIP.
- `py_compile`: 3/3 PASS (candidate, tests, runner).
- 120000 edge fixtures across scales 1e-3 through 1e8.
- 120000 point-distance fixtures across the same scales.
- EPS boundary and next-binary32-value checks included.

| Edge classifier model | Mismatches vs exact64 oracle | False positive birth inheritance | False negative inheritance |
|---|---:|---:|---:|
| Reconstructed closest point (current-graph arithmetic hypothesis) | 7377 | 7114 | 263 |
| Local residual candidate | 440 | 238 | 202 |

The local-residual arithmetic reduced total model mismatches by 94.0% and false-positive inherited classifications by 96.7% in this fixture set. It still has 238 false-positive and 202 false-negative classifications; therefore it is **not safe to promote**. At extreme coordinate magnitudes it can lose sub-ULP residuals and falsely accept an unrelated segment.

Point-distance model: 2/120000 false positives and 0 false negatives against exact64 on binary32-represented coordinates. These are model observations, not Blender behavior.

## Interpretation and limits

This experiment is useful because it exposes how arithmetic ordering can affect the POINT/EDGE birth witness, which in turn gates cleanup eligibility. It does not establish that Blender 5.3 evaluates the node graph with this exact binary32 sequence. The exact behavior of Geometry Nodes vector/math nodes and Sample Nearest must be captured natively.

The candidate can change birth labels and therefore cleanup topology. No `z_bend.py`, geometry, topology, UV, materials, normals, user attributes, warnings, public sockets or historical fixtures were modified. No performance benchmark was run.

## Native blocker

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not started; no alternate version was used.

## Next step

When the exact binary is available:

1. Run the unchanged 40-case 0.1.0 baseline first.
2. Capture actual D08 Boolean output endpoints, selected predecessor indices, span, dot, parameter, closest-point/residual and birth IDs from the native graph.
3. Compare the frozen arithmetic and local-residual candidate on those same captured inputs.
4. Reject any candidate that changes source geometry, cleanup eligibility unexpectedly, final topology, UV, normals, materials, arbitrary attributes, warnings, Selective/Only Selective or the 46 public socket identifiers.
5. Only after native equivalence, measure the whole dirty modifier; do not infer 16–32 ms from this host audit.

Artifacts and exact hashes are recorded in the research handoff. Keep this branch isolated; no merge, release or promotion.

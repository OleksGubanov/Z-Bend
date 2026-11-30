# TEST21 / G3-73 — runtime scheduling experiment (not a release)

30.11.2026. Author's target: approximately 16–32 ms for typical interactive evaluation (1–12 cuts, occasionally 24), unchanged geometry. TEST20 exact manual prerelease remains available while author tests. Do not overwrite the asset or promote main/pre.5. No Actions; local Blender 5.3.0 build 02f0899d78e3, fixed two-thread timing, warmed alternating dirty evaluations.

## Changes under independent compile-time flags

- Shared POINT field capture of actual predecessor birth ID and station before named writes. No change to exact nearest correspondence, EPS, or original edge policy.
- D08 X partition witness: per-face signed min/max of actual corner positions, combined with source-face provenance in one statistic. Equivalent to old two signed corner counts, same strict EPS comparisons; Planar and diagnostic primitive keep prior path.
- D09 capture represented deformation positions once for both validation and Set Position.
- Runtime-only no-candidate path does not write two transient diagnostic class attributes. The full classifier, including unknown birth, remains authoritative. Standalone diagnostic stages preserve reporting.
- D13 scalar Switches for stage failures only when current output requires them. All warning semantics, recovery paths, and validity gates maintained.
- Root scalar Switches for result-only positioning and all-False selection. Avoid eagerly requesting deformation certificate when another mode needs no deformation.

## Evidence

First-pass source SHA256 5fc0d7f16afd26f52e4c89027dbcf2e84b03557a7df04b25b6cbc7096e094bc5:
[14/14 exact paired cases](evidence/test21/first-pass.json). Root-lazy source SHA256 4a4f04b06a4b4dd371b210a8db24797c493b156f838c82411303f815ec75d3a8:
[14/14 exact paired cases](evidence/test21/root-lazy.json), [19 support errors and persistent warning/recovery cases](evidence/test21/support-errors.json).
Canonical records include topology, coordinates at seven decimal places, corner UVs/normals, four user attribute domains, seam/sharp/material/smooth and warnings. Host 35/35 on first pass. Result timing reduction is mixed, not publication quality: root-lazy window Symmetric/8 188.2 -> 155.5 ms, Beauty/8 172.4 -> 158.3 ms, Alternate/12 230.2 -> 252.9 ms. Three warm measured reps per candidate/setting; noisy exploratory measurements, not release timing certification.

[Root profile](evidence/test21/root-profile.json) and [direct stage diagnostic](evidence/test21/root-direct.json): in one object, changing only Angle, Prepared Mesh 131.31 ms vs 126.91 ms with warning consumers removed, vs 0.668 ms with direct D03 output link (diagnostic only). Removing warnings was not the solution and will not be shipped. Direct output lacks full preview behavior/validation and is not a replacement. Investigate independent fixed-mode route, explicit scalar check sockets and any eager Bundle dependency. Real Result target still not reached.

## Next gates
Isolate cheap previews without changing selected output or warnings; test each optimization group on/off, native all-fixture gate against exact TEST20 and accepted pre.5, warnings including injected failures, cleanup ON/OFF, supports, 1/6/8/12/24, multiple islands, A/B per-mode. For real Result, measure actual physical Boolean pair, provenance field, each half's cleanup and final join separately. Never skip real candidate proof, original island, UV/seam/attribute guarantees or final weld; do not replace accepted cutter with unproven alternative. Consider local field selection and proven reusable correspondence as independent experiments. Work from evidence, not universal millisecond promises.

## Isolated preview checkpoint
Commit `1e83ff6872b8bae158e2b0bc68373f6ff760337b`, script SHA256 `376683718997c227c7e2004bb621d5de8307911d227579384b219290af9ba277`. Root invokes the same D13 implementation with constant mode and only the corresponding geometry/validity inputs connected. Result, warning group, orientation, coordinate transform, anchor and fallback rules preserved. [14/14 paired cases](evidence/test21/isolated.json): Prepared Mesh median 150.5 -> 15.6 ms (9.6x; target reached only for this preview). Bent Guide 129.8 -> 119.8; Flat Guide 129.5 -> 133.9; Slicing Cutters 145.7 -> 142.0; Result Symmetric/8 161.4 -> 147.3. Result speed target not reached. Host 35/35. Full new native gate and manual test authorization remain open. This checkpoint is not a release. Continue profiling upstream guide, mapping, cutting and warnings using direct temporary stage outputs only as diagnostics.

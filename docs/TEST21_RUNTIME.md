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

## Second fixture and full-graph bottleneck
[Support-dissolved window](evidence/test21/isolated-support-dissolve.json): 14/14 paired cases, Prepared Mesh median 170.6 -> 16.8 ms; supports and cleanup OFF/ON remain equivalent. [Direct output profiling](evidence/test21/stage-profile.json): ordinary one-object Result 138.4 ms, D03 direct 0.69, D04 bent 3.27, D06 after-margins bent 7.53, finalized Flat Guide 10.13, sliced mesh 116.1, deformed 113.9, direct triangulated mesh 140.6 ms. These are cumulative dirty eval timings of temporarily connected stage outputs (not exclusive per-node timings and not a shippable geometry route). The accepted slicing algorithm is still the main real Result budget. Cheap guide output can be made responsive by removing unused dependencies. Do not reduce certificate semantics; isolate scalar validity by stage rather than force an entire bundle. The exact TEST20 report hashes all verified: 761 native cases and 36 timed A/B cases, all matching, 35 host; GUI not run.

## Separate route experiment
Source commit `358464afca4a9ba7c569893fbfc1522a8dae35ea`, SHA256 `298cb3ed1353a89ce40da739a7e36086d5934be2f238d8781dd7ab6dffe19e9e`. Adds independent Flat/sliced validity outputs, keeping the full result-check Bundle and warning precedence; isolates final position for Result and Bent Guide. [6/6 focused native A/B](evidence/test21/route-probe.json): Prepared Mesh 121.1 -> 11.1 ms, Flat Guide 123.1 -> 18.8, Bent Guide 155.4 -> 154.8, Symmetric Result 198.6 -> 190.9, Sliced Mesh 161.3 -> 130.5. Prepared and Flat meet target in this narrow benchmark. No result-speed guarantee. Separate trial, pending full native equality, injected warnings, GUI and author QA. No promotion or release. Further work: reduce D08 cut-born correspondence and local seam/collapse costs with exact witness reuse; keep accepted Boolean pair and all geometric guarantees. Isolate Bent Guide's unexpectedly eager validity separately.

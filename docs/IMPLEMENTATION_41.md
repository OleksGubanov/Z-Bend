# G3-41 — integrate the actual internal root, not another standalone prototype

28.11.2026. Author requested focus on script and no excessive tests. Keep mandatory existing gate, extend only the existing root fixture for genuinely new connections.

## One requested mapping path
The root now selects the actual paired knot/station table by requested mode, not by success of a candidate:
- No active Snap, Manual OFF: existing automatic.
- No active Snap, Manual ON: automatic preliminary placement/clamp followed by actual fixed-q Manual solver.
- Active Snap + Fit: existing Fit joint candidate.
- Active Snap + Original/Custom: existing extended fixed/exact-request candidate.
No validity-driven fallback. Unsupported or failed scope stays invalid. The general continuous D06 solve and R28 correction are not solved by the dispatch. The same selected table, not three duplicate full deformation paths, feeds common section, support, slicer, deformation, triangulation and Finish.

## Canonical Flat Guide
D05 decision 85 A explicitly deduplicates neighboring *ordered guide* future cuts and prioritizes mandatory/endpoint over base over support rows. R05 specifies a single finalized guide source; R26 runs per island over unique required cut coordinates. Accordingly the root now finalizes/deduplicates complete rows before restricting them to each original island. The G3-40 near-boundary witness explains why old per-island union must not become authoritative: if its support clusters with the higher-priority base row at the island endpoint, the canonical row stays at the endpoint and there is no cut there. This follows the approved priority and single-guide contract; no new product priority, no separate base grid, no change to existing R26.

The root feeds the canonical full wire directly to D13 Flat Guide and the identical full row table directly to the strict filter used within every original island repeat. Planar mode does not insert post-deform planes into the source guide. Prior independent stage tests remain as regression fixtures for their original scope. Bounds display still unimplemented; no stand-in. Actual public Group Output remains bypass-only and disabled until mandatory acceptance, no release/merge.

## Verification
Host 18/18, Python syntax PASS. Existing root fixture compares default actual Flat Guide to sliced X stations, checks nonneutral Manual against independent fixed mapping oracle and sliced positions, and refuses invalid Manual without fallback. Existing all-False and layer-preservation checks remain. No extra test category; same mandatory checkpoint suite. Blender 5.3.0 build 02f0899d78e3: 56/57 generator categories, actual unified root fixture 8/8 PASS. Previous native G3-40 evidence archived.


## Confirmed evidence
[CI run 46118508743](https://github.com/OleksGubanov/Z-Bend/actions/runs/46118508743), artifact 15251954134; ZIP SHA256 12fbc9051e2356c030285c650658363a33347ec96040fa48a09343f4fa4f0d43. Verified exact source and fixture digests. [Generator report](diagnostics/results/generator_5_3_0_c57f275.json), [generator gate](diagnostics/results/generator_gate_c57f275.json), [native gate](diagnostics/results/native_gate_c57f275.json). Actual root: 22 vertices, 10 faces, position error 2.1057190500297125e-7, exact bypass, canonical Flat Guide and Manual dispatch; invalid Manual blocked. G08 remains sole generator failure.

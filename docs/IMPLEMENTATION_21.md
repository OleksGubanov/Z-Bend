# G3-21 — D11 native triangle emitter + source lineage

Internal candidate; not a product build or QA handoff. Target remains Blender 5.3.x.
G3-20 native evidence is preserved. No UV packing functionality.

## Implemented

- The D08/D10 per-original-island pipeline captures canonical prepared position on CORNER immediately after D08 and before D09. D09 moves the mesh; native D10 FLOAT cut must propagate the reference along actual final-space edges. D12 already removes reserved attributes only from the selected result.
- The D11 candidate consumes the D10 output. OFF passes the original mesh unchanged. Beauty uses native Triangulate (quad/n-gon Beauty), fewer than four corners unaffected.
- Reusable native emitter accepts an explicitly certified, complete FACE plan: 0 existing triangle; 1 diagonal 0–2 for quad; 2 diagonal 1–3 for quad; 3 authorized Beauty for polygon with >=4 corners. Native FIXED and FIXED_ALTERNATE emit the designated diagonals. Illegal/missing class or uncertified plan blocks the active result. Certification is the responsibility of the future geometric planner; class validation alone does not prove diagonal geometric validity.
- The root Fit and Exterior candidates connect the D10 outputs to D11. Root **Result remains bypass-only**, modifier remains disabled. No active Symmetric/Alternate path is claimed: plan certification is false there.

## Evidence to acquire

Actual Blender 5.3.x root build; 12 direct native emitter trials (OFF, mixed polygons, explicit diagonals, invalid plans, independent area/winding/edge and UV/material/corner checks); 5 integrated D08/D09/D10/D11 lineage trials, including native post-support cuts and separate near-coincident islands. The independent affine UV witness is only used by the fixture, never by the production graph. The 2e-5 fixture error bound is not a selected product symmetry tolerance.

## Still open

D11 matching must use source reflection and final-space reflection independently, unique reciprocal cyclic reversal, valid common diagonals, central face invariance and true unmatched/ambiguous Beauty only. Alternate needs real component adjacency parity and conflict diagnostics. Arbitrary valid n-gon plan emission remains open. Do not use the native emitter as a substitute planner. P02 general cut acceptance and remaining P01/P04/P06 and V01–V16 gates remain open as in G3-20.

## Target evidence — confirmed

CI [46060113821](https://github.com/OleksGubanov/Z-Bend/actions/runs/46060113821), tested commit 13557217fb1eda0c5f7377a006f9b387d2dd8091, Blender 5.3.0 build 02f0899d78e3.
Source SHA-256 e3409e1343063165abfcba55bdf5e4bb71ff4109b78eccfcda81dd3135fbf426; fixture SHA-256 cc75026f0c4694324025a6f62f009f2206a957980f8d68d68bb63d501cea5007.
Artifact 15228118597 ZIP SHA-256 1ae69401169708511a8c865b8ea0748b2b6effab91e826627afd88d4b64c949d (verified against GitHub digest).

- 34/35 generator categories PASS, 18/18 host tests PASS. Known G08_axis_repeat scale=100 failures unchanged (two repeats). No new category regression.
- 12/12 emitter trials PASS: three actual mixed-polygon triangulations, two exact OFF cases, seven expected invalid guards. 18 input and output vertices; five faces into ten triangles; native material, UV, per-corner source-reference, original edges, signed area/winding and explicit expected diagonals verified.
- 5/5 integrated lineage trials PASS: positive Planar, negative Uniform, Follow Profile, two original islands at near-coincident positions, supports off. Max tested source-reference error 1.1920928955078125e-7 BU. Not an adopted matching tolerance.
- [Generator report](diagnostics/results/generator_5_3_0_1355721.json), [gate](diagnostics/results/generator_gate_1355721.json), [native probe gate](diagnostics/results/native_gate_1355721.json), [emitter trials](diagnostics/results/triangle_emit_trials_1355721.json), [lineage trials](diagnostics/results/triangle_lineage_trials_1355721.json).
- Manual QA remains false (not V01–V16 acceptance). Symmetric/Alternate real pairing still not certified.

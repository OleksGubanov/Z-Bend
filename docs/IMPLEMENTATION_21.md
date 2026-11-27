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

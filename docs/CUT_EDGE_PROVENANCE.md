# TEST 15 / G3-67 — positive same-cut edge provenance

29.11.2026. The author approved simplifying TEST 14's candidate identification: a newly created point joined to exactly two edges created by the same cut, with no other incident edge. Retain pre.4 and the separate TEST 14 draft. This is an experiment, not a promotion.

## Native point and edge birth
D08 source-X and D10 Planar support stages retain the existing triangles, Boolean, fixed cut plan, island scope and EPS=1e-6. Each stage resets all incoming point and edge origins to 0. A positive value is the one-based actual cut operation ID within that island/stage; -1 is unproven. D08 and D10 use separate point-birth names, and D10 resets the shared EDGE attribute because the deformed bend is its input geometry. Existing input vertices are always protected.

After each Boolean, point birth is reconstructed as in TEST 14 from the actual previous mesh. The new EDGE attribute `Z_Bend_EdgeBirth` is reconstructed from actual output edges:
1. Sample nearest EDGE in the previous actual mesh using the output edge midpoint. Native Blender 5.3 verified that nearest EDGE finds the nearest segment, not just its center.
2. Read predecessor endpoints and ID; verify both output endpoints are on that same finite predecessor segment within EPS. A full or split old edge inherits the predecessor ID, **even if it lies on the current cutter plane**.
3. If both endpoints are on the actual cutter plane and the midpoint is away from the nearest prior edge, stamp this operation's positive ID. If lineage is ambiguous (e.g. midpoint coincides with an unrelated old edge without a containing predecessor), assign -1 and keep the point. Native Boolean integer interpolation is not relied upon to assign birth.
4. After the final local island weld / physical support cut, the candidate is defined positively: `point_birth > 0 && incident_edge_count == 2 && edge_birth_0 == edge_birth_1 == point_birth`. Require actual cut plane/stamp consistency and preserve input point positions. This replaces TEST 14's broad proximity-to-source-EDGE classification. Recheck degree and IDs after each successful collapse. Legacy diagnostic class 0 means original, 1 positive noncandidate, 2 positive same-cut candidate, 3 uncertain.

Geometric/attribute safety remains separate from candidate provenance: collinear interior point (EPS), planar incident faces/valid incidence, no seam or sharp, all FLOAT2/CORNER UV layers linearly interpolated, same native directed Connected Merge plus Transfer Attributes and domain correspondence certificate. Keep all temporary names reserved; strip them from public selected outputs. No Python edit/mesh callback.

`Topology > Cleanup Cut Vertices` ON (experiment), OFF preserves pre.4. No new public socket or change in ID, cutter, triangulation or supports. `Preview > Sliced Mesh` shows flat cleaned geometry. `Slicing Cutters` unchanged. The two-stage marking tracks provenance even if previous cutters have real split edges. No guarantee for ambiguous coincident geometry or all nonplanar cases; avoid false deletion over maximal removal.

## Evidence
Blender 5.3.0 commit 02f0899d78e3, source sha256 c95a419c392679af1bcfe48f9287cdafb81c351ae017f04bb2873848706b9f69.
[A/B report](diagnostics/results/test-15/cleanup-ab.json): all 32 authored window fixture scenarios match TEST 14's OFF and ON metric dictionaries exactly. OFF 192 extra vertices, ON 0. No new coordinates, missed expected intersections or face count changes. Compared to pre.4, same OFF result identical to TEST 14.
The exact artist mesh is not available; these are native public fixture and synthetic provenance tests. Full stable V01–V16 acceptance remains open. Additional edge birth reconstruction may increase evaluation time; tighter candidate selection is simpler, not automatically faster.

* [24 native protection, lineage and integration checks](diagnostics/results/test-15/cleanup-contract.json) passed; includes each mismatched point/edge ID combination, old cut edge split by next cut, source edge coincident with plane, actual Auto/Custom and Result/Sliced Mesh, 3 triangulation methods, Follow Profile/Planar supports and Apply. All A/B root counts also match TEST 14: Auto 231→223, Custom 255→243; Follow Profile 295→281, Planar 294→281. All tested face/attribute invariants passed.
* [10 cutter cases](diagnostics/results/test-15/slicing-cutters.json), [8 island isolation cases](diagnostics/results/test-15/island-isolation.json), 23 host Python unit tests passed.
* [38 architecture cases](diagnostics/results/test-15/architecture.json) passed (architectural wall/opening/thick wall, window frame, awning, cornice, axes, settings, support and triangulation). Recalculation timings are recorded, not controlled benchmarks.

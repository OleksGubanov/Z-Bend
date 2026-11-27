# G3-07 — ordered axis-cut Repeat candidate

27.11.2026. No new product decision. G3-06 scoped native 15/15 verified in [run 45911449977](https://github.com/OleksGubanov/Z-Bend/actions/runs/45911449977). Advance independent D08 stage while Manual/Snap coupled solver remains open.

- Added isolated single-original-island X Repeat group. It samples X by iteration from an immutable, ordered, upstream-validated D07 plan mesh. Zero cuts is identity for valid input; rejected plan returns empty geometry and executes zero iterations. Each iteration feeds the previous result to the existing Mesh Circle(3) -> FLOAT Difference + Intersect -> remove proven cutter FACE -> Join -> R26 plane-local Merge (1e-6). No thresholds/solver/public parameter changes.
- Scope contract: caller provides one original island, finite validated ordered interior cut positions and authorized plan budget. No independent sampling grid, sorting, implied arbitrary-plane support, island partitioning or full D07 validation. Root retains disabled Result and does not route this stage.
- Added mandatory G08_axis_repeat fixture: nine fixture variants (empty/two/three cuts at .001/1/100 BU), assert accumulated topology, area, crossings, weld count, FACE parent, material, CORNER UV; nine invalid-plan scope checks. Retain all 15 prior categories. Host syntax and 18/18 host tests passed; native 5.3 CI pending.
- Local version inspection found 4.3.2; no native checks run locally. Target 5.3.0 CI exclusively. Multi-island, arbitrary planes, full partition, repeated/ambiguous nonmanifold lineage and D07 integration still pending; older rotated-cutter probe failures remain genuine diagnostics, not waived.
- No merge, release or manual QA. Open D06 Manual/Snap and D07–D13.

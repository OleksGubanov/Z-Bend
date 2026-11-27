# G3-07 — ordered axis-cut Repeat candidate

27.11.2026. No new product decision. G3-06 scoped native 15/15 verified in [run 45911449977](https://github.com/OleksGubanov/Z-Bend/actions/runs/45911449977). Advance independent D08 stage while Manual/Snap coupled solver remains open.

- Added isolated single-original-island X Repeat group. It samples X by iteration from an immutable, ordered, upstream-validated D07 plan mesh. Zero cuts is identity for valid input; rejected plan returns empty geometry and executes zero iterations. Each iteration feeds the previous result to the existing Mesh Circle(3) -> FLOAT Difference + Intersect -> remove proven cutter FACE -> Join -> R26 plane-local Merge (1e-6). No thresholds/solver/public parameter changes.
- Scope contract: caller provides one original island, finite validated ordered interior cut positions and authorized plan budget. No independent sampling grid, sorting, implied arbitrary-plane support, island partitioning or full D07 validation. Root retains disabled Result and does not route this stage.
- Added mandatory G08_axis_repeat fixture: nine fixture variants (empty/two/three cuts at .001/1/100 BU), assert accumulated topology, area, crossings, weld count, FACE parent, material, CORNER UV; nine invalid-plan scope checks. Retain all 15 prior categories. Host syntax and 18/18 host tests passed; native 5.3 CI pending.
- Local version inspection found 4.3.2; no native checks run locally. Target 5.3.0 CI exclusively. Multi-island, arbitrary planes, full partition, repeated/ambiguous nonmanifold lineage and D07 integration still pending; older rotated-cutter probe failures remain genuine diagnostics, not waived.
- No merge, release or manual QA. Open D06 Manual/Snap and D07–D13.

First actual CI [45972597299](https://github.com/OleksGubanov/Z-Bend/actions/runs/45972597299), dbbd7d7: 15/16 categories PASS; new fixture failed on direct material pointer equality (evaluated mesh material ID vs original). No geometry failure was established before that assertion. Test now checks the actual per-face material by unique datablock name (as existing P02 verify_data does), rather than requiring original ID pointer/index equality. Native rerun pending. No algorithm, tolerance, or UV/material repair.

Second actual CI [45972829493](https://github.com/OleksGubanov/Z-Bend/actions/runs/45972829493), a01c180: material check no longer failed before the large-scale multi-cut fixture; G08_axis_repeat FAIL at scale100 with x=-50,+50 (3 faces, 10 vertices instead of 8). This is a real new topology blocker, not a test-tolerance adjustment. Earlier fixtures reached this point without failure. Added per-failing-fixture full vertex/edge/face coordinates and continued assertion-based collection so both large-scale cases can be investigated. No generator or EPS change; no additional weld or projection. Native rerun pending.

Third actual CI [45973068002](https://github.com/OleksGubanov/Z-Bend/actions/runs/45973068002), 4454897: Blender 5.3.0, host PASS, 15/16 generator categories PASS, repeat 7/9 positive-plan fixtures pass and nine invalid-plan outcomes pass (new category FAIL). Exact native topology evidence from CI log: [JSON](diagnostics/results/axis_repeat_failures_4454897.json). At x=+50, both seam partitions contain identical pairs at x=50.00000762939453 (7.62939453e-6 BU off-plane); at x=0, both contain identical pairs at x=-3.814697265625e-6 (3.81469727e-6 BU off-plane). Vertex pairs are colocated, but plane selection correctly excludes them because FLOAT produced them outside the approved EPS=1e-6. This explains the open seam; no relaxed threshold or global merge. Next isolate native FLOAT interpolation in cut-local working coordinates and cutter envelope construction, verify preservation of authored off-plane geometry and attributes against independent fixtures. No claim of resolution. Overall gate FAIL/manual_qa_ready=false.

## Numerical isolation follow-up (5.3-only)

Prepared private diagnostics, not a selected product implementation. Four
independent graphs use direct or cut-relative X coordinates crossed with the
existing circular-envelope triangle or a right triangle formed by Set Position
on Mesh Circle(3). The right triangle encloses the padded transverse bounding
rectangle: its vertices in normalized rectangle coordinates are (0,0), (2,0),
(0,2), so the entire [0,1]² is enclosed. Both Boolean operations still receive
the same input, use FLOAT, remove only proven cutter FACE, Join and use exactly
one R26 local Merge with EPS=1e-6. No solver fallback, snap/projection, widened
selection or global weld. The generator calls the original default path.

A translation is not necessarily reversible in float32 (an authored coordinate
near X=0 can lose precision when translated by 50 BU and back), so seam welding
alone is insufficient. The added diagnostic matrix (4 variants × 7 fixtures)
checks the rectangular strip partition, shared vertex/edge counts, winding,
actual represented authored vertices bit-for-bit, expected cuts, area, distinct
FACE parent and material per original face, and independent affine CORNER UV
interpolation. Includes both known failures, small/ordinary scales, an authored
near-zero internal edge, a translated and a highly asymmetric fixture. Results
are MATCH/REJECTED per trial; successful collection of the diagnostic category
is not a pass of a candidate. All existing mandatory checks remain unchanged.
The product graph remains disabled, and the full native gate remains strict.

Host-only 18/18 tests and Python syntax passed; native 5.3 CI pending. No
production candidate selected until evidence and downstream acceptance warrant it.

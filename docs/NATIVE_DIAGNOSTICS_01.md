# Native diagnostics 01 — historical GN baseline

> **Архив; не действующая инструкция.** 26.11.2026 автор установил режим Blender 5.3.x only. Ни один результат ниже не засчитывается в целевой gate. Старый скрипт и команды сохранены для истории; не запускать 4.3.2 и не поручать автору ручной запуск. Действующий порядок: [Blender 5.3 gate](BLENDER_53_TEST_GATE.md). Исходный скрипт этого исторического снимка: [f08b044](https://github.com/OleksGubanov/Z-Bend/blob/f08b04404c94c24e7abe59310d5d36a14d073996/docs/diagnostics/z_bend_native_probes.py).
26.11.2026. The author's “продолжай” in direct response to the Audit17 request to begin **isolated diagnostic GN scripts** is interpreted as authorization for P01–P06 only. No permission inferred for production Z-Bend graph, release, changing feature decisions, or writing runtime Python deformation. All results here are from a local Blender 4.3.2 executable; target 5.3 has NOT been executed. [Audit17](MATH_AUDIT_17.md), [D11 diagnostic plan](TRIANGULATION_PLAN.md).

## Run and scope
[Historical standalone diagnostic script](https://github.com/OleksGubanov/Z-Bend/blob/f08b04404c94c24e7abe59310d5d36a14d073996/docs/diagnostics/z_bend_native_probes.py) builds isolated disposable test geometry and native GN modifiers. [Exact machine report of the final run](diagnostics/results/blender_4_3_2.json). Command:
```sh
blender -b -t 2 --factory-startup --python docs/diagnostics/z_bend_native_probes.py
```
In Blender 5.3 use the same script (either background CLI or Text Editor in a spare project; for Text Editor open System Console to collect output). No installation, no product generator, no save, no editing existing mesh data, no external dependency. The report contains actual version, target flag, per-case PASS/FAIL/UNSUPPORTED and node/socket inventory. Copy line starting ZB_PROBE_REPORT. Per-case exceptions are collected, not suppressed as a successful result; Blender process exit code alone does not indicate all tests pass. Cleanup limited to created datablocks. Target menu/property API adapter tries same requested mode, reports UNSUPPORTED if cannot encode it; never substitutes solver. Node names/sockets on 5.3 must still be verified. A PASS means the limited checks of that probe, not all of M01–M12 or V01–V16. Current 30 case records: 25 PASS (including limited capability/native-mode observations), 4 FAIL, 1 UNSUPPORTED; target=false. No cleanup errors.

## P03 native quad execution — 4.3.2 pass
32 mirrored two-quad strips with shared edges on each half (128 quads), independent cycle rotations and deterministic vertex/face reindexing, one concave quad with predetermined valid diagonal, existing triangle and unselected quad. Diagonal plan generated independently by the test; FACE class set from actual input corner order. Two native Triangulate nodes selected by separate FACE classes AND quad count=4, Fixed then Fixed Alternate. This probes execution, not runtime geometric matching or R27 strip construction. Actual pre-operation boundary indexing is used to determine the class; not a product algorithm.
| Check | Result |
|---|---:|
| Input/output faces | 131 / 260 |
| Desired diagonals matched | 129 / 129 |
| Fixed / Fixed Alternate | 60 / 69 |
| Added/removed vertices or lost original edges | 0 |
| Parent face count/area, unselected quad and original triangle boundary | PASS |
| Native material identity | PASS |
| Maximum UV discrepancy | 2.9296875e-5 |
Fixture input UVs intentionally contain large per-face offsets; reported error vs analytical reference uses test-only 1e-4 tolerance (represented input quantization). No reconstruction or transformation of output UV. No claim that 5.3 uses equivalent native implementation. Need actual GN corner field extraction and target geometry randomization, FACE class propagation, complete bypass and central self cases.

## P04 n-gon execution limitation
4.3.2 native Beauty and Clip each emitted four triangles on regular hexagon, retained 6 vertices, parent/material and native UV, same set of 3 internal diagonals in this fixture. This is mode evidence only; arbitrary DP plan not emitted, no proof that all plans are unreachable or that both modes always agree. Target 5.3 [Triangulate manual](https://docs.blender.org/manual/en/5.3/modeling/geometry_nodes/mesh/operations/triangulate.html) documents only these n-gon methods. Still need a native topology path for selected arbitrary common plan without new vertices, extra weld or custom UV/material reconstruction; otherwise explicit engineering blocker, not Beauty substitution.

## P02 Triangle Slicer — native 4.3.2 FLOAT GN
Four canonical fixtures (cube, single open quad, plane-coincident authored quad, nonmanifold 3 sheets) at .001,1,100 BU scale each, two ways of placing the same open Mesh Circle(3)/NGON as x=0 triangle: rotation by pi/2 versus direct axis mapping x=cut,y=old x,z=old y. The latter is a probe of exact coordinate placement in local axis frame, with different in-plane triangle orientation; not proof of single-variable causal isolation or new production algorithm. Radius fixed 10*scale for containment in these fixtures, not final adaptive envelope. Native branches independently evaluated once for evidence: origin 1 source/2 cutter; distinct parent ID range vs -1; cutter faces geometrically near plane; empty branch allowed. Then same-input Difference+Intersect, delete only origin=2 on FACE, Join, plane-local Merge distance and Selection both 1e-6 exactly. No fallback solver, seam matching, UV/material repair, extra weld. Fixtures are one original source island each. Tests inspect source marker, parent area sum, cross-plane fragments at EPS, duplicate seam-coordinate records, material identity and original affine UV. No full fragment overlap/containment oracle on native outputs yet.
| Fixture | .001 rotation / axis | 1 rotation / axis | 100 rotation / axis |
|---|---|---|---|
| Cube | pass / pass | pass / pass | fail / fail |
| Open quad | pass / pass | pass / pass | fail / pass |
| Coplanar authored quad | pass / pass | pass / pass | pass / pass |
| Nonmanifold | pass / pass | pass / pass | fail / pass |
4 observed failures, all at 100 BU:
- Cube rotated: 4 output face records cross x=0 beyond EPS, zero cross beyond relative 1e-5. Open rotated: 1 beyond EPS, zero beyond relative test. These can be slight off-midplane rather than missing cuts.
- Nonmanifold rotated: 3 cross beyond EPS, 1 beyond relative 1e-5 (genuine large crossing).
- Cube axis: duplicate represented seam points at (0,100,-100),(0,100,100) remain after Merge; do not infer actual solver internal reason. Native plane-aligned construction improves these fixtures but does not solve all.
20/24 limited cases passed; no unexpected branch marker error. Per R26 author accepts merges of distinct authored points within threshold, not that a native merge must succeed beyond representable precision. Do not change threshold or add selective matching in response to these failures. Keep 5.3 verification open. 
**Actual Repeat Zone:** two iterations on single open quad with dynamic CutX=-.5,+.5; prior output geometry flows into subsequent FLOAT branches. 8 vertices, 3 quad faces, two internal shared cut edges, exact area by tolerance, max UV discrepancy 1.66893e-8, pass. This is a concrete first native D08 kernel proof for this simple case, not complete island extraction, arbitrary planes/cutter coverage or target release.

## P05 — important source reference result: CORNER, not POINT (4.3.2 fixture)
Input quad source reference before a hypothetical nonlinear D09: (s,d)=(0,0),(1,1),(1,2),(0,1), final (s+s*d,d); cut final X=1. Source reference vectors created on both POINT and CORNER domains in the fixture (not UV data); both branches, post-Join and post-Merge inspected individually. Exact expected interpolants along actual deformed edges: at final (1,.5), reference (.5,.5); at final (1,4/3), reference (1/3,4/3).
| Stage | POINT reference | Source face CORNER reference |
|---|---|---|
| Difference | failed (new seam values zero) | pass |
| Intersect | failed (new seam values zero) | pass |
| Join | failed | pass |
| Merge | failed | pass |
Both new cut points have (0,0,0) POINT ref in this fixture, already in separate Boolean outputs. Corresponding source CORNERs match interpolation in every stage; no copying or restoring UV/material. This advances the D11 lineage candidate: capture source position as corner vectors before deformation; validate native propagation through Planar Supports. Not adopted as final production schema without target evidence and tests of multiple cuts, disjoint face references on shared/nonmanifold seams, source cuts/transform, real symmetry and R27. Never convert to POINT prematurely or assume inverse analytic map equals interpolated reference. No influence on R26 Merge Selection.

## P01/P06 capability status
4.3.2 Mesh Bevel node unavailable; P01 UNSUPPORTED. P01 contains target wire observations for 90,-90,120,179,±180 and optional XY line Profile. Exact ±180 supplied canonical antiparallel direction, no clamp. [5.3 Mesh Bevel manual](https://docs.blender.org/manual/nb/latest/modeling/geometry_nodes/mesh/operations/mesh_bevel.html) describes Affect Kind, Offset and Profile. Actual target configuration and output untested; observation is not full equal-chord/Guide acceptance.
P06 created simple panel/typed interface sockets Bool/Menu/Vector/Float/Int, recorded RNA and Bundle-related discovery; 4.3.2 Bundle socket unavailable. This does not establish actual 41 logical socket manifest, dynamic visibility, panel toggles, Bundle schema/roundtrip or layout. Target native tests pending. No public UI change.

## Next critical path
1. Run standalone suite in actual 5.3 and retain versioned report; correct any real target API mismatch without changing intended semantics.
2. Complete P01 Profile+role/equal-chord path, P02 larger-scale/rotated/per-island scope and full partition checks, P03 actual per-face corner field, P04 arbitrary n-gon emission, P05 further CORNER lineage tests, P06 typed Bundle routing and actual socket/toggle tests.
3. Map target evidence back to M02/M03/M07/M08/M09–M11 acceptance criteria; then seek explicit product generator authorization. M04/M05 represented numerical mapping/ranking remains separate. No endless alternate mathematics instead of actual native evidence. Existing R22–R29 preserved, exact +/-180 range unchanged.

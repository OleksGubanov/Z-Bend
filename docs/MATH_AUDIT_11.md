# Математический и экспериментальный аудит №11 — M07 Triangle Slicer: provenance, partition и точность
26.11.2026. R29 accepted. Independent exact mathematical oracle plus actual isolated **Blender 4.3.2 Boolean modifier FAST** experiments. No Geometry Nodes graph, no Z-Bend generator, no target Blender 5.3 test. R26 local Merge distance/selection remains exactly 1e-6 BU. No new product question.

## 1. Scope and source documentation
Target remains Blender 5.3 Mesh Boolean FLOAT, two operations from the same current island mesh, open triangle Mesh Circle(3) N-Gon, native data propagation. The available executable is Blender 4.3.2 (reported by blender --version). Blender official 4.2 release notes document addition of the float solver to the Mesh Boolean node; 5.0 Python API release notes document rename FAST to FLOAT. The older Boolean modifier is useful evidence for an isolated research experiment, NOT equivalence of 4.3 and 5.3 or modifier and GN paths. 
- https://developer.blender.org/docs/release_notes/4.2/geometry_nodes/
- https://developer.blender.org/docs/release_notes/5.0/python_api/
- https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/mesh/operations/mesh_boolean.html
Do not infer support for open, nonmanifold or coplanar input solely from API availability. Target version is not available in current environment; direct runtime validation required. Keep approved cutter, no alternative solver, no repair, no attribute restoration.

## 2. FACE provenance, no seam correspondence
For current selected original island/cut (D08), both Boolean branches receive the same input with initialized FACE lineage. Candidate research marker enum INT: 0=unknown/missing(default), 1=source, 2=cutter; set explicitly on both input geometries before operations. A separate per-iteration positive source face ID and cutter sentinel -1 were used in the test as independent audit fields, plus Boolean tag. These additional proof/test fields do not prescribe redundant production attributes, per-vertex IDs, pairing, or batches. Do not use material selector or authored UV to identify cutter. Do not infer cutter from zero ID, face normal or coplanarity alone: an authored face may be coplanar and geometrically identical to a cutter fragment. An unproven tag is not permission to delete; native propagation must first pass target tests. Invalid/ambiguous evidence is preserved + diagnostic per 62/98 A. After removal of proven cutter faces only, Join once and Merge by Distance on current plane vertex selection per R26; no global weld, no extra seam filtering. Reset cutter origin classification each iteration (prior iteration's surviving geometry is source). No hidden fallback. 
A uniform marker like 0/1 default false/missing cannot distinguish unknown from authored false; explicit disjoint states make that failure observable. Two simultaneously mis-propagated tags can still be wrong; reference existence/partition checks are acceptance oracle, not a promise to classify every solver failure in GN.

## 3. Independent exact partition acceptance oracle
Planar convex parent polygon P on known original FACE ID. For each retained source fragment F_i use its own projected polygon on parent's plane. Require positive area, containment in P, correct noncrossing half-plane (branch sign consistent when defined), pairwise intersection area zero, sum of fragment areas equals area(P). Since subset, disjoint interiors and equal measure imply coverage up to boundaries, this detects missing/duplicated positive-area regions. Still separately check boundary topology, segment continuity, seam welding, face ID correspondence, UV/material, loose elements, nonplanar/concave native tessellation. For coplanar authored P, do not force a particular Boolean branch; require exactly one full geometric coverage in union without positive-area duplicates. Degenerate/unknown markers diagnose separately, not automatically removed.
Area equality alone is insufficient: two identical quarter triangles replacing one of the other equal-area quarter triangles maintain area but overlap and leave a gap; an uncut original also conserves all area.
Executed exact rational Fraction test: Random(20261126), 1200 affine parallelograms, integer basis U,V components -8..8 with det(U,V)>0, origin components -20..20. Independent construction from unit rectangle, cut at parameter u=1/2; each half triangulated into 2 equal areas. Exact convex clipping/intersection + shoelace test (not generating valid fragments with the check algorithm). Seven groups:
| Test category | Cases | Expected result matched |
|---|---:|---:|
| Valid split | 1200 | 1200 |
| Equal-area duplicate + missing | 1200 | 1200 |
| Missing fragment | 1200 | 1200 |
| Wrong branch direction | 1200 | 1200 |
| Whole uncut crossing face | 1200 | 1200 |
| Outside parent | 1200 | 1200 |
| Authored coplanar one copy vs duplicate | 1200 | 1200 |
8400 grouped scenarios, zero unexpected results. Synthetic convex/planar oracle only; no Blender runtime or native topology claim from these counts. Do not embed computationally expensive polygon coverage oracle into Z-Bend as extra runtime protection without separate evidence/need.

## 4. Actual older-version native FAST modifier experiment
Use empty scratch Blender scene, create independent source mesh and triangle with one face, **not a GN graph or project generator**. Both operations DIFFERENCE and INTERSECT evaluate from fresh identical source and cutter objects with same marker states. Evaluate evaluated mesh preserving data layers. Count records in both outputs (not unique vertices). Object coordinates contain actual geometry, no unapplied object transformations. No UV/material manipulation after Boolean.
Fixtures in canonical coordinates:
- cube: V=[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1),(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)]. Faces (0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0). Cut x=0 (cross), 1 (tangent), 2 (miss). Expected area total 24 normalized.
- open quad: [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], cut x=0, expected split area 2+2.
- authored coplanar quad: [(0,-1,-1),(0,1,-1),(0,1,1),(0,-1,1)], cut x=0, expected exactly one authored face coverage area 4, remove cutter lineage only.
- edge touch quad: [(-1,-1,0),(0,-1,0),(0,1,0),(-1,1,0)], cut x=0.
- vertex touch triangle: [(-1,-1,0),(0,0,0),(-1,1,0)], cut x=0.
- nonmanifold three sheets: V=[(-1,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1)], faces (0,1,2),(1,0,3),(0,1,4), cut x=0. Shared edge crosses plane; expected each triangle split into two nondegenerate source fragments.
Triangle constructed with agreed envelope/padding: yc,zc projected rectangle center, w,h half extents, d=max(0.02*max(2w,2h)*scale,0.01)/scale, r=hypot(w+d,h+d); corners (cutX,yc,zc+2r), (cutX,yc-sqrt(3)*r,zc-r), (cutX,yc+sqrt(3)*r,zc-r). Both triangle winding orientations. Uniform geometric scales .001,1,100 BU/unit; 3 rotations identity, π/2 around Z, .73 rad about normalized (1,2,3). For nonidentity rotate and offset all coordinates by scale*(.31,-.27,.13). 8 fixtures ×3 scales ×3 rotations ×2 windings =144 pair variants /288 operations.
Explicit FACE mark INT source1 cutter2, Boolean false/true, INT source face i+1/cutter -1. All attributes created before setting values, then read back input before solve (an earlier preliminary harness mistakenly retained stale RNA attribute handles after adding layers; Bool inputs were not correct; it is excluded from result). UV data per source loop for face i zero-based: U=3i+.13x+.23y+.37z; V=5i-.31x+.17y+.11z; large offsets intentionally create distinct face UV seams. Native source material slot i mod2, cutter slot1, same two unique materials in both meshes. Check evaluated material identity by unique fixture name (initial raw Python evaluated-vs-original pointer comparison yielded false mismatch; corrected reference check and reran). UV check against original affine function at represented new vertex canonical location, no UV restoration. 
Use parent containment and source area by FACE ID in original normalized coordinates, report normalized tolerances 1e-5 for research (not EPS and not production tolerances). Detect a source fragment spanning both strict sides beyond 1e-5 normalized. Coplanar cutter marker geometric consistency test also at normalized 1e-5; absolute EPS test separately below. Not full pair-overlap test of native outputs; mathematical oracle §3 requires it.
| Metric | Direct rotated-coordinate FAST | Plane-local FAST (§5) |
|---|---:|---:|
| Pair variants / operations | 144 / 288 | 144 / 288 |
| Source fragment records | 587 | 588 |
| Cutter fragment records | 98 | 112 |
| Authored coplanar records | 36 | 36 |
| Unexpected/mismatching FACE marker tuples | 0 | 0 |
| Source fragments outside their parent (research tol) | 0 | 0 |
| Max relative per-source-FACE area error | 3.57628e-7 | 3.57628e-7 |
| Max absolute UV coordinate reference discrepancy | 1.44547e-6 | 1.99830e-6 |
| Material identity mismatches | 0 | 0 |
| Cutter normalized off-plane fragments (research tol) | 0 | 0 |
| Uncut crossing source fragments | **7** | **6** |
| Pair variants with such missed cuts | **4** | **2** |
All missed cuts in nonmanifold three-sheets at scale100. Direct: 90° Z both windings 2+2 and oblique both windings 2+1. Local: oblique both windings 3+3. Relative area and marker tests still pass there, proving they do not certify required topology. Finite native failures do not justify changing approved solver in absence of target result. At small/normal scales no such missed cuts in this limited suite, not a universal guarantee.
Marker counts and area/UV reference do not prove source lineage for ambiguous overlapping parents, non-affine UV interpolation, arbitrary materials/instances, absent attributes, repeated cuts, or target GN. Native full validation V10/V13 still open.

## 5. Plane-local coordinate experiment and fixed EPS
R26 uses a unit n and abs(dot(n,Position-c))<=1e-6; direct source X uses abs(X-CutX)<=EPS. Existing arbitrary-plane transform candidate: express source into cutter tangent frame with plane X=0, then transform back after operation, not move/snap authored vertices intentionally. In additional older-version test source first represented at rotated coordinates P, then local=R^-1(P-offset)-(cutX*scale,0,0), triangle built directly in local coordinates with X=0. Measure output in local frame; restoration, Join and native GN Merge were **not** executed. This is an exploration of whether local frame alone eliminates failures, not a new mandatory product algorithm. Same fixtures, UV input and markers. See comparison §4. 
For any output source face vertex occurrence near intended cut (normalized abs(x-cutX)<=1e-5, including authored tangent/coplanar vertices and duplicates counted per face), measure absolute physical distance to intended plane in BU. Direct uses represented normal R*(1,0,0), c=R*(cutX,0,0)*scale+offset with Python double dot on represented components. Local uses abs(local.X). Count face-vertex occurrences outside fixed R26 eligibility d>1e-6. This is a conservative observed sample, not count of unique seam vertices or verified cracks.
| Scale | Direct near-plane occurrences | Direct >EPS | Local occurrences | Local >EPS |
|---:|---:|---:|---:|---:|
| .001 | 308 | 0 | 308 | 0 |
| 1 | 306 | 0 | 308 | 0 |
| 100 | 292 | 154 | 300 | 130 |
Max physical distance direct=2.2292137e-5 BU, local=1.5258789e-5 BU. At scale100, 21 direct variants and 19 local variants had at least one occurrence >EPS. Even open quad/cube can have represented near cut vertices outside selection at large scale. Coordinate rebasing did NOT guarantee EPS-level intersection or no missed cut. Do not extrapolate these values to 5.3, change EPS, add snapping, grow selection, filter authored vertices, use alternative solver or claim local frame fixes it. In particular M07 world extent and internal solver arithmetic differ from earlier ULP formula; partition and actual Merge behavior are separate. Keep explicit actual diagnostics/testing according to existing M09; no promise of eliminating all precision problems.

## 6. Target 5.3 acceptance protocol, pending execution
- Reproduce exact source/cutter fixtures above directly inside isolated Geometry Nodes diagnostic graph once separate testing/implementation permission exists, Mesh Circle(3) N-Gon, same input for two FLOAT Mesh Boolean nodes. Do not import old Python generator. Record version/build hash/solver, branch output coordinates, face marker state, ids/area/side, attributes before and after; test source and arbitrary-plane cut.
- Use FACE marker test with both inputs explicit, missing marker/default 0, authored coplanar and coincident cutter fragment, marker conflict; source ID audit per face, no geometry-only deletion. Verify all output source fragments cover original parents, don't overlap, actually split at plane, native seams/UV/material unchanged, no postprocessing restoration. Test deliberate missing/malformed lineage safely as diagnostic (do not delete ambiguous).
- With verified markers remove proven cutter only, Join once per original island/current cut, Merge by Distance once with R26 plane Selection and EPS 1e-6. Record source-only counts before/after, residual doubled seam or dangling geometry, valid intentional merge of distinct authored vertices inside tolerance on plane (not itself error), no cross-island merge, no outside-plane merge, False bypass unchanged. Include two cuts in Repeat, completely missed first cut, tangent and nonmanifold, selected boundaries, input and result in local and restored frames. Use explicit small/normal/large scales. Native failures must be reported, never auto-corrected silently. 
- Add actual UV seams/materials from low-poly assets (native loop test above insufficient), loose geometry and nonconvex/nongrid patterns. Full V10/V11/V13/V14 requires target Blender and actual graph, not just older modifier and research oracle.

## 7. Engineering status
M07 moved from theoretical coverage to reproducible older-native FACE attribute and failure evidence plus exact convex partition oracle. Actual 5.3 FLOAT/Join/Merge and arbitrary solver correctness remain blocking acceptance gates; R26 unchanged. No new product choice from outdated-runtime failures. Continue M08 validity/quality, M09 guards, M10/M11 API/graph contract and independent continuous Mapping checks; acquire target Blender test capability before actual product implementation validation. Generator/release not started.

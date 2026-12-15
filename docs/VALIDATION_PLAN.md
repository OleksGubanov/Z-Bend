# Z-Bend — план проверки и приемки M12 (проект)
26.11.2026. 75 A: независимые численные эталоны + реальное GN + визуальная проверка. Раунд 24 Q120 A утверждает структуру gate. Начальные частичные проверки математических формул: [MATH_AUDIT_01](MATH_AUDIT_01.md). Ниже proposed fixtures, не результаты tests.

## Уровни
1. Независимая математика без bpy: oracle formulas and deterministic cases, seed and inputs recorded, expected values independent of generated GN. Tests exercise axes/bounds, guides, mapping, snap, triangle containment, geometry/triangulation. Compare with specified invariants, not same implementation twice. No Python runtime mesh deformation in product.
2. Статическая проверка generated graph: correct sockets/types, menu entries, schema IDs, dependency order, link endpoints, Repeat pairing, no disconnected mandatory ports, two FLOAT booleans same input, no hidden fallback, layout after collapse. Validate type/field API for Blender 5.3. Headless static cannot prove viewport layout or solver.
3. Реальные Blender fixtures: target build/version, object and modifier inputs, actual evaluated geometry and stage previews, numerical comparisons, logs and warning classification. Inspect attribute/corner transfer, authored topology, seam/duplicate vertices, normals, UV/material preservation via native operations. Report actual solver failures; do not claim safety from native crashes. 
4. Ручной visual QA: modular pieces, tile/normal-map bake, end seams, symmetric/asymmetric bevels, viewport/Render/Apply behavior, interface, node graph readability, routes and collapse after actual layout, metadata notes. 
## Baseline fixtures (обязательные категории; конкретные cases могут дополняться)
| ID | Mesh / parameters | Required oracle / outcome |
|---|---|---|
| V01 | rectangular strip, default shape 90°, N8, S=.5, L=1.5 | 8 equal arc chords, reference length 2.78413712 BU, exact anchors |
| V02 | same asymmetric signed X/Y/Z offsets; X/Y/Z axis × mirror parity × ±Angle/Invert | round-trip T^T T, preserve intentional mirror, 12 orientation quadrants, distinct Invert J, correct winding, θ=0 fixture |
| V03 | signed Profile -1,-.5,0,.5,1, intermediate values; N=1,2,3,8; symmetric/asymmetric S; full rounding | chord/endpoints, mirror after transform, equal chords except explicit exceptions, no extra segments/length |
| V04 | Offset vs Uniform Fillet, depth layers y=-.25,0,.25; ±Angle, Curve Depth, automatic Natural/full setback Align Faces | fan vs translated identical arcs, sharp corner match, known plane miter, end seam; warning on finite collapse |
| V05 | Auto/Custom bounds, flipped Min/Max, plane zero span, outside Design along X/Y/Z | effective min 1e-4, actual unchanged, bounds fit/extension, envelope containment |
| V06 | Fit Guide / Original Length / Custom Length with origin inside/outside, all anchors, signed placement | occupied length, anchor exact where applicable, no recenter, tails 1:1 |
| V07 | Manual width ±30/40% and high/low requests, Bias -1/0/+1, one/zero shoulders, Freeze overlaps arc | positive interval mapping, preserve total length, Freeze 1:1, feasible clamp and diagnostics |
| V08 | asymmetric/symmetric margins and snaps; pair Previous/Nearest/Next, Distance-first ranking, joint compatible roots, equal error and longer arm, equal arms | exact candidate choice, reserve 0.02, tie-break, missing candidate fallback |
| V09 | supports gaps zero, inside, beyond shoulder, short/no shoulder; Planar vs Follow | clamp, correct cut plane and no duplicate, no cuts outside specified guide |
| V10 | two islands, thin open surface, solid, face coplanar with cutter, close authored vertices | triangle containment, FLOAT provenance and selective seam weld; no cross-island/global weld; actual failures explicitly recorded |
| V11 | mixed selection boundary, fully False, loose edges, instances ON/OFF, mixed geometry | unchanged bypass, false excluded from bounds and all operations, cleanup only selected |
| V12 | symmetric pairs, asymmetric topology, central self-symmetric quad/n-gon, reindexed mesh | reflected diagonal correspondence, Alternate parity, Beauty for unmatched; no added vertices |
| V13 | UV seams/materials + low-poly modular bake fixtures | native attribute transfer, no custom restoration, manual seam/bake check |
| V14 | near-coincident cuts 1e-5, singular miter, large segments/mesh; Optimize Cuts ON/OFF and immutable Snap | dedup and protected mandatory boundary diagnostics; defined/undefined cases distinct; workload timings/limits |
| V15 | generated graph layouts: narrow/wide editor, compact dense Repeat, local Group Inputs, bundle route collisions | logical graph invariant before/after extraction/collapse/repack; viewport footprint measured readable; no overlaps/route-body collisions or explicit diagnostic |
| V16 | build errors deliberately injected at link/schema/layout stages | modifier remains diagnostic, Info report, no false success; separate API refusal |
 
## Metrics and gates
- Hard contract metrics: guide correspondence and endpoints, equal segment lengths when feasible, fold/miter finite conditions, mapping length and derivative/freeze 1:1, snap/cut positions and dedup, seam selection, unchanged bypass, no temporary attributes outside intended branch, no new unauthorized vertices, determinant/winding.
- Numerical tolerance: retain 1e-6 weld, 1e-5 guide duplicate and 1e-4 min bounds as distinct constants; oracle comparison tolerance and scale-relative error defined per fixture after float precision characterization; never conflate with geometry correction. 0.02 min reserve separately. 
- Geometry failure: deterministic explicit diagnostics, no unexplained lost source faces, ambiguous provenance preserved and diagnosed; actual FLOAT compatibility a blocking acceptance gate for intended valid fixtures. If not feasible, report and seek explicit alternative before changing cutter. 
- Performance: record mesh vertex/face/island sizes, cut count and iteration count, timings (cold/warm), memory if available, node and logical/physical link counts; baseline measured on real Blender target, stress separately; no invented thresholds/benchmarks. 
- Acceptance: all agreed mandatory fixtures and independent invariants pass, errors classified, no critical unexplained data loss, no hidden fallback, UI native behavior/preview/Info checked. Author manual approval before public release, version/license separate. No percentage claiming readiness before executed checks. 
- Code only after explicit authorization and preimplementation closure of mathematical contracts. 

## Аудит 01 — промежуточный результат
[MATH_AUDIT_01](MATH_AUDIT_01.md): N01–N09, 21317 скалярных сравнений, 15 equal-chord examples. Это проверки отдельных формул в double precision, ни один полный V01–V16 fixture не объявлен пройденным. Target Blender 5.3 отсутствует в текущем окружении (обнаружена 4.3.2). Структурный, runtime и визуальный уровни еще не выполнены.

R22 additions: verify no Extra Cuts sockets, preliminary candidates or final subdivision grid; independent Freeze/Margins pair zero semantics, preserved Manual toggle, exact anchor across both snapped sides/one side/un-snapped diagnostic, direction ranking and no disallowed feedback, 12 orientation fixtures incl determinant (Mirror plus J). See [MATH_AUDIT_02](MATH_AUDIT_02.md); not full Blender tests.

## M04/M05 audit 03 additions
Record independent four assignment modes, root/interval cases, branch discontinuity without true root, width/bias saturation and positive free class widths, exact anchor/Freeze/total length, closest-feasible projection tests and complete Snap ranking separately. [MATH_AUDIT_03](MATH_AUDIT_03.md): 12000 constructed-feasible witnesses and 8000 arbitrary both-fixed requests in double, 404 candidate clamp recovery. Test corrected floor at vanishing class and single-precision against oracle. Not full V06/V07/V08 pass or Blender validation.

## Audit 04 additions for V03/V04/V14
Use reproducible grid defined in [MATH_AUDIT_04](MATH_AUDIT_04.md): equal-chord 2205 cases (plus signed reflection), near-sharp 165–179°, 1:100 asymmetry N64, nonmonotone distance. Compare actual Mesh Bevel-first output vs oracle, validate order, shape deviation, segment count and mandatory sharp vertices. Verify zero θ/setback/chord, signed reflected arc/shoulder crossing, Offset near-antiparallel and full-setback dot=0, negative section scale, nonzero/zero depth, Uniform boundary correction, exact and near ±1; Q134 pending. Endpoint sample 4050 was uniform parameter only, not pass of final discretization, native seams or Blender. Simulated scalar float32 miter is not GN precision result. Establish scale/precision guards without conflating weld/dedup tolerances.

R23: V03/V04 additionally verify asymmetric negative sharp results per each general mode, symmetric sharp match, and nearby -0.999 without special mode switch. Q134 no longer open.

## Audit 05 additions for V07/V08
Compare sorted span range rejection to exhaustive both-snapped Manual OFF roots/winners (4400 tested); require enumeration-order invariance, symmetric anchor fixtures, explicit direction fallback. Compare corrected two-snapped width-region projection with independent fixed-q feasibility (6000 cases /198000 samples), verify anchor, positive widths, reserve, 1:1 Freeze. Test neutral proportional floor at class disappearance, zero F singleton, H at boundary/protected/exterior, all assignment modes and full corrected ranking. Q135 priority example pending. These are independent numeric results only, not Blender fixture passes.

R24: V07/V08 add Q135 example, assert no unnecessary additional Manual correction when preserved snapped candidates exist inside best direction/symmetry tier, honor higher tiers, verify diagnostics and unchanged inputs for necessary correction. 135 closed.

## Audit 06 additions V07/V08/V09/V10/V14
Verify general variable-q sign partition preserved/correctable (9600 trials, 470400 samples), Q135/R24 fixture, physical saturation, class floor/condition number, protected/free boundary and exact vs tolerant anchor. Explicitly test open interval endpoints, final global tier rank, high scale float32 and direct modes. For Planar verify corner range miss certificate, θ150° exact overlap counterexample and unrelated source interval exclusion with identical spatial coordinates; local intersection branch continuity/dedup, source provenance and artificial seam preservation in Blender. No V category full pass claimed.

R25: test ±120° and just above, ±179° and exact ±180° input limits. Distinguish finite poor geometry (allowed/diagnosed, no forced repair above 120°) from undefined operations (M09). High-angle unrelated Planar intersections are not mandatory isolation success gates; inspect/report actual result. Test recommended-range standard geometry and native Slicer provenance separately.

## Audit 07 additions V03/V04/V09/V10/V12/V14
Exact ±180 input representation, previous representable angle, radius R=0 vs R>0 limits, symmetric zero chord and zero/nonzero depth, no hidden clamp. △ plane intersection below 120 with long shoulders, actual finite triangle scope. Native Slicer: distinguish authored coplanar face/cutter, reference vertex/edge IDs with known lineage, missing/ambiguous marker, overlapping unrelated seam pairs below EPS, one branch multiple points, no global weld; validate area plus coverage of original polygons and correct data transfer. Synthetic 2500 stress tests are not native pass. Self-symmetric polygon fixed triangle/axis diagonal vs exhaustive cases (1280 planar) and actual native matching/3D validity, deterministic quality/Alternate parity. No full V fixture claims.

## R26 supersedes seam-specific acceptance tests
V10/V11/V14: verify one Merge by Distance after Join per original island/current plane, selection plane distance <=1e-6 and merge distance 1e-6. Distinct authored points inside the selected tolerance may merge; not a failure by itself. Distinct islands, bypass/False, vertices outside selection must not be globally welded. Do not require seam-key matching, reciprocal pairs, batches or preservation of sub-EPS authored distinctions within selection. Continue native cutter FACE provenance, coplanar authored faces, partition coverage and UV/material transfer checks.

## Audit 08 additions — V12
Assert one common source/final cycle correspondence (also test unchanged coordinate sets with mismatched vertex mapping), reciprocal unique match, duplicate and asymmetry → Beauty, reindexed faces/cycles. For strip parity check regular mirrored chains, nonuniform spacing, connected and disconnected strips; use actual conforming 9-quad ring with paths of length 2 and 3, bipartite graph with inconsistent forced phases, preserve valid diagonals. Q136 outcome pending; no alternative selected yet. 1000 pair cases, 3000 abstract graphs, 600 chains are oracle samples, not Blender pass. Verify actual 5.3 geometry/attribute transfer and rule once agreed.

## R27 — V12 incompatible strict parity
Q136 A: conforming ring and incompatible forced-mask fixture must preserve symmetric valid diagonals with ordinary Symmetric on the conflicting component only and a diagnostic; independent feasible chains still Alternate. Verify no topology/vertex addition or effect on unmatched/central behavior. Not a native test result.

## Audit 09 additions V06/V07/V08/V14
Compare all-tier interval selector against exhaustive abstract-domain enumeration and combined feasible anchor domains; ensure strict open boundaries not selected, global-min bands do not chain nontransitively or lose interior tie candidates. Preserve R24 ordering and requested direction before Manual. Test float32 power-of-two spacing, local vs restored coords, tiny reserve/guide intervals and condition-aware anchor; do not change geometric EPS. Q137 example at q=0 and F0=F1=.5: same exact anchor/length, feasible Width/Bias trade-off; selected rule once approved. 4000 exact-domain and 1500 tolerant-domain trials, not actual 5.3 fixtures.

## R28 — V06/V07 necessary Manual correction
Q137 A: anchor fixture audit09 (q=0, requested Width=-20%, Bias=.5, F0=F1=.5) must choose effective Width=-20%, Bias=.4375 when the given assignment is the winning one and correction is necessary. Verify forbidden extra correction, absent free classes, saturated width/share, exact anchor and 1:1, original input unchanged. Not a native test result.

## Audit 10 additions V06/V07/V08/V14
R28 verify scalar projection vs independent polygon, all seven active-class masks (incl. zero Bend with both shoulders); fixed-q anchor equation full/degenerate/protected/exterior, ordinary saturation vs extra correction, actual knot inverse and 1:1 end/tail slopes. 4000+700 exact mathematical cases, 40500 round-trips; 217 joint lattice cases out of 240, 2619 pair checks. Q138 direct exterior q=.1 fixture with station grid [0,.7,3.55,4,4.5], Previous req .5/.5; test adopted partial-direction behavior once answered. No full continuum or native pass. Separate actual float32 and scale conditions.

## R29 — V07/V08 partial direction
Q138 A: direct reachable Previous fixture produces (.6,.1) rather than (.6,.55), preserving End direction even though Distance is worse. Mirror fixture for Next, one inactive side, both inactive, two fully compatible directions, all opposite candidates, correctable/preserved and symmetry tiers. Same global choice before R24; do not count fixed sides. No full runtime pass claimed.

## Audit 11 — M07 acceptance additions
[MATH_AUDIT_11](MATH_AUDIT_11.md): reproduce 8 canonical fixtures at .001,1,100 BU, three rotations and both cutter windings; two same-input branches, open triangle, explicit FACE marker incl. unknown/default, parent ID audit, overlap/coverage/side and coplanar authored retention. Native UV/material propagation only. Test selected/nonselected plane vertices, local vs restored frame, per-island Join then R26 1e-6 Merge (not tested here), two Repeat cuts, False bypass, no global weld. Older modifier baseline: 288 pairs (576 operations), missed splits and >EPS near-plane occurrences at large scale. 8400 rational grouped cases for convex partition oracle. Require target 5.3 GN evidence; no pass implied by older solver.

## Audit 12 — V06/V07/V08 continuous compatibility and historical regressions
Separate exact algebraic event/reference checks, rational geometry points, protected/tail branches, all four assignment modes, seven active masks, near/far represented q, isolated preserved root and correctable interval limit; no fixed-step lattice as proof. [MATH_AUDIT_12](MATH_AUDIT_12.md) records 10000 fixed-q exact comparisons, 800 continuous cases, 14652 rational samples and 534 known witnesses. Full global represented rank and actual GN remain. Add H01–H07 [historical Blender feedback](HISTORICAL_REGRESSIONS.md) to V03/V04/V06–V11/V13, distinguish reconstructed asset vs actual old reproduction. No historic semantic substitution; no full fixture pass.

## Audit 13 — V01–V04/V14 native guide and section fixtures
Five-point wire, vertex Offset=Setback, four zero/nonzero shoulder states, track native A/B duplicates and adjacency/semantic roles; preserve exact requested endpoint and N (except agreed degenerate/dedup/Optimize). Check custom Profile input support and sampling in 5.3, final actual chord equality after transform, sharp mandatory corner odd/even N, exact ±180/zero. Compare PCR oracle to independent double solve and actual represented point arrays. Verify end-plane and segment thickness, finite local J sign by four corners over actual depth envelope; diagnostic only, not mesh collision proof. [MATH_AUDIT_13](MATH_AUDIT_13.md): 3888 old BMesh cases; 945+945 numerical shapes; 28080 section cases. No target pass.

## Audit 14 — V03/V04/V06/V14 exact angle and M09
Test actual encoded +/-180 and nearest distinct interior representable values, no false nonzero chord/negative reflection axis, equal/different setbacks, zero shoulder/arc/total and actual d=0 vs nonzero; final station order persists at nonadjacent coincident XYZ. Analytic 2200 precision cases, 450 exact continuous and 10800 illustrative discrete paths (not final guide proof). [MATH_AUDIT_14](MATH_AUDIT_14.md). Per-artifact guard matrix: [GUARD_CONTRACTS](GUARD_CONTRACTS.md), verify actual 5.3 invalid ops not evaluated, retained last valid stage, no raw fallback, unchanged bypass; no new angle clamp/repair. No target passes.

## Audit 15 — V06/V07/V08 root and uncertainty cases
Independent exact root brackets vs interval root cover (800 reused model cases, 6605 polynomial/cell pairs, 1744 roots, zero coverage misses). Check strict exclusion, identity zero, constants, denominator sign, roots at cell boundary evaluated directly, simple certificates vs exact root count, even/multiple, close distinct pairs, strictly positive near-zero minima (42 stress polynomials), work limit preserves unknown candidates, q re-encoding and original knot/anchor validation. Distinguish all roots covered vs proven existence/order/rank. Verify unresolved competitors before concluding unsnapped fallback; no new EPS. Actual target coefficient generation and GN Repeat/fields still untested. [Audit15](MATH_AUDIT_15.md), [D06 plan](MAPPING_SOLVER_PLAN.md).

## Audit 16 — integrated V06/V07/V08 exact reference
360 real station-table model problems, 1289 retained assignments, all 192 constructed witnesses recovered, 584 irrational event classifications vs independent polygon, 3630 rational open-cell checks, 26201 direct lattice checks without sampled rank counterexample; all 334 winners pass reverse order/R28 projection/knot-anchor validation. Explicit Q138 Previous/mirror/Next, Q137 full/fixed pair, R24 asymmetric preserved E=.15 vs corrected E=0, empty snapped set separate fixed path. Require actual represented root/order/anchor/tie bands, Fit and upstream q_auto, native acceptance; no V pass in Blender. [Audit16](MATH_AUDIT_16.md).

## Audit17 — V12 pairing, projected validity, actual quad corner parity
1000 synthetic tolerant collections (17002 faces), exhaustive same-count candidate comparison incl duplicates, wrong cycle, broken final shape, multi-shift ambiguity; 1200 paired triangulation tests incl 800 nonplanar source boundaries with simple projections and independent warped negative controls, common DP vs exhaustive. Native method parity 5000 abstract current corner rotations. Add P03/P04/P05 from [D11 plan](TRIANGULATION_PLAN.md): target 5.3 randomization, native selected Fixed/Alternate, actual shared boundary/attribute retention, arbitrary n-gon edit feasibility and post-deform source lineage interpolation. No native V12 pass. [Audit17](MATH_AUDIT_17.md).

## Native diagnostics 01 — first actual isolated GN baseline
30 records in 4.3.2: 25 scoped passes, 4 failures (scale100 rotated cube/open/nonmanifold and axis cube duplicate seam), 1 unsupported Mesh Bevel. All 129 desired P03 native diagonals, zero new verts/boundary loss; P02 actual two-cut Repeat on quad pass; P05 CORNER lineage pass, POINT fails. P04 modes only/P06 RNA inventory only. Target 5.3 and V01–V16 not passed. [Report](NATIVE_DIAGNOSTICS_01.md), [run instructions](diagnostics/README.md).

## 26.11.2026 — строгий gate Blender 5.3.x
Прямое указание автора: [Blender 5.3 test gate](BLENDER_53_TEST_GATE.md) обязателен, native tests только 5.3.x. 4.3.2 baseline архивный. До ручной QA все обязательные P/M и V01–V16 automatic tests PASS, каждый фактический native fixture привязан к точному target build/source, никаких FAIL/SKIP/UNSUPPORTED/INCOMPLETE/missing cases or execution/cleanup errors. Host-only tests gate 12/12 PASS, не GN. Product acceptance пока не реализована; native target execution BLOCKED (archive HTTP 403).

## G3-01 (26.11.2026) — начало реализации
Автор прямо разрешил написать generator; продуктовые R01–R29 неизменны. [G3-01](IMPLEMENTATION_01.md): root + D01–D03 candidates + D04 seed + isolated D08 single X cut; incomplete/disabled, no user test. Target QA branch 24 PASS / 3 FAIL scale100 rotation / 3 INCOMPLETE, build 02f0899d78e3; no full native acceptance. G3 fixtures now executable in CI; 18/18 host-only tests. Still open D04 full, D05–D13 integration, M10/M11, all V01–V16. This supersedes historical design-only restriction.

## G3-02 (26.11.2026)
[Implementation 02](IMPLEMENTATION_02.md): D01 size modes, exact halfturn seed, native Bevel scoped to round/flat symmetric with two positive shoulders, local guide seam stitch, single-chain orientation, negative chord reflection, matching Flat Guide station IDs/S/Role. Profile/degenerate/asymmetric general solver and D06 onward remain open. 18/18 host tests, 8 required native checkpoint categories pending actual results. Workflow pull_request instrumentation only, manual gate remains false. No R-contract change or merge.

## R44 — integrated gate для каждой версии (15.12.2026)
V01–V16 и применимые независимые/нативные проверки сохраняются. Дополнительно [DF3_ACCEPTANCE G00–G10](DF3_ACCEPTANCE.md) требует прямое сравнение с exact dev.3, все 207 исторических сценариев и 27 возвратов, проверку 51 публичного control, глубины <=4, логических/физических links, маршрутизации и фактического GUI всех деревьев. Все обязательные требования проверяются одновременно до назначения новой версии скрипта. Никаких Actions: только локальный target Blender 5.3.0 build 02f0899d78e3. Статус NOT RUN; это план, не доказательство.

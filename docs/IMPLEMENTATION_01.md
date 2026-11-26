# G3-01 — начало реализации Z-Bend
26.11.2026. Автор явно разрешил написать скрипт сборки модификатора. R01–R29, Blender 5.3.x only, всё automatic PASS before manual QA сохраняются. Эта ветка основана на qa/blender-5.3-modular-meshes c00d3a593598d65a3aade036b9d88b5b87ded4f0; main не изменяется.

## Target evidence before G3
[Run 45887974728](https://github.com/OleksGubanov/Z-Bend/actions/runs/45887974728), official archive checksum PASS, Blender 5.3.0 / build 02f0899d78e3, native script SHA256 a6d5c2b7e4405eeed667ff16b209d0003399864f114a870880ff888f9a0aea04 (see exact artifact field, not previous script). [Actual native report](diagnostics/results/blender_5_3_0_qa_c00d3a5.json): 24 PASS / 3 FAIL / 3 INCOMPLETE. Three rotated scale100 cases (cube/open/nonmanifold) fail EPS crossing; all exact axis plane variants pass, including scale100. Merge Mode is NodeSocketMenu, not node.mode, script now uses Mode input. P01 observations: all single_wire=false and ±180 zero_edges=8; do not count Bevel candidate as solved. P04 arbitrary n-gon and P06 full interface unfinished. No old Blender tested.

## Code
- [z_bend.py](../z_bend.py) standalone generator, stable 41 logical inputs and nine panels, real menus (no int replacement), 2D native pair candidate, float Angle ±π, structure/field intent, stable identifier map; independent Freeze/Margins.
- Graph: stable semantic node IDs, explicit socket identifiers and checks, initial estimated column layout and BuildReport, disabled modifier on new independent graph. No external Python / runtime geometry calculation. No source mesh or material/UV edits.
- D02: optional Realize, Separate Components, face mask, isolated loose complement candidate, bypass preserving exact all-False source. Need actual selective and loose fixtures.
- D03: local Mirror and odd parity Flip Faces, exact axis coordinate permutations; actual and ordered custom bounds, zero span padding exactly 1e-4. D03 output not yet final Result.
- D04: five-point seed and symmetric Setback clamp for that seed; NOT a completed Bent Guide. Mesh Bevel, equal chords, Size Mode conversion and final station roles unresolved.
- D08 isolated primitive: one island, one X=cut plane, Mesh Circle 3, enclosing triangle with actual transverse bounding extents, FLOAT Difference/Intersect on same marked source, FACE cutter provenance, Join, current-plane EPS=1e-6 Merge, no rotation. It is not yet routed into root, no global merge or fallback; arbitrary planes, per-island Repeat, marker ambiguity diagnostics, final cleanup are pending.
- D01 decode menus and pairs only. Conditional UI/Bundle roundtrip, real layout/repack, other D-stages not complete.
- Root: explicitly incomplete, warning, bypass-only output (selected branch unavailable). Modifier disabled in viewport/render by default. This is engineering code, not a user test build or valid Result. Failed build remains disabled with BuildReport. No release.

## Automated validation
Host: 18/18 unittest PASS (12 gate, 6 manifest/contract), Python syntax PASS. No local Blender invoked. [Native generator fixtures](../tests/blender_53_generator.py) G01 actual build and 41 socket IDs, G02 mixed FACE and loose, all-False exact, G03 24 axis/mirror winding cases, G04 seed signed 90/180, G08 open facade at .001/1/100. [Runner](../tools/run_generator_checks.py) exact 5.3 version/build/report/source hash/case inventory; no manual QA even if all G tests pass. Workflow triggers on code changes and uploads both reports, retains prior diagnostic gate. Initial generator native results pending publication/run.

## Next steps
1. Fix actual 5.3 API/link/runtime failures and pass checkpoint G01/G02/G03/G04/G08. Add mixed components, bounds and provenance tests.
2. Establish D04 wire/order/profile equal-chord, D05 matching cumulative station metric; native Bevel candidate still open (P01). Do not replace without approval if infeasible.
3. Integrate validated D06 joint solver, D07 mandatory CutPlan, D08 per-island Repeat and arbitrary-plane basis, D09 deformation with section/tails, D10 Planar/Follow supports, D11 real symmetric triangulation, D12–D13 cleanup/restore/actual previews; validate M10/M11.
4. Complete V01–V16 full product automatic suite on Blender 5.3.x with distinct modular wall/window/door/cornice/open trim, disconnected and selected/loose fixtures, scale extremes, ±180 acceptance/guard. No user manual checks until the full automatic gate is green.

# Z-Bend 0.1.0 — pre.3 and stable release acceptance

## Current prerelease

Blender **5.3.0**, build `02f0899d78e3`. Generator source was tested byte for byte with SHA-256
`2d1de42ed62519b89fbe470fb554b12ec18c21de5e3767e568f8b214608362a9`.
The accepted pre.3 fixes Planar polygon slicing, separates the native modifier Errors messages,
and rejects newly created zero-area triangles. It does not change the mapping solver or
guarantee general n-gon symmetry. Historical diagnostic failures remain recorded.

- [CI on the tested source, including actual Errors panel capture](https://github.com/OleksGubanov/Z-Bend/actions/runs/46278379091).
- [Local Blender support/errors test](diagnostics/results/pre-0.1.0-3/support-errors.json): 19/19 scenarios, including actual degenerate n-gon, independent and combined failures, recovery, save/reopen, and an authored degenerate triangle that remains untouched.
- [Joint public editing, Apply and failure injection](diagnostics/results/pre-0.1.0-3/release-acceptance.json): 30/78 PASS. All 24 Fit Guide joint cases, all 3 Apply cases and all 3 intentionally injected build failures passed. 48 Original/Custom Length joint cases were blocked. This is a real incomplete product feature, not an accepted final result.
- [Mapping scope pre.2](diagnostics/results/pre-0.1.0-3/mapping-pre2.json) and [pre.3](diagnostics/results/pre-0.1.0-3/mapping-pre3.json): 18/24 valid outcomes and the same six blocked combinations on both versions, proving the limitation predates pre.3. See public fixture for exact settings.
- [Mirrored n-gon acceptance](diagnostics/results/pre-0.1.0-3/ngon-release.json): 22/32 PASS, ten valid convex paired 5/6/8-sided cases fail with explicit skipped-triangulation error. The 16 concave cases pass. The symmetry oracle compares actual reflected child triangles; merely showing the input polygons does not pass.
- [Historical isolated raw diagnostics](diagnostics/results/pre-0.1.0-3/native-probes.json): 24/30 PASS, three raw rotated FLOAT failures and three incomplete capability observations. Do not relabel these as PASS or remove them.

## Stable blockers and next implementation order

1. D06 fixed length, interior source Origin, jointly solve Map / Freeze / Snap. Two scope rows remain unresolved even with Manual off when Snap Freeze is active in Original/Custom Length; non-neutral Manual with active Freeze can also fail without Snap. Reproduce with tests/blender_53_mapping_scope.py, then make the failing joint public cases pass. Implement a globally ranked compatible interval/root search, using the already agreed rank/direction/reserve/anchor tolerances. Do not silently disable Snap, clamp user parameters without the agreed contract, or report a numerical failure as a proven empty domain.
2. D11 symmetric n-gons: preserve actual face corner and native vertex/UV/material lineage. Implement a certified common triangulation emission path (not Beauty substitution for a compatible symmetric pair); preserve existing successful native candidates. Check convex, concave, cyclic changes, mesh index permutations, shared boundaries and arbitrary boundary size. The new 32-case fixture is a lower bound, not the entire product contract.
3. P02 raw rotated cutter at 100 BU is distinct from the production analytic triangle. Production cut evidence uses exact-plane construction; preserve the raw rotation counterexamples, exercise the production stage on those source meshes and independently certify actual topology/attributes. Do not relax EPS_MERGE=1e-6 or change the solver merely to make the old low-level probe pass. Investigate remaining arbitrary physical Planar cut precision.
4. P01/P04/P06: turn the outstanding capability research into concrete acceptance using real guide/station and equal-chord tests, actual arbitrary valid polygon emission, interface/menu visibility and Bundle/Repeat roundtrips. Preserve history and distinguish these from the passing scoped generator checks.
5. Complete V01–V16 evidence, including stresses, selectivity, actual source attributes and visual/shading checks. Strict stable gate stays closed until all mandatory cases pass in Blender 5.3.0. Do not publish stable from a pre-release.
6. Author checks the actual window frame, intended folded Y-axis case, multi-function editing, triangulation, UV seams and shading in their Blender project. No automated test claims to replace that check.

## User guide

1. Download the exact `z_bend.py` attached to the release. Open Blender 5.3.0, select a mesh in Object Mode, and open the script in the Text Editor. Run Script. Each run creates a new independent modifier; disable or remove previous test copies before comparing.
2. Start with Orientation (X/Y/Z are local rotation axes), Shape (signed angle, profile, segments, sizing), then Bounds. Show Bounds is a setup-only viewport preview; disable before Apply.
3. Mapping controls source placement/length; Manual Mapping exposes Bend Width and Allocation Bias. Freeze preserves the protected straight intervals, Straight Margins requests minimum resulting shoulder length from each outer guide endpoint. Snap options use the selected rule.
4. Supports: Planar cuts in the final deformed plane; Follow Profile follows the original profile plan. Without Triangulate, Planar must preserve polygons except the cuts themselves.
5. Topology: Beauty / Symmetric / Symmetric Alternate. Symmetric modes are not yet certified on every n-gon. Final Position places the original guide's chosen anchor (Start, Middle, End, Corner) at Anchor Offset in local XYZ; it is not longitudinal Mapping Placement Offset.
6. Inspect the Errors panel at the bottom. On a skipped optional stage, the last full valid geometry remains visible; on failed essential stages the original mesh remains visible. Resolve Errors before Apply or export. Set Advanced Preview to Result, disable Show Bounds. Angles beyond ±120° are allowed up to ±180° with a warning; self-intersection is not automatically removed.
7. For feedback, send screenshots of settings and Errors, Blender version, and a minimal source mesh if possible. Keep a copy of the production scene.

## Author acceptance worksheet (pre.3)

- [ ] On the previously failing window frame: Start/End Supports, Gap 0.02 m, Planar, Triangulate OFF — no gratuitous diagonal splits.
- [ ] Repeat on Y with an intentional fold; geometry remains visible and errors explain any operation skipped.
- [ ] Toggle Beauty, Symmetric and Alternate; inspect actual triangle diagonals and UV/normal map seams.
- [ ] Confirm placement and anchoring when one Straight Margin is changed.
- [ ] Save/reopen, inspect the modifier and warnings. Apply only to a disposable copy with Result preview.
- [ ] Confirm any residual limitation with the developer before stable publication.

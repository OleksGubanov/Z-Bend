# TEST23 / G3-75 — Selective in every Preview (30.11.2026)

## Author's feedback and freeze boundary

The author manually tested TEST22 and reports that the modifier works very well. The remaining requested workflow correction is to retain the unchanged part outside Selective in all Preview views, with an Only Selective switch allowing it to be hidden. The author intends to freeze the working project version after this correction and continue independent automated polishing and research, as for Z UV Pack. This is a request to prepare the freeze candidate, not authorization to promote main or publish TEST23. Previously authorized [TEST22 prerelease](https://github.com/OleksGubanov/Z-Bend/releases/tag/v0.1.0-test.22) remains immutable.

## Implementation

R41: a single Advanced / Only Selective Boolean, default OFF, adjacent to Preview, applies to all six modes, including Result. OFF joins the unchanged D02 bypass to each diagnostic stage after restore and Bent Guide Final Position (Result already does so). ON uses only the stage's original selected branch/guide/cutters. The ordinary Preview outputs are still actual Render/Apply outputs; ON also intentionally discards bypass on Apply. No weld; no transforms, cleanup, cuts, or metrics from/to the bypass. The all-False Result stays exact raw pass-through OFF, intentionally empty ON. R32 invalid-stage raw recovery and separate viewport-only Show Bounds remain unchanged, including if Only Selective is ON. All 45 prior socket IDs preserved; 46 public controls. No change to bend, bounds, mapping, margins, supports, slicer or triangulation.

Source commit 759384fe360c7828794e51e628ec0354a963c5cf; SHA256 `7b1caabadd34f47f58db259bc0ade0c6a16f0f8cc8c691fbedc4e2e4621a1ada` (Git blob 4ff960415c4dc3e1fb2e7880596ce3208581d34a). Based on exact TEST22 release b220fedcf19b8b5a72ff561d37e8ada289aae24d, SHA256 479351f68056ce342859d0fb43eb3102185c766a8158deb3ae8fda3e068d633f.

## Local evidence and gate

Official Blender 5.3.0 build 02f0899d78e3, Linux; no Actions. 36/36 host tests pass. Native focused suites on exact TEST23 source:
- [20/20 preview/margin trials](qa/test23-preview-selective.json): 12 mixed-mask view/orientation cases compare both toggle states to TEST22 active geometry; exact outside FACE/POINT/EDGE/CORNER user payload, two UV layers, material/smooth and edge flags, unchanged loose edge/vertex, point clouds, all-False, invalid raw/error, Show Bounds; four margin diagnostics. No bypass enters computations. All old public IDs preserved.
- [10/10 stack](qa/test23-selective-stack.json), both orders exact and all anchors.
- [57/57 Final Position](qa/test23-final-position.json), including guides, markers, mixed mask and invalid recovery.
- [10/10 slicing cutters](qa/test23-slicing-cutters.json).

The complete previous headless gate was on TEST22, not TEST23. TEST23 currently has 97 focused native records and 36 host tests; full HEADLESS/GUI and 132-case pre.5/TEST17 A/B per baseline remain to be rerun. No new timing claim. Added mandatory exact TEST22 A/B view fixture to local pipeline and an additional pinned reference. Full gate has not been opened; no draft asset or promotion is claimed.

Reproduce the focused suite:
```sh
blender --background --factory-startup --disable-autoexec --threads 3 --python-exit-code 17 --python tests/blender_53_preview_selective.py -- /path/to/exact_TEST22.py /path/to/report.json
```
Full local gate: `python tools/run_local_pipeline.py --mode headless --out NEW_DIR --blender PATH_TO_5.3.0 --pre5 PRE5.py --test17 TEST17.py --test22 TEST22.py --jobs 2 --threads 2`. GUI full mode requires an actual functioning display. No cloud CI.

## Straight Margins question

R33 controls requested **minimum straight reference shoulder length**, not target output angle. The existing capacity max(0, B-A-0.02) is shared proportionally, then Snap if enabled. The retained span may straddle a vertex; continuation tangents do not agree. In the default 90°/8-segment fixture with large requests (100 BU), one side alone retains ~5.625° tangent change against unchanged opposite shoulder; equal margins on both retain ~11.25° at the central vertex; asymmetric 100/60 still retains ~11.25° here. Angle=0° yields exactly 0° in this fixture. A fully straight guide with nonzero original Angle is possible if both active shoulders reference the same retained straight segment, not guaranteed by arbitrary large requests. Do not automatically remove reserve, silently rotate the opposite shoulder, or change R33. A deliberate complete-straight terminal mode would require a separate author-approved rule. No algorithm change for this question in TEST23.

## Next work / freeze

1. Complete full native gate and real scene confirmation of the six Preview modes and the new toggle. No further functional changes to TEST23 without owner decision. Author approval required for publication/promotion; immutable published TEST22 and main/pre.5.
2. Once accepted, freeze exact approved working source and preserve its socket IDs. Keep research experiments in separate impl branches; NEVER modify the frozen software installed in the author's project. No Actions, no paid resources, no limit workaround.
3. Resume local performance research D08: profile FLOAT partition, birth/edge correspondence and paired certification on 1/4/8/16 islands, same inputs and full-result canonical equivalence. Compare with immutable approved baseline and pre.5/TEST17, retain exact geometry/UV/materials/normals/attribute/edge data; do not trade correctness for timing. Investigate redundant evaluation and GN graph layout without changing user-visible semantics. Target 16–32 ms remains aspirational. Record actual evidence, no hidden fallback, no automatic release.

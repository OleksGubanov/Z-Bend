# G3-82 · dev.6 — first ROOT extraction
15 December 2026. Native geometry checkpoint, not a release.

The author explicitly chose the original dev.3 as the behavioral base. The exact library-uploaded source was materialized locally; Git blob 40af22641ded53b043a93439a24ebeab44bf220b equals commit a905543. Reconstructed candidate from that base, not from dev.5. Earlier dev.4/5 internal tool extractions are research references, not automatically included. The dev.4 principle of cutting only on demand is applied here, including Show Bounds.

## Actual changes
- Promote Resolve supports, Build cut plan and Process islands from D06 D10 Support candidate to ROOT, maintaining the existing original-island Repeat transaction, complete-bend recovery and cut-check Bundle.
- Add Display request; Show Bounds is viewport-only, island input gated before expensive cut for Bounds/Bent/Flat/Prepared. Preserve normal Render/Apply route and warning scope.
- D12 Restore selected no longer accepts or joins bypass in the public graph (legacy helper retained for historical tests). Final Position remains selected-only, based on original guide.
- Preview and Output now receives all stage candidates, raw input, bypass and statuses; owns Preview selection, guide markers through unchanged preview helper, Bent-only anchor, Only Selective, exact invalid fallback, Bounds override and diagnostics. Warning nodes remain ROOT for Blender modifier error panel.
- No changes to public 51 IDs/defaults, math, tolerances, Repeat internals, mapping or thickness equations.

## Native direct comparison
Run the exact checked-in test:
```
blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 17 --python tests/blender_53_dev3_root_ab.py -- /path/to/exact-dev3.py z_bend.py /path/to/report.json
```
Blender 5.3.0 02f0899d78e3; 115 cases, three generated mesh fixtures (selected/excluded panels with loose edge/point, box, four-island frame). Six previews, all/mixed/none Selective and Only Selective, Auto/Custom Bounds override, axes, triangulation methods, angles, supports/cleanup, thickness transitions/snap, mapping, margins, mirror, return to defaults. Preview instances realized by an additional QA-only modifier after Z-Bend. Canonical multiset signatures at 7 decimal places for float coordinates/data, oriented faces, edges, UVs, normals, materials and user data, no vertex/edge storage order requirement. All 115 geometry signatures and warning multisets match; 113/115 warning lists match in order. Two 180 degree cases emit identical independent warning messages in reversed order; explicitly recorded (strict list test stopped at one such difference). This is not evidence that list ordering is universally invariant or irrelevant to author; primary failed dependency message unchanged. No performance claim, full 207 historical-case repeat, real asset fixtures and GUI layout remain pending. See [summary](evidence/product/dev6-root-ab.json).

## Manual vs automatic layout
Manual: semantic placement/order of ROOT backbone and raw/bypass paths; decide where guide/math data enters geometry, separate preview/status/control paths; keep Repeat Zone boundaries and per-island transaction; preserve data field scope. Automatic: port anchors, local placement inside algorithm/tool groups, ordered channel capacities, shared source-socket trunks, orthogonal turns, separate crossing zones, occupancy and compaction. Never reorder socket semantics or multi-input occurrences to make a picture prettier. Unused long local parameters may appear close to consumer, but raw/bypass must remain traceable. All final routes follow ORDERED_LAYOUT.md; current candidate still uses legacy Graph.finish layout, not claimed compliant.
A first all-layer prototype calculated 46,260 by 3,530 estimated units, 1,273 crossings and 10,620 segments for ROOT; rejected because it turns every long signal into adjacent permutation stages and destroys compactness. Do not install it into production. Next work is compact manual backbone plus local ordered channels and shared obstacle-aware routing. Do not add an independent universal addon.

Actual tree levels including ROOT: 9 -> 8 (8 -> 7 calls). Target remains <=4, not achieved. ROOT 124 -> 87 nodes, 298 -> 236 links. This checkpoint removes one wrapper from deepest path; further flattening and layout must be separately tested. No Actions; no release/merge/manual QA authorization.

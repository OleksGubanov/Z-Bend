# G3-83 · dev.7 — anchor and island dispatch
15 December 2026. Targeted native geometry checkpoint, not a release.

Based on tested dev.6, with the original dev.3 (a905543f621d6bebc172074f455f963f6f7df28e) still the sole behavioral baseline.

## Changes in the real generator

- Remove the extra slicing-choice tree from the public graph. Select legacy or peel inside Process Islands; keep both existing Repeat algorithms, cleanup and cutters and transaction boundaries. The former helper remains available for historical tests.
- Resolve anchor once from the initial guide and expose the translation at ROOT. Final position applies it to selected geometry only; Preview consumes the same translation for the Bent Guide.
- Bounds display is a visible ROOT producer, feeding the existing Preview and Output selector. Viewport-only Show Bounds and existing invalid fallback are retained.
- Do not duplicate raw Geometry Group Input during ROOT input localization. Local UI-parameter inputs can still move close to consumers. Raw remains one traceable source.
- Same math, topology behavior, public 51 socket IDs and defaults. No new rounding/tolerance.

## Native targeted direct A/B

Exact existing test tests/blender_53_dev3_root_ab.py, Blender 5.3.0 build 02f0899d78e3, 2 threads. All 115 cases match geometry/attributes and warning multisets against exact dev.3. 114/115 warning lists match order; box/angle/180 differs only in order of independent messages. Comparison uses canonical signatures at seven decimal places; it is not universal bitwise proof. Three generated fixture types, no full historical 207-case gate or GUI layout gate. [Evidence](evidence/product/dev7-root-ab.json).

| Metric | dev.3 | dev.6 | dev.7 |
| --- | ---: | ---: | ---: |
| ROOT nodes | 124 | 87 | 88 |
| ROOT links | 298 | 236 | 238 |
| Max tree levels including ROOT | 9 | 8 | 7 |
| Total reachable nodes | 8326 | 8307 | 8306 |
| Total reachable links | 14567 | 14548 | 14530 |

The slight ROOT increase from dev.6 explicitly exposes anchor and bounds producers. Target <=4 levels not achieved.

## Routing integration decision

Manual semantic ROOT backbone, raw and bypass lanes, preview/control separation, order at region boundaries and Repeat scope. Automatic local port adapters, corridor capacity, same-source trunks/taps, order-preserving bends, explicit Cross zones and safe obstacle avoidance. Never merge different nets, change multi-input order, conceal overlaps or turn a valid graph into a routing failure. Existing author rules in ORDERED_LAYOUT.md remain requirements, not optional cosmetics.

Rejected automatic trials:
- Adjacent-layer permutation of whole ROOT: estimated 46,260 x 3,530 units, 1,273 crossings, 10,620 segments.
- Compact sparse occupancy trial: no complete path after three bounded width attempts (last blocked Augmented mapping Item_0).
- Actual Blender realization on Display request, Restore selected and Final position: logical links preserved but 218, 348 and 79 reroutes respectively for 20, 32 and 6 original links. Estimated widths increased from 1925 to 3120, 4685 to 5980 and 1235 to 1840. Not acceptable compactness. No trial router integrated in z_bend.py.

Keep the valid legacy visual placement until a compact verified route is available. Use the already tested channel/branch primitives in limited regions instead of globally routing every long edge through every layer. No claim of layout-rule compliance, performance improvement or manual QA readiness yet. No Actions, no main/release changes.

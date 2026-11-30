# TEST24 / G3-76 — R42, input-only 0.02

Status: focused native PASS; **full gate and manual author acceptance pending**, not a released build.
Branch: `impl/test24-input-reserve`, from immutable TEST23/G3-75.
Source commit: `f3978739474640086ca7c4268fedeb10dd13e2e4`. Git blob: `959d899c1d1d064e50f35905ceb765eb1bde1a19`.
SHA256: `6878bcf050f54850e1e1bbd256bc7f3581867068dcb2191f0764e7fcd9933743`.

## Autoritative correction
Owner 30.11.2026: the 0.02 allowance restricts the conflicting two positive user inputs, never the residual profile or later geometry. If one input is zero no reserve is imposed. Normalize proportionally before Straight endpoint-to-deficit conversion or Freeze allocation. Freeze observes the physically compatible source/occupied length (36A). Snap Straights ranks actual immutable Before stations; Snap Freeze ranks actual After-Margins stations. After normalization, enforce only physical compatibility, non-overlap and represented identities. Snap can leave <0.02, or zero if valid.

The single source constant RESERVE is used only in limit_input_pair. Supports Gap default 0.02 and independent cutter padding unchanged. D06 can generate a single combined A/B station when the entire bend is converted. The unchanged opposite tangent is used for the single active side. D09 accepts exact two-endpoint fully straight collapse and keeps ordinary shoulder/reversal validation. Full Freeze with equal spans maps 1:1 with no fabricated free interval. If both Freeze requests snap to the same interior station, one paired knot carries both roles (2|4), preserving its cut. Unequal spans with one side fully occupied by unsnapped Freeze cannot promise 1:1 for the entire shorter span and simultaneously provide an invertible Fit mapping; the existing explicit invalid/raw path is retained. Do not silently decide a new saturation policy. Discrete fixed-placement Snap still ranks actual feasible pairs.

## Evidence
Actual Blender 5.3.0 build 02f0899d78e3, local host; no Actions. Exact generator hash above.
- 36/36 Python host checks.
- 28/28 public Preview/Result and Selection cases, including both directions full Straight with/without Snap and all four combinations of Snap switches with screenshot settings Freeze (1.02,0), Straight (1.16,0), Manual ON, Width/Bias 0, symmetric Triangulate enabled. Control panel mesh, not owner's window scene.
- 30/30 dedicated R42 D06/D09 cases (full one-sided straightening, all three Snap rules, full equal Freeze with and without Manual/Snap, pair proportional clamp, four combinations of Snap, <0.02 free length, shared full Freeze, fixed Original full Freeze, terminal-to-two-point sections).
- 146 native subcases in six existing generator groups: G06 automatic (30), straight (29), Snap Straights (36), Fit Snap Manual (21), Fit integrated (13), exterior Snap integrated (17). Updated independent oracles only for R42 semantics.
- Total focused Blender cases 204. On the previous TEST23 public diagnostic one-sided residual turn 5.625°, now 0°. Equal conflicting requests can still retain a real turn (11.25° in same test); this is not a forced minimum bend.
- [Machine-readable reports](diagnostics/TEST24_INPUT_RESERVE_NATIVE.json). Regression gate now includes the dedicated suite, checks exact IDs and candidate source/runtime hashes.
- Screenshots show that Freeze and Straight have different input distances. Matching positions is not guaranteed when different requests rank to different actual stations. When they do select the same final station, the mapping must keep that exact station, not offset it by 0.02. Actual project mesh not available; request an isolated .blend if visual discrepancy persists.

## Next
Run complete local native gate using pinned pre.5/TEST17/TEST22 references (preserve unchanged-case A/B; expected differences for R42 must be explicitly scoped). Check Manual/Custom/Original/Snap interactions and all topology/attribute/GUI/layout/performance gates. Do not infer full acceptance from focused tests; no manual delivery or promotion until gate passes, then author's manual confirmation. No Main changes, no CI, no release, no performance promise. The existing freeze-and-polish workflow may continue in separate research branches only following this gate and user approval for freeze.

## Owner acceptance and stable promotion (30.11.2026)
Owner tested TEST24 and explicitly accepted the working result, requested merge into main and release 0.1.0. Historical focused report above remains tied to exact TEST24 hash. The release changes version presentation only; see [release report](RELEASE_0.1.0.md) for verification and remaining limits.

# Z-Bend 0.1.0 — frozen author-accepted release

30.11.2026. The owner tested TEST24, confirmed the working result after manual testing, and explicitly requested merging into `main` and publishing 0.1.0. This is the first stable working release for the current project; do not treat owner acceptance as mathematical certification for all arbitrary or invalid geometry.

## Identity and packaging

- Accepted TEST24: source commit `f3978739474640086ca7c4268fedeb10dd13e2e4`, SHA-256 `6878bcf050f54850e1e1bbd256bc7f3581867068dcb2191f0764e7fcd9933743`.
- Released source: commit `67f36127014c4b856c834dc1ae2d4e79a75bd16e`, git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5` (545888 bytes).
- Stable tag: `v0.1.0`; asset: `z_bend.py`. Target main merge; preserve all existing releases and source histories.
- Blender **5.3.0 build 02f0899d78e3**. Run Script in Text Editor with an active mesh in Object Mode. Each run builds a separate GN modifier. Preview replaces Result for viewport, Render and Apply.
- `VERSION = "0.1.0"`; modifier `Z-Bend [0.1.0]`; root `Z-Bend | 0.1.0`; metadata and error/assembly names are versioned consistently. The internal historical checkpoint G3-76 and legacy TEST_BUILD report alias are retained for traceability and harness compatibility. Assembly status is not a native PASS. Source diff is limited to identity, description and report messages/status: **no geometry graph, algorithm, parameter/default or 46 public RNA input identifier changes**.

## Accepted functionality

R40: perform Final Position on selected geometry only, then join untouched bypass; two independently selected modifiers can be stacked. R41: each Preview joins unchanged bypass by default; Only Selective hides bypass in all output modes (including Result), except the explicit raw-fallback/Bounds contract. Production Cleanup Cut Vertices is the accepted positive-provenance cleanup, no Experimental label.

R42: reserve 0.02 only for the sum of conflicting positive public inputs, scale proportionally before R33 endpoint conversion / Freeze allocation. No forced profile reserve or post-Snap reserve; zero opposite input does not trigger pair normalization. Full straightening and one shared boundary are permitted when physically compatible; preserve exact stored stations, 1:1 Freeze, source data, topology guards and warnings. See [TEST24 evidence](TEST24_INPUT_RESERVE.md), [requirements](REQUIREMENTS.md).

## Verification

Previous exact TEST24: 204 focused native records plus 36 host tests PASS; author tested actual working mesh and accepted. Local release run: 36 host tests, syntax, runtime identity and reference hashes checked. Independent new assembly case confirms all 46 public inputs and stable root/modifier name.

### Release geometry regressive coverage

[Original geometry pipeline](diagnostics/RELEASE_0.1.0_GEOMETRY.json), SHA-256 `57edc5721c16532fdcba05036af362d311adc3f5cfe34f31aad0ce0ed0df4317`. All 26 planned steps finished. 25 PASS and one FAIL (the obsolete editing oracle below); that suite subsequently passed standalone on the same source and corrected fixture. All required geometry step scopes therefore pass across these two runs (not a single all-green pipeline execution). Native reports cover 829 records including 23 historical TEST13 regression/sensitivity records (the two strict cases pass, 11 non-strict observations explicitly remain OBSERVED_DEFECT); do not count those observations as passed production cases.

| Scope | Result |
| --- | --- |
| Host tests | 36/36 |
| Public generator (three shards) | 57/57 |
| A/B pre.5 | 132/132 |
| A/B TEST17 | 132/132 |
| Symmetry / original island isolation | 13/13; 8/8 |
| Cleanup certificates / peel A/B / additional peel | 24/24; 32/32; 5/5 |
| Slicing cutters | 10/10 |
| Historical TEST13 end weld | 2/2 strict; 11 additional observations of defects retained |
| Support errors / architecture / anchors | 19/19; 38/38; 96/96 |
| Editing (R42 corrected rerun) | 115/115 |
| Final Position / Selective stack | 57/57; 10/10 |
| Selective Preview / input reserve | 28/28; 30/30 |

The two 132-case comparisons match final and sliced geometry in shared unchanged scenarios including authored POINT/EDGE/FACE/CORNER payloads, UV layers, normals, flags/materials/warnings, 1/4/8 islands and supported triangulation/placement modes. R40–R42 deliberate changes use separate oracles.

### R42 legacy editing oracle

Original geometry run flagged 12/115 cases, all the `/margins/{-90,90}/reserve` settings with (8,11) endpoint input across six meshes. This was the superseded pre-R42 formula, which reserved 0.02 after subtracting shoulders. The initial result remains in [legacy oracle evidence](diagnostics/RELEASE_0.1.0_EDITING_LEGACY_ORACLE.json).

Independent R42 expectation: L=3.5341371; proportional public lengths (8,11)*(L-0.02)/19 = (1.4796367, 2.0345004). Observed (1.4796366843, 2.0345004656); matches within float tolerance. The updated test calculates the normalized endpoint inputs independently, removes the obsolete post-conversion and post-Snap limitation and retains all original cases, payload, warning, length, and accuracy assertions. **No product code change.** The separate rerun passed 115/115 including save/reopen with two modifiers. Test SHA-256 `00d7864f11d46e11c29f448dc270de40b95ea855e35686488d31c54d9e1dc835`, [rerun](diagnostics/RELEASE_0.1.0_EDITING_R42.json), SHA-256 `22483ead68d81e119dfdb1922a2a1208f5cb7c9689478440be756e0366ec2a82`.

## Release limitations and future work

- Scope: exact author acceptance of TEST24 and version-only promotion, not universal formal V01–V16 certification. GUI layout on a real display and new performance benchmarks were not run. Current project mesh was not provided as an isolated blend; native fixtures are independent building meshes and synthetic cases. Preserve existing warnings/raw recovery. No promise of a 16–32 ms runtime.
- Angle range ±180°, above ±120° not recommended. Exact symmetric degeneracies and arbitrary invalid or sub-EPS geometry retain the approved fail-closed behavior. Unequal source and target full Freeze incompatibility is deliberately not assigned new semantics.
- Keep `main`, `v0.1.0`, source and asset immutable after this release. Future tests may improve separately on `impl/` branches, with paired native A/B against this release, including complete attributes and topology, Modifier Link socket stability, R40/R41/R42 invariants. Author approval required for future promotion.
- GitHub Actions remain disabled. No CI, Actions runs or paid services used. Use [local pipeline](LOCAL_PIPELINE.md) and [optimization roadmap](OPTIMIZATION_ROADMAP.md). Historical end-weld observations are not modern proof.

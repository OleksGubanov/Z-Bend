# G3-40 — finalized Flat Guide: one represented row table, one wire

28.11.2026. Existing R01–R29 unchanged. The approved contract says one finalized Flat Guide must supply base cuts, not a separately sampled grid. D07 previously builds local cut records from the shared mapped guide and knots for each island; the generated root still blocks Flat Guide.

## Isolated native GN implementation
- Actual existing D07 kernel over the complete finite source-coordinate domain, including endpoints and mandatory map knots; optional existing Follow Profile union, no secondary source grid.
- Audit increasing represented X and at least two canonical rows. Invalid input or ordering fails closed.
- Mesh Line with one vertex per canonical row; positions sampled verbatim from this row table, no interpolation or resampling. Copy exact internal source X / reference S / mapping role / guide tag and optional support role. Retain canonical rows as geometry for actual filtering.
- Separate native filter takes only represented complete rows and strict bounds of an original island. Never creates extra cut positions or alters the canonical row values.
- Isolated graph candidates only, not connected to public root, not an acceptance or shipping claim. Existing required R26 path unmodified.

## Native fixture
Eight cases cover ordinary and optimized rows, strict endpoints, zero-span interval, exterior bounds, Follow Profile cases and invalid input. Check actual evaluated wire coordinates, edges, row and wire attributes, filtered source coordinates and comparison against the existing directly restricted D07 plan. Deliberately record one inequivalence: base row X=1 and support X≈1.000004 cluster in the full-domain union, retaining X=1; for an island starting at X=1, filtering excludes that boundary, while the former restricted planner would emit the near-boundary support. This is a diagnostic witness, not permission to silently choose a different support rule. Further work must resolve full-domain versus restricted cluster interpretation under the approved single-guide contract before integration. Existing negative G08 remains a required gate.

## Verification
Host 18/18 PASS and Python syntax check PASS. Native Blender 5.3.0 build 02f0899d78e3: 56/57 categories, new finalized guide category 8/8 PASS. G3-39 evidence archived and verified in the same commit; see IMPLEMENTATION_39. No manual QA, release, main merge or changes to approved public behavior.


## Confirmed evidence
[CI run 46116646067](https://github.com/OleksGubanov/Z-Bend/actions/runs/46116646067), artifact 15251334876, SHA256 80778f087d23299799d3b902912add3804f787a4eb86d982ee905deec8f743e6. Verified ZIP and exact source/fixture hashes. [Generator](diagnostics/results/generator_5_3_0_0a36db0.json), [flat trials](diagnostics/results/finalized_flat_trials_0a36db0.json), [generator gate](diagnostics/results/generator_gate_0a36db0.json), [native gate](diagnostics/results/native_gate_0a36db0.json). G08 repeated large-coordinate FLOAT failure unchanged.

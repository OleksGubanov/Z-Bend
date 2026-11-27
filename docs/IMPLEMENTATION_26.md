# G3-26 — actual mapped reflection witness (experimental D11)

Internal diagnostic. No new product tolerance, quality metric, UI, or Result routing.

Derive a final reflection plane candidate from the actual D09 centerline images of interval endpoints a,b. If those two distinct endpoint coordinates reflect into one another, their midpoint and chord normal necessarily define the plane (a coincident pair is not evidence). Verify this candidate using actual D06 paired mapping D09 deformation at every source mapping knot and inverse mapped guide station inside [a,b], plus both endpoints. Evaluate x and a+b-x using the actual paired field and section table; check source Y=0 and Y=1 at actual Curve Depth. Query rows are diagnostic only.

For each fixed Y the exact mathematical composed function is piecewise affine in source X, with breaks at Mapping knots and inversely mapped guide stations, including the extrapolation endpoints. Reflection of X reflects its breakpoint set; the residual vanishes on the whole interval in exact arithmetic if it vanishes at the union of both sets (the reflected residual is redundant by involution). The two Y samples verify the affine depth coefficients in the mathematical model. Sampled finite float32 residual under an explicit diagnostic distance is not a universal arbitrary-depth bound or adopted product tolerance. This witness covers global symmetry on the relevant interval; failure does NOT imply no partial face correspondence or authorize an unmatched fallback. Independently compare actual post-support face records in both spaces.

Fixtures: actual current Fit snapped pipeline, symmetric and asymmetric Mapping/guide, both Supports modes, one sided Planar, zero angle, invalid upstream. Native reflection plane check against the actual guide endpoint coordinates (Fit maps interval endpoints to guide endpoints); actual face matching against independent exhaustive source/final corner oracle. The actual mesh reference survives all stages, not reconstructed from UV or inverse deformation. Experimental tolerance 1e-5 used only in tests.

## First target evidence — one fixture expectation failure

CI [46063894324](https://github.com/OleksGubanov/Z-Bend/actions/runs/46063894324), tested commit cf135e20e23d8e097942d810aaf92a51860cc865, Blender 5.3.0 build 02f0899d78e3.
Source SHA-256 e01147850fbd2a449b8c25d6fbbb431d446432e113b06ff3c2b551618eea3ac1; fixture SHA-256 007d02f2d0c0314ab5e659ba6e23b08b4c928433fb2566d0d6d8f1082b7145f3.
Artifact 15229846783; verified ZIP SHA-256 7a91ab595d48669f9324e8796dc8bac4af917e4b750abe6c514303d43218c3e8.

- 38/40 generator categories PASS, 18/18 host PASS; unchanged G08 failure plus reflection fixture 7 mismatch.
- Seven out of eight reflection trials PASS: symmetric actual Offset 6/6 corresponding quads, negative Uniform with depth + Planar 8/8, Follow Profile 8/8, one-sided Planar 4/7 (partial), asymmetric Mapping 0/6, asymmetric shoulder 0/6, zero angle 2/2. Maximum symmetric sampled diagnostic residual 2.6656e-7 BU, asymmetric 0.375 and 1.140175 BU.
- Fixture 7 expected an invalid upstream on width=-100 with both freezes active. Actual valid Mapping and geometry demonstrated this fixture is not an invalid-input witness. Retain exact original case as positive regression, add separately a known invalid combination from G3-20 (one-sided Freeze, width=-100) in G3-27. No production code change solely to force this invalid assumption.
- [Report](diagnostics/results/generator_5_3_0_cf135e2.json), [gate](diagnostics/results/generator_gate_cf135e2.json), [probe gate](diagnostics/results/native_gate_cf135e2.json), [all trials including FAIL](diagnostics/results/actual_reflection_trials_cf135e2.json).

## Corrected native regression
G3-27 run 46064466746: 9/9 actual reflection trials PASS. Original width=-100 with both freezes active retained as valid with 6/6 matches; one-freeze width=-100 and bias .2 actually invalid, correctly blocked. Other seven trials retain their results. Maximum sampled symmetric reflection error 2.6656e-7 BU (diagnostic tolerance only). [All corrected trials](diagnostics/results/actual_reflection_trials_03725ff.json).

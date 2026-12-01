# D08 tie-guard design study

## Baseline and safety

- Frozen baseline: 367aacffa24b4267b82b87262c35d538a687687f, tag v0.1.0.
- z_bend.py blob: 1b972f313b8d2697274e28d194aad6d59c8f344c; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5; 545888 bytes.
- Research branch expected head before this checkpoint: f20646f34a012f2dd6c49f6caf7c72f79fd2a5a2, 27 commits ahead and 0 behind the frozen baseline.
- No product source, Geometry Nodes graph, public input, R42 rule, warning, or historical test was changed.

## Static source facts

In build_cut_birth, the selected predecessor EDGE is sampled at each output-edge midpoint. Its index supplies the segment endpoints and EDGE_BIRTH. The graph then computes a_in, b_in, and mid_in; the inherited branch requires both endpoints on the selected segment. The fresh branch requires not mid_in plus both endpoints on the current cut plane.

EDGE_BIRTH is consumed by:
- cleanup_cut_candidate (the exact degree-two, same-positive-cut test);
- build_cut_boundary_agreement (current-step boundary certification);
- the final per-island cut-born seam postcondition.

Therefore a tie guard cannot be limited only to edges that appear likely to be cleanup candidates. It must preserve the birth classification used by paired boundary and final seam checks as well.

## Host-only experiment

Environment: CPython 3.13.5, Linux x86_64. Exact rational squared point-to-finite-segment distance is evaluated after binary32 quantization. The deterministic nearest resolver chooses the lowest index among exact ties. This is a controlled host model, not Blender Sample Nearest.

- 17/17 unit tests PASS.
- 3/3 Python source files compile.
- 5,120 deterministic fixtures, seed 2026120107, 1,024 per category.
- Runner elapsed approximately 3.89 seconds.

| Fixture class | Cases | Result |
|---|---:|---|
| Parallel ties, distinct birth IDs | 1,024 | 1,024 lineage ambiguities |
| Parallel ties, same birth ID | 1,024 | 1,024 ties, but no birth ambiguity |
| Crossing ties, same birth ID | 1,024 | 1,024 branch disagreements (birth vs -1) |
| Unique-nearest controls | 1,024 | 1,024 unique minima |
| Midpoint-away ties | 1,024 | 1,024 branch-invariant fresh outcomes |

Additional findings:
- Five nearest queries at output-edge parameters 0, 1/4, 1/2, 3/4 and 1 did not reveal 2,048/2,048 tested parallel/crossing ties. The selected index stayed 0.
- In 1,024 parallel fixtures, the exact endpoint Lipschitz bound d(mid, segment) + edge_length/2 <= EPS certified endpoint proximity to every tied segment, yet the two segments still carried different birth IDs. Geometry proximity alone cannot certify lineage identity.
- A full exact second-nearest gap oracle detected all 3,072 exact-tie fixtures. This oracle enumerates all candidate segments and is not a proposed GN implementation.
- A blanket any-tie => unknown rule would also reject 1,024 same-birth ties whose outcomes were identical. This is conservative but may suppress valid cleanup/seam provenance.

## A useful branch-specific proof

For a fixed predecessor segment, distance-to-segment is a convex function. Let m=(a+b)/2 be the output-edge midpoint. If both endpoints satisfy dist(a,S)<=EPS and dist(b,S)<=EPS, convexity gives:

dist(m,S) <= (dist(a,S)+dist(b,S))/2 <= EPS.

For exact nearest ties, every tied predecessor segment has the same midpoint distance. Consequently, if the selected segment has mid_in == false (midpoint distance greater than EPS), no tied segment can satisfy the inherited branch requiring both endpoints within EPS. The fresh predicate is then independent of which tied predecessor is selected because it uses the same midpoint-away fact and the same current-plane endpoint tests.

This is a mathematical pre-gate candidate, not a native invariant. The graph constructs its midpoint through FLOAT ADD followed by MULTIPLY by 0.5, so the stored midpoint can differ from the exact midpoint of the represented endpoints. The convexity proof does not cover that rounding displacement. Before using this as a native skip gate, derive and evaluate a conservative bound for the actual node order or verify the branch against Blender 5.3.0 adversarial fixtures. Do not change the product based on this host proof.

## Guard alternatives

1. Repeated nearest probes at A / quarter points / midpoint / B: rejected as a certificate. Parallel or crossing ties can return the same first index at every query.
2. Endpoint-distance/Lipschitz bound: proves endpoint proximity, not equal EDGE_BIRTH.
3. Any-tie fail-closed: safe in principle if all ties are enumerated, but same-birth ties can be needlessly downgraded to unknown and may change cleanup/seam validation.
4. Second-nearest distance after excluding the selected edge: detects at least one tie if evaluated with the same metric. Geometry Nodes exposes one nearest index; excluding a different selected edge per output edge appears to require per-element iteration or a different candidate structure. No cheap field-only implementation was established.
5. Midpoint-away pre-gate plus second-nearest only when mid_in: strongest candidate architecture for native feasibility. If a tie is found on the mid_in branch, fail closed to unknown and let existing paired boundary/seam postconditions decide validity. Not implemented or measured.

## Native blocker and next action

The required binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent; /workspace is not mounted. No other Blender version was launched or substituted.

Next native step when the exact build is available:
1. Run the unchanged 40-case 0.1.0 geometry baseline.
2. Capture actual D08 midpoint, selected predecessor index, mid_in, endpoint classifications, EDGE_BIRTH, and downstream boundary/seam results on the same Boolean outputs.
3. Verify whether the mid_in == false branch is tie-invariant under Blender 5.3.0.
4. Prototype a per-output-edge second-nearest witness only behind mid_in == true; compare exact topology, all attributes, warnings and cleanup/seam certificates against 0.1.0.
5. Measure added evaluation cost before considering further work.

No performance target is claimed. No merge, release, promotion, PR or Actions run was performed.

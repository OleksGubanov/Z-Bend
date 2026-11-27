# G3-23 — planar quad common diagonal feasibility (experimental D11)

Internal scope; no new product tolerance, quality metric, or UI. Do not use a diagnostic mask as a complete triangulation plan.

For each actual planar four-corner boundary, compute the oriented polygon area vector by summing two oriented triangle area vectors relative to a corner. Require nonzero area and actual distance from the plane within the explicitly supplied diagnostic planarity tolerance. A diagonal is admissible only when both of its oriented triangle area vectors have strictly positive projection on the oriented unit polygon normal. Under a genuinely planar boundary, opposite sides of their common diagonal form a simple polygon footprint; positive triangles establish valid coverage and winding. Nonplanarity, zero area and unresolved degeneracy remain out of scope, not proof a valid triangulation is absent.

Store the two admissible diagonal bits on FACE. For reciprocal cycle pairs from G3-22, shift parity maps the local diagonal to the corresponding mate diagonal; intersect both masks. For central self-pairs the same diagonal is invariant only when reflection does not swap parity. An invariant mask of zero is not automatically authorization to reroute to Beauty. R105/R106 and R27 still require a complete geometric planner, deterministic tie rules, alternate phase constraints and authorized fallback. Native n-gon plans remain open.

Native fixture candidate: actual mirrored convex/concave/vertical and warped pairs, central swap and invariant convex/concave cases, bow-tie boundaries and triangle. Expected masks authored by geometric endpoint identity, not by the computed face classes. All stages native GN; no extra vertices, no topology changes. Explicit diagnostic tolerance zero only in this fixture; not selected product tolerance.

## Target evidence — confirmed

CI [46061262794](https://github.com/OleksGubanov/Z-Bend/actions/runs/46061262794), tested commit 292f0f8099039e194fa80f090e70c1093396848f, Blender 5.3.0 build 02f0899d78e3.
Source SHA-256 49bfda61a2cd229844b4cd50d220d874b5cc1c57b710eaebf5f94d16b8c602e4; fixture SHA-256 df5c2d6b03f4791c6ec75e0a4698df9c0b713b47cdd5da4223b40b172ab63e47.
Artifact 15228728216, verified ZIP SHA-256 883057117ce09ca93b25eaa00cefa303e4c87b26a71bb8040273a7107faf6424.

- 36/37 generator categories PASS; 18/18 host PASS; G08_axis_repeat scale=100 remains existing FAIL.
- 14/14 diagonal mask FACE outcomes PASS, including nine certified planar quad faces. Mirrored concave pair correctly produces native 0-2 on one face and 1-3 on its mate; central swap has zero invariant mask; central concave has one; nonplanar/degenerate cases not certified.
- Extended reciprocal witness 38/38 FACE outcomes across two runs with different explicit diagnostic distances (19 faces each); tiny dyadic pair has one exact shift and four shifts within 1e-5, correctly rejected as ambiguous.
- [Generator report](diagnostics/results/generator_5_3_0_292f0f8.json), [generator gate](diagnostics/results/generator_gate_292f0f8.json), [native probe gate](diagnostics/results/native_gate_292f0f8.json), [diagonal evidence](diagnostics/results/quad_diagonal_trials_292f0f8.json), [cycle evidence](diagnostics/results/quad_witness_trials_292f0f8.json).

No full symmetry plan, root routing, or product acceptance.

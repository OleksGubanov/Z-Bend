# D08 — POINT/EDGE birth correspondence checkpoint

**Status:** host-only exact-rational oracle; native Blender probe prepared but not run. No product changes.

## Baseline
- Frozen main/tag: 367aacffa24b4267b82b87262c35d538a687687f / v0.1.0.
- Source: z_bend.py, 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5; Git blob 1b972f313b8d2697274e28d194aad6d59c8f344c.
- Reviewed build_cut_birth around source lines 3164–3239.

## Host oracle
- POINT: exact nearest predecessor set within the binary32 value of EPS=1e-6; same birth/station is stable, differing provenance is ambiguous, no nearby point plus current X-plane gives current-cut birth.
- EDGE: both output endpoints must lie on the same predecessor segment within EPS. Reversed endpoint order is accepted. Different ancestor birth IDs remain ambiguous.
- A no-ancestor edge is only a conservative current-cut candidate when both endpoints lie on the current plane and its midpoint has no witness on any predecessor edge.
- Seam certificate requires a unique unordered two-endpoint match across current-birth boundary sets. Cleanup candidate remains exactly two incident edges with the same positive birth ID.
- Stable IDs make the oracle invariant to local index reordering. This is not an emulation of Blender Sample Nearest tie-breaking.

## Results
- 256 deterministic fixtures, seed 2026120114, SHA-256 4950f980193891ba413b5fb10654f8d7ed2e8e49094717d96b2d086bd021ac3e.
- 32/32 unit tests PASS; 4/4 files py_compile PASS; host runner 0.038582 s.
- Classes: 128 INHERIT_STABLE, 64 CURRENT_CUT_CANDIDATE, 64 AMBIGUOUS_POINT_BIRTH; zero expected-class mismatches.
- All 64 generated split-edge fixtures passed index-order and endpoint-orientation permutation checks.

## Important unresolved witness
A long edge is the exact paired ancestor of a short output split piece, but an unrelated short edge has the nearer midpoint. Both center-distance hypotheses select the unrelated edge; finite-segment distance selects the true pair ancestor. This is a host counterexample only, not a Blender observation or an established product defect. Native EDGE-domain Sample Nearest behavior must decide whether it applies.

## Native gate
The exact Blender 5.3.0 build 02f0899d78e3 binary is absent at /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender; /workspace is not mounted. Native probe NOT RUN; no other Blender version substituted. The prepared probe evaluates a reference cube-minus-half-space Boolean with Sample Nearest POINT/EDGE; it is not the private Z-Bend product graph and reports observations only.

Next: run the unchanged 40-case 0.1.0 geometry baseline first when the pinned binary is available; then run the POINT/EDGE probe on the same build and compare actual indices/endpoints to the exact pair oracle before paired cleanup/seam certification.

The full source/test/native-probe package is attached as ZBend_D08_POINT_EDGE_BIRTH_2026-12-01.tar.xz (16,504 bytes, SHA-256 bedd04e62d0a181f690f7c6c8a5734657eb328e4f36615b0c4c21932491ab968). The archive-member SHA256SUMS file is included in the package; the source files are not duplicated as GitHub blobs in this checkpoint.

No changes to z_bend.py, the GN product graph, 46 public IDs, Selective/Only Selective, warnings, R40–R43/R42, main, v0.1.0, release asset, pre.5, TEST17 or historical TEST20/22/23/24. No Actions, CI, release, merge or promotion.

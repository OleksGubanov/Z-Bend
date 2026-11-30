# Z-Bend 0.1.0 — static architecture and node-layout research

Status: source inspection plus host-only static property tests; no Geometry Nodes graph was generated or drawn in this pass.

## Frozen generator observations

The frozen `z_bend.py` contains a deterministic dependency-layout implementation rather than relying on an external node organizer:

- `layout_columns` (around line 180) builds incoming/outgoing adjacency and orders nodes in both directions.
- `layout_centers` (around line 230) aligns linked node centers while reserving space for sockets.
- The generator's layout pass localizes Group Inputs, treats paired Repeat-zone nodes as dependency units, sizes nodes, orders frame lanes, places frames, and assigns deterministic X/Y locations.
- The final validation rejects invalid logical links and rejects a mismatch between the recorded logical routes and actual node-tree links.

These are static source facts. They do not establish that the resulting graph is readable at an actual viewport size.

## Existing layout contract

`docs/GN_LAYOUT.md` explicitly rejects hard node/link count thresholds. Frames and Groups are selected by semantic cohesion and stable producer/consumer boundaries. Actual node footprint, collapsed state, route/body obstruction, frame collisions and usable viewport are measured separately. A large coherent frame may remain intact when no natural semantic split exists; an oversized exception must be documented rather than hidden by arbitrary node-count splitting.

`docs/BUNDLE_CONTRACTS.md` defines stage-qualified semantic schemas and warns that transient vertex indices are not stable geometry identity after topology changes. Layout refactoring must preserve logical socket identity, schema contracts, Repeat pairing, stage dependencies and actual links.

## Existing native GUI gate

`tests/blender_53_layout.py` is a real Blender UI test. It generates the modifier, opens the Geometry Node Editor, waits for actual node dimensions, measures body overlaps, frame collisions and backward links, estimates some route obstructions, and captures editor images. The route-obstruction count is explicitly an estimate because Blender does not expose per-socket draw positions in the tested API. The test also checks the actual 5.3.0 build and generator source SHA.

This gate needs a graphical Blender 5.3.0 process and a working display/GPU backend. The required binary is absent in this runtime, so GUI layout was not run. No claim is made that 0.1.0 passes the visual layout gate.

## Next visual-layout gate

Run the unchanged layout test against exact 0.1.0 at both standard and narrow viewport profiles. Preserve its JSON and screenshots. Require complete group coverage, no node overlaps, no frame collisions, no backwards links, no capture errors, and unchanged logical link/socket identity. Record node/frame/link counts, viewport dimensions, collapsed dimensions, obstructed-link estimates and exceptions per semantic stage. If a layout-only defect is found, isolate the layout candidate from geometry and compare logical graph endpoints before/after; do not treat layout changes as runtime optimization evidence.

## Host-only static property pass (30.11.2026)

A source-derived model of the frozen `layout_columns` and `layout_centers` primitives was tested without importing `bpy`. Final result: 7/7 PASS. The tests cover 5,000 deterministic random DAGs and 1,000 random center-layout cases, checking nonnegative depth, strictly forward dependency edges, exactly one column per node, cycle rejection, deterministic isolated-node behavior and the original 64-unit inter-node clearance after center alignment.

The first harness run had one incorrect expectation for an empty graph: the frozen function returns one empty column (`[[]]`) rather than zero columns. The test expectation was corrected to match the source; no product defect was involved. The final 7/7 run is recorded in `evidence/d08_layout_host.json` and `evidence/d08_layout_host.log`.

This static property pass does **not** close the native GUI gate. Actual Blender node dimensions, collapsed sockets, frames, routes, body overlaps, viewport fit, GPU rendering and screenshots remain untested. Run the unchanged `tests/blender_53_layout.py` at standard and narrow viewport profiles only in the pinned Blender 5.3.0 build.


## Host-only adjacency reuse candidate (30.11.2026)

Frozen source `z_bend.py` uses `layout_columns` (line 180) to build incoming/outgoing adjacency, then `layout_centers` (line 230) rebuilds equivalent upstream/downstream maps from the same edge list. The isolated candidate returns the already-built maps from the column pass and reuses them in the center pass; ordering, depth, pooling equations and the 64 BU clearance rule are unchanged. Product source and all 46 public inputs remain untouched.

Evidence: `research/layout_adjacency_reuse.py`, `tests/test_layout_adjacency_reuse.py`, `research/layout_adjacency_reuse_manifest.json`, `evidence/layout_adjacency_reuse.json`, `evidence/layout_adjacency_reuse.log`.

- CPython 3.13.5: 6/6 tests PASS; 0 FAIL/ERROR/SKIP; compile PASS.
- 1,000 deterministic DAGs: exact columns, depth and center coordinates; candidate adjacency maps also match independently rebuilt edge-derived maps.
- 8 synthetic benchmark graphs; 2 warmup pairs and 11 interleaved pairs per case. Median of per-case paired ratios: 1.057915x; range 0.991836x–1.136942x; 7/8 cases faster, one slightly slower.
- This is a small and inconsistent pure-Python generator-layout kernel result. It is not Blender generation time, Geometry Nodes evaluation, dirty modifier performance, or GUI evidence.

Keep the candidate research-only. It is not promoted because the native Blender 5.3.0 generation comparison and real standard/narrow GUI layout gate are still unavailable. A future native comparison must use the exact frozen 0.1.0 graph and preserve logical socket/link identity.

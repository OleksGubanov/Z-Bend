# Z-Bend 0.1.0 — static architecture and node-layout research

Status: source inspection only; no Geometry Nodes graph was generated or drawn in this pass.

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

# Z-Bend 0.1.0 — static Geometry Nodes layout audit

**Status:** HOST_PASS for the source-level layout model. Blender/native GUI layout: NOT RUN. Product unchanged.

## Frozen reference

- main / v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f
- z_bend.py: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- Git blob: 1b972f313b8d2697274e28d194aad6d59c8f344c
- Source layout code reviewed at lines 180–684.

## Static architecture

The frozen Graph builder records logical node IDs and socket-identifier routes separately from Blender's physical links. finish() lays out the completed dependency graph, checks cycles, localizes distant Group Input links, computes estimated node footprints, places semantic frames, clears estimated wire/body collisions and finally verifies that every logical route corresponds to one valid physical link.

The layout is a custom constrained DAG heuristic, not a full Sugiyama implementation:

1. layout_columns performs topological layering, three slack-reposition sweeps and three neighbor-order passes.
2. layout_centers uses three forward/backward weighted alignment passes with pooled adjacent blocks to preserve per-column node spacing.
3. order_frame_lanes performs up to six adjacent-swap sweeps inside semantic frame lanes.
4. place_frames stacks semantic lanes with a 200-point separation; nodes within a column retain a 64-point gap.
5. clear_wire_lanes estimates wire/body intersections and performs up to four sweeps of dynamic-programming shifts. Each node considers 11 positions at 48-point increments.
6. localize_inputs creates one Group Input copy per source/band for non-multi-input links more than eight dependency columns away; the socket identifier and target socket are retained.

Source heuristics use a 345-point horizontal column pitch, estimated widths of 245 points for group nodes/Group Input and 200 points otherwise, and estimated node height 116 + 25*(visible inputs + visible outputs) + 66*unlinked vector/rotation controls. Wire bodies are approximated as 68% of estimated node height. These are layout inputs, not measurements from Blender's UI.

## Host results

Runtime: CPython 3.13.5, Linux x86_64; standard library only.

- Unit tests: **8/8 PASS**.
- py_compile: **3/3 PASS**.
- 3,000 deterministic random DAGs, up to 128 nodes and 546,031 edges: no negative depth, every edge strictly left-to-right, deterministic replay, and no overlap within a column after center alignment. Layout-output digest: 6b3fca030f534555d25fe5e6934c7bc21e9fd47560b14baff594fabce3d46c92.
- Repeat-zone pair-edge fixtures at 1/2/4/8/12/16/24 zones: all pair edges remain left-to-right.
- Frame-lane order: 1,000 cases preserve node membership.
- Frame placement: 600 cases preserve 64-point intra-band spacing and 200-point inter-lane separation.
- Wire clearance: 1,000 synthetic graphs; estimated blocked links fell from 10,288 to 5,741 (44.197%). This is only the frozen heuristic's synthetic estimate, not a GUI measurement.
- Group Input localization: 12,000 routes; route count remains 12,000, 8,729 non-multi-input routes are rewritten through four copies, 1,091 multi-input routes remain unchanged, and target/socket identifiers remain unchanged.

The runner's internal time was 5.903467 s (process wall time 10.748945 s). The unittest process reported 8 tests in 6.796 s (process wall time 10.937250 s). Neither is Blender evaluation time or product performance.

## Interpretation

The host model found no DAG-depth, center-spacing, frame-lane, or route-conservation violation in the tested synthetic domain. The wire heuristic reduced its own estimated collision count on the generated fixtures. This supports the internal consistency of the ported layout algorithm only.

It does **not** establish that actual Blender nodes fit a real viewport, that collapsed groups are readable, that wires do not visually cross node bodies after Blender's own sizing, or that the layout is good at narrow/large display resolutions. GUI layout remains an open gate.

## Runtime blocker and next step

The required /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. Blender 5.3.0 build 02f0899d78e3 was not launched; no alternate Blender version was used.

When the exact build is available:
1. Run the unchanged 40-case 0.1.0 geometry baseline first.
2. Generate the exact 0.1.0 node tree and record each group's actual node/socket dimensions after Blender has drawn it.
3. Capture full and collapsed semantic frames at normal and narrow editor widths, using a readable zoom rather than fit-all.
4. Compare actual bounding boxes, wire/body intersections, frame readability, group nesting and public socket layout to the static estimates.
5. Keep the existing graph unchanged unless a separately reviewed layout-only candidate improves real viewport readability without changing links, sockets, repeat-zone pairing or geometry.

No product source, GN graph, 46 public input identifiers, warnings, R40–R43, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24 changed. No merge, release, promotion, PR, Actions, CI, cloud or paid compute.

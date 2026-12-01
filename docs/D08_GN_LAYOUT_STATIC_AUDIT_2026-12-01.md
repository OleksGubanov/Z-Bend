# Z-Bend 0.1.0 — static Geometry Nodes layout audit

**Status:** host source-level layout model PASS; actual Blender GUI layout NOT RUN. Product unchanged.

- Baseline: `367aacffa24b4267b82b87262c35d538a687687f`; source SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Archive SHA-256: `b823c795f121090685d437a5397ed3a96122d312b457d15eaaa5e4d9189f0bc4`.
- CPython 3.13.5; 8/8 unit tests, 3/3 compile.
- 3,000 deterministic random DAGs (up to 128 nodes, 546,031 edges): no negative depth, every edge left-to-right, deterministic replay, no intra-column overlap.
- Repeat-zone pair edges at 1/2/4/8/12/16/24 pairs all remain left-to-right.
- Frame lane order: 1,000 cases; frame placement: 600 cases; wire clearance: 1,000 synthetic graphs.
- Estimated blocked links reduced from 10,288 to 5,741 (44.197%). This is the static heuristic's estimate, not a Blender UI measurement.
- Group Input localization: 12,000 routes preserved; 8,729 non-multi-input routes rewritten through four copies; 1,091 multi-input routes unchanged; target/socket identifiers preserved.

The audit ports the frozen source layout heuristics to CPython. It does not instantiate real node sockets or Repeat Zones and does not measure actual node dimensions, collapsed groups, zoom, viewport or visual readability. No geometry, D08, attributes, public inputs or product performance were tested or changed.

Next native step after the exact Blender 5.3.0 build is restored: run the unchanged 40-case geometry baseline, then capture actual node/socket dimensions at normal and narrow editor widths.
# D08 — EDGE-domain nearest semantics discriminator

Status: isolated host-only study plus an unrun Blender 5.3.0 observational probe. No product changes.

The frozen build_cut_birth graph computes the output-edge midpoint, then calls GeometryNodeSampleNearest with EDGE domain on the predecessor geometry. It uses the returned single edge index to sample predecessor endpoints and EDGE_BIRTH, then applies finite-segment on_ancestor tests.

Earlier host tie studies enumerated nearest sets using exact point-to-finite-segment distance. That is a useful geometric relation, but it is not automatically the same metric as a nearest-element query on EDGE domain. The exact 5.3 behavior must be observed rather than assumed.

Host-only result:
- CPython 3.13.5, Linux x86_64.
- 1024 deterministic fixtures, seed 2026120113, six candidate edges per query.
- 6144 candidate edges and 13312 input vertices.
- Fixture digest: 044399881f33ac031328565935391f0a961c8db1a2bb84eb118de1ae485979f1.
- 11/11 unit tests PASS; 5/5 files pass py_compile.
- Host runner: 0.675490 s; not Blender or modifier performance.

| Comparison | Different nearest sets |
|---|---:|
| Exact edge-center vs finite segment | 454/1024 |
| Rounded binary32 edge-center vs finite segment | 486/1024 |
| Exact edge-center vs rounded edge-center | 89/1024 |
| All three models agree | 530/1024 |

Tie counts: exact center 248, rounded center 281, finite segment 55.

The directed fixtures show:
- A long segment passes close to the query but has a distant center; a short segment has the nearer center. Center models choose edge 1; finite-segment distance chooses edge 0.
- Two different segments share an exact center and tie under center distance, while finite-segment distance uniquely selects edge 0.
- At a binary32 halfway midpoint, exact-center distance selects edge 0 while the ADD then SCALE(0.5) rounded-center model ties edges 0 and 1.

The three metrics remain competing host hypotheses. This does not identify Blender behavior or establish a product defect.

Native probe: docs/diagnostics/d08_edge_nearest_domain_blender.py inside the checkpoint archive. It checks Blender 5.3.0 build 02f0899d78e3 and exact 0.1.0 source SHA/size, stores Position on EDGE domain, evaluates Sample Nearest EDGE, and records actual indices and edge positions. It reports OBSERVED or INCOMPLETE only; never PASS.

Required Blender 5.3.0 is unavailable because /workspace is not mounted. Native probe NOT RUN; no substitute Blender used. Do not treat finite-segment nearest ties as a proven Sample Nearest tie oracle until native observations establish the metric. The fixed-predecessor on_ancestor audits remain separate.

Frozen baseline: 367aacffa24b4267b82b87262c35d538a687687f; source SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5; 545888 bytes. No product graph, source, 46 public input identifiers, R40–R43/R42, warnings, release, pre.5, TEST17 or historical TEST20/22/23/24 changed.

# D08 — EDGE-domain nearest semantics discriminator

**Status:** isolated host-only study plus an unrun Blender 5.3.0 observational probe. No product changes.

## Why this check was added

The frozen \`build_cut_birth\` graph computes the output-edge midpoint, then calls \`GeometryNodeSampleNearest\` with \`domain="EDGE"\` on the predecessor geometry. It uses the returned single edge index to sample predecessor endpoints and EDGE_BIRTH, then applies the finite-segment \`on_ancestor\` tests.

Earlier host tie studies enumerated nearest sets using exact point-to-finite-segment distance. That is a useful geometric relation, but it is not automatically the same metric as a nearest-element query on the EDGE domain. The exact 5.3 behavior must be observed rather than assumed. This audit keeps the candidate metrics separate:

1. exact rational distance to the exact midpoint of each binary32-represented edge;
2. distance to a binary32 midpoint formed by \`ADD\` then \`SCALE(0.5)\`;
3. exact rational point-to-finite-segment distance, retained only as a competing hypothesis.

The study does **not** claim which metric Blender uses.

## Host-only fixture set

Baseline: \`367aacffa24b4267b82b87262c35d538a687687f\`, source SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`, 545888 bytes.

- CPython 3.13.5, Linux x86_64, standard library only.
- 1024 deterministic fixtures, seed \`2026120113\`, six candidate edges per query.
- 6144 candidate edges and 13312 input vertices in the proposed single native mesh.
- Fixture digest: \`044399881f33ac031328565935391f0a961c8db1a2bb84eb118de1ae485979f1\`.
- 11/11 unit tests PASS; 5/5 files pass \`py_compile\`.
- Host runner: 0.675490 s. This is not Blender or modifier performance.

| Comparison | Fixtures with different nearest sets |
|---|---:|
| Exact edge-center vs finite segment | 454/1024 |
| Rounded binary32 edge-center vs finite segment | 486/1024 |
| Exact edge-center vs rounded edge-center | 89/1024 |
| All three models agree | 530/1024 |

Tie counts: exact center 248, rounded center 281, finite segment 55.

Directed cases prove the distinction:

- A long segment passes close to the query but has a distant center; a short segment has the nearer center. Center models choose edge 1; finite-segment distance chooses edge 0.
- Two different segments share an exact center and tie under center distance, while finite-segment distance uniquely selects edge 0.
- At a binary32 halfway midpoint, exact-center distance selects edge 0 while the \`ADD -> SCALE(0.5)\` rounded-center model ties edges 0 and 1.

These are deterministic host counterexamples, not Blender observations and not evidence of a product defect.

## Native probe prepared (NOT RUN)

\`docs/diagnostics/d08_edge_nearest_domain_blender.py\`:

- refuses any runtime except Blender 5.3.0 build \`02f0899d78e3\`;
- refuses any \`z_bend.py\` other than the exact frozen source SHA/size;
- creates the deterministic disconnected edge/query mesh;
- stores \`GeometryNodeInputPosition\` on EDGE domain;
- evaluates \`GeometryNodeSampleNearest(domain="EDGE")\` for the query points;
- records the returned indices and EDGE-domain positions;
- compares actual observations with the three host models, without declaring PASS.

Run from the exact 0.1.0 checkout:

\`\`\`sh
blender -b --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 \\
  --python docs/diagnostics/d08_edge_nearest_domain_blender.py -- \\
  --out evidence/d08_edge_nearest_domain_native.json --count 1024 --seed 2026120113
\`\`\`

The probe reports \`OBSERVED\` or \`INCOMPLETE\` only. It does not certify Boolean correspondence, cleanup, seam, topology, UV, attributes, or performance.

## Interpretation and next step

Until the exact native observation exists, do not treat finite-segment nearest ties as a proven oracle for \`Sample Nearest EDGE\`. The fixed-predecessor \`on_ancestor\` arithmetic audits remain separate: they study the segment classifier after a predecessor has already been selected. The next native run must capture both the EDGE-domain position/index behavior and the selected predecessor endpoints/birth IDs on identical Boolean outputs.

Required Blender 5.3.0 build \`02f0899d78e3\` was unavailable in this environment (\`/workspace\` is not mounted and the exact binary path is absent). Native probe NOT RUN. No substitute Blender was used. No changes to \`z_bend.py\`, Geometry Nodes product graph, 46 public input identifiers, R40–R43/R42, warnings, release, pre.5, TEST17 or historical TEST20/22/23/24.

# D08 paired seam certificate — host-only audit

Status: **research finding only; native Blender 5.3.0 verification blocked**.

## Immutable baseline

- Release commit / `main` / `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Research branch: `impl/research-0.1.0-d08-bucket-order`, created directly from the release.
- No product source, release asset, tag, public input, historical TEST, or existing geometry fixture was changed.

## Static audit of the frozen implementation

The following observations are from the exact released source blob above; they are not native test results.

1. `build_cut_birth` (`z_bend.py:3163-3237)) derives point birth from the nearest pre-step POINT and an EPS coordinate witness. It marks a point with the current positive step only when it is not coincident with a predecessor and lies on the current plane; uncertain locations remain `-1`. Edge birth is re-derived from actual output EDGE geometry: the nearest previous EDGE is sampled at the output midpoint, both endpoints are projected onto that same predecessor segment, and only a complete endpoint witness inherits the predecessor's birth. A new edge is marked with the current step only when the midpoint is away from the predecessor segment and both endpoints lie on the current plane. Boolean-interpolated integer provenance is not trusted.
2. `cleanup_cut_candidate` (`z_bend.py:3239-3253)) is a cheap necessary-condition gate: the point must have exactly two incident edges, a positive birth ID, and both incident EDGE birth IDs must equal that point birth ID.
3. `build_cut_boundary_agreement` (`z_bend.py:3528-3568)) extracts current cut-born open boundary edges, requires equal edge counts, then performs nearest-edge midpoint lookup and direct/reversed endpoint checks in both directions. This establishes **bidirectional geometric membership**, but it does not construct an injective edge-ID correspondence or prove a one-to-one matching.
4. `build_peel_pair` (`z_bend.py:3571 onward)) accepts both cleaned halves together only when their seam check passes; otherwise it rechecks the untouched pair and rejects the cut if even the raw pair is incompatible. No product behavior was changed in this audit.

## Host-only exact correspondence oracle

The existing research module `research/d08_seam_certificate.py` uses deterministic Kuhn augmentation to find a perfect matching, then contracts matched right vertices and checks the directed alternating graph for cycles. A cycle means another perfect matching exists. Complexity is O(VE) for the matching and O(V+E) for uniqueness.

New test: [`tests/test_d08_seam_certificate.py`](../tests/test_d08_seam_certificate.py).

- CPython 3.13.5, Linux x86_64.
- `py_compile`: PASS.
- 5/5 host tests PASS; 0 FAIL, ERROR or SKIP.
- 1,440 random square bipartite graphs (sizes 1–6) compared against an independent exhaustive permutation oracle.
- Fixed cases cover empty, forced, unique-but-not-degree-one, impossible, ambiguous, empty-row, duplicate-ID and invalid-index graphs.

Evidence: [`evidence/d08_seam_certificate_host.json`](../evidence/d08_seam_certificate_host.json). Fixture manifest: [`research/d08_seam_certificate_manifest.json`](../research/d08_seam_certificate_manifest.json).

## Constructed counterexample and interpretation

Let A and B be two edge geometries separated by 1 BU, therefore farther apart than EPS=1e-6. Left seam: [A, A, B]. Right seam: [A, B, B]. Both sides have three edges. Every left edge has a geometric match on the right, and every right edge has a geometric match on the left. The adjacency matrix is `[[0], [0], [1, 2]]`; no perfect matching exists.

This is a theoretical false-acceptance class for duplicated or overlapping seam edges. It is **not** evidence that a released Boolean fixture failed, and it does not establish that the source mesh or supported workflows contain this topology.

A strict unique-matching certificate also rejects an exactly duplicated multiset when several identity pairings are geometrically indistinguishable. That may be the correct fail-closed behavior when edge identity or per-edge payload must be preserved, but it may be stricter than geometric multiset equality. The policy must not be changed without the owner's decision.

## Open owner decision

For any future product-level seam certificate, should acceptance require:

- a unique one-to-one EDGE correspondence (reject ambiguous duplicate geometry), or
- equality of edge multiplicities with any valid perfect matching (allow multiple equivalent pairings)?

Until this is decided and validated against actual Blender Boolean output, keep the 0.1.0 predicate unchanged. Continue independent research only; do not silently promote the strict oracle into product code.

## Native blocker and next concrete step

The exact `Blender 5.3.0 build 02f0899d78e3` binary is absent at `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`; `/workspace` is not mounted. No other Blender version was used.

When the pinned binary is available:

1. Verify version and build hash.
2. Run the unchanged 40-case geometry baseline against exact 0.1.0 first.
3. Feed actual FLOAT Boolean output into the existing membership check and the unique-bijection oracle.
4. Add native duplicate/overlap and near-coincident seam fixtures; capture actual POINT/EDGE birth IDs and test cleanup acceptance on both halves.
5. Compare coordinates, topology, UVs, normals, materials, sharp/seam flags, arbitrary attributes, warnings, and original island boundaries before considering any candidate change.

Native FLOAT partition, POINT/EDGE birth correspondence, paired cleanup/seam certification on Boolean output, island accumulator, native 1/4/8/16 timing and GUI layout remain **NOT RUN**. No V01–V16 certification or product preservation claim is made.

## Workflow / repository safety

Immediately before this document write, main and target workflow blobs matched:

- `.github/workflows/blender-5_3-native.yml`: `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`; PR targets do not include this branch).
- `.github/workflows/nightly-local-runtime.yml`: `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (push restricted to the QA stabilization branch).
- `.github/workflows/test20-symmetry.yml`: `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR target is the separate TEST17 branch).

No workflow was modified, no PR was created, and no Actions workflow was invoked. All commits use `[skip ci]`. No paid or cloud compute was used.

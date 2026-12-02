# D08 — immutable incidence index and independent actual-after witness

**Date:** 2026-12-02. **Status:** isolated host-only reference prototype; no product integration.

## Work completed
Built a separate CPython reference model for the two defects reproduced in the prior D08 source audit:
1. mutable incidence containers could be changed without invalidating a stored digest;
2. a delta could validate an incomplete predicted state using an after-digest derived from that same incomplete state.

The prototype uses frozen V/E/F records and tuple-only index views, exact endpoint-aware edge identity, and a delta with no `after_digest`. Applying a delta requires an independently scanned `actual_after_mesh`; the predicted V/E/F state must match that scan exactly. Same-ID EDGE endpoint rebind is represented as exact removal plus addition. POINT cleanup correspondence is accepted only for a positive birth ID with exactly two incident EDGE IDs whose birth IDs both match.

## Host results
- CPython 3.13.5, Linux x86_64.
- **21/21 unit tests PASS** under each PYTHONHASHSEED 0, 1, 42, 12345: 84 successful executions, zero failures/errors/skips.
- **3/3 py_compile PASS**.
- 1/4/8/16 islands × 1/4/8/16 mutation rounds × 16 seeds/cell: **256 sequences, 1,856 delta applications**.
- Zero mismatches against fresh actual-state V/E/F scans; zero exact birth-pair mismatches.
- Canonical manifest identical under all four hash seeds; decompressed SHA-256 `dd7345e23b09f30300ae7066d85d48a362ed36733d69e0b6a9091a65527e7fad`.

## Important limitation
This is a correctness oracle, not an optimization: it performs a full O(V+E+F) scan after every mutation. It does not prove Blender mesh provenance cryptographically; a native adapter must read the actual evaluated Boolean/cleanup output directly. No Blender, Boolean, GN, UV, normals, materials, arbitrary attributes, seam, GUI, or performance test was run.

## Runtime blocker
The required `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Exact Blender 5.3.0 build 02f0899d78e3 is unavailable. The unchanged 40-case 0.1.0 geometry baseline and all native gates remain NOT RUN; no substitute Blender was used.

## Frozen identity and safety
- Pre-write research HEAD: `2c70a29566678361a244c48530af0d92ce3bb799`; exact release merge base, 58 ahead / 0 behind before this pass.
- Frozen main/tag: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released source blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`; source SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes.
- Workflow blobs on main/target match: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push excludes impl/**; nightly is QA-branch/path-only; TEST20 PR trigger targets impl/test17-fast-cleanup. No PR targets this research branch.
- No product source, 46 public socket IDs, R40–R43, pre.5, TEST17, TEST20/22/23/24, or Z UV Pack changed. All writes use [skip ci]. No Actions, CI, paid compute, release, PR, merge, or promotion.

## Next step
Build a native Blender 5.3.0 adapter that reads the evaluated Boolean result directly, then re-run both adversarial cases against the recovered updater. Once the pinned runtime is restored, run the unchanged 40-case 0.1.0 baseline first. Keep the updater isolated until native geometry/attribute/topology A/B passes and author approval is obtained.

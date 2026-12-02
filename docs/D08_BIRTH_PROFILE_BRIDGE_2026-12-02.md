# D08 — frozen birth-profile bridge for native witness probes

Date: 2026-12-02  
Status: isolated host-only research implementation. Blender 5.3.0 native probe NOT RUN. Product source unchanged.

## Frozen baseline

- `main` / `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; 545888 bytes.
- Research branch expected pre-write HEAD: `936d172473a82a92cfa26144f9c82e2d0bdac2d3`.

## Exact 0.1.0 birth profiles

| Probe profile | POINT birth (INT) | EDGE birth (INT) | POINT station (FLOAT) |
|---|---|---|---|
| Slice | `Z_Bend_SliceBirth` | `Z_Bend_EdgeBirth` | `Z_Bend_SliceBirthX` |
| Planar support | `Z_Bend_SupportBirth` | `Z_Bend_EdgeBirth` | `Z_Bend_SupportBirthStation` |

The D08 birth stage stores no persistent POINT/EDGE identity attributes. The bridge therefore configures no fabricated identity fields and uses the witness adapter's array-index keys only within one snapshot. It validates attribute names, domains, data types, lengths, finite station values and agreement with per-element birth records. It certifies only the frozen local predicate: positive POINT birth, exactly two incident EDGE records, both with the same birth. Other valences are rejected as cleanup candidates; no global manifold or seam policy is introduced.

The native runner labels each observation `boolean` or `post_cleanup`; they are separate invocations and separate probe objects. Without stable identity attributes, cross-snapshot EDGE rebind remains uncomparable.

## Host results

- Runtime: CPython 3.13.5.
- 23/23 tests PASS for each `PYTHONHASHSEED` 0, 1, 42 and 12345: **92/92 executions**, zero failures/errors/skips.
- `py_compile`: **3/3 PASS** (bridge, host tests, Blender runner).
- Fixture IDs: BP01–BP23; canonical manifest SHA-256 `3f41faf975e7e9722e3dc38f6c445757f80ba693b62081e5dc1b52ac18e6ee29`.
- Source SHA-256: bridge `4606587b260f8bd033d741152088d6571b8e6527dabefc367e49a0e6b6e9e6dd`; tests `1298f37ee0c744dc7dc9eaed9967d0c408383a2e2f9d3a78248533cc66a66b88`; runner `99438e91dfb04447e1f164418e8b253e2da5bcb39b7f4b4d6876b10fce2a003f`; manifest `abac767b11998496a88c19f3cddd52253e5aa4af8f3cd5c9aa043e53adcb5a02`.
- Source, tests and native runner are tracked as separate repository files; the fixture manifest and machine-readable host evidence are also tracked.

## Native blocker

The current executor has no `/workspace` mount and the required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent/not executable. Blender 5.3.0 build `02f0899d78e3` was not launched. This pass does not claim Blender API compatibility, actual Boolean correspondence, cleanup/seam certification, geometry rerun, GUI layout or performance results.

## Safety and next step

No `z_bend.py`, public socket, R40–R43, main, tag, release asset, pre.5, TEST17, TEST20/22/23/24, workflow, or Z UV Pack change. No Actions, CI, paid compute, PR, release, merge or promotion.

When the exact Blender binary is restored, first run the unchanged 40-case 0.1.0 geometry baseline. Then run separate Slice and Planar-support probes for both Boolean and post-cleanup stages, preserving stage labels and actual build hash. Compare only within-snapshot birth incidence until genuine persistent identity data exists. Keep the owner-only seam/manifold policy unresolved.

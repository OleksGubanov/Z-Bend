# D08 — frozen birth-profile bridge for native witness probes

Date: 2026-12-02  
Status: isolated host-only research implementation. Blender 5.3.0 native probe NOT RUN. Product source unchanged.

## Frozen baseline and source contract

- `main` / `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; 545888 bytes.
- Research branch expected pre-write HEAD: `ece2a24d665c858668ecd62e6910170f288aee93`.

The frozen source stores no persistent mesh POINT/EDGE identity attributes in the D08 birth stage. The adapter therefore uses array indices as keys within one evaluated snapshot. Those indices are not stable across snapshots and cannot establish EDGE-ID rebind.

## Exact 0.1.0 birth profiles

| Probe profile | POINT birth (INT) | EDGE birth (INT) | POINT station (FLOAT) |
|---|---|---|---|
| Slice | `Z_Bend_SliceBirth` | `Z_Bend_EdgeBirth` | `Z_Bend_SliceBirthX` |
| Planar support | `Z_Bend_SupportBirth` | `Z_Bend_EdgeBirth` | `Z_Bend_SupportBirthStation` |

The bridge creates `WitnessConfig` kwargs with no fabricated identity attributes. It validates the configured birth and station attribute names, domains, data types, counts and agreement with the adapter's per-element birth records. It accepts the existing local cleanup predicate only: positive POINT birth, exactly two incident EDGE records, both with the same birth. Other valences are rejected as candidates, not treated as a new global manifold policy.

The native runner labels each observation as `boolean` or `post_cleanup`; they are separate invocations and separate snapshots. With no persistent identities, cross-snapshot EDGE rebind remains explicitly uncomparable.

## Host results

- Runtime: CPython 3.13.5.
- 23/23 unit tests PASS for each `PYTHONHASHSEED` 0, 1, 42 and 12345: **92/92 executions**, zero failures/errors/skips.
- `py_compile`: **3/3 PASS** (bridge, host tests, Blender runner).
- Fixture IDs: BP01–BP23; canonical manifest SHA-256 `3f41faf975e7e9722e3dc38f6c445757f80ba693b62081e5dc1b52ac18e6ee29`.
- Tests exercise both profiles, snapshot-local incidence, stable-ID scope with non-index keys, wrong/missing domains/types, non-finite station, inconsistent payload, loose/isolated points, birth mismatch, over-valence, and explicit probe stages.

### File SHA-256

- `research/d08_birth_profile_bridge.py`: `4606587b260f8bd033d741152088d6571b8e6527dabefc367e49a0e6b6e9e6dd`
- `tests/test_d08_birth_profile_bridge.py`: `6a7cff5a40b136e857b2b6a6d473d281c7601906c6863f1092a76026364a2b43`
- `tests/blender_53_d08_birth_probe.py`: `99438e91dfb04447e1f164418e8b253e2da5bcb39b7f4b4d6876b10fce2a003f`
- `research/d08_birth_profile_fixture_manifest.json`: `abac767b11998496a88c19f3cddd52253e5aa4af8f3cd5c9aa043e53adcb5a02`
- `evidence/d08_birth_profile_host_results.json`: `3b0e2a4c7c2542953ce099e70288e8ac56290bd5ca5fcefce60e6813c7f0e5b3`
- `evidence/d08_birth_profile_host_results.txt`: `44b2e5de3888e9be80178f66859ecbf820ce59b4f9bab002f3b11c9dadadf0e9`

The 8-member package was extracted into a clean directory. All 8 SHA256SUMS entries passed; the extracted test suite reran 92/92 across the four hash seeds, all 3 files compiled, and gzip integrity passed.

## Native blocker

The current executor has no `/workspace` mount and the required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent/not executable. Blender 5.3.0 build `02f0899d78e3` was not launched. This pass does not claim Blender API compatibility, actual Boolean correspondence, cleanup/seam certification, geometry rerun, GUI layout or performance results.

## Safety and next step

No `z_bend.py`, public socket, R40–R43, main, tag, release asset, pre.5, TEST17, TEST20/22/23/24, workflow, or Z UV Pack change. No Actions, CI, paid compute, PR, release, merge or promotion.

When the exact Blender binary is restored, first run the unchanged 40-case 0.1.0 geometry baseline. Then run separate Slice and Planar-support probes for both Boolean and post-cleanup stages, preserving the stage labels and actual build hash. Compare only within-snapshot birth incidence until genuine persistent identity data exists. Keep the owner-only seam/manifold policy unresolved.

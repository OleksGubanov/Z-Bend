# D08 — repeated Boolean-cut birth lineage checkpoint

**Status:** host-only prescribed-topology ledger PASS; native Blender gate NOT RUN. No product changes.

## Frozen baseline and branch

- Baseline main/tag: `367aacffa24b4267b82b87262c35d538a687687f` / `v0.1.0`.
- Released `z_bend.py`: 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; Git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Research branch: `impl/research-0.1.0-d08-f32-birth`; expected head before this checkpoint `d2e09aa63f937a550ee847727d95bfa0c718616d`.
- R40–R43 remain authoritative. R42's 0.02 rule remains input-only proportional normalization of two conflicting positive public requests before conversion/allocation; zero opposite input does not trigger it. No geometry/Snap/Mapping reserve and no new incompatible-Freeze policy.

## Model boundary

The new ledger is an exact-rational host fixture, not a Boolean solver or Geometry Nodes emulator. It starts with four longitudinal source rails and an explicit cross-section loop. Each fixture supplies cut stations and prescribed seam connectivity. Coordinates are rounded to binary32 at the fixture boundary and then treated as exact dyadic Fractions.

The model verifies compositional bookkeeping only:

- repeated cuts split each original rail into contiguous, non-overlapping parameter intervals;
- inherited rail pieces retain their source birth across 1–12 cuts;
- every explicit seam loop retains its creating cut birth and station identity;
- point and paired-edge correspondence are checked against the immediately preceding ledger state;
- old parallel cut seams are not rewritten by later parallel X cuts;
- exact repeated station requests are idempotently reused **inside this fixture model only**;
- distinct stations at or within EPS are retained and flagged as unresolved, not merged by a new product rule;
- ambiguous point and edge ancestry remains explicitly ambiguous;
- coincident geometry across 1/4/8/16 islands remains scoped, with no cross-island edges.

## Host evidence

Runtime: CPython 3.13.5, Linux x86_64, standard library only.

- Combined previous birth-correspondence and new multi-cut suite: **69/69 unit tests PASS**.
- `py_compile`: **6/6 files PASS**.
- Existing single-step birth oracle regression: **256/256 fixtures HOST_PASS**, unchanged digest `4950f980193891ba413b5fb10654f8d7ed2e8e49094717d96b2d086bd021ac3e`.
- Multi-cut fixture matrix: **48 sequences**, four per cut count 1–12; **312 cut events**, **1,248 generated points**, **1,248 new seam edges**, **1,440 final rail pieces**; zero expected-class or lineage mismatches.
- Multi-island coincidence stress: 1/4/8/16 islands; all per-island lineages and seams valid, zero cross-island edges. Scoped point lookup stays stable. Unscoped coincident lookup is deliberately ambiguous when island birth IDs differ.
- Multi-cut fixture digest: `fdeb1e6c92662580a4fe38dcf7d1f3399133f1572ff14fead63647ce4da5c323`.
- Multi-cut runner elapsed `6.388679` seconds. This is host oracle time only, not Blender or modifier performance.

Directed tests also cover exact shared station reuse, EPS/2 and exact-EPS station collisions, a station beyond EPS, point birth ties, duplicate paired-edge ancestors with same/different births, endpoint reversal, seam pairing rejection, and two-edge cleanup candidacy.

## Interpretation limits

- Seam connectivity is explicit fixture input; no Boolean output or face topology was generated.
- The ledger does not emulate Blender Sample Nearest tie-breaking, Boolean attribute interpolation, UV/normals/material transfer, Geometry Nodes evaluation order, or mesh cleanup.
- The exact repeated-station idempotence is a host fixture convention, not a newly approved product semantic.
- Near-EPS station collisions are unresolved diagnostics, not production PASS cases.
- The 1/4/8/16 matrix is a topology-isolation stress test, **not a performance benchmark**.
- No GUI layout, dedicated performance benchmark, V01–V16 certification, or manual QA was performed.

## Native blocker and next step

The required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched, and no other Blender version was substituted.

When the pinned binary is available:

1. Run the unchanged 40-case 0.1.0 geometry baseline first.
2. Run the existing native POINT/EDGE Sample Nearest probe.
3. Extend capture across repeated Boolean cuts: predecessor point/edge indices, endpoints, birth IDs and station values after every step.
4. Compare actual output to this exact host ledger on identical geometry; then run paired cleanup/seam certificates and 1/4/8/16 native island isolation.
5. Only after exact native correspondence is established, profile D08 candidates with warmed interleaved repetitions. Do not infer speed from host oracle timings.

No change to `z_bend.py`, GN product graph, 46 public input IDs, Selective/Only Selective, warnings, R40–R43, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24. No Actions, CI, PR, release, merge or promotion.

## Reproducible package

Attached source/test/evidence package: `ZBend_D08_MULTICUT_BIRTH_2026-12-01.tar.xz`, **26,016 bytes**, SHA-256 `32a5a7c705b4c7ec0dedd2b4fbc78900f0edc4238bbc3a11ddb31044193ea5f6`. All 14 member checksums were verified after extraction. The package is a conversation attachment, not a GitHub release asset.

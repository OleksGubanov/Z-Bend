# Z-Bend 0.1.0 — live research handoff

Status: isolated host-only research checkpoint. A seam-matching kernel and static layout property model have been tested in CPython; native D08 profiling, full geometry rerun and GUI layout remain blocked by the unavailable pinned Blender executable. No product candidate is proposed for manual QA.

## Immutable release identity

- `main`: `367aacffa24b4267b82b87262c35d538a687687f`
- `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`
- `z_bend.py` blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Release asset: `z_bend.py`, 545888 bytes
- Historical `pre.5`, TEST20, TEST22, TEST23 and TEST24 refs were not modified.

## Branch integrity

A previous branch named `impl/research-0.1.0-d08` was inspected but left untouched. Its checkpoint commit `d3446ac18a10070c5f3f8d86718ea966eb964a81` has the frozen main as parent, but its tree is not the frozen release tree: 163 paths are absent and 19 paths differ, including `z_bend.py` (blob `abfba0c40689c9627f5e685a3d5af35d3777c1e1`, 451479 bytes, instead of frozen blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes). It was not used as the candidate base.

A clean independent branch `impl/research-0.1.0-d08-r2` was created directly from exact commit `367aacffa24b4267b82b87262c35d538a687687f`. This branch is research/evidence only. The frozen product source is not edited.

## Requirements and prior evidence

Read on the frozen main: `docs/RELEASE_0.1.0.md`, `AGENTS.md`, `docs/REQUIREMENTS.md` R40–R43, `docs/OPTIMIZATION_ROADMAP.md`, `docs/LOCAL_PIPELINE.md`, plus the D08 source builders and existing handoff.

R42 remains unchanged: 0.02 only normalizes two conflicting positive public inputs before conversion/allocation; if the opposite input is zero, no pair reserve is applied. No reserve is applied to geometry, Snap or Mapping. Preserve actual stations, 1:1 Freeze, shared station, full straightening, validity and non-overlap. Do not invent a policy for incompatible full-Freeze lengths.

The 26 planned geometry scopes passed across two runs, not one single all-green pipeline execution. Corrected editing 115/115; unchanged A/B 132/132 against pre.5 and 132/132 against TEST17; generator 57/57; Final Position 57/57; Selective stack 10/10; Preview 28/28; R42 30/30; host 36/36. The initial 25/1 run had only the obsolete R42 oracle failure, later corrected independently. Eleven historical non-strict TEST13 observations remain `OBSERVED_DEFECT`, not PASS. GUI layout and dedicated performance benchmarks remain open. Do not claim universal V01–V16 certification.

## Work completed in this checkpoint

1. Audited exact D08 source stages and recorded the FLOAT / provenance / cleanup / seam / island critical path in `docs/D08_RESEARCH.md`.
2. Added pure-Python host oracles for POINT and EDGE birth decisions, exact cleanup candidate eligibility, unique one-to-one seam matching, disjoint one-ring batch eligibility, and sticky island accumulation.
3. Added a 40-case fixture manifest: standard/dense sheets × 1/4/8/16 islands × 1/4/8/12/24 cuts. Status remains `PLANNED_NOT_EXECUTED`.
4. Ran CPython 3.13.5 host tests: 47/47 PASS, 0 FAIL, 0 SKIP. `py_compile` PASS.
5. Audited generator layout code and the actual GUI layout harness; documented the remaining GUI gate in `docs/ARCHITECTURE_LAYOUT_RESEARCH.md`.
6. Added an isolated alternating-cycle seam-uniqueness kernel; 8/8 tests and exhaustive 66,066 graph comparisons passed. Synthetic Python graph-kernel timing shows the candidate slower at one edge, then 1.25×–30.41× faster at 4–64 vertices; this is not Blender timing.
7. Added source-derived static layout property tests; 7/7 passed across 5,000 DAGs and 1,000 center-layout cases. The real GUI gate remains open.

Host evidence hashes:

- Fixture manifest: `35b690afd9a0214fe986ac68e589537a48809b78d6785d56a6cde8b1dcc5447c`
- Host test log: `a971d9960fdbcb47d788068bf824e40cce4b006fb30415bee832ae56b5a52c08`
- Host oracle: `81a4ccc1848b7ce27ff3128ab35df2b3960e57d775e5046ee4bd86b8d8887268`
- Host test source: `63bdfbdfc2fd090a10162f549279c78e19238d833a15ec0c850e79457f7c5a35`
- Seam candidate source SHA-256: `9cd770b98014b96fd35a3b815ceefe68157345ceebf9644b0e92e36c35f76f7b` (Git blob `1b211440ec9d515573322555d4e133f2e69d4e06`)
- Seam candidate tests SHA-256: `4c4e816b25128f1b05aeaa4d1823968955c36024784020883de6bee5d4dfb27f` (Git blob `40664b2fef2f36edbaa901c39f509ab3fe1c1fb0`)
- Seam evidence JSON Git blob: `3af1aa8b397e793704a60550b59a0910595b92f2`
- Seam log Git blob: `dc00b8054d00878d3345d772063711f5abff2baf`
- Layout model SHA-256: `8a0c9b124ec8a2a74d0d4085a0693922104223ba577d911b32095a930872ac8e` (Git blob `e5d54e15d5192aa9e990e37304e390a104ddf7e9`)
- Layout tests SHA-256: `39c91d5c0df0d6746cc79b6401926b5e3dd1ad201efdb1d459e70cfc83a37001` (Git blob `d2675844b0fb9f9e1e3cdd7727b219fb2b1e8926`)
- Layout evidence Git blob: `c9af7a9bdf50a2c29c16889d04dae397bb9241ed`
- Layout log Git blob: `978ea8079fb358e41687821bd97f9583d50547b8`

## Runtime blocker

Required executable: `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`.

The path was checked in the available runtime and is absent; `/workspace` is not mounted. No Blender process was started. No 4.3.2 or other substitute was used. Therefore native 40-case D08 matrix, corrected full geometry rerun, whole-root A/B, native timing and GUI layout are all `NOT RUN`. The 40 fixture cases remain planned, not passed.

## Workflow and cost guard

Main workflow triggers were read before writing:

- `blender-5_3-native.yml`: push explicitly ignores `impl/**`; PR triggers target `main` and `qa/blender-5.3-modular-meshes`; manual `workflow_dispatch` exists but was not invoked.
- `nightly-local-runtime.yml`: push only on `qa/nightly-stabilization-5.3` when that workflow file changes.
- `test20-symmetry.yml`: PR target only `impl/test17-fast-cleanup`; manual `workflow_dispatch` exists but was not invoked.

No PR was opened, no Actions workflow was invoked, no release operation was performed, and no download, package install or paid resource was used. New commit message uses `[skip ci]`. Main and target workflow blobs were identical; the native workflow excludes `impl/**` pushes, the nightly workflow is scoped to `qa/nightly-stabilization-5.3`, and TEST20 PR triggers target a different base branch. Existing draft PRs #1–3 and the separate D11 branch were not modified.

## Next concrete step

When the exact local Blender 5.3.0 build `02f0899d78e3` is available: verify version/build first; run the 40-case baseline self-control; record actual Difference/Intersect, birth, cleanup, seam and island timing; then test one isolated optimization candidate at a time against exact 0.1.0. Follow with full 46-socket, Selective/Only Selective, Preview, warning, R42 and corrected geometry gates, then the real GUI layout test. No merge, release, promotion or manual-QA substitution without new explicit owner authorization.

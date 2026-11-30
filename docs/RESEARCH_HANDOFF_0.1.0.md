# Z-Bend 0.1.0 — live research handoff

Status: isolated host-only checkpoint. Native D08 profiling, full geometry rerun and GUI layout are blocked by the unavailable pinned Blender executable. No product candidate is proposed for manual QA.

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

Host evidence hashes:

- Fixture manifest: `46d96960fa91afc7ed41ae4d394793344565ea30db6796b55df8463e1eecd2f8`
- Host test log: `a971d9960fdbcb47d788068bf824e40cce4b006fb30415bee832ae56b5a52c08`
- Host oracle: `81a4ccc1848b7ce27ff3128ab35df2b3960e57d775e5046ee4bd86b8d8887268`
- Host test source: `63bdfbdfc2fd090a10162f549279c78e19238d833a15ec0c850e79457f7c5a35`

## Runtime blocker

Required executable: `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender`.

The path was checked in the available runtime and is absent; `/workspace` is not mounted. No Blender process was started. No 4.3.2 or other substitute was used. Therefore native 40-case D08 matrix, corrected full geometry rerun, whole-root A/B, native timing and GUI layout are all `NOT RUN`. The 40 fixture cases remain planned, not passed.

## Workflow and cost guard

Main workflow triggers were read before writing:

- `blender-5_3-native.yml`: push explicitly ignores `impl/**`; PR triggers target `main` and `qa/blender-5.3-modular-meshes`; manual `workflow_dispatch` exists but was not invoked.
- `nightly-local-runtime.yml`: push only on `qa/nightly-stabilization-5.3` when that workflow file changes.
- `test20-symmetry.yml`: PR target only `impl/test17-fast-cleanup`; manual `workflow_dispatch` exists but was not invoked.

No PR was opened, no Actions workflow was invoked, no release operation was performed, and no download, package install or paid resource was used. New commit message uses `[skip ci]`. The new branch name is covered by the native workflow's `impl/**` push exclusion.

## Next concrete step

When the exact local Blender 5.3.0 build `02f0899d78e3` is available: verify version/build first; run the 40-case baseline self-control; record actual Difference/Intersect, birth, cleanup, seam and island timing; then test one isolated optimization candidate at a time against exact 0.1.0. Follow with full 46-socket, Selective/Only Selective, Preview, warning, R42 and corrected geometry gates, then the real GUI layout test. No merge, release, promotion or manual-QA substitution without new explicit owner authorization.

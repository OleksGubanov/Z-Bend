# Z-Bend 0.1.0 — live research handoff

Status: host-only checkpoint; native work blocked by the missing exact Blender binary. No release candidate, merge or promotion is proposed.

## Immutable refs

- main: 367aacffa24b4267b82b87262c35d538a687687f, rechecked before writing.
- v0.1.0 tag target: 367aacffa24b4267b82b87262c35d538a687687f.
- z_bend.py blob: 1b972f313b8d2697274e28d194aad6d59c8f344c.
- z_bend.py / release asset: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- New branch: impl/research-0.1.0-d08, created directly from 367aacffa24b4267b82b87262c35d538a687687f.
- Existing research/native-algorithms-53 was inspected but left untouched: c65ce2aaab39aa20acc08dd559450a02963f8f4d, divergent, 11 ahead / 136 behind. qa/nightly-stabilization-5.3 and all historical TEST refs were left untouched.

## Contract and historical evidence

Read RELEASE_0.1.0.md, AGENTS.md, REQUIREMENTS.md R40–R43, OPTIMIZATION_ROADMAP.md, LOCAL_PIPELINE.md, and the D08 source builders.

R42 is unchanged: 0.02 only normalizes two conflicting positive public inputs before conversion/allocation; a zero opposite input does not trigger it. No geometric, Snap or Mapping reserve; no new incompatible full-Freeze policy.

The 26 geometry scopes passed across two runs, not one single all-green run. Corrected editing 115/115; unchanged A/B 132/132 against pre.5 and 132/132 against TEST17; generator 57/57; Final Position 57/57; Selective stack 10/10; Preview 28/28; R42 30/30; host 36/36. The initial 25/1 run had only the obsolete R42 oracle failure. Eleven historical non-strict TEST13 observations remain OBSERVED_DEFECT, not PASS. GUI layout and dedicated performance benchmarks remain open. No universal V01–V16 certification.

## Work and results in this pass

- Audited exact D08 builder source lines and recorded the current critical path in docs/D08_RESEARCH.md.
- Prepared conservative host oracles for birth evidence, one-ring batch eligibility, identity maps, paired seam matching and sticky island/instance accumulation.
- Prepared the 40-case fixture manifest at research/d08_fixture_manifest.json: two complexities, 1/4/8/16 islands and 1/4/8/12/24 cuts per island.
- CPython 3.13.5: 36/36 host tests PASS; py_compile PASS. Host evidence does not certify Blender output or performance.
- Required binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent. Native 40-case run, complete corrected geometry rerun, D08 timing and GUI layout were not run.

## Workflow / cost guard

Main workflow triggers were checked before this write:
- blender-5_3-native.yml: push ignores impl/**; PR targets main and qa/blender-5.3-modular-meshes.
- nightly-local-runtime.yml: push only to qa/nightly-stabilization-5.3 and its workflow file.
- test20-symmetry.yml: PR target only impl/test17-fast-cleanup.
No PR or Actions invocation; commit message uses [skip ci]. No downloads, package installs, paid compute, release operations or setting changes.

## Next concrete step

When the exact local Blender 5.3.0 build 02f0899d78e3 becomes available: verify version first; run a baseline self-control over all 40 cases; record actual FLOAT/birth/cleanup/island timings; then implement one isolated candidate at a time and A/B against exact 0.1.0. Follow with whole-root checks for all 46 public socket IDs, Selective/Only Selective, previews, warnings and R42, plus the corrected full geometry rerun and separate GUI layout gate.

No author decision is needed for this host-only preparation. Product source and all frozen refs remain unchanged. Do not merge, promote or publish without new explicit authorization.

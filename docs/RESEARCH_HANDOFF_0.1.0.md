# Z-Bend 0.1.0 research handoff — D08 input provenance

## Baseline and branch

- Frozen main/v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- Exact source: z_bend.py, 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Research branch: impl/research-0.1.0-d08-input-snapshot; its starting commit is the exact frozen baseline. No PR targets it.
- main/tag/release, pre.5, TEST17 and historical TEST20/22/23/24 remain immutable.

## Completed in this pass

- Implementation commit: 9afcce4affa991e53b380a7dcc27d2a5b867f83c (branch update used expected SHA 367aacffa24b4267b82b87262c35d538a687687f).

- Read RELEASE_0.1.0.md, AGENTS.md, REQUIREMENTS.md R40–R43, OPTIMIZATION_ROADMAP.md, LOCAL_PIPELINE.md and current D08 handoff/evidence.
- Added a read-only original-input snapshot runner and host verifier. Four probe objects must have identical full input mesh and object-transform snapshots. The verifier recomputes canonical/topology/geometry/payload hashes and cross-checks paired reports and summary.
- Fixture SHA-256: cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50.
- Host tests: 16/16 per seed 0/1/42/12345 = 64/64; py_compile 4/4. Evidence and exact hashes: D08_INPUT_SNAPSHOT_PROVENANCE_2026-12-02.md, d08_input_snapshot_manifest.json, D08_INPUT_SNAPSHOT_SHA256SUMS.txt and d08_input_snapshot_host_results.json.
- Host result is INPUT_PROVENANCE_PASS only; native geometry remains NOT RUN.

## Runtime blocker

The exact binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is unavailable and /workspace is absent. Blender 5.3.0 build 02f0899d78e3 was not launched. Do not substitute another Blender version or treat host tests as native proof.

## Required next step

1. Verify exact Blender version/build.
2. Run the unchanged 40-case 0.1.0 geometry baseline in a fresh evidence directory.
3. On the same saved four-object .blend, run blender_53_d08_input_snapshot.py, then blender_53_d08_birth_pair.py, then d08_input_snapshot_audit.py as documented in the D08 report.
4. Inspect all four evaluated snapshots. Only after native evidence proceed to FLOAT partition, POINT/EDGE correspondence, paired cleanup/seam certification and native island/performance work.

## Open constraints

- No persistent POINT/EDGE IDs are present in the 0.1.0 birth-stage contract. No cross-snapshot identity is claimed.
- Seam/manifold policy remains an owner decision; do not choose one.
- R42 remains input-only 0.02 normalization for two conflicting positive public inputs before conversion/allocation; no geometric/Snap/Mapping reserve and no new incompatible-Freeze policy.
- No Actions/CI, paid compute, release, merge, promotion, PR, GUI substitute or Z UV Pack work.

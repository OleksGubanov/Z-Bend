# D08 original-input snapshot provenance — 2026-12-02

**Status:** host contract and read-only runner prepared; Blender-native capture NOT RUN. No product changes.

## Frozen baseline

- main and v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- Released z_bend.py: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Independent branch: impl/research-0.1.0-d08-input-snapshot, initially identical to the frozen baseline.
- Fixture: D08-BIRTH-PAIR-01; SHA-256 cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50.

## Work completed

1. Added tests/blender_53_d08_input_snapshot.py, a read-only Blender runner pinned to 5.3.0 build 02f0899d78e3. It snapshots original obj.data plus matrix_world for four distinct Slice/Planar Support × Boolean/post-cleanup probe objects. It requires one named Geometry Nodes modifier per object, verifies all four canonical input hashes are identical, and writes input_object.snapshot.json plus input_object.report.json.
2. Reused unchanged reviewed witness adapter, birth-profile bridge, pair contract, fixture and paired probe runner by their exact Git blob IDs recorded in research/d08_input_snapshot_manifest.json.
3. Added research/d08_input_snapshot_audit.py. It recomputes canonical, topology, geometry and payload digests; checks raw snapshot-file SHA; checks all four object/modifier records; and cross-checks the frozen source, fixture, saved .blend, runtime, pair summary and four paired reports.
4. Audit status is INPUT_PROVENANCE_PASS only. It is not a geometry, seam, cross-snapshot identity or performance certification.

## Host-only results

Environment: CPython 3.13.5, Linux x86_64.

- 16/16 unit tests PASS for each PYTHONHASHSEED 0, 1, 42 and 12345: 64/64 executions.
- 0 failures, 0 errors, 0 skips.
- py_compile: 4/4 PASS for the reused pair contract, new audit, new input runner and host tests. The unchanged paired probe runner is reused by exact Git blob and was not recompiled in this pass.
- Host tests use synthetic snapshot records and a temporary source-file stand-in with a test-only digest override. They do not read or certify the release asset.
- Exact file hashes are recorded in research/D08_INPUT_SNAPSHOT_SHA256SUMS.txt and research/d08_input_snapshot_manifest.json.

## Native blocker and limitations

The prescribed /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is unavailable and /workspace is absent. Blender 5.3.0 build 02f0899d78e3 was not launched. The input capture runner is implemented but not executed.

NOT RUN: unchanged 40-case geometry rerun; actual four-object input capture; Boolean/post-cleanup snapshots; native POINT/EDGE correspondence; paired seam certification; FLOAT partition; native 1/4/8/16-island accumulator/performance; GUI layout.

Cross-snapshot POINT/EDGE identity remains NOT_COMPARABLE; seam/manifold policy remains UNRESOLVED_OWNER_DECISION. No new policy was inferred.

## Exact invocation order when the pinned runtime is restored

Use the same saved .blend, exact z_bend.py, manifest and output directory for all commands. Run the unchanged geometry baseline first.

~~~bash
blender -b probe.blend --python tests/blender_53_d08_input_snapshot.py -- \
  --manifest research/d08_birth_pair_fixture_manifest.json \
  --source z_bend.py --out evidence/d08-pair-run

blender -b probe.blend --python tests/blender_53_d08_birth_pair.py -- \
  --manifest research/d08_birth_pair_fixture_manifest.json \
  --source z_bend.py --out evidence/d08-pair-run

python3 -m research.d08_input_snapshot_audit \
  --manifest research/d08_birth_pair_fixture_manifest.json \
  --out-dir evidence/d08-pair-run --source z_bend.py --blend probe.blend
~~~

The input sidecar runner runs first, the unchanged paired runner second, and the host audit last because it requires the pair summary and four paired reports.

## Safety

No z_bend.py, public input, GN graph, R40–R43 behavior, main, v0.1.0, release asset, pre.5, TEST17, historical TEST20/22/23/24, workflow, PR, release or Z UV Pack content was changed. Commits use [skip ci]; Actions, CI, paid compute, merge and promotion were not used.

Next: restore the exact pinned local Blender 5.3.0 binary, run the unchanged 40-case baseline, then run the sidecar capture, four paired probes and host artifact audit in the order above. Do not infer seam policy or persistent cross-snapshot IDs.

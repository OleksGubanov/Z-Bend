# D08 paired-probe artifact integrity audit — 2026-12-02

**Status:** host-only synthetic verifier PASS; Blender-native execution NOT RUN. No product changes.

## Frozen baseline and scope

- Main/tag v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- Released z_bend.py: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Research parent HEAD before this isolated audit branch: 3a800b862679f5a40e006dc1b35cd6fee558e156; merge base remains exact 0.1.0.
- Scope is only verification of files emitted by the four-object D08 paired probe. No GN graph, mesh, modifier, product source, public socket, or R40–R43 semantics are changed.

## Gap closed

The existing paired report builder checked metadata and SHA-shaped strings, but did not reopen the four snapshot files or recompute their contents. A stale or modified snapshot could therefore remain unobserved if its report still contained a syntactically valid digest.

The new standard-library post-run verifier:

1. Pins the manifest, exact 0.1.0 source and saved .blend by SHA-256.
2. Requires all four exact Slice/Planar-Support × Boolean/post-cleanup report and snapshot filenames; rejects traversal, symlinks, missing files and non-standard JSON constants.
3. Recomputes each snapshot's canonical digest and its topology, geometry and payload digests using the frozen witness canonicalization.
4. Checks the actual POINT/EDGE birth attributes, domain/type/count, dense snapshot-local indices, station values and birth payload agreement.
5. Recomputes the existing two-matching-incident-EDGE birth predicate and compares the complete accepted/rejected certificate with the report.
6. Rebuilds the aggregate-only stage deltas and checks the pair summary against the four independently verified reports/snapshots.
7. Keeps cross-snapshot POINT/EDGE identity NOT_COMPARABLE and the owner-only seam policy UNRESOLVED_OWNER_DECISION.

The output status is deliberately ARTIFACT_INTEGRITY_PASS, not a geometry/native PASS.

## Host-only verification

Environment: CPython 3.13.5, Linux 6.18.64 x86_64, glibc 2.41.

- 9/9 unit tests PASS for each PYTHONHASHSEED 0, 1, 42 and 12345: 36/36 executions.
- 0 failures, 0 errors, 0 skips.
- py_compile: 2/2 PASS.
- Fixtures are synthetic four-snapshot records (3 POINT, 2 EDGE, no FACE/CORNER) used only to exercise the audit contract. They are not Boolean output or product geometry.
- Tamper coverage includes snapshot content/digest, internal payload digest, birth certificate, summary deltas, stable-identity overclaim, wrong source/blend, path traversal, symlinks and non-standard JSON numbers.

Exact hashes are in research/d08_pair_artifact_audit_manifest.json and evidence/d08_pair_artifact_audit_results.json; the full host log is evidence/host_test_runs.txt.

## Explicit limitation

The current four-probe runner records input_object_snapshot_sha256 in each report but does not save the original input snapshot. The audit can confirm that all reports and the summary agree on that digest, but cannot independently recompute it. The result JSON marks this as CONSISTENT_ONLY_NOT_RECOMPUTED_NO_INPUT_SNAPSHOT_FILE; it is not presented as verified provenance.

## Native blocker and next step

The prescribed executable /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. Blender 5.3.0 build 02f0899d78e3 was not launched. The unchanged 40-case geometry rerun, actual Boolean/post-cleanup snapshots, native POINT/EDGE correspondence, paired seam certification, FLOAT partition, 1/4/8/16-island accumulator/performance and GUI layout remain NOT RUN.

Next safe step: extend a separate probe-runner revision to write one immutable input_object.snapshot.json, verify its SHA against all four probe objects, and let this auditor recompute the input digest. Once the exact pinned Blender runtime is restored, run the unchanged 40-case 0.1.0 baseline first; only then run the four native probes. Do not infer seam/manifold policy or cross-snapshot IDs.

No Actions/CI, paid compute, release, merge, promotion or PR was used. Main, tag, release asset, pre.5, TEST17, historical TEST20/22/23/24 and Z UV Pack remain untouched.

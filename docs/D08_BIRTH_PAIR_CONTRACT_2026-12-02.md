# D08 paired Boolean / post-cleanup probe contract

Date: 2026-12-02  
Status: isolated host-only implementation; Blender 5.3.0 native probe NOT RUN.

## Frozen baseline

- Main/tag v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- z_bend.py: 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Work is isolated on impl/research-0.1.0-d08-batch-collapse.

## What was added

- research/d08_birth_pair_contract.py: strict manifest/report validator for four separate probe objects:
  - Slice / Boolean
  - Slice / post-cleanup
  - Planar Support / Boolean
  - Planar Support / post-cleanup
- tests/blender_53_d08_birth_pair.py: pinned-build runner. It verifies the exact source SHA, saved .blend SHA, fixture-manifest SHA, four distinct Blender objects, exactly one GN modifier per probe, identical original mesh+object-transform snapshots, modifier identity, and runtime identity. It writes each full evaluated snapshot separately and records its filename in the report.
- research/d08_birth_pair_fixture_manifest.json: exact four-object fixture manifest.
- tests/test_d08_birth_pair_contract.py: host tests for manifest completeness, object/stage pairing, baseline/source pinning, runtime pinning, per-report hashes, input object snapshot equality, count consistency, safe snapshot paths, and explicit refusal to claim cross-snapshot EDGE rebind.

The runner is read-only: it does not modify node trees, modifiers, objects, meshes, or the frozen source. Stage designation is declarative in the manifest; the supplied .blend must expose the stated stage as each object's final Geometry Nodes modifier output. The runner checks the named final modifier and the single-modifier stack, but does not infer internal node-tree semantics.

## Results

Runtime: CPython 3.13.5 on Linux-6.18.64-x86_64-with-glibc2.41.

- 31/31 host tests PASS for each PYTHONHASHSEED 0, 1, 42 and 12345: 124/124 executions.
- 0 failures, 0 errors, 0 skips.
- py_compile: 3/3 PASS (contract module, host tests, Blender runner).
- The Python environment printed a spreadsheet-runtime warmup warning during subprocess startup; all test processes returned 0 and all unittest summaries were OK. This warning is unrelated to the tested modules.
- A local ZIP packaging round-trip (7,427 bytes) was extracted and its 3 member SHA-256 values verified; the extracted 31-test suite passed. The ZIP itself is not a repository artifact; source files are committed individually.

Fixture manifest SHA-256: cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50.

Source file SHA-256:
- research/d08_birth_pair_contract.py — 498c6d815b0e5fe14f75a17058f0b27139d2f47b61d8e8544b5edd71f2637cb5
- research/d08_birth_pair_fixture_manifest.json — cd064eb3178a93182c22c9356d66da1adf3b7188977bd008f595f45f1ab10b50
- tests/blender_53_d08_birth_pair.py — d5696b5fc8b528537f35142127f9407669dd3d4450f62637247a9b4350a5630f
- tests/test_d08_birth_pair_contract.py — 9b2a964be4537bc852ecb145a3e11f7b8a9a2b6e3818fc7ce256d989d8f0457a

## Evidence limits

- Blender 5.3.0 build 02f0899d78e3 is unavailable at the required path; native execution is NOT_RUN.
- No Boolean output, cleanup output, POINT/EDGE correspondence, seam certification, geometry rerun, GUI, or product performance was measured.
- The summary reports only aggregate stage deltas. Because 0.1.0 stores no persistent POINT/EDGE identity attributes for these birth stages, cross-snapshot edge rebind is explicitly NOT_COMPARABLE.
- The owner-only seam/manifold policy remains unresolved; no policy is selected.
- This is host contract evidence, not Blender API compatibility or geometry PASS.

## Next step

After the exact Blender 5.3.0 build is restored, run the unchanged 40-case 0.1.0 baseline first. Then prepare the saved four-object .blend using this manifest, run the pair runner, and inspect all four full snapshots. Only after native evidence should exact birth correspondence and paired cleanup/seam work continue.

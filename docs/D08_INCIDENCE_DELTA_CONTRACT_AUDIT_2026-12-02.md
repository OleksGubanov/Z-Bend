# D08 — independent EDGE→FACE incidence-delta contract audit

**Status:** host-only independent-oracle PASS; Blender 5.3.0 native gate NOT RUN. Research only. No product source or behavior change.

## Frozen comparison identity

- Baseline `main` / `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; Git blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Runtime: CPython 3.13.5 / Linux x86_64.
- This is an independent second host contract oracle, not the archived D08 delta implementation and not Blender/GN code.

## Contract exercised

- Exact EDGE ID → incident FACE ID set, retaining loose edges with an empty set.
- Exact removed/added EDGE endpoint records and FACE loops, consecutive revisions, and independent before/after SHA-256 witnesses.
- Same-endpoint EDGE ID replacement rebinds existing incidence; changing an EDGE key while old faces still reference it fails closed.
- Changed FACE IDs may be removed and re-added in the same delta.
- Failed or stale deltas leave the immutable input index unchanged.
- Non-manifold multiplicity is represented exactly; no new manifold or face-area rejection rule is introduced.
- Self-edges, repeated face-loop vertices and duplicate endpoint keys are explicitly unsupported rather than partially indexed.

The test oracle independently rebuilds the after-snapshot index to produce the expected witness. In a production integration, that witness must be supplied by an independent post-mutation snapshot/certificate; computing it from the same incomplete delta would not prove completeness.

## Final host results

- Unit tests: **16/16 PASS**, 0 FAIL, 0 ERROR, 0 SKIP.
- `py_compile`: **3/3 PASS** (module, runner, test module).
- Deterministic matrix: **16/16** combinations; 1/4/8/16 islands × 1/4/8/16 mutation rounds.
- Randomized: **256 sequences**, **2,176 deltas applied**, 0 mismatches against an independent full rebuild.
- The first test draft had four test-harness failures caused by an invalid after-snapshot and overly specific expected rejection stages; the fixture/assertions were corrected. Only the final 16/16 run is counted.

Source/test package:
- `research/archives/D08_INCIDENCE_DELTA_CONTRACT_SOURCE_2026-12-02.tar.xz`
- SHA-256: `01e3df7897376797f95a44975860dd2ee74778e77fa1e923d25dc9b96fb3ddfa`
- Companion checksum: `research/archives/D08_INCIDENCE_DELTA_CONTRACT_SOURCE_2026-12-02.tar.xz.sha256`.
- Archive contains source, tests, runner, static/per-fixture manifests, dynamic evidence JSON, final unit/compile logs and SHA256SUMS.

Reproducible command: `PYTHONPATH=. python3 -m unittest -v tests.test_d08_incidence_delta_contract`.

## Limitations and native blocker

This model contains no coordinates, FLOAT Boolean, POINT/EDGE birth interpolation, Sample Nearest, UV, normals, materials, seam/sharp flags, arbitrary Blender attributes, Geometry Nodes or evaluated modifier. It does not prove that the archived delta implementation receives complete changed-domain records from a real collapse.

The exact binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` with build `02f0899d78e3` is absent and `/workspace` is not mounted. No other Blender version is substituted. The unchanged 40-case geometry rerun, native FLOAT partition, real POINT/EDGE birth correspondence, paired cleanup/seam certification, native 1/4/8/16-island accumulator/performance and GUI layout remain NOT RUN.

Post-package verification: the committed archive was extracted in a clean local directory; 16/16 tests and 3/3 py_compile passed again, and regenerated evidence was byte-identical. Git blob SHA-1 `82940d616681849b513f1c46256aa113aa540436` matches the local archive object.

## Next step

Source-audit the archived delta updater against this independent contract, especially changed-domain completeness, EDGE ID rebind and independent after-witness provenance. When the pinned Blender build is available, run the unchanged 40-case 0.1.0 geometry baseline first. Then instrument actual D08 topology mutations and compare the updater against full rebuild and edge-by-edge scan on identical Boolean output. Keep seam/manifold policy separate and pending owner decision.

# Z-Bend 0.1.0 research handoff

## Frozen baseline

- Main/tag: `367aacffa24b4267b82b87262c35d538a687687f`
- Source blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`
- Source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Asset size: 545888 bytes; tag `v0.1.0`
- Main and tag source blob were independently checked equal in this run.

## Current host-only checkpoint — D08 birth arithmetic

Branch: `impl/research-0.1.0-d08-f32-birth`, created directly from the frozen main SHA. Product source and all historical references are unchanged.

- Candidate: `research/d08_float32_birth_audit.py`
- Tests: `tests/test_d08_float32_birth_audit.py`
- Runner: `research/run_d08_float32_birth_audit.py`
- Fixture manifest: `research/d08_float32_birth_audit_manifest.json`
- Evidence: `evidence/d08_float32_birth_audit.json`
- Report: `docs/D08_FLOAT32_BIRTH_AUDIT.md`

Host results, CPython 3.13.5 / Linux x86_64:
- 14/14 unit tests PASS; py_compile 3/3 PASS.
- 120000 edge fixtures: current-graph arithmetic hypothesis 7377 mismatches vs exact64; local-residual candidate 440 mismatches.
- Current hypothesis: 7114 false-positive inherited births / 263 false negatives.
- Candidate: 238 false-positive inherited births / 202 false negatives.
- 120000 point fixtures: 2 false positives / 0 false negatives.
- The candidate reduces model mismatch but still has false positives; it is not safe to promote.

This is not Blender evidence. The model supplies a fixed predecessor index and does not model Sample Nearest selection/ties or the exact Geometry Nodes floating-point evaluation order. The candidate can change birth labels and cleanup topology. No product source, geometry, UV, materials, normals, arbitrary attributes, warnings, 46 public input identifiers or historical TEST20/22/23/24 files were changed.

## Runtime blocker

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not run or substituted. Corrected 40-case geometry rerun, actual FLOAT partition, real POINT/EDGE correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator, dedicated performance measurements and GUI layout remain NOT RUN.

## Workflow and immutability preflight

The three workflows inspected in both main and this exact-main-derived branch are byte-identical:
- `.github/workflows/blender-5_3-native.yml` blob `4f13b96ed6227e347e80a6e243297bb8201df65c`; push ignores `impl/**`, PR only targets main and `qa/blender-5.3-modular-meshes`.
- `.github/workflows/nightly-local-runtime.yml` blob `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`; push is scoped to `qa/nightly-stabilization-5.3`.
- `.github/workflows/test20-symmetry.yml` blob `51f4969774fb5e0775411e9f5f6245fe1e0c1256`; PR only targets `impl/test17-fast-cleanup`.

All commits on this branch use `[skip ci]`; no PR, Actions, CI, runner, cloud service or paid resource was invoked. No merge, release or promotion.

## Next concrete step

When the exact Blender 5.3.0 binary becomes available, run the unchanged 40-case 0.1.0 baseline. Then add native telemetry around the existing D08 birth stage to capture the actual predecessor indices and intermediate arithmetic; compare the frozen graph with the local-residual candidate on identical Boolean outputs. Do not adopt the candidate while any false-positive birth classification or geometry/data difference remains. Continue only with native paired A/B, then proceed to FLOAT partition and island accumulator profiling.


## Exact artifact checksums and commit references

SHA-256:
- Candidate `research/d08_float32_birth_audit.py`: `1980a89fcdf6ad88e06c1975b894472f262bb0653ccb224b3ec114b9ad7872b4`
- Tests `tests/test_d08_float32_birth_audit.py`: `1234807d2e8f7f9920319d2651af04561497abc32f8d64c8aa44d76b2779cf36`
- Runner `research/run_d08_float32_birth_audit.py`: `3db5f30cbe988136165447ea1dc4bdf69fd9b457563a0d7625b9e0eae59d0e26`
- Fixture manifest `research/d08_float32_birth_audit_manifest.json`: `05857a510d0d0049f0e965159f2e8fdcacb7fef8a75a3ba1f0e9bbc15af56968`
- Evidence JSON `evidence/d08_float32_birth_audit.json`: `b4b873c6dc89e72714eaab546beb750f80e843f9c7846f1b0888202fc4002a1e`

Artifact commits:
- Candidate: [c8ce76c](https://github.com/OleksGubanov/Z-Bend/commit/c8ce76c7b4a38dc4eddea43fe54f7baa7d08e914)
- Tests: [f7a5aaa](https://github.com/OleksGubanov/Z-Bend/commit/f7a5aaa957a28b383281c520a8d96be25a779664)
- Runner: [dee66f0](https://github.com/OleksGubanov/Z-Bend/commit/dee66f0b76cf66b36b9a2d691af0e6b17ac2d848)
- Manifest: [e559560](https://github.com/OleksGubanov/Z-Bend/commit/e5595600c790c1aadb75519947614b9faea5b1db)
- Evidence: [40aa24f](https://github.com/OleksGubanov/Z-Bend/commit/40aa24fb861568114fec98341e436c501e5755e3)
- Report: [aed394b](https://github.com/OleksGubanov/Z-Bend/commit/aed394b775ad264412a8b6116be62fc5d8f97e20)

This handoff update is documentation-only. It does not alter the candidate, tests, manifest, evidence, product source or release.


## 2026-12-01 — D08 interval certificate and FLOAT partition local-origin checkpoint

### Baseline and preflight

- Research branch: impl/research-0.1.0-d08-f32-birth, created from the exact frozen 0.1.0 baseline. Expected branch head before this write: e60ba167969b7d86e26b5a2d90ac3a8cc87cc0a8 (9 commits ahead, 0 behind the baseline).
- Verified main and v0.1.0 still resolve to 367aacffa24b4267b82b87262c35d538a687687f. Source blob remains 1b972f313b8d2697274e28d194aad6d59c8f344c; release source SHA-256 remains 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5 (545888 bytes).
- Read the release document, root AGENTS.md, docs/REQUIREMENTS.md R40-R43, optimization roadmap, local pipeline, Blender 5.3 gate and this live handoff. Inspected frozen build_cut_birth and build_axis_cut source; no product source was changed.
- Workflow preflight: the three workflow files in main and target are identical. The native workflow ignores impl/** on push and PR targets are main/qa; the local nightly workflow is scoped to the QA branch; the TEST20 workflow PR target is impl/test17-fast-cleanup. No PR was opened. Three unrelated existing open PRs were left untouched. Every commit from this checkpoint uses [skip ci]; no Actions run or dispatch was invoked.
- No changes to main, tag/release asset, pre.5, TEST17, TEST20/22/23/24, the 46 public input identifiers, R42, or any product warning/geometry behavior. No release, merge, or promotion.

### New host-only studies

1. POINT/EDGE interval certificate — CPython 3.13.5, 13 unit tests. Deterministic runner: 10,000 EDGE birth fixtures, 120,000 POINT proximity fixtures, 31,500 adversarial point-to-segment fixtures. Interval checks: 30,000 EDGE endpoint/midpoint, 120,000 POINT, 31,500 adversarial; zero enclosure misses.
   - Reconstructed closest-point model: 1,414 false positives / 187 false negatives against exact-rational fixed-predecessor oracle.
   - Local residual model: 48 / 47.
   - Cross-product interval certificate: 0 / 1,022. This is intentionally fail-closed but too conservative to replace the frozen classifier; it is not output-equivalent.
   - POINT proximity: current float32 hypothesis 2 false positives / 0 false negatives; conservative upper-bound certificate 0 / 1.
   - Runner time: 26.752198 s. The point test is only the proximity primitive, not the complete same/current-plane/prior-birth rule. Sample Nearest selection/tie-breaking is not modelled.

2. FLOAT partition local-origin diagnostic — CPython 3.13.5, 4 focused tests, 20,000 line-plane fixtures.
   - World interpolation: 1,659 plane residuals greater than EPS.
   - Plane-local X: 107; 1,552 world failures repaired and zero regressions in this fixture set. Maximum residual fell from 88 to 64 BU; 107 failures remain.
   - Inverse-translation round-trip changed 8,559/60,000 sampled original coordinates for plane-local X and 22,712/60,000 for full XYZ. Therefore a global local-origin transform is not lossless and is not a safe product change without provenance-aware restoration.
   - Runner time: 2.273595 s. This is a line-plane arithmetic model, not Blender Boolean evidence.

Combined: 17/17 host unit tests PASS; six Python files compile. No performance benchmark or claim of 16-32 ms was made.

### Artifacts and exact hashes

- Bundle: research/D08_HOST_RESEARCH_BUNDLE.tar.xz, SHA-256 50bd7441b24c2c922be396fee2b4e8ff471fdc776378916f6d474e8a5858f84a.
- Per-file checksums: evidence/D08_HOST_RESEARCH_SHA256SUMS.txt, SHA-256 b14fe4097f0646794f4f3ca8e24db001c644f9866d51c9b8a1f96101f8327edf.
- Detailed reports: docs/D08_FLOAT32_INTERVAL_CERTIFICATE.md and docs/D08_FLOAT_PARTITION_LOCAL_ORIGIN.md, both included in the bundle.
- Summary: docs/D08_HOST_RESEARCH.md.
- The archive contains candidate source, tests, runners, fixture manifests, raw evidence JSONs, README and checksum list.

### Blockers and next action

The exact /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender binary is unavailable and /workspace is absent. No Blender 4.3.2 or other version was used. The corrected 40-case geometry rerun, native Boolean birth correspondence, paired cleanup/seam certification, island accumulator 1/4/8/16, GUI layout and V01-V16 certification remain unrun.

Next: when the exact Blender 5.3.0 build 02f0899d78e3 is available, first run the unchanged 40-case 0.1.0 geometry baseline. Then instrument actual D08 predecessor indices, projection intermediates, midpoint/plane residuals and birth IDs on the same Boolean output. Compare reconstructed, local-residual and cross-interval diagnostics without changing the frozen result. Investigate provenance-selective restoration only after exact POINT/EDGE correspondence is established; validate geometry, topology, UV, materials, normals, all user attributes, warnings, Selective/Only Selective and all 46 public input IDs.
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
- Fixture manifest `research/d08_float32_birth_audit_manifest.json`: `cd142cc3f75cafcb50c8b40f3a733108786874545e164a14ce7265f04ce703f5`
- Evidence JSON `evidence/d08_float32_birth_audit.json`: `bfb6d1301b7f145eadae1dce96201d8b4ff9449e7c64fdcde75942c21a275a0c`

Artifact commits:
- Candidate: [c8ce76c](https://github.com/OleksGubanov/Z-Bend/commit/c8ce76c7b4a38dc4eddea43fe54f7baa7d08e914)
- Tests: [f7a5aaa](https://github.com/OleksGubanov/Z-Bend/commit/f7a5aaa957a28b383281c520a8d96be25a779664)
- Runner: [dee66f0](https://github.com/OleksGubanov/Z-Bend/commit/dee66f0b76cf66b36b9a2d691af0e6b17ac2d848)
- Manifest: [e559560](https://github.com/OleksGubanov/Z-Bend/commit/e5595600c790c1aadb75519947614b9faea5b1db)
- Evidence: [40aa24f](https://github.com/OleksGubanov/Z-Bend/commit/40aa24fb861568114fec98341e436c501e5755e3)
- Report: [aed394b](https://github.com/OleksGubanov/Z-Bend/commit/aed394b775ad264412a8b6116be62fc5d8f97e20)

This handoff update is documentation-only. It does not alter the candidate, tests, manifest, evidence, product source or release.

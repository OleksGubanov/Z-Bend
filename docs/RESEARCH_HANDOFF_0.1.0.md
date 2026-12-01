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

## 2026-12-01 — Exact dyadic D08 birth-proximity oracle checkpoint

### Baseline and safety

- Research branch: impl/research-0.1.0-d08-f32-birth. Expected branch head before this write: 9db8866a0557a3da8c0c72243db1f4db0c467fb3 (16 commits ahead of the frozen baseline, 0 behind).
- main and v0.1.0 remain at 367aacffa24b4267b82b87262c35d538a687687f. The z_bend.py blob remains 1b972f313b8d2697274e28d194aad6d59c8f344c; released source SHA-256 remains 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5 (545888 bytes).
- Re-read the release document, AGENTS.md, requirements R40-R43, roadmap, local pipeline, Blender 5.3 gate and current handoff. The frozen product source was inspected but not edited.
- Workflow preflight from main and target remains byte-identical for all three inspected workflows. All new commits use [skip ci]. No PR, Actions, CI, runner, cloud or paid resource was invoked. Existing unrelated open PRs were not touched. No merge, release or promotion.

### Host-only result

Built an exact fixed-segment point-to-edge proximity oracle for binary32 inputs:

- Convert each finite coordinate and EPS=1e-6 to its exact dyadic integer representation at a common power-of-two scale.
- Use integer dot/cross comparisons and squared distances; no floating projection, division or square root.
- Handle degenerate segments and endpoint projection regions explicitly.
- Add a residual-aware outward binary64 interval certificate using TwoSum/FMA; if the projection region or EPS comparison is ambiguous, fall back to the exact integer oracle.

CPython 3.13.5, Linux x86_64:
- Unit tests: 16/16 PASS; py_compile: 3/3 PASS.
- Exact dyadic oracle vs independent Fraction oracle: 80,000 fixtures, 0 mismatches.
- Directed-rounding enclosure self-check: 600,000 operations, 0 enclosure failures over 200,000 seeded operand pairs.
- Interval filter: 23,054 inside + 55,239 outside certified; 1,707 threshold-ambiguous exact fallbacks; 97.86625% certified; 0 false certificates including hybrid.
- Categories: 25,000 generic; 25,000 threshold-neighbor; 15,000 endpoint/degenerate; 15,000 large-origin/one-ULP.
- Host microbenchmark, 12,000 fixtures x 7 repetitions: Fraction exact median 0.405064 s; dyadic integer exact 0.109754 s; interval+fallback 0.312425 s. Integer oracle 3.69x faster than Fraction; interval hybrid 2.85x slower than integer oracle. These are oracle timings only, not Blender or modifier performance.

The dyadic integer predicate is the preferred host oracle. The interval hybrid is retained only as a certificate experiment; it is not a product or performance candidate. Neither reproduces GeometryNodeSampleNearest selection/ties or Blender's per-node FLOAT evaluation order. The full 80k fixture runner was executed locally; the committed fixture manifest/evidence and 16-test source are retained, but the full runner source was not committed in this checkpoint.

### Committed artifacts and SHA-256

- Candidate research/d08_dyadic_exact_oracle.py — e469d55e73f2fb95a7369c8de6132b8012db42d3017484f4acdae533e11471e8
- Tests tests/test_d08_dyadic_exact_oracle.py — c3f689da66a912df79fde3f2791fd086653ab85d8a20a5e7c48a5edca8caaa18
- Fixture manifest research/d08_dyadic_exact_oracle_manifest.json — 771d2a751231721b599ac3adde3974f72aa623854f0f4f03f1dddeefe876c7bb
- Evidence evidence/d08_dyadic_exact_oracle.json — 6b63878b430f808fdabc9a9f2e08dcdb2a74cfbd9312397b20cd075cacaaba16
- Report docs/D08_DYADIC_EXACT_ORACLE.md — c4152d0f06d0a56afcbbb7d0726444d9405fee41812927d4daa1fd7c3ba2da33
- SHA-256 list evidence/D08_DYADIC_EXACT_ORACLE_SHA256SUMS.txt — a1a6729d023dae35d56ed1860e7c9132fd31df88b12a4317168a44e0b3351d41

Commits:
- Candidate 9d129a3540cd4be0835d94477b509d6edc1995ed
- Tests f765b6f93686a12bc87c528d91fb0c38550198a5
- Manifest 3dff8114795f6be0937c9407a1dccf609f00f244
- Evidence 77a0bf2ef187a53569a7390716d0da6384de130a
- Report 2d95a917a0b8089125689ad2180ad01520cec815
- Checksums 9db8866a0557a3da8c0c72243db1f4db0c467fb3

### Native blocker and next action

The required /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. No Blender 4.3.2 or other substitute was used. The corrected 40-case geometry rerun, actual Boolean birth correspondence, paired cleanup/seam certification, island accumulator 1/4/8/16, dedicated performance benchmarks and GUI layout remain NOT RUN.

Next: when the exact Blender 5.3.0 build 02f0899d78e3 is available, run the unchanged 40-case 0.1.0 baseline first. Then instrument the existing D08 graph to capture the actual predecessor EDGE index and binary32 span/dot/parameter/closest-point/residual values on the same Boolean output. Feed those values into the exact fixed-segment oracle, while keeping Sample Nearest identity/ties as a separate test. Only then continue full POINT/EDGE birth correspondence and paired cleanup/seam certification.

## 2026-12-01 — D08 nearest-predecessor EDGE tie audit

### Frozen baseline, branch and preflight
- Research branch: impl/research-0.1.0-d08-f32-birth. Expected head before this checkpoint: 56a335321e0e538d78a2d464fcee58506854f442 (17 commits ahead, 0 behind); no open PR targets this branch.
- main and v0.1.0 remain at 367aacffa24b4267b82b87262c35d538a687687f. The main and tag z_bend.py both resolve to blob 1b972f313b8d2697274e28d194aad6d59c8f344c; source SHA-256 remains 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5, 545888 bytes.
- Re-read RELEASE_0.1.0.md, root AGENTS.md, REQUIREMENTS R40-R43, OPTIMIZATION_ROADMAP.md, LOCAL_PIPELINE.md, BLENDER_53_TEST_GATE.md, OPEN_QUESTIONS.md, CUT_EDGE_PROVENANCE.md, LOCAL_PEEL_SLICING.md and the current handoff.
- Three inspected workflow blobs remain byte-identical in main and target: native 4f13b96ed6227e347e80a6e243297bb8201df65c, nightly 35617e3d9c406dc9aa77cf5155efbf0183bcef6e, TEST20 51f4969774fb5e0775411e9f5f6245fe1e0c1256. Native push ignores impl/** and PR targets main/qa; nightly push is scoped to qa/nightly-stabilization-5.3; TEST20 PR targets impl/test17-fast-cleanup. All new commits use [skip ci]. No PR, Actions, CI, runner, cloud or paid resource invoked.
- No product source, R42, 46 public IDs, warnings, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24 changed.

### Static D08 finding
- build_cut_birth samples one predecessor EDGE at each output-edge midpoint and reuses that index for both endpoints and midpoint segment tests. Inheritance requires both endpoints within EPS of that one segment; otherwise a new cut birth requires the midpoint to be away from that segment and both endpoints on the current plane; remaining cases are -1.
- There is no multi-edge nearest-tie uniqueness certificate in this stage.
- build_axis_cut uses FLOAT Difference + Intersect, joins partitions, strips Boolean remnants, applies R26 plane-local merge and necessary postconditions.
- build_axis_repeat has a completed-piece instance accumulator for paired peel, realizes before the island end weld; build_island_slicing separately iterates original islands and joins without cross-island welding.
- build_cleanup_one retains topology, incidence, collinearity, seam/sharp, UV and point/corner/edge correspondence plus named-attribute transfer guards.
- Static graph layout uses dependency-DAG columns, neighbor ordering, center alignment, wire clearance and frame placement. GUI display/layout validation remains NOT RUN.

### Host-only exact tie audit
CPython 3.13.5, Linux x86_64:
- 11/11 unit tests PASS; py_compile 3/3 PASS.
- 4,096 deterministic fixtures, seed 2026120112; runner elapsed 0.620374 s.
- Symmetric parallel ties: 1,024/1,024 exact; different birth IDs yield 1,024/1,024 distinct outcomes; same IDs with same endpoint classification remain stable 1,024/1,024.
- Translated crossing fixtures: 931/1,024 retain exact ties after binary32 quantization; all 931 change between inherited ID and -1, including when both tied edges carry the same ID because endpoint containment differs.
- Unique-nearest controls: 2,048/2,048 unique, zero ambiguous outcomes.
- Exact rational squared point-to-segment distance was checked against an independent Fraction reconstruction on 5,000 seeded fixtures within the unit suite.

This is a host mathematical counterexample to uniqueness of a single-index witness, not evidence of Blender Sample Nearest tie ordering. Parallel fixtures are deliberately sub-EPS adversarial geometry, not a frequency estimate for normal meshes. The model does not reproduce Blender node-by-node FLOAT, Boolean topology or Sample Nearest tie resolution. No performance benchmark was run.

### Artifacts
- Candidate research/d08_edge_nearest_tie_audit.py — SHA-256 89e2612f6c57e8681a80cc76d76fc47d77c06ddf5e359e97d59354bdcd84375e
- Runner research/run_d08_edge_nearest_tie_audit.py — d1bce9cf97032c9ae033e8b3339f484930e31d8a4b32d71b685c8ef6e1ed8e9e
- Manifest research/d08_edge_nearest_tie_audit_manifest.json — e83b02e73bc655aa6a75cd4b2313a05d2fafdb491e8a236b6c9f8765b5caaaaf
- Tests tests/test_d08_edge_nearest_tie_audit.py — db0656725a0257b5cc2db047b3e86a67e9f2bb1ef29e020467d6b2a869fc29dd
- Evidence evidence/d08_edge_nearest_tie_audit.json — 8af4898cd6948b9eb29d8577c39157d90cba540c6f92e0d5ce28f4b6920226b2
- Report docs/D08_EDGE_NEAREST_TIE_AUDIT.md — 90cd2f98ee23fd3021d78acb373f516724aa2ac5688bd39dda20f86e3399e613
- SHA list evidence/D08_EDGE_NEAREST_TIE_AUDIT_SHA256SUMS.txt — fac9e9a857a6a1d893d896b15f2988c562d0e82c25c6edeb3cbdd09462aefda8

### Native blocker and next action
The exact binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. No other Blender version was used. The corrected 40-case geometry rerun, actual Boolean birth correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator, dedicated performance benchmarks, GUI layout and universal V01-V16 certification remain NOT RUN.

Next: when the exact Blender 5.3.0 build 02f0899d78e3 is available, run the unchanged 40-case 0.1.0 geometry baseline. Then instrument actual D08 predecessor EDGE indices and test native tied/near-tied candidates on identical Boolean output. Compare the frozen single-index branch with a native fail-closed ambiguity candidate, measuring extra evaluation cost and full attribute/topology equivalence. Only then continue paired cleanup/seam and 1/4/8/16 island benchmarks.
## 2026-12-01 — D08 fail-closed tie-guard design study

### Baseline, documents and preflight
- Research branch expected head before this checkpoint: c7e44e5a5e4726e6ff430628ca4ccbc0460533f4; it was 28 commits ahead and 0 behind the frozen baseline.
- main and v0.1.0 remain at 367aacffa24b4267b82b87262c35d538a687687f. Source blob 1b972f313b8d2697274e28d194aad6d59c8f344c; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5; 545888 bytes.
- Read RELEASE_0.1.0, AGENTS, REQUIREMENTS R40-R43, OPTIMIZATION_ROADMAP, LOCAL_PIPELINE, Blender 5.3 gate and current handoff. Exact document blob IDs are in research/d08_tie_guard_design_manifest.json.
- Three workflow blobs are identical in main and target: blender-5_3-native 4f13b96ed6227e347e80a6e243297bb8201df65c; nightly-local-runtime 35617e3d9c406dc9aa77cf5155efbf0183bcef6e; test20-symmetry 51f4969774fb5e0775411e9f5f6245fe1e0c1256. Native push ignores impl/** and PR target is main/qa; nightly push is scoped to qa/nightly-stabilization-5.3; TEST20 PR target is impl/test17-fast-cleanup. All commits use [skip ci].
- No open PR or open issue targets this research branch. No Actions, CI, runner, cloud or paid resource invoked.

### Static D08 finding
- build_cut_birth samples one predecessor EDGE at each output-edge midpoint, then reuses that index for endpoint and midpoint classification.
- EDGE_BIRTH is consumed by cleanup_cut_candidate, build_cut_boundary_agreement and the final per-island cut-born seam postcondition. A cleanup-only tie guard would not preserve all lineage consumers.
- No product graph or source changed.

### Host-only results
CPython 3.13.5, Linux x86_64:
- 17/17 unit tests PASS; 3/3 Python files compile.
- 5,120 deterministic fixtures, seed 2026120107; 1,024 per category; runner 3.814690 s.
- Parallel exact ties with distinct birth IDs: 1,024/1,024 lineage ambiguity.
- Parallel exact ties with same birth ID: 1,024/1,024 ties but identical inherited outcome.
- Crossing exact ties with same birth ID: 1,024/1,024 branch disagreements (inherited birth vs -1).
- Unique-nearest controls: 1,024/1,024 unique.
- Midpoint-away ties: 1,024/1,024 branch-invariant fresh outcomes in this host fixture set.
- Five nearest probes missed 2,048/2,048 tested parallel/crossing ties. Endpoint Lipschitz bound passed 1,024 parallel cases while birth IDs still differed. Exact all-candidate second-nearest oracle detected 3,072 ties. Blanket tie rejection would also reject 1,024 outcome-equivalent same-birth ties.

### Engineering conclusion
- Repeated nearest probes are not a uniqueness certificate; endpoint proximity cannot certify birth identity.
- In exact arithmetic, if the exact midpoint is farther than EPS from a tied predecessor segment, convexity proves that both endpoints cannot both be within EPS of that segment. The fresh branch is then tie-independent.
- This is not yet a Blender invariant: production midpoint is FLOAT ADD then MULTIPLY by 0.5, so rounding can displace it from the exact endpoint midpoint. Derive a conservative bound for that node order or verify adversarial native fixtures before using the proposed mid_in pre-gate.
- For mid_in true, a certified tie check appears to need a per-output-edge second-nearest witness or explicit candidate enumeration. No cheap field-only implementation was established. Blanket tie-to-unknown may change seam validation and suppress valid equal-birth cases.

### Artifacts and exact SHA-256
- research/d08_tie_guard_design.py — b76f8fb3518b200fe099710261733c84466b19bb67bdca47860ab53eab5c4c35
- tests/test_d08_tie_guard_design.py — aa6cd655586bbd9af58bde1499857e7ef415a059c8ed21363e51373641c76b8f
- research/run_d08_tie_guard_design.py — 38317f425bd75b22d70300aef7988585f49fe335c9fa624cc68059139eed89a1
- research/d08_tie_guard_design_manifest.json — 14355018ca81e0a331b6c511db1a5cf00dea42405ffb29c9bc1a94c349141e56
- evidence/d08_tie_guard_design.json — 97159944acd37e6bcee55a6e49799d0f945a519b10eac66b28152e4685001ed9
- docs/D08_TIE_GUARD_DESIGN.md — 3ef2c8da6d8a1fd6f5398bf9a66e92f755d821094c9b2359e9b7746c6b131ec9
- evidence/D08_TIE_GUARD_DESIGN_SHA256SUMS.txt — contains the six preceding digests. The manifest/evidence JSON were reserialized to the exact committed bytes before these SHA-256 values were finalized.

### Native blocker and next step
The exact /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent and /workspace is not mounted. No substitute Blender was used. The corrected 40-case geometry rerun, actual Boolean birth correspondence, paired cleanup/seam certification, 1/4/8/16 island tests, dedicated performance benchmarks and GUI layout remain NOT RUN.

Next: once exact Blender 5.3.0 is locally available, run the unchanged 40-case baseline, instrument actual midpoint/nearest index/endpoint and seam fields on the same Boolean output, validate the FLOAT midpoint rounding bound, then prototype a second-nearest witness only if native feasibility and cost justify it. Keep the candidate isolated and compare against exact 0.1.0.


## 2026-12-01 — D08 FLOAT midpoint-rounding bound (host-only)

### Baseline and preflight
- Frozen main/tag remain \`367aacffa24b4267b82b87262c35d538a687687f\` / \`v0.1.0\`; source blob \`1b972f313b8d2697274e28d194aad6d59c8f344c\`, SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`, 545888 bytes. Main and tag source blobs were equal.
- Branch head before this checkpoint's first write: \`53a698283f799d82ee55858873bc3e04b63b835d\`; verified identical immediately before writing. Artifact commits are sequential and each write was guarded by an expected-head comparison. Artifact head before this handoff update: \`3dbc980b1fc38e78ed23081121913d9732cc7a17\`.
- Read exact blobs: RELEASE_0.1.0 \`c8ba974e1f1b0e4d1bfcdcbca06efabab5d68cce\`; AGENTS \`b93282ea001a8249f0b56781f28411f31f03b549\`; REQUIREMENTS \`3801b83e6b647e15080abad241bf621d3913cadc\`; roadmap \`fdaea168d03ff338f4b464b0b1dfccc62f717399\`; local pipeline \`22503fe21610d4d8bfab142584b7334ea9726912\`; Blender 5.3 gate \`40a7e3cbbe197bd7cfbbfea89101cf8325346f63\`.
- Three workflows are byte-identical in main and target: native \`4f13b96ed6227e347e80a6e243297bb8201df65c\`, local-runtime \`35617e3d9c406dc9aa77cf5155efbf0183bcef6e\`, TEST20 \`51f4969774fb5e0775411e9f5f6245fe1e0c1256\`. No open PR targets this branch. No Actions, CI, runner, cloud or paid resource invoked. All commits use \`[skip ci]\`.

### Host-only result — exact committed source/tests/runner
- CPython 3.13.5, Linux x86_64.
- 10/10 unit tests PASS; 3/3 py_compile PASS.
- 120,000 random 3D fixtures / 360,000 scalar components; zero midpoint-bound violations.
- 1,077,311 directed scalar pairs checked; 3,177 overflow pairs rejected fail-closed; 1,986 subnormal ADD outputs.
- Maximum observed exact L1 midpoint error / bound: 0.4998606831694562.
- Exact tied-segment fixture with different birth IDs and nonzero midpoint rounding displacement: both away certificates PASS and both modeled outcomes are fresh birth ID 17. Midpoint-on-segment fixture rejected.
- Runner elapsed 16.983138551 s (host arithmetic only, not Blender performance).

### Critical limitation
The proof covers only midpoint construction \`ADD -> SCALE(0.5)\`. It does not bound the \`on_ancestor\` DOT/DIVIDE/clamp/SCALE/ADD/DISTANCE chain that computes \`mid_in\`, nor Sample Nearest tie-breaking or actual Boolean output. It is not a production-safe GN tie guard; no product graph or source changed.

### Artifacts and checksums
- \`research/d08_midpoint_rounding_bound.py\`
- \`tests/test_d08_midpoint_rounding_bound.py\`
- \`research/run_d08_midpoint_rounding_bound.py\`
- \`research/d08_midpoint_rounding_bound_manifest.json\`
- \`evidence/d08_midpoint_rounding_bound.json\`
- \`docs/D08_MIDPOINT_ROUNDING_BOUND.md\`
- \`evidence/D08_MIDPOINT_ROUNDING_BOUND_SHA256SUMS.txt\`

SHA-256 values are recorded in the sums file for the six substantive artifacts. The compact committed source/test/runner were rerun locally after writing; evidence and manifest were refreshed to the exact runner time. Product source, 46 public IDs, R40–R43, warnings, release asset, pre.5 and historical TEST20/22/23/24 remain unchanged.

### Blocker and next step
The required Blender 5.3.0 build \`02f0899d78e3\` is unavailable at the specified path; \`/workspace\` is not mounted. No substitute version was used. Corrected 40-case geometry rerun, native tie verification, paired cleanup/seam certification, 1/4/8/16 islands, dedicated performance and GUI layout remain NOT RUN.

Next: derive a conservative bound for the full \`on_ancestor\` projection/residual chain or reject the pre-gate if a cheap rigorous bound is infeasible. When the exact runtime is available, first run the unchanged 40-case 0.1.0 baseline, then instrument actual midpoint, predecessor index, \`mid_in\`, endpoint classifications, EDGE_BIRTH and downstream seam certificates on identical Boolean outputs. No D08 change before native A/B proves equivalence.


### 2026-12-01 — post-write byte verification correction
- The final committed Python module, tests and runner were executed locally after reproducing their exact committed bytes: 10/10 unit tests PASS, 3/3 py_compile PASS, runner 16.983138551 s.
- Evidence and manifest were normalized to the exact local tested JSON bytes. All seven remote Git blob IDs now match local \`git hash-object\` results; the SHA-256 sums file therefore matches the exact committed bytes of the six listed artifacts.
- Expected branch head immediately before this correction: \`ff78f5a3a6f5bef27724f32368455eb47beb9078\`. Main/tag and product source remain unchanged. No CI or PR was triggered.


### 2026-12-01 — full D08 on_ancestor FLOAT enclosure (host-only)
- Baseline inspected at `z_bend.py` lines 3211–3218; `EPS_MERGE=1e-6` line 34. Main/tag source blob equality rechecked: `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes.
- Added research-only bundle `research/d08_on_ancestor_interval_bundle.tar.xz.b64`, report `docs/D08_ON_ANCESTOR_INTERVAL.md`, manifest `research/d08_on_ancestor_interval_manifest.json`, evidence `evidence/d08_on_ancestor_interval.json`, and `evidence/D08_ON_ANCESTOR_INTERVAL_SHA256SUMS.txt`. Bundle SHA-256 after decode: `30c2c30fb5afdb24eb106534b02224eae30eb4c3eec95507b16dc330be20e193`; base64 file SHA-256: `7742bff493cc84ffcf8ac34f54ebdfa965c2e4398aab10a773e6546500b4e0c5`.
- Host evidence: 11/11 unit tests, 3/3 py_compile, 3000 deterministic fixtures (seed 2026120104), 2435 finite/nondegenerate cases enclosed exact Fraction geometry and all three host FLOAT dot-order traces, zero enclosure failures. Interval: 64 IN / 720 OUT / 2216 AMBIGUOUS. Scalar: 128 IN / 2100 OUT / 6772 AMBIGUOUS across 9000 evaluations. 38 unique exact-IN fixtures had at least one host FLOAT OUT (92 order-evaluations); both conservative guards returned AMBIGUOUS for all. A residual-only one-ULP coordinate margin falsely certified OUT in 16 of those trace evaluations.
- Key counterexample: exact distance 2.7280860619e-7 BU but host trace distances 1.1444091797e-5 / 1.0789593034e-5 / 8.5299225248e-6. This is a synthetic host counterexample, **not Blender 5.3 evidence**. Do not alter D08 from this alone.
- Exact Blender 5.3.0 build 02f0899d78e3 remains unavailable: `/workspace` is not mounted and the required binary path is absent. No substitute Blender, Actions, CI, PR, or runner invoked. Native 40-case rerun, actual GN trace, Sample Nearest tie, paired cleanup/seam, island benchmarks, GUI and performance remain NOT RUN.
- Three inspected workflow blobs match main/research; this research branch is `[skip ci]` and all writes were limited to research/evidence/docs. R40–R43/R42, product, main/tag, release asset, pre.5, TEST17 and historical TEST20/22/23/24 remain unchanged.
- Commits in this checkpoint: `de983682ca082db35ffea4b3845641b03682e4f5` (bundle), `ebd4dfc6c9feb13e1bbf07c6aa93406b7cc4ba49` (report), `2ad778ac82949411869c5fc14f2d3fc7060315e6` (manifest), `60c1bfe1124621e7e5bb362dd7f2d0dfed296cdc` (evidence), `60b58a45b15a25bc4eabffc49739b3726bee78d1` (SHA256SUMS).
- Next: when the exact runtime is available, run the unchanged 40-case 0.1.0 baseline first, then instrument the actual `on_ancestor` values on identical Boolean outputs and verify interval containment before considering any candidate. No product edit, merge, release or promotion.


### 2026-12-01 — exact JSON byte normalization
- Post-write verification found that the first manifest/evidence commits had semantically equivalent JSON but formatting different from the locally tested files, so their local SHA256SUMS entries did not match the remote Git blobs.
- Corrected by replacing both files with the exact locally tested UTF-8 bytes. New manifest blob: `797290786ce2ec96f22f30c9a31001cd8c3c9cdf`; new evidence blob: `0e951829ef2592301edb912995323706e340ee6a`. These now match local Git blob IDs and the recorded SHA-256 entries.
- Bundle, report and SHA256SUMS Git blob IDs were already exact. The tar.xz bundle was decoded locally and all three contained code/test/runner files byte-compared successfully; all seven SHA256SUMS entries pass.
- Normalization commits: `477fe237dfee99dd18a26f3251bf8fcceb72d542` (manifest), `6d81d3333c947f24eedc90bd737fd0807da217a0` (evidence). No product files or workflows changed; no Actions/CI/PR.


### 2026-12-01 — D08 DOT_PRODUCT gamma_5 bound under FMA/reordering (host-only)

#### Baseline and preflight
- Frozen main/tag: `367aacffa24b4267b82b87262c35d538a687687f` / `v0.1.0`; source blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes. Main and tag source blobs matched immediately before this write.
- Research branch expected head: `8ec25c196320d0a921744432ecc9038d25cbb72d` (54 ahead / 0 behind); verified immediately before write. The branch was advanced with a force=false expected-head update.
- Read exact release/requirements/agent/roadmap/pipeline/gate/handoff blobs: RELEASE `c8ba974e1f1b0e4d1bfcdcbca06efabab5d68cce`; AGENTS `b93282ea001a8249f0b56781f28411f31f03b549`; REQUIREMENTS `3801b83e6b647e15080abad241bf621d3913cadc`; roadmap `fdaea168d03ff338f4b464b0b1dfccc62f717399`; pipeline `22503fe21610d4d8bfab142584b7334ea9726912`; Blender gate `40a7e3cbbe197bd7cfbbfea89101cf8325346f63`.
- R42 preserved: 0.02 only normalizes two conflicting positive public inputs before conversion/allocation; zero opposite input does not trigger it; no reserve is applied to geometry/Snap/Mapping. No Freeze incompatibility policy changed.
- Three workflows are byte-identical in main and target: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push ignores `impl/**`; nightly is restricted to `qa/nightly-stabilization-5.3`; TEST20 PR trigger targets only `impl/test17-fast-cleanup`. No open PR targets this research branch.
- Other research branches `impl/research-0.1.0-d08-r2` and `impl/research-0.1.0-d08-bucket-order` were inspected and left untouched.

#### Host-only evidence
- CPython 3.13.5, Linux x86_64, standard library only.
- 7/7 unit tests PASS; 0 failures/errors/skips; 3/3 `py_compile` PASS.
- 25,000 deterministic fixtures, seed `2026120107`, five categories ×5,000: broad exponents, subnormal products, cancellation, mixed scales and tiny outputs.
- 19 dot traces per fixture: all six permutations of left-associated multiply/add, all six permutations of right-associated multiply/add, all six permutations of a rounded product plus two FMA chain steps, and exact rational sum rounded once.
- 22,292 fixtures had finite outputs across all traces; 2,708 overflow fixtures were rejected fail-closed. 423,548 finite trace outputs checked; **zero violations** of `gamma_5 * sum(abs(exact products)) + 5*2^-149`.
- Maximum observed exact dot error / bound: `0.470781234319481`. Subnormal-product category: 4,862/5,000 fixtures had a subnormal rounded product; 2,060 had a subnormal trace output.
- Audit: 13.8067 s; initial runner process 18.2778 s; exact-file replay 18.3192 s with identical counts and zero violations. Host arithmetic time only, not Blender or modifier timing.

#### Artifacts and checksums
- Checkpoint archive: `research/d08_dot_bound_fma_audit_checkpoint.tar.xz`.
- Archive SHA-256: `fec752fc5b54cf306e19801ce70ebe2627505b2f234b6672e07bfae241a333b4`; Git blob: `5b3c4fc6b9f3b0c4bc473350f7d7695751e88d44`.
- Archive contains the executable source/test/runner bundle, fixture manifest, evidence JSON, report and SHA256SUMS. Inner source bundle SHA-256: `39c2f6778069413edceba1c359bdf8bbdf11ec612376334a5639c4d0ba0b6554`.
- Source SHA-256 `723f37681c2bb53b3e2e40bafd3c37619e3deeab810f733bf5bfde4418b0526d`; tests `7dc9501721750dba621c3a17d7e281d724fd767afc0819ccdabd38c9776feb4e`; runner `aeee7a50441c961643617d36221fc42663ecbacd9504d871617e1ce23076a97f`; manifest `591dd0966190b1759d9367654ce740951fefa33e2a8ec806737cb128bd2eb48e`; evidence `c7df584b4d91e3032f98c0bd136979d74b1b7ad28e2c7e7e72c7a5178e3b4d51`; report `7d48ab77f4682ede23d7ca98318666d6b7761c64fa4b18504febd1d37bbb7399`; SHA256SUMS file `58b96a111f26a6cb5d33156d9e7bc9b003c5a85c020eff86227c300f266cd96a`.

#### Interpretation and limits
The host result supports the prior interval model's three-term DOT_PRODUCT sub-bound across the tested reassociation and FMA contraction models. It does not identify Blender 5.3's actual operation order, and it does not certify the complete `on_ancestor` chain, Sample Nearest ties, Boolean output, seam certificates, or any geometry/attribute result. No product graph, source, socket, warning, R42 behavior or historical fixture was changed.

#### Native blocker and next step
The exact `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` remains absent because `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not run; no other version was substituted. The corrected 40-case geometry rerun, native `on_ancestor` trace, Sample Nearest tie verification, paired cleanup/seam certification, 1/4/8/16 native island accumulator, dedicated performance benchmarks and GUI layout remain NOT RUN.

Next: when the exact build is available, verify its version/build, run the unchanged 40-case 0.1.0 baseline, then capture actual `span/span2/rel/projected/t/clamped/q/residual/distance` and predecessor EDGE/birth values on identical Boolean outputs. Verify every actual DOT and full-classifier result against the complete host enclosure before considering a separate candidate. No merge, release or promotion.

### 2026-12-01 — D08 FMA-only gamma_3 bound (host-only)

#### Baseline and preflight
- Frozen main/tag reverified: `367aacffa24b4267b82b87262c35d538a687687f` / `v0.1.0`; main and tag both resolve to that commit. Release asset `z_bend.py` remains 545888 bytes; source blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, recorded source SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Research branch expected head before this write: `2377fdbfc795072348ccdffe72151db9bfc06653` (55 ahead / 0 behind). Artifact commit: `fb127c27f3b7ffd9fb7ceae40e6646886eebe323`; archive blob `c54d1cc163626cf1937a6424058d4f9da1cb5580`.
- Archive: `research/d08_fma_gamma3_bound_checkpoint.tar.xz`, 9,592 bytes, SHA-256 `bfdf2f36d08232536b9e4ccd394cc3a86bba9e68ef7a868c4bc481a2abe2e6c1`. It contains the exact source, 9 unit tests, runner, manifest, evidence, report and SHA256SUMS. All six SHA256SUMS entries were verified against extracted archive bytes.
- Inner SHA-256: source `fadeee91cfcafada81975d5743670d9789736017f922e24e0dacf9b936c32c81`; tests `da3232cfdab5689162372d8e90e0211005b20d179fa682960ef018f12a947713`; runner `551d4296a5d5566c8a46e17c49c16a81124fa36e7462f7eaebc6a08d45c03b4f`; manifest `8245a9cabe54af88f775e3cd0e307299ef8a2ff1ac51125bd3feda428df6559a`; evidence `8cd958846356cbe98f0010c374e727a8a363d44acee0444b218790fc74c65223`; report `79b43512c9b0ca5b8dc2c4da4e8fccf6ab186e218cfdefbc7db8b2a8a2a72a88`; sums `02209a56828d257b90c761c09d2845534298f9b38de5bb45599c2f36c1f987d5`.

#### Bound and derivation
- Scope is exactly one separately rounded binary32 product followed by two fused multiply-add operations, each with one final binary32 rounding. All six permutations of the three terms were checked.
- With `u=2^-24`, `eta=2^-149`, `S=sum(abs(x_i*y_i))`, the derived enclosure is `gamma_3*S + 2*eta`, where `gamma_3=3u/(1-3u)=3/16777213`.
- Recurrence coefficients are `3u+3u^2+u^3`, `2u+u^2`, and `u`; all are bounded by gamma_3. The aggregate underflow term is `(3+3u+u^2)*eta/2 < 2*eta`.
- This is tighter than the prior `gamma_5*S + 5*eta` model (`gamma_5=5/16777211`). Observed fixture bound ratio gamma3/gamma5 ranged 0.4–0.5999999285, mean 0.5139346624.
- Assumptions: IEEE binary32 round-to-nearest ties-to-even, gradual underflow, and finite rounded intermediates/output. FTZ/DAZ is excluded.

#### Host-only evidence
- CPython 3.13.5, Linux x86_64, standard library only; exact Fraction oracle over decoded binary32 bit patterns and integer RN-even conversion.
- 9/9 unit tests PASS; 0 failures/errors/skips. 3/3 py_compile PASS.
- 25,000 deterministic fixtures, seed `2026120108`, five categories ×5,000; six FMA-chain permutations each (150,000 attempted traces).
- 139,548 finite traces checked; 10,452 non-finite traces rejected fail-closed; 23,258 fixtures had all six traces finite; 1,742 had at least one overflow trace.
- Zero gamma3-bound violations. Maximum observed error/bound 0.8175968069; p95 fixture-maximum ratio 0.1592525148. 2,440 initial products were nonzero subnormals; 268 intermediate FMA outputs were nonzero subnormals; 120,202 exact-nonzero FMA results rounded to signed zero.
- Exact archive runner replay: exit 0, 7.580380964 s. Host arithmetic only; not Blender/modifier performance.

#### Interpretation and limitations
- The narrower bound is valid for the specified one-MUL/two-FMA model. It does not prove Blender 5.3 lowers `DOT_PRODUCT` to that sequence, does not establish FMA contraction or denormal mode, and does not certify the full `on_ancestor` classifier, Sample Nearest ties, Boolean birth correspondence or seam output.
- Do not replace gamma5 in the existing interval model until actual native Blender traces prove the operation sequence and gradual-underflow assumptions. No Geometry Nodes or product changes were made.

#### Workflow/concurrency and native blocker
- Three workflows are identical in main and target: native `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`; PR bases main/qa only), nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (qa-only), TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR base TEST17 only). Three open draft PRs were inspected; their bases are qa, impl/test19-local-topology and impl/test17-fast-cleanup, not this branch. Other D08 research branches were left untouched. Both commits use `[skip ci]`; no Actions, CI, PR, runner or paid resource invoked.
- Exact Blender path `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent because `/workspace` is not mounted. No substitute Blender used. Native 40-case rerun, actual DOT/FMA trace, paired seam, 1/4/8/16 islands, performance benchmarks and GUI remain NOT RUN.
- Next: with the exact 5.3.0 build, first run the unchanged 40-case 0.1.0 baseline, then instrument actual DOT operation order, FMA contraction and denormal handling on identical inputs. Only then consider the narrower interval bound as a separate A/B candidate. No merge, release or promotion.


### 2026-12-01 — D08 native DOT/FMA probe preparation (host-only)

#### Baseline and branch preflight
- Frozen main and tag reverified at `367aacffa24b4267b82b87262c35d538a687687f`; `v0.1.0` resolves to the same commit. Baseline source is 545888 bytes with SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Expected research-branch head before this write: `6adc977f54d654c3e8429a6790026f7a827547fa` (57 ahead / 0 behind). This write is based directly on that head; no force update.
- No product file, modifier socket, public input ID, Selective path, R42 policy, release asset, pre.5, TEST17, or historical TEST20/22/23/24 was changed.
- Requirements R40–R43 and the R42 reserve rule remain authoritative. No new geometry policy or fallback was introduced.

#### Probe design and source package
- Prepared a Blender-only diagnostic that checks `bpy.app.version == (5,3,0)`, build hash `02f0899d78e3`, and the exact baseline `z_bend.py` SHA/byte count before creating geometry.
- The diagnostic mirrors the baseline `on_ancestor` field chain: SUBTRACT, DOT_PRODUCT, DIVIDE, MAXIMUM, MINIMUM, SCALE, ADD, DISTANCE and LESS_EQUAL(EPS_MERGE).
- It compares native `ShaderNodeVectorMath.DOT_PRODUCT` against 6 left-associated, 6 right-associated and 6 one-rounded-MUL/two-`MULTIPLY_ADD` candidate traces. It records attribute input-bit readback, midpoint ADD/SCALE rounding, native span2/projected/t/clamped/closest/residual/Boolean values, and exact Fraction segment-distance oracles.
- The 512-row deterministic fixture manifest uses seed `2026120111`; fixture digest SHA-256 `67ae47fb036b79110f0610440cf44070d9a97aa8355d578c74eb0b1826b1fed4`. Coverage includes cancellation, subnormal inputs and products, a subnormal-input/large-multiplier DAZ probe, overflow cancellation, mixed scales, near-EPS, degenerate segments and broad exponents.
- Source-package member SHA-256: Blender probe `2cf63a0be593c33b4657e0d638ce4f72ab5adf04677bb12bd9272dd20cd52751`; exact binary32 oracle `ada478626ddf6e0aa5a8dafca1195d323c9bd5be25c2fea0274273d81ba9032e`; host runner `f195d6eb819cda4dc8bf32a38d45ce1d80d71bf6184c33916e1d14b3b4cb7e44`; tests `78862be22451832056db2c900266f41d7d3505ed3640485ccf5031950b78a90e`.
- The complete source package is supplied as a local attachment, not a GitHub binary blob in this checkpoint: `ZBend_D08_FLOAT_PROBE_2026-12-01.tar.xz`, 14132 bytes, SHA-256 `b5bc7aab700b83dc4edda8aa96477513098b311a82c52f6f1d5cd41927dda556`. The branch stores the runbook, fixture manifest, host evidence, member checksum list and this handoff. This distinction is intentional; do not claim the archive itself is present in the branch.

#### Host-only evidence
- CPython 3.13.5, Linux x86_64; standard library only.
- 13/13 unit tests PASS; 4/4 files pass `py_compile`.
- 512/512 deterministic fixture-oracle rows processed; 1024 exact segment-distance checks; 497975 finite binary32 bit-pattern roundtrips passed with zero failures.
- Host runner elapsed 3.068509 s. This is not Blender or modifier performance.
- Host evidence status: HOST_PASS. Native status: NOT_RUN. The native probe is designed to emit OBSERVED/INCOMPLETE only; `native_pass=false` and `manual_qa_ready=false` remain hard-coded.

#### Native blocker and interpretation limits
- Exact `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent because `/workspace` is not mounted. No other Blender version was substituted and no native process was launched.
- A matching arithmetic model can only establish bitwise agreement on these fixtures; it does not prove compiler instructions, FMA contraction, FTZ/DAZ mode or universal operation order. `ShaderNodeMath.MULTIPLY_ADD` is a node-level observation, not CPU disassembly.
- No 40-case geometry rerun, native Sample Nearest test, paired cleanup/seam certification, 1/4/8/16 island benchmark, dedicated performance benchmark or GUI layout was run. Existing previously reported geometry results are not being re-certified in this host-only pass.
- The three workflows remain identical between main and target; their triggers were rechecked. Native push ignores `impl/**`, nightly is qa-only, TEST20 PR trigger is TEST17-only. The three open draft PRs have other bases; no PR was created. All new repository writes use `[skip ci]`; no Actions, CI, cloud compute, paid resource, release, merge or promotion was used. Other research branches were not touched.

#### Next step
- When the exact binary becomes available, verify version and build hash, run the unchanged 40-case 0.1.0 geometry baseline first, then run this DOT/FMA probe on the same binary. Compare observed DOT, subnormal and full-classifier traces against the exact host oracle before considering any isolated A/B candidate. Keep gamma5 in place until the native operation sequence and denormal assumptions are established. No merge, release or promotion.


### 2026-12-01 — D08 EDGE-domain nearest semantics discriminator (host-only)

#### Baseline and preflight
- Frozen main/tag baseline remains `367aacffa24b4267b82b87262c35d538a687687f` / `v0.1.0`; released source SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes.
- Research branch expected head before this checkpoint: `4b2cbfc066604979f2e0ef9d550e52cd8134417b` (59 ahead / 0 behind). Five artifact commits were based sequentially on the returned branch head; this handoff update is based on the last artifact commit.
- Read the frozen release report, AGENTS.md, docs/REQUIREMENTS.md R40–R43, optimization roadmap, local pipeline and current handoff. R42 remains unchanged: 0.02 only proportionally normalizes two conflicting positive public inputs before endpoint conversion/Freeze allocation; a zero opposite input does not trigger it; no reserve on geometry, Snap or Mapping; no new incompatible-Freeze policy.
- Workflow preflight: all three workflow blobs are identical in main and target: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push ignores `impl/**` and PR bases are main/qa; nightly is QA-branch-only; TEST20 PR base is `impl/test17-fast-cleanup`. No workflow was dispatched. Search found no open PR or issue targeting this research branch; existing unrelated draft PRs were not changed. All commits use `[skip ci]`; no Actions, CI, runner, paid resource, release, merge or promotion.
- No change to product source, graph, 46 public input IDs, Selective/Only Selective, warnings, R40–R43, release asset, pre.5, TEST17 or historical TEST20/22/23/24.

#### Why this audit was needed
- Frozen `build_cut_birth` samples a predecessor with `GeometryNodeSampleNearest(domain="EDGE")` at the output-edge midpoint, then samples the chosen edge endpoints and EDGE_BIRTH before applying the finite-segment `on_ancestor` classifier.
- Earlier host tie studies used exact point-to-finite-segment distance to enumerate nearest sets. That is a geometric relation, but is not automatically the same as nearest-element selection on EDGE domain. Do not treat that host tie set as a proven Sample Nearest oracle until the exact native metric is observed.
- The new host audit keeps three hypotheses separate: exact rational edge-center distance; binary32 ADD then SCALE(0.5) edge-center distance; exact rational finite-segment distance.

#### Host-only evidence
- CPython 3.13.5, Linux x86_64, standard library only.
- 1024 deterministic fixtures, seed `2026120113`, six candidate edges per query; 6144 edges and 13312 input vertices. Fixture SHA-256: `044399881f33ac031328565935391f0a961c8db1a2bb84eb118de1ae485979f1`.
- 11/11 unit tests PASS; 5/5 files pass `py_compile`; host runner 0.675490 s (not Blender/modifier performance).
- Exact-center vs finite-segment nearest sets differ in 454/1024 fixtures; rounded-center vs finite-segment differ in 486/1024; exact-center vs rounded-center differ in 89/1024. All three agree in 530/1024. Exact-center tie fixtures 248; rounded-center ties 281; finite-segment ties 55.
- Three directed fixtures demonstrate center-vs-segment disagreement, exact center ties with different segment outcomes, and a binary32 midpoint-rounding-created center tie.
- Manifest: `research/d08_edge_nearest_domain_manifest.json`. Host evidence: `evidence/d08_edge_nearest_domain_host.json`. Checksum list: `evidence/D08_EDGE_NEAREST_DOMAIN_SHA256SUMS.txt`.
- Executable source/test/native-probe archive: three ordered files `research/d08_edge_nearest_domain_checkpoint.part01.b64`, `part02.b64`, `part03.b64`; concatenated base64 decodes to a 14056-byte archive, SHA-256 `03e67c11a2787cf7fa2d816f72e0d5ffded2142fe7d7eacddfadfc667e790d20`. Concatenated base64 SHA-256 `f14a0b92a213c3d2c205dbe2612a3a39843ae649c8968d717ea9a5bdcd8b5abb`.

#### Native probe and blocker
- The archive includes `docs/diagnostics/d08_edge_nearest_domain_blender.py`. It refuses any runtime except Blender 5.3.0 build `02f0899d78e3` and exact 0.1.0 source SHA/size, stores EDGE-domain Position, evaluates Sample Nearest EDGE, and records actual indices/positions. It is observational only; it reports OBSERVED/INCOMPLETE, never PASS.
- Exact `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent because `/workspace` is not mounted. Native probe NOT RUN; no other Blender version used. No corrected 40-case geometry rerun, actual Boolean correspondence, paired cleanup/seam, 1/4/8/16 island benchmark, dedicated performance benchmark or GUI layout was substituted.
- Next: when the exact build is available, run the unchanged 40-case 0.1.0 geometry baseline first. Then run the EDGE-domain probe and compare actual sampled indices/Position against all three host hypotheses. On identical Boolean outputs, capture the selected predecessor endpoints and birth IDs before continuing paired cleanup/seam certification. No D08 candidate or product change until native A/B establishes equivalence.


### 2026-12-01 — D08 checkpoint transport correction

- The first single-file base64 upload was truncated by the GitHub contents payload limit: read-back was 9703 characters instead of the expected 18744. That incomplete file was deleted in commit `eb3eaab5d5cb8cd210fb950a4808867a0751840c`; it is not the current artifact.
- The exact original base64 stream is now stored as three ordered files. Read-back verified exact character counts and Git blob SHA-1 values:
  - part01: 7000 chars, blob `3769f17eca766943a5ae2bf76f0a996baf60248b`;
  - part02: 7000 chars, blob `c59c6372b7e969253a70c8066cd898475a5017bb`;
  - part03: 4744 chars, blob `41721931d125aecaa7a417f5448a7f11db771291`.
- Locally, concatenating those exact three chunks reproduces the original base64 stream byte-for-byte; its SHA-256 is `f14a0b92a213c3d2c205dbe2612a3a39843ae649c8968d717ea9a5bdcd8b5abb`. The decoded tar.xz is 14056 bytes, SHA-256 `03e67c11a2787cf7fa2d816f72e0d5ffded2142fe7d7eacddfadfc667e790d20`.
- Current archive files are only the three part files above. No partial single-file archive remains.


### 2026-12-01 — D08 archive member parity verification
- The direct branch runbook and host-evidence files were aligned to the exact archive-member bytes so the published SHA256SUMS paths are unambiguous.
- Verified Git blob SHA-1 for runbook: `02bd9b22e675f9bb6db29fe1ae18a3986bb03c58`; manifest: `4e1fbdf0b6261d5c96b1ce4263f70f462258a60c`; host evidence: `a7deb3beffd2c492d88dd7e48dcdc9a64df00e6e`; checksum list: `e92051c3ac3ea2b8946458f44f8181dbbe01b8a6`. These match the locally calculated Git blob IDs; the SHA-256 list remains the archive-member checksum list.
- The runbook’s final blob was re-fetched and matched the expected local Git blob ID exactly after normalizing transport escaping. The three archive chunks were independently re-fetched and matched their expected lengths and Git blob IDs.


### 2026-12-01 — D08 POINT/EDGE birth correspondence oracle (host-only)

#### Preflight and immutability
- Current research branch head before this checkpoint: `c98696c8c75b1981d0774ccefd0fb95d3a45da22`; 74 commits ahead / 0 behind frozen baseline. No open PR targets this branch.
- Re-read `docs/RELEASE_0.1.0.md`, `AGENTS.md`, `docs/REQUIREMENTS.md` R40–R43, `docs/OPTIMIZATION_ROADMAP.md`, `docs/LOCAL_PIPELINE.md`, the current handoff and the prior EDGE-domain audit.
- Main and `v0.1.0` still resolve to `367aacffa24b4267b82b87262c35d538a687687f`. Released source SHA-256 remains `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5` (545888 bytes).
- R42 unchanged: 0.02 only proportionally normalizes two conflicting positive public inputs before conversion/Freeze allocation; a zero opposite input does not trigger it; no reserve is applied to geometry, Snap or Mapping; no new incompatible-Freeze policy.
- Workflow blobs match main/target: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push ignores `impl/**`; nightly is QA-branch-only; TEST20 PR trigger is TEST17-only. No PR was created and no workflow was dispatched.
- The exact Blender binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. Blender 4.3.2 was not used.

#### Scope and result
- Reviewed frozen `build_cut_birth` around lines 3164–3239. Product source and GN graph were not changed.
- Added an exact-rational POINT/EDGE birth oracle. It enumerates exact nearest POINT ties, requires both output EDGE endpoints to share one predecessor segment, preserves reversed endpoint order, distinguishes same-birth identity ambiguity from different-birth ambiguity, and provides a conservative all-predecessor midpoint witness for new cut edges.
- Added paired seam certification (one unique unordered endpoint pair per current-birth boundary edge), exact two-edge cleanup candidacy checks, index/edge-order permutation tests, deterministic fixtures and a pinned Blender 5.3.0 reference Boolean/Sample Nearest observational probe.
- CPython 3.13.5, standard library only: 256 fixtures, seed `2026120114`, digest `4950f980193891ba413b5fb10654f8d7ed2e8e49094717d96b2d086bd021ac3e`; 32/32 unit tests PASS; 4/4 py_compile PASS; host runner 0.038582 s.
- Fixture classes: 128 `INHERIT_STABLE`, 64 `CURRENT_CUT_CANDIDATE`, 64 `AMBIGUOUS_POINT_BIRTH`; zero expected-class mismatches. All 64 generated split-edge fixtures survived edge-order permutations and endpoint reversal.
- Directed host witness: the exact pair ancestor is a long edge, while both edge-center hypotheses select an unrelated short edge; finite-segment distance selects the true pair ancestor. This is not a Blender observation and is not an established product defect. Native Sample Nearest behavior remains unknown.

#### Native blocker and package
- Native probe NOT RUN; no substitute runtime used. The probe is a reference cube-minus-half-space Boolean graph, not the private Z-Bend `build_cut_birth` graph. It records actual Sample Nearest POINT/EDGE indices, sampled birth IDs, predecessor endpoints and output endpoints, then compares them with host hypotheses. It reports observations only, never PASS.
- Full source/test/probe package attachment: `ZBend_D08_POINT_EDGE_BIRTH_2026-12-01.tar.xz`, 16504 bytes, SHA-256 `bedd04e62d0a181f690f7c6c8a5734657eb328e4f36615b0c4c21932491ab968`. The archive-member SHA256SUMS list is included. The archive itself is not a GitHub binary asset.
- Branch records: `docs/D08_POINT_EDGE_BIRTH_CHECKPOINT.md`, `research/d08_birth_correspondence_manifest.json`, `evidence/d08_birth_correspondence_host.json`, `evidence/d08_birth_correspondence_validation.json`, `evidence/D08_BIRTH_CORRESPONDENCE_SHA256SUMS.txt`, and `research/D08_BIRTH_CORRESPONDENCE_ARCHIVE_REFERENCE.md`.

#### Next step
- When exact Blender 5.3.0 build `02f0899d78e3` is available, run the unchanged 40-case geometry baseline against exact 0.1.0 first. Then run the POINT/EDGE probe on that same build and compare sampled indices/endpoints against the exact pair oracle on identical Boolean outputs. Only then proceed to paired cleanup/seam certification and existing topology/attribute guards.
- No product change, main/tag/release asset change, merge, release, promotion, Actions, CI, cloud or paid compute. pre.5, TEST17 and historical TEST20/22/23/24 remain unchanged.

### 2026-12-01 — D08 repeated-cut POINT/EDGE birth lineage (host-only)

#### Baseline, branch lease and workflow preflight
- Frozen main and `v0.1.0` reverified at `367aacffa24b4267b82b87262c35d538a687687f`; released source remains 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, blob `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Research branch expected head before this write: `d2e09aa63f937a550ee847727d95bfa0c718616d`; base tree `b245839746e59d6b2658aa6ecaef8a7209ac56aa`. No open PR targets this branch. The only inspected open PR is TEST20 against `impl/test17-fast-cleanup`; it was not touched.
- Three workflow blobs are identical in main and target: native `4f13b96ed6227e347e80a6e243297bb8201df65c` (push ignores `impl/**`, PR bases main/qa), nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` (qa-only), TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256` (PR base TEST17 only). No workflow file changed. All commit messages include `[skip ci]`; no Actions, CI, runner, cloud or paid resource was invoked.
- Requirements R40–R43 and the R42 input-only reserve remain unchanged. No product source, graph, public IDs, Selective paths, warnings, release asset, pre.5, TEST17 or historical TEST20/22/23/24 changed.

#### Host-only repeated-cut model
- Added an exact-rational prescribed-topology ledger for repeated X cuts. This is not a Boolean or GN emulator: four longitudinal rails and cross-section seam connectivity are explicit fixture inputs.
- 48 deterministic sequences, seed `2026120115`, four sequences per cut count 1–12; fixture SHA-256 `fdeb1e6c92662580a4fe38dcf7d1f3399133f1572ff14fead63647ce4da5c323`.
- 312 cut events, 1,248 generated points, 1,248 new seam edges, 1,440 final rail pieces; zero lineage or expected-class mismatches.
- 1/4/8/16 coincident-island stress: all per-island lineage and seam checks valid, zero cross-island edges. Scoped lookup remains stable; unscoped coincident point lookup is ambiguous when birth IDs differ.
- Directed cases cover exact shared station reuse (fixture convention only), EPS/2 and exact-EPS collisions retained as unresolved, >EPS distinct station, point/edge ancestry conflicts, same-birth identity ambiguity, endpoint reversal, seam partner rejection and cleanup candidacy.
- CPython 3.13.5/Linux x86_64: combined old/new unit tests 69/69 PASS; py_compile 6/6 PASS. Previous 256-case one-step oracle regression remains HOST_PASS with unchanged digest `4950f980193891ba413b5fb10654f8d7ed2e8e49094717d96b2d086bd021ac3e`. New runner elapsed 6.388679 s (host oracle only, not product performance).

#### Evidence and package
- Manifest: `research/d08_multicut_birth_manifest.json`; host evidence: `evidence/d08_multicut_birth_host.json`; validation: `evidence/d08_multicut_validation.json`; archive member sums: `evidence/D08_MULTICUT_BIRTH_SHA256SUMS.txt`.
- New source/test package attachment: `ZBend_D08_MULTICUT_BIRTH_2026-12-01.tar.xz`, 26,016 bytes, SHA-256 `32a5a7c705b4c7ec0dedd2b4fbc78900f0edc4238bbc3a11ddb31044193ea5f6`. All 14 member checksums verified after extraction; archive is not a GitHub release asset.

#### Native blocker and next action
- Exact `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Required Blender 5.3.0 build `02f0899d78e3` was not run; no substitute version used.
- No Boolean output was generated, no native Sample Nearest tie behavior observed, no UV/attribute/topology transfer certified, and no product performance or GUI layout measured. Near-EPS station cases remain unresolved diagnostics, not production PASS.
- Next: with the exact build, run the unchanged 40-case 0.1.0 geometry baseline first; then instrument the actual product graph after each Boolean to capture predecessor POINT/EDGE indices, endpoints, birth IDs and station values. Compare identical outputs to the host ledger; only then run paired cleanup/seam and native 1/4/8/16 island checks, followed by warmed interleaved performance measurements.
- No merge, release, promotion, PR or workflow dispatch.


### 2026-12-01 — static Geometry Nodes layout audit (host-only)

#### Baseline and write preflight
- Frozen main and v0.1.0 tag both resolve to 367aacffa24b4267b82b87262c35d538a687687f. Released source remains 545888 bytes, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5, blob 1b972f313b8d2697274e28d194aad6d59c8f344c.
- Research branch expected head before write: e96cef8dadd9943e651061d057c7143bc8514ce2; parent tree b1b358f7137b832b5661b60da312ce28d77a52d4. No open PR targets this branch. Existing unrelated draft PRs #1–#3 were inspected and left untouched.
- Three workflow blobs are byte-identical in main and target: native 4f13b96ed6227e347e80a6e243297bb8201df65c (push ignores impl/**; PR only main/qa), nightly 35617e3d9c406dc9aa77cf5155efbf0183bcef6e (qa/nightly-stabilization-5.3 only), TEST20 51f4969774fb5e0775411e9f5f6245fe1e0c1256 (PR only impl/test17-fast-cleanup). Commit message uses [skip ci]. No Actions or CI run was invoked.
- Read RELEASE_0.1.0.md, AGENTS.md, REQUIREMENTS R40–R43, OPTIMIZATION_ROADMAP.md, LOCAL_PIPELINE.md, GN_LAYOUT.md, BLENDER_53_TEST_GATE.md and current handoff. Product source was fetched at exact main commit; no product file was changed.

#### Static source findings
- Audited the frozen Graph layout code in z_bend.py lines 180–684: topological column layering, weighted center alignment, semantic frame lanes, wire-clearance shifts, Group Input localization and final route/link integrity checks.
- The implementation is a custom constrained DAG heuristic, not a full Sugiyama implementation. Source estimates 345-point horizontal pitch, 64-point intra-column gap, 200-point frame-lane separation and node heights from socket counts. Those are heuristics, not measured UI dimensions.

#### Host evidence
- CPython 3.13.5 / Linux x86_64; 8/8 unit tests PASS; 3/3 py_compile PASS.
- 3,000 deterministic DAGs up to 128 nodes, 546,031 edges: no negative depth, every edge left-to-right, deterministic replay and no center-spacing violations. Layout-output digest 6b3fca030f534555d25fe5e6934c7bc21e9fd47560b14baff594fabce3d46c92.
- Synthetic Repeat Zone pair fixtures at 1/2/4/8/12/16/24 zones all preserve left-to-right pair edges.
- 1,000 frame-lane order cases and 600 frame-placement cases preserve membership and modeled spacing.
- 1,000 synthetic wire-clearance cases reduce the heuristic's estimated blocked links from 10,288 to 5,741 (44.197%). This is not a Blender GUI measurement.
- 12,000 Group Input routes preserve route count and target/socket identifiers; 8,729 are rewritten, 1,091 multi-input routes remain unchanged, four copies are modeled.
- Runner internal time 5.903467 s; unittest 8 tests in 6.796 s. These are host timings only.
- Source/test/runner SHA-256 values and all fixture seeds are in the manifest and archive checksum list.

#### Limits and next step
- Exact Blender 5.3.0 build 02f0899d78e3 remains unavailable at /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender; /workspace is not mounted. No other Blender was used.
- This audit does not instantiate bpy nodes or real Repeat Zones and does not measure viewport, zoom, collapsed-group readability, actual node/socket dimensions, or wire intersections. GUI layout remains NOT_RUN. It does not close geometry, D08, performance or V01–V16 gates.
- Next: when the exact binary is available, run the unchanged 40-case 0.1.0 geometry baseline first; then run native D08 probes. Separately capture the real node tree at normal/narrow viewport widths and readable zoom, including collapsed frames, before considering any layout-only candidate.
- No product change, main/tag/release asset change, R40–R43 change, merge, release, promotion, PR, Actions, CI, cloud or paid compute.

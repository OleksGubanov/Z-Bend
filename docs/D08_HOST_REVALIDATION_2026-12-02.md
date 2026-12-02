# D08 host revalidation — 2026-12-02

Status: **HOST-ONLY PASS; native Blender gate BLOCKED_NOT_RUN.** This checkpoint records work performed in the current local runtime. It is not a product certification or a substitute for Blender 5.3.0.

## Frozen baseline and branch lease

- `main` and `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, 545888 bytes, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Research branch: `impl/research-0.1.0-d08-batch-collapse`, directly based on the frozen release; 34 commits ahead, 0 behind.
- Expected branch HEAD immediately before this write: `24dc19217175d0f63316871fe03b72be50c7868b`.
- No open PR targets this branch. Existing draft PRs #1, #2 and #3 target `qa/blender-5.3-modular-meshes`, `impl/test19-local-topology` and `impl/test17-fast-cleanup`, respectively; none was modified.

## Workflow preflight

Main and target workflow blobs matched immediately before writing:

| Workflow | Blob SHA-1 | Trigger scope |
|---|---|---|
| `blender-5_3-native.yml` | `4f13b96ed6227e347e80a6e243297bb8201df65c` | push ignores `impl/**`; PR bases are only `main` and `qa/blender-5.3-modular-meshes` |
| `nightly-local-runtime.yml` | `35617e3d9c406dc9aa77cf5155efbf0183bcef6e` | push is restricted to `qa/nightly-stabilization-5.3` and its workflow path |
| `test20-symmetry.yml` | `51f4969774fb5e0775411e9f5f6245fe1e0c1256` | PR base is only `impl/test17-fast-cleanup` |

This is a documentation/evidence-only write on an `impl/**` branch; commit messages use `[skip ci]`. No workflow was invoked or modified.

## Host results in this run

Runtime: CPython 3.13.5, Linux x86_64. Archive SHA-256s were checked; package member manifests were verified against pristine extractions.

| Study | Host tests | py_compile | Additional result |
|---|---:|---:|---|
| D08 incidence + high-valence + EDGE→FACE diagnostics | 72/72 PASS | 13/13 PASS | 120 EDGE→FACE fixtures matched the independent scan; 500 randomized high-valence seeds and 540 adversarial fixtures remain exact-oracle parity checks |
| D08 full pipeline / conflict graph / valence cost | 58/58 PASS | 9/9 PASS | 162 fixtures and 162 paired host benchmarks; candidate discovery, graph, coloring and full-pipeline outputs matched exactly |
| Static GN layout audit | 8/8 PASS | 5/5 PASS | 3,000 DAGs / 546,031 edges; 1,000 wire cases; 600 frame placements; 12,000 routes conserved |

### D08 performance observations (host model only)

The 162-fixture full-pipeline study compared pairwise and bitset conflict construction. Median pairwise/bitset timing ratios by candidate count were:

| Candidates | Median ratio | Bitset wins / 18 |
|---:|---:|---:|
| 1 | 0.561× | 0 |
| 4 | 0.652× | 1 |
| 8 | 0.696× | 0 |
| 12 | 0.715× | 1 |
| 16 | 0.764× | 1 |
| 24 | 0.857× | 2 |
| 32 | 0.909× | 1 |
| 64 | 1.036× | 11 |
| 128 | 1.168× | 18 |

Ratios above 1 favour bitset. In this synthetic host model, pairwise remains faster for the typical 1–12 candidate range; this does not justify a product threshold.

The separate 162-fixture closed-one-ring graph-only study found median bitset speedups of 1.96× at 64 candidates and 3.82× at 128. Spatial-bitset construction was slower than plain bitset in all 162 fixtures (median ratio 1.644×). These timings exclude Blender, Boolean, Geometry Nodes, attribute transfer and full modifier evaluation.

The static layout port completed in 5.378 s: its estimated blocked-wire count fell from 10,288 to 5,741 (44.197%) on synthetic graphs. This is not a Blender Node Editor measurement. One redundant second layout-runner attempt timed out without producing a report; the earlier complete runner result and the separate 8/8 test run remain the recorded evidence.

## Fixture and evidence hashes

Input archive SHA-256:
- Topology diagnostics: `587f987cfd94ffc942eb03ceba2b76f830528b0fdccae0cf89b450c2add58035`.
- Pipeline-cost package: `03cf8976915bc14152965ad81fef1c288e0362127260bcfad4a78ab3bca885d2`.
- Valence-cost package: `5d1ce0ea21aa71665cc36b0a9213856c78868a9d08aaa097bd04d6dd1463745b`.
- Static GN layout package: `b823c795f121090685d437a5397ed3a96122d312b457d15eaaa5e4d9189f0bc4`.

Fixture manifests:
- POINT→EDGE/FACE incidence: `be07a51d419c49ff5acb2fa0ce39dd9ea6c69e7d6d5e4cac5b1286d02408587c`.
- EDGE→FACE diagnostic (120 fixtures): `672cd9634f75d24ed361ee0e5059bf80628ff0a6bb2d48f2dac06be951df9ab7`.
- High-valence benchmark (60 fixtures): `dc9103d3ca517bcddef7e6ba9747f97d1c38ad69c5b0279f68115dd923765332`.
- High-valence adversarial set (540 fixtures): `d9a9b63b20f3f557439a455b77a8a115e276cf8496f2ecbe47b2d4348764b3ec`.
- Pipeline-cost fixture list: `630453d8c318beef9dda1304e7d8dc2d0699fc55547232e93988a8ed21bb6658`.
- Valence-cost fixture list: `16e961d8da952b0f018ab4be51efb388f9cd1436b55df7fd9f99dedddb2f4b08`.
- Static layout manifest: `db0c18f7e069517bc0674da86196b36544cb120acc8eca91b0fa37d8611fcbaf`.

Fresh host-run outputs:
- Pipeline manifest: `96b79ffae1818a5286514858bc7750a22b45f5e985b811f7342d0998f0aad003`.
- Pipeline evidence: `832d9c38e97a0094ec1a3f1c684cb8ad937c9ead5ff892a3b1c8c50deadaf593`.
- Pipeline summary: `6399422f71356e905b076d501c8a4bd79d732a11b5bc13e147ef359f286c6391`.
- Valence manifest: `75e5cf2175a1cdc88db392b611f8b57da8725ac60b5d062789ff37390b7ec195`.
- Valence evidence: `54555dbd803c83282f7eff7b44cd89de560af3da19984061115445cabff80316`.
- Revalidation logs (local run): topology `f45e2fbc5ff1deac19daa55a11a3faa3f35cb2cf1513b23031752e8099dd9b44`; pipeline `a1aea30db135edc61d7d27ab9b1934961f5b27c3778ff53a2cdebf3f85a2fb95`; layout tests `0b084ebaa2b814850ddc8810d4aa16254cfd3e6aa04384c1f619d867980820f0`.

## Native blocker and semantic boundaries

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched; no alternate version was used.

Therefore the corrected 40-case 0.1.0 geometry rerun, native FLOAT partition, actual Boolean POINT/EDGE birth correspondence, paired cleanup/seam certification, native 1/4/8/16 island accumulator/performance and real GUI layout remain **NOT RUN**. Host models do not replace these gates.

Open semantic boundaries remain unchanged: `D08-ORACLE-MANIFOLD-SCOPE` (diagnostic visibility only; no stricter candidate rejection) and the unique seam-correspondence policy (no owner decision inferred). No product source, 46 public input IDs, R40–R43, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24 was changed. No 16–32 ms claim is made.

## Next concrete step

When the exact local Blender 5.3.0 binary is restored, verify its version and build hash, run the unchanged 40-case 0.1.0 geometry baseline first, then capture real Boolean FLOAT/POINT/EDGE evidence and paired seam certificates. Continue with native 1/4/8/16-island accumulator and performance tests, then the real GUI layout gate. Keep all candidate work isolated and A/B against exact 0.1.0; no merge, release or promotion without new explicit author approval.

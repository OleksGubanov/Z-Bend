# D08 host-only revalidation — 1 December 2026

**Status:** <strong>HOST REVALIDATION PASS</strong> for the six supplied research packages. Native Blender 5.3.0, product geometry, GUI and product performance were not run.

## Frozen baseline and safety

- `main`, `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`; tag target rechecked.
- Released `z_bend.py`: 545888 bytes; blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- GitHub release asset digest/size independently rechecked: `sha256:6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes.
- Current research branch `impl/research-0.1.0-d08-batch-collapse` was exactly 2 commits ahead / 0 behind the frozen baseline before this checkpoint. Its existing diff contains only five research documentation/evidence files; no `z_bend.py` or workflow change.
- No product source, 46 public input IDs, R40–R43, main, tag, release asset, pre.5, TEST17 or historical TEST20/22/23/24 was changed.

## Archive integrity

All six archives were re-hashed and extracted into a fresh temporary directory. All internal checksum lists passed: **59/59 entries**.

| Package | Archive SHA-256 | Internal checks |
|---|---|---:|
| D08 batch collapse | `91781f67a186e8eb0b741b1460ad9aac4f3f46d5bf8b00d833fd19d37ac45dd8` | 10/10 |
| EDGE nearest domain | `03e67c11a2787cf7fa2d816f72e0d5ffded2142fe7d7eacddfadfc667e790d20` | 8/8 |
| FLOAT probe | `b5bc7aab700b83dc4edda8aa96477513098b311a82c52f6f1d5cd41927dda556` | 7/7 |
| Multi-cut birth | `32a5a7c705b4c7ec0dedd2b4fbc78900f0edc4238bbc3a11ddb31044193ea5f6` | 15/15 |
| POINT/EDGE birth | `bedd04e62d0a181f690f7c6c8a5734657eb328e4f36615b0c4c21932491ab968` | 8/8 |
| GN layout static | `b823c795f121090685d437a5397ed3a96122d312b457d15eaaa5e4d9189f0bc4` | 11/11 |

Fixture manifest SHA-256 values are recorded in [the machine-readable evidence](../evidence/d08_host_revalidation_2026-12-01.json).

## Re-executed host checks

CPython 3.13.5 / Linux x86_64:

| Suite | Unit tests | py_compile | Runner |
|---|---:|---:|---|
| Batch collapse | 18/18 | 3 files | exit 0 |
| EDGE nearest domain | 11/11 | 5 files | exit 0 |
| FLOAT probe oracle | 13/13 | 4 files | exit 0 |
| Multi-cut birth | 69/69 | 6 files | exit 0 |
| POINT/EDGE birth | 32/32 | 4 files | exit 0 |
| GN layout static | 8/8 | 5 files | exit 0 |
| **Total** | **151 executions** | **27/27 files** | **6/6** |

The first combined shell invocation hit its time cap while entering the layout suite. The layout suite was then run separately: 8/8 tests, runner exit 0. This was an orchestration timeout, not a test failure.

### Relevant host-only findings

- FLOAT arithmetic probe: 512 fixtures; 497,975 finite-binary32 round trips; zero round-trip failures. This does not observe Geometry Nodes DOT/FMA or a Boolean.
- EDGE nearest hypotheses: 1,024 fixtures / 6,144 candidate edges. Exact-center vs rounded-center sets differ in 89 fixtures; exact-center vs finite-segment in 454; rounded-center vs finite-segment in 486. This does not identify Blender's Sample Nearest metric.
- POINT/EDGE birth oracle: 256 fixtures — 128 stable inheritance, 64 current-cut candidates, 64 ambiguous birth cases.
- Multi-cut ledger: 48 sequences / 312 cut events / 1,248 points / 1,248 seam edges; 1/4/8/16 coincident-island fixtures had zero cross-island edges. This is a prescribed-topology model, not Boolean output.
- Batch-collapse model: disjoint 1/4/8/16 candidates matched sequential output; overlapping batch rejected and deterministically split; 200 randomized seeds, zero model mismatches. CPython model medians showed 1.02× / 1.23× / 1.58× / 2.31× for 1/4/8/16 candidates on this run. These are model timings only, not GN or modifier performance.
- Static GN layout model: 3,000 DAGs / 546,031 edges; estimated blocked links 10,288 → 5,741 (44.197%); 12,000 Group Input routes preserved. Actual Blender node sizes, wire geometry and viewport readability remain unmeasured.

## Native blocker and unrun gates

The exact executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent; `/workspace` is not mounted. No other Blender version was used.

**NOT RUN:** corrected 40-case 0.1.0 geometry rerun; native FLOAT Boolean partition; actual POINT/EDGE birth correspondence; paired cleanup/seam certification on Boolean output; actual GN island accumulator; native 1/4/8/16 island matrix/performance; full dirty-modifier benchmark; standard/narrow GUI layout. Universal V01–V16 certification and a 16–32 ms result are not claimed.

## Open owner decision

`D08-SEAM-UNIQUE-EDGE-POLICY` remains OPEN: require unique one-to-one EDGE correspondence, or accept any perfect matching / equal edge multiplicities? No semantic choice was made and no product behavior changed. Continue only independent, non-semantic research until resolved.

## Workflow and branch preflight

The three workflow blobs on main and this target branch are identical:

- `blender-5_3-native.yml` `4f13b96ed6227e347e80a6e243297bb8201df65c`: push ignores `impl/**`; PR targets main and `qa/blender-5.3-modular-meshes`.
- `nightly-local-runtime.yml` `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`: push only to `qa/nightly-stabilization-5.3`.
- `test20-symmetry.yml` `51f4969774fb5e0775411e9f5f6245fe1e0c1256`: PR only to `impl/test17-fast-cleanup`.

No Actions, CI, runner, paid resource, release, merge or promotion was invoked. Existing open PRs #1–#3 were left untouched. The older `impl/research-0.1.0-d08` branch is not used: its diff includes a `z_bend.py` modification, workflow changes and broad historical deletions.

## Next concrete step

When the exact 5.3.0 binary is available, verify its version/build hash, then run the unchanged 40-case 0.1.0 baseline first. Only then run the native FLOAT and POINT/EDGE probes on identical Boolean output, paired cleanup/seam certification, actual island accumulator and native 1/4/8/16 measurements, followed by standard/narrow GUI layout. Keep all product changes isolated and A/B against exact 0.1.0.

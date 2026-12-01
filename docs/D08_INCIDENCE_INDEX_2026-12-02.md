# D08 — reusable POINT→EDGE/FACE incidence index

**Status:** isolated host-only research PASS; no product changes. Native Blender 5.3.0 gate remains NOT RUN.

## Frozen comparison target

- `main` / `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; blob `1b972f313b8d2697274e28d194aad6d59c8f344c`; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Runtime: CPython 3.13.5, Linux x86_64.
- Incidence archive: `ZBend_D08_INCIDENCE_INDEX_2026-12-02.tar.xz`, SHA-256 `cbfc1540eb08fa98e77ff9cbd4270b23b3e993d8308ed5b1e20646b1d05d2ab5`.
- Exact 45-fixture manifest SHA-256: `be07a51d419c49ff5acb2fa0ce39dd9ea6c69e7d6d5e4cac5b1286d02408587c`.

## Implementation and safety

The isolated host reference index maps POINT IDs to incident EDGE and FACE IDs in one topology pass. It builds the same Candidate payload and uses the same predicates as `certify_candidate`. Reuse is bound to the same mesh object and exact edge-key/face-loop snapshot; stale or foreign indexes fall back to the independent scan oracle. Birth IDs, coordinates and attributes are read live. No product source, GN graph, public socket, R40–R43 rule, EPS, or cleanup behavior changed.

## Host verification

- Batch-collapse 18/18; conflict-index 17/17; incidence-index 15/15.
- Combined **50/50 PASS**; Python compilation **7/7 PASS**.
- 200 single-island and 100 coincident-island randomized candidate-set seeds; 30 input-order shuffles.
- Exact Candidate, conflict-graph and deterministic coloring parity on all 45 fixtures.
- Multi-island cases: 4/8/16 coincident-coordinate islands, with 1/4/8 candidates per island; no cross-island conflicts.
- Fail-closed parity retained for stale index, foreign mesh, unsupported loops, invalid EDGE birth/payload, non-collinear candidate and positive loose point.

## Paired CPython full-pipeline medians

Full pipeline includes candidate discovery, certification, conflict graph and deterministic first-fit. Single-island fixtures vary unrelated background quads 0/64/256/1024; each row below is the median across those four fixtures.

| Candidates | Scan certification | Build + indexed certification | Full scan Pairwise | Full index + Pairwise | Full scan Bitset | Full index + Bitset |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0445 ms | 0.4299 ms | 0.0619 ms | 0.4507 ms | 0.0711 ms | 0.4556 ms |
| 4 | 0.1892 | 0.5812 | 0.2033 | 0.5647 | 0.2281 | 0.5866 |
| 8 | 0.4114 | 0.6657 | 0.4471 | 0.7610 | 0.5449 | 0.7448 |
| 12 | 0.7254 | 0.9861 | 0.7644 | 1.0767 | 0.8104 | 0.9713 |
| 16 | 0.9216 | 1.0132 | 1.0602 | 1.8497 | 1.1406 | 1.1950 |
| 24 | 1.6553 | 1.2534 | 1.7560 | 1.4902 | 1.7731 | 1.4227 |
| 32 | 2.4472 | 1.5372 | 2.7598 | 1.7598 | 2.6940 | 1.7446 |
| 64 | 7.7591 | 3.0125 | 8.2507 | 3.7610 | 7.6890 | 3.3194 |
| 128 | 25.4018 | 5.7854 | 28.1667 | 8.9202 | 26.4112 | 7.0800 |

At 1–12 candidates the index build cost dominates; no consistent full-pipeline win. At 16 the result is mixed. At 24/32/64/128, the indexed full pipeline wins all four background-size fixtures. A prebuilt index is faster to reuse, but those certification-only figures exclude its one-time construction.

Multi-island exploratory fixtures (one topology per combination) covered 4/8/16 islands × 1/4/8 candidates per island. Indexing lost at 4–8 total candidates, was near parity at 16, and won the tested 32/64/128-total cases. This is host-model evidence only, not a native or product benchmark.

**Decision:** do not change the typical 1–12 path and do not add a product threshold. Keep this as an isolated candidate for high candidate counts or genuine index reuse. No Blender/GN performance claim.

## Related host-only revalidation

- POINT/EDGE birth correspondence + repeated multi-cut ledger: **69/69 tests PASS**, 6/6 compile; 48 sequences, 312 cut events, 1,248 points, 1,248 seam edges, 1,440 rail pieces; 1/4/8/16-island coincidence. Host oracle only; no Blender Sample Nearest observation. Multicut archive SHA-256 `32a5a7c705b4c7ec0dedd2b4fbc78900f0edc4238bbc3a11ddb31044193ea5f6`.
- Standalone point/edge correspondence archive SHA-256 `bedd04e62d0a181f690f7c6c8a5734657eb328e4f36615b0c4c21932491ab968`.
- Static GN layout audit: **8/8 tests PASS**, 3,000 DAGs, 1,000 wire-clearance cases, 600 frame placements, 12,000 routes conserved; estimated blocked-wire count reduced 44.2%. CPython heuristic only; no Blender GUI measurement. Archive SHA-256 `b823c795f121090685d437a5397ed3a96122d312b457d15eaaa5e4d9189f0bc4`.

## Native blocker and next step

The exact binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Blender 5.3.0 build `02f0899d78e3` was not launched. The corrected 40-case geometry rerun, native FLOAT partition, actual POINT/EDGE correspondence, paired cleanup/seam certification, native island accumulator/performance and GUI layout remain NOT RUN. No alternate Blender version was used.

When the exact build is available: run the unchanged 40-case 0.1.0 geometry baseline first, then native POINT/EDGE birth and paired seam probes. Keep the unique-edge seam policy unresolved pending owner decision.
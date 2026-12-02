# D08 — sequential read-only incidence-index reuse

**Status:** host-only research PASS; product unchanged; native Blender 5.3.0 NOT RUN.

## Frozen comparison identity

- Exact 0.1.0 baseline: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released `z_bend.py`: 545888 bytes; SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`.
- Pre-write research branch HEAD: `b68f96e761cf563097d28fa5b512836160b099b7`, 37 commits ahead / 0 behind.
- Runtime: CPython 3.13.5, Linux x86_64.
- Input topology package SHA-256: `587f987cfd94ffc942eb03ceba2b76f830528b0fdccae0cf89b450c2add58035`.

## Scope

Measured four host strategies for multiple read-only candidate batches on one unchanged topology snapshot: scan per batch; rebuild the full incidence index per batch; build once and verify topology before every batch; build once and verify before/after the whole read-only lease. This is not sequential mesh collapse, Blender Boolean/GN, or a product benchmark. The index is invalid after a topology rewrite unless an exact update is proven.

## Results

- 24 deterministic fixtures across 1/4/8/16 islands; 1/4/8/16 candidate batches.
- Single-island sizes: 16, 64, 128 candidates; multi-island sizes: 4/8/16 islands × 4 candidates.
- One warmup, five interleaved repetitions, four strategies: 480 raw timings.
- 24/24 fixture Candidate parity; all input mesh signatures unchanged.
- Legacy topology suite 72/72 PASS; new reuse suite 11/11 PASS; Python compile 16/16 PASS.
- 100 randomized 1/4/8/16-island batch partitions; live EDGE birth/attribute reads; stale-index fallback; post-collapse old-index rejection and fresh-index parity.
- Median full-pipeline times by batch count (scan / rebuild-each / verify-each / preflight-once), ms:
  - 1: 4.0985 / 2.1148 / 2.0681 / 2.1414
  - 4: 4.0148 / 5.4838 / 2.2418 / 2.1350
  - 8: 3.9420 / 9.3965 / 2.4242 / 2.2062
  - 16: 4.0834 / 16.0390 / 2.9990 / 2.2755
- Median per-fixture speedup of preflight-once vs scan: 1.84× / 1.77× / 1.58× / 1.67× for 1/4/8/16 batches. At 16 candidates there is no benefit (0.91×); at 32/64/128 candidates the measured medians are 1.32× / 2.10× / 3.13×. Host-only; no product threshold inferred.
- Rebuilding the index for every batch scales poorly. Revalidating the entire topology per batch adds measurable overhead versus one preflight lease.

## Evidence hashes

- Fixture manifest: `4131b953b5314f799e45cbf72998513ffe25147188aa4b7ca4b8baa518e4c974`.
- Summary JSON: `16a061ea46afa69e8190ae3c619df34a8971d470b4379219f8eaf6fad8b8ddc0`.
- Raw CSV: `1204a38df39fa97ab4eb80327237b4be9756921b1edf1b4bbb545ed2658161f7`.
- Sources: `research/d08_index_reuse.py` SHA-256 `8a8a8e90319f069bcbca19b3d4165983cbfb19f97ea25e07b3d71a58f783f3ea`; runner `fce943dbb5d8988f74259a6358368060e04d2ecf77c25a4a4c7e544a1dd5f2f0`; tests `b98cd68c7fe0fdec59ef4c27f2513f769a21fd5ee900e45637cb89b499e6b0c0`.
- Reproducible package SHA-256: `5266f647c7aca03539d01d06fd1eacde033b3cdc1ad9cd3da56af579860acbe6`.

## Limits and next step

The first 56-fixture / nine-repeat benchmark exceeded a 300 s cap and was discarded. The final 24-fixture / five-repeat run completed. A combined unittest invocation also hit a runtime cap once; the legacy and new suites were then run separately and passed.

The required Blender executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Corrected 40-case geometry rerun, native FLOAT/POINT/EDGE, paired seam certification, native 1/4/8/16-island accumulator/performance and real GUI layout remain NOT RUN.

Next host-only step: prototype an exact incidence-index delta after a disjoint `collapse_batch`, comparing it with full rebuild and scan. Keep the old index invalid after topology mutation; fail closed to rebuild if every changed EDGE/FACE incidence cannot be proven. No product, R40–R43, 46 public socket IDs, release, tag, pre.5 or historical TEST17/20/22/23/24 was changed.

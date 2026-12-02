# D08 — fixture hash-seed determinism audit (2026-12-02)

**Status:** research-only finding reproduced; one-line candidate patch verified. Product unchanged.

## Frozen comparison identity

- Baseline main / v0.1.0: `367aacffa24b4267b82b87262c35d538a687687f`
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Input package archive SHA-256: `5266f647c7aca03539d01d06fd1eacde033b3cdc1ad9cd3da56af579860acbe6`
- Original host model module SHA-256: `b200df0b87cc211d62212906cdef9bdea2f6837cc87e760e4b9096ac03585d11`
- Candidate module SHA-256 after patch: `9543d83808e73b7b4e4d3139f8b3ea39ca7ebe06c801ea67601b97a7511be080`

## Finding

The host fixture builder `research/d08_batch_collapse.py:324` iterates an unordered `edges` set while consuming a seeded `random.Random` stream to assign EDGE attributes:

```python
for e in edges:
    edge_attrs[e] = {
        "seam": bool(rng.getrandbits(1)),
        "sharp": bool(rng.getrandbits(1)),
        "crease": round(rng.random(), 6),
```

The set iteration order depends on `PYTHONHASHSEED`. Therefore the same fixture seed produced different EDGE payload assignment and different canonical mesh signatures across processes. This is a fixture/reproducibility defect, not a product-geometry defect.

Unpatched runs with `PYTHONHASHSEED=0,1,42,12345` produced four distinct manifest hashes:
- `8cab8c58e8a131e8d563274949fa6bad0a6e2bc07e4fdebd722e8c3f301fc1b5`
- `ddcbb7e56b5d65f6b9f88c8ac70e7f2b3ef90d4de675f61da9e3e387cb5f7d1c`
- `0dde079c2177e4fa5ea24fd9fa14a47716cc2a2f69dc2673706f96f3a93c6dc2`
- `f7f438bef36e491e2bddf105e2da4747f3a08bb977dd87640381a424635003fc`

The candidate patch sorts only that iteration. Candidate IDs and all 1/4/8/16 batch partition hashes stayed unchanged. All six canonical mesh signatures and the complete 24-fixture manifest then became identical across all four hash seeds. Stable candidate manifest SHA-256:

`61ade39fb6240c21d0bb77fd8b4c4ead92ac8cd02da1bb6d5873d3adfb0d7b47`

## Isolated candidate patch

Patch:
`research/patches/D08_FIXTURE_HASHSEED_DETERMINISM.patch`

SHA-256:
`fbc3a42eb04ddd61b09d4151c6240df4fc355e0ac6bb3a6957db923ee65c61e6`

The patch applies cleanly to the archived research module. It is a patch artifact only; the archived module was patched in a temporary local copy for testing. No product source or release file was modified.

## Host-only verification

| Suite | PYTHONHASHSEED=0 | PYTHONHASHSEED=1 |
|---|---:|---:|
| Topology + incidence + index-reuse | 83/83 PASS | 83/83 PASS |
| Pipeline-cost + valence | 58/58 PASS | 58/58 PASS |
| Python compilation | 16/16 PASS | 16/16 PASS for index-reuse package; 9/9 for pipeline package |

Patch dry-run: PASS.

The patched index-reuse benchmark completed 24 fixtures / 480 timing samples, one warmup and five interleaved repetitions. Exact candidate parity held for every fixture and input mesh signatures remained unchanged.

| Islands | Scan median | Reuse + preflight once | Speedup |
|---:|---:|---:|---:|
| 4 | 0.54255 ms | 0.54090 ms | 1.00× |
| 8 | 1.59813 ms | 1.10318 ms | 1.45× |
| 16 | 5.48674 ms | 2.30021 ms | 2.39× |

These are CPython timings for read-only candidate batches over one unchanged topology snapshot. They do not measure Blender, Geometry Nodes, Boolean, sequential collapse, or a native island accumulator. Four islands are effectively break-even; the larger cases show a host-model crossover only. No product threshold is proposed.

Evidence record:
`evidence/d08_fixture_hashseed_rerun_2026-12-02.json`

Evidence SHA-256:
`0d9098ff229bb3bc56ef08052f14cdc9c840eb9188c7124d7d5d24d5f9409b05`

Patched benchmark raw CSV SHA-256:
`5d0048fd2e14f92a2d78011e8e02731353c58c4e44c47d1ce443b1947cfb3c66`

## Limits and next step

The required Blender 5.3.0 build `02f0899d78e3` is unavailable at the prescribed path; `/workspace` is not mounted. No alternate Blender was used. The corrected 40-case baseline, native FLOAT partition, actual POINT/EDGE birth correspondence, paired cleanup/seam certification, native 1/4/8/16-island timing and GUI layout remain NOT RUN.

Next:
1. Keep the fixture-order patch isolated until the research archive source is independently reviewed.
2. Source-audit the archived EDGE→FACE delta updater against the independent contract; this run did not extract or modify that archive.
3. When the exact Blender build is available, run the unchanged 40-case 0.1.0 baseline before any native candidate.
4. Do not promote this host-only result into product-performance or geometry-certification claims.

No Actions, CI run, PR, release, merge or promotion was created.

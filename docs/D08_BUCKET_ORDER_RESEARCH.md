# D08 bucket-order candidate — isolated research

Status: host-only exact-adjacency PASS; native Blender 5.3.0 gate blocked. This branch is based directly on the frozen 0.1.0 release and contains research helpers only.

## Baseline and scope

- Release commit: \`367aacffa24b4267b82b87262c35d538a687687f\`.
- Released \`z_bend.py\` blob: \`1b972f313b8d2697274e28d194aad6d59c8f344c\`, 545888 bytes, SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`.
- Host comparison target: unchanged research streaming midpoint index, blob \`f4ae2c372f1b328956d3fa5f4fb656dddda6481e\`; bucket-sort candidate blob \`cbafa50d50a0f5d3612e017ff696032eed2018a9\`.
- No product source, public socket, geometry, release asset or historical test was changed.

## Existing bucket-order candidate

The streaming midpoint index gathers IDs from 27 neighbor buckets with \`set.update\`, then calls \`sorted(set)\`. The first candidate concatenates disjoint bucket lists with \`list.extend\` and performs one in-place \`list.sort\`.

The exactness proof is unchanged: each right edge is inserted once into one midpoint bucket; the 27 neighbor offsets are unique; each bucket is ascending by right-edge ID; therefore the selected buckets are disjoint and concatenation cannot introduce duplicate IDs. The exact direct/reversed endpoint predicate remains the final witness. Numeric preflight, unsafe fallback, EPS and per-island isolation are unchanged.

## New direct single-bucket fast path

Candidate: \`research/d08_seam_bucket_single.py\`.

- Walk the 27 unique offsets directly, avoiding construction of the 27-element neighbor-bucket tuple.
- If zero buckets are populated, return an empty tuple.
- If exactly one bucket is populated, return that existing ascending bucket without copying or sorting. The consumer only iterates it; it does not mutate the bucket.
- If two or more buckets are populated, lazily allocate a list, append the disjoint bucket IDs and sort once.
- Keep the exact endpoint witness, EPS, numeric safety preflight, linear fallback and per-island partitioning unchanged.

The tuple-based single-bucket variant is retained as a comparison control. The direct-offset variant is the faster host candidate in this reduced protocol; neither is product code.

## Host tests

- Existing \`tests/test_d08_seam_bucket_order.py\`: 8/8 PASS, 0 FAIL/ERROR/SKIP; exact source blob \`5a4ec9b8e05c5e1bf12592397f68517e8df99d3a\`.
- New \`tests/test_d08_seam_bucket_single.py\`: 9/9 PASS, 0 FAIL/ERROR/SKIP; \`py_compile\` PASS.
- New tests include 20,000 seeded randomized exact-adjacency comparisons against the independent linear oracle; 20 matrix cases (1/4/8/16 islands × 1/4/8/12/24 cuts); zero/one/multiple-bucket path semantics; read-only single-bucket return; 25 nextafter EPS-axis pairs; negative cells; invalid/non-finite/unsafe fallback; 192-edge dense same-cell fixture; deterministic repeated calls.
- The two suites ran separately: 17/17 PASS total. A combined-process attempt exceeded the execution cap and is not counted.

## Paired host benchmark

\`research/bench_d08_seam_bucket_single.py\` compares the unchanged streaming set+sorted host reference, list-sort candidate, tuple fast path and direct-offset fast path.

- 8 cases: 5 sparse (1/4/8/16 islands × 128 edges per island, plus 16 × 512) and 3 dense same-midpoint-cell cases (32/64/128 edges).
- Sparse: 2 warmup quads + 5 rotating measured quads per case. Dense: 2 warmup quads + 3 measured quads.
- Median of per-case paired baseline/direct-fastpath speedups: **1.149348×**; range **1.001754×–1.202530×**; 8/8 faster.
- Median of per-case paired bucket-sort/direct-fastpath speedups: **1.110653×**; 7/8 faster, 1/8 slower (dense 128-edge case).
- Median baseline/bucket-sort speedup: **1.033377×**.
- Temporary peak at 16 islands × 512 edges: 126,200 bytes for streaming set+sorted vs 125,608 bytes for direct fast path; 592 bytes difference, not a material memory claim.
- A preliminary 256-edge dense four-way run exceeded the local execution cap and was excluded. The final reduced dense sample uses 32/64/128 edges and only three measured quads; treat dense timing as exploratory.

This is CPython adjacency-construction timing only. The host reference is not the frozen product seam implementation, and synthetic fixtures are not Blender Boolean output. It does not establish Geometry Nodes or modifier performance.

## Exact artifacts

- Candidate SHA-256: \`078eb21e74b549164732d4dac670fa060d7db3a4145bcd6c3656737f72260817\`.
- Test SHA-256: \`1a44b65b79fe9d2f25f3207a7482d2b6f427090508fec80235ab267d51cf9843\`.
- Benchmark source SHA-256: \`f1701f0c3e7b839c031ee5a6adf50f7befd88121b9f0203ec80704b09e8a7447\`.
- Fixture manifest SHA-256: \`c8d4e10225fd1e1513e2007e3fb7eedd2528b519b2ef4e3301b67aa652e7f9cf\`.
- Evidence JSON SHA-256: \`cf30d50a72bb224c38355ade91a39405c8e8314536ef6f84a2bb3584ff409353\`.

## Native blocker and next step

The exact \`Blender 5.3.0 build 02f0899d78e3\` executable is absent at \`/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender\`; \`/workspace\` is not mounted. No other Blender version was used.

Native FLOAT partition, actual POINT/EDGE birth correspondence, paired cleanup/seam certification on Boolean output, actual island accumulator, 40-case geometry rerun, native 1/4/8/16 island timing and GUI layout remain **NOT RUN**. No product A/B or geometry/attribute preservation claim is made. The candidate is not copied into \`z_bend.py\` and is not proposed for promotion on host timing alone.

When the exact pinned binary becomes available: verify its version/build hash; run the unchanged 40-case 0.1.0 baseline first; then feed actual FLOAT Boolean seam edges into the streaming and direct-offset candidates. Compare exact adjacency and unique-bijection validity per island, then inspect POINT/EDGE birth correspondence and paired cleanup. Only after native A/B should an isolated GN implementation experiment be considered.

# Z-Bend 0.1.0 — D08 bucket-order research handoff

## Branch and immutable baseline

- Branch: \`impl/research-0.1.0-d08-bucket-order\`.
- Created directly from exact frozen release commit \`367aacffa24b4267b82b87262c35d538a687687f\`.
- Stable tag \`v0.1.0\` and \`main\` remain identical at that commit.
- Released source blob \`1b972f313b8d2697274e28d194aad6d59c8f344c\`, 545888 bytes, SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`.
- This branch is independent of \`impl/research-0.1.0-d08-r2\`; that branch was not modified in this pass.
- Artifact commit: \`5f47cfb560d098feb9836ea00cdfd72a8699b1eb\` ([commit](https://github.com/OleksGubanov/Z-Bend/commit/5f47cfb560d098feb9836ea00cdfd72a8699b1eb)).

## Workflow and write preflight

Immediately before the artifact write, main and target workflow blobs matched:

- \`.github/workflows/blender-5_3-native.yml\`: \`4f13b96ed6227e347e80a6e243297bb8201df65c\`. Push ignores \`impl/**\`; pull requests target only \`main\` and \`qa/blender-5.3-modular-meshes\`; manual dispatch was not used.
- \`.github/workflows/nightly-local-runtime.yml\`: \`35617e3d9c406dc9aa77cf5155efbf0183bcef6e\`. Push is limited to \`qa/nightly-stabilization-5.3\` and that workflow file path.
- \`.github/workflows/test20-symmetry.yml\`: \`51f4969774fb5e0775411e9f5f6245fe1e0c1256\`. Pull requests target only \`impl/test17-fast-cleanup\`; manual dispatch was not used.

Target branch had no open PR. The artifact commit used \`[skip ci]\`; it did not modify workflows, create a PR, invoke Actions, or touch the release. No paid service or cloud runner was used.

## Latest D08 host checkpoint

Candidate: \`research/d08_seam_bucket_single.py\`. It adds a direct-offset single-bucket fast path to the existing host-only midpoint seam prefilter. Zero buckets return empty; one already-sorted bucket is read without allocation/sort; two or more disjoint buckets are concatenated and sorted. Exact endpoint witnesses, numeric fallback, EPS and island partitioning remain unchanged.

Host tests on CPython 3.13.5:

- Existing bucket-order suite: 8/8 PASS.
- New fast-path suite: 9/9 PASS.
- Total: 17/17 across separate test processes; \`py_compile\` PASS.
- New suite includes 20,000 randomized exact-adjacency cases, 20 island/cut matrix cases for 1/4/8/16 islands, EPS/nextafter and unsafe fallback cases, plus zero/one/multiple bucket and dense same-cell checks.

Paired host benchmark:

- 8 cases: 5 sparse 1/4/8/16-island cases plus 3 dense same-midpoint cases.
- Median baseline/direct-fastpath paired speedup: 1.149348x; range 1.001754x–1.202530x; 8/8 faster.
- Median list-sort/direct-fastpath paired speedup: 1.110653x; 7/8 faster, 1/8 slower (dense 128-edge case).
- Temporary peak difference at 16 islands × 512 edges: 592 bytes; not material.
- This is CPython adjacency construction, not Blender, Geometry Nodes, FLOAT Boolean, modifier timing or product A/B.

Artifact SHA-256:

- Candidate: \`078eb21e74b549164732d4dac670fa060d7db3a4145bcd6c3656737f72260817\`.
- Test: \`1a44b65b79fe9d2f25f3207a7482d2b6f427090508fec80235ab267d51cf9843\`.
- Benchmark: \`f1701f0c3e7b839c031ee5a6adf50f7befd88121b9f0203ec80704b09e8a7447\`.
- Fixture manifest: \`c8d4e10225fd1e1513e2007e3fb7eedd2528b519b2ef4e3301b67aa652e7f9cf\`.
- Evidence JSON: \`cf30d50a72bb224c38355ade91a39405c8e8314536ef6f84a2bb3584ff409353\`.

## Native blocker and next step

The exact \`Blender 5.3.0 build 02f0899d78e3\` binary remains absent at \`/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender\`; \`/workspace\` is not mounted. No other Blender version was used.

Native FLOAT partition, actual POINT/EDGE birth correspondence, paired cleanup/seam certification on Boolean output, actual island accumulator, corrected 40-case geometry rerun, native 1/4/8/16 timing and GUI layout remain **NOT RUN**. No geometry, UV, materials, normals, attributes, topology, warnings, 46 sockets, Selective/Only Selective or R42 preservation claim is made. No universal V01–V16 certification is claimed.

Next concrete step: when the pinned Blender binary is available, verify its version/build hash; run the unchanged 40-case 0.1.0 baseline first; then feed actual FLOAT Boolean seam edges into the streaming and direct-offset candidates. Compare exact adjacency and unique-bijection validity per island, then inspect POINT/EDGE birth correspondence and paired cleanup. Keep the frozen release and \`r2\` branch untouched.

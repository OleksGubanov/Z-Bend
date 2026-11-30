# Z-Bend 0.1.0 — D08 bucket-order research handoff

## Branch and immutable baseline

- Branch: \`impl/research-0.1.0-d08-bucket-order\`.
- Created directly from exact frozen release commit \`367aacffa24b4267b82b87262c35d538a687687f\`.
- Stable tag \`v0.1.0\` compares identical to \`main\`.
- Released source blob \`1b972f313b8d2697274e28d194aad6d59c8f344c\`, 545888 bytes, SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`.
- The prior shared branch \`impl/research-0.1.0-d08-r2\` advanced by five commits during this run. It was left untouched; this new branch isolates the current candidate from concurrent work.

## Workflow and write preflight

Before creating this branch, the three workflow files were fetched from both \`main\` and the existing research branch; each main/target blob matched exactly:

- \`.github/workflows/blender-5_3-native.yml\`: \`4f13b96ed6227e347e80a6e243297bb8201df65c\`. Push ignores \`impl/**\`; pull requests target only \`main\` and \`qa/blender-5.3-modular-meshes\`; manual dispatch was not used.
- \`.github/workflows/nightly-local-runtime.yml\`: \`35617e3d9c406dc9aa77cf5155efbf0183bcef6e\`. Push is limited to \`qa/nightly-stabilization-5.3\` and that workflow file path.
- \`.github/workflows/test20-symmetry.yml\`: \`51f4969774fb5e0775411e9f5f6245fe1e0c1256\`. Pull requests target only \`impl/test17-fast-cleanup\`; manual dispatch was not used.

The new target is an \`impl/**\` branch, has no PR, and does not alter workflows. All commits use \`[skip ci]\`. No Actions, CI, runners, paid services, release, PR, merge or promotion were used.

## Research result

Candidate: \`research/d08_seam_bucket_order.py\`. It replaces set+sorted neighbor candidate collection with list extension plus one in-place sort. The proof relies on unique neighbor offsets and disjoint buckets: each right-edge index is inserted once, each bucket is already ascending, and no ID can repeat across bucket lists. Exact endpoint witnesses, numeric preflight/fallback and island isolation remain unchanged.

Host results on CPython 3.13.5:

- 8/8 tests PASS, 0 FAIL/ERROR/SKIP; \`py_compile\` PASS.
- 20,000 randomized exact adjacency sets compared with the independent linear oracle.
- 20 island/cut matrix cases (1/4/8/16 islands × 1/4/8/12/24 cuts).
- Paired sparse benchmark: 8 cases, 2 warmups + 7 interleaved pairs; median per-case paired speedup 1.052962×, range 1.027914×–1.089467×, 8/8 faster.
- Dense same-cell stress: 64/128 edges, small 3-pair sample; 1.0186×/1.0137×.
- Memory peak difference was only 184 bytes, so no material memory benefit is claimed.
- \`heapq.merge\` was tested as an alternative but not selected (pilot 1/8 faster, 7/8 slower).
- Two larger preliminary three-way benchmark attempts exceeded the 60-second execution cap; they are not counted.

Artifact SHA-256:
- Candidate: \`94f563bc68d0a79425ce94d99f1f3e340b9b0cebc4c9c8020066cd1476a894aa\`.
- Tests: \`d8a681be12b4dc6cb50dc177779b5e207b9b1cc792836fa847eccb4dd7f7f899\`.
- Benchmark: \`aba8cc6cd2fb61fab4de43e18c1a2716004cb731fc0085ec1012adea8fbfa17b\`.
- Manifest: \`2cb40763294f1ddf835f9f8625c6f62d12dd3d07bfb9bb9007781e4dcf015679\`.
- Evidence JSON: \`7d6e47c863993f45c1c2b8fc662716a4983ea98170c4e5e1bb4874aab03ee596\`.

## Runtime blocker

The required \`Blender 5.3.0 build 02f0899d78e3\` binary is absent at \`/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender\`; \`/workspace\` is not mounted. Native FLOAT, exact product POINT/EDGE birth correspondence, paired cleanup/seam certification, actual island accumulator, 40-case geometry rerun, native 1/4/8/16 island timing and GUI layout remain NOT RUN.

No claim is made for product performance, geometry/UV/material/normal/attribute preservation, 46 public sockets, Selective/Only Selective, R42 or universal V01–V16 certification. The candidate remains host-only research and is not copied into \`z_bend.py\`.

## Next concrete step

When the exact pinned Blender build is available, run the unchanged 40-case 0.1.0 baseline first, then test the bucket-order candidate on actual FLOAT Boolean seam edges. Compare exact adjacency, unique bijection and full output equivalence before any native implementation experiment. Keep the frozen release and the active \`r2\` branch untouched.

# D08 — high-valence, non-manifold and degenerate-topology stress

**Status:** host-only research PASS; product unchanged; native Blender 5.3.0 gate NOT RUN.

## Frozen comparison identity

- Baseline main / v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- Released z_bend.py: 545888 bytes; Git blob 1b972f313b8d2697274e28d194aad6d59c8f344c; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Runtime: CPython 3.13.5, Linux x86_64.
- Input incidence archive SHA-256: cbfc1540eb08fa98e77ff9cbd4270b23b3e993d8308ed5b1e20646b1d05d2ab5.
- Benchmark fixture manifest: 60 cases, SHA-256 dc9103d3ca517bcddef7e6ba9747f97d1c38ad69c5b0279f68115dd923765332.
- Adversarial fixture manifest: 540 cases, SHA-256 d9a9b63b20f3f557439a455b77a8a115e276cf8496f2ecbe47b2d4348764b3ec.
- Full package archive SHA-256: 583c72dd908e01b609d47ad21fd72b1c2ee144e69312ca52085f4c99df5d60df.

## What was exercised

1. Positive-birth candidate centers with valence 3–1024, including duplicated/non-manifold face multiplicities.
2. Two-edge candidates with 1/2/3/8/32 duplicate incident faces.
3. A valid two-edge/one-face candidate whose closed one-ring contains a separate edge shared by four faces.
4. Zero-area face geometry and a repeated face-loop vertex.
5. Coincident 1/4/8/16 islands with 1/4/8 candidates per island and a remote valence-256 non-manifold hub.
6. 500 deterministic randomized valence/non-manifold cases.
7. High-valence background hubs at valences 8/32/128/512/2048 and face multiplicities 1/3, paired with 1/8/16/24/32/64 valid candidates.

## Exact host results

- Existing D08 batch-collapse, conflict-index and incidence-index suites: 50/50 PASS.
- New high-valence suite: 11/11 PASS.
- Combined suite: **61/61 PASS**.
- Python compile: **11/11 PASS**.
- Randomized topology seeds: 500; exact per-candidate result/exception parity against certify_candidate.
- POINT→EDGE and POINT→FACE incidence membership matched the independent scan on all enumerated high-valence stress meshes.
- No source mesh mutation detected.

These tests prove only parity with the current host oracle. They do not certify arbitrary geometry or actual Blender output.

## Candidate-certification behavior observed

- A positive candidate with more than two incident edges is rejected by the unchanged exactly-two-incident-edges rule, identically in scan and indexed paths.
- Two incident edges with more than one incident face are rejected by the unchanged exactly-one-incident-face rule.
- A candidate can still certify when another edge inside its closed one-ring is shared by four faces. The current host oracle does not enforce global manifoldness or edge-to-face multiplicity.
- A candidate can certify on a zero-area face if its own source segment passes the existing collinearity predicate. The current host oracle does not test whole-face area.
- Repeated face-loop vertices retain the exact current oracle result/exception; no new topology policy was introduced.

**Important limitation:** this is exact parity, not a claim that the above non-manifold/degenerate cases are safe production geometry. The incidence index mirrors the existing oracle and must not silently add a new rejection rule. An optional stricter edge-to-face diagnostic may be studied separately; any behavior change to candidate eligibility requires owner approval.

## Paired CPython full-certification timing

60 fixtures, 2 warmups and 9 interleaved paired repetitions per strategy. Each fixture contains a valid candidate grid plus a separate high-valence hub; face multiplicity 3 is a synthetic non-manifold stress case.

| Candidates | Scan median | Build index + certify median | Index wins |
|---:|---:|---:|---:|
| 1 | 0.0439 ms | 0.3036 ms | 0/10 |
| 8 | 0.3908 ms | 0.5953 ms | 0/10 |
| 16 | 1.0818 ms | 0.9952 ms | 6/10 |
| 24 | 1.7778 ms | 1.3216 ms | 10/10 |
| 32 | 2.5284 ms | 1.7003 ms | 10/10 |
| 64 | 7.4705 ms | 3.2996 ms | 10/10 |

The index build is consistently more expensive for 1–8 candidates. At 16 the result is mixed. It wins all ten 24/32/64-candidate fixtures in this synthetic matrix. This supports the earlier host-only crossover observation, but does not justify a product threshold: the roadmap's typical workload is 1–12 cuts, and the model does not include Blender data access, Boolean, GN evaluation, mesh extraction, or final cleanup.

## Open semantic boundary

D08-ORACLE-MANIFOLD-SCOPE (not a product change): should candidate certification remain exactly the current two-edge/one-face/provenance/collinearity contract, or should a future explicitly approved contract additionally reject non-manifold edge multiplicity or degenerate incident face loops? Current evidence only identifies the boundary; no choice is assumed and no implementation change is made.

## Native blocker and next step

The required binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent; /workspace is not mounted. Blender 5.3.0 build 02f0899d78e3 was not launched. The corrected 40-case 0.1.0 geometry rerun, actual Boolean POINT/EDGE correspondence, paired cleanup/seam certification, FLOAT partition, native 1/4/8/16 island accumulator/performance and GUI layout remain NOT RUN.

When the exact build is available: verify version/build, run the unchanged 40-case 0.1.0 baseline first, then native D08 probes. Until then, keep this work as host-only research and do not modify product behavior.

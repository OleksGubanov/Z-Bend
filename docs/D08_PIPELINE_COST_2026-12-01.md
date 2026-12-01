# D08 — full host pipeline: Pairwise vs exact Bitset

Date: 2026-12-01  
Frozen product baseline: `367aacffa24b4267b82b87262c35d538a687687f` (`v0.1.0`)  
Scope: **host-only prescribed-topology model**, not Blender/GN performance.

## Question

The previous valence study timed only conflict-graph construction. This study includes the entire reference-model path so that graph-only wins are not mistaken for end-to-end wins:

1. discover positive generated-point birth IDs from the model ledger;
2. certify every candidate with the same exact persistent-ID/EPS checks;
3. build/resolve conflicts;
4. assign deterministic first-fit batches.

Pairwise follows the existing reference `color_candidate_batches`: certify candidates, then test closed POINT/EDGE/FACE set intersections while placing each candidate. Bitset certifies the same candidates, materializes exact symmetric adjacency masks, then performs first-fit with integer masks. No spatial buckets are used.

## Reproducibility

- Runtime: CPython 3.13.5, Linux x86_64 (`Linux-6.18.64-x86_64-with-glibc2.41`).
- Fixture matrix: 162 cases = 6 ring sizes (4/8/16/32/64/128) × 9 candidate counts (1/4/8/12/16/24/32/64/128) × 3 conflict patterns (`disjoint`, `chain`, `clique4`).
- Seed base: `2026120125`; deterministic per-fixture derived seed is recorded in the fixture builder inputs and full fixture digest.
- Full pipeline, graph and coloring methods are paired/interleaved; one warmup; 3 repetitions at 1–16 candidates, 2 at 24–32, 1 at 64–128. The high-count timing samples are exploratory single-repeat measurements, not a stable microbenchmark.
- Discovery and certification stage timings use one warmup and the same per-count repetition count; they are not a competing-method comparison.
- The branch keeps pointer files for the exact fixture SHA-256 list and per-fixture timing CSV; both full members are in the attached archive and are identified by member SHA-256 in `research/d08_pipeline_cost_manifest.json`. The compact aggregate is in `evidence/d08_pipeline_cost_summary.json`.

## Correctness results

- 162/162 fixtures: discovery, exact graph, coloring and complete pairwise/bitset pipeline outputs match.
- 200 additional randomized full-pipeline seeds: no mismatch.
- 20 candidate-order permutations on a dense 64-candidate fixture: deterministic batches preserved.
- Fail-closed cases: bad EDGE birth witness and positive-birth loose point are rejected by both paths; zero-birth loose point is not treated as a candidate.
- Input meshes are not mutated; EPS remains exactly `1e-6`.
- Full host suite: 58/58 PASS; Python compilation: 6/6 PASS.

## Full-pipeline timing

Values below are medians of the 18 fixture medians for each candidate count. Ratio is pairwise time divided by bitset time; above 1.0 means bitset was faster.

| Candidates | Pairwise full (ms) | Bitset full (ms) | Pairwise / Bitset | Bitset wins |
|---:|---:|---:|---:|---:|
| 1 | 0.0335 | 0.0541 | 0.599× | 0/18 |
| 4 | 0.1308 | 0.1830 | 0.730× | 1/18 |
| 8 | 0.3327 | 0.3946 | 0.737× | 1/18 |
| 12 | 0.5117 | 0.7055 | 0.762× | 0/18 |
| 16 | 0.8883 | 1.0910 | 0.812× | 3/18 |
| 24 | 1.4277 | 1.6981 | 0.861× | 3/18 |
| 32 | 2.2358 | 2.8292 | 0.954× | 6/18 |
| 64 | 7.2409 | 6.5979 | 1.086× | 17/18 |
| 128 | 24.0238 | 18.9918 | 1.267× | 18/18 |

## Stage medians

The following are medians across the 18 fixtures for each candidate count; they are separate stage measurements, not additive wall-clock decompositions.

| Candidates | Discovery (ms) | Certification (ms) | Pairwise graph (ms) | Bitset graph (ms) | Pairwise coloring (ms) | Bitset coloring (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.0013 | 0.0266 | 0.0007 | 0.0188 | 0.0005 | 0.0006 |
| 4 | 0.0022 | 0.1169 | 0.0052 | 0.0567 | 0.0046 | 0.0016 |
| 8 | 0.0039 | 0.2480 | 0.0206 | 0.1256 | 0.0188 | 0.0024 |
| 12 | 0.0059 | 0.4156 | 0.0572 | 0.2234 | 0.0471 | 0.0037 |
| 16 | 0.0071 | 0.5755 | 0.1244 | 0.3557 | 0.0904 | 0.0045 |
| 24 | 0.0109 | 1.0036 | 0.3004 | 0.4909 | 0.2258 | 0.0067 |
| 32 | 0.0145 | 1.9046 | 0.6518 | 0.6051 | 0.4997 | 0.0097 |
| 64 | 0.0278 | 4.6502 | 2.2301 | 1.2809 | 2.0181 | 0.0162 |
| 128 | 0.0560 | 15.6088 | 10.2201 | 2.9274 | 9.7017 | 0.0333 |

## Interpretation

- For the typical 1–12 candidate workload, pairwise wins all 18 fixtures at each count. Bitset graph construction overhead is not repaid.
- At 16–32 candidates the aggregate is still pairwise-favorable or near parity; fixture-specific wins are mixed. There is no robust low threshold.
- At 64 candidates bitset wins 17/18 fixtures, but the median full-pipeline gain is only about 8.6%.
- At 128 candidates bitset wins all 18 fixtures and the median full-pipeline gain is about 26.7%.
- The graph-only advantage does not carry through unchanged: at 128 candidates pairwise graph build is about 10.22 ms versus 2.93 ms for bitset, and pairwise coloring is about 9.70 ms versus 0.033 ms for bitset. However candidate certification itself is about 15.61 ms in this model and dominates much of the complete indexed path. That is why the full-pipeline gain is only 1.27× rather than the much larger graph-only ratio.

**Decision:** do not add bitset or an adaptive switch to the product for the expected 1–12 / occasional 24 workload. The next host-only optimization question should target reusable candidate-incidence indexing for certification, with byte-for-byte/canonical Candidate equality and fail-closed tests against `certify_candidate`. Product adoption still requires native Blender 5.3.0 A/B and full attribute/topology gates.

## Limits and blockers

This model scans a synthetic `point_birth` ledger and uses a synthetic prescribed topology. It does not exercise Blender Boolean birth attributes, native POINT/EDGE correspondence, GN node evaluation, UV/normals/materials/sharp/seam transfer, triangulation, cleanup/seam certification or dirty modifier performance. It does not certify R40–R43 or any V01–V16 gate.

Required Blender binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent and `/workspace` is not mounted. Native geometry rerun and D08 native probes remain `NOT_RUN`; no alternate Blender was used.

No product code, public socket, requirement, workflow, main, tag, release asset, pre.5 or historical TEST20/22/23/24 was changed. No Actions, CI, paid service, release, merge or promotion was used.

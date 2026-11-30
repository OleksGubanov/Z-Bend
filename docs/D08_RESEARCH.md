# D08 research after frozen Z-Bend 0.1.0

Status: isolated research only. Host-only seam-kernel and static-layout candidates are documented; no product source, public socket, modifier default, release asset, or frozen ref is changed.

## Immutable baseline

- `main` and `v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`
- `z_bend.py` Git blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`
- Released asset: `z_bend.py`, 545888 bytes
- Runtime required for native work: Blender 5.3.0 build `02f0899d78e3`

## Frozen D08 path inspected

| Source function | Lines in frozen `z_bend.py` | Observed responsibility |
|---|---:|---|
| `build_axis_cut` | 2880–3120 | One triangular Mesh Circle cutter; the same cutter feeds FLOAT Difference and Intersect; remove cutter faces, strip face-less remnants, R26 plane-local Merge at `EPS_MERGE = 1e-6`, then validate retained faces against the actual plane. Production X path can defer weld to the original-island end. |
| `build_cut_birth` | 3163–3238 | Re-derive POINT birth from nearest prior POINT and actual coordinate; re-derive EDGE birth from nearest prior actual EDGE, with both output endpoints checked against the same predecessor segment. Ambiguous lineage remains `-1`; Boolean-interpolated integer IDs are not trusted as provenance. |
| `cleanup_cut_candidate` | 3239–3255 | Necessary condition only: positive point birth, exactly two incident edges, and both edge birth IDs equal the point birth. |
| `build_cleanup_one` | 3331–3493 | Serial one-point collapse. Protects source/coincident points, seam/sharp edges and unsuitable faces; checks collinearity, strict segment interior and UV; prepares POINT/EDGE/FACE/CORNER identity maps; accepts only after count, coordinate and correspondence certificates. |
| `build_cleanup_slice_vertices` | 3494–3527 | Repeats one safe collapse at a time and stops when no safe candidate remains. |
| `build_cut_boundary_agreement` | 3528–3570 | Selects current-step cut-born open boundary edges, requires equal counts, then checks nearest-edge midpoint correspondence and both endpoints (direct or reversed) in both directions. |
| `build_peel_pair` | 3571–3631 | Cleans both unwelded halves independently; commits both only if cleaned boundaries agree. Otherwise retains both raw halves only if their original boundaries agree; otherwise marks the cut invalid. |
| `build_axis_repeat` | 3646–3791 | Immutable ordered cut plan, center-out iteration, sticky partition validity, optional completed-left-part instance accumulation, one realization before the original-island end weld, final plane and seam checks. |
| `build_island_slicing` | 4392–4485 | Iterates original Mesh Islands independently, accumulates with sticky all-islands validity, and joins without cross-island welding. |

## Research tracks

### 1. FLOAT partition

The frozen primitive performs two native FLOAT Boolean operations against one shared triangle and then joins their outputs. The next native profile must separate: cutter construction, Difference, Intersect, cutter-face deletion, remnant stripping, R26 merge, face-plane validation, and downstream provenance/cleanup. Measure dirty modifier evaluation separately from graph build and evaluated-mesh extraction. No Boolean may be skipped or replaced based on an unverified timing hypothesis.

### 2. Exact POINT/EDGE birth correspondence

The source deliberately re-derives provenance after Boolean. POINT lineage uses a nearest prior point plus the `1e-6` coordinate witness; a point not matching prior geometry receives the current step only when it lies on the actual cut plane. EDGE lineage uses the output edge midpoint to select one prior actual edge, then projects both output endpoints onto that same segment. Only two endpoint witnesses inherit the predecessor birth. A new edge requires a midpoint away from that predecessor and both endpoints on the actual plane. All other cases remain unknown (`-1`).

The host oracle models these decisions and conservatively rejects ambiguous nearest-distance ties. That tie rule is a research guard, not a claim about Blender's exact `Sample Nearest` tie behavior. Any candidate acceleration must preserve the same predecessor identity and both endpoint-on-segment witnesses; interpolated integer attributes are not evidence.

### 3. Paired cleanup and seam certification

The frozen implementation compares edge counts and uses nearest-edge matching with both endpoints in either orientation, in both directions. A stricter host-only candidate checks for a **unique one-to-one edge bijection**. It rejects ambiguous duplicate-edge correspondence that a nearest-only check could potentially map many-to-one. This is a hypothesis to test natively, not a confirmed product defect and not a replacement for the current certificate. Any native candidate must retain the existing cleaned-pair / raw-pair / invalid-cut decision exactly unless a separate owner decision changes it.

### 4. Island accumulator

The source keeps original islands independent and accumulates validity with logical AND. The D08 peel path can accumulate completed left parts as identity instances and realizes them immediately before the existing per-island end weld. A separate candidate may test instance accumulation at the outer original-island dispatch, but must preserve original island order, sticky validity, no cross-island weld, all named attributes and final topology. No host identity model proves Blender instance attribute behavior.

### 5. Parallel collapse batches

The host oracle admits a batch only when every one-ring is closed, all affected POINT/EDGE/FACE/CORNER sets are pairwise disjoint, destinations and retained-edge targets are unique, and candidates do not occur inside another candidate's one-ring. The result is sorted by original source index. This is only an eligibility filter. A native batch still needs complete per-domain identity maps, UV transfer, face/corner data certificates, count checks and exact A/B against the serial baseline. Any uncertain collapse remains on the frozen serial path.

## Host-only evidence

- Python: CPython 3.13.5
- Host oracle: 47/47 tests PASS; 0 FAIL; 0 SKIP
- `py_compile`: PASS for the host oracle and its tests
- Fixture matrix: 40 planned cases = 2 complexities × 4 island counts (1/4/8/16) × 5 cut counts (1/4/8/12/24)
- Fixture manifest SHA-256: `35b690afd9a0214fe986ac68e589537a48809b78d6785d56a6cde8b1dcc5447c`
- Host test log SHA-256: `a971d9960fdbcb47d788068bf824e40cce4b006fb30415bee832ae56b5a52c08`

These tests validate pure-Python lineage, seam-matching, batching eligibility, island-order/validity and fixture-manifest models. They do **not** execute Blender, Geometry Nodes, FLOAT, attribute transfer, depsgraph evaluation, or performance benchmarks.

## Native blocker and next action

The required executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is absent in the available runtime; `/workspace` itself is not mounted. No Blender process was started and no other Blender version was substituted. Therefore all 40 native fixture cases, whole-root A/B, corrected full geometry rerun, GUI layout and dedicated performance measurements remain `NOT RUN`.

When the exact executable is available: verify `blender --version` and build hash first; run a baseline self-control on all 40 cases; profile six warmed interleaved pairs after two warmups; then prototype one isolated candidate at a time. Compare against exact 0.1.0 for topology, coordinates within `1e-6`, oriented faces, every UV layer, per-corner normals, materials, smooth/seam/sharp flags, arbitrary POINT/EDGE/FACE/CORNER attributes, warnings and per-island validity. Follow each D08 candidate with all 46 public socket IDs, Selective/Only Selective, Preview and R42 gates. Keep pre.5 and TEST17 only for their already-established unchanged cases.

## 6. Unique seam-matching kernel (host-only candidate)

The stricter host oracle previously found one perfect edge matching, then reran the matching search once for every selected matched edge to prove uniqueness. That is a useful certificate but repeats work on large ambiguous-adjacency graphs.

The isolated candidate in `research/d08_seam_certificate.py` keeps the same endpoint test (direct or reversed, Euclidean distance `<= 1e-6`) and the same deterministic initial Kuhn matching. It then contracts each matched right vertex to its matched left vertex. Every unmatched edge becomes a directed edge between left vertices. A second perfect matching exists exactly when this directed graph contains an alternating cycle. Kahn's algorithm checks the resulting graph in O(V+E) after the initial O(VE) matching. The existing host oracle remains unchanged.

Evidence:
- `tests/test_d08_seam_certificate.py`: 8/8 PASS, 0 FAIL, 0 SKIP.
- Exhaustive comparison against brute-force permutation counting: 66,066 square bipartite graphs for sizes 1–4.
- Geometry adapter agrees with the previous host oracle on all retained seam fixtures, including reversed endpoints, order changes, duplicate ambiguity, empty seams and EPS boundary.
- Host-only synthetic triangular unique-matching stress, 2 warmup pairs + 6 interleaved pairs (median ms):

| Vertices | Candidate edges | Repeated-rematch oracle | Alternating-cycle candidate | Median ratio |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0.002323 | 0.002929 | 0.79× (candidate slower) |
| 4 | 10 | 0.009304 | 0.007426 | 1.25× |
| 8 | 36 | 0.041747 | 0.018722 | 2.23× |
| 16 | 136 | 0.459896 | 0.066083 | 6.96× |
| 32 | 528 | 3.675663 | 0.299048 | 12.29× |
| 64 | 2080 | 45.420188 | 1.493802 | 30.41× |

This is a Python graph-kernel microbenchmark, not Blender Geometry Nodes or full modifier timing. Small cases can be slower; timings have host noise. It does not prove native seam speed or attribute correctness. Keep it research-only until a native seam fixture proves exact equivalence to the frozen decision.

## Host evidence update (30.11.2026)

- Seam kernel: 8/8 host tests; 66,066 exhaustive graph cases; `py_compile` PASS.
- Layout source model: 7/7 host tests; 5,000 deterministic random DAGs and 1,000 random center layouts; `py_compile` PASS.
- Combined new seam/layout suites: 15/15 PASS.
- Static layout checks verify nonnegative columns, every dependency edge moves forward, each node appears once, cycles fail closed, and center alignment retains the source's 64-unit clearance.
- These are source-derived host properties only. No GN graph was generated; no GUI or actual node dimensions were measured.
- Evidence: `evidence/d08_seam_uniqueness.json`, `evidence/d08_seam_uniqueness.log`, `evidence/d08_layout_host.json`, `evidence/d08_layout_host.log`.

The 40-case Blender matrix remains `PLANNED_NOT_EXECUTED`. No native FLOAT, provenance, cleanup, seam, island, A/B or performance gate is closed by these host-only results.


## Host-only midpoint spatial index candidate (30.11.2026)

This isolated candidate reduces candidate-pair construction for the **strict research unique-seam bijection oracle**. The linear A/B reference is the host seam_adjacency_linear predicate plus the same has_unique_perfect_matching implementation. It is **not** the frozen product seam algorithm and is not a Geometry Nodes implementation.

The candidate uses the fact that if both endpoints of two edges match within EPS (direct or reversed), their midpoints must also be within EPS. It uses a 2*EPS cell width and a 27-cell neighborhood only as a necessary-condition prefilter; every candidate still passes the exact direct/reversed endpoint predicate. Non-finite or numerically unsafe inputs fall back to the linear reference. Each original island is certified independently; edges are never pooled across islands.

Evidence files:
- research/d08_seam_spatial_index.py
- tests/test_d08_seam_spatial_index.py
- research/bench_d08_seam_spatial_index.py
- research/d08_seam_spatial_index_manifest.json
- evidence/d08_seam_spatial_index.json
- evidence/d08_seam_spatial_index.log

Results on CPython 3.13.5:
- 9/9 unittest cases PASS; compile PASS.
- Exact adjacency-list equality against the linear reference for 2,000 deterministic random sets plus 1,000 broad-scale random sets.
- 20 island/cut matrix cases: 1/4/8/16 islands × 1/4/8/12/24 cuts. Additional checks cover EPS and negative-cell boundaries, midpoint collisions rejected by endpoint witnesses, non-finite/unsafe fallback, empty/mismatched inputs, duplicate ambiguity, independent islands and sticky failure.
- 20 paired host benchmarks; 2 warmup pairs and 6 interleaved measured pairs per case. Median of per-case paired speedups: **3.630199x**; range **0.939479x–11.535252x**; 16 cases faster, 4 slower. The smallest 8-edge-per-island cases are slightly slower (about 0.94–0.99x); the largest 96-edge-per-island cases are about 10.5–11.5x faster.
- Timing covers only Python adjacency construction plus the same unique-matching kernel. It does not measure Blender, FLOAT Difference/Intersect, cleanup, attribute propagation, depsgraph, modifier evaluation or GUI.

Artifact SHA-256:
- Fixture manifest: e6636a2f67b1acbecabfffa98ea0131a7f9671b9b995be039250637af199be15
- Candidate module: 99b48ee1a1ecb1c54f6ccecca6601eb2bc1ca8bcfb3e157f7194daf97c2741c9
- Test source: c7e84ec863722bd8fb33002a95e7f4bdeb0809d7f1086b375a5fa821fbb56a33
- Benchmark source: 0605d3080bcc67374c27ab50a55687697a7068c1d5c614d44f45289a31e25c2c
- Evidence JSON: cb2a3a47b1d9294ad17a6cf98a8dff7fd79b6bd942b3e325d9ac38377d07ac85
- Evidence log: bd94768f1db0c058de31bd0d3e439b1d93f285a1b2846b53b5392a83d2f45760

Keep this candidate research-only. The native Blender 5.3.0 build remains unavailable; no product code, public input identifiers, geometry, UV, materials, normals, attributes, topology or warnings were changed or certified by this host pass.


## Host-only streaming spatial preflight candidate (30.11.2026)

Added an isolated candidate at research/d08_seam_spatial_streaming.py. It replaces the full-input temporary points, coordinates and scaled-coordinate lists used only by the existing midpoint-index safety preflight with a streaming scan over endpoint components. It preserves the same scaled-coordinate bound (2**50), linear fallback, midpoint buckets, 27-cell neighborhood, ascending candidate order and exact direct/reversed endpoint predicate. No geometry, Boolean, cleanup, seam policy or product source changed.

Evidence:
- tests/test_d08_seam_spatial_streaming.py: 5/5 PASS, 0 FAIL/ERROR/SKIP; 10,000 deterministic exact-adjacency comparisons against the existing midpoint index; EPS/negative-cell/scaled-limit boundaries; NaN/Inf/unsafe fallback; empty/mismatched input; independent 1/4/8/16-island behavior.
- py_compile PASS for candidate, tests and benchmark.
- Paired CPython 3.13.5 benchmark: 2 warmup pairs + 11 interleaved pairs, 12 configurations (1/4/8/16 islands × 128/512/2048 edges per island). Median of per-case paired ratios 1.081227x; range 1.043971x–1.138921x; 12/12 cases faster in this run.
- tracemalloc at 2048 edges per island: estimated temporary allocation above retained adjacency output reduced by 68.04% in each 1/4/8/16-island case. This estimate is Python allocation accounting, not process RSS.
- Evidence JSON Git blob: 3e9a5ad18011c0d4dd5db81790d9b8971a9fe01f. Evidence log Git blob: 60575e47045a9b45315aa7edc9adc8acf166100c. Fixture manifest: research/d08_seam_spatial_streaming_manifest.json.

SHA-256:
- Manifest: fadd8c3d302b09592241a10d5da197b31e01e54b9d4e82bf5afd792d0b122278
- Candidate: 34c0e6b3fd388467743ff1cd283cd0feedd8a88579d53b85ba8db037c4f51910
- Tests: 830f2678d035d52dde0148dca5ed3c42a8df8bf142845fbd6487ab4baa9152b0
- Benchmark: 47ce33f1e529d3dc60ec8b7d1e570dd7bacf634d01c45e94f53c89157e29ee68

This is a Python microbenchmark against the previous host-only midpoint spatial index, not against the frozen product seam implementation. It uses synthetic edge fixtures, not Blender FLOAT output. Keep it research-only until actual Blender 5.3.0 seam edges are compared against exact 0.1.0. Native performance, topology, UV, materials, normals, user attributes, warnings and GUI remain untested.


## Independent linear-oracle cross-check of the D08 midpoint preflight (30.11.2026)

The previous streaming preflight tests compared the streaming candidate with the earlier midpoint spatial implementation. This additional check uses the unchanged O(L*R) seam_adjacency_linear as an independent oracle for both the original midpoint spatial index and the streaming candidate.

Evidence:
- tests/test_d08_seam_spatial_linear_oracle.py: 3/3 PASS, 0 FAIL/ERROR/SKIP.
- 20,000 seeded randomized edge-set fixtures across EPS, zero/negative/non-finite/tiny tolerances and mixed coordinate scales.
- 50,000 adversarial fixtures near the maximum accepted scaled coordinate: 25,000 guaranteed positive and 25,000 guaranteed negative represented endpoint matches, with direct/reversed endpoint order.
- 25 EPS-axis boundary pairs including nextafter on both sides.
- 70,025 fixture sets; both spatial candidates compared with the linear oracle (140,050 exact adjacency-result comparisons).
- CPython 3.13.5, Linux x86_64; test time 9.552 s, process time 10.33 s; py_compile PASS.

Fixture correction recorded: an initial draft assumed a requested radial 1.05*EPS offset at a very large X coordinate must remain greater than EPS after float representation. Quantization made that expectation invalid. The final fixture uses exact nextafter ULP steps plus a small Y offset to guarantee represented positive/negative cases. This was a fixture-design failure, not a product or oracle mismatch; the rejected draft is not counted in PASS totals.

SHA-256:
- Test: 536e0829c41d7c56a721de66cbb670250656eb61028a1f5a0b79cf725fad856e
- Manifest: e1adcae41641cca405b627c92a69d8f803ade8598d9ad9a080cfbd9dc82889d8
- Evidence JSON: 59951ef92d34a76b9a97dcd210ba0835866a7016391ffeec1a7b1bf4d960aa61
- Evidence log: fb78bfaa16c1d064722e56da97a50982f4e1762a73b2da669b98828a019fc23d
- Candidate module remains 34c0e6b3fd388467743ff1cd283cd0feedd8a88579d53b85ba8db037c4f51910; unchanged spatial-index blob dbaf82f842fbe0e768a6e1926d13e91d6cee5c3d.

This is still a host-only adjacency proof for the research prefilter, not the frozen product seam algorithm and not Blender FLOAT/Geometry Nodes. Native geometry, topology, UV, materials, normals, arbitrary attributes, warnings, 46 public socket IDs and GUI remain NOT RUN. Keep all candidates research-only.


## D08 island-isolation oracle addendum (30.11.2026)

The independent linear-oracle suite now also exercises overlapping seam coordinates across 1/4/8/16 original islands. Each island adjacency is evaluated separately: identical local seams remain a single local match, while pooling them would create a complete cross-island adjacency graph. A deliberately broken island produces an empty adjacency row; a host-level Boolean fold remains false in forward and reverse order (not the GN accumulator).

Updated host results:
- 4/4 test methods PASS, 0 FAIL/ERROR/SKIP.
- Added 29 island-local edge-pair checks across 1/4/8/16 islands, four pooled-overlap configurations and four broken-island configurations.
- Total candidate-vs-linear adjacency comparisons: 140,137.
- Test SHA-256: 5f5831db1d9866cf5f5e5add6fe40516cfbac4dc516b1d3a5fd6378823450a40
- Manifest SHA-256: 4f2209fec475f206d35ce30d86e2a908ccd701662490df98d4d7e29e318135c7
- Evidence JSON SHA-256: b2da56d3d5c63b45a7396e56cb741b2f547c0180ed1ea1fabe6c861d73d45ee8
- Evidence log SHA-256: aedd893f572964a302a94b481aa4474945153c2a91f737d19c08b0fddbc8394d
- Candidate source remains unchanged at SHA-256 34c0e6b3fd388467743ff1cd283cd0feedd8a88579d53b85ba8db037c4f51910.

Successful final-code timings were 9.707 s / 10.58 s and 9.313 s / 10.00 s (test suite / process). CPython 3.13.5; py_compile PASS. This remains host-only research; no Blender or product geometry was evaluated.


## D08 evidence precision note (30.11.2026)

The fourth test is named test_04_overlapping_island_adjacency_is_not_pooled. It compares adjacency independently per original island and demonstrates why pooling overlapping islands would create cross-island ambiguity. Its sticky-validity assertion is a host-level Boolean fold only; it is not the Geometry Nodes island accumulator. The test does not call the unique perfect-matching certificate.

Local scratch harness note: the unchanged spatial-index module imports has_unique_perfect_matching, so the scratch harness supplied a minimal stub for that unused symbol. The tested adjacency functions do not invoke it. The committed repository test will run with the real unchanged certificate module. This distinction is included to avoid presenting the host adjacency check as full seam certification.

Final artifact SHA-256:
- Test: 058e1ef2cc6fa4707cb79a33983ee08d2bdd4d010a6d16760e4a60397410988b
- Manifest: 304a6102f1e7e9b12dfaad0cbd7f691f1715bceff5ea37a12099b35ca1462669
- Evidence JSON: ee0f1ed9bb403d4e2651abbf1eea11a92775eb221b73f649c4349d00f5af48c7
- Evidence log: 54190cfa0f398c8e984dabd998d80ec2a812a024ebf98d40cbee63fec8161c66

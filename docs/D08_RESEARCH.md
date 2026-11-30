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

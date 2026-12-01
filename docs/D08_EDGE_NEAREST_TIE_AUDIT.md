# D08 nearest-predecessor EDGE tie audit

## Scope

Host-only mathematical audit of the frozen build_cut_birth lineage branch. No product source, Geometry Nodes graph, public input, topology, warning, UV, material, normal or attribute behavior was changed.

Frozen baseline:
- main/tag commit: 367aacffa24b4267b82b87262c35d538a687687f
- z_bend.py blob: 1b972f313b8d2697274e28d194aad6d59c8f344c
- source SHA-256: 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- source size: 545888 bytes; tag v0.1.0

## Static source finding

In build_cut_birth the graph:
1. samples a predecessor POINT at each output point position;
2. samples one predecessor EDGE at each output-edge midpoint;
3. reuses that single sampled EDGE index for endpoint A, endpoint B and midpoint finite-segment checks;
4. inherits the sampled edge birth only when both output endpoints lie within EPS of that selected segment;
5. assigns the current cut birth only when the midpoint is away from the selected predecessor segment and both endpoints lie on the current cut plane;
6. otherwise retains -1 (unproven).

There is no multi-edge nearest-tie uniqueness certificate in this stage. The exact oracle from the previous checkpoint can test a fixed predecessor segment, but does not resolve which tied segment GeometryNodeSampleNearest selects.

The audit therefore enumerates the exact nearest set for binary32-quantized coordinates and evaluates the existing branch for each possible selected index. It does not assert that Blender chooses any particular tied index.

## Exact host method

Each input coordinate is first quantized to binary32. Exact dyadic integer scaling then computes squared point-to-finite-segment distances as rational values, including endpoint and degenerate cases. The minimum and all exact ties are enumerated without floating projection or square root.

The midpoint model rounds after vector ADD and multiplication by 0.5. The lineage branch uses exact finite-segment distance on the resulting binary32 inputs; this is an idealized geometric witness, not Blender's per-node FLOAT arithmetic.

## Results

Environment: CPython 3.13.5, Linux x86_64.

- Unit tests: **11/11 PASS**
- py_compile: **3/3 PASS**
- Deterministic runner: **4,096 fixtures**, seed 2026120112, 0.620374 s.

| Fixture | Result |
|---|---:|
| Symmetric parallel exact ties | 1,024/1,024 |
| Parallel ties with distinct inherited IDs produce different births | 1,024/1,024 |
| Parallel ties with same ID and same endpoint classification stay stable | 1,024/1,024 |
| Translated crossing fixtures retaining an exact tie | 931/1,024 |
| Crossing ties: inherited ID vs unknown -1 | 931/931 |
| Crossing ties: ambiguity persists even with same birth ID | 931/931 |
| Unique-nearest controls | 2,048/2,048 |
| Unique-nearest controls with ambiguous outcome | 0 |

The 93 crossing fixtures that ceased to be exact ties did so after binary32 coordinate translation/quantization. They remain in the manifest and are not counted as tie cases.

The parallel fixtures are deliberately sub-EPS adversarial geometry. They are not a frequency estimate for normal project meshes. They demonstrate that a one-index witness is not, by itself, a uniqueness proof.

## Engineering implication

A future native candidate may investigate a fail-closed ambiguity state before assigning inherited EDGE birth:
- if tied nearest predecessors yield different full lineage outcomes, mark the edge -1;
- compare the full branch outcome, not only birth IDs, because crossing ties can differ between inherited and unknown even when IDs match;
- do not delete or reinterpret geometry based on this host result.

A tie check likely requires extra spatial work or a different data organization. No claim is made that it can be implemented cheaply in Geometry Nodes. It must be measured and paired against the frozen 0.1.0 source in Blender 5.3.0 before consideration.

## D08 architecture and performance notes from static inspection

- Each X partition uses a FLOAT Boolean Difference and FLOAT Boolean Intersect, then joins the two partitions, strips Boolean remnants, performs the existing EPS plane-local merge and validates necessary postconditions.
- build_axis_repeat supports an instance accumulator for completed peel pieces, realizes immediately before the existing per-island end weld, and preserves the unprocessed right part as the next Boolean input.
- build_island_slicing separately iterates original mesh islands and joins their outputs without cross-island welding.
- build_cleanup_one contains topology, incidence, collinearity, seam/sharp, UV, point/corner/edge correspondence and named-attribute transfer checks. This audit does not recommend removing any of them.
- The graph builder's static layout code uses dependency-DAG columns, neighbor ordering, center alignment, wire clearance and frame placement. No GUI display or layout-overlap test was run.

No performance benchmark was performed. These observations do not establish full-modifier latency or the 16–32 ms target.

## Blockers and limits

- Official Blender 5.3.0 build 02f0899d78e3 binary is absent at the required path; /workspace is not mounted.
- No Blender version was launched or substituted.
- No native Boolean output, Sample Nearest tie order, actual POINT/EDGE correspondence, paired cleanup/seam certification, 1/4/8/16 island timing, GUI layout, or full 40-case geometry rerun was tested.
- This audit does not establish a product defect or a promotion-ready fix.

## Next exact step

When the exact Blender 5.3.0 build is available:
1. run the unchanged 40-case 0.1.0 geometry baseline;
2. instrument actual D08 predecessor EDGE indices, midpoint, endpoint distances and sampled birth IDs on the same Boolean outputs;
3. add native adversarial fixtures for duplicate/overlapping and crossing predecessor candidates;
4. compare the frozen single-index behavior with a native fail-closed tie certificate, recording any additional evaluation cost;
5. only after exact correspondence is established, continue paired cleanup/seam and 1/4/8/16 island benchmarks.

Promotion remains prohibited without explicit author approval.

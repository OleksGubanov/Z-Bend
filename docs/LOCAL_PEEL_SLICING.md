# TEST 16 / G3-68 — local ascending peel, paired cleanup and single final weld

29.11.2026. Author explicitly approved variant 3: cut only unprocessed right-hand geometry, clean both current halves, accumulate finalized left parts without intermediate welding, and weld once per original mesh island. Do not promote from the experimental branch or change production pre.4, TEST 14 or TEST 15.

## Native implementation
* Same canonical ordered per-island X plan, immutable source island bounds, native Boolean triangle and EPS=1e-6. OFF `Topology → Cleanup Cut Vertices` still uses pre.4's center-out Repeat. ON switches to the local ascending Repeat; D10 planar support cut scheduling does not change.
* First initialize all input EDGE and POINT birth attributes to 0. On each actual cut, re-derive the new point and edge IDs from the previous actual mesh before proceeding. Split the unwelded result into two FACE subsets. Both use only their local geometric data and the pre-cut active part as a protection witness; previous-cut points are preserved. Candidate has a positive POINT birth and exactly two incident EDGE IDs equal to that birth, and must satisfy the existing collinearity, attribute, UV, and face-validity guards.
* Capture eligible point mask before dynamic UV evaluation; store UV protection only on the mask and skip the UV node group if no topology candidate exists. Actual position/merge selection is confined to the chosen redundant point and its connected surviving endpoint. Existing data-transfer witness remains in force.
* Certify the fresh open cut boundary on each half: count edges marked with the positive current cut ID and verify matching actual endpoints in both directions (reverse orientation allowed) within EPS. Accept cleaned pair only if both boundaries agree. Otherwise retain both uncleaned halves only if their original boundaries agree. Incompatible raw and cleaned pair reports invalid, never an automatic alternative slicing solver.
* Repeat state: right part goes to the next Boolean; left part is appended to Completed (not a Boolean input). Last right part joins Completed. Existing selected per-island end weld runs once; final faces cannot cross a planned plane and known cut-born edges must have at least two incident faces. No global cross-island weld and no end-stage dissolution in D08 ON. No user mesh preprocessing, cutter/plane formula changes, or mandatory handling of invalid overlapping inputs.
* Preview Sliced Mesh and Slicing Cutters retain their meaning. No additional exposed settings.

## Native reproduction and evidence
Target Blender 5.3.0 build `02f0899d78e3`. Exact experimental generator SHA-256 `4d7bcfc384ef2ac87014756238a798f5917453cf9c4f073295b28f8c589206fd`. The artist's exact project mesh was not available: tests use prior public architectural fixtures and synthetic ancestry/UV witnesses. No general malformed-mesh guarantee; full stable V01–V16 acceptance stays open.

* [32 A/B window-frame cases](diagnostics/results/test-16/peel-ab.json): 192 excess vertices OFF, 0 ON; all 32 OFF/ON metric dictionaries exactly match TEST 15. No missing expected intersections, novel coordinates or changes in face count.
* [5 paired seam cases](diagnostics/results/test-16/peel-contract.json): bilateral removal, UV nonlinear one side (both raw sides retained), asymmetric raw segmentation but matching cleaned edges, invalid incompatible raw+cleaned seam, and already clean; UV on both layers unchanged on surviving corners.
* [24 provenance/protection and public Apply tests](diagnostics/results/test-16/cleanup-contract.json), [10 cutter cases](diagnostics/results/test-16/slicing-cutters.json), [8 island isolation cases](diagnostics/results/test-16/island-isolation.json), [38 architecture cases](diagnostics/results/test-16/architecture.json), [115 editing cases](diagnostics/results/test-16/editing.json) and 23 host unit tests passed.

## Timing comparison, D08 only
`tests/blender_53_peel_benchmark.py` compares TEST 15's exact release script (SHA c95a419c392679af1bcfe48f9287cdafb81c351ae017f04bb2873848706b9f69) with TEST 16 using identical geometry and alternating two well-separated station sets. Native dependency evaluation timed, no tree construction/extraction. Six trials per variant, first discarded, five median. Interleaved order, same Blender/2 threads. Other verification processes ran on the same host: timings illustrative, not a dedicated hardware guarantee. Every measured output agrees with TEST 15 in point coordinates within EPS, point/edge/face counts and surface area tolerance.

| Window / cut count | TEST 15 ms | TEST 16 ms | Ratio |
|---|---:|---:|---:|
| Original / 11 | 72.7 | 141.9 | 1.95 |
| Partial historical dissolve / 11 | 103.5 | 174.6 | 1.69 |
| Partial historical dissolve / 33 | 395.9 | 491.8 | 1.24 |
| All shared near-planar edges / 11 | 100.6 | 173.8 | 1.73 |
| Partial historical dissolve / 65 | 741.6 | 732.1 | 0.99 |
| Partial historical dissolve / 129 | 1779.0 | 1391.1 | 0.78 |

[Small/medium timings](diagnostics/results/test-16/benchmark.json) · [Long-series timings](diagnostics/results/test-16/benchmark-large.json). Per-cut pair/UV validation and bookkeeping outweigh savings for small meshes; work on the shrinking right part gives better scaling, about 22% less evaluation time in the 129-cut case. This is not evidence that TEST 16 is universally faster or automatically preferable on the artist's asset. Keep TEST 15 for direct comparison. Future experiment: cheap current-cut candidate early-out and avoid redundant certificate evaluation on identical unmodified boundaries, without weakening origin or UV safeguards.

## Full generator and package verification
* [Native single-process generator report](diagnostics/results/test-16/generator.json) and [gate](diagnostics/results/test-16/generator-gate.json): 57/57 distinct original cases PASS, exit 0 within the 600-second limit, exact generator and fixture hashes and schema verified; manual_qa_ready=false remains the formal full-stable gate.
* Independently reproduced partitioned coverage [57/57](diagnostics/results/test-16/generator-partitioned.json) from full-process cases 1–28 and original case shards 29–42 and 43–57.
* [TEST 16 draft](https://github.com/OleksGubanov/Z-Bend/releases/tag/untagged-9b5d925bbaa96578dee3): attached exact 510131-byte standalone `z_bend.py`, SHA-256 matches source above; main/pre.4 and TEST 14/15 drafts unchanged. Initial packaging job completed upload but its immediate release listing returned no matching object (exit 4). Verified draft and digest independently via GitHub API; packaging branch read-only verification now retries metadata and can verify an existing exact draft without replacing it.

## Author acceptance, pre.5 (29.11.2026)
The author manually verified the TEST 16 cleanup with 6, 7 and 8 Segments on his textured architectural window, including a more complex bent profile with Planar Supports Start and End and Beauty triangulation. No unwanted points were reported. This is the accepted workhorse result, not a universal theorem or full V01–V16 stable certification. Promote exact algorithm to pre.5; only file docstring and build label change. Subsequent experiments compare against this immutable reference; see [optimization roadmap](OPTIMIZATION_ROADMAP.md).

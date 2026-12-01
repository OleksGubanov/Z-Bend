# Z-Bend 0.1.0 — D08 integrated research handoff

## Branch identity

- Branch: impl/research-0.1.0-d08-evidence-map.
- Created directly from exact frozen release commit 367aacffa24b4267b82b87262c35d538a687687f.
- This is an evidence/coordination branch only. No product candidate, z_bend.py, GN graph, public socket, warning, R40–R43, release, tag or historical reference is changed.
- Existing D08 branches remain independent and untouched; their heads and merge-base checks are recorded in research/d08_gate_matrix.json.

## Frozen baseline and contract

- main and v0.1.0: 367aacffa24b4267b82b87262c35d538a687687f.
- z_bend.py Git blob 1b972f313b8d2697274e28d194aad6d59c8f344c; 545888 bytes; SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- R42: 0.02 BU only proportionally normalizes two conflicting positive public inputs before conversion/allocation. A zero opposite input does not trigger it. No reserve on geometry, Snap or Mapping. Preserve real stations, 1:1 Freeze, shared station, full straightening and existing incompatible-length Freeze message.

## Existing geometry evidence

The release record documents 26 planned geometry scopes passing across two local runs, not one all-green pipeline. Initial run: 25 PASS / 1 FAIL due only to the obsolete R42 editing oracle. Independent corrected editing rerun: 115/115 PASS without product changes. Unchanged A/B: 132/132 against pre.5 and 132/132 against TEST17; generator 57/57; Final Position 57/57; Selective stack 10/10; Preview 28/28; R42 30/30; host 36/36. The 11 historical non-strict TEST13 observations remain OBSERVED_DEFECT, not PASS. See https://github.com/OleksGubanov/Z-Bend/blob/main/docs/RELEASE_0.1.0.md.

## D08 research status

research/d08_gate_matrix.json is the machine-readable record of branch heads, exact candidate/test/benchmark hashes, fixture digests and result scopes.

- Seam adjacency: linear, midpoint-bucket, streaming and sample-guard host candidates agree on tested exact adjacency fixtures. Host benchmark results vary by workload; dense fallback can be slower. No candidate has been exercised on real Blender Boolean seams.
- Seam certification: degree-one peel matches independent exhaustive/permutation oracles on 66,066 exhaustive small graphs and 27,000 seeded random graphs. The 1.7795x median is matching-only synthetic CPython work. Owner choice between unique one-to-one EDGE correspondence and any perfect matching remains OPEN.
- POINT/EDGE birth: exact-rational and prescribed-topology host ledgers cover stable inheritance, current-cut candidates, ambiguity, endpoint reversal and repeated-cut lineage. Blender Sample Nearest domain/tie behavior is not inferred.
- FLOAT arithmetic: dyadic oracles cover fixed binary32 inputs but do not identify Blender's selected predecessor edge. The local-residual birth candidate retains false positives/negatives and is rejected for promotion.
- Island scope: host fixtures exercise 1/4/8/16 island partitioning, coincident coordinates and sticky validity. They do not execute the actual GN island accumulator.
- GN layout: static DAG/frame/routing checks are internally consistent on host graphs. Actual node dimensions, viewport fit, collapsed-group readability and visible wire intersections remain unmeasured.

No host-only benchmark is Blender evaluation or full dirty-modifier timing. No 16–32 ms result is claimed.

## Native blocker

The exact binary /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent in this run and /workspace is not mounted. Required target: Blender 5.3.0 build 02f0899d78e3. No other Blender version was used.

NOT_RUN: corrected 40-case 0.1.0 geometry rerun; actual FLOAT Boolean partition; actual POINT/EDGE birth correspondence; paired cleanup/seam certification on Boolean output; actual GN island accumulator; native 1/4/8/16 island matrix/performance; full dirty-modifier benchmark; standard/narrow GUI layout. Universal V01–V16 certification is not claimed.

## Next concrete sequence

1. Recheck the exact binary and verify --version/build before loading scripts.
2. Run unchanged 40-case 0.1.0 baseline and corrected geometry fixture first; retain logs, reports and fixture hashes, without changing product code.
3. On identical Boolean outputs capture FLOAT endpoints, Sample Nearest POINT/EDGE indices, predecessor endpoints, birth IDs and station values; compare with host hypotheses without assuming a nearest metric.
4. Compare current seam membership, linear adjacency, spatial buckets, Kuhn and degree-one peel; certify both sides, paired cleanup and final per-island seam closure.
5. Run native 1/4/8/16 island isolation/accumulator and warmed interleaved measurements. Separate graph build, evaluation and mesh extraction.
6. Run real standard/narrow GUI layout at readable zoom; retain screenshots and actual node/frame/socket dimensions.
7. Keep the seam-policy question open. No semantic change, merge or promotion without explicit owner authorization.

## Write safety

- No Actions, CI dispatch, runners, cloud or paid compute.
- All commits on this branch use [skip ci]; workflow files are not edited.
- No release, merge, PR, promotion or manual-QA handoff.
- The evidence validator prevents host-only evidence from silently becoming a native PASS and preserves TEST13 OBSERVED_DEFECT status.

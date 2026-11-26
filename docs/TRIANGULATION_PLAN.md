# D11 — candidate triangulation implementation and target acceptance plan
26.11.2026. Design only; no product code and no new UI. Author decisions 100/101/105/106/132/R27 are authoritative. [Audit17](MATH_AUDIT_17.md).

## Stage contract
Input: processed selected mesh after Planar Supports, WorkingSpace, relevant source bounds/GuidePair and actual source/final correspondence evidence. Output: same selected mesh triangulated only if enabled, Diagnostics. Never process False/loose bypass or read/reconstruct UV/materials. Native topology operations preserve user data; any experimental method must prove that. No extra vertices, no extra weld, no change of R26 Triangle Slicer. Source and final reflection must be independently justified; similar guide alone is not proof.

| Stage | Candidate representation | Requirement |
|---|---|---|
| D08/D09/D10 source reference | temporary geometry provenance field before deformation, native interpolation through actual cuts | no matching old transient indices; source coordinate interpolated on actual edge is not analytic inverse |
| D11 boundary read | current face corner count, ordered source/final corner records, actual vertex/edge access | sample real cyclic order, not independent unordered sets |
| D11 pairing | source mean X range (count bucket), joint cycle shifts, reciprocal unique candidate | exclude ambiguous unmatched; self pair separately |
| D11 common validity | two projected boundaries, valid triangle/diagonal masks, candidate n-gon DP | nonplanar projection validity is conditional, not universal; no invalid triangles forced |
| D11 Alternate | longitudinal quad strip graph from shared actual edges, compatible phase masks | R27 component parity; conflict uses Symmetric + diagnostic, no partial Alternate |
| D11 native quad emission | current corner parity of selected diagonal, disjoint FACE class flags | Fixed / Fixed Alternate two passes, designated Beauty remainder; preserve topology/data |
| D11 native n-gon emission | mathematical diagonal/triangle plan, self-pair plan if invariant | actual native route unverified; must implement authorized semantics or expose blocker, never invent fallback |
| D12 Finish | verified output and Diagnostics | remove reserved temp attrs from processed branch only; restore transform/flip as agreed |

Native quad pass order must retain selection of remaining untriangulated faces (captured flags plus current corner count), keep triangles and existing boundaries, and avoid per-face separate/rejoin geometry. For n-gon, do not reconstruct faces using independent mesh creation or transfer UV/material manually. No arbitrary epsilon-based global weld to fix topology. Choose exact geometric tie rules within approved product semantics only after proving native behavior, no arbitrary face index. DP maximin metric is a study, not a chosen product quality rule. Strip eligibility and phase orientation for slanted/nonmanifold strips still need native fixtures.

## Minimal native diagnostic suite before product generator
Requires separate explicit author permission under AGENTS.md. Scripts would build isolated small GN groups and test fixtures only, not full modifier/release; run in target 5.3 if available or provide for author to run. No modifications to production meshes.
1. P01 guide: 5-point wire, Mesh Bevel Profile input, semantic role station ordering, exact +/-180, no implicit clamp; collapsed edges/sharp profile.
2. P02 slicer: same-input FLOAT Difference/Intersect, cutter FACE provenance, R26 current-plane per-island Merge, attributes; actual missed-cut fixture from Audit11.
3. P03 quad tri: 2 face selections with Fixed/Alternate, actual corner indexing through native operations and randomization, concave quad valid diagonal, shared-edge topology, material/UV native retention, untouched False.
4. P04 n-gon tri: determine whether native 5.3 operations accept arbitrary selected existing diagonal plan without replacing polygon data, new vertices or weld; test common pair, self-symmetric central and disjoint valid plans. If unsupported record specifically which product requirement cannot yet be fulfilled; no silent replacement.
5. P05 provenance: capture source position before D09, support-plane cuts after D09; native field transfer and correct corner-cycle alignment, nonmanifold/duplicate and mirrored pair fixtures.
6. P06 API/schema: interface panels/menu/toggles, geometry field domain and Bundle/Repeat/diagnostic paths; compare 41 public logical sockets with SOCKET_MANIFEST, adaptive layout and no duplicate inputs.

These are target feasibility probes, not release tests. V01–V16 acceptance remains separate. No new product decision or release authorization implied by this plan.

## Native diagnostics 01 — scoped authorization and baseline
Author replied “продолжай” to direct request for isolated script permission; P01–P06 probe work authorized, not production generator. [Native diagnostics 01](NATIVE_DIAGNOSTICS_01.md), [script and running instructions](diagnostics/README.md). Actual 4.3.2 P03 known-diagonal two-pass succeeded 129/129, no vertices added; P05 native CORNER source reference passed in one fixture while POINT zeroed in both Boolean branches. D11 CORNER lineage is a promising candidate, target confirmation required. P04 actual modes only, arbitrary plan not yet executable. P01 5.3-only node unavailable; P06 limited capability. No R26/R27 change.

## 26.11.2026 — target-only native proof
Run P01–P06 only under Blender 5.3.x, not older/newer versions. Legacy 4.3.2 results are research clues only. Schema 2 runner reports partial observations as INCOMPLETE, validates exact case inventory and source/build identity, blocks manual QA. P04 arbitrary plan emission and P03 native dynamic correspondence still open, no R26/R27 changes. [Gate and handoff](BLENDER_53_TEST_GATE.md).

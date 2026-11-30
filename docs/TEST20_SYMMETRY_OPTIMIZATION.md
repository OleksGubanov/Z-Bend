# TEST20 / G3-72 — D11 optimization candidate, not a release

Base: author-accepted TEST17 / G3-69, unchanged source at
`905e1362b9f6a3ada61969303fb4bf53742b34b8` (SHA-256
`d47851b4b4652bdc153a5d8f7fec256c12faafb3935b03830b862da28a530442`).
Published pre.5 remains immutable. See [author acceptance](TEST17_FAST_CLEANUP.md).

## Scope

No change to D02–D10, cut locations, Boolean triangle FLOAT solver, island-local peeling or cleanup provenance, EPS, seam/UV guards, supports, orientation, public parameters, final diagonal ranking or warnings. Runtime checks that actually determine a valid result remain. Diagnostic exhaustive witnesses are retained for native A/B, not added to runtime. Do not promote without author authorization and native gate.

1. **Ordinary Symmetric quad correspondence**: one private record per quad, original face ID and minimum source X. Sort private records; do not reorder authored geometry. Cache reflected source and final corners once. Per FACE binary lower/upper bounds on rounded coordinate difference within 2 * TRI_MATCH_EPS. If an exact source corner-cycle match exists, the minima differ by no more than the conservative radius. Radius is only a broadphase, not a new match tolerance. Actual both-space distances and all reverse cyclic shifts use the original match tolerance. Count *all* hits; last hit by original FACE ID then cycle shift; require original reciprocal uniqueness. On unusual diagnostic tolerance or nonfinite key, use the complete private quad table. No new geometry solver or fallback. Common distributed keys eliminate most candidate tests; equal-X can still defeat narrowing. No speed multiplier claim from comparison counts alone.
2. **Alternate strip components**: certified class-1 edges alone define face connectivity; Edges to Face Groups plus integer grouped minimum FACE ID replaces iterative label propagation. Ineligible faces retain -1.
3. **Alternate roots**: two grouped reductions by island, exact lexicographic minimum (lower station, upper station) including all ties. No change to phase/conflict policy or graph geometry.
4. **N-gon processing**: filter candidates to >=5-corner faces; within native witness restrict child-triangle and parent scans to actual relevant records. Evaluate immutable parent simplicity once shared by native Beauty, Clip and Fan. Run common dynamic-programming feasibility only for unresolved emitted reciprocal pairs; do not calculate it when native paired topology already supplies the selected result. Keep native candidates and validity predicates.
5. D11 exact comparisons still determine output; debugging reports and old exhaustive paths live outside production dispatch. Do not eliminate correctness guards just because the user cannot see them.

## Gate

Host Python: 27/27, syntax passes. Host float32 broadphase exercises empty rows, duplicates, reversed cycles, range boundaries and coordinate scales; not Blender certification.
Native smoke compares actual old/new quad records (five fixtures), actual class-1 labels and lexicographic component roots (six fixtures), island isolation. Full root: 132 canonical cases against pre.5 and TEST17, including extra original island cases, user attributes of all four domains, UV/materials/sharp/seam/corner normals, counts and warnings. Existing generator, editing, architecture, cleanup/peel and layout checks retained/scheduled. Timing: full root TEST17 vs TEST20, 6/8/12 segments, OFF/Beauty/Symmetric/Alternate, original window, support dissolve and four islands, six dirty evaluations each after warm-up, alternated A/B ordering; time excludes generator and signature extraction.
Only Blender 5.3.0 build 02f0899d78e3. No native or speedup result at authoring time. Do not deliver as a manual-test draft before required native gate passes. Keep TEST17 as safe working basis. If the new index is slower on typical meshes, reject it, rather than weaken match requirements. A/B before release is not a per-evaluation product check.

## Execution status, 30.11.2026

Source commit `fa21e89c9865091c6115ec69aa8a7a0bda79f742`, SHA-256 `c639ad87d5f0fa1277100bb7e19475413098e7c8bbbbc0ebcd3a9cc802960a82`, Git blob `02d8d407d6da1c29de922b2f54bbf5578988ac59` verified against the local file. Host 27/27; native **NOT PASSED**. [Draft PR #3](https://github.com/OleksGubanov/Z-Bend/pull/3), [CI run 46330204599](https://github.com/OleksGubanov/Z-Bend/actions/runs/46330204599): initial smoke failed; full/performance skipped. Re-run failed in the same way. No step records, logs API returns 404 BlobNotFound, artifacts empty. Failure cause is not known; no verified Blender evaluation or performance result. Do not promote, publish, or request manual QA. TEST17 is unchanged and remains the accepted reference.

## Local native execution, 30.11.2026

The author provided the exact Linux Blender archive. Version/hash verified:
5.3.0 / 02f0899d78e3. The current candidate includes two native fixes:
- unique logical name for the second general-scope read in the common
  feasibility generator (no change to mathematical output);
- one wildcard node for the private `Z_Bend_QuadSearch*` namespace, replacing
  four exact-name removals that generated warnings on zero-face intermediates.

Current source commit `515a517aa9024e6762baf1db1af95086a24c64d1`, SHA-256
`b2b187700cd044cfed8bee4abb6b38256c077be2e0217c31ef773c22c2d42c91`.
Native zero-face, loose-only and 10 exact affected full-root rechecks passed.
The pre-wildcard revision passed 57 generator cases, 10 further geometry
suites, and produced provisional 2.93–3.82x whole-modifier Symmetric timings
on the window fixture (12 paired scenarios; same geometry/attributes/warnings).
The exact final revision needs its own full headless and graphical gate,
including clean timing. See [local pipeline](LOCAL_PIPELINE.md).
No Actions, no publication or merge, no manual QA admission yet.

## Published manual pre-release 30.11.2026
Author explicitly requested publication of exact TEST20 for manual trial while checks continue. [v0.1.0-test.20](https://github.com/OleksGubanov/Z-Bend/releases/tag/v0.1.0-test.20), source commit `515a517aa9024e6762baf1db1af95086a24c64d1`, exact script SHA256 `b2b187700cd044cfed8bee4abb6b38256c077be2e0217c31ef773c22c2d42c91`. This is not stable promotion. Main/pre.5 unchanged. No Actions. Full local Blender 5.3.0 native gates and all 36 timed A/B cases completed; GUI and production asset author check remain open. See [pipeline](evidence/test20-final/pipeline.json), [window](evidence/test20-final/performance_window.json), [dissolved support edges](evidence/test20-final/performance_support_dissolve.json), [four original islands](evidence/test20-final/performance_window_4_islands.json). Target 16–32ms not reached; continue on separate experimental branch.

# TEST22 / G3-74 — Selective final positioning

Status: development candidate, **not cleared for manual QA or release** (30 November 2026).
Source git blob `4e2eb7ccb5419998d6136e303474703f6b31e176`, SHA-256
`479351f68056ce342859d0fb43eb3102185c766a8158deb3ae8fda3e068d633f`.
Published TEST20, accepted TEST17 and main/pre.5 remain immutable.

## Contract

R40: FACE Boolean Selective is an operation boundary, not merely a deformation
mask. Bounds and bend calculations use the selected faces. Restore selected
geometry in D12, apply Final Position (Origin Anchor and Anchor Offset) to
that output only, then join the untouched bypass. All-False returns the bypass
without rejoining, and an invalid mandatory bend returns the incoming
geometry. Bent Guide retains its independent placement; the other preview
and Bounds rules stay unchanged. Cleanup Cut Vertices is an accepted feature;
its tooltip must not call the feature experimental.

TEST22 includes the TEST21 scheduling experiments; no additional change to
Boolean cutter, EPS, provenance, UV/seam protections, solver, cut plan,
symmetry or approved cleanup algorithm was made in this continuation.

## Targeted native evidence (Blender 5.3.0 build 02f0899d78e3)

Previous continuation: Final Position 57 cases; independent FACE Boolean
stack 10 cases, including four anchors, both modifier orders, exact bypass
with All-False and invalid second bend. Those targeted reports have the
same source hash as this branch. Full native geometry run was interrupted
before completion; this is not a release PASS.

New supplemental regression: [script](qa/blender_53_selective_boundary.py)
and [report](qa/test22-selective-boundary.json), **8/8 PASS**.
Two excluded flat quads share edges with the selected face, with one
attached loose wire and one isolated point. Two UV maps, POINT/EDGE/FACE/CORNER
attributes, material indexes, seam/sharp flags, corner normals and coordinates
of excluded faces and loose geometry are compared exactly. Z and Y axes,
all four anchors, nonzero offset; selected face genuinely triangulates to
16 faces. The source mesh is unchanged. Separation of a shared edge is
expected when independently moving the selected side.

Negative control: identical script on the exact published TEST20
(SHA-256 `b2b187700cd044cfed8bee4abb6b38256c077be2e0217c31ef773c22c2d42c91`)
fails at Z/Start: original excluded point (1.5, 0, 0) is moved to
(1.75, -0.5, 0.125), i.e. the Anchor Offset. This demonstrates that the
regression distinguishes the reported real defect from the candidate fix.
The additional script is deliberately a supplemental independent test,
not a modification of the active required pipeline manifest.

Reproduce:
```sh
/path/to/blender-5.3.0/blender --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python docs/qa/blender_53_selective_boundary.py -- z_bend.py /tmp/test22-boundary.json
```

## Release gates

Run the current local pipeline (headless for native geometry/timing;
full on a usable graphical environment for both layout tests). No
GitHub Actions, paid runners, or automatic publication. All suites,
both baseline comparisons and timing must finish; verify report/source
hashes. A headless pass cannot authorize packaging. Author's explicit
approval is required before publishing or promoting the release.

### Connected stack regression

[Script](qa/blender_53_selective_connected_stack.py) and
[report](qa/test22-connected-stack.json): **10/10 PASS** on the exact same
candidate. Unlike the disconnected original fixture, the two bending regions
share an authored edge; the second also shares an edge with a third excluded
region. Both modifier orders match independent evaluation of the two parts,
while the third region and loose wire/point remain unchanged. All four anchors,
both all-False cases and both invalid-second cases pass. Exact per-region
coordinates, topology, UVs, normals, material, seam/sharp and all four named
attribute domains are compared. The two new tests are supplemental to the
existing native gate, which remains mandatory. Earlier [57 placement and 10
independent stack reports](qa/test22-targeted-reports.json) are preserved.

Reproduce the connected stack case from repository root:
```sh
/path/to/blender-5.3.0/blender --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python docs/qa/blender_53_selective_connected_stack.py -- --source z_bend.py /tmp/test22-connected-stack.json
```

## Author manual QA checklist (after gate and authorization)

1. Existing real window fixture, Cleanup Cut Vertices ON/OFF; compare with
   accepted TEST17 and published TEST20. Tooltip must describe an accepted
   feature without the Experimental label.
2. Create two FACE Boolean attributes (e.g. Bend_A and Bend_B) on independent
   regions. Two Z-Bend modifiers, one attribute per modifier, different
   angles, anchor modes and nonzero offsets. Disable/enable only the second:
   the first result and unselected region must remain stationary.
3. Reverse modifier order; repeat on adjacent regions sharing a boundary.
   A moving selected portion can detach at a shared edge, but the original
   excluded portion must not move or lose its authored data.
4. Set the second mask to False and then trigger a known invalid bend:
   preceding valid stack geometry stays intact, with the correct warning.
5. Check editing with Modifier Link and multi-module scenes; compare real
   dirty evaluation with the measured baseline, not Python graph assembly.
   Desired Result evaluation 16–32 ms remains a target, not a certified result.

No stable promotion or replacement of the TEST20 asset without the owner's
separate decision.

## Subsequent optimization work (not part of TEST22)

Keep TEST22 source fixed until its acceptance; create a separate experiment
from the exact accepted baseline. Earlier TEST21 stage-profile evidence
isolated D08 slicing as the dominant cumulative cost (116.1 ms direct
sliced mesh versus 140.6 ms direct triangulated mesh in that environment).
Do not interpret those as exclusive node costs or as current TEST22 timings.

- Measure D08 per-cut partition vs POINT/EDGE birth vs paired cleanup/seam
  certification on the remaining right portion; time each in a diagnostic
  wrapper without replacing the production output.
- Investigate shared exact nearest-edge correspondence and local demanded
  fields, rather than trusting Boolean interpolation or removing proofs.
- For multi-island scale, benchmark the outer island accumulator separately;
  prior TEST18/19 experiments had mixed scaling and must not be presumed
  faster. Compare 1, 4, 8, and 16 islands and actual modifier stacks, keeping
  isolated topology and deterministic output order.
- Compare independent switches with native A/B before combining them.
  Include both the new connected-stack and disjoint-stack regressions.
  Respect all pre.5 / TEST17 invariants, explicit `EPS=1e-6`, and warnings.

This is an engineering work order, not an assertion of new measured speed.

## Fresh verification checkpoint

All required native geometry suites completed on the exact TEST22 source:
57 generator, 115 editing, 38 architecture, 96 anchors, 57 final position,
10 Selective stack, symmetry/isolation, cleanup/peel/cutters/support warnings,
and 132/132 direct whole-root equivalence against **each** pinned pre.5 and
TEST17 baseline. The 771 report records include historical non-strict
end-weld diagnostic observations, not all individual production passes.
Every mandatory geometry suite reports PASS. See
[local run checkpoint](qa/test22-native-progress.json).

Paired dirty Result timing (same local Blender process per fixture, two
threads, six warmed measurements each, all measured results equivalent):
[window 12/12](qa/test22-performance-window.json),
[support-dissolve 12/12](qa/test22-performance-support-dissolve.json).
At eight segments, window Symmetric 498 -> 149 ms; support-dissolved
Symmetric 682 -> 170 ms. OFF is approximately neutral. This compares TEST17
to TEST22, so it includes all intervening optimizations, not just R40.
Four-island benchmark still running at this checkpoint. No GUI layout test
was run (environment lacks a working display). No manual QA authorization,
no published TEST22, no Actions.

## Final headless status and author's exact screenshot scenario

**All 26/26 headless pipeline steps PASS** on Blender 5.3.0 build
02f0899d78e3; all referenced native report hashes verified. Both required
baseline comparisons completed at 132/132; all 36 timed paired cases match.
See [final native summary](qa/test22-native-progress.json) and
[full four-island timing](qa/test22-performance-four-islands.json).
This supersedes the earlier in-progress status. `headless_native_pass=true`;
`manual_qa_ready=false`; both GUI layout suites were not run.

Author reiterated the TEST20 screenshots: approved Cleanup Cut Vertices
tooltip still marked Experimental; two modifiers sharing a node tree,
FACE Boolean masks Bend_1/Bend_2, Origin Anchor Start and Anchor Offset
(0,0,0). The entire modifier must read and affect only its selected region;
outside selection passes through, including on the second modifier.
The exact default-anchor scenario has now been tested on the adjacent
fixture with both stack orders, separate angles, segments and masks,
all-False and invalid-second cases: **10/10 PASS**.
[Additional script](qa/blender_53_selective_stack_default_anchor.py) ·
[report](qa/test22-default-anchor-stack.json). These supplemental tests
do not claim coverage of the owner's private SS_Window scene itself.

No source changes were necessary in this continuation: the exact TEST22
candidate already contained the correction and the accepted tooltip.
Added reproducible native regressions and evidence only. The user must
still manually validate the real asset after release authorization.
No GitHub Actions, no automatic publication, no modification to main or
published TEST20.

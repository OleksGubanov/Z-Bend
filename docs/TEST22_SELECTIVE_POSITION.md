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

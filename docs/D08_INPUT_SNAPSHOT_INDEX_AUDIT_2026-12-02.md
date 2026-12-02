# D08 input-snapshot exact-index audit — 2026-12-02

**Status:** isolated host-only contract audit PASS; integration into the existing input-snapshot validator is pending. No product-source or Geometry Nodes change.

## Baseline and branch

- Frozen baseline: \`367aacffa24b4267b82b87262c35d538a687687f\`, tag \`v0.1.0\`.
- Frozen \`z_bend.py\`: 545888 bytes, SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`, Git blob \`1b972f313b8d2697274e28d194aad6d59c8f344c\`.
- Parent research branch head: \`27d65b4d7246f574a22cb15046e418e8a64e6c63\`.
- This isolated child branch is based exactly on that head; merge base with main/tag remains the frozen 0.1.0 commit.
- Reviewed upstream \`research/d08_input_snapshot_contract.py\` blob \`6b377b65fb30cd4d02b54a40e2627d4f78b10f99\` and its existing tests blob \`78c51b790f7dcc0eaa5ec4378fd3bfc6a21e6cad\`.

## Finding

The existing source-snapshot validator is strict about \`counts\` and EDGE endpoint indices, but several other topology index fields rely on equality or \`isinstance(value, int)\`:

- POINT/EDGE/CORNER/FACE \`index\` fields are compared with the expected ordinal using equality.
- POINT/EDGE/FACE \`identity\` fields are also compared with dense local ordinals using equality.
- CORNER \`vertex\` and \`edge\`, plus FACE \`vertices\`, \`edges\`, and \`loops\`, use \`isinstance(value, int)\` and range comparisons.

In Python, \`bool\` is a subclass of \`int\`, and \`True == 1\` / \`False == 0\`. Consequently a malformed JSON boolean can be accepted as a topology index or dense identity in those fields. The existing EDGE endpoint path explicitly excludes bool, and \`_count\` excludes bool; this audit does not claim those paths are affected.

This is an evidence-contract weakness, not a demonstrated Blender or product-geometry defect. No stored release evidence or source file was modified.

## Isolated guard prototype

\`research/d08_exact_index_guard.py\` provides non-coercing exact-integer checks for every source POINT/EDGE/FACE/CORNER ordinal, identity, endpoint, and topology reference. It rejects bool, float, negative, duplicate/dense-index mismatches, and out-of-range references. It intentionally does not duplicate hash, attribute, UV/material, normal, or transform validation owned by the existing snapshot contract.

The prototype is not yet wired into \`d08_input_snapshot_contract.validate_input_snapshot\`; the existing validator remains unchanged. Integration should be a small follow-up patch with the full existing contract suite rerun, not an implicit rewrite of the contract.

## Host evidence

- Local CPython 3.13.5 host tests: 19/19 PASS under each \`PYTHONHASHSEED\` 0, 1, 42, and 12345 = **76/76 executions**, zero failures/errors/skips.
- \`py_compile\`: 2/2 PASS for the prototype and its test module.
- Fixture: one synthetic triangle with 3 POINT, 3 EDGE, 1 FACE, 3 CORNER records. It exercises bool values in all affected ordinal/identity/reference positions, a float edge endpoint, negative and out-of-range references, a bool count, and a valid control.
- A separate 12-predicate Python reproduction confirmed the legacy equality/\`isinstance\` acceptance conditions for bool values. This is a language-semantics reproduction, not an execution of the upstream module.
- Exact SHA-256 values: prototype \`0cba2043e0acb766c9d215069eadca03e3f37e9bd595be38d1536f5b7aef21f3\`; tests \`7cf366f8a537dc568f90cfdddca6494d4744c9ea6249eb15b5d78354c3af3c66\`; manifest \`89c490e58e600eb580a2300db5d4a5338fa0e1647241eeda86bc0658dc521c47\`; results \`455324a590ce67f4e5552c69c7ff38746f2042da7b6e31e89d48fa1a6145a37d\`. The complete checksum list is \`research/D08_EXACT_INDEX_GUARD_SHA256SUMS.txt\`; fixture and run metadata are in the manifest and \`evidence/d08_exact_index_guard_results.json\`.

## Limits and next step

The prescribed Blender binary \`/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender\` is unavailable and \`/workspace\` is absent. Blender 5.3.0 build \`02f0899d78e3\` was NOT RUN. This host audit does not evaluate Blender geometry, Boolean partition, cleanup, UV/material/normal transfer, seams, GUI layout, or performance. Cross-snapshot POINT/EDGE correspondence remains NOT_COMPARABLE for frozen 0.1.0; seam/manifold policy remains an owner decision.

Next safe step: integrate the exact-index helper into the existing input-snapshot validator on this child research branch, add 18 new negative regressions to the existing 26-case contract suite, and rerun the combined host suite under the four hash seeds. Do not change the frozen product source. Native work remains gated on the exact Blender 5.3.0 build and the unchanged 40-case geometry baseline.

# D08 — conservative FLOAT midpoint-rounding bound

## Result

The frozen \`build_cut_birth\` constructs the output-edge midpoint with two separate nodes: \`VectorMath ADD\` on the actual edge endpoints, followed by \`VectorMath SCALE\` at 0.5. The result feeds \`Sample Nearest EDGE\` and the predecessor-segment classifier.

For finite binary32 operands under round-to-nearest, ties-to-even and gradual underflow, let \`s=a+b\`, \`r=RN32(s)\`, and \`m=RN32(r/2)\`. With \`u=2^-24\` and least subnormal \`eta=2^-149\`, the standard rounding bound gives:

\`|m-s/2| <= u*|r|/(2*(1-u)) + eta < u*|r| + 2^-126\`.

A graph-friendly per-component bound is therefore \`B_i = 2^-24 * abs(r_i) + 2^-126\`. The L1 sum of the three component bounds is an upper bound on Euclidean midpoint displacement. Distance to a fixed segment is 1-Lipschitz, so if the **exact** distance from the rounded midpoint to every tied predecessor segment is greater than \`EPS + delta\`, the exact endpoint midpoint is also farther than EPS. By convexity, both output endpoints cannot then both lie within EPS of any such predecessor. Under that condition the inherited-birth branch is false for every tied predecessor and the fresh branch is tie-independent.

## Host evidence

CPython 3.13.5, Linux x86_64, standard library only:

- 10/10 unit tests PASS; 3/3 \`py_compile\` PASS.
- 120,000 random vector fixtures / 360,000 scalar components; zero bound violations.
- 1,077,311 directed scalar pairs checked; 3,177 overflow cases rejected fail-closed.
- 1,986 subnormal ADD outputs; 355,016 components with nonzero midpoint error.
- Maximum observed exact L1 midpoint error / bound: 0.4998606831694562.
- Synthetic exact tie with two different birth IDs and nonzero midpoint rounding error: both away certificates pass and both modeled outcomes are fresh birth ID 17. A midpoint-on-segment case is rejected.
- Runner: 16.983139 s. This is host arithmetic time, not Blender or modifier performance.

Illustrative scale sensitivity for equal maximum endpoint coordinate \`M\` on all three axes: the L1 bound is approximately \`6*u*M\`; it falls below EPS only to about 2.7962 BU. With one contributing axis the threshold is about 8.3886 BU. These are arithmetic estimates, not measurements on project meshes.

## Critical limitation

This bound covers only \`ADD -> SCALE(0.5)\`. The actual \`mid_in\` predicate also uses vector subtraction, DOT, DIVIDE, clamp, SCALE, ADD, DISTANCE and comparison. Their combined FLOAT error is not bounded here. Consequently a production \`mid_in == false\` may still result from projection/residual rounding. \`Sample Nearest\` tie-breaking, near-ties, Boolean output and Blender's exact vector-math execution are also unverified. **This is not a production-safe GN tie guard.** No graph or product source was changed.

## Frozen references and safety

- Main/tag: \`367aacffa24b4267b82b87262c35d538a687687f\` / \`v0.1.0\`.
- Source blob: \`1b972f313b8d2697274e28d194aad6d59c8f344c\`; SHA-256 \`6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5\`; 545888 bytes.
- Main and tag source blobs were checked equal. Only isolated research, test, evidence and documentation files were added. Product source, public IDs, R40–R43, warnings, release asset, pre.5 and historical TEST20/22/23/24 remain unchanged.
- Three workflows were byte-identical in main and target; no PR, Actions, CI, runner, cloud or paid resource was used. Commits use \`[skip ci]\`.

## Blocker and next step

The exact Blender 5.3.0 build \`02f0899d78e3\` is unavailable at \`/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender\`; \`/workspace\` is not mounted. No other Blender version was used.

Next: derive a conservative bound for the full \`on_ancestor\` projection/residual chain or reject the pre-gate if a cheap rigorous bound is infeasible. When the exact runtime is available, first run the unchanged 40-case 0.1.0 baseline, then instrument actual midpoint, predecessor index, \`mid_in\`, endpoint classifications, EDGE_BIRTH and downstream seam certificates on identical Boolean outputs. No D08 change before native A/B proves equivalence.

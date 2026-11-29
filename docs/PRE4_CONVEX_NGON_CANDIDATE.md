# G3-63 — isolated convex symmetric n-gon candidate (pre.4, not published)

Blender target 5.3.0 / 02f0899d78e3. Generator SHA-256 `fa7cbe80769808c4059c915f5892bb40edb2ec968b2a2b86a64eeae5e1736516`.

The stable acceptance on pre.3 reproduced ten failures while checking two actual mirrored polygons; neither native Beauty nor native CLIP had reflected child sets. The third candidate is strictly scoped to distinct, uniquely reciprocal, strictly convex polygons whose points belong to one face only. Choose the master using the smaller source-X center and choose its fan root by source X, Z, Y. Transfer this ordinal to the actual mate through its certified cyclic reversal. Temporarily pose only eligible points on a unique-fan parabola, run native CLIP, restore original POINT coordinates through native attribute lineage. Accept only the actual emitted and independently verified child sets, using the existing correspondence, complete emission, positive area and topology checks. Existing certified candidates retain priority. No custom UV reconstruction, merge, global geometry rewrite, arbitrary n-gon cap or solver replacement.

Local official Blender results:
- 32/32 original public paired polygons; extended fixture 44/44, with exact UV corner and face-material inheritance, vertex multiset, actual mirrored triangles, positive areas and per-parent area coverage; convex boundary sizes 5, 6, 7, 8, 9, 12, 16; concave 5–8 existing behavior and cyclic/point index permutations.
- 38/38 existing architectural cases and all seven authored-diagonal controls; 19/19 existing Planar/Errors scenarios.
- 23/23 host tests. Full new native CI pending; candidate intentionally remains in QA branch, not main or Releases.

Not a general n-gon completion: shared-vertex strict convex pairs requiring a forced plan, mixed pairs needing different candidates, arbitrary concave common-plan emission, and central/self-symmetric n-gons still require certification. General interior non-Fit Mapping/Freeze/Snap, historical raw FLOAT failures, and full V01–V16 remain open. See [stable acceptance](STABLE_RELEASE_ACCEPTANCE.md). Keep the pre.3 release immutable.

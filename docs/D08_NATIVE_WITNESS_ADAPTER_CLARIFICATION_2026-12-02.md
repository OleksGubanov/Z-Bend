# D08 native witness adapter — frozen 0.1.0 identity clarification

The generic witness adapter exposes optional POINT/EDGE identity attributes. Its generic certify_point_edge_birth() and certify_edge_rebind() helpers require stable identity attributes; they must not be called with fabricated names or with array indices presented as persistent IDs.

The frozen 0.1.0 D08 birth stages do not write persistent POINT or EDGE identity attributes. Their actual fields are:

| Profile | POINT birth | POINT station | EDGE birth |
|---|---|---|---|
| Slice | Z_Bend_SliceBirth (INT) | Z_Bend_SliceBirthX (FLOAT) | Z_Bend_EdgeBirth (INT) |
| Planar Support | Z_Bend_SupportBirth (INT) | Z_Bend_SupportBirthStation (FLOAT) | Z_Bend_EdgeBirth (INT) |

For this exact baseline, use research/d08_birth_profile_bridge.py with identity-attribute arguments set to None. The adapter then uses dense snapshot-local indices for incidence within one evaluated snapshot. These indices are not stable across Boolean and post-cleanup snapshots. The bridge certifies the existing two-matching-incident-EDGE predicate locally and explicitly returns cross_snapshot_edge_rebind_comparable = false.

Use tests/blender_53_d08_birth_pair.py for the four separate probes (Slice/Boolean, Slice/post-cleanup, Planar Support/Boolean, Planar Support/post-cleanup). Its stage names are fixture declarations: each object must expose the stated stage as the output of its final GN modifier. The runner does not inspect or rewrite internal GN stages.

The older generic CLI example using zb_point_id / zb_edge_id is illustrative only and is not an attribute schema for 0.1.0. Do not create those attributes on the product or claim cross-snapshot rebind from them. Any future stable identity mechanism is a separate candidate requiring native A/B and owner approval.

This clarification does not alter product code, cleanup eligibility, topology policy, EPS 1e-6, warnings, seam policy or public inputs. Native Blender 5.3.0 execution remains NOT RUN until build 02f0899d78e3 is available.

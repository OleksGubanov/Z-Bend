# D06 — candidate preimplementation plan for continuous Mapping solver
26.11.2026 / research design, not generator or GN code. R22–R29 remain authoritative; exact reference Audit06/10/12, global ranking Audit09, root-coverage candidate Audit15. Scope: move from independent mathematics to an implementable D06 stage boundary. No new public control.

## 1. Inputs, outputs and fast paths
- Canonical AfterMargins GuidePair with immutable ordered station IDs and metrics, selected bounds, UserParams and WorkingSpace; S source and T requested target length; compute preliminary automatic q from current LengthMode/anchor/placement.
- Fit Guide: q=0, no interior q search. Exterior anchor: exact 1:1 tail constraint gives q directly; protected/tail/boundary branches use original equations. No polynomial search if q is fixed. Inactive options use canonical neutral effective values, not separate graphs.
- Final GuidePair and one MappingSolution per selected scope; same paired knot positions, source→target and inverse, effective Freeze/Manual and Diagnostics. No second independent snap grid or post-Optimize Cuts snap.
- Internal rows are temporary research logical records, not a new public Bundle; physical types/domains and field/Repeat support need target API validation.

## 2. Geometry-domain assembly (M04/M05)
| Step | Temporary record / operation | Invariant |
|---|---|---|
| A | Snap assignment IDs, fixed/active-side mask, b0/s0,b1/s1, reserve/range | F_i(q)=b_i+s_i*q, immutable station IDs; prune only by proved hard range constraints |
| B | q bounds, ordered affine geometry events, open cell and separate event points | No division by absent class or zero free span; evaluate geometry boundaries directly |
| C | active-class mask, conditional predicate/residual rows, numerator/denominator coefficients in local t=(q-a)/(b-a) | At a fixed q use <=6 envelope evaluations under Audit12 proportional-floor assumption; floor not adopted |
| D | root intervals / sign-proved ranges; original row IDs and scalar signs retained | Exact identity zero, sign proof, unique simple event, unresolved interval are distinct; denominator sign must be certified (including its own events if needed); do not normalize away original sign |
| E | admissible domain pieces (open/closed/singleton, preserved/correctable) and unresolved pieces | Preserve possible isolated solutions and don't let unresolved mean infeasible |
| F | global rank candidates and retained bands | Same domain records feed all tiers; no local winner substituted for global minimum/tie band |
| G | selected q/station IDs and scalar allocation | R28 projection only after global selector; no re-rank |
| H | paired knots, diagnostics, final scope data | Independently test hard invariants and actual representable q/knots before emitting valid MappingSolution |

## 3. Cell root resolver candidate
For sign classification keep rational numerator/denominator signs, not just monic roots. In normalized local coordinate use interval Bernstein coefficients for candidate pruning. Strict same sign excludes zero; repeated half-split conserves coverage. All coefficient intervals spanning zero give no progress under pure convex-combination refinement: retain uncertain span. Opposite strict endpoint signs plus strict derivative sign can certify unique simple root, not exact representable q. Geometry event endpoints and identically zero expressions use original constraints. Intersections of root enclosures from different rows are not proof of equal roots; do not merge distinct ordered events just because their uncertainty overlaps. Classify between certified event brackets only when all relevant predicate signs proved. Recheck original residuals at candidate q, including protected/tail anchors.

Target open: construct reliable coefficient/error bounds from actual represented guide/inputs without SymPy or Python runtime; handle dynamic scale/local normalization, multiple roots and root order/identity; bounded Repeat storage/work and diagnostics; real finite error budget for exact semantic anchor and final paired knots. Audit15 starts with exact coefficients and emulates only binary32 enclosures (double intermediate + nextafter); it does not solve these target problems. Depth, work cap, normalization and research floor are not product constants. If the best tier or feasibility is still uncertain, cannot silently discard it, substitute an approximate root as valid, or infer that no snapped candidate exists. Existing R17/102 guard model applies only with honest invalid/unresolved status; concrete emit/preview mechanics pending.

## 4. Global rank / commitment gate
On the complete certified union for all assignments, hard compatibility first, then R29 number of active snapped direction violations (post physical request clamp), applicable symmetry, R24 preserved Manual, Distance/ties according R22/131 (including proximity to preliminary automatic q). Carry the surviving domain band through each tier using global minimum, not an iterative pairwise epsilon comparator. Do not change accepted symmetry/direction exceptions or introduce weighted composite score. Unresolved competitor that could win must be resolved or explicitly prevent declaring a proven winner. Unsnapped fallback only after establishing no compatible snapped solution, not a timeout. For the final pair/q execute R28 Width-first then Bias clipping from Audit10 (if necessary), then verify actual source/target knot order, positive nonempty spans, total occupied length, exact anchor semantics and protected/tail 1:1. Ordinary physical saturation remains separate from additional correction. Invalid representation does not justify altering input or shifting q outside requirements.

## 5. Implementation readiness gates
1. Target M02/M03 guide table & exact ±180: native Mesh Bevel/Profile/ordered IDs and actual equal-chord/section evidence.
2. M04/M05 root ordering, full real combined multi-pair ranking reference incl. unresolved competitors, represented allocation/knots and GN field/Repeat cost. This plan + Audit15 are not readiness sign-off.
3. M07 actual FLOAT/cutter FACE/Join/per-island Merge with authoritative R26 selection; no new seam matcher. M08 valid triangulation correspondence/parity incl. H fixtures, then M09 validity propagation, M10–M11 layout/socket/Bundle schema and G1/G2.
4. Target Blender 5.3 acceptance; no test fixture claim from older 4.3.2 or synthetic root study. Formal transition to generator requires explicit author authorization under AGENTS.md, then small testable increments; not a build promise.

## 6. Audit16 reference handoff
[Audit16](MATH_AUDIT_16.md) and [research oracle](research/mapping_joint_oracle.py) integrate A–H for exact-real tested interior/exterior placement: affine rank boundaries plus algebraic sign events, isolated exact comparisons, global attained selection, R28 and original paired knots. 360 cases/334 winners incl 81 irrational, 192/192 constructed witnesses; independent polygon confirms irrational events, reverse enumeration and sampled lattice checks. Explicit Q137/Q138/R24 and proven-empty snapped→separate unsnapped fixtures. This strengthens exact reference gate 2 only; still need actual coefficient/error enclosures, full event ordering, represented global tolerance filtering and valid knots, Fit/upstream q_auto. No SymPy in product.

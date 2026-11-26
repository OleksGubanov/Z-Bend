# Математический аудит №5 — совместный Snap ranking и Manual feasible intervals
26.11.2026. R23 (134 A) закрыт. Независимые JS double experiments, не реализация GN/Blender. [Audit 02](MATH_AUDIT_02.md), [Audit 03](MATH_AUDIT_03.md), действующие R22–R23. Открыт только новый продуктовый Q135.

## 1. Pair range rejection BEFORE roots
For immutable sorted stations k0<k1, both Freeze sides active and snapped, source S, target T, cap C=max(min(S,T)-.02,0):
F0=k0-q, F1=q+T-k1, F=F0+F1=T+k0-k1.
Thus necessary T-C<=k1-k0<=T. For each k0 use lower/upper index bounds in sorted table rather than materialize cartesian pairs. q∈[k0-F,k0]; intersect with anchor-domain [H-T,H] when origin inside source, or direct q when exterior/Fit. Reject incompatible free spans. These filters hold independently of Manual Width/Bias and direction; no candidate may be removed only because of a local snap based on preliminary q. Complexity O(K log K + number of feasible-span pairs) enumeration, or O(K + number) with two monotone indices. Worst-case still quadratic; not a measured GN runtime reduction.
If only one side active, enumerate its stations with other Freeze fixed to zero; if Snap disabled both fixed. For one snapped and other fixed (when allowed), analogous interval F0∈[0,C-F1] and direct q limits. Do not implicitly activate zero sides. No Extra Cuts candidates.

## 2. Automatic roots + deterministic rank
Use analytic candidates of audit 02. Directly validate q, F sum/nonnegative, original inverse residual; no iteration with Snap. Evaluate candidates in one stream/table after filtering. For experiment, direction tier 0 when all applicable Previous/Next inequalities hold; tier 1 otherwise (fallback if tier0 empty); Nearest tier0. Symmetry only when applicable conditions supplied; prefer exact equal effective Freeze pair in direction tier. Then E=|F0-a0|+|F1-a1|, error on longer actual straight shoulder, proportion difference, smaller sum, closest q to preliminary automatic, deterministic station IDs and q. a0/a1 are bounded requests. Zero total proportion undefined: experimental score 1 (not a finalized product choice). Each metric tolerance should be anchored to the global min of surviving set, not chained two-candidate comparisons (nontransitive tolerance comparator can drift). Experimental absolute 1e-9 for distances and proportions, not production tolerance. Fallback with mixed directions and true symmetry eligibility must be validated in final fixtures; no extra user control.
Primary tests: LCG seed 20261130, U unsigned32 as earlier audits. 3500 cases. n cycle 9,17,33,65,129,257; S=.2+10U,T=.2+10U,H=12U-6,l=S*U, L=1+10U; every fifth case equal request and actual shoulders 3/3, uniform stations, others random a0,a1=.05+7U then proportional reserve clamp and shoulders 1+5U, stations jittered by ±.4 index in [-L/2,L/2]. Direction cycles Previous/Nearest/Next. Actual anchor may break symmetry in main grid. Fit/exterior not included.
| Result | Main grid |
|---|---:|
| Cases | 3500 |
| Exhaustive station pairs | 25,612,528 |
| Range-filtered pairs | 12,401,219 |
| Reduction | 51.58% |
| Valid candidate roots before/after filter | 2,564,565 / 2,564,565 |
| Same final root vs exhaustive | 3500/3500 |
| Same final root on reverse enumeration | 3500/3500 |
| No compatible both-snapped root | 1555 |
| Selected allowed direction fallback | 858 |
| Max selected anchor residual | 2.3892e-13 BU |
No-compatible count is artificial sweep, not production rate, and does not yet test corrected Manual or final unsnapped workflow.
Dedicated symmetric grid: same seed, n 9,17,33,65, 900 cases, l=S/2, H=0, symmetrical station grid/shoulders/requests. Exhaustive 625500 vs range filtered 298260, roots 155150 each, winners and reverse order match 900/900. 163 no candidate; 727 of 737 selected candidates symmetric, 10 selected non-sym under direction-first experimental ranking. Max selected anchor residual 2.043e-14. This checks symmetric fixtures separately from random placements, not a definition of all symmetry eligibility. No Blender timings, nor formal ranking of corrected Manual.

## 3. Key simplification: exact low-dimensional feasible set for TWO snapped boundaries
In free target interval [k0,k1], A_i=class overlap, h_i=overlap([k0,H], class), r_i=h_i/A_i if A_i>0, 0 otherwise. S_f and A_i are constant for fixed pair. For H within free interval:
l=k0-q+sum r_i W_i, so
q=k0+sum r_i W_i-l.
W0+Wb+W1=S_f; eliminate W1=S_f-W0-Wb. Then q is affine in two variables (W0,Wb). If H in a protected region, direct q per audit 02, then fixed-q width feasibility. H at free boundary is handled by matching formulas. Exterior origin/Fit also direct q.
Neutral free widths N_i=S_f*A_i/(k1-k0). N_b+p*(N_b+E) is requested free bend width; E=overlap([q,q+T],[B0,B1])-A_b, piecewise affine in q. Split q domain at B0,B1,B0-T,B1-T and crossings of raw width with floor/saturation. Each piece closed (class free overlaps constant). Saturated request Wb_req(q) affine. Require Wb between N_b and Wb_req (not correcting beyond neutral). If no active free Bend or shoulders, corresponding W fixed.
Neutral start share α=A0/(A0+A1), requested β=α*(1-bias) if bias>=0, else α+(1-α)*(-bias). Both constant per pair. If both shoulders active, allow share in [min(α,β),max(α,β)]. Convert:
W0+min(α,β)*Wb >= min(α,β)*S_f,
W0+max(α,β)*Wb <= max(α,β)*S_f.
Active floors W_i>=m_i, inactive W_i=0. Impose q bounds for current piece, F0,F1 and reserve. All are linear inequalities in just two variables. Feasible region is a convex polygon, segment, or point; empty if infeasible. Intersect all pairs of independent boundary lines, keep vertices satisfying all inequalities; affine q min/max at vertices. Project each convex region to a closed interval [q_min,q_max]. Its union is **entire compatible q domain for the tested model** (without selecting a priority for unnecessary Manual correction). Keep one witness width allocation or reconstruct at final q. No loop between Anchor and Snap. Retain all exact requested/saturated solutions from audit 03 separately; the enlarged domain permits toward-neutral correction if required. No hidden shift in anchor, length, or Freeze.
For fixed q, locate actual width allocations using independent 1D bounds: Wb between neutral and saturated request, W0 in [max(m0,α_min*(S_f-Wb)),min(S_f-Wb-m1,α_max*(S_f-Wb))] when two free shoulders. Evaluate Wb endpoints and where share lines meet floors, compute min/max r·W; exact anchor equality feasible iff target l-F0 between extrema. Can reconstruct via linear interpolation or line intersection, then select least correction under agreed priority. This independent fixed-q check was used below. 
A constant experimental floor η*S_f may exceed neutral width for tiny A_i. Candidate proportional floor m_i=η*N_i makes neutral feasible whenever positive classes exist, avoids that specific conflict as A_i→0. η=1e-4 tested only, NOT adopted product threshold; at tiny positive lengths still require actual float32/guide-dedup guard. At bias extreme preserve effective minimum. No new user option.

## 4. Numerical verification of feasible intervals
LCG seed 20261201, 6000 trials. S=.2+10U,T=.2+10U,F=(min(S,T)-.02)*U,k0=10U-5,k1=k0+T-F,B0=10U-5,B1=B0+.01+7U,H=k0+(k1-k0)*U,p=-1 on i%9=0 else -1+4U,bias=1 on i%11=0 else -1 on i%13=0 else 2U-1; q_w=k0-F*U. In even trials choose l=k0-q_w+arbitrary r·W between two independent fixed-q attainable extrema at hidden q_w. Odd trials choose arbitrary l=S*U. No witness q passed to projection; test all 33 evenly spaced q per trial against independent fixed-q feasibility. Boundary-line determinant threshold 1e-13, inequalities tol1e-9; validate actual coordinate/constraints separately before float port.
| Metric | Constant floor η*S_f | Proportional floor η*N_i |
|---|---:|---:|
| Cases run | 5998 | 6000 |
| Skipped neutral conflict | 2 | 0 |
| Known feasible witness q recovered | 2999/2999 | 3000/3000 |
| Arbitrary requests | 2999 | 3000 |
| Nonempty q interval union | 4249 | 4254 |
| Projection vs direct fixed-q | 197934/197934 | 198000/198000 |
| Max vertex anchor residual | 1.7764e-15 BU | 1.7764e-15 BU |
| Best interval L1 score minus best sampled score max | 1.7764e-15 BU | 1.7764e-15 BU |
The last metric tests that analytic interval candidates (endpoints and projections of both zero-error q and q_auto) are no worse than independently sampled 33 points. This is not verification of all lexicographic tiers/Manual correction ranking. Only both-snapped interior-anchor current tests, not all assignment modes. F=0 singleton and protected anchors require direct cases, not reliance on open-interval iteration. Ratios and zero tolerances pending; no GN measured.

## 5. Full ranking over feasible q intervals — analytic candidate recipe
For each closed feasible interval, F0,F1 affine q. Split at F0=a0, F1=a1, F0=F1, F0+F1=0, and desired proportion equality F0*(a0+a1)=a0*(F0+F1). Each direction/symmetry predicate constant between breakpoints (tolerance bands must have own boundaries); total L1, longer-side error, sum affine there; proportion ratio linear-fractional, monotone or constant if sum positive. Global exact lexicographic minimizer occurs at boundary, or projected q_auto on a surviving flat interval; don't sample only fixed step. When using tolerance bands, intersect each surviving interval with metric<=global min+tolerance before next metric (distance linear pieces, proportions rational inequalities). Open excluded endpoints require representable rule rather than false "best" unattained limit. Pair span lower bound E>=abs(F-a0-a1); cannot prune by it before checking higher direction/symmetry/priority tier. No empirical proof of final all-tier Manual solver yet.
One snapped/fixed or both fixed: A_i,S_f,r_i, share and width bounds vary with q; use audit03 event partition plus Cramer's rule for vertices of fixed-q linear width inequalities. Coefficients rational per branch. Enumerate independent active constraint sets, split at denominator/determinant zeros and roots of every inequality residual numerator, direct-check event points and feasible open intervals. With <=3 widths, sum and anchor equality and few inequalities, finite one-dimensional sign partition candidate; degree/workload and degenerate constraints not yet verified. Avoid writing GN solver before testing. For both-fixed neutral q proves at least one candidate when physical domain valid and floor proportional; exact closest correction across q still pending. 
R22 priority unresolved in a concrete case: if exact unadjusted Manual can already satisfy snapped stations and anchor, correcting Bias to obtain closer requested Freeze distance is not necessarily justified. Q135 recorded below and before delivery.

## 6. Q135 — avoid unnecessary Manual correction vs best Snap Distance
Same station pair k0=.5,k1=3.5, source S=4,target T=4, anchor H=2 and source l=2, bend [1,3], Width=0%, Bias=+.5, requested Freeze=(.6,.4), Nearest; assume two snapped stations chosen and no other candidates under comparison. F=1, S_f=T_f=3, neutral W=(.5,2,.5), requested W=(.25,2,.75). Anchor equation q=.5+W0+.5*Wb-2.
| Outcome | Full requested Manual | Closest Freeze |
|---|---:|---:|
| q | -.25 | -.10 |
| Actual Freeze | (.75,.25) | (.6,.4) |
| Total Freeze absolute error | .30 | 0 |
| Effective Bias | +.50 | +.20 |
| Width | 0% | 0% |
| Same snapped station IDs, exact anchor, 1:1 | yes | yes |
No reserve or anchor violation in either. Changing Bias is not required to keep Snap enabled, but is required to achieve closest requested Freeze in this pair. A recommended: within best feasible direction and applicable symmetry tiers, first prefer compatible solutions preserving effective requested Manual allocation (after ordinary physical saturation), then Distance ranking. Only if none can be preserved in that tier, allow toward-neutral correction, rank by Snap Distance, and minimize correction for chosen candidate; report actual and requested values. B: Distance first after direction/symmetry, even if it causes otherwise unnecessary Manual correction; minimize correction only among equally ranked Snap results. C own; D defer. Do not add user-facing switch or change R22 until answer. Q135 O. No close of full M04/M05.
 
## 7. Remaining
General one/both fixed variable-q clamp intervals and degeneracies; Q135 choice, priority if multiple corrected allocations, actual final all-tier ranking across station assignments and unsnapped diagnostic, independent full mapping fixtures, float32 tolerance. M06–M11 remain. R23 no special sharp mode branch. No full Blender fixtures or generator implementation.

## 8. Q135 closure — R24
Direct answer 135 A. Within best feasible direction/applicable symmetry group, prefer original physically admissible Manual allocation before Distance. If none, use toward-neutral correction, Distance then least needed correction for chosen solution + diagnostics. No new switch. Research evidence remains unchanged.

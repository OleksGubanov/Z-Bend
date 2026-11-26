# Математический аудит №10 — M04/M05: R28 exact allocation и reachable Snap direction
26.11.2026. R28 принято. Independent exact-rational research oracle (Python fractions), not generator/GN/runtime. No new production tolerances. Q138 О: partial direction fallback when no pair can satisfy both requested directions.

## 1. Fixed-q exact solution, no redundant multidimensional search
At selected compatible q, immutable station assignment, occupied S,T, effective protected F0,F1 fixed. S_f=S-F0-F1>0, T_f=T-F0-F1>0. L=q+F0, R=q+T-F1. Let A=(A0,Ab,A1) be target free class overlaps [L,R] with Start/Bend/End. E=occupied Bend overlap minus Ab. Neutral free widths N_i=S_f*A_i/T_f. Research floors m_i=η*N_i with η=1e-4 solely for this exact model (not production floor); zero A_i implies zero W_i. 
Bend requested free width raw W_b^raw=N_b+p*(N_b+E). The physical request W_b^req equals 0 if Ab=0, S_f if both shoulders absent, otherwise clamp to [m_b,S_f-m0-m1]. No hard arbitrary UI cap. R24 allowed corrections only between physically requested width and N_b. Let w=W_b, x=W0, W1=S_f-x-w. For both free shoulders, neutral share α=A0/(A0+A1), β from signed Bias; allowable share between α and β and floors. For each w:
    x_lo(w)=max(m0,min(α,β)*(S_f-w))
    x_hi(w)=min(S_f-w-m1,max(α,β)*(S_f-w)).
If A0=0 then x=0, if A1=0 and A0>0 then x=S_f-w. Both shoulders absent implies w=S_f,x=0. Width absent gives w=0; do not invent Bend. The physically admissible requested x_ref(w)=clamp(β*(S_f-w),m0,S_f-w-m1) or corresponding inactive exact branch. Since proportional floors and neutral share are compatible at every permitted w, x_lo<=x_hi. The research floor is not adopted product constant.

Interior anchor H∈(L,R): h_i=class overlap [L,H], r_i=h_i/A_i for positive A_i, otherwise 0. Equation
    a*x+b*w=c, where a=r0-r1, b=rb-r1, c=l-F0-r1*S_f.
Protected/tail H<=L or >=R: anchor independent of free allocation, compare to inverse H-q or S+H-(q+T), respectively; redundant or infeasible constant equation. These formulas cover boundary and outside-origin tails already agreed; never evaluate undefined ratios.

**R28 solution**:
- a nonzero: substitute x=(c-b*w)/a into each lower/upper affine inequality; this directly clips initial closed width interval. Each inequality reduces to scalar cw<=d (test sign/constant, no wrong inequality reversal). If nonempty, w=projection of W_b^req to surviving width interval, x fixed by anchor. This minimizes extra Width change and only one Bias remains at that w. No vertex search required for this branch.
- a=0, b nonzero: anchor fixes w=c/b. Reject outside allowed interval; at that w choose x=clamp(x_ref(w),x_lo(w),x_hi(w)). This minimizes Bias deviation because share and effective Bias monotone in x on fixed positive shoulder remainder.
- a=b=0: require c=0; then w=W_b^req, x=x_ref(w) directly (ordinary saturation permitted). If c nonzero, infeasible at this q, no fabricated allocation. When no active Bias, fixed x and no extra constraint from inactive control.
These choices are exact real-valued projection for the stated model. Need scale/conditioning guard before division in actual GN; exact zero in oracle not a proposed float epsilon. Revalidate original anchor, widths, Freeze, total length and represented knots. Do not rerun placement/Snap after selection. R24 global priority unchanged; never correct a preserved solution just to improve Distance. R28 minimizes extra deviations only inside selected q/stations, not across all station pairs.

## 2. Exact independent validation
Candidate above vs independent bounded polygon vertices: halfplanes for width, floors, share, absent classes and anchor equality (two inequalities); enumerate pairs of independent boundary lines, filter vertices by all inequalities, project onto w then intersect fixed-width slice and project requested x onto slice. Independent exact polygon geometry reference, not reuse scalar elimination. For each feasible result build cumulative paired source/target knots separately, compare direct inverse anchor and forward/inverse round trip (including 1:1 exterior tails); verify positive slopes, lengths, positive width iff class positive, Freeze boundaries.
Random(20261126), 4000 cases. S,T=.25..10 in quarter steps, q=-5..5, cap=min(S,T)-.02, F0=cap/10*n for n=0..8, F1=(cap-F0)/10*n (0..10); free span [L,R]. Bend endpoints relative to free span cycle pairs (-2,-1),(2,3),(-1,2),(-1,.5),(.5,2),(.25,.75),(-1,0),(1,2). p=-1..3 and bias=-1..1 in .25 steps. Construct toward-neutral feasible allocation by interpolation at 1/12 steps in width and x range. H either one of boundaries/tails or inner 1/12 steps. Two thirds constructed exact anchor from actual cumulative knots, one third arbitrary l/S in {-1/12..13/12}. Use rational arithmetic; no float threshold. Results:
| Metric | Count |
|---|---:|
| Trials | 4000 |
| Feasible / infeasible | 2700 / 1300 |
| Preserved among feasible | 2061 |
| Extra Width correction (includes both changed) | 532 |
| Extra Bias correction at chosen width (includes both changed) | 192 |
| Both corrected | 85 |
| Raw width differs from physical request (includes ineffective/absent class) | 2618 |
| Physical Bias share differs from raw after inactive-shoulder handling | 279 |
| Anchor a=0 (includes constant) | 1760 |
| Constant anchor equation | 1000 |
| Round-trip exact tests | 40500 |
| Projection vs independent polygon mismatches | 0 |
Active class masks Start/Bend/End: 001=1000,100=1000,010=500,011=500,110=500,111=500. All constructed witnesses recovered. Add 700 cases with B0=B1 at free-span midpoint, active 101 (both shoulders, zero Bend). S=10^k, k cycles -4..4, T=S*n/4 (n=1..8), q scaled, cap=max(min(S,T)-.02,0), F0=cap/4,F1=cap/5. Width remains zero even nonzero input request, exact independent projection and anchor agree in 700/700. This is arithmetic scale verification, not Blender float precision. Q137 targeted R28 fixture Wb=8/5,W0=27/40, W1=69/40 yields Width=-20%, Bias=7/16 exactly; independent inverse anchor 79/40.

## 3. Joint station/Placement/Manual checks on finite q lattice
Use exact five stations from positive length pieces (sharp guide candidate with Start/Bend two segments/End) and four snapped/fixed assignments as in audits 02/06. Random(20261204), 240 generated cases. Four station differences .5..4; S,T=2..10 half steps; qa=-2..6, grid qa+i/4 for i=-4..4. B0 second station, B1 fourth. Requested Freeze bounded proportionally inside cap, p,bias in quarter steps as above. Cycle assignment bits, zero fixed inactive side in subset (mixed positive fixed+snapped branches deliberately exercised as abstract coverage; actual control eligibility must follow global Snap and inactive sides). Cycle Previous/Nearest/Next; asymmetric test selection no assumed symmetry. Enumerate immutable station assignments at each q and reject negative/reserve violations. Construct compatible actual anchor from hidden valid q/allocation cumulative knots, H from target interior or adjacent exterior 1:1 tail. For exterior origin, q exact derived direct, not lattice assumption. Compare candidate and independent polygon oracle per feasible/basic pair and winner of exact lexicographic ranking for each of both still-experimental direction models. 
| Metric | Count |
|---|---:|
| Generated cases | 240 |
| No basic station/q candidate on lattice (not counted as solved) | 23 |
| Compared cases (182 interior, 35 exterior) | 217 |
| Actual station/q pairs tested for exact anchor | 2619 |
| Compatible allocations | 482 |
| Global winner comparisons (both direction encodings) | 434 |
| Corrected winners in count model | 45 |
| Random cases with different direction-model winner | 0 |
| Solver/rank/anchor mismatches | 0 |
This integrates actual class overlaps and immutable station assignments, not merely injected feasible intervals. **Interior q is finite illustrative lattice; not a full continuous root/domain solver nor a Blender fixture pass.** 23 generated cases with no basic candidate do not prove absence of continuous solution. Mixed assignment eligibility, preserved-domain search, exact root events and target float still separate.

## 4. Q138 — partial fallback is reachable even with exact external Anchor
Audit09 tested two encodings for direction tier. Random joint tests above did not distinguish outputs, but the following exact direct-q fixture does. A sharp asym five-point Flat Guide has immutable stations s=[0,.7,3.55,4,4.5], Start shoulder length .7 and End .5, so no assumed symmetry. Source bounds [0.1,4.1] in working source, S=T=4 (Original Length), origin at source x=0 hence l=-.1 outside selected design interval. Alignment=Start H=0 fixes q=H-l=.1 exactly. Occupied target [.1,4.1]. Manual OFF, request Freeze (.5,.5), Previous both sides, cap=3.98. Candidate stations within the occupied domain are .7,3.55,4; legal pairs F0=k0-q, F1=q+T-k1 with nonnegative and reserve. Exact enumeration yields three legal pairs (.6,.55),(.6,.1),(3.45,.1); all valid exact anchor and 1:1 by independent knots. No joint candidate can honor Start Previous. End Previous is nevertheless possible.
| Outcome | Keep End direction | Closest Distance |
|---|---:|---:|
| Start Freeze | .60 | .60 |
| End Freeze | .10 | .55 |
| Violated Previous sides | 1 | 2 |
| Total Distance error | .50 | .15 |
| Boundaries and exact external anchor | valid | valid |
This is an actual feasible stationary placement in the mathematical contract, not an impossible synthetic rank table. With binary direction fallback (0 if both satisfy, 1 otherwise), both solutions enter same tier and Distance chooses (.6,.55); with count of violated active snapped sides, (.6,.1) wins. 38В explicitly preserves Snap in opposite direction if necessary; 92 A historically suggested count but 92's overall choice was deferred, and R22 specifies direction before Distance without resolving partially compatible pairs. No new per-side UI.
**A recommended:** direction tier = number of active snapped sides violating Previous/Next (0,1,2). Only relax direction on both when necessary; after this tier retain all approved symmetry, R24 preservation, Distance/tie order. For Nearest tier=0; inactive/fixed sides not counted. Existing full opposite fallback and unsnapped 131 unchanged. This makes Previous/Next meaningful for each side independently in joint choice.
B: binary direction tier (0 if all active snapped sides satisfy, 1 otherwise). If no fully direction-compatible pair exists, choose with existing symmetry/Manual/Distance tiers even when that relaxes a direction on an otherwise compatible side. C own, D defer. No change before user answer.
The separate zero-total-proportion category remains engineering fixture research, do not change 92/129 semantics. Need validation of actual tolerance bands rather than assume exact comparisons in GN.

## 5. Engineering remainder
R28 exact allocation model tested for all feasible class-presence cases, zero/physical saturation/anchor ranks; full arbitrary continuous domain solver + global ranking and representable float32 feasibility, target GN expressive/cost validation remain. Q138 O. M07 provenance and R26 Merge, M08 native mirror matching and R27, M09–M11. Local Blender 4.3.2 only. No generator implementation, no release.

## 6. Закрытие Q138 — R29
138 A (П), прямой ответ. Adopt count direction tier §4, not binary. Keep exact hard constraints, symmetry/R24/Distance and R28 priorities. Q138 exact reachable winner (.6,.1). Prior binary research retained only as evidence; no new socket.

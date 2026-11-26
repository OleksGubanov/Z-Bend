# Z-Bend — математический аудит №2 (26.11.2026)
R22 после раунда 25. Независимые математические эксперименты (JS double precision), не код генератора, не результаты Blender. R01–R22 authoritative with R22 priority; [предыдущий аудит](MATH_AUDIT_01.md), [аудит опциональности](OPTIONALITY_AUDIT_01.md).

## A. Invert Bend: действительные 12 ориентаций
Автор (122 C) уточнил, что знак Angle и Invert независимы и меняют перпендикулярные направления (4 квадранта × 3 оси). Исторический текст ZBend_4_0_9_rev3.py (найденное описание): "Reflect the result along its local incoming direction inside the selected bend plane". Это не изменение sign(theta), не Mirror Input и не отдельный Plane Rotation.
Канонический guide в XY, t0=(1,0), θ=Angle, t1=(cosθ,sinθ), M — input mirror по local object axes, T — approved axis transform. J=diag(-1,1,1) при Invert ON, I иначе. Shape, mapping, source bounds and supports считаются в canonical working space без J. Output selected bent=T^T J p_bent; bent previews и guide points аналогично; prepared/sliced/flat/source bounds previews в source-stage coordinates. Reflect all final geometry including tails/supports consistently; flip output face winding if J active. Mirror prior to bounds has independent parity; reflection sign total (-1)^(mirror-count+invert) for rigid transform parity, not proof of deformed face normals under geometry collapse. Bypass untouched. J is orthogonal, positions and tangent vectors transformed accordingly, all lengths preserved. At θ=0 output is still reflected when J ON by candidate historical semantics; verify legacy behavior, do not silently conflate with Angle sign or source transform.
Default 90°, L0=L1=1.5 (quadrant by incoming + outgoing orthogonal rays):
| Axis | Angle | Invert | Incoming ray | Outgoing ray | Guide End in local xyz |
|---|---:|---|---|---|---|
| X | -90° | OFF | (1,0,0) | (0,-1,0) | (1.5,-1.5,0) |
| X | -90° | ON | (-1,0,0) | (0,-1,0) | (-1.5,-1.5,0) |
| X | 90° | OFF | (1,0,0) | (0,1,0) | (1.5,1.5,0) |
| X | 90° | ON | (-1,0,0) | (0,1,0) | (-1.5,1.5,0) |
| Y | -90° | OFF | (0,1,0) | (1,0,0) | (1.5,1.5,0) |
| Y | -90° | ON | (0,-1,0) | (1,0,0) | (1.5,-1.5,0) |
| Y | 90° | OFF | (0,1,0) | (-1,0,0) | (-1.5,1.5,0) |
| Y | 90° | ON | (0,-1,0) | (-1,0,0) | (-1.5,-1.5,0) |
| Z | -90° | OFF | (0,0,1) | (0,-1,0) | (0,-1.5,1.5) |
| Z | -90° | ON | (0,0,-1) | (0,-1,0) | (0,-1.5,-1.5) |
| Z | 90° | OFF | (0,0,1) | (0,1,0) | (0,1.5,1.5) |
| Z | 90° | ON | (0,0,-1) | (0,1,0) | (0,1.5,-1.5) |
Test: 132 comparisons: 36 edge lengths and 96 parity determinants (12 orientations × eight Mirror masks), max edge length residual 0. T/J signed axis permutations, no float-angle approximation for this orthogonal fixture. Distinct pairs per axis, not inference of unique 12 globally different planes; Y & Z convention remains as approved M01. Product code/Blender verification remains.

## B. Joint placement and Freeze: exact roots when Manual OFF
Fixed reference stations, no Extra Cuts (R22). Snap candidates are known stations, not final cuts. Source [a,b] length S>0, target occupied [q,q+T] length T>0, origin coordinate l=-a, anchor H. After reserve clamp F0,F1>=0, F0+F1<=max(min(S,T)-.02,0). Use positive free spans S_f=S-F0-F1, T_f=T-F0-F1; otherwise guard per contract.
For origin within source (0<=l<=S), g(l)=l on Start Freeze, F0+(l-F0)T_f/S_f in free region, T+l-S on End Freeze. Equation H=q+g(l). Outside source, signed 1:1 tail gives q=H-l (left) or q=H-T-l+S (right), no nonlinear solve. Fit Guide q=0, no placement solve. 
### Both Freeze endpoints snapped
Choose immutable station pair k0,k1. F0=k0-q, F1=q+T-k1, sum F=T+k0-k1. Constant S_f=S-F, T_f=k1-k0. Immediate reject if reserve invalid, reversed stations, nonpositive free span. Let r=T_f/S_f.
- Origin in Start Freeze: q=H-l.
- Origin in free region: H=k0+(l-k0+q)r ⇒ q=k0-l+(H-k0)/r.
- Origin in End Freeze: q=H-T-l+S.
All three branch candidates validated against actual Freeze nonnegative/cap, l branch, anchor residual. No iteration. If boundary belongs to adjacent branches dedup by q and station IDs (not mesh weld).
### One snapped Start, fixed End e
k=q+F0; F1=e fixed. Let d=H-k, S'=S-e, T'=T-e. 
- Start case: F0=k-H+l.
- Free case: d=(l-F0)(T'-F0)/(S'-F0); F0²+(d-l-T')F0+l*T'-d*S'=0. Enumerate real roots, use numerically stable quadratic formula in implementation and validate, including zero discriminant.
- End case: F0=k-H+T+l-S.
q=k-F0. Recompute branch/cap/anchor. For snapped End, fixed Start use same solver with reversed coordinate l'=S-l, H'=-H, k'=-k_end, q'=-q-T, exchange F0/F1. Fixed both/no snap: q=H-g(l). 
### Executed checks (known feasible witnesses)
Generate S=.2+10U, T=.2+10U, cap=min(S,T)-.02, Fsum=cap*U, F0=Fsum*U, F1=Fsum-F0, q=12U-6, l=S*U, H=q+g(l). For each case use generated snapped k0=q+F0, k1=q+T-F1 or fixed End=F1. LCG unsigned state=(1664525*state+1013904223) mod 2^32, U=state/2^32. Seed 20261126 for pair, 20261127 for one-sided. Numerical witnesses original q recovered (pair <1e-8, one side <1e-7); verify residual for each surviving root, not merely original witness.
| Test | Cases | Start / Free / End witnesses recovered | Missing | Max anchor residual (BU) |
|---|---:|---|---:|---:|
| Both snapped | 20000 | 3759 / 12431 / 3810 | 0 | 1.483e-13 |
| Start snapped, End fixed | 20000 | 3897 / 12327 / 3776 | 0 | 3.197e-14 |
Tests intentionally generate feasible cases, not coverage of infeasible requests or all candidate pairs. No GN API proof. One side reversal by algebra (not separately swept); both-fixed and exterior origin direct.
### Ranking and Manual extension remain
Enumerate finite stations/pairs, only rank feasible root candidates. For 131 A define priority per R22: anchor/target length/Freeze 1:1 hard, feasibility/clamp Manual according 117; direction and symmetry then Distance-first metric and long-shoulder tie, proportions then deterministic ties, q closest preliminary automatic among equivalent choices. Do not rerun local nearest after q is finalized. Where no compatible snapped root exists, use bounded unsnapped Freeze with explicit diagnostic, guard if impossible. A partially snapped pair, candidate direction under coupled Manual, numerical branch feasibility, clamp policy and duplicate ambiguity require complete algorithm tests; this audit does not declare global solver ready. 
With both snapped stations, free target interval [k0,k1] and S_f fixed. If Manual width=0 and only Bias correction, partition free target by bend boundaries; free source widths depend only on fixed free spans and Bias; inverse of this finite piecewise mapping determines q directly for origin in free area (first derive source-free offset from H, then l-F0). If Manual width percent !=0, W_auto includes protected bend length E_bend, which can change with q when occupied boundaries cross bend stations. Partition q by those breaks and Manual clamp boundaries; derive affine/rational branches and validate against final feasibility. This is candidate approach, not tested or complete. Preserve Manual toggle but effective values 0 when OFF; do not duplicate separate graph.

## C. Revised cuts and endpoint constraints
- Extra Cuts and Snap to Extra Cuts completely absent. Fixed base Snap candidate table before mapping (pre-Margins for Snap Straights; post-Margins for Freeze). Optimize Cuts ON/OFF only affects final redundant base cuts; mandatory station never removed and no feedback to Snap. Full deformation continuity/derivative check identified in OPTIONALITY_AUDIT_01; not all cut cases tested.
- Alignment menus removed. At full setback, section vector at endpoint should equal normal of relevant virtual shoulder (automatic Align Faces), not forced tangent of first/last segment. This eliminates equal-chord endpoint-direction constraint and ears, but local edge section correction must preserve endpoint and detect finite collapse. At nonzero shoulder Natural, Uniform interpolation as R21. No hidden length/subdivisions.
- Preserve Symmetry internal when effective requested setbacks equal before clamp; independent equal or unequal Shoulder Length semantics per Size Mode. Test boundary equality and numeric tolerances separately.
- Real GN still unverified: minimum target Blender 5.3, previous environment observed 4.3.2; actual current target capability not established. No generator written. Remaining M02/M03, Manual joint solve, M06/M07/M08 (including Symmetric Alternate parity), target API M10/M11. No release.

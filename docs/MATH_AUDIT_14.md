# Математический аудит №14 — точные ±180°, station identity, M09 guard dependencies
26.11.2026. Автор повторно подтвердил R25: использовать 180°, не ограничивать до 179°. Это не новый R и не новый вопрос; 179° в Audit13 — sampled test point, not UI range. R29/R26/R25 and all other accepted semantics unchanged. Independent Python/NumPy/mpmath oracle, no GN or Z-Bend generator and no 5.3 test. Separate diagnostic GN script not authorized by this turn; do not start it.

## 1. Exact endpoint vs near endpoint, input representation
The requested signed angle remains in [-180°,180°]. Default 90°, >120° warning/recommendation only. In actual socket representation, recognize precisely its encoded endpoint (e.g. binary32 radians +/-float32(pi)); do not infer it by clamping values near endpoint or checking approximate sin==0. For exact 0, t1=(1,0); exact +/-pi, t1=(-1,0). Preserve requested sign even when these tangent vectors coincide; Curve Depth uses requested angle sign as previously agreed. Undefined sections and finite poor results distinguished by 102/103. 
For chord between A=-s0*t0 and B=s1*t1 relative to corner, avoid cancellation at antiparallel angle:
    h=abs(theta)/2
    Cx=(s0-s1)+2*s1*cos(h)^2
    Cy=sign(theta)*2*s1*sin(h)*cos(h)
At exact endpoint C=(s0-s1,0), no floating sine residue. At near endpoint represented angle r, compute cos(h)=sin((pi-|r|)/2), sin(h)=cos((pi-|r|)/2). Research candidate for binary32: pi_hi=float32(pi), pi_lo=float32(pi-pi_hi), delta=((pi_hi-|r|)+pi_lo)/2. For abs(theta)>=pi/2 use complement; for smaller positive angles normal half-angle trig. Compare endpoint identity first. A scalar angle need not reconstruct more precision than its representation; this improves subsequent arithmetic only. GN trigonometric evaluation, exact UI representation and use of split constant need actual verification. No threshold or clamp to 179°. 
Research script [angle_endpoint_oracle.py](research/angle_endpoint_oracle.py), mpmath 65 dps reference uses exact represented float32 setbacks and angle, except exact encoded endpoint interpreted as mathematical pi. Native float32 NumPy operations compare direct C=(s0+s1*cos(r),s1*sin(r)) vs half-angle with exact endpoint branch. 20 distinct nonnegative represented radian sample values from degrees 1,45,90,120,150,170,175,179,179.9,179.99,179.999,179.9999,179.99999,180 and eight successive binary32 predecessors of pi (duplicates removed), 2 signs, 5 scales (.0001,.001,1,100,1e6), 11 setback ratios (.001,.1,.5,.9999,.9999999,1,1.0000001,1.001,2,10,1000).
| Metric | Direct binary32 | Half-angle candidate |
|---|---:|---:|
| Cases | 2200 | 2200 |
| Encoded exact endpoint cases | 110 | 110 |
| Spurious transverse component at exact endpoint | 110 | 0 |
| False nonzero chord for true zero chord | 10 | 0 |
| False zero chord for nonzero reference | 0 | 0 |
| Relative chord-length error >1e-4 (nonzero reference only) | 20 | 0 |
| Max relative chord-length error incl endpoint | .250574 | 1.24915e-7 |
| Max relative chord-length error excl endpoint | 3.76823e-5 | 1.24915e-7 |
| Max absolute vector error / max(s0,s1) | 1.85728e-7 | 2.49698e-7 |
The candidate improves chord length conditioning but not every absolute vector error; do not adopt as globally more accurate without target measurement. 1e-4 reporting threshold unrelated to R94 bounds, R26 Merge or any accepted numeric precision budget. 
Exact pi with equal setbacks: ordinary float32 trig gave nonzero tiny chord along y; that is not proof of a valid reflection axis. Exact -pi/+pi produce opposite bogus signs if computed directly. For example true zero chord should never be converted to an arbitrarily oriented tiny chord merely because sin(float32(pi)) is nonzero. Previous positive representable value is distinct and remains permitted; no rounding values near endpoint to endpoint intentionally.

## 2. Positive profile at exact antiparallel angle
For positive s0=a,s1=b, use Audit04 oracle at theta=±pi:
    x(u)=-g(u), y=0
    g0=a*(1-u)+b*u
    ghalf=a*cos(pi*u/2)^2+b*sin(pi*u/2)^2
    gsharp=a*max(1-2u,0)+b*max(2u-1,0).
If p=abs(Profile)<=.5, g=(1-2p)*g0+2p*ghalf. This is monotone between a and b (constant iff a=b). If p>.5, k=2p-1, g=(1-k)*ghalf+k*gsharp. On each half,
    g'(u)=v*sin(pi*u)-2*k*a, u<.5
    g'(u)=v*sin(pi*u)+2*k*b, u>.5
    v=(1-k)*(b-a)*pi/2.
Sin(pi*u) monotone in each half; at most one nonconstant stationary root per half (only one can be interior when a,b positive). Split analytic continuous reference at endpoints, midpoint and valid asin roots from these signs. Total variation is sum of absolute x differences over analytic monotone pieces. This is an **independent continuous diagnostic**, not a mandatory new sampling algorithm or permission to introduce extra vertices. Final discrete Bent/Flat length remains sum of actual retained edges, not continuous variation. Same R77/Q82 for zero setback (collinear leg with Corner), theta=0 and N=1/mandatory sharp corner. 
450 reference profiles (5 positive a,b .001,.1,.5,1,10; p=0,.1,.25,.5,.5001,.75,.95,.999,1; two signs). Dense independent 4097 u sample variation and 65 points per monotone piece. 40 constant profiles, 226 retracing profiles, 108 with interior stationary root, sampled variation never exceeds analytic variation beyond research tolerance 1e-10*scale; max normalized dense undershoot 2.65462e-8. No native or discrete equal-chord assertion.
Negative Profile: if a!=b the reflection line is x-axis in exact endpoint representation and reflected positions are identical to positive reference. Of positive p>0 scenarios, 320 have nonzero chord, 80 zero chord. When a=b, zero chord gives undefined axis, and not necessarily unique limiting path. Example p=1, a=1, b=1, theta=pi-delta→pi: chord nearly vertical, reflected virtual Corner tends to (-2,0). Along b=1+sqrt(delta), same limit of inputs, chord becomes horizontal and reflected Corner tends to (0,0). This proves no continuous unique reflected sharp-corner extension across the joint singularity. Do not choose arbitrary axis, clamp angle to 179°, perturb setback, add ears, or declare negative profile universally invalid at 180. Handle true undefined required reflection according to 102/103; exact positive guide can still be defined.

## 3. Distinct stations at overlapping XYZ
Illustrative sampling (not final discrete equal-chord solution): 450 reference cases × N=1,2,3,4,8,32 × two shoulder presence flags each → 10800 paths. Nonzero shoulders set length=a/b respectively, no Straight Margins. Sample uniform u (N1 explicit chord); normalize adjacent coincident generated points only, research arithmetic equality 1e-10*scale (not production dedup). Preserve all nonconsecutive point identities. Cumulative distances strictly increase for each retained edge. A sampled p>.5 with odd N can bridge true corner; these samples are not approved sharp discretization, only station counterexamples. 
| Metric | Count |
|---|---:|
| Total sampled paths | 10800 |
| Zero-total paths | 290 |
| Nonzero-total paths | 10510 |
| Nonzero paths with antiparallel consecutive tangents | 6658 |
| Nonzero paths with no such reversal | 3852 |
| Nonzero paths with geometrically coincident nonadjacent stations | 1826 |
Interpretation: this grid intentionally includes extreme cases, not rate of defects in user meshes. At any exact antiparallel joint, Offset miter for nonzero depth undefined. No-reversal paths pass direction-only check, not complete section/mesh test. Uniform b from opposite initial shoulders undefined for all 10510 nonzero paths in this fixture (no margins); real after-margins shoulder directions must be used. For d=0 the position Q=P, if no other requested operation needs section, no reason to evaluate undefined m or 0*infinity. A partially/nonzero-depth geometry requires the relevant sections; cannot treat selected vertices at d=0 as proof whole stage valid. 
Example a=b=.5, p=.5, no margins, nonzero shoulders h0=h1=1: A=B=(-.5,0), positive arc collapses to a point. Guide begins/ends at same XYZ (-1.5,0) but distinct cumulative stations 0 and 2; reversal at cumulative s=1. These endpoints must not be globally merged. Q85 dedup applies to **adjacent future cut stations in 1D station metric** <=1e-5, carrying semantic tags, not spatial coincidence of nonadjacent points. Preserve generated endpoints and mandatory role constraints; if required station conflicts cannot be represented, follow 85/102 rather than fake positive intervals. R26 source selected plane Merge 1e-6 separate and unchanged. Flat Guide retains traversal lengths, not signed x; Station ID must not derive solely from XYZ. This applies to any angle with overlapping guide positions, not a new high-angle special guard.

## 4. Consolidated M09 operation/guard design
[GUARD_CONTRACTS](GUARD_CONTRACTS.md) specifies candidate per-artifact readiness and preconditions drawn from 82/85/94/102/103/107/121 and R22–R29. Avoid one global unsupported angle reject. Distinguish requested inputs, effective approved physical clamp, actual computed data, branch inactive, failed mathematical prerequisite, and finite poor result. Treat native solver/attribute limits as experimental (Audit11), not a prove-all guard. Actual graph lazy evaluation, diagnostic representation, workload/precision thresholds pending M10/M11 and target. No new product choice.

## 5. Progress
R25 confirmation synchronized across docs; no change to angle range or UI. Remaining G1/G2: merge this guard structure with D06 numeric compatibility/ranking, M08 correspondence, M10/M11 native API/typed schema and actual graph/layout plan. Bevel/FLOAT/UV real target tests remain unresolved, no diagnostic GN script or generator started. Next prioritize concrete preimplementation contracts over repeat sampling.
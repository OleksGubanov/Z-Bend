# Z-Bend — математический аудит №3: совместный Manual Mapping (26.11.2026)
Продолжение [аудита №2](MATH_AUDIT_02.md), действующий контракт R22. **Независимый численный прототип, не GN код и не Blender tests.** JS double precision; временный исследовательский расчет, не генератор. Не изменены пользовательские функции или defaults. 
## 1. Инверсия anchor вместо итераций
Обозначения M04: source [a,b], S=b-a, l=-a (внутри source, 0<=l<=S); target [q,q+T], H=anchor; F0,F1 effective Freeze. For a chosen immutable station k0/k1, F0=k0-q / F1=q+T-k1, respectively; fixed/unsnapped side stays constant. Free target [L,R]=[q+F0,q+T-F1]; T_f=R-L, S_f=S-F0-F1. Reject F<0 or F0+F1>max(min(S,T)-.02,0) or nonpositive free lengths. 
B0,B1 are the effective bend interval after Straight Margins. Define classes C0=(-∞,B0], Cb=[B0,B1], C1=[B1,+∞); overlap length A_i=length([L,R]∩C_i). E=length([q,q+T]∩Cb)-A_b (protected bend length). For p=manual width normalized ratio (percent/100), automatic W_auto=E+S_f*A_b/T_f; raw free bend allocation
\[
W_b^*=S_f A_b(1+p)/T_f + p E.
\]
If Manual OFF, p=bias=0. For oracle choose *experimental* positive active-class floor m=1e-4*S_f (not agreed product tolerance, not guide dedup or seam EPS). If A_b=0, W_b=0; if no free shoulders, W_b=S_f; otherwise clamp W_b^* between m and S_f-number_active_shoulders*m. Allocate the remainder to free shoulders by neutral fraction α=A0/(A0+A1), bias>0: α(1-bias); bias<0: α+(1-α)(-bias); if both shoulders active clamp start width to [m,remainder-m]; one active shoulder takes remainder. Inactive class width=0; all active class widths positive. W=(W0,Wb,W1). 
If H is in protected Start/End region, inverse is l(q)=H-q or S+H-q-T. Otherwise define h_i=length([L,H]∩C_i). Then
\[
l(q)=F_0+\sum_{i:A_i>0} W_i h_i/A_i.
\]
Find q such that l(q)=l. H itself is fixed; no iterative f_q(0) → nearest snap → new q. For 0 inside source, q in [H-T,H]; outside source or Fit Guide handled directly by M04. This audit tested only the inside case with free class lengths and H, not command/GUI behavior.

## 2. Finite partition and polynomial equations
For each assignment of frozen station IDs (both fixed, one snapped or both snapped):
- F0,F1, occupied/free boundaries q,q+T,L,R affine in q.
- Split q interval at crossings of these boundaries with B0,B1,H and at F0=0,F1=0,F0+F1=cap. Evaluate each boundary separately. On open intervals overlap lengths A_i,E,h_i affine; class membership fixed. No candidate depends on final cuts.
- Width numerator N_b=(1+p)S_f A_b+p E T_f, denominator T_f. Width clamp events are real roots of N_b-m*T_f and N_b-(S_f-n_sh*m)*T_f. Split interval at them. After choosing branch numerator at most quadratic. 
- Shoulder share denominator D_sh=A0+A1 when both active, else 1. Common width denominator D=T_f*D_sh (degree<=2); width numerators N_i degree<=3, sum S_f*D. Shoulder floor events degree<=3 (solve raw N0-mD and N0-(rem-m)D).
- H in one free class: earlier classes full (h_i=A_i), later zero; at most one partial class j. Put full-class widths into prefix term P=(F0-l)D+sum N_i(full). Anchor equality P*A_j+N_j*h_j=0. Degree **at most 4**; if no partial class use P=0. When both snapped boundaries fixed many coefficients vanish, but no need duplicate solver. 
- Isolate real roots on each finite subinterval by derivative critical points and bisection on monotone pieces, with explicit even root checks; evaluate original inverse to reject spurious roots/division by zero. Work in normalized local coordinate t∈[0,1], avoiding large powers of global q. No convergence loop between Placement and Freeze. Root isolation still iterative internally, bounded, not graph feedback. 
- **Identity branch:** if residual polynomial identically zero over an open branch, it is a whole interval of exact solutions (not absence of solution). Keep interval and valid endpoints, choose candidate best by agreed ranking; when choosing closest to preliminary auto from open interval, excluded endpoint cannot silently count as solution. Numerical experiment uses scaled coefficient threshold 1e-12 plus direct checks at 10/30/50/70/90% of branch, then tests preferred projection, midpoint/boundaries and near-boundary trial. This is not formal interval arithmetic or proof of root completeness in float. Open-domain nearest requires explicit representable tolerance rule before GN. 
- Evaluate candidate with original model (tol residual <1e-8 BU for experiment), actual q/Freeze feasibility and selected station IDs. Rank only compatible candidates per R22. Global station-pair ranking, fallback for partly snapped/unsnapped, Manual clamp across all feasible q interval sets, and single-precision tests remain.
A naive version of this prototype treated identity as no discrete roots. First sweep missed 24 witness locations; after recognizing and validating interval solutions, all recovered below. Do not reintroduce a bare polynomial root solver that drops constant-zero branches.

## 3. Executed numerical tests — known feasible Manual
12,000 deterministic witness cases, 3,000 per assignment mode. LCG state unsigned32=(1664525*state+1013904223) mod 2^32, U=state/2^32, seed 20261128. Each i=0..11999 draw S=.2+10U, T=.2+10U, q=12U-6, cap=min(S,T)-.02, Fsum=cap*U, F0=Fsum*U, F1=Fsum-F0, B0=12U-6, B1=B0+.01+6U, p=-1+4U, bias=2U-1, H=q+T*U. At i divisible by 11 set p=-1, by 13 bias=1, by 17 bias=-1, by 19 p=0 (in this order); mode i mod 4, bit0 snapped Start, bit1 snapped End. Set station IDs to generated q+F0 and/or q+T-F1. Compute l from independent direct inverse formula at hidden witness q; solve without passing original q, using preliminary auto q as preference. Witness recovery measured by candidate q within 1e-5 BU or containment in detected solution interval; each case also required a directly validated candidate. These generated feasible station assignments do not measure Snap selection or arbitrary user requests.
| Assignment | Total | Witness recovered or interval | Direct validated case |
|---|---:|---:|---:|
| Both fixed | 3000 | 3000 | 3000 |
| Start snapped | 3000 | 3000 | 3000 |
| End snapped | 3000 | 3000 | 3000 |
| Both snapped | 3000 | 3000 | 3000 |
- 1990 witnesses used width saturation in this experimental model. 24 cases had one or more interval solution branches (35 intervals); 70 cases had >1 directly validated distinct candidate separated by >1e-6 BU (includes interval cases).
- 33007 feasible initial open intervals, 18887 post-clamp free-region pieces. Maximum represented degree 4.
- Worst residual 1.599e-13 BU; for recovered discrete witness positions worst q error 1.896e-10 BU. Neither is real Blender precision.
- Earlier 40,000 witness cases from audit 02 remain separate automatic-model tests. These 12,000 include all one/two side Manual combinations but not full Snap candidate enumeration.

## 4. Arbitrary requests — feasibility and a real discontinuity
Second sweep seed 20261129, i=0..7999: S=.2+10U,T=.2+10U,Fsum=(min(S,T)-.02)*U,F0=Fsum*U,F1=Fsum-F0,B0=12U-6,B1=B0+.01+6U,p=-1+4U,bias=2U-1,H=12U-6,l=S*U. At i%8=0 p=-1, i%11=0 bias=1, i%13=0 bias=-1. Both Freeze values fixed, no snapped stations. Unlike §3 l is independently requested, not derived from a known solution. 
| Result | Cases |
|---|---:|
| Direct solver found a candidate under original manual inputs + width/bias saturation rule | 7596 |
| No candidate found under those rules | 404 |
| Neutral p=0,bias=0 at direct auto q recovers anchor among failures | 404 |
404/8000 (5.05%) is a result of this artificial sweep and provisional floor, **not** probability of failure in production. "No candidate found" is not a mathematical proof of no exact root under all numeric representations.
Concrete witness (rounded below for display; exact values):
```json
{
  "S": 5.642764526233077,
  "T": 10.183707841020077,
  "H": -2.2321423776447773,
  "l": 1.900514363320454,
  "B0": -2.422517850995064,
  "B1": -0.7590737931989135,
  "p": -0.7421926837414503,
  "bias": 0.833683576900512,
  "F0": 0.25030657332680156,
  "F1": 1.804675357077998,
  "k0": null,
  "k1": null
}
```
q_auto=-6.22127271248319. A discontinuity appears at q=B1-T+F1≈-9.13810627714, where free End shoulder changes from absent to present. Sampled one-sided inverse anchor residual changes from approx +1.76996 to -1.06332 (not an actual zero crossing); on all other event intervals sampled residual stays one sign. The reason is that the approved bias interpolation can assign a substantial remainder to a newly active shoulder with tiny target length; also width percent includes protected bend E, so a newly active free bend can have nonzero requested allocation even as A_b→0. A positive floor can introduce additional jumps. Bisection crossing these discontinuities would return false root; explicit class-state splits and direct residual validation prevent that. Preserve current meanings of Width and Bias; no unapproved weighting or smoothing. Test zero-width transitions and diagnostics separately.

## 5. Feasible Manual clamp at fixed automatic placement — candidate
This extends 117 A / 131 A without moving Anchor or changing protected length. For fixed q, F0,F1 and free overlaps, feasible free widths form a (convex) bounded simplex cut by one additional linear equality:
- W_i>=m for active, W_i=0 for absent, sum W_i=S_f.
- Let r_i=h_i/A_i for active. dot(r,W)=l-F0. Anchor equality exact.
With positive denominators, a requested width and shoulder share define constraints; restrict correction toward neutral, not opposite sign. Clip W_b to interval between neutral free bend width S_f*A_b/T_f and requested feasible W_b; for two free shoulders, restrict start share W0/(S_f-W_b) between neutral α and requested share (before provisional floor clamp). Share interval constraints are linear in widths: W0+share*W_b>=share*S_f or <=. Then enumerate vertices: shift per-class floors, set all but up to two variables to zero, solve sum/equality; if equality proportional, keep simplex extreme vertices. Clip by halfspaces and solve for nearest requested width and ratio, evaluating original equality. With at most 3 active classes, very small finite problem.
In 404 cases from §4, we chose q_auto from fixed Freeze neutral placement. Both lexicographic priorities width-first and bias-first (actual requested ratio, not floor-saturated ratio) produced the same feasible allocations in these tested cases:
| Clamp test | Recovered |
|---|---:|
| Width-first, then actual requested Bias | 404 / 404 |
| Bias-first, then Width | 404 / 404 |
| Different allocations in tested cases | 0 |
Maximum anchor residual 8.882e-16 BU. All keep exact Anchor, total target/source length and Freeze 1:1; diagnostics needed when adjustments limited. This is a **candidate** bounded fallback at fixed q_auto, not proof of globally closest correction across possible q or snapped pairs. If class floor disallows neutral at extremely tiny A_i, consider class-proportional floor η*S_f*A_i/T_f for mathematical positivity, compare float tolerances and 1e-5 station dedup; do not declare chosen numeric limit yet. Need full joint feasible domain search across candidate q, selected station IDs and snap direction/ranking before claiming completion.
 
## 6. Next engineering work
1. M04/M05: integrate finite interval/roots candidate generator with actual station-pair enumeration and 131 ranking; joint clamp feasible intervals and transitions, explicit unsnapped warning only if no compatible snapped solution. Test rare degeneracies/scale and float32 precision, verify stable nearest interval rule and independent geometric fixture. 
2. M02/M03: equal-chord across signed/obtuse/asymmetric forms + actual target Mesh Bevel; automatic endpoint section correction with no forced segment directions. 
3. M06–M09: cutter provenance, planar support scope, symm Alternate parity, guard and topology oracles. 
4. M10/M11: capability analysis and independent GN graph layout; no generator yet until explicit authorization. Runtime 5.3 remains unverified. 
No new product decisions in this audit. User's Manual Mapping and Optimize Cuts toggles, all three triangle modes, two Supports modes, 41 logical sockets remain. No Extra Cuts. 

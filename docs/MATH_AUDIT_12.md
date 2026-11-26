# Математический аудит №12 — reduced continuous compatibility domain M04/M05
26.11.2026. После Pit Stop 02; R29 authoritative. Independent research only: exact Fraction and algebraic polynomial root isolation in SymPy 1.14.0, Python scratch, no bpy/GN product code and no target Blender run. [Historical regressions](HISTORICAL_REGRESSIONS.md), [Audit06](MATH_AUDIT_06.md), [Audit09](MATH_AUDIT_09.md), [Audit10](MATH_AUDIT_10.md). No new product question.

## 1. Replace general pair-of-boundary intersection proof with an anchor envelope
For fixed placement q and immutable station assignment, use Audit10 quantities Sf,Tf,A0,Ab,A1,E,N_i=Sf*A_i/Tf, research m_i=eta*N_i (eta=1e-4 in oracle, NOT approved production floor). Width w and Start free width x, End width Sf-w-x. Physical request wr from Audit10; neutral width Nb. Correctable w runs in closed [min(wr,Nb),max(wr,Nb)]; inactive classes require exactly zero width. For both shoulders:
    alpha=A0/(A0+A1)
    beta from requested bias, alpha*(1-bias) for positive bias; alpha-(1-alpha)*bias otherwise
    xn(w)=alpha*(Sf-w)
    xr(w)=clamp(beta*(Sf-w),m0,Sf-w-m1)
Since m0,m1 proportional to A0,A1 and w<=Sf-m0-m1, xn is admissible at every allowed w. Thus admissible x interval is exactly between xn and xr, regardless of sign of bias; endpoint xr is ordinary physical saturation, not extra correction. For zero Start class x=0, for only Start x=Sf-w; if both shoulders absent w=Sf and x=0. Ab=0 gives w=0. This is the same bounded polygon as Audit06/10, not altered product behavior.
For interior H in [L,R], at fixed q residual is affine in allocation: e(x,w)=a*x+b*w-c with a,b,c per Audit10. With H protected/exterior, use existing 1:1 equation independent of widths. Preserved q iff e(xr(wr),wr)=0. Correctable q iff minimum residual<=0<=maximum residual over allowed polygon. That statement is equivalent to actual anchor compatibility: polygon convex and continuous, linear functional image is entire closed interval (not just sampled endpoints). No assumption about sign of a needed.
As a function of w, xn affine. xr piecewise affine; **at most one interior switch** under proportional floors:
- beta>alpha: beta remainder always >=m0; only upper-floor saturation can occur. If beta<1, switch at w*=Sf-m1/(1-beta). For beta=1 entire region uses upper physical floor, no division.
- beta<alpha: beta remainder always <=Sf-w-m1; only lower-floor saturation can occur. If beta>0, switch at w*=Sf-m0/beta. For beta=0 entire region uses lower floor.
- beta=alpha: raw share feasible; no switch.
- Include w* only if strictly inside allowed width interval. Evaluate endpoints and any switch, both xn and xr at each. **At most 6 residual values** (often 2 or 4; repeated values may coincide). The extrema of each affine piece occur at these nodes. This removes pair-of-constraint boundary intersection and determinant divisions from feasibility query. At final chosen q, still use Audit10 scalar interval clipping + R28 width-first then bias; do not choose arbitrary envelope extremal allocation. No second Snap.
 
## 2. Exact independent envelope checks
[Research source](research/mapping_envelope_oracle.py). Random(20261126), 10000 fixed-q cases; S,T from 1/8..10 in eighth steps, q -10..10, nonnegative protected lengths using cap and tenths; nine class masks/positions including zero bend, outside bend, only one free class, boundaries. Bend Width p=-1..4 at quarter steps, Bias -1..1 at eighth steps, H from -4/16..20/16 occupied span, l arbitrary same fractional source range or constructed witness. Half constructed exact known-feasible (varied Width and share, includes preserved cases). Independent reference enumerates all intersections of full bounded halfplane polygon and evaluates min/max of anchor linear functional plus requested width-slice; comparison asserts exact equality of both extremes and preserved/correctable booleans. 
| Metric | Count |
|---|---:|
| Cases | 10000 |
| Constructed feasible recovered | 5000/5000 |
| Correctable or preserved | 5055 |
| Preserved | 4575 |
| Cases with interior w switch | 571 |
| Exact min/max or membership mismatches | 0 |
All seven nonempty active class masks tested (001=2223,100=2222,010=1111,011=1111,110=1111,111=1111,101=1111).
 
## 3. Continuous placement — finite exact sign partition without general determinant enumeration
Interior origin 0<l<S implies q in [H-T,H]. F0=b0+s0*q, F1=b1+s1*q (s0=-1 for snapped Start or 0 fixed, s1=1 for snapped End or 0 fixed). Partition by hard reserve/positive-span events and crossings q,q+T,L=q+F0,R=q+T-F1 with B0,B1,H. On open geometric cell all active class presence and interval clipping formulas are fixed affine in q. Evaluate geometric cell boundaries directly (do not infer closure).
Build rational functions on each feasible open cell. For piecewise wr, make lower floor / raw / upper floor alternatives with sign predicates; inactive class branches exact. For xr, similarly three clamp alternatives, with nonnegative predicates. Both width endpoints w=wr,Nb and active interior kink produce residual functions; kink membership by w between endpoints. Preserved rows carry wr/xr conditions and residual zero. Correctable rows: feasible residual signs contain zero or both signs. In the research enumeration up to 39 conditional rows incl. preserved and repeated neutral endpoints; actual fixed q needs at most 6 residuals as §1. Production need not evaluate every hypothetical row if signs/branch switches already known. Each expression is rational with denominators nonzero inside geometry cell (active positive Tf, class lengths, shoulder shares including nonzero kink denom). Because N_i and raw request are quadratic/linear, alpha/beta linear/linear and at most one r_i fractional, common denominator products involve at most three affine factors, numerator degree at most four after clearing positive denominators (observed irreducible factor degree <=4; no degree promise for future changes in inputs). Product numerator*denominator for sign preservation had degree <=7 in experiment; do not conflate that with degree of roots to isolate.
For each rational predicate/residual, factor its sign polynomial exactly, collect all distinct real roots of all factors in geometric cell. Isolate disjoint rational brackets (start at 1e-14, refine to 1e-24, 1e-40, 1e-64 as needed). For open intervals between brackets signs are constant. At algebraic root, factors sharing it vanish; other factors have constant nonzero sign across isolated bracket; use this for exact classification without pretending a rounded q is root. Relevant domains can be open, closed, union of intervals or isolated roots. Do not discard singleton roots or use fixed q step. Use factorization to verify reference, NOT a proposed Blender dependency. A future GN numeric root method can exploit bounded-degree monotone pieces from derivative roots and bracketed refinement, but must handle even roots, near-zero coefficients, representable root and tolerance, and independently revalidate physical knots. No silent approximate anchor or grid-only fallback.
 
## 4. Executed continuous-domain reference
[Research source](research/mapping_domain_oracle.py). Random(20261127), 800 cases, four mode assignments 200 each. S,T quarter steps 1..10; protected total from cap*0..0.8, Start split tenths; hidden qw quarter steps -5..5, H=qw+T*(1..19)/20; B0 quarter steps -3..5, B1=B0+[0,6] quarter steps incl zero bend. p=-1..3 quarter steps; bias -1..1 quarter steps. One third preserved exact witness, one third admissible corrected exact witness, one third arbitrary interior source anchor. Witness supplied only for recovery assertion, not to domain partition. For each hard-feasible geometry cell construct sign partition, verify 4 rational sample points in every resulting open cell by independent full polygon, rational root points by direct polygon; all rational geometry events evaluate directly. Irrational root classification uses exact factor signs and isolated brackets, not a separate polygon test at those irrational coordinates.
| Metric | Count |
|---|---:|
| Placement problems | 800 |
| Hard-feasible open geometric cells | 2196 |
| Rational geometry breakpoints evaluated | 4882 |
| Resulting open sign cells | 3663 |
| Open sign cells correctable | 444 |
| Independent rational sample comparisons | 14652 |
| Rational root points compared | 821 |
| Irrational root events classified via algebraic signs | 646 |
| Correctable root events | 930 |
| Preserved root events (incl. 107 irrational) | 561 |
| Known feasible witnesses recovered | 534/534 |
| Preserved witnesses recovered | 267/267 |
| Observed max irreducible factor degree | 4 |
| Unexpected membership/anchor envelope discrepancies on checked points | 0 |
Illustration of actual isolated preserved root (fixed Freeze, two free classes): S=37/4,T=5/2,F0=62/625,F1=558/625,B0=-7/4,B1=2,H=-13/8,l=213703/30160,p=1/4,bias=-3/4. Preserved residual root q≈-3.065093599647332 of q²+(132876319/20645000)q+21332273421/2064500000. At rational neighbors -3.0650946 and -3.0650926 preserved false with residuals respectively +7.17467e-6 and -7.16961e-6. Left not correctable, right correctable. A fixed step cannot certify a singleton; correctable domain includes endpoint. Geometry events and inactive/degenerate paths must use original equations, not rational extrapolation.
Earlier intermediate harness produced a Python type coercion failure on constant rational values; fixed by coercing to polynomial fraction field before value/sign extraction, final 800 completed. No Blender failures inferred.
 
## 5. Precision diagnostic — quantization of returned q, not simulated complete GN
Re-run first 240 of same seeded stream (not independent trials). 29 preserved irrational root events. For each event bracket midpoint approximates root (bracket <=1e-14 or finer); round q+offset only to nearest IEEE binary32, subtract exact offset and re-evaluate **all other values in exact rational arithmetic**. This isolates effect of representing placement in absolute coordinates vs local; it does not round all inputs or perform Blender arithmetic. Compare max |q_rounded-q| and source inverse-anchor residual for preserved request.
| offset BU | max q error BU | max anchor residual BU | residual >1e-6 (out of 29) |
|---:|---:|---:|---:|
| 0 | 2.22686e-7 | 1.11963e-6 | 1 |
| 16 | 9.22776e-7 | 4.61964e-6 | 8 |
| 1024 | 5.62977e-5 | 3.54802e-4 | 28 |
| 1000000 | .03121254 | .1375 | 29 |
No hard range/reserve invalid samples in this 29-event subset. 1e-6 used **only as descriptive reporting threshold**, not Mapping tolerance, not proposed EPS transfer from R26. Even local q float quantization alone can exceed source anchor residual threshold; full GN rounding must be measured. Internally retain local/dimensionless data and compare represented knots, preserve exact requested semantics where representable; no silent snap/reset, no automatic geometry repair, no change to R26. 
## 6. Integration / remaining gates
This exact continuous per-assignment compatibility-domain oracle reduces candidate algebra from Audit06 and can feed Audit09's global direction-count/symmetry/preserved/Distance rank. Existing rank proof operates on given continuous domains/representable intervals; full combined algebraic multi-pair ranking, numeric root selection and GN performance not yet validated. After winner, Audit10 fixed-q exact projection (R28), one MappingSolution paired knots and CutPlan, no reranking. Fit/exterior origin direct q and other preexisting degenerate branches kept. No product decisions beyond R29. Do not carry historical Stretching/Freeze order or old scripts into implementation. 
Remaining mathematical design: choose numerically bounded-degree root isolation strategy, coefficient conditioning/representability and all rank ties in actual target; M02/M03 concrete guide/section realization, M06–M11 target and diagnostics. Independent oracle scripts preserved only under docs/research, no generator, no GN code, no new build or release.
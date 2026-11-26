# Математический аудит №16 — совместный непрерывный Mapping/Snap oracle
26.11.2026. Research-only exact rational + real algebraic reference in Python/SymPy, not GN implementation. R22–R29 unchanged. [Audit09](MATH_AUDIT_09.md), [Audit10](MATH_AUDIT_10.md), [Audit12](MATH_AUDIT_12.md), [Audit15](MATH_AUDIT_15.md), [D06 plan](MAPPING_SOLVER_PLAN.md).

## 1. Continuous rank on actual station domains
Audit12 partitions each immutable station assignment by affine geometry events, then roots of rational residuals/predicates. Add rank events before algebraic sign partition: F0=a, F1=b (bounded requests and direction), F0=F1 (applicable symmetry), (a+b)*F0-a*(F0+F1)=0 (proportion), q=q_auto; F0=0/F1=0 and cap already in hard events. No fixed-step placement grid defines compatibility. Fit/exterior fixed q do not require this search; this audit exercises Original/Custom-style interior anchor and direct exterior/endpoint anchor, not Fit's distinct no-placement contract.

On each open sign cell the discrete direction (R29 count), applicable symmetry and Manual-preserved flag (R24) are constant. Distance, longer-side distance, Fsum and placement distance are affine on the sign cell; absolute proportion error is linear-fractional with constant derivative sign while denominator is positive. The exact lexicographic order is monotone or constant; its infimum is one of the two endpoint limits (last deterministic q tie). Evaluate every exact compatible event point separately. Compare both one-sided open limits as well as actual points with their own flags. A limit is not an attained solution: if only the open limit appears best, stop and mark selection unresolved rather than emit invalid q. This is conservative (a lexicographic limiting tuple can appear better even if a real attained point beats all interior points on an earlier metric); no proof of missing optimum from that status alone. No such case in executed stream. Exact event equality/order, rather than endpoint rounding, is needed for this reference.

Rank: hard compatibility → R29 count of violated active snapped directions → applicable symmetry → preserved Manual → E=|F0-a|+|F1-b| → error on longer actual reference shoulder (if unequal) → proportion → smaller sum → proximity to supplied preliminary automatic q → deterministic station IDs/q. Uses exact comparisons; no production tolerances, no new tie semantics. For research only, positive-request zero total takes proportion score 1; one-sided limit uses actual affine ratio limit. The zero-total convention, proportional research floor eta=1e-4, supplied q_auto (not computed by automatic stage here) and station ID tie order are not new product decisions. Real GN tolerance bands require Audit09's global-min filtering over complete ranges, not pairwise approximate comparison.

## 2. Exact independent checks at real algebraic points
[Research script](research/mapping_joint_oracle.py) factors each conditional rational sign polynomial over Q, isolates all distinct roots in each geometry cell. Each irrational event has irreducible polynomial P and rational isolating bracket. Fraction-field arithmetic evaluates all original model constraints there: reduce numerator/denominator polynomial modulo P; identically zero remainder is exact zero, otherwise refine isolated bracket until remainder sign certified. For comparing rank values at different events, use rational Horner interval bounds. If overlapping, compute resultant of P(z) and num(z)-y*den(z), then gcd/root count in value intervals to certify equality, or refine until separated. This avoids assuming approximated values are exact ties. Targeted cross-polynomial equality sqrt(2)=sqrt(8)/2 and inequality passed.

Independent direct width/share polygon oracle (pairwise intersections of boundaries) checks classification at all rational geometry points, rational roots and a rational interior sample per resulting open cell; extends exact polygon oracle to irrational root events with algebraic arithmetic. At each overall winner, solve R28 scalar clipping and independent polygon intersected with anchor equality, compare x=Start free width and w=Bend free width. Assemble ordered paired source/target knots independently from active overlaps and allocated widths; verify nonempty classes positive iff target positive, protected widths identical by construction, total S/T, original exact inverse anchor including exterior tails, and inverse at endpoints/thirds of each positive segment. No output rounding in these checks.

## 3. Executed integrated stream
Python 3.12.14, SymPy 1.14.0; Random(20261128), 360 generated input problems, five immutable stations from positive half-integer segment lengths, every sixth symmetric; S/T 2..8 BU, p=-1..3, bias=-1..1 in quarter increments, supplied q_auto and varied H, Previous/Nearest/Next, both global Snap ON/OFF, both/one/no active sides; source origin exterior in two of ten cases. For part of interior stream choose exact compatible hidden q and width allocation to construct l; no witness supplied to solver. Enumerate eligible station assignments, prune both-snapped station span using Audit05. Compare reverse enumeration and full direct independent polygon on 25 rational q slots for each range-retained interior assignment (or one exact exterior q). No dense grid proof: exact analytic partition and monotonic rank do selection, lattice is independent sampled cross-check.

| Metric | Count |
|---|---:|
| Cases | 360 |
| Immutable assignments enumerated / after range filter | 2160 / 1289 |
| Rational split points checked | 6068 |
| Rational residual/predicate root events checked | 630 |
| Irrational events independently polygon-checked | 584 |
| Open sign cells with direct sample comparison | 3630 |
| Compatible open sign cells | 398 |
| Independent direct lattice assignment/q checks (incl. hard invalid) | 26201 |
| Compatible direct lattice slots | 612 |
| Attained exact overall winner | 334 |
| No compatible eligible assignment found | 26 |
| Winners at irrational placement | 81 |
| Winners requiring correction | 7 |
| Winners with direction fallback | 42 |
| Selected exact symmetry when applicable | 19 |
| Constructed witnesses recovered | 192/192 |
| Unattained limiting winner / failed assertion | 0 / 0 |
All 334 winners passed scalar vs polygon R28 projection, exact knot and anchor verification and reverse enumeration; no compatible sampled slot outranked selected winner. No-compatible count includes both snapped and fixed eligible modes and does not mean all 26 should use unsnapped fallback. Exact domains evaluated only for model inputs from this stream, not all real-world geometry. Irrational 81 winners highlight why exact mathematical optimum and actual float32 acceptable representation need separate proof. Not a timing benchmark for GN.

## 4. Targeted behavior regressions
- Q138 previous fixture audit10: station grid [0,.7,3.55,4,4.5], external l=-.1, q=.1. R29 selects F=(.6,.1), not (.6,.55). Mirror gives q=.4, F=(.1,.6); Next original gives F=(.6,.55), honoring both. Exact paired knots pass.
- Q137 audit09: S=T=5, grid [0,.5,1.5,3.5,4.5,5], B0=1.5, B1=3.5, H=2.5, l=1.975, Width=-20%, Bias=.5, request Freeze (.5,.5), Previous, applicable symmetry. Fixed winning pair and complete grid both choose q=0, F=(.5,.5), Wb=1.6, W0=.675, effective Bias=.4375 (no width correction). Width-first projection exact.
- R24 reachable competition: extend previous grid by station 5.25, actual End shoulder longer, symmetry not applicable, Nearest. Candidate q=0/F=(.5,.5) has zero Distance but needs Manual correction. Full exact rank instead chooses q=-.075, F=(.575,.425), E=.15, Wb=1.6, W0=.6, preserves both requested Width/Bias; same direction/symmetry tier. Validates priority rather than selecting closest before preservation.
- Approved R22/131 fallback: stations [0,1,9,10], occupied [4,6] direct q=4, l=0,H=4,S=T=2, request F=(.5,.5). No compatible snapped station assignment (all out of range). Separate fixed unsnapped path returns q=4,F=(.5,.5); not mixed into snapped ranking. Diagnostic emission/guard native API pending.
- R29 ratio/direction, R24, R28 tested as exact reference, **not** Blender geometry evaluation. No change to R25 ±180° or R26 Merge.

## 5. Remaining before build
This fills the missing joint exact-real reference across station assignment/continuous event/rank/allocation/knot stages. Not target solver: Audit15 has only interval root coverage on exact input coefficients, cannot yet certify every event/order or actual float32 anchor; no new numerical tolerance or floor adopted. Need derive/certify represented coefficient generation, root/sign/ordering incl. multiple & near-equal events, full global minimum tolerance band filtering and represented knot output. Additional cases Fit Guide and actual upstream q_auto, exact zero-total/tie handling, target performance. M08 native correspondence/quality and M10/M11 interface/API/layout closeout plus target M02/M03/M07. Keep tests in docs/research, no Python runtime calculation in product; generator and separate GN probes await explicit author authorization.

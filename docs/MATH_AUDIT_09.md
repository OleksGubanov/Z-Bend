# Математический аудит №9 — M04/M05: global interval ranking и точность
26.11.2026. R27 принято. Независимый exact-rational oracle на **входных** feasible domain intervals from abstract station assignments; не повторный полный anchor solver, не код генератора и не Blender runtime. M08 R27 не изменен. Новый продуктовый вопрос Q137 (О) о метрике необходимой Manual correction.

## 1. Global ranking как конечная задача
Продолжение audit05 §5, audit06 и R24. Для каждой immutable station assignment, preserved/allowed-corrected domain задан объединением валидных points и open/closed intervals q. F0=b0+s0*q, F1=b1+s1*q; s0=-1 для snapped Start, 0 для fixed; s1=1 для snapped End, 0 для fixed. Проверять F_i≥0, Fsum≤cap. Inactive input side fixed 0, не активировать его. Fit/exterior q direct singleton; при полном отсутствии совместимого snapped solution применять только уже согласованный R22/131 unsnapped diagnostic path (не добавлять ему место в ranking как еще одну конкурирующую Snap альтернативу).

Сначала hard feasibility (точный anchor/length/Freeze, физическая допустимость, immutable stations), затем global direction tier, applicable symmetry tier, сохранение Manual R24, E=|F0-a|+|F1-b|, error long shoulder (если плечи отличаются), proportion P=|F0/Fsum-a/(a+b)|, smaller Fsum, closest q_auto, deterministic geometry/station ties. Exact comparator в oracle; actual tolerances separately. Два экспериментальных direction encodings (0/1 any direction violation и count of violations) протестированы как входной categorical rank, не новая трактовка R22. Проверки undefined ratio: для положительного запроса 0/0 отдельная худшая категория на proportion tier, при нулевых запросах обе стороны inactive; также исследовательское решение, не новый product contract. Конкретную финальную формулировку zero/partial fallback проверить на реальных reachable station fixtures; не считать R22 пересмотренным.
Split каждого интервала по:
- F0=0, F1=0, Fsum=0, Fsum=cap;
- F0=a, F1=b (direction + absolute error), F0=F1 (symmetry);
- (a+b)*F0-a*Fsum=0 (proportion sign);
- q=q_auto, а также исходные endpoint events (geometry, root/interval domains audit06).
Между событиями categorical tiers постоянны, E/long error/sum/q-distance affine, proportion absolute of linear-fractional function with positive denominator and fixed sign. Derivative rational numerator constant, so each metric monotone or constant. Если rank exact lexicographic, первый неconstant metric выбирает один край каждого такого отрезка, все-flat тоже имеет край (q tie deterministic). На дискретной representable lattice достаточно ближайших валидных значений с обеих сторон event, включая сам event только если представитель существует и точка допустима. Open/excluded boundary не объявлять attained optimum. Для float32 nearest representable inside is appropriate oracle candidate, but do not assume GN supports nextafter or that rounded q reproduces exact anchor. 
Оценить исходные affine, ratio, original constraint predicates в самих candidate q; ranking не должен принимать невалидные пропуски между интервалами. Не использовать uniform dense sampling, snapped root count зависит от station assignments и exact domain. Не добавлять повторные local Snap post-finalization.

## 2. Проверка конечных exact candidates
Python Random(20261126), exact Fraction arithmetic. Domain rows artificially injected, not measured mapping-domain frequency: grid q=-32..32 units; cap random int 6..45, a,b integers with sum<=cap, each fourth equal cap//3 and symmetry applicable. Independent direction signs {-1,0,1}, every third same shared direction; 1..9 rows, assignment mode=(i+t)%4, inactive side forced fixed 0, fixed active side bounded request. Snapped intercept integers 0..cap, open/closed half-integer interval endpoints with span 0..32, preserved nested subinterval in 75% rows. Includes mixed modes deliberately for ranking coverage; actual mode eligibility still from each input scenario, never promote an unsnapped candidate above compatible snapped ones. q_auto half-integer, long shoulder 0/1/equal. Evaluate all feasible lattice slots independently vs only adjacent representable event candidates. Reverse enumeration and both direction encoding models. 
Second run 1000 cases: same synthetic problem generator with actual IEEE float32 65 successive representables around ±2^k (k cycles -20..20): 32 nextafter in each direction, exact binary rationals, normalize by smallest adjacent spacing. This preserves nonuniform lattice around powers of 2. Computation of all rank metrics then exact rational, **not simulated GN float32 evaluation**. 
| Metric | Uniform exact lattice | Float32 representable q lattice |
|---|---:|---:|
| Cases | 3000 | 1000 |
| Feasible (row,q) slots exhaustive | 129626 | 33834 |
| Reduced representative slots | 46305 | 13857 |
| Empty input domains | 173 | 59 |
| Cases selecting corrected domain (either encoding) | 833 | 296 |
| Cases selecting direction fallback (either encoding) | 30 | 19 |
| Cases with applicable and selected exact symmetry (either encoding) | 749 | 247 |
| Winner / enumeration-order differences | 0 | 0 |
Total 163460 exhaustive vs 60162 reduced slots (63.2% reduction for these small research domains only; no runtime benchmark). R24 targeted rank: preserved farther from requested Freeze wins inside same direction/symmetry tier; corrected wins when only it satisfies requested direction. Strict open endpoint fixture q∈(0,4), integer grid, closest feasible representatives 1 and 3; never select 0/4. Still require reachability/full native domain, exact station tie handling and actual 5.3.

## 3. Numerical tolerance: preserve whole admissible ranges between tiers
For numerical metrics with tolerance, **do not** implement pairwise comparator "equal if abs(diff)<=tol": chaining can be nontransitive. Nor restrict candidates to original events then apply tolerance. Example E(q)=q on [0,1], tol=0.1; after E global minimum 0 the allowed band [0,.1] survives, next metric |q-1| chooses .1 (not initial event). Correct candidate approach:
1. Split intervals at existing events and maintain representable ranges (open bounds, point events separate).
2. For a monotone metric per piece find global m=min of endpoints across current surviving ranges; categorical metrics exact. 
3. Intersect every current range with metric<=m+tol. Threshold introduces new boundary; solve affine inequality or linear-fractional inequality after positive denominator, then round inward and validate (independent oracle binary search of sorted representative index).
4. Repeat next tier globally across all assignments/domains; do not retain only one winner from each station assignment before global filter. Preserve entire score-tie ranges. 
Numerical test Random(20261203), 1500 input domain cases same uniform setup §2. Research tolerances E 0..3 units, longer-side error 0..2, proportion 0..4/50, q distance 0..3; all categorical/remaining ties exact. Monotonic range-endpoint min plus binary-search threshold vs full independent enumeration and global filtering: **65274 feasible slots, zero differing surviving sets**; 379 cases differ from all-exact ranking, as expected (no claim these arbitrary numeric tolerances are suitable for Blender). These are tests of global selection algorithm independent of full feasible domain generation.

## 4. Precision budget — scales and representable points
For positive normal float32 q, ULP = 2^(floor(log2(q))-23). Measured nextafter toward +infinity:
| q (BU) | next spacing (BU) |
|---:|---:|
| 1 | 0.00000011920928955 |
| 8 | 0.00000095367431641 |
| 16 | 0.00000190734863281 |
| 128 | 0.0000152587890625 |
| 10000 | 0.0009765625 |
| 100000 | 0.0078125 |
| 1000000 | 0.0625 |
At 16 BU the positive-side spacing exceeds seam EPS 1e-6, at 128 exceeds cut dedup 1e-5, at 1e6 exceeds .02 reserve. This is representability (spacing), not a measured native FLOAT Boolean error or a proposal to raise Merge EPS or clamp coordinates. Use already required working-space math, relative/local coordinates and dimensionless parameters when possible; retain actual final generator constraints, restore may still round. Compare represented absolute positions and local differences separately. For positive Fsum, compare proportion via cross-multiply where products safe; never divide by zero, work in normalized variables without dangerous products. Exact polynomial roots and exact feasible interval not proof that a representable q preserves actual anchor, 1:1 and final knots. If no representable candidate meets original guard, report per existing M09/131; don't silently move angle/anchor or change EPS. Need characterize compiled GN internal arithmetic, subnormal behavior, rank/anchor conditioning, root interval boundaries, ties and actual native output. No new production epsilon adopted.

## 5. Q137 — necessary correction of both Manual controls
R24 already establishes preservation before Distance and permits correction toward neutral only after no preserved candidate in best direction/symmetry tier. It does not state a priority when the **same chosen Snap/Placement** has several different compatible corrected allocations. Example within one station assignment:
S=T=5, q=0, station k0=.5,k1=4.5, bounded Freeze=(.5,.5). Previous on both sides implies F0+F1=1 and F0≤.5,F1≤.5, so q=0 is the only in-direction q for this assignment. B0=1.5,B1=3.5, H=2.5, l=1.975, hence q fixed and exact anchor required. Free lengths (1,2,1), S_f=4, W_auto for bend=2, requested Bend Width=-20% (Wb_req=1.6), requested Bias=+.5 (start share .25), no physical saturation. Full requested W=(.6,1.6,1.8) gives inverse l=.5+.6+.5*1.6=1.9, not target 1.975.
At this q anchor equality W0+Wb/2=1.475 and W1=4-W0-Wb. Valid toward-neutral allocations on Wb∈[1.6,1.9], effective Bias=1-2*W0/(4-Wb). Endpoints and example balanced result:
| Outcome | Keep Width | Keep Bias | Balanced example |
|---|---:|---:|---:|
| Effective Bend Width | -20% | -5% | -17.8233% |
| Effective Bias | +.4375 | +.5 | +.4455825 |
| W0 | .675 | .525 | .6532330 |
| Wb | 1.6 | 1.9 | 1.6435340 |
| W1 | 1.725 | 1.575 | 1.7032330 |
| Fraction of requested Width deviation removed | 0 | .75 | .108835 |
| Fraction of requested Bias deviation removed | .125 | 0 | .108835 |
All maintain same chosen stations, q, Freeze, 1:1, total length and exact anchor; independent rational check on 301 interpolation points. These are effective values, original inputs never changed. Balanced example minimizes max proportional toward-neutral correction on this one-dimensional segment: equality (Wb-1.6)/.4 = (1.9-Wb)/(4-Wb), Wb=3-sqrt(1.84). No global proof for all saturation regimes of balanced metric.
**A recommended:** after station/placement ranking, on the feasible corrected allocations at chosen q minimize additional deviation of effective Bend Width from its physically saturated request first. Among those minimize additional Bias deviation from physically admissible request at that width; neutral range only. Reason: Width defines bend allocation, Bias distributes remaining straight length; ordered controls are more predictable, no arbitrary cross-unit metric. At fixed q feasibility is a bounded convex width polygon intersected by linear anchor; project onto Wb, choose closest allowed to saturated request, slice at that width and choose x=Start Width closest to admissible requested share. When shoulder remainder positive, Bias is monotone in x for fixed Wb; when Bias inactive do not invent an effect. This is exact real-valued minimization candidate; actual representability and saturated/inactive cases still to test. 
B: minimize the larger normalized fraction of necessary movement toward neutral across Width and Bias, then sum if tied, with deterministic ties. In saturation use physically allowed request baseline and normalize by nonzero effective deviation to neutral; no degree of freedom for zero available correction. Better balanced compromise but couples independent controls and introduces nonlinear ranking; complete saturation and numerical metric still require engineering. C own variant, D defer. No extra socket. Do not adopt A or B before response, do not change R24's higher tiers or decisions for ordinary physical saturation. 
Q137 addresses correction only; **unnecessary** Manual corrections remain prohibited per R24 within best direction/symmetry tier.

## 6. Next
M04/M05 reduce all-tier search over already obtained domains (including tolerance filtering), but need actual combined oracle domain+ranking on shared round-trip fixtures, exact direction/zero/tie semantics on real station cases, condition-aware precision rather than arbitrary tolerances, Q137 necessary clamp metric and true GN expressibility/performance. M07 FACE cutter provenance and plane-local weld R26, M08 native valid symmetry R27, M09–M11 remain. Local Blender 4.3.2, target 5.3 not validated; no generator or release authorization.

## 7. Закрытие Q137 — R28
137 A (П), direct author answer. Adopt A in §5: minimize additional Width deviation first, then Bias at chosen width, only within selected q/station allocation and only when R24 requires correction. B not adopted. Engineering checks remain.

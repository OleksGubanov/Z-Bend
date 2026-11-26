# Математический аудит №4 — M02/M03: signed Profile, equal chords и сечения
26.11.2026. Независимый численный эталон, не код генератора, не GN и не измерение Blender. R22 неизменен. Q134 открыт.

## 1. Устойчивое представление continuous oracle
Временно C=(0,0), t0=(1,0), t1=(cos θ,sin θ), A=-s0*t0, B=s1*t1, h=|θ|/2. Для 0<|θ|<π, s0,s1>0:
- a(u)=[sin((1-u)h)/sin h]^2, b(u)=[sin(u h)/sin h]^2.
- P_half(u)=-s0*a(u)*t0+s1*b(u)*t1.
- P0=lerp(A,B,u); P1=lerp(A,C,2u) при u<=.5, иначе lerp(C,B,2u-1).
- p=abs(Profile); P=lerp(P0,P_half,2p) до .5, далее lerp(P_half,P1,2p-1). Это тот же skew-scaled круговой эталон M02, но без обращения почти вырожденного skew basis. Guard θ=0, chord=0 и вырожденных setback сохраняется.
- a'=-h*sin(2(1-u)h)/sin²h; b'=h*sin(2u h)/sin²h. Производные chord/sharp линейны по ветвям; при u=.5 sharp one-sided.
- Отрицательный p: отражение окончательного P о хорду AB; знак θ отражает плоскость по x. Изометрия сохраняет все длины, поэтому решение параметров u можно переиспользовать. При симметричных s0=s1 проецировать на u_i=1-u_(N-i). End alignment применяется к сечению отдельно (R22).

## 2. Почему прежний nested equal-chord search недостаточен
На 315 формах (9 углов ×5 ratios ×7 profile magnitudes) sampled derivative distance from previous point to later point (129 samples, starting indices stride 4) немонотонна в 92 случаях. Следующая точка может иметь несколько корней одного расстояния; локальная бисекция/greedy не гарантирует всю цепочку. Выбираем для независимого эталона совместное упорядоченное решение, не утверждаем его как единственный GN solver.

Искомые u_0=0<u_1<...<u_N=1; e_i=P(u_i)-P(u_(i-1)); r_i=|e_i|²-|e_(i+1)|². Jacobian tridiagonal:
J_(i,i-1)=-2 e_i·P'_(i-1); J_(i,i)=2(e_i+e_(i+1))·P'_i; J_(i,i+1)=-2 e_(i+1)·P'_(i+1).
Thomas solve for step -r, line search 2^-j for j=0..23, strict ordered gap>1e-14, residual sum of squares decreases or converges; ≤100 iterations per seed. Symmetric projection as above. Test criterion relative chord spread ≤1e-9 (oracle accuracy only, not product GN tolerance).
1. Initial parameters from inverse sampled cumulative arc length (512 subintervals), uniform u second seed.
2. For ill-conditioned near-sharp profiles, try branch distributions: k internal points below .5, u_i=.5*i/(k+.5); remaining u=.5+.5*(j-.5)/(N-k-.5), j=1..N-1-k. Try counts near initial branch distribution first; continuation from p=0 in 40 steps if needed.
3. Sharp analytic seed: k edges before C, m after, k+m=N-1; one bridging edge; a=s0-kℓ, b=s1-mℓ, a²+b²+2ab*cosθ=ℓ². Coefficients A=k²+m²+2km*cosθ-1, B=-2(s0*k+s1*m+cosθ*(s0*m+s1*k)), C=s0²+s1²+2*cosθ*s0*s1. Keep real positive roots with a,b≥0 and ordered parameters, u_i=iℓ/(2s0), from end u=1-jℓ/(2s1). Solve smooth near-sharp target from seed. This is NOT the actual ±1 output rule: keep mandatory sharp corner where applicable; do not shortcut the corner.

## 3. Numerical evidence
Grid: θ=1,15,45,90,120,150,165,175,179 degrees; s0=1, s1=1,.5,.1,.01,.001; p=0,.1,.25,.5,.75,.95,.999; N=3,4,5,8,16,32,64.
| Stage | Solved / tested | Notes |
|---|---:|---|
| Initial Newton seeds | 2158 / 2205 | 47 failures, max accepted spread 9.8866e-10 |
| Branch multiseed / continuation | 44 / 47 | 339 branch seeds; 3 extreme cases remaining |
| Analytic sharp seed | 3 / 3 | θ=165,175,179; ratio=.01, p=.999,N64; spreads 6.86e-13,1.22e-12,1.57e-12 |
| Combined | 2205 / 2205 | all tested finite positive shapes |
Reflection invariance sampled at candidate parameters: maximum absolute chord difference 1.23e-15 normalized BU; symmetric circle chord error max 1.25e-16. Not a proof of existence/uniqueness globally, best smoothness ranking, real Mesh Bevel semantics or resource cost in GN. Do not bypass Mesh Bevel-first decision. Independent checks sample rather than prove absence of intersection: 585 symmetric/asymmetric signed non-sharp profiles, no sampled proper arc self-intersection or mixed turn direction, 56 sampled arc/shoulder crossing cases (e.g. θ120°, s1=.1, p=-.999; shoulders extended .5). Treat defined finite poor results according to M09, not hidden correction. Validate actual equal-chord polyline and full deformed envelope later.

## 4. Stable interior Offset miter
c=t_prev·t_next, s=cross2(t_prev,t_next) for unit vectors. Let k=s/(1+c) if c>=0, otherwise k=(1-c)/s. m=n_prev-k*t_prev. Equivalent to (n_prev+n_next)/(1+c), hence m·n_prev=m·n_next=1. Exact antiparallel c=-1,s=0 is singular; parallel same direction k=0. Negative cross retains signs. Near-antiparallel true miter can be huge: do not hide through arbitrary clamp.
15 finite angles from 0 to 179.99999°, plus exact 180 singular. Double max absolute normal residual: original .0027371, stable 2.22e-16. Simulated scalar float32 rounding in canonical basis: original 4 undefined and max .034373 residual among defined; stable 0 undefined, max 7.64e-8. At 179.99999° true abs(k)≈1.1459e7. Not Blender measurement; precision and guard calibration against target remain required.

## 5. Automatic end alignment (R22)
Natural on nonzero shoulder: actual adjacent tangents determine miter. When shoulder exhausted, virtual shoulder t_v and actual first/last guide edge tangent t_e may differ. With n_v,n_e unit left normals, require m·t_v=0 and m·n_e=1 for Offset. Unique m=n_v/(n_v·n_e) for nonzero dot. This preserves both end plane alignment and displaced edge normal distance. Dot=0 with nonzero depth makes two requirements incompatible; no finite section satisfying both. Example symmetric θ=90°, p=-1 first edge is perpendicular to virtual shoulder. Exact zero-depth position itself is P; do not compute 0*infinity. Negative denominator reverses section; near-zero denominator can cause extreme finite extension. Diagnose reversals/collapse; undefined -> M09 (last valid actual intermediate); do not add ears/segments/hidden geometry correction. Threshold depends on float precision, not a new user parameter.
Uniform: same translated interior arc, full setback boundary candidate m=n_v (aligned plane and thickness relative virtual shoulder); R22 grants endpoint alignment priority over strictly translated arc at boundary. No zero-width interpolating interval invented. Test actual transitions.
Sampled endpoint study (uniform u, not final equal-chord positions): 9 angles ×5 ratios ×15 signed profiles [-1,-.999,-.95,-.75,-.5,-.25,-.1,0,.1,.25,.5,.75,.95,.999,1] × N=3,8,64 ×2 ends =4050. 4041 with abs(dot)>=1e-8, 9 below, 826 negative scales. Max abs scale 51856.78, normal residual 5.69e-14, perpendicular residual 1.78e-15 in regular cases. 1e-8 only research classification, not product guard. Validate final guide, zero/near-zero depth, shoulder exhaustion, actual seams and precision.

## 6. Open product ambiguity — Q134
R16/84: sharp corners same in both modes, symmetric example. R15: negative profile reflected after asymmetric transform. R21/118: Uniform translation; R22: automatic endpoint alignment. For nonzero shoulders, θ90°, s0=1,s1=.5, p=-1: A=(-1,0), reflected corner K=(-.4,.8), B=(0,.5). Offset m_A=(-.5,1), m_K=(-.2,1.4), m_B=(-1,2); Uniform b=(-1,1) at all three. At d=.15:
| mode | A' | K' | B' |
|---|---|---|---|
| Offset | (-1.075,.15) | (-.43,1.01) | (-.15,.8) |
| Uniform | (-1.15,.15) | (-.55,.95) | (-.15,.65) |
Symmetric p=-1 case has identical sections. Ordinary p=+1 sharp paths can coincide geometrically on straight offset lines while using different subdivision positions, provided finite nonreversed intervals. Asymmetric negative sharp corner adds genuine non-collinear joints to shoulder/arc; same outline and same-arc translation generally cannot both hold. Do not add an exception without agreement.
Q134 A recommended: preserve general mode contracts, allow asym negative sharp results differ; avoids switching mode-specific deformation exactly at -1 (not a proof of continuity of discretized vertex correspondence). B: require Uniform use Offset at exactly -1 for asymmetric case too; creates special branch and discontinuity vs near -1. C: own version. D: defer. Status O, before author response. [QUESTIONNAIRE](QUESTIONNAIRE.md).
 
## 7. Remaining engineering
M02: actual Mesh Bevel comparison, GN feasibility/bounds, z/degenerate and global smoothness selection. M03: guards under actual precision, V04 fixture including Q134, final equal-chord ends, actual self-intersection and finite poor-result diagnostics. M04/M05: global joint ranking and closest feasible Manual correction still pending. M06–M11 pending as in REMAINING_POOL. No full V01–V16 passed, no generator started.

## 8. Закрытие Q134 (R23)
Прямой ответ 134 A. Общие формулы Offset/Uniform сохраняются; асимметричный -1 может различаться. Не добавлять special branch. Все численные ограничения аудита остаются.

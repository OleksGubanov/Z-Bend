# Z-Bend — аудит опциональности, когнитивной нагрузки и алгоритмов №1 (26.11.2026)
Статус: **проект пересмотра R01–R21** по запросу автора; варианты 122–133 в QUESTIONNAIRE, все О. Ничего не удалено из действующего manifest. Численный аудит независимый, без GN и Blender 5.3. Не измерялись фактические node counts, build time, runtime, UX и API availability. Код генератора запрещен AGENTS до явного разрешения. Предыдущий [MATH_AUDIT_01](MATH_AUDIT_01.md) остается действующим как независимые подстановки.

## 1. Картина пользовательской задачи
- Essential controls: Selective, Bend Axis, signed Angle, Length pair, Size Mode/active size, Profile, Segments, Bend Mode, Curve Depth. Это намеренные геометрические степени свободы, а не служебные стратегии. Mirror xyz отражает выбранный source до bounds и отличается от смены bend sign. Не угадывать художественный выбор из формы меша. 
- Advanced intentional controls: Bounds Auto/Custom, target length and anchor, width/bias, Freeze, Straight Margins, Supports, Extra Cuts, Triangulate; эти параметры определяют физический результат, нельзя автоматически отменять явные запросы.
- Engineering: pair decode, symmetry when request symmetric, finite validity, mandatory cut detection, snap ranking, endpoint alignment, seam/weld provenance, choosing reusable stages. Автоматизация должна быть детерминированной, объяснимой, без изменения authored mesh/UV, без fallback на другой cutter.
- Diagnostic: Preview (default Result) и Point Size (только guide previews если UI позволяет) сохраняются; не заставлять пользователя выбирать внутренние этапы normal Result; исключать неиспользуемые вычисления при подтвержденной GN lazy evaluation semantics. Realize Instances explicit: изменяет representation, не определять автоматически.
- 48 строк SOCKET_MANIFEST включая Geometry input/output; 46 строк после исключения Geometry, +6 дополнительных логических sockets (Mirror axes +2, End Alignment +1, Freeze +1, Margins +1, Supports +1) = **52 публичных поля/сокета** включая Selective field, vector pair считается одним socket. При всех A −13 = **39** (−25%). Это оценка manifest, не число реально видимых полей при collapsed panels, не число node links/nodes. Conditional UI API pending. Menu item count меняется отдельно. 
- Предлагаемая прогрессивная организация: Shape/Orientation и Selection — повседневный сценарий; Bounds/Mapping/Freeze/Margins/Supports/Topology — по задаче; Advanced — Snap Rule, Preview, Point Size, Realize. Если native API не поддерживает nested/toggle/conditional panel, отдельно сообщить и согласовать UX, не скрывать поля выдуманным API.

## 2. Где реально ветвить, где параметризовать
| Concern | Тип | Проектный принцип и экономия |
|---|---|---|
| Invert + signed Angle | дублирование одного состояния | один signed angle; даже при B один decode sign, не отдельный pipeline |
| X/Y/Z + Mirror | выбор базиса/transform | матрица T, parity и masked mirror единожды; не 3*8 разрезающих графов |
| Setback/Radius/Straight Length | три размерные семантики, один canonical pair | decode S0,S1; 1 guide builder, не 3 |
| Offset / Uniform | разные section basis | общая ordered guide, one map + P(s)+d*m(s); выбрать basis field, не дублировать Slicer/Mapping |
| Profile sign | один oracle + отражение | absolute shape, negative reflection in target plane, не две реализации |
| Preserve Symmetry | branching clamp | сравнить effective requested pair до clamp; если A auto, одна deterministic rule |
| Align Faces / Align Segments | разные constraints (особенно full setback) | A снимает forced tangent constraints, ears для Profile=0 из Align Segments и связанный сложный solver. Не обещать одинаковые Natural/AlignFaces формы |
| Optimize Cuts | параметр topology vs математическая необходимость | A always drop strictly redundant stations, preserve semantic tags; критерий §4 |
| Stretch / Length / Manual | три режима target, две нейтрализуемые поправки | один target length decode, one partition solver; effective width/bias 0 при Auto даже при сохранении toggle |
| Freeze + Straight Margins | no-op vs positive | один length pair and active mask per operation; A independent zeros; не 4 отдельных реализации |
| Snap Rule + Priority | ranking policy | один candidate enumerator, feasibility first, order of score fields; не копировать solver для 3*2 modes |
| Snap Extra | потенциальная обратная зависимость, staged snapshot сейчас | A fixed basic station set, final extra placement only downstream, 1 source of truth |
| Mirror/Preview/Realize/Bypass | разные intentional outputs | один geometry stream, stage references; no processing False; Preview select actual stage; no extra runtime diagnostics geometry in Result |
| Planar/Follow Supports | различие geometry/call site | не эквивалентны вообще; один reusable Slicer с pre/post call sites, skip empty plans; §5 |
| Beauty/Symmetric/Alternate | topology planning | common verify source pair/end pair, stable diagonal selection, Beauty for ineligible; A removes parity/strip topology (not symmetry) |
| Slicer | repeated unit operation | reusable group with immutable CutPlan, per-island/plane seam proof; BOTH FLOAT Booleans same input, no fallback. No combining calls across changed geometry unless equivalence proven |

Все изменения public semantics только после ответов. Reusing group definition не гарантирует меньше runtime evaluations; estimates по реальному generated graph and evaluated Blender fixture.

## 3. Связанные зависимости M04/M05 — точный анализ
Обозначения: source interval [a,b], S=b-a, origin l=-a (в опыте 0<l<S); target interval [q,q+T], anchor H. Freeze Start F, End=0, Manual OFF. Min reserve 0.02, cap=min(S,T)-.02. 
Внутри source f_q(0)=q+g(l,F), где g=l при l<=F, иначе F+(l-F)*(T-F)/(S-F).
При Snap Start к фиксированному station k: F=k-q, т.е. q и Freeze связаны. При локальном Nearest выбор k зависит q; mapping anchor определяет q. Это математический цикл, НЕ доказанное кольцо links в GN (граф еще не собран). Наивное обновление q=H-g(l,F(q)) не гарантирует convergence даже при неизменном k.

### Контрпример фактически воспроизведен
S=2, T=3.5, l=1.2, H=.5, F_request=.4, K={0,1,...,8}, cap=1.98, Nearest. Начальное q=H-T*l/S=-1.6. 
| Итерация | q | k | F | следующее q | f_q(0) |
|---|---:|---:|---:|---:|---:|
| 0 | -1.600000 | 0 | 1.600000 | -0.700000 | -0.400000 |
| 1 | -0.700000 | 0 | 0.700000 | -1.276923 | 1.076923 |
| 2 | -1.276923 | 0 | 1.276923 | -0.700000 | -0.076923 |
| 3+ | повтор | 0 | повтор | повтор | не H |
Точное решение существует: F=1, q=-1, f_q(0)=.5, k=0; следующая station 1 дает F=2>cap. Не исправлять циклический процесс произвольным числом итераций.

### Предложенный независимый root oracle
Для каждого immutable station k:
- Если origin в Freeze: q=H-l, F=k-q>=l; проверить cap и anchor.
- Иначе d=H-k, уравнение d*(S-F)=(l-F)*(T-F), т.е. F²+(d-l-T)F+l*T-d*S=0. Перебрать real roots, F<=l, 0<=F<=cap; определить q=k-F, проверить anchor непосредственно (retain valid candidate only).
- Для каждого root проверить direction и joint conditions. Strict local Nearest дополнительно требует, чтобы k победил среди всех feasible distances при этом q. При предлагаемом 131 A ranking производится только среди roots, совместимых с anchor; локально ближайшая station может быть недостижима. No-compatible snap — unsnapped capped requested F с диагностикой, затем guard if impossible. Это только предложение, до ответа действует R21/R08.

### Выполненный дискретный sweep
S∈{2,3,4,5,6}, T∈{1.5,2.5,3.5,4.5,6.5,8.5}, l∈{.2,.7,1.2,1.7,2.2,2.7,3.2}, 0<l<S; F_request∈{.4,.8,1.2,1.6,2} clamp cap; H∈{.5,1.5,2.5,3.5,4.5,5.5}; K={0..8}. Вычисления double, 1e-8 numerical residual/filter/tie tolerance в эксперименте (не GN tolerance). Перебраны 5580 parameter combinations (возможны совпадающие effective inputs после clamp). 17280 прошедших residual корней (с повторами на границе/дискриминанте), max abs error 1.60e-14.
| Outcome | Cases |
|---|---:|
| Strict locally nearest snapped root exists | 4899 |
| Strict root absent, but compatible non-locally-nearest snapped root exists | 561 |
| No compatible snapped root | 120 |
| Total | 5580 |
681/5580 не имеет compatible strict local Nearest (12.20% выбранной искусственной сетки, не статистика реальных мешей). Unsnapped fixed F дает exact analytic q=H-g(l,F) в этой упрощенной модели; full Manual/Freeze2/root range not tested. 
Пример no strict root: S=2,T=1.5,l=1.2,R=1.2,H=.5. q=-.4596875763,F=.4596875763,k=0 удовлетворяет anchor; при этом nearest к 1.2 station 1 (F=1.4596875763), которая не имеет такого joint root under this example. 131 A выбирает feasible candidate, B guard after authorized clamp. 
При двух snapped sides fixed k0,k1: F0=k0-q, F1=q+T-k1, sum=T+k0-k1 independent q. В свободном интервале g=F0+(l-F0)*Tfree/Sfree. Anchor equation affine in q under fixed pair and Manual OFF, проверять protected sides отдельно. При одной snapped стороне другой fixed, аналогично rational equation degree<=2. Дальше Manual Width/Bias, active constraints and pair ranking need explicit piecewise solution; feasibility не доказана. Naive O(K²) enumeration pairs worst-case; bound search by candidate direction/reserve, avoid duplicate candidates, GN Repeat implementation not written. 
**Extra Cut feedback**: final Extra eligibility зависит от slope, section change and Freeze; если использовать final extra station set как input Freeze Snap, возникает второе кольцо. R12 уже замораживает предварительную сетку, т.е. не утверждаем наличие фактического graph cycle; цена — separate candidate snapshot and final grid with possible stale eligibility. 130 A removes option, immutable base stations after Margins, Extra only downstream. 130 B retains snapshot and keeps chosen Freeze boundary mandatory per R12. 
Proposed DAG 130 A / 131 A:
```mermaid
flowchart TD
 G[Canonical guide after Straight Margins] --> K[Immutable base stations]
 K --> J[Joint constrained placement and mapping]
 P[Inputs and source bounds] --> J
 J --> F[Finalized GuidePair and MappingSolution]
 F --> E[Mandatory and optional Extra Cuts]
 E --> C[CutPlan]
 C --> S[Triangle Slicer]
 F --> D[Deform]
 S --> D
 D --> SP[Supports and triangulate]
```
Snap Straights consumes pre-margin basic stations, does not read its own output.

## 4. M05 — автоматическая оптимизация только доказанной избыточности
For each source interval x, with correspondence f and section vector m, Q(x,d,z)=P(f(x))+d*m(f(x)) + height. P and m piecewise affine in x. A shared internal station is redundant iff continuous P,m and same source derivatives P'_left=P'_right, m'_left=m'_right, no mandatory tag and no user Extra Cut, in applicable tolerance. Test guide derivative & section derivative, not just collinearity. Cut topology simplification ≠ changing authored mesh. If d all zero, do not silently infer simplification that would alter behavior for another input/depth; use robust explicit invariant, future optimize under proof. If slopes/section/tags conflict, retain. Dedup near stations 1e-5 per R17/R21, weld 1e-6 separate.
Executed four illustrative cases x=[0,1,2]:
| P | m | mandatory | removable |
|---|---|---|---|
| (0,0),(1,0),(2,0) | (0,1) constant | no | yes |
| (0,0),(1,0),(3,0) | constant | no | no (P' jump) |
| (0,0),(1,0),(2,0) | (0,1),(-1,1),(-1,1) | no | no (m' jump) |
| linear, constant | constant | yes | no |
This is a test at exactly known station triples, not a complete dedup solver. Proposed 125 A: only prune final redundant cuts after mapping; immutable Snap candidates are not rederived from pruned cut plan. A base station selected by Snap/Freeze becomes mandatory even when shape is collinear. Form Extra Cuts on actual remaining eligible deforming segments; preserve required and explicitly requested cuts. This prevents another feedback loop. 125 A affects explicit desire to keep redundant subdivisions; needs author consent.

## 5. M06 — почему Supports нельзя автоматически объединить по одному критерию «прямое плечо»
Planar: plane perpendicular to actual shoulder tangent t through P(s). Follow: deformed source plane spans Q(s,d)=P(s)+d*m(s), height. On same local sheet equivalence for all d iff dot(t,m(s))=0. A 90-degree Uniform Fillet shoulder interpolates m(u)=(-u,1), with t=(1,0); depth range [-.25,+.25]. 
| u, from end to arc | longitudinal span across depth 0.5*abs(t·m) | local equivalence |
|---:|---:|---|
| 0 | 0 | yes |
| .5 | .25 BU | no |
| 1 | .5 BU | no |
Even straight reference segment can have oblique deformed crosssection; choosing cut order from straightness changes desired geometry. Need global locality proof (no second piece of folded geometry crossing plane), not just tangent condition. 133 A keeps options, shares implementation; 133 B explicitly removes Follow without false equivalence. 
Symmetric Alternate similarly meaningful intentional variation but requires nontrivial strip/parity in arbitrary topology. 132 A removes it, not Beauty, actual-pair symmetry and central self-symmetric face rules.

## 6. Questions and potential reduction
- 122 **Invert Bend** — −1 Boolean, исключает два способа задать один угол; теряется быстрый переключатель при неизменном числе Angle.
- 123 **Preserve Symmetry** — −1 Boolean и ветвь clamp; нельзя оставить равный запрос и получить независимое ограничение без явного изменения размеров.
- 124 **End Alignment** — −2 Menu, устраняет ограничения tangent первого/последнего ребра и связанные ears/перераспределение; не гарантирует, что крайнее ребро будет параллельно виртуальному плечу. При полном setback изменяется Natural end section и возможно локальное отклонение от строгого переноса слоя (R21).
- 125 **Optimize Cuts** — −1 Boolean. Нельзя принудительно сохранить базовые лишние cut points на неизменяемом линейном участке. Складывать/удалять только stations с одинаковой полной функцией деформации (M05).
- 126 **Length Mode** — −1 socket; ровно 3 существующих состояния, все выразимы; нет потери функции или значения Custom Length.
- 127 **Manual Mapping** — −1 Boolean; теряется возможность быстро отключить ручную коррекцию, сохранив значения. UI не обещает недоказанной conditional visibility.
- 128 **Freeze и Straight Margins — активация сторон** — −4 Boolean. Исключение из общего правила pair inheritance (явно описать); пользователь вводит равные расстояния дважды, при отключении обнуляет значение.
- 129 **Snap Priority** — −1 Menu и один порядок ranking; теряется возможность предпочесть идеально точную пропорцию при гораздо большем абсолютном смещении.
- 130 **Snap to Extra Cuts** — −1 Boolean и устранение обратной зависимости/двух наборов extra eligibility. Extra Cuts не повышает разрешение Snap; для него увеличить Segments либо использовать unsnapped distance.
- 131 **Совместное решение Anchor и Snap** — Не уменьшает число controls, но убирает циклическую попытку пересчета; A может выбрать не локально ближайший station или показать результат без snap с предупреждением. Это уточнение приоритетов R21/R08, не самовольный fallback.
- 132 **Triangulation** — −1 пункт меню, не socket. Убирает глобальный алгоритм полос/чётности; пользователь теряет намеренный альтернативный рисунок диагоналей. Симметрия, central self-pair и fallback Beauty остаются.
- 133 **Supports — два способа нарезки** — A сохраняет Menu; B −1 Menu, но убирает намеренный наклонный follow-cut. Strict equivalence требует не только dot(t,m)=0, но и отсутствие других пересечений плоскостью.

Current R01–R21 authoritative until answers; questions 122–133 in [QUESTIONNAIRE](QUESTIONNAIRE.md). No automatic product changes. If all recommendations accepted, 52→39 public logical sockets and menu 3→2 triangulation modes, while retaining all intentionally different Bend modes, Size modes, Supports variants, independent artistic geometry parameters, explicit preview and Realize. Primary solver risks remain exact constrained M02 profile, coupled Manual mapping, boolean provenance, symmetric matching, Blender API. Planned work after responses: revise manifests/contract, then full two-sided solver and analytic feasibility branches, tests for cuts and section alignment and target API. No numerical sweep asserts GN implementation or performance.

## Итог раунда 25 — R22
Исторические оценки выше не являются текущей конфигурацией. 122 C исправляет неправильную трактовку Invert (4 квадранта на ось); 125 B,127 B,132 B сохраняют Optimize Cuts, Manual Mapping, Symmetric Alternate; 130 C исключает Extra Cuts полностью. Остальные A, включая 133 сохранение двух Supports. Итог не 39, а 41 socket. [Актуальный manifest](SOCKET_MANIFEST.md), [R22](REQUIREMENTS.md), [MATH_AUDIT_02](MATH_AUDIT_02.md).

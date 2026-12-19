# Z-Bend — карта проекта и зависимостей

> В разделе R45 для [Z-Bend 1.4](LOCAL_TRANSIT_1_4.md) указаны изменения входа D02, размещения переходов и подготовки D09.

Статус: рабочая карта проектирования, не утвержденная схема реализации. Источник нормативных требований: [REQUIREMENTS.md](REQUIREMENTS.md); история вопросов и ответов: [QUESTIONNAIRE.md](QUESTIONNAIRE.md); нерешенные вопросы: [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md). Карта покрывает все согласованные блоки, но не подменяет математические контракты и окончательный UI.

## 1. Поток геометрии и данных

```mermaid
flowchart TD
    I[Geometry + public inputs] --> D[Decode User Inputs]
    I --> RI[Optional Realize Instances]
    D --> RI
    RI --> S[Selective FACE]
    D --> S
    S -->|False| U[Unchanged branch]
    S -->|True| P[Prepare Source: Mirror + working axes]
    D --> P
    P --> B[Actual / Design Bounds]
    B --> G[Build Bent Guide]
    D --> G
    G --> F[Build Flat Guide]
    F --> M[Resolve shape and mapping]
    D --> M
    B --> M
    M --> FG[Finalized Flat Guide]
    M --> PM[Prepared Mesh]
    M --> BG[Corresponding Bent Guide]
    FG --> CP[Cut Plan]
    D --> CP
    B --> CE[Cutter Envelope]
    PM --> C[Triangle Slicer]
    CP --> C
    CE --> C
    C --> DF[Deform Mesh]
    FG --> DF
    BG --> DF
    DF --> PS[Planar Supports]
    PS --> T[Triangulate]
    T --> O[Restore and Invert result / final cleanup]
    O --> J[Join without weld]
    U --> J
    J --> R[Result]
```

Realize Instances default OFF; ON до FACE selection и bounds, OFF пропускает instances. Loose vertices/edges без faces неизменны и исключены из bounds. При полностью False расчет выбранной ветки не требуется, Result возвращает исходный вход. Preview выбирает согласованные промежуточные представления в Advanced; default Result; выбранный Preview — выход (Render/Apply warning), координаты и исключение ненужных вычислений еще согласовать. Straight Margins, Freeze, Snap, Alignment и Custom Length входят в совместный блок Resolve shape and mapping — порядок внутри утвержден в 38А: Bent/Flat Guide → Straight Margins + Snap → fixed basic stations → joint Length/Placement/Freeze/Snap/Manual Mapping → Finalization → mandatory Cut Plan + optional Optimize Cuts pruning (R22). Follow Profile входит в Cut Plan, Planar использует тот же Slicer после deformation. Не строить второй независимый базовый Cut Plan.

## 2. Карта блоков

| Блок | Вход / результат | Зависимости | Требования | Состояние |
|---|---|---|---|---|
| D01 Decode | Public sockets → effective values | R03 pair convention, side toggles | R02–R11.1 | Семантика частично утверждена; полный socket manifest открыт |
| D02 Selective | Geometry + FACE mask → True/False | Realize Instances, empty selection, loose geometry | R02, R11 | Порядок и loose geometry утверждены; прочие компоненты открыты |
| D03 Prepare Source | True → mirror + Flip Faces при нечетном числе осей, reversible axes, bounds | D02, Object Origin, custom bounds | R02 | R30: локальная ось вращения, точные T/T^T из legacy; Blender round-trip и ручная приемка ожидаются |
| D04 Bent Guide | Angle, length pair, size, profile, segments, depth → ordered mesh guide | D01, D03 | R04 | Size Mode/Radius, отражение Profile, нулевые плечи, равные сегменты N>=3 кроме ±1, опциональные Preserve Symmetry / End Alignment / Optimize Cuts утверждены по принципам; 41В.4 допускает неравные сегменты при несовместимости; UI/взаимодействие опций согласованы; 76–78: Bevel — первый кандидат, математический эталон Profile и точные равные ребра согласованы; точный GN алгоритм и плавное распределение открыты |
| D05 Flat Guide | Bent Guide → cumulative arc lengths and segment correspondence | D04 | R05 | 82: устранять нулевые ребра, близкие будущие cut points в 1e-5; 85: приоритеты и перенос semantic tags утверждены, tie-break/correspondence M05 |
| D06 Resolve shape & mapping | guides + source metrics + Straights/Freeze/Snap/Length/Placement → finalized pair + prepared mesh | D03–D05 | R05–R08 | R16: Auto fit и Origin anchor, 1:1 tails, относительный Bend Width, пропорциональный Bias и опция Snap Priority согласованы по смыслу; 94–95 приняты (R17), 96/104 A с поправкой R19; M04/M05 открыты |
| D07 Cut Plan | Finalized Flat Guide + Follow Profile → unique cut positions | D06 | R07–R10 | Единый источник и правило обязательного cut утверждены; точный алгоритм открыт |
| D08 Triangle Slicer | Prepared mesh + cut plan + envelope → sliced mesh | D03, D07, island separation | R10 | R17/98–99: provenance FACE; только доказанные seam-vertices, per-island/current-plane; GN механизм и fixtures открыты |
| D09 Deform Mesh | Sliced mesh + finalized guide correspondence → bent mesh | D06, D08 | R04, R05 | 43 A: offset line intersections; 79/81: острый угол одинаков, арка веерная vs вдоль биссектрисы, нормали/компенсация толщины; 84: визуальный эталон утвержден; generalized M03 открыт |
| D10 Planar Supports | Deformed mesh + reference guide → final support planes | D09, D08 reusable | R09, R10 | 59/61 A: gap к плечу, plane перпендикулярна плечу; 97 B: clamp gap к допустимому диапазону, без дубликатов; точная позиция M06 |
| D11 Triangulate | Selected result → optionally triangulated faces | D10 | R11 | 100–101: симметрия реально зеркальных faces, прочие Beauty; 105–106 A: зеркальная source/prepared и конечная correspondence, центральный без новой вершины; GN algorithm M08 |
| D12 Finish | Selected result → coordinate restore, cleanup, Join False | D02, D03, D11 | R02, R11 | 107 A: cleanup после обработки/restore на выбранной Result/Preview ветке до финального Join, False неизменна |
| D13 Preview / UI | Intermediate outputs + menu + point size → diagnostic geometry | D03–D12 | R11.1 | R31: Show Bounds viewport setup overrides Preview; 68–70 A для остальных режимов, Result default, Preview в Render/Apply с предупреждением |

## 3. Ключевые зависимости и инварианты

- Bent Guide определяет форму, Finalized Flat Guide — координаты нарезки, mapping связывает их. Нельзя независимо вычислять базовые разрезы.
- Straight Margins (R33/Q139 A) сначала преобразуют минимумы итоговых плеч от внешних концов в дефициты `max(0,Distance-natural shoulder length)`, затем прежний clamp/Snap; нулевой дефицит не активирует сторону. Меняют профиль и касательные плеч, но сохраняют длину опорной линии. Freeze сохраняет длину участков, не выпрямляет. O01 закрыт: Mapping по новым плечам и оставшейся кривой. Freeze budget ограничен min(sourceLength,targetLength)-0.02 с нижней границей 0. Extra Cuts после Straights, только в пределах guide и деформируемых участках; 39А: изгиб и растянутые/сжатые плечи; прямые без деформации исключены. 39А.1: проверять фактическую деформацию, включая OFF + Manual Mapping.
- Snap использует опорные узлы единой направляющей и исключает недопустимые кандидаты (36Б); при выходе за предел выбирает последнюю допустимую точку. 38В: при отсутствии кандидата в заданном направлении использовать последнюю допустимую точку в противоположном. 38Б: Advanced Boolean включает Extra Cuts в Snap Freeze, default OFF. 38Г: после пропорционального ограничения при конфликте Snap отступать к допустимым точкам, максимально сохраняя пропорции и симметрию. Не вводить цикл «snap зависит от итоговой позиции, которая зависит от snap». 38А.1: предварительные кандидаты на той же guide → Freeze Snap → окончательная фильтрация Extra Cuts; выбранная граница Freeze остается необходимым cut при смене коэффициента деформации. Последовательность утверждена. 38В.1: если кандидатов нет, ограниченная величина без Snap; равный Nearest — меньшая величина.
- Ручная длина и Manual Mapping не изменяют исходную форму Bent Guide произвольно. Выход за guide продолжается по прямым плечам.
- False не участвует ни в bounds, ни в mirror, ни в cut, ни в deformation, ни в cleanup; после Join не выполнять автоматический weld.
- EPS merge 1e-6, допуск близких guide/cut points 1e-5, геометрический резерв 0.02 и padding резака max(2%, 0.01) — разные понятия. Не смешивать.
- Не добавлять специальный UV/material algorithm; не исправлять пользовательскую топологию, не скрывать результат ошибки.

## 4. Этапы проектирования и будущей реализации

| Этап | Что завершить | Условие перехода |
|---|---|---|
| G0 — согласование функций | Закрыть оставшиеся открытые вопросы; уточнить scope, defaults и UI | Автор утверждает функции |
| G1 — математические контракты | Оси и bounds, signed profile, two modes, guide construction, mapping, snap, cutter planes, triangulation | Определены входы/выходы, единицы, формулы, крайние случаи и инварианты |
| G2 — интерфейс и GN architecture | Socket manifest; зависимости видимости; Bundle/group schema; node layout; preview; временные атрибуты | Автор утверждает технический план и явно разрешает код |
| G3 — будущая реализация | Python generator по блокам, независимые проверки расчетов и графа | Сборка без ошибок; не считать это проверкой GN |
| G4 — будущая проверка | Реальное выполнение в целевой Blender, ручные fixtures, ошибки, topology/UV visual checks | Результаты подтверждены; дефекты зафиксированы |
| G5 — будущий выпуск | Согласованный формат поставки, версия, лицензия, документация | Явное одобрение автора |

Все этапы после G2 — будущие, код еще не начат. Уровни и критерии приемки 120 A утверждены, baseline 16 категорий, конкретные случаи уточняются по проверкам. Релизный процесс отдельно.

## 5. Точка продолжения
[Pit Stop №1](PIT_STOP_01.md) — исторический снимок. Раунд 23 завершен, R20, [SOCKET_MANIFEST](SOCKET_MANIFEST.md) — согласованный UI draft, API pending. [MATH_CONTRACTS](MATH_CONTRACTS.md) M01–M09, [BUNDLE_CONTRACTS](BUNDLE_CONTRACTS.md) M11, [VALIDATION_PLAN](VALIDATION_PLAN.md) M12 — проекты. Раунд 24 (116–121) закрыт, все A (R21). [MATH_AUDIT_01](MATH_AUDIT_01.md) — первые численные проверки, не Blender. [GN_LAYOUT](GN_LAYOUT.md), [REMAINING_POOL](REMAINING_POOL.md). Код не начат; завершить математические решения, разрешимость, API, acceptance и получить явное разрешение.

## 6. Проект более простого DAG (раунд 25, еще не принят)
[OPTIONALITY_AUDIT_01](OPTIONALITY_AUDIT_01.md): Decode → guide/immutable stations → ограниченное совместное решение placement/Freeze/Snap/mapping → finalized pair → mandatory cuts + Extra Cuts → reusable Slicer → deformation → supports/triangulation/finish. Никаких cyclic GN links; математическая задача решается внутри D06, ее входы зафиксированы. Extra Cuts → Snap feedback исключается в 130 A (пока О). 131 A — новый proposed приоритет совместимости anchor+Snap, не менять действующую схему без ответа. UI simplifications 122–133 открыты. Dimensions/Shape/Curve Depth, selection, actual/design/envelope и core bend modes — независимые intentional degrees of freedom. Ветвление входных scalars/section coefficients вместо дублирования downstream groups. [MATH_AUDIT_01](MATH_AUDIT_01.md) результаты сохраняются.

## 7. Утвержденный DAG R22
D01 decode includes independent Invert J, one Length Mode enum, independent zero-active Freeze/Margins; D04 auto symmetric clamp + end alignment, Optimize Cuts toggle retained for final base plan. D05/D06: pre-Margins Snap Straights → fixed post-Margins stations → joint solver no replay → finalized guide pair/MappingSolution. D07 mandatory cuts plus retained base resolution when Optimize OFF; no Extra Cuts. D08 reusable slicer pre/post supports, D09 deform, D10 Planar, D11 three triangulations, D12 J / restore / winding / cleanup selected only, D13 actual preview. No Snap to final cut plan feedback. [MATH_AUDIT_02](MATH_AUDIT_02.md). Earlier design options are historical.

## 8. Joint solver internal dataflow (research)
D06: canonical stations and inputs → fixed station assignment → finite q event partition → piecewise width/bias clamp branches → inverse anchor roots/intervals → feasibility validation → ranking → one MappingSolution. No feedback from downstream cuts. Infeasible manual requests require joint admissible correction with diagnostics; [MATH_AUDIT_03](MATH_AUDIT_03.md) tests only fixed-neutral-placement clamp, not complete candidate-ranking or GN graph. Same schema regardless of manual toggle.

## 9. Shape/section dataflow (audit 04, research)
D04: decoded effective setbacks/|θ|/|Profile| → one ordered continuous oracle/equal-chord candidate → sign reflection → immutable reference stations. Raw endpoints and angle guards separate. D09: section coefficients from finalized guide and active/virtual shoulder tangents → stable interior miter or common Uniform translation → automatic endpoint alignment → finite/undefined diagnostic → deformation. Do not recalculate guide/mapping from depth or section diagnostics. Q134 O, pending sharp asymmetry interpretation. [MATH_AUDIT_04](MATH_AUDIT_04.md). Actual Bevel and GN expressibility not yet verified.

## 10. R23 — единое ядро сечений
134 A: в D09 сохранять общий Offset/Uniform algorithms на всей шкале Profile; никаких специальных переключений Uniform→Offset при -1. Симметричный эталон сохраняется. Q134 closed.

## 11. D06 candidate pruning/feasible domain (audit 05)
Station table immutable → sorted range filter (T-cap<=k1-k0<=T) → station assignment → exact requested roots / feasible corrected q intervals → tier ranking → one MappingSolution. Both snapped H in [k0,k1] reduces correction to 2D linear halfplane region per affine width branch; no cyclic links, no second cut set. Q135 O before final priority adoption. Other assignment domains pending. [MATH_AUDIT_05](MATH_AUDIT_05.md).

## 12. R24 — ranking D06
Hard compatibility → best direction tier → applicable symmetry tier → prefer preserved effective Manual (ordinary physical saturation allowed) → Distance + existing tie-breaks. Corrected domain only if no preserved member in best tier, minimize required correction for chosen candidate + diagnostic. No additional public branch/socket; immutable stations and one MappingSolution. 135 closed.

## 13. Audit 06 — domain and support scope dataflow
D06 common normalized width/anchor feasibility kernel → per-assignment preserved and correctable q domain (validated points + open spans) → R24 rank → one MappingSolution. D08/D09 preserve source interval provenance candidate → D10 Planar Support plane/block range certifier → safe scope selection candidate → reuse Triangle Slicer, preserve original adjacency/attribute data; technical proof remains. No downstream feedback. [MATH_AUDIT_06](MATH_AUDIT_06.md).

## 14. R25 — high-angle scope
D04/D09/D10 accept Angle ±180°, no high-angle-specific correction branch or mandatory local support isolation solely for |Angle|>120°. General numerical guards and diagnostics remain. D10 support overlap risk research no longer a blocking requirement for high-angle geometry. Review recommended-range fixtures and standard Slicer provenance independently.

## 15. Audit 07 seam/tri research
D08 current island & plane → expected seam references with iteration-local lineage → same input two FLOAT Booleans → proven cutter cleanup → branch-qualified Join → reciprocal seam pairs → conflict-free selected Merge batches (candidate) → next cut. Actual native identity/transfer remains prerequisite. D11 symmetric face pair validation → shared admissibility DP; self-symmetric face → invariant triangle or axis diagonal recursion → approved Beauty when no invariant valid triangulation. No extra vertices or user options. [MATH_AUDIT_07](MATH_AUDIT_07.md).

## 16. R26 — упрощенный D08
Supersedes the candidate seam-key batching in §15: current island & plane → same input two FLOAT Booleans → proven cutter FACE cleanup → Join → one Merge by Distance, selected abs(signed plane distance)<=1e-6, distance 1e-6 → next cut. No seam-key table, reciprocal matching, conflict graph, batches. No merge across separate original islands or Selective bypass. Native verification pending.

## 17. Audit 08 — D11 strip parity and correspondence (candidate)
D10 final mesh and proven source/final provenance → D11 reciprocal joint cycle matching → admissible diagonal/polygon triangulation → only for Alternate, compatible longitudinal strip grouping and graph constraints → independent connected components with two candidate phases. Reflection correspondence transfers phase, no re-index dependence. Conforming quad counterexample proves impossibility in some components. Q136 О: regular Symmetric on conflict vs partial Alternate (not adopted). D08 R26 local Merge remains independent of D11 matching. [MATH_AUDIT_08](MATH_AUDIT_08.md).

## 18. R27 — D11 Alternate parity
136 A (П): совместимый connected strip component → полноценный Alternate from center; несовместимый → обычный Symmetric + диагностическое сообщение именно о компоненте. Независимые компоненты не затрагивать; unmatched/central behavior прежний. Q136 закрыт. Реальные strip grouping и общая валидность остаются M08.

## 19. D06 global domain selection (audit 09 candidate)
D06 feasible station assignment domains tagged preserved/correctable → split events and representable ranges → global direction/symmetry/preservation → Distance/tie tiers via monotone global-min bands → select unique q and station assignment → reconstruct allocation on fixed-q feasible line/polygon. Do not prematurely discard other tie ranges or rerun Snap. Q137 О for final necessary Width/Bias correction metric, before adoption. [MATH_AUDIT_09](MATH_AUDIT_09.md).

## 20. R28 — D06 necessary allocation correction
Q137 A: selected feasible q/stations → feasible allocation domain at q → minimize extra Bend Width deviation → minimum extra Bias deviation at this width → validate original exact constraints and construct one MappingSolution. Do not rerank Snap or unnecessarily correct preserved Manual; diagnostics and physical saturation distinct. No UI change.

## 21. Audit 10 — D06 fixed-q allocation kernel candidate
After compatible rank selector, solve affine anchor on allowed width/share/floor domain by scalar interval clipping, projection or degenerate anchor branch. R28 Width first then Bias, one MappingSolution with exact inverse/1:1 validation. Q138 O: direction rank when only part of pair can meet Previous/Next; alternatives not yet adopted. [MATH_AUDIT_10](MATH_AUDIT_10.md).

## 22. R29 — D06 direction tier
Q138 A: hard feasibility -> minimize number of violated active snapped directions -> symmetry -> R24 -> Distance/ties -> R28. Per-side active status from R22; Nearest=0. No second Snap or independently computed station table.

## 23. Audit 11 — D08/M07 provenance and partition proof
Source/cutter FACE markers initialized independently for both branch inputs; unknown is not proof of cutter. Verify parent coverage, no overlap, intended side/noncrossing, authored coplanar preserved once, and native attributes. Oracle belongs to acceptance tests, not new runtime algorithm. Old FAST experiments show unresolved missed cuts and precision. Keep original R26 per-current-cut/per-island Join and local Merge. [MATH_AUDIT_11](MATH_AUDIT_11.md).

## 24. Audit 12 — D06 continuous compatibility candidate
Per immutable station assignment compute hard-feasible geometric q cells, sign partitions of requested/preserved and corrected anchor envelope; retain algebraic isolated roots and open/closed intervals. No coarse-q grid proof. Feed existing global R29/R24 selector; at selected q apply R28 fixed-q projection then finalized paired knots. No production tolerance or GN method adopted. [MATH_AUDIT_12](MATH_AUDIT_12.md).

## 25. Audit 13 — D04/D05/D09 candidates
Five-point Mesh Bevel first; normalized profile weights → forward requested shape → ordered semantic stations → equal-chord correction (PCR point-table candidate) → one cumulative Flat metric. Preserve exact roles/endpoints; no source mesh weld. D09 interpolate section vectors, J affine in edge parameter and depth, possible-collapse diagnostic from four corners. Target Profile/role/Repeat feasibility unverified; no alternate generator on failure. [MATH_AUDIT_13](MATH_AUDIT_13.md).

## 26. Audit 14 — D04/D05/D09 endpoint/guard contract
Exact +/-180° input remains allowed. Canonical antiparallel direction; separate exact angle/zero chord/section validity, do not merge nonconsecutive spatially coincident stations. Diagnostic per required artifact/precondition follows 102/103; finite poor stays visible, no hidden angle correction. [MATH_AUDIT_14](MATH_AUDIT_14.md), [GUARD_CONTRACTS](GUARD_CONTRACTS.md).

## 27. Audit 15 — D06 numerical resolver handoff
One immutable station assignment → geometry cells → local predicate/residual coefficient and sign rows → certified/uncertain event ranges → complete preserved/correctable domain union → global R29/R24/Distance tiers → R28 fixed-q allocation → validate final paired knots. Fixed-q paths bypass root search. Do not discard unresolved competitors or treat timeout as unsnapped eligibility, keep original signs and event identity. [Audit15](MATH_AUDIT_15.md), [D06 implementation plan](MAPPING_SOLVER_PLAN.md). No new public schema/control, native proof pending.

## 28. Audit 16 — integrated D06 exact reference
Actual station IDs/assignments → hard geometry + rank affine events → exact continuous algebraic predicate/residual roots → compare feasible point ranks and one-sided open limits → single attained winner → R28 projection → verify original inverse anchor and paired knots. Mark an unresolved limiting candidate rather than emit an excluded endpoint. 360 test problems, 334 winners, 81 irrational; no new production algorithm/tolerance. [Audit16](MATH_AUDIT_16.md).

## 29. Audit17 — D11 pairing and native handoff
Temporary source position evidence through D08/D09/D10 → current ordered corner cycles → conservative source-mean range lookup and unique joint reflection → dual-face validity → canonical diagonal/DP plan → R27 phases → native two quad-method FACE passes + authorized Beauty cases. N-gon arbitrary plan emission not established; do not conflate mathematical DP with native mesh operation. Source reference along post-deform cut edge ≠ analytic inverse. [Audit17](MATH_AUDIT_17.md), [D11 plan](TRIANGULATION_PLAN.md).

## 30. Native diagnostics 01 — target handoff
D08 actual 4.3.2 FLOAT/Join/local Merge and two-cut Repeat proof on simple fixture; larger-scale failures remain. D11 two selected native Fixed/Alternate passes execute known plan with shared edges. D10→D11 carry source reference on CORNER candidate (native LINEAGE evidence; POINT failed), not UV or seam match. No 5.3 result, arbitrary n-gon plan and real pair/strip field execution still open. [Native diagnostics](NATIVE_DIAGNOSTICS_01.md).

## 31. Target-only verification gate
Verified Blender 5.3.x executable → version check in runner and probe → isolated D02/D03/D08/D10/D11/P06 fixtures → exact source hash and native evidence → complete P/M capability proof → authorized generator → automated V01–V16 PASS → manual QA. No older/newer Blender branch as substitute. Host-only gate tests 12/12 PASS; target execution BLOCKED. [Gate](BLENDER_53_TEST_GATE.md).

## G3-01 (26.11.2026) — начало реализации
Автор прямо разрешил написать generator; продуктовые R01–R29 неизменны. [G3-01](IMPLEMENTATION_01.md): root + D01–D03 candidates + D04 seed + isolated D08 single X cut; incomplete/disabled, no user test. Target QA branch 24 PASS / 3 FAIL scale100 rotation / 3 INCOMPLETE, build 02f0899d78e3; no full native acceptance. G3 fixtures now executable in CI; 18/18 host-only tests. Still open D04 full, D05–D13 integration, M10/M11, all V01–V16. This supersedes historical design-only restriction.

## G3-02 (26.11.2026)
[Implementation 02](IMPLEMENTATION_02.md): D01 size modes, exact halfturn seed, native Bevel scoped to round/flat symmetric with two positive shoulders, local guide seam stitch, single-chain orientation, negative chord reflection, matching Flat Guide station IDs/S/Role. Profile/degenerate/asymmetric general solver and D06 onward remain open. 18/18 host tests, 8 required native checkpoint categories pending actual results. Workflow pull_request instrumentation only, manual gate remains false. No R-contract change or merge.

## G3-03 implementation checkpoint
D04 regular signed/asymmetric field + equal-chord candidate actual 5.3.0 12/12 scoped categories ([evidence](IMPLEMENTATION_03.md)); separate point-table research path not yet integrated as product. D05 preexisting corresponding station outputs tested; full station dedup and sharp/degenerate representation still pending, D06–D13 unchanged. No release/manual QA.

## G3-52 / TEST 03
D03/D12/D13 share the corrected R30 axis basis; all other stages and scopes unchanged. [Implementation 52](IMPLEMENTATION_52.md).

## G3-53 / TEST 04
D08: restored analytical bounding triangle (4.0.9 rev2 / 5.1.0) using Mesh Circle(3)/N-Gon and Set Position; after proven cutter FACE removal and Join, remove all face-less edges then face-less points from D02's guaranteed surface-only selected branch; perform R26 current-plane Merge (1e-6) within each Repeat, and repeat incidence cleanup after Merge. Existing original loose geometry is isolated in unchanged bypass. Shared Planar support cutter receives the same fix. No collinear dissolve, UV restoration, global weld, new solver or tolerance. [Implementation 53](IMPLEMENTATION_53.md).

## G3-54 / TEST 05
D13: Bounds / Show Bounds — Boolean, OFF, доступен в Auto и Custom. В viewport заменяет любой Preview на исходную входную геометрию без изгиба, разрезов, зеркалирования и изменения исходных атрибутов + единственный каркас активных Design Bounds (8 vertices, 12 edges, без faces). В Auto это Actual выбранной ветки; в Custom — введенные Min/Max в рабочем пространстве после Mirror/Axis (51 A); каркас возвращается в локальное пространство исходного меша обратными преобразованиями. Actual и Cutter Envelope отдельно не визуализируются. При неопределенных bounds показывать исходный меш без каркаса и предупреждение. Render сохраняет обычный выбранный Preview; перед Apply выключить Show Bounds. Никаких изменений математических bounds, нарезки или ориентации. [Implementation 54](IMPLEMENTATION_54.md).

## G3-55 / TEST 06 — release candidate (28.11.2026)
G3-55/TEST 06: Bend Width UI range -100…+100%, step 0.1 если доступен в RNA target snapshot; без нового math clamp. D11: убрать angle==0 и обязательный global reflection certificate, использовать defined candidate plane и actual reciprocal source/final cycles, сравнение 1e-5 BU только для D11 (не Merge). Projected orientation checks для quad; общий допустимый diagonal mirror, при двух вариантах выбирать по канонической геометрической стороне, native Beauty quality и геометрический tie-break. Unmatched/ambiguous и невозможная зеркальная диагональ — ранее согласованный Beauty. Центральный quad без инвариантной диагонали — Beauty/geometric tie. Неразрешенный D11 не уничтожает корректный bent mesh: явно показывать untriangulated bend с предупреждением; не подменять Symmetric целиком Beauty и не возвращать исходный меш. D04–D10, R26, R30/R31 и текущий R07 не изменены.
Недостатки: парные n-gons с несовместимой native triangulation, некоторые tied-centroid/degenerate quad cases, Alternate strip roots/parity и общая численная приемка остаются открыты. Изменения TEST 06 еще не проверены в Blender. Existing host 18/18 + syntax; existing native root fixture теперь проверяет curved Symmetric, не запускалась. Это кандидат на первый полноценный релиз, а не опубликованный stable. Релиз после ручного подтверждения измененного Symmetric и Bend Width. Optimization — следующий этап после baseline.
[Implementation 55](IMPLEMENTATION_55.md).

## G3-56 / TEST 07 — visible result on failure (28.11.2026)
G3-56 / TEST 07: D08/D10 repeat stores complete pre-Planar BentMesh and sticky AllDeformValid independently from FinalMesh/AllFinalValid, with nonempty per-island face check. Public D06-D10 pipeline recover=True selects full pre-support mesh only when Planar transaction fails; no partial rolled-back islands. D11 can still run on that complete bend; if it fails, use pre-D11 mesh and explicit message. D09/D10 separate status; root raw input switch for invalid Result or Preview. No change to actual D08 FLOAT cutter, local merge tolerance 1e-6, geometry deformation, supports location, or TEST 06 width/Symmetric changes. Additional complete bent accumulator may cost memory; profile in optimization phase.
Exact failed predicate on user's mesh is unknown: TEST 05 conflated D09/D10, plausible native FLOAT partition on folded mesh if Planar active. Code inspection confirms failed D10 partition invalidates all islands. No Blender or native CI run; existing host checks 18/18 and syntax passed. Existing root fixture adapted to visible unchanged raw input for invalid mapping/preview (not run). Manual check TEST 07 same asset, axis Y, Planar Start/End with positive gap, toggle supports; inspect bend visibility and separate warning. Native geometry and TEST 06 Symmetric acceptance still pending. Release candidate remains draft, no merge/publication.
[Implementation 56](IMPLEMENTATION_56.md).


## G3-58 / TEST 09 — Straight Margins от внешнего конца (28.11.2026)
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.
G3-58 / TEST 09: endpoint conversion перед существующим D06 clamp/Snap; 42 sockets, defaults (0,0), независимые стороны сохранены. Синтаксис PASS; host 19/19, включая новую scalar expression regression (8 примеров). Исторические внутренние arc-distance fixtures явно используют прежний внутренний контракт; добавлены 14 endpoint native trials и проверка public RNA/Preview, нативно не запускались. Blender 5.3.x manual acceptance pending. TEST 06–08 исправления сохранены; draft only.
[Implementation 58](IMPLEMENTATION_58.md).


## R40 — TEST22 / G3-74: Selective и утверждённая очистка (30.11.2026)
Прямое решение автора после ручного теста TEST20: версия жизнеспособна и приятна в работе; Cleanup Cut Vertices уже принят, не экспериментальная функция. ON по умолчанию, OFF сохраняет прежнюю неочищенную нарезку. Алгоритм, сокеты и защиты R36–R39 остаются неизменны. Цель ускорения — 16–32 мс на полном dirty evaluation, без потери качества. Final Position (Start/Center/End/Corner, Anchor Offset) применяется только к обработанной ветке Selective, включая её Bent Guide; FALSE-часть не участвует в расчёте Bounds/Anchor и возвращается без геометрического изменения. Join выполняется после позиционирования; пустая маска и прежняя политика обработки невалидных параметров сохраняются. Это заменяет ошибочную формулировку TEST11 о переносе всей смешанной маски. Два Z-Bend с независимыми Boolean FACE атрибутами Bend_1/Bend_2 должны допускать последовательную обработку в обоих порядках, не перемещая уже обработанный или исключённый остров. Не менять main, pre.5, TEST17 и опубликованный TEST20. Новый TEST22 — отдельный кандидат на базе TEST21, не разрешение публикации. [Реализация и проверка](TEST22_SELECTIVE_POSITION.md).

## R44 · Ветка 1.3

D06 → расчёт исходной длины и фактических Freeze. D07 → допустимые прямые участки, совмещение границ, номинальные сечения и параметры резов. D08 → плоскости на исходном меше с учётом глубины. D09 → возврат к координатам сечений и масштаб свободной части. D11 → прежние отражение и размещение с учётом новой длины. [Настройка и проверка](TRANSIT_1_3.md).

## R45 · Ветка 1.4

- F61 → Selective XOR Invert Selective → D02 → исходные ветви выбранной и исключённой геометрии, Preview, Only Selective и Final Position.
- F66 → Automatic или Manual → ограничители по фактическим Freeze и дуге → канонические станции D07 → исходная нарезка D08.
- D08 → локальный перенос X каждого исходного острова → захват координат для D11 → прежние D09 и D10. Sliced Mesh остаётся до переноса. Custom Mesh Length применяется в расчёте итогового пути по R44.
- Проверки в tests/blender_53_local_transit.py, tests/blender_53_shared_mask.py, tests/blender_53_transit.py и tests/blender_53_transition_cuts.py.

## R46 · F66 и проверка D09

Изменены только параметры интерфейса ROOT и родитель панели. [Скрипт обновления](../tools/update_transit_controls.py) переносит существующую панель без пересборки. [Аудит нарезки и результата](../tools/audit_local_transit.py) сопоставляет D08 и итоговый Result на одном меше.

## R47 · F66, автоматический расчёт

- D03 даёт выбранный меш в рабочих координатах. После D06 группа Straight transit limits выдаёт три номинальные станции каждого доступного плеча. Thickness compensation sections передаёт их только при принятой разметке.
- Fit automatic transit использует подготовленные рёбра, таблицу сечений, коэффициент Final longitudinal scale и карту D06. После штатных ограничений Transit on one straight arm меняются только три вектора управления соответствующей стороны на внутренней таблице.
- D07–D09 читают общий результат. Проверки на измеряемых рёбрах двух стенок и на разреженных профилях находятся в [blender_53_local_transit.py](../tests/blender_53_local_transit.py).

## R48 · [Guide Mapping](GUIDE_MAPPING.md)

D05 → D06 Straight → выбор пары и размещения на сохранённых точках → единая таблица X/S с ролями → D07. D09 масштабирует свободный путь, сохраняя базис. При положительной Cut Length калибровка переходов читает таблицу до масштабирования.

## R49 · [Radius и Cut Length](GUIDE_MAPPING.md)

Size Mode → D01 → D04. В режиме Radius одна длина задаёт обе точки касания. В D06 оба Custom используют одно значение Cut Length. Таблица D09 задаёт одинаковый путь для локальных переходов, геометрии и опор. В D12 используется исходная опорная точка.

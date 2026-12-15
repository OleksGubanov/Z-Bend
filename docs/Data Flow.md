# Z-Bend — Data Flow
**DF3 / DATA-FLOW-FIRST · 15.12.2026 · ROOT contract draft (macro map reviewed by author; exact interfaces and layout OPEN).**

Цель: понять весь модификатор как систему производимых и потребляемых данных, до проектирования отдельных нод. Карта пригодна для перестановки крупных блоков, выбора Pipeline/Branch, определения контрактов и переиспользования. Это читаемая проекция существующих `DEV3_UML.md`, `DF3_UML.md` и `DF3_CROSSWALK.json`, а не новый независимый реестр. Точные сокеты, позиции и маршруты — следующая фаза; все предлагаемые границы помечены PROPOSED.

## 1. Источник и ограничения
**Нативный запуск выполнен на предыдущем этапе:** Blender 5.3.0 (`02f0899d78e3`), 88 деревьев / 8 326 нод / 14 567 связей. Подробности и хэши — §9.
- Эталон: dev.3, commit `a905543f621d6bebc172074f455f963f6f7df28e`, Git blob `40af22641ded53b043a93439a24ebeab44bf220b`.
- SHA256 локального `dev3_reference.py`: `2748833e2340922272e61dde265fec1603b1b48003affadaab61ba4c5798b4dd` (проверен).
- Источники семантики: исходный `generate` L7639–7983, builders dev.3, [фактическая карта](https://github.com/OleksGubanov/Z-Bend/blob/DF3/docs/DEV3_UML.md), [целевая карта](https://github.com/OleksGubanov/Z-Bend/blob/DF3/docs/DF3_UML.md), [crosswalk](https://github.com/OleksGubanov/Z-Bend/blob/DF3/docs/DF3_CROSSWALK.json), [ZBR](https://github.com/OleksGubanov/Z-Bend/blob/DF3/docs/ZBEND_RULES.md).
- Не использовать W01.1–W01.3 в качестве нового источника формул или layout. Не устранять известные функциональные ограничения dev.3 скрытой заменой алгоритма.
- Данные из Blender и исходного кода — наблюдение. Новые названия блоков, состав будущих контрактов и размещение — проектные предложения, не подтвержденные A/B.

## 2. Слои данных (НЕ глубина вложения Node Groups)
| Слой | Входы | Что вычисляет | Данные дальше |
|---|---|---|---|
| L0 — Sources | Raw Geometry, 51 controls, viewport state | Чтение параметров, decode menu/pairs, маски спроса | Исходные параметры, Raw |
| L1 — Source Geometry | Raw, Selective, Realize, Axis, Mirror, Bounds | Выделение, ориентация, bounds | Selected, Bypass, Has Faces, Prepared, Actual/Design/Effective Bounds |
| L1 — Guide Model (параллельно) | Length, size mode, angle, profile, segments, margins | Размер изгиба, исходный GuidePair, затем Margins | Original Guide, After-Margins Guide, ordered stations, length, validity |
| L2 — Mapping | After Guide + Effective X interval + Has Faces + mapping/freeze controls | Один полный результат размещения/распределения | Original Mapping: Knots, Stations, Valid |
| L3 — Sections & Cut Planning | After Guide, Original Mapping, thickness/support controls | Секции, переходы, support stations, planar planes, canonical cut rows | Section Table, augmented Mapping, Finalized Rows, Flat Guide, flags |
| L4 — Mesh Processing | Prepared, canonical rows, knots/sections, planes, angle/depth | Per-original-island X cuts, deform, Planar cuts; triangulate | Sliced, Cutters, Bent, Planar candidate, Topology result, validity |
| L5 — Placement & Output | Completed geometry, Original Guide anchor, Raw, Bypass, preview request, flags | Restore, place, choose result/preview/bounds, recovery, warnings | Единственный Geometry Output и штатные предупреждения |

Глубина будущего дерева ≤4 включая ROOT. L0–L5 — логические стадии, могут состоять из соседних Components на одном уровне вложенности. Нельзя использовать слой как обязательный wrapper. Время оценки определяется спросом Geometry Nodes и guards, а не номерами слоев.

## 3. Карта крупных потоков dev.3
В корне уже есть несколько самостоятельных потоков. Стрелки показывают смысловую зависимость, не каждый сокет. Bxxx — исходные стабильные ID карты.

```mermaid
flowchart LR
 Raw["Raw Geometry"] --> S["B003 Selective"]
 S -->|Selected| P["B004 Prepare"]
 S -->|Bypass| J["Result / Preview join"]
 Raw -->|Exact recovery| O["Final output"]
 Raw --> BD["B085 Bounds Display"]
 P -->|Design bounds| BD
 C["Local controls"] --> Z["B001/B002 pairs; B005 Size"]
 Z --> G["B006 Original Guide"]
 G --> M["B017 Margins"]
 G --> A["B084 Anchor"]
 P -->|Effective X interval| MP["B019 Mapping"]
 S -->|Has Faces| MP
 M --> MP
 MP -->|Original Mapping| TH["B031 Thickness"]
 M --> TH
 TH --> SP["B035 Support candidate"]
 M --> SP
 P --> SP
 SP --> T["B060 Final triangulation"]
 TH --> T
 T --> R["B083 Restore selected"]
 R --> FP["B084 Final Position"]
 A --> FP
 FP --> J
 M --> PV["B086 isolated preview calls"]
 SP --> PV
 P --> PV
 A --> PV
 PV --> J
 J --> O
 BD --> O
 O --> OUT["Group Output"]
 MP -->|Original validity| W["B087 + ROOT warnings"]
 G --> W
 M --> W
 TH --> W
 SP --> W
 T --> W
 BD --> W
 PV --> W
```

### Отдельные классы потоков
- **Raw / Bypass:** не являются основным вычисляемым mesh. Raw служит точному recovery и Bounds; Bypass — неизменному комплементу выборки с учетом опции Realize.
- **Mesh artifacts:** Selected → Prepared → Sliced → Bent → Planar-complete/recovery → Topology-complete/recovery → restored/placed selected. Preview использует реальный артефакт нужной стадии.
- **Model artifacts:** Original Guide → After Guide → Original Mapping → augmented Mapping + Sections → finalized plan. Это не финальная геометрия здания; геометрические компоненты тут часто являются носителями таблиц/полей.
- **Parameters:** menu, distance, pair, bool, FACE field; локальные references рядом с потребителем. Не тащить общий провод для одного числа. Декодированное или вычисленное значение — уже отдельный producer, его нельзя подменять исходным Group Input.
- **Validity / demand:** независимые, именованные флаги; не сводить все к единому `Valid`. Original Mapping.Valid отличается от augmented sections validity; Flat/Slice preview имеют прямые guards, не требуют всей ветки результата.
- **Diagnostics:** флаги и тексты, порядок приоритета и demand; выход не обязательно геометрический сокет (Warning — штатный side effect).

## 4. Блоки вычисления: крупные мазки
Внутри блоков короткие последовательности — Pipeline; длинные независимые варианты — Branch. Математические формулы/точные сокеты берутся из исходных B-групп, а не выводятся заново. Каждый блок ниже задает вход, функцию, результат и потребителей.
### DF-01 · Control references
**Источник:** B000 L7702–7716, B001–B002.  
**Вход:** Public parameters (51), Geometry; Is Viewport для показа.  
**Вычисление:** Decode menu; independent distances vs linked distances (второй ноль наследует первый только для linked); 100% → 0 uniform weight. Preview/Bounds/Only Selective/tri/support controls задают demand.  
**Выход:** Локальные typed values, pair values, mode predicates.  
**Далее:** Все владельцы соответствующих вычислений; не отдельная длинная шина параметров.  
**Композиция / ограничения:** Pipeline внутри декодирования; независимые настройки — local references. Перенос декодирования ближе к потребителю допустим, но стабильные IDs, sentinel, единицы, ограничения, field contexts и ленивость обязательны.

### DF-02 · Selective
**Источник:** B003 / L702–750.  
**Вход:** Raw Geometry, Selective FACE field, Realize Instances.  
**Вычисление:** Optional Realize → separate components → identify surface/loose elements → selected surface + preserved complement → has_faces.  
**Выход:** Selected, Bypass, Has Faces.  
**Далее:** Prepared получает Selected; Bypass идет к Result/Preview join; Has Faces — в bounds validity, mapping, result guards.  
**Композиция / ограничения:** Pipeline → fork Selected/Bypass. Не изменять момент захвата incidence и порядок удаления; loose/nonmesh, false geometry, optional Realize сохранять. Перемещать только рамки/локальные входы.

### DF-03 · Prepare & Bounds
**Источник:** B004 / L771–800.  
**Вход:** Selected; Bend Axis, Mirror X/Y/Z; Auto/Custom Bounds Min/Max.  
**Вычисление:** Mirror → axis permutation → correct winding → actual bounds; independent order custom min/max → switch design bounds → zero-span pad effective bounds.  
**Выход:** Prepared, Actual Min/Max, Design Min/Max, Effective Min/Max.  
**Далее:** Prepared → cut pipeline, Prepared Preview, cutters overlay. Design → Bounds Display; Effective X → Mapping, reflection (B060).  
**Композиция / ограничения:** Geometry pipeline + Branch Actual vs Custom; three axis padding calculations in parallel if beneficial. Immutable distinction actual/design/effective, scope selected only. Предложение Bounds artifact: один согласованный набор полей, не путать consumers.

### DF-04 · Bend Size
**Источник:** B005 / L932–973.  
**Вход:** Linked Length, Setback, Radius, Straight Length before/after; mode; angle.  
**Вычисление:** Shared half-angle terms & shorter length → two side calculations, each has Setback/Radius/Straight alternatives → effective setback pair.  
**Выход:** Effective setback Before/After.  
**Далее:** Guide Original (DF-05).  
**Композиция / ограничения:** Branch across before/after and mode, Pipeline inside short formulas. Preserve caps, radius guard before divide, zero radius, ±π and operation order. Shared F.SizeSide/T helpers only after equivalence proof.

### DF-05 · Original Guide
**Источник:** B006–B016 / L858–879, 976–1801.  
**Вход:** Lengths, effective setbacks, angle, profile, segments.  
**Вычисление:** Regular branch: five-point seed, native bevel, profile/chord measurements, equal-chord solver (PCR/Repeat), regular curve. Exact-case branch: native exact profiles/collapse/corner. Switch by exact-supported semantics, not solver failure; ordered semantic station reduction + unfold.  
**Выход:** Original Bent/Flat/ordered curve, Length, Valid, semantic tags/station order.  
**Далее:** Margins; Original Bent → Anchor; original guide validity → diagnostics.  
**Композиция / ограничения:** Branch Regular vs Exact → merge before station pair; within regular, pipeline and atomic solver repeats. Original Guide must remain addressable after Margins; preserve station ordering and exact-case selection.

### DF-06 · Straight Margins
**Источник:** B017–B018 / L1911–2186.  
**Вход:** Original Bent, Flat, Valid, Length; independent margin distances; Snap Straights + Snap Rule.  
**Вычисление:** Resolve straight boundary requests, candidate pair ranking/snap, preserve semantic stations; apply after-margin geometry and length; verify.  
**Выход:** After-Margins Bent/Flat, Length, Valid.  
**Далее:** Mapping, Thickness, Support, Bent Preview, reflection. Does NOT replace Original Guide for Anchor.  
**Композиция / ограничения:** Pipeline with independent Start/End evaluation; snap/no-snap branch and coupled pair rank. May extract rank function without changing pair evaluation order or constraints.

### DF-07 · Length Mapping / Freeze
**Источник:** B019–B030 / L1840–1882, 2190–2864, 7325–7359.  
**Вход:** After Bent/Length/Valid, Has Faces, Effective X min/max; length mode/custom, alignment, offset, freeze pair, snap/rule, manual, width, bias.  
**Вычисление:** Automatic solution (also provides actual computed interval for Manual); unsnapped Manual allocation; Fit Guide joint Snap Freeze Manual; fixed exterior joint Snap. Select original complete candidate under original guards.  
**Выход:** Original Mapping = Knots, Stations, Valid; internal target interval/anchors/freeze allocation.  
**Далее:** Thickness, original mapping diagnostics; canonical paired field used downstream forward/inverse.  
**Композиция / ограничения:** Branch alternatives with real Auto→Manual dependency, not four falsely independent branches. Preserve exact lazy choice, ordered knots, joint snap rank, guards and no independent recomputation of inverse.

### DF-08 · Thickness Compensation
**Источник:** B031–B034 / L3804–4224.  
**Вход:** After Bent, Guide Valid, Original Mapping, main/start/end uniform weights, zone centers/transition widths/snap/rule.  
**Вычисление:** Main reference sections independently from zone-limit/center ranking; resolve boundaries, mandatory rows and compatibility; blend Start/Main/End; reject unsafe zone and keep complete Main.  
**Выход:** Section Table, augmented Mapping (same knots, enriched stations), Sections Valid; Limited, Zero Transition, Snap Failed, Rejected.  
**Далее:** Support/cut plan, deformation, reflection; own warning branch; original mapping still needed for diagnostics.  
**Композиция / ограничения:** Branch Main vs zone candidate; local Pipeline per boundary and blend, shared boundary checks. Preserve original stations/tags, transition centers, mandatory rows and fallback. Do not merge Original Mapping with augmented version.

### DF-09 · Supports
**Источник:** B035–B038 / L4397–4507, 4837–4850.  
**Вход:** After Guide, mapping knots/stations, sections & validity; Start/End, gap, placement.  
**Вычисление:** Resolve reference stations/gaps; follow-profile rows and planar support plane records according to placement.  
**Выход:** Support station records, support validity, effective gap/clamp internally, planar planes.  
**Далее:** Canonical Cut Plan uses requested follow-profile constraints; Original Island Pipeline uses planar planes after deformation; diagnostics use support status.  
**Композиция / ограничения:** Start/End local branches and Follow/Planar mode; common reference station producer. Preserve gap allocation, actual native placement and pre/post bend distinction.

### DF-10 · Canonical Cut Plan
**Источник:** B035, B039–B042 / L4294–4391, 4588–4702, 4902–4933.  
**Вход:** Augmented mapped stations/knots, Section Table, upstream valid, Optimize Cuts, Follow support rows.  
**Вычисление:** Base ordered cuts → union mandatory follow rows → finalize full-domain ordered rows/flat wire. Same canonical rows feed each island strict filter.  
**Выход:** Finalized Rows, Flat Guide, Flat Valid.  
**Далее:** Original Island Pipeline, Flat Preview directly, diagnostics.  
**Композиция / ограничения:** Pipeline base→union→finalize with local mandatory/optional branch. Do not recreate a whole-bound/island-specific alternative plan for preview; preserve row order, tags, validity.

### DF-11 · Original Island Transaction
**Источник:** B043–B059 / L2887–3795, 4227–4291, 4510–4585, 4705–4826.  
**Вход:** Prepared selected mesh, canonical rows, mapping knots, section table, upstream valid, planar planes/valid, angle/depth, collect cutters, cleanup.  
**Вычисление:** Capture original islands; for each, strict filter rows → legacy guarded repeat / local ascending peel → X cuts, birth/seam/cleanup witness → mapped X and deform → optional planar cuts and certified cleanup → accumulate complete artifacts. Complete Planar or complete pre-Planar bend only.  
**Выход:** Sliced, Cutters, Bent, Mesh, Slicing/Deform/Final validity; cut checks at wrapper.  
**Далее:** Triangulate; Sliced and Cutters Preview; recovery/diagnostics.  
**Композиция / ограничения:** Atomic original-island Repeat + dependent Pipeline; explicit X and Planar branches, no extraction of field across scopes; compare legacy/peel per original conditions. Reuse birth/classification/dissolve witness where equivalent, not global cleanup. Preserve per-island state, no weld.

### DF-12 · Reflection & Triangulation
**Источник:** B060–B082 / L4981–5057, 5160–7295, 7298–7322.  
**Вход:** Last complete bent/planar mesh; Guide, augmented Mapping, Effective X, Section Table, angle/depth, upstream validity, Enabled and Method.  
**Вычисление:** Actual reflection witness from the same mapped model; disabled/Beauty paths; Symmetric/Symmetric Alternate: actual n-gon certification (cycle/convex/simple, native Beauty/Clip/fan feasibility), quad symmetry cycles/diagonals, strip membership/graph/roots/parity/transfer, native triangle emitter.  
**Выход:** Mesh (triangulated when complete, otherwise last complete bend), Topology Valid.  
**Далее:** Restore Selected, diagnostics.  
**Композиция / ограничения:** Branch by mode; pipeline for topology-dependent operations; long independent witnesses parallel only when actual input mesh/fields identical. Preserve actual oriented triangles/diagonals and all Repeat scopes; no speculative reorder across topology change.

### DF-13 · Restore & Anchor
**Источник:** B083–B084 / L7362–7435, ROOT L7840–7862,7907–7913.  
**Вход:** Completed selected result; axis, invert; Original Guide and Length Before, Anchor mode, Anchor Offset.  
**Вычисление:** Restore selected coordinates and invert winding, remove only reserved selected attrs; calculate original guide anchor (Start/Middle/End/Corner) and local delta; translate selected result or Bent Preview.  
**Выход:** Restored/placed selected; anchor delta (proposed separate artifact).  
**Далее:** Result join; Bent Preview only. Bypass is joined after placement; not translated.  
**Композиция / ограничения:** Independent anchor producer can be separated from transform as data contract, subject to A/B and lazy demand. Pipeline for mesh restore. Avoid unnecessary joint computation for pre-deform previews; preserve original arc-distance anchor.

### DF-14 · Preview / Bounds / Output
**Источник:** B085–B087, B000 / L803–838, 7438–7495, 7564–7622, ROOT L7863–7938.  
**Вход:** Stage artifacts and corresponding validity, Raw/Bypass, Design Bounds, viewport, preview mode, Only Selective, point size, orientation, flags.  
**Вычисление:** Separate native demand: Result, Bent Guide, Flat Guide, Prepared Mesh, Sliced Mesh, Slicing Cutters. Guide marker native instance; restore correct coordinates for each; position Bent only; join Bypass except Only Selective; invalid → exact Raw. Viewport-only Show Bounds uses Raw + design wire, overrides normal route. Diagnostics choose earliest failed stage, optional Planar/tri recovery, large-angle and thickness warnings.  
**Выход:** One final Geometry, native warnings.  
**Далее:** Group Output.  
**Композиция / ограничения:** Branch at mode selection, dedicated Raw/Bypass routes and Bounds; diagnostics as separate control branch. Preserve isolated fixed-mode preview calls and direct guards: merging all geometry into one eager selector is not safe. Only Selective never overrides invalid Raw/Bounds recovery. Warning ordering/activation preserved.


## 5. Ключевые точки: what can move, what must not
| Точка | Фиксированная зависимость / контракт | Что можно менять в архитектуре |
|---|---|---|
| Fork F01 Raw→Selective/Bounds/Recovery | Raw до модификаций, recovery не получает частичный меш | Зарезервированная нижняя трасса; локальные контролы отдельно |
| Fork F02 Selective | FACE mask evaluated на исходном контексте; Bypass не участвует в bounds/bend | Selected как единственный main mesh; Bypass отдельная трасса |
| Switch S01 Realize | Опциональное преобразование до выборки | Локальный короткий Pipeline |
| Switch S02 Auto/Custom Bounds | Actual от Prepared; Custom ordering; effective pad после design | Branch по common design output; отдельный Bounds producer |
| Switch S03 Size | Setback/Radius/Straight exact guards, before/after | Свести к двум симметричным side computations; внутри branch по modes |
| Switch S04 Exact/Regular Guide | Выбор по exact support, не по ошибке regular | Разместить две ветви перед Station Pair |
| Fork F03 Original Guide | Anchor использует **до Margins**; mapping использует после | Два явно именованных артефакта, не длинный общий неопределенный Guide |
| Switch S05 Margins/Snap | Совместное ранжирование пары, station roles | Локальные side regions; общий rank/merge |
| Switch S06 Mapping | Auto→Manual реально передает промежуточные значения; четыре полных кандидата | Свести к ветвям возле единственного Mapping producer, общие готовые вычисления не повторять |
| Fork F04 Mapping | Original Mapping для warning; enriched for cuts/deform/tri | Явно именовать Original/Section Mapping; передавать Bundle без повторной распаковки |
| Switch S07 Thickness | Main fallback при unsafe zone; неизменный original guide/knots | Main и Zone разделить; Start/End локально |
| Switch S08 Supports | Follow rows до X-cut, Planar planes после deformation | Разделить planning и mesh transaction; сохранить общий reference station |
| Join J01 Finalized Rows | Один источник plan, строгий per-island filter | Отдельный Component, Flat Preview подключить к producer |
| Barrier R01 Original Islands | Original identity, Repeat state, native field domains, transaction | Соседние functions внутри Repeat; не flatten feedback или менять порядок операций |
| Switch S09 Complete Planar | Всё либо complete pre-Planar, не смесь частичных островов | Явный выбор после полного сбора |
| Switch S10 Triangulate | Disabled bypass / native method; complete-or-last-complete; actual topology | Разделить reflection/context, witnesses, emitter; scopes сохранять |
| Fork F05 Anchor | Оригинальный Guide; selected и Bent Preview, не Bypass | Выделить расчет delta и локальный transform при доказанном lazy behavior |
| Join J02 Result/Preview + Bypass | Restore/Place сначала; Only Selective влияет только на display | Одна смысловая зона вывода с отдельными lazy ветками |
| Switch S11 Invalid output | Возвращает Raw, не Bypass и не «частичный результат» | Явный выход recovery перед Bounds override |
| Switch S12 Preview | Ровно запрошенная стадия/guard; 5 fixed-mode calls — один definition | Независимые demand routes до последнего выбора; не общий eager bundle всех geometry |
| Switch S13 Show Bounds | Viewport only; Raw + Design Bounds; не меняет Render/Apply result | Самостоятельная ветка, приоритет над normal output |
| D01 Diagnostics | Earliest failed guide→margins→mapping→sections→stations→flat→slicing→bend; Planar/Tri optional; отдельные zone warnings | Отделить флаги от геометрии и разместить у выхода. Не менять Warning order/activation |

**Неподвижные зависимости** — любые настоящие producer→consumer, изменяющие семантику; field domain и geometry context; native capture/sample/store pairing; Repeat state; ordered occurrences Multi Input; selection/guard/fallback; точные формулы, epsilon, порядок операций и все публичные идентификаторы.  
**Подвижные элементы** — положение нод/Frame, порядок независимых вычислительных областей в пространстве, локальные Group Input references, границы pure functions при одинаковом контексте и проверенной семантике, прокладка прозрачных reroutes, внутренние typed port ordering с полным обновлением call sites, организация Python builders. Изменение топологии GN даже при одинаковом математическом выражении требует A/B и независимого oracle.

## 6. Эксперимент с крупными блоками ROOT (PROPOSED)
### Вариант A: линейный основной путь
Raw → Selective → Prepare → Mapping → Thickness → Supports → Cut Plan → Islands → Triangulate → Restore → Position → Output. Original Guide подключается сбоку к Mapping/Anchor. Быстро читается, но ошибочно внушает, что Prepared «протекает» через model-only расчеты, а Supports — обязательная следующая геометрическая стадия. Длинный transport данных; Preview ответвляется по всему дереву.

### Вариант B: две независимые модели + основной Mesh Pipeline (выбран как проект)
- Верхняя полоса: параметры Guide → Size → Original Guide → Margins → Mapping → Thickness → Supports → Cut Plan. После Mapping — отдельная ветвь на Original Mapping validity, после Thickness — общий Section Table для cut/deform/reflection.
- Центральная полоса: Raw→Selective→Prepare→[Islands: Cut→Deform→Planar]→Triangulate→Restore→Place. Модельные данные входят только там, где используются. Mapping и planning не принимают Prepared mesh ради транспорта.
- Нижняя: Raw/Bypass, сохраняются до единственного output region. Bounds использует Raw и Design Bounds, не вызывает cut chain.
- У правого края: Branch preview/result/bounds, local mode guards, Native warning region. Anchor из Original Guide — отдельная маленькая вычислительная ветвь, подает delta в Place / Bent Preview.
- Каждая ветка ориентирована на общий consumer; short Pipeline внутри. Не утверждаем точную геометрию размещения до определения всех signatures.

```mermaid
flowchart LR
 subgraph MODEL["Model / plan"]
 SZ["Size"] --> OG["Original Guide"] --> MG["Margins"] --> MP["Mapping"] --> SEC["Thickness / Sections"]
 SEC --> SUP["Supports"] --> PLAN["Cut Plan"]
 end
 subgraph MESH["Main Mesh Pipeline"]
 S["Selective"] --> P["Prepare"] --> IS["Original Islands: cut → deform → planar"] --> T["Triangulate"] --> R["Restore"] --> POS["Place"]
 end
 RAW["Raw"] --> S
 S -->|has faces| MP
 P -->|Effective X| MP
 MG --> SEC
 SEC --> PLAN
 PLAN -->|Rows| IS
 SEC -->|Mapping & Section table| IS
 SUP -->|Planar planes| IS
 SEC -->|Shared model| T
 MG --> T
 OG --> AN["Resolve Anchor"]
 AN --> POS
 POS --> OUT["Lazy Preview / Output"]
 AN -->|Bent only| OUT
 MG -->|Bent| OUT
 PLAN -->|Flat| OUT
 P -->|Prepared| OUT
 IS -->|Sliced / Cutters| OUT
 P -->|Design Bounds| BD["Bounds Display"]
 RAW --> BD
 BD --> OUT
 S -->|Bypass| OUT
 RAW -->|Raw recovery| OUT
 REQ["Display request"] --> OUT
 REQ -.-> IS
 REQ -.-> T
 MP -->|Original validity| W["Status / warnings"]
 SEC -->|Section flags| W
 IS -->|Cut checks| W
 T -->|Topology valid| W
 OUT --> W
 OUT --> O["Group Output"]
```

### Причины выбора B
1. Исходные независимые geometry/model пути не смешиваются; основные вычисляемые артефакты получают однозначных владельцев.
2. Mesh branch не транспортирует данные через расчеты, которые не используют его. ROOT можно читать по центральному потоку, а детали model читать сверху.
3. Ясные точки подключения для будущего редактирования: изменить Cut Plan не значит изменять Guide, изменить Anchor не значит менять Mapping.
4. Большие ветви отображают реальную зависимость, а не произвольную высоту нод. Узкие параллельные ветви сводятся у общего consumer.
5. Риск: слишком широкий общий выход или один Bundle всех previews может нарушить native lazy demand. Поэтому «один смысловой Output» не означает обязательно одну node group, принимающую все тяжелые ветви. Проверка обязательна.

### Предложенные границы компонентов (не финальные сигнатуры)
| Region | Декомпозиция в пределах ≤4 уровней |
|---|---|
| Sources/Selection | T.IndependentDistances, T.LinkedDistances; C.Selective, C.Prepare |
| Guide | C.Size; C.GuideInput, C.EqualChord, C.BuildGuide, C.Margins; solver functions и leaf profile tools |
| Mapping | C.Mapping; Auto/FixedAllocation/Rank functions; affine/paired/root/interval tools |
| Thickness/Plan | C.Thickness, C.Supports, C.CutPlan; SectionTable, SnapCenters, ResolveBoundary, EndRegion, SupportStations, PlanarRows, BasePlan, FollowUnion |
| Mesh | C.Islands с original Repeat; FilterPlan, XCut, XBirth, Classify/Cleanup/Seam, PlanarCut/PlanarBirth; leaf UVLinearity/DeformSections |
| Topology | C.Triangulate; native reflection, n-gon and quad/strip witnesses, emitter; leaf FanPose/ComparePoints |
| Output | C.RestoreSelected, C.ResolveAnchor, C.FinalPosition, C.BoundsDisplay, C.PreviewOutput, C.DisplayRequest; lazy selection/status functions |

Это семантическое разбиение из существующего DF3_UML с уточнением роли потока. Разделение на группы еще не принято; полный exact call DAG, sockets, all paths, field scope и native tests OPEN. В частности, не создавать дополнительных wrapper groups для описанных regions.

## 7. Повторное использование: данные отдельно от операций
| Что | Фактическое или предлагаемое | Ограничение |
|---|---|---|
| Independent/Linked distance decoders | Уже общие definitions B001/B002 | Разные sentinel; не объединять семантически |
| Guide/StationPair | Original и After — отдельные snapshots | После Margins нельзя подменять Original Anchor |
| Mapping / Section Table | Один результат у producer, общий доступ для plan/deform/tri | Original validity отдельно; forward/inverse из тех же knots |
| Profile / chord / PCR | Уже вызовы B010–B014 | Shared definition ≠ shared field evaluation; сохранить Repeat |
| Paired map / affine | B021/B024 уже shared operations | Не пересчитывать independent maps на новом mesh |
| Size Side | Предлагаемая общая before/after operation | Не изменять формулы и radius guards |
| Effective interval | Предлагаемая common zero-span padding operation по XYZ | Не менять true zero/epsilon и bounds semantics |
| Rank/Snap | B018/B028/B030 похожие области | Разные mode/context/guards; не объединять автоматически |
| Start/End zone checks | B031–B034, повторяемые boundary compatibility/sample/blend | Проверить направление, стороны, переходы и tags |
| X/Planar birth, cleanup | B049/B058 и B051–B054/B059; общий B052/B053 | Не смешивать разные topology fields, домены, snapshots |
| Native n-gon witnesses | B067/B069/B070 structural variants, B071 FanPose | Разные native methods и validity; общая Python factory допустима, GN reuse только доказанный |
| Anchor | B084 вызывается в Result и Bent Preview | Кандидат вычислять delta отдельно, но не заставлять ранние previews evaluate Original Guide |
| Preview | B086 один definition, пять fixed-mode call instances | Не схлопывать в eager selector ради числа нод |
| Group Input | Многократное локальное чтение одного interface socket | Не дублирование вычисления; Raw/Bypass/model buses не размножать |

## 8. Следующий результат именно подготовки данных
После авторской проверки этой карты: для каждого крупного блока закрепить native source IDs и все call sites, уточнить полный typed input/output contracts, собственные поля/guards/Repeat scopes; определить точные Pipeline/Branch регионы и границы Frame, then layout constraints и port-level routes. Целевая карта должна быть полна до materialization. Весь Z-Bend собирается из согласованных данных одним проходом, затем native A/B, GUI и G00–G10. 
**Сейчас НЕ выполняем:** новый роутер, новый аддон, перенос W01 layout, изменение формул, назначение версии, release, GitHub Actions. Плотные группы остаются предметом проектирования; на этом этапе нужен обозримый крупный поток, а не число пересечений.


## 9. Фактический нативный снимок (предыдущий этап, не повторен в текущем сеансе)

- Blender 5.3.0, build `02f0899d78e3`; собран **неизмененный** dev.3, новый независимый modifier.
- 88 reachable trees, 8 326 нод, 14 567 связей, 168 Group call instances, 912 interface sockets, 32 Repeat pairs, depth 9; 51 public ID. Совпадение с MAP-01.
- Все 14 567 связей имеют доступные записанные endpoints, `is_valid=True`; проверены ссылки на порты в выгрузке. Это structural inventory, не полный геометрический oracle.
- Тестовый короб вычислился: 44 vertices / 84 edges / 42 faces. Сохранён `DEV3_REFERENCE.blend`.
- `dev3_native.json`: SHA256 `29f6bce260f77958fc4bab014753852c0e06f089c5e8af8e8195619789cfdf3e`. Содержит все группы, ноды, native attributes, интерфейсы, порты, связи с Multi Input sort IDs, child calls и Repeat pairing. `capture_dev3.py`, `build_report.json`, `native.log` обеспечивают воспроизводимость. Снимок не заменяет G00–G10, новый DF3 не собран.

### 9.1. Иерархия всех исходных групп — полное покрытие B000–B087

Ниже данные непосредственно из свежей native выгрузки. Краткое указание «композиция» — только подсказка для последующего смыслового проектирования; наличие Switch не автоматически означает Branch layout. Точные связи и поля — в JSON, не дублируются тысячами строк в карте.

| Блок | Исходное дерево | Ноды / связи | Прямые дочерние вызовы (кратность) | Repeat | Композиция — кандидат |
|---|---|---:|---|---:|---|
| DF-01/14 | B000 ROOT | 124 / 298 | B001×4, B002×5, B003, B004, B005, B006, B017, B019, B031, B035, B060, B083, B084×2, B085, B086×5, B087 | 0 | Pipeline/Branch candidate |
| DF-01 | B001 Independent distances | 5 / 5 | — | 0 | Pipeline/parallel local candidate |
| DF-01 | B002 Linked distances | 7 / 9 | — | 0 | Pipeline/Branch candidate |
| DF-02 | B003 D02 Selective | 27 / 45 | — | 0 | Pipeline/Branch candidate |
| DF-03 | B004 D03 Prepare | 55 / 106 | — | 0 | Pipeline/Branch candidate |
| DF-04 | B005 D01 Effective Setbacks | 50 / 95 | — | 0 | Pipeline/Branch candidate |
| DF-05 | B006 D04 D05 Unified guide candidate | 17 / 50 | B007, B015, B016 | 0 | Pipeline/Branch candidate |
| DF-05 | B007 D04 General profile candidate | 82 / 141 | B008, B009, B010, B012 | 0 | Pipeline/Branch candidate |
| DF-05 | B008 D04 Five Point Seed | 30 / 46 | — | 0 | Pipeline/Branch candidate |
| DF-05 | B009 D04 Native Bent Guide Candidate | 195 / 306 | — | 0 | Pipeline/Branch candidate |
| DF-05 | B010 D04 Equal chord candidate | 83 / 153 | B011×5, B014 | 2 | Repeat + mixed |
| DF-05 | B011 Check chord spacing | 39 / 83 | B012, B013×2 | 0 | Pipeline/Branch candidate |
| DF-05 | B012 D04 Profile field | 83 / 133 | — | 0 | Pipeline/Branch candidate |
| DF-05 | B013 D04 Profile chord field | 74 / 117 | — | 0 | Pipeline/Branch candidate |
| DF-05 | B014 D04 PCR tridiagonal | 76 / 117 | — | 1 | Repeat + mixed |
| DF-05 | B015 D04 Exact profile cases | 173 / 291 | B008, B009 | 0 | Pipeline/Branch candidate |
| DF-05 | B016 D05 Ordered semantic guide pair | 66 / 103 | — | 0 | Pipeline/Branch candidate |
| DF-06 | B017 D06 Straight Margins candidate | 291 / 551 | B018 | 0 | Pipeline/Branch candidate |
| DF-06 | B018 D06 Before Margins pair rank | 149 / 263 | — | 1 | Repeat + mixed |
| DF-07 | B019 Map length | 22 / 85 | B020, B022, B027, B029 | 0 | Pipeline/Branch candidate |
| DF-07 | B020 D06 Automatic mapping candidate | 240 / 408 | B021×2 | 0 | Pipeline/Branch candidate |
| DF-07 | B021 D06 Piecewise affine field | 37 / 75 | — | 0 | Pipeline/Branch candidate |
| DF-07 | B022 D06 Unsnapped preserved Manual placement | 258 / 526 | B023×2, B025×7, B026×4 | 0 | Pipeline/Branch candidate |
| DF-07 | B023 D06 Fixed placement Manual allocation | 180 / 321 | B024×2 | 0 | Pipeline/Branch candidate |
| DF-07 | B024 D06 Paired knot field | 48 / 92 | — | 0 | Pipeline/Branch candidate |
| DF-07 | B025 Check interval | 27 / 50 | — | 0 | Pipeline/parallel local candidate |
| DF-07 | B026 Positive root | 59 / 85 | — | 0 | Pipeline/Branch candidate |
| DF-07 | B027 D06 Fit Guide joint Snap Freeze Manual candidate | 61 / 132 | B020, B028, B023 | 0 | Pipeline/Branch candidate |
| DF-07 | B028 D06 Fit Freeze pair rank | 154 / 274 | — | 1 | Repeat + mixed |
| DF-07 | B029 D06 Fixed placement joint Snap extended | 134 / 275 | B020, B030, B023 | 0 | Pipeline/Branch candidate |
| DF-07 | B030 D06 Fixed exterior Freeze pair rank | 155 / 277 | — | 1 | Repeat + mixed |
| DF-08 | B031 Thickness compensation sections | 666 / 1232 | B032×3, B033, B024×4 | 0 | Pipeline/Branch candidate |
| DF-08 | B032 D09 Reference section table | 127 / 209 | — | 0 | Pipeline/Branch candidate |
| DF-08 | B033 Thickness zone limits | 143 / 264 | B034 | 0 | Pipeline/Branch candidate |
| DF-08 | B034 Thickness snap centers | 90 / 152 | — | 1 | Repeat + mixed |
| DF-09/10/11 | B035 D06 D10 Support candidate | 9 / 46 | B036, B039, B043 | 0 | Pipeline/Branch candidate |
| DF-09 | B036 Support guides | 10 / 26 | B037, B038 | 0 | Pipeline/Branch candidate |
| DF-09 | B037 D10 Support reference stations | 77 / 121 | B024 | 0 | Pipeline/Branch candidate |
| DF-09 | B038 D10 Planar support plane records | 65 / 105 | — | 0 | Pipeline/Branch candidate |
| DF-10 | B039 D07 Full-domain finalized Flat Guide candidate | 38 / 64 | B040 | 0 | Pipeline/Branch candidate |
| DF-10 | B040 D07 Ordered Follow Profile plan | 4 / 15 | B041, B042 | 0 | Pipeline/parallel local candidate |
| DF-10 | B041 D07 Ordered source cut plan | 126 / 212 | — | 0 | Pipeline/Branch candidate |
| DF-10 | B042 D07 Follow Profile cut union | 45 / 62 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B043 D08 D10 Original island pipeline | 42 / 91 | B044, B045, B024, B055, B056 | 1 | Repeat + mixed |
| DF-11 | B044 D07 Filter finalized rows for original island | 11 / 17 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B045 D08 Local peel or pre.4 comparison | 7 / 20 | B046, B048 | 0 | Pipeline/Branch candidate |
| DF-11 | B046 D08 Single Island X Repeat guarded | 74 / 113 | B047 | 1 | Repeat + mixed |
| DF-11 | B047 D08 Single Island X Cut | 96 / 135 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B048 D08 Local ascending peel guarded | 88 / 142 | B047, B049, B050 | 1 | Repeat + mixed |
| DF-11 | B049 D08 Slice point and edge birth | 79 / 128 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B050 D08 Clean and certify both halves | 52 / 86 | B051×2, B054×2 | 0 | Pipeline/Branch candidate |
| DF-11 | B051 D08 Cleanup slice vertices | 55 / 74 | B052 | 1 | Repeat + mixed |
| DF-11 | B052 D08 D10 Dissolve one internal point | 212 / 352 | B053 | 0 | Pipeline/Branch candidate |
| DF-11 | B053 D08 D10 Cleanup UV linearity | 41 / 60 | — | 1 | Repeat + mixed |
| DF-11 | B054 D08 Current cut boundary agreement | 53 / 84 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B055 D09 Deform sliced mesh | 77 / 139 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B056 D10 Planar cuts one original island | 58 / 99 | B057×2, B058, B059 | 1 | Repeat + mixed |
| DF-11 | B057 D08 Single Island Planar Cut | 95 / 132 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B058 D10 Support point and edge birth | 79 / 131 | — | 0 | Pipeline/Branch candidate |
| DF-11 | B059 D10 Cleanup support vertices | 46 / 63 | B052 | 1 | Repeat + mixed |
| DF-12 | B060 Final triangulation | 14 / 37 | B061, B062 | 0 | Pipeline/Branch candidate |
| DF-12 | B061 D11 Actual mapped reflection witness | 92 / 169 | B024×5, B055×5 | 0 | Pipeline/Branch candidate |
| DF-12 | B062 D11 Requested native topology | 59 / 108 | B063, B072, B076, B077, B078, B079, B080, B081, B082 | 0 | Pipeline/Branch candidate |
| DF-12 | B063 D11 Certified actual n-gon topology | 47 / 71 | B064, B065, B066, B067, B068×3, B069, B070 | 0 | Pipeline/Branch candidate |
| DF-12 | B064 D11 General actual polygon cycle witness | 95 / 151 | — | 2 | Repeat + mixed |
| DF-12 | B065 D11 General strictly convex polygon witness | 54 / 84 | — | 1 | Repeat + mixed |
| DF-12 | B066 D11 General simple planar polygon witness | 133 / 219 | — | 1 | Repeat + mixed |
| DF-12 | B067 D11 Actual n-gon BEAUTY compatibility witness | 160 / 264 | — | 2 | Repeat + mixed |
| DF-12 | B068 D11 Native common polygon interval feasibility | 130 / 221 | — | 3 | Repeat + mixed |
| DF-12 | B069 D11 Actual n-gon CLIP compatibility witness | 160 / 264 | — | 2 | Repeat + mixed |
| DF-12 | B070 D11 Actual n-gon CLIP fan compatibility witness | 163 / 267 | B071 | 2 | Repeat + mixed |
| DF-12 | B071 D11 Isolated convex reciprocal fan pose | 77 / 131 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B072 D11 Quad symmetric plan witness | 221 / 418 | B073, B074, B075×21 | 0 | Pipeline/Branch candidate |
| DF-12 | B073 D11 Indexed quad cycle witness | 320 / 584 | — | 3 | Repeat + mixed |
| DF-12 | B074 D11 Planar quad diagonal witness | 101 / 166 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B075 Compare points | 22 / 40 | — | 0 | Pipeline/parallel local candidate |
| DF-12 | B076 D11 Regular source strip edge witness | 303 / 536 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B077 D11 Native longitudinal groups | 10 / 9 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B078 D11 Actual quotient graph witness | 86 / 121 | — | 1 | Repeat + mixed |
| DF-12 | B079 D11 Grouped actual graph roots | 12 / 15 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B080 D11 Alternate component parity witness | 63 / 100 | — | 1 | Repeat + mixed |
| DF-12 | B081 D11 Alternate reflected face plan witness | 141 / 217 | — | 0 | Pipeline/Branch candidate |
| DF-12 | B082 D11 Native triangulation emitter | 42 / 65 | — | 0 | Pipeline/Branch candidate |
| DF-13 | B083 D12 Restore and join | 23 / 38 | — | 0 | Pipeline/Branch candidate |
| DF-13 | B084 Origin Anchor | 62 / 99 | — | 0 | Pipeline/Branch candidate |
| DF-14 | B085 D13 Bounds setup | 59 / 92 | — | 0 | Pipeline/Branch candidate |
| DF-14 | B086 D13 Internal Preview selector | 63 / 111 | — | 0 | Pipeline/Branch candidate |
| DF-14 | B087 Result and messages | 48 / 84 | — | 0 | Pipeline/Branch candidate |


Полные нативные входы/выходы, фактические producers всех ROOT calls и список общих definitions вынесены в `Native Flow Index.md`; поштучные ноды и связи — в `dev3_native.json`. Это приложения к карте, не новый проект архитектуры.

## 10. ROOT — уточнение после авторской проверки
Автор принял смысловое разбиение верхнего уровня, но указал на лишние пересечения обзорной схемы. Это не визуальная приемка. На этом шаге не меняем z_bend.py и не строим ноды. Сверены фактические вызовы generate L7639–7983, B007/B015 (канонический topology), B019, B035, B083–B087. Контракты ниже — крупные смысловые единицы, не окончательные RNA-сокеты или маршруты. Предыдущая схема §6 остается историческим концептом; при противоречии применять уточнения §10–13.

### 10.1. Пространственная композиция без общего пучка параметров
Рекомендуемый план читается как отдельные полосы, не как одна диаграмма со всеми стрелками. Слева направо — порядок зависимостей, столбцы являются относительными якорями, а не координатами. Непосредственные потребители определяют порядок портов и положение producer. Уровни полос не являются уровнями вложения.

```text
MODEL   Size -> Guide Input -> Equal Chord -> Build Guide -> Margins -> Mapping -> Thickness -> Cut Plan
                                  Exact profile ----^                       Supports -----------^
MESH    Raw -> Selective -> Prepare -----------------------------------------> Islands -> Triangulate -> Restore -> Place
ANCHOR                         Original Guide ---------------------> Resolve Anchor -------------------------> delta
DISPLAY  Prepared / Bent / Flat / Sliced / Cutters : separate stage taps -> fixed-mode branches -> Switch
BYPASS  Raw recovery / untouched Bypass -----------------------------------------------> final selection
STATUS  Early flags from owning stages (no geometry transport) ------------------------> diagnostics
```
Это индекс полос, не физическое изображение линий: реальные межполосные пересечения пока OPEN. Не вести каждую связь диагональю через центральный Mesh; зарезервировать отдельные коридоры для рабочих артефактов, Preview и recovery. Состав портов сначала, ширина и точные позиции после. Supports должен сходиться у Cut Plan и Planar consumer, а не стоять как обязательная промежуточная стадия Mesh. Anchor использует Original Guide до Margins. Перенос anchor вычисления в выходную область сокращает delta route, но не разрешает повторно вычислять Original Guide или тянуть его через каждый компонент. 

### 10.2. Реальные уточнения контракта
- B007 и B015 оба вызывают canonical seed с l0=l1=2, s0=s1=1, angle=pi/2 и Bevel с profile=.5, segments=N. Это кандидат одного producer topology; регулярная ветка фильтрует supported, точная — defined. Не смешивать base и validity. Нативное переиспользование еще не доказано.
- B019 Manual использует Auto.valid/q/r/target_length/f0_out/f1_out/anchor. Fit Snap и Exterior Snap имеют собственные Auto вызовы; не объединять их как одинаковые evaluations. Сохранить все три исходных Switch и guard активного snap.
- B036 Supports получает After-Margins guide, guide_valid, knots/mapping_valid, start/end/gaps/placement. Section table не является его входом. B035 shared upstream validity (mapping_valid AND sections_valid) принадлежит Cut Plan / cut checks, не Supports.
- B035 дает Flat wire и flat_valid непосредственно из B039. Sliced и cutters, slice_valid из B043. Не упаковывать все тяжелые geometry и guards в общий Bundle, чтобы не нарушить isolated Preview.
- B035 Complete bend: при final_valid=false возвращает весь pre-Planar bend. bend_valid=deform_valid; planar_valid=final_valid; разные гарантии. CUT_CHECKS = sections:ok, stations:stations_valid, flat:full.valid, slicing:sliced.valid, bend:deform_valid, planar:final_valid.
- B083 selected_local после inverse axis/invert/winding/remove reserved attrs; Bypass отдельно. selected_ok = has_faces ? bend_valid : false; result_valid = has_faces ? bend_valid : true. Сохранить различие.
- B084 delta = offset - oriented original anchor. Result placement только для selected_ok; Bent Preview — самостоятельный call; другие previews не используют delta. Preview до деформации не инвертирует X.
- B087 warning stages guide→margins→mapping→sections→stations→flat→slicing→bend; Planar/Tri separate after valid bend, then angle and zone warnings in original creation order. Show Bounds viewport override independent of normal output. No new warning policy.

### 10.3. Предварительные контракты всех компонентов верхнего уровня
Ниже 21 definition-level records (19 Components + 2 shared pair Tools). Портовые имена целевые семантические, не присвоенные Blender IDs. T.* dependency labels denote specific pair call instances. Raw Geometry enters C.Selective/C.BoundsDisplay/C.PreviewOutput directly; Is Viewport only C.DisplayRequest. Все дополнительные локальные references public controls перечислены. Проверено покрытие 51/51 control keys; 56 направленных пар producer/consumer, 110 ссылок на артефакты/пары (не количество физических GN links), DAG без циклов. Данные также в DF3_CROSSWALK.json / root_flow_review. 

#### C.DisplayRequest — Control / near output
- Source: B000.
- Computed inputs: —; Is Viewport.
- Local controls: preview, show_bounds.
- Outputs: `preview_mode:INT`, `setup_active:BOOL`, `is_result:BOOL`, `is_bent:BOOL`, `collect_cutters:BOOL`, `zone_requested:BOOL`.
- Composition: Preview decode + viewport predicate; compact Pipeline and local Switch. No geometry. Keep lazy predicates, not blanket evaluate requests.
- Placement: Local mode predicates at output; collect flag at Islands. Do not duplicate computed predicates.

#### T.IndependentDistances — Local parameter
- Source: B001.
- Computed inputs: —.
- Local controls: freeze, margins, thickness_zones, thickness_transition.
- Outputs: `first:DIST`, `second:DIST`.
- Composition: Four local instances; clamp each separately. Pipeline; no second-zero inheritance.
- Placement: At respective consumer, no parameter bus.

#### T.LinkedDistances — Local parameter
- Source: B002.
- Computed inputs: —.
- Local controls: length, setback, radius, straight_length, support_gap.
- Outputs: `first:DIST`, `second:DIST`.
- Composition: Five local instances; preserve second-zero inheritance. Pipeline + small Switch.
- Placement: Length pair shared when used by Size, Guide, Anchor; other calls at respective consumer.

#### C.Selective — Mesh M1
- Source: B003.
- Computed inputs: —; Raw Geometry.
- Local controls: selective, realize.
- Outputs: `selected:GEO`, `bypass:GEO`, `has_faces:BOOL`.
- Composition: Raw + optional Realize → surface/loose classification → selected and complement. Pipeline + Branch; exact all-false.
- Placement: Selected adjacent to Prepare; bypass exits below, has_faces separate control. Raw is sole input geometry producer.

#### C.Prepare — Mesh M2
- Source: B004.
- Computed inputs: C.Selective.selected.
- Local controls: axis, mirror_x, mirror_y, mirror_z, bounds_mode, bounds_min, bounds_max.
- Outputs: `prepared:GEO`, `actual_min:VECTOR`, `actual_max:VECTOR`, `design_min:VECTOR`, `design_max:VECTOR`, `eff_min:VECTOR`, `eff_max:VECTOR`.
- Composition: Mirror, working axis, winding, then actual/custom bounds and effective zero span. Geometry Pipeline + Actual/Custom Branch. Bounds Bundle candidate only; separate prepared.
- Placement: Prepared points to Islands; effective X pair to Mapping and Triangulate, design pair to Bounds. Actual fields remain distinct even if no ROOT consumer.

#### C.Size — Model G1
- Source: B005.
- Computed inputs: T.LinkedDistances.length/setback/radius/straight_length.
- Local controls: angle, size_mode.
- Outputs: `s0:DIST`, `s1:DIST`.
- Composition: Shared half-angle and shorter length; parallel Before/After; Setback/Radius/Straight branches converge at original mode Switch. Preserve radius guard before divide.
- Placement: Near GuideInput; s0/s1 ordered Before/After. SizeSide extraction PROPOSED, not W01 source.

#### C.GuideInput — Model G2a
- Source: B007, B008, B009, B015.
- Computed inputs: C.Size.s0/s1; T.LinkedDistances.length.
- Local controls: angle, profile, segments.
- Outputs: `canonical_curve:GEO`, `canonical_valid:BOOL`, `regular_base:GEO`, `regular_table:GEO`, `regular_supported:BOOL`, `scale:FLOAT`, `normalized_before:FLOAT`, `normalized_after:FLOAT`, `magnitude:FLOAT`.
- Composition: Canonical native seed/Bevel; regular domain and normalized solver inputs. Independent short normalization and topology paths. B007 and B015 use same literal canonical arguments and N; one producer candidate only after field/lazy proof.
- Placement: Canonical curve for exact path; regular Base/Table for numerical path. Never feed regular-only geometry into exact branch.

#### C.EqualChord — Model G2b
- Source: B010, B011, B012, B013, B014.
- Computed inputs: C.GuideInput.regular_table/normalized_before/normalized_after/magnitude.
- Local controls: angle, segments.
- Outputs: `solved_table:GEO`, `solver_valid:BOOL`, `spread:FLOAT`.
- Composition: Numerical solve only; native Repeat and PCR; no exact-case fallback. Pipeline through ordered table and iterative state.
- Placement: Adjacent to GuideInput and BuildGuide; preserve Repeat boundary and output certificate.

#### C.BuildGuide — Model G2c
- Source: B006, B007, B015, B016.
- Computed inputs: C.GuideInput.canonical_curve/canonical_valid/regular_base/regular_supported/scale/normalized_before/normalized_after/magnitude; C.EqualChord.solved_table/solver_valid/spread; C.Size.s0/s1; T.LinkedDistances.length.
- Local controls: angle, profile, segments.
- Outputs: `bent:GEO`, `flat:GEO`, `curve:GEO`, `length:DIST`, `valid:BOOL`.
- Composition: Regular finish vs exact case → native exact-scope Switch → ordered StationPair. Branch with short Pipelines. Candidate scope selection, not solver-failure fallback.
- Placement: Original bent forks to Margins and ResolveAnchor. Keep pre-Margins artifact intact.

#### C.Margins — Model G3
- Source: B017, B018.
- Computed inputs: C.BuildGuide.bent/flat/length/valid; T.IndependentDistances.margins.
- Local controls: snap_margins, snap_rule.
- Outputs: `bent:GEO`, `flat:GEO`, `length:DIST`, `valid:BOOL`, `supported:BOOL`, `m0_out:DIST`, `m1_out:DIST`, `snap_found:BOOL`, `violations:INT`, `sym_grid:BOOL`.
- Composition: Start/End boundary branches, coupled rank, rebuild and validity Pipeline. Keep joint pair rank and semantic stations.
- Placement: After-Margins Bent feeds Mapping, Thickness, Supports, Triangulate, Bent preview. Direct validity tap. Flat/diagnostic outputs retained for contract audit; no artificial ROOT consumers.

#### C.Mapping — Model G4
- Source: B019, B020, B022, B023, B027, B029.
- Computed inputs: C.Margins.bent/length/valid; C.Selective.has_faces; C.Prepare.eff_min/eff_max; T.IndependentDistances.freeze.
- Local controls: length_mode, custom_length, alignment, placement, manual, width, bias, snap_freeze, snap_rule.
- Outputs: `mapping:BUNDLE`.
- Composition: Auto → Manual dependency (valid,q,r,target_length,f0/f1,anchor); Fit Snap and Exterior Snap separate; switches manual vs auto, fit vs fixed, active snap. Preserve actual distinct Auto calls in snapped contexts.
- Placement: Place at convergence of after-guide, effective source X and has_faces. Original Mapping remains available for warnings; no common bundle of unrelated heavy outputs.

#### C.Thickness — Model G5
- Source: B031, B032, B033, B034.
- Computed inputs: C.Margins.bent/valid; C.Mapping.mapping; T.IndependentDistances.thickness_zones/thickness_transition.
- Local controls: thickness_compensation, thickness_start, thickness_end, thickness_snap, snap_rule.
- Outputs: `section_mapping:BUNDLE`, `section_table:GEO`, `sections_valid:BOOL`, `limited:BOOL`, `zero:BOOL`, `snap_failed:BOOL`, `rejected:BOOL`.
- Composition: Main reference table and zone limits; boundary candidates, compatibility and Start/End blend; guarded Main fallback. Branch + Pipeline. Preserve knots, augment stations only as source does.
- Placement: Section model trunk to Cut Plan, Islands, Triangulate; enriched mapping to Supports, Cut Plan and paired-field consumers. Original Mapping remains separate.

#### C.Supports — Model G6 side branch
- Source: B035, B036, B037, B038.
- Computed inputs: C.Margins.bent/valid; C.Thickness.section_mapping; T.LinkedDistances.support_gap.
- Local controls: support_start, support_end, support_placement.
- Outputs: `rows:GEO`, `planes:GEO`, `valid:BOOL`, `stations_valid:BOOL`, `planes_valid:BOOL`.
- Composition: Common positive-gap support stations → Follow Profile rows / Planar records. B036 inputs guide and mapping knots/valid, not section table. No new sections dependency.
- Placement: Adjacent to Cut Plan and Islands; rows/placement validity to plan, planes/plane validity to post-bend transaction, stations_valid to diagnostics.

#### C.CutPlan — Model G7
- Source: B035, B039, B040, B041, B042.
- Computed inputs: C.Thickness.section_mapping/section_table/sections_valid; C.Supports.rows/valid.
- Local controls: optimize.
- Outputs: `rows:GEO`, `flat:GEO`, `flat_valid:BOOL`, `sections_ok:BOOL`.
- Composition: Compute original B035 shared upstream ok = Mapping.Valid AND Sections.Valid. Ordered base → Follow union → canonical full-domain rows and actual wire. Pipeline with optional Follow Branch.
- Placement: Above Islands input; direct Flat Preview tap from producer. sections_ok to CUT_CHECKS; do not route Flat through Islands.

#### C.Islands — Mesh M3
- Source: B035, B043, B044, B045, B046, B047, B048, B049, B050, B051, B052, B053, B054, B055, B056, B057, B058, B059.
- Computed inputs: C.Prepare.prepared; C.CutPlan.rows/flat_valid; C.Thickness.section_mapping/section_table; C.Supports.planes/planes_valid; C.DisplayRequest.collect_cutters.
- Local controls: cleanup_cuts, angle, curve_depth.
- Outputs: `sliced:GEO`, `cutters:GEO`, `slice_valid:BOOL`, `bent:GEO`, `planar_mesh:GEO`, `planar_valid:BOOL`, `bend_valid:BOOL`, `complete_mesh:GEO`.
- Composition: Original Island Repeat → strict rows → legacy/peel choice → X cut/cleanup → mapping/deform → optional Planar → accumulate; B035 complete-or-pre-Planar switch. No partial island publication.
- Placement: Prepared main trunk enters left; rows and model from above, planes near actual post-deform consumer. Separate early sliced/cutters outputs and guards; no premature packaging.

#### C.Triangulate — Mesh M4
- Source: B060, B061, B062, B063, B064, B065, B066, B067, B068, B069, B070, B071, B072, B073, B074, B075, B076, B077, B078, B079, B080, B081, B082.
- Computed inputs: C.Islands.complete_mesh/bend_valid; C.Thickness.section_mapping/section_table/sections_valid; C.Margins.bent; C.Prepare.eff_min/eff_max.
- Local controls: triangulate, tri_method, angle, curve_depth.
- Outputs: `mesh:GEO`, `complete:BOOL`.
- Composition: Disabled/Beauty/Symmetric/Alternate; actual reflection witness and topology-dependent checks; preserve last complete mesh. Branch, then native emit.
- Placement: Immediately after Islands. Read same section model and effective X, not a separately recalculated reflection model.

#### C.RestoreSelected — Mesh M5
- Source: B000, B083.
- Computed inputs: C.Triangulate.mesh; C.Selective.has_faces; C.Islands.bend_valid.
- Local controls: axis, invert.
- Outputs: `selected_local:GEO`, `selected_ok:BOOL`.
- Composition: selected_ok = original lazy has_faces ? bend_valid : false; empty invalid selected; canonical J/T inverse, winding, reserved attributes only on selected.
- Placement: Pipeline. Bypass never enters Restore. Do not remove user attrs or alter exact all-false.

#### C.ResolveAnchor — Anchor side branch
- Source: B084.
- Computed inputs: C.BuildGuide.bent; T.LinkedDistances.length.
- Local controls: origin_anchor, anchor_offset, axis, invert.
- Outputs: `delta:VECTOR`.
- Composition: Start/Middle/End/Corner independent choices → J/T inverse → delta. Preserve arc-length middle calculation and lazy other paths.
- Placement: Branch above Place; receives ORIGINAL pre-Margins Bent. Reuse delta only on demanded Result/Bent.

#### C.FinalPosition — Mesh M6
- Source: B084.
- Computed inputs: C.RestoreSelected.selected_local/selected_ok; C.ResolveAnchor.delta.
- Local controls: —.
- Outputs: `placed_selected:GEO`.
- Composition: One translate and active Switch; definition reusable for Bent Preview with active=true, no transform Bypass.
- Placement: Adjacent to Restore and output region. Additional call for Bent preview must be gated by preview selection.

#### C.BoundsDisplay — Output independent branch
- Source: B085.
- Computed inputs: C.Prepare.design_min/design_max; C.Selective.has_faces; Raw Geometry.
- Local controls: axis, mirror_x, mirror_y, mirror_z, bounds_mode.
- Outputs: `setup:GEO`, `valid:BOOL`.
- Composition: Raw input + design bounds; defined = custom OR has_faces. Undo orientation/mirror for wire display. Show Bounds only via request.
- Placement: Near output on independent Raw/Bounds lane. No Mapping/Cut dependency.

#### C.PreviewOutput — Output region
- Source: B000, B083, B084, B086, B087.
- Computed inputs: C.DisplayRequest.preview_mode/setup_active/is_result/is_bent/zone_requested; C.Selective.bypass/has_faces; C.Prepare.prepared; C.BuildGuide.valid; C.Margins.bent/valid; C.Mapping.mapping; C.Thickness.limited/zero/snap_failed/rejected; C.Supports.stations_valid; C.CutPlan.flat/flat_valid/sections_ok; C.Islands.sliced/cutters/slice_valid/bend_valid/planar_valid; C.Triangulate.complete; C.RestoreSelected.selected_ok; C.ResolveAnchor.delta; C.FinalPosition.placed_selected; C.BoundsDisplay.setup/valid; Raw Geometry.
- Local controls: preview, only_selective, point_size, axis, invert, angle, triangulate.
- Outputs: `result:GEO`, `failed:BOOL`, `reason:STRING`, `planar_failed:BOOL`, `tri_failed:BOOL`, `large_angle:BOOL`, `zone_warning_flags:BOOL×4`.
- Composition: Semantic region, NOT commitment to one eager wrapper. Preserve five fixed B086 mode instances and native geometry/validity Switches, Result/Preview separate join and Only Selective, exact Raw recovery then viewport override. Cut checks only for requested Result; direct early preview validity. Warning order/text unchanged.
- Placement: Fan-in aligned at right by actual switch input order; Raw and Bypass separate lower paths. Geometry stage tap rail and diagnostics kept apart. Final physical grouping and lazy test OPEN.

### 10.4. Порядок выходных ветвей (сохранить actual lazy evaluation)
| Ветка | Artifact | Validity | Restore/Place | Обязательный предел спроса |
|---|---|---|---|---|
| Result | Last complete Tri -> Restore -> Place | result_valid (all-False true) | only selected, then join bypass | Полная геометрическая цепь, optional stages по guards |
| Bent Guide | Margins.bent | Margins.valid | inverse axis + bent invert, marker, original anchor, then bypass | Не запускать Mapping/Cuts/Topology |
| Flat Guide | CutPlan.flat | CutPlan.flat_valid | inverse axis, marker, no anchor, then bypass | Plan yes; Islands no |
| Prepared Mesh | Prepare.prepared | Selective.has_faces | inverse axis, no anchor, then bypass | Source selection/preparation only |
| Sliced Mesh | Islands.sliced | Islands.slice_valid | inverse axis, no anchor, then bypass | X cuts yes; post-bend/topology no |
| Slicing Cutters | Prepare.prepared + Islands.cutters | has_faces AND slice_valid | inverse axis, no anchor, then bypass | Collect actual cutters only for this mode |
| Bounds | Raw + design wire | Bounds.valid | Already in original space | Viewport only; no cut/deform |

B086 has one definition with five fixed-mode calls. Keep separate geometry and validity selection; collapsing those inputs into one dynamic node group is NOT accepted without native demand measurements. Baseline-safe alternative: local output Frame in ROOT with native switches and fixed-mode calls, lightweight final status/selection. Exact grouping of C.PreviewOutput/F.SelectDisplay/F.OutputStatus stays OPEN; do not add a wrapper merely for one visible box.

### 10.5. Что передвигать, что не передвигать
| Safe candidate for composition | Hard constraint |
|---|---|
| Place consumers close to their actual producers; local Group Input references; short branches on right | Same public interface IDs, domain, exact computed producer and per-call context |
| Reposition independent mathematical blocks and Frames; move common topology to a separate owner if proven | Native Repeat pairing and state, capture/sample/store domains, guards and original operation order |
| Bundle only stable coherent data at first producer; preserve existing MAP_ITEMS | No raw/bypass/all previews in one bundle; original/enriched mapping not interchangeable |
| Align branch terminals with switch input order, use shared computed trunks | Preserve ordered Multi Input occurrences and conditional evaluation, no duplicate compute for wiring |
| Split B035 at existing typed stage boundaries | Keep transaction recovery, exact early guards and all six CUT_CHECKS fields |

## 11. Очередь декомпозиции внутренних блоков
All 83 target definitions from DF3_UML retained as proposals. Follow consumer-backward inside each dependency region, with actual Bxxx ports and calls. Do not start code or claim full layout until each record has exact per-node data map, typed endpoints, frame boundaries, socket ordering, positions/routing, scope/guard evidence. Open: source-to-target per-occurrence correspondence, actual layout, target call graph refinement (especially Guide and Preview), candidate shared operations, native lazy demand and A/B. Current container unavailable (ClientError); no new Blender run; source/record checks in this step are static. Reference and working z_bend.py unchanged. No Actions/version/release.


## 12. Internal flow review 01 — Source Geometry & Bend Size
**PROPOSED / для согласования автора.** Исходные B001–B005 (144 нод, 260 связей в предыдущей native inventory). Сверены точные builders reference/dev3: L702–800, 841–855, 932–973 и actual ROOT consumers. Без изменений z_bend.py. Это схемы смысловых областей и typed interface proposals, не финальные coordinates, sockets IDs или native tests. Существующие 83 target IDs сохраняются до решения автора; новые F.SizeSide и T.EffectiveInterval — кандидаты.

### 12.1. Interface registry — proposed additions
#### DistancePair
LOGICAL_TWO_DIST_SOCKETS. Both nonnegative. Only LinkedDistances replaces clamped second == 0 with first. Different decoder semantics, same value shape; no native Bundle by default.

| Key | Type | Unit / meaning |
|---|---|---|
| first | DIST | BU; First / Start / Before |
| second | DIST | BU; Second / End / After |

Producer: T.IndependentDistances, T.LinkedDistances. 

#### SourceBounds
NATIVE_BUNDLE_CANDIDATE. Actual extrema remain in local Frame; B004 actual_min/max have no ROOT consumers. Do not add HasFaces to bounds or conflate Design/Effective. Native demand and field semantics OPEN.

| Key | Type | Unit / meaning |
|---|---|---|
| design_min | VECTOR | BU; working space; Ordered design lower (Auto or Custom) |
| design_max | VECTOR | BU; working space; Ordered design upper |
| effective_min | VECTOR | BU; working space; Design lower, exact zero span padded only |
| effective_max | VECTOR | BU; working space; Design upper, exact zero span padded only |

Producer: C.Prepare. Consumers: C.Mapping (effective_min.X, effective_max.X); C.Triangulate (effective_min.X, effective_max.X); C.BoundsDisplay (design_min, design_max).

#### BendDimensions
NATIVE_BUNDLE_CANDIDATE. One complete dimensional result. Length pair also remains accessible at original decoder for Anchor; do not route Anchor through Size merely to get length_before. No menu or angle added just for transport.

| Key | Type | Unit / meaning |
|---|---|---|
| length_before | DIST | BU; Decoded original incoming length |
| length_after | DIST | BU; Decoded original outgoing length |
| setback_before | DIST | BU; Effective incoming setback |
| setback_after | DIST | BU; Effective outgoing setback |

Producer: C.Size. Consumers: C.GuideInput (length_before, length_after, setback_before, setback_after); C.BuildGuide (length_before, length_after, setback_before, setback_after).

#### BendSizeContext
LOCAL_NATIVE_BUNDLE_CANDIDATE. Context from same request and two sides; no geometry or field transport. Both instances receive identical context. Compare exact float equality and preserve native evaluation. If pack overhead or eager evaluation is harmful, use original separate scalar sockets.

| Key | Type | Unit / meaning |
|---|---|---|
| shorter_length | DIST | BU; min(l0,l1) |
| same_setback | BOOL | Equality of decoded setback requests |
| same_radius | BOOL | Equality of decoded radii |
| same_straight | BOOL | Equality of converted l0-h0 and l1-h1, not raw h0/h1 |
| half_sine | FLOAT | sin(abs(angle)*0.5) |
| half_cosine | FLOAT | Canonical nonnegative cosine; exact halfturn zero |
| safe_denominator | FLOAT | Half cosine if positive, otherwise one |
| use_radius | BOOL | mode == 1 |
| use_straight | BOOL | mode == 2 |

Producer: C.Size / shared context Frame. Consumers: F.SizeSide@Before (all); F.SizeSide@After (all).

DIST/ANGLE/VECTOR здесь семантические типы. Физические native Bundle items используют поддерживаемые Blender FLOAT/VECTOR/BOOLEAN и документированные units; реальная subtype/field/demand совместимость OPEN. Actual min/max не экспортируются из proposed SourceBounds (нет ROOT consumers), сохраняются в локальном расчете. GuideDimensions не вводить отдельным синонимом BendDimensions. MAP_ITEMS и CUT_CHECKS не меняются.

### 12.2. Схемы независимых областей
Стрелки означают logical dependencies; local references и ports записаны в сигнатурах. Рамки в рисунках — semantic regions, не автоматически Node Groups.

```mermaid
flowchart LR
 I[Distance pair] --> X[Separate XY]
 X --> A[Max First 0] --> O[First]
 X --> B[Max Second 0] --> P[Second]
```
IndependentDistances. LinkedDistances дополняет ветвь Second точным сравнением с 0 и Switch, true = First, false = clamped Second. Четыре independent / пять linked call instances. DistancePair logical, два обычных distance outputs.

```mermaid
flowchart LR
 R[Raw] --> RE[Optional Realize] --> SC[Separate Components]
 SC --> SF[Surface: loose edge then point removal] --> S[Select FACE]
 S --> OUT[Selected]
 S --> H[Has Faces]
 SC --> CAP[Capture source incidence]
 CAP --> DEL[Remove selected faces only]
 DEL --> CE[Clean former face edges]
 CE --> CP[Clean former points]
 CP --> J[Join complement]
 SC -->|Other components| J
 J --> SW[HasFaces Switch]
 RE -->|Exact all false| SW
 H --> SW
 SW --> BY[Bypass]
```
Selective: selected, bypass, has_faces separate. Never capture incidence on already filtered surface. Nonmesh bypass order and optional Realize preserved.

```mermaid
flowchart LR
 S[Selected] --> M[Mirror] --> A[Axis T] --> F[Set Position / Winding] --> P[Prepared]
 P --> ACT[Actual Bounds]
 CU[Local Custom Min/Max] --> OR[Order each axis]
 ACT --> D[Design Switches]
 OR --> D
 D --> E[Effective intervals XYZ]
 D --> B[SourceBounds]
 E --> B
```
Prepare: main geometry Pipeline + bounds fork, Actual/Custom branches, zero-span correction. Actual/Design/Effective distinct. No additional group for Actual Bounding Box; candidate T.EffectiveInterval reused for X/Y/Z; forward axis signed permutation stays as Frame.

```mermaid
flowchart LR
 A[Angle Terms] --> C[BendSizeContext]
 SY[Symmetry / Converted Straights] --> C
 MO[Mode Predicates] --> C
 C --> F0[Size Side Before]
 C --> F1[Size Side After]
 F0 --> DIM[BendDimensions]
 F1 --> DIM
 L[Decoded lengths] --> DIM
```
Size: independent shared context regions, side-specific local inputs omitted from drawing but explicit in signatures below. Before above After; same definition, separate values. Pack dimensions only at first effective-size producer.

```mermaid
flowchart LR
 A[Setback cap / clamp] --> R[Radius Switch]
 B[Radius cap / precompare / quotient / zero] --> R
 R --> S[Straight Switch]
 C[Straight cap / nonnegative / clamp] --> S
 S --> O[Effective setback]
```
SizeSide: longest Radius branch begins further left, shorter Setback/Straight branches align at actual consumer sockets; exact nested Switch order preserved. Read local parameters near operations. No new algorithm.

### 12.3. Typed group contracts / semantic frames
#### T.IndependentDistances (existing Tool)
Source: B001; L841–855.
- Input order: `pair:PAIR`.
- Output order: `first:DIST`, `second:DIST`.
- Flow: Separate XY → Parallel max(X,0), max(Y,0) → Group Output.
- Composition: Two short Pipeline branches; local, no additional groups.
- Immutable: No inheritance for clamped second zero.
- Calls: B000.K01,K03,K08,K09; freeze, margins, thickness_zones, thickness_transition.

#### T.LinkedDistances (existing Tool)
Source: B002; L841–855.
- Input order: `pair:PAIR`.
- Output order: `first:DIST`, `second:DIST`.
- Flow: Separate XY → Parallel max(X,0), max(Y,0) → Exact zero comparison on clamped second → Switch second = first if zero, else second → Group Output.
- Composition: Pipeline + local Switch. First is also output and Switch true input.
- Immutable: Inheritance after clamping; never treat this as independent distance decoder.
- Calls: B000.K02,K04,K05,K06,K07; length, radius, setback, straight_length, support_gap.

#### C.Selective (existing Component)
Source: B003; L702–750.
- Input order: `geometry:GEO`, `selection:BOOL FACE field`, `realize:BOOL`.
- Output order: `selected:GEO`, `bypass:GEO`, `has_faces:BOOL`.
- Flow: Optional Realize Switch -> Separate Components → Mesh fork: selected surface remove loose EDGE then loose POINT -> Separate FACE -> Selected → Selected -> face count >0 -> HasFaces → Original Mesh fork: capture EDGE face count then POINT vertex degree -> Delete selected FACE ONLY_FACE -> delete formerly attached edges now face-free -> delete formerly attached points now edge-free → Join cleaned FALSE mesh and enabled non-mesh components in original order → HasFaces Switch: false = source after optional Realize, true = joined complement -> Bypass.
- Composition: Pipeline inside each branch; geometry fork before destructive operations. Selected and Bypass separate native sockets; HasFaces guard separate.
- Immutable: Capture before any destructive operation; preserve FACE mask context, anonymous attributes, native delete modes and Join order. All-false returns source after optional Realize, not reconstructed geometry; ROOT Raw recovery remains distinct.
- Calls: B000.K10; C.Prepare.selected; C.PreviewOutput.bypass; has_faces to Mapping and output/diagnostics.

#### C.Prepare (existing Component)
Source: B004; L753–800.
- Input order: `selected:GEO`, `axis:INT`, `mirror_x:BOOL`, `mirror_y:BOOL`, `mirror_z:BOOL`, `custom:BOOL`, `custom_min:VECTOR`, `custom_max:VECTOR`.
- Output order: `prepared:GEO`, `bounds:BUNDLE(SourceBounds)`.
- Flow: Mirror factor switches + XOR parity; transform Position by factors → Axis permutation T (X=(z,y,-x); Y=(x,z,-y); Z=identity) -> Set Position -> Flip Faces if odd mirror parity -> Prepared → Prepared -> Actual BoundBox min/max → Custom entered min/max -> componentwise ordered min/max → Two original Custom Switches -> Design min/max → Independent XYZ exact-zero interval padding -> Effective min/max → Pack SourceBounds at producer.
- Composition: Geometry Pipeline on upper row; branch from Prepared down toward Actual; parallel Custom branch; align actual/custom by Design Switch inputs; Effective padding downstream; pack at right. Actual local, not output.
- Immutable: No Invert in Prepare; no Bypass; min/max in working space. Actual extrema remain unchanged. Exact equality, padding ±0.00005 only for equal endpoints. Native Bundle demand OPEN.
- Calls: B000.K11; Prepared -> Islands/Prepared & Cutters previews; SourceBounds -> Mapping/Triangulate/BoundsDisplay.

#### T.EffectiveInterval (candidate leaf Tool; three axis instances)
Source: B004; L793–799.
- Input order: `minimum:FLOAT`, `maximum:FLOAT`.
- Output order: `effective_min:FLOAT`, `effective_max:FLOAT`.
- Flow: Compare exact equal → False -> original min/max → True -> min-0.00005, max+0.00005 → Two native Float Switches -> outputs.
- Composition: Short Pipeline with parallel output branches; reuse only if field/type/demand tests pass.
- Immutable: No epsilon comparison or near-zero clamping; original arithmetic and Float socket semantics.
- Calls: C.Prepare X/Y/Z; candidate, not inserted into target DAG.

#### C.Size (existing Component)
Source: B005; L932–973.
- Input order: `length:DistancePair`, `requested_setback:DistancePair`, `radius:DistancePair`, `straight_length:DistancePair`, `mode:INT`, `angle:ANGLE`.
- Output order: `dimensions:BUNDLE(BendDimensions)`.
- Flow: Angle Frame abs -> half -> sin/cos, exact halfturn canonical cosine, safe denominator → Symmetry Frame shorter length, equal setback/radius, converted straight[j]=length[j]-straight[j], compare converted values → Mode Frame mode==1, mode==2 → Pack shared BendSizeContext once → Two parallel F.SizeSide calls Before/After: same context, distinct side values → Pack BendDimensions at producer: original decoded lengths and effective setbacks.
- Composition: Independent shared-context regions feed two horizontally aligned side calls; short local Pipeline within each region; output pair aligned Before then After.
- Immutable: Exact halfturn cosine 0; nonnegative cosine otherwise; safe denom = cos>0 ? cos:1. Equal converted straight requests, not equal raw straight lengths. No duplicate angle/symmetry calculation; no replace original mode switches with menu/Index Switch without proof.
- Calls: B000.K12; C.GuideInput/C.BuildGuide dimensions; Anchor original length decoder unchanged.

#### F.SizeSide (candidate Function L3, two instances)
Source: B005; L954–972.
- Input order: `context:BUNDLE(BendSizeContext)`, `length:DIST`, `requested_setback:DIST`, `radius:DIST`, `converted_straight:DIST`.
- Output order: `effective_setback:DIST`.
- Flow: Setback: cap_a = same_setback ? shorter_length : length; s_setback = min(requested_setback,cap_a) → Radius: cap_r = same_radius ? shorter_length : length; num=radius*half_sine; limit=cap_r*half_cosine; at_cap=(num>=limit); s_radius=at_cap?cap_r:num/safe_denominator; radius==0?0:s_radius → Straight Length: cap_h = same_straight ? shorter_length : length; s_straight = min(max(converted_straight,0),cap_h) → Radius Switch: use_radius ? s_radius : s_setback → Straight Switch: use_straight ? s_straight : radius_switch → Output effective_setback.
- Composition: Three independent mode branches, Radius longest extends left; Setback and Straight start later aligned near consumers; original sequential Switch chain at right. Local Group Input/Separate Bundle references near relevant operation; no recalculation of shared context.
- Immutable: Precompare radius numerator to cap*cos before divide; at exact halfturn positive radius saturates, zero radius exactly zero. Preserve comparison >=, native Float arithmetic order, original guards and exact branch priority.
- Calls: C.Size Before / After; candidate not inserted into target DAG.

### 12.4. Proposed ROOT contract delta / remaining gates
C.Prepare -> Prepared + SourceBounds; C.Size -> BendDimensions. C.GuideInput and C.BuildGuide read BendDimensions; Mapping/Triangulate read effective X; BoundsDisplay reads Design pair; ResolveAnchor still gets original length from decoder. Previous §10 root contracts remain reference until accepted, not simultaneously different physical signatures. No public UI changes. Native exact socket mapping, field/lazy behavior, layout routes and G00–G10 OPEN. F.SizeSide / T.EffectiveInterval candidates; T.ToObjectSpace (four inverse calls at 823/7406/7425/7459) reviewed with output later. All source/target ranges of unwritten code remain null. Next internal review: GuideInput, EqualChord, BuildGuide (B006–B016), then Margins. No native tests run in this documentation step.

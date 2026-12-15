# DF3 — единый план целевого модификатора
15.12.2026. План исполнения R44: [контракт](PRODUCT_CONTRACT.md), [маршрутизация](DF3_ROUTING.md), [единый gate](DF3_ACCEPTANCE.md). Не переносить реализацию из dev.4–7. Эта ветка начинается с точного dev.3; новые исходники пока не изменены. Все шаги ниже — совместные части одного кандидата, а не независимые версии.

## MAP-FIRST — уточнение автора (15.12.2026)
P0–P5 — категории работ, НЕ порядок независимых реализаций. Первая фаза: обе карты ВСЕХ компонентов и общая база соответствий. Обязательные рабочие материалы: [DEV3_UML](DEV3_UML.md), [DF3_UML](DF3_UML.md), [DF3_CROSSWALK](DF3_CROSSWALK.json). Сверять исходные реальные порты, source lines, calls и Repeat scopes с целевой схемой целиком; исправлять карту при обнаружении ошибки. Только после сверки целевой архитектуры проектировать и реализовывать локальные блоки, при этом архитектура, переиспользование, глубина, интерфейсы и маршрутизация проектируются одновременно. Не менять ROOT, оставляя остальной граф без плана.
Два файла: неизменяемый reference/dev3/z_bend.py и текущий z_bend.py. Оба сейчас побайтно совпадают с эталоном. Не менять эталон. В рабочем standalone-скрипте две части: A — общий визуальный инструментарий (создание/сокеты/связи/layout/route/проверки), B — доменная модель Z-Bend. Python reuse и GN reuse — разные решения; извлекать общее только при доказанной пользе, не сокращать ноды механически, не нарушать поля, scope, порядок и native performance. 
При каждом изменении обновлять целевые схемы и соответствия к исходным и текущим строкам/узлам. Указание целевого source range допустимо только после реального изменения скрипта; OPEN не PASS. Все критерии G00–G10 действуют одновременно. Никаких Actions, merge старых экспериментальных веток, релизов или присвоения новой версии до gate.

## Контрольная точка MAP-01 — первая полная карта (DRAFT_NOT_ACCEPTED)
- На точном dev.3 в Blender 5.3.0 build 02f0899d78e3 сгенерированы 88 достижимых деревьев, 8326 нод (8320 без 6 Frames), 14567 связей, 168 экземпляров вызова групп, 912 интерфейсных сокетов, 32 Repeat пары, максимальная глубина 9 с ROOT.
- 531 агрегированная область исходных строк, 1559 направленных пар областей по фактическим связям; компактные нативные манифесты сверены с локальными экспортами по Git blob SHA. Все вычислительные ноды имеют Python trace. 513 связей после localize_inputs без исходного put trace; их endpoints реально записаны.
- В [DEV3_UML](DEV3_UML.md) — схема каждого из 88 деревьев, фактические типы и сокеты, вызовы и Repeat. [DF3_UML](DF3_UML.md) — первый полный проект: 83 ID, design call DAG не глубже 4, Tools без дочерних групп. [DF3_CROSSWALK](DF3_CROSSWALK.json) — все 88 деревьев и 531 область имеют целевые назначения, точные target endpoints/source lines ещё OPEN.
- 80 кандидатов повторяющихся типизированных паттернов 3–6 нод, ≥6 неперекрывающихся употреблений в каждом шаблоне. Отдельные шаблоны пересекаются; field context и выгода ещё не проверены. Никакого автоматического извлечения.
- Полная поштучная нативная трасса воспроизводится командой `blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 17 --python tools/extract_df3_atlas.py -- reference/dev3/z_bend.py dev3_native.json`. Проверенный локальный export SHA256 a1ff42c4805bee8ea133dc4eaa5bf0b276b9e54176071077a3a86d927fd1f5d6. Поиск: `python tools/mine_df3_motifs.py dev3_native.json motif_candidates.json`. Повторный локальный запуск miner дал идентичный результат.
- Реестр Git хранит агрегированные связи и source ranges, а не все 14 MB поштучной трассы; её можно воспроизвести скриптом. Рабочий код не изменён, нативный A/B новой структуры, визуальная раскладка и реализация маршрутизатора NOT RUN. Вся приёмка BLOCKED. Следующая работа: детальная проверка переходов/точных целевых портов и field scopes по обеим картам, затем интегрированный draft с двумя частями скрипта.

## P0 — инвентаризация, эталон, исходные доказательства
- Зафиксировать исходник dev.3 (commit/blob/SHA256 из C00), target Blender 5.3.0 build 02f0899d78e3. Сгенерировать baseline, сохранить .blend/test manifests и логи локально, не коммитить бинарник Blender. Измерить весь реально достижимый group DAG, реальные scopes (tree/Frame/Repeat), public/internal sockets, Bundles, логические endpoints/multi-input occurrence order, unused ports, field contexts, actual group call paths including alternate modes; no guessing from Python functions. Distinguish callable group definitions vs instances and physical reroutes vs logical links; frames counted separately. Static source scan alone not proof.
- Historical baseline report: 88 reachable definitions incl ROOT, 8 calls / 9 trees deepest path, 8320 non-frame nodes, 6 Frames, 14567 links, 2436 long links, 60 unused internal sockets, ROOT 124 nodes/298 links. Re-measure current runtime; do not treat reports as current facts. See archived comparison reference below.
- Build exact dev.3 comparison suite before changing code. Repeat all existing required cases, including historic 132+75=207 direct tests and 27 return-to-settings, plus independent V01–V16 and real modular meshes. Preserve old assertions and scope, restore fixture sources and pinned hashes; if missing, recover or block, not substitute and count as same.
- Audit all groups: purpose, typed in/out and producer/consumer, call depth, semantically equivalent patterns, one-use wrappers, oversized areas, internal dead ports, warning/guards. Record table per group: source ID, proposed component, new level, field scope, operation preservation and routing method, test case. Record all deep paths and closure of >4. No new version before complete audit + implementation + full gate.

## P1 — ROOT + data contracts (manual architecture, automatic wire placement together)
```mermaid
flowchart LR
 I[Raw Input] --> S[Selective]
 S -->|Selected| P[Prepare Mesh and Bounds]
 I --> R[Display Request]
 D[Decode Bend Size] --> G[Build Guide]
 G --> M[Straight Margins]
 P -->|Effective Bounds| L[Map Length]
 M --> L
 L --> T[Thickness Sections]
 M --> T
 T --> U[Resolve Supports]
 U --> C[Build Cut Plan]
 T --> C
 P -->|Prepared Mesh| J[Process Islands]
 C --> J
 T --> J
 R -.-> J
 J --> K[Triangulate]
 T --> K
 K --> E[Restore Selected]
 E --> F[Final Position]
 G --> A[Resolve Anchor]
 A --> F
 P --> B[Bounds Display]
 I --> B
 F --> O[Preview and Output]
 I -->|Exact raw recovery| O
 S -->|Unchanged Bypass| O
 P -->|Prepared| O
 M -->|Bent| O
 C -->|Flat| O
 J -->|Sliced and Cutters| O
 B --> O
 A --> O
 R --> O
 O --> Z[Group Output]
```
Conceptual view, not complete socket-level wiring. Keep checks/status flows from all actual producers; implement detailed interfaces before wiring. Manual semantic placement: raw/bypass reserved uninterrupted lower lane, geometry main central/lower pipeline, math guide/map/sections in upper/central lane, display-control top lane, preview candidates into one right-hand component, warnings separately near output. Avoid duplicate raw Geometry input. Local public Group Inputs only used sockets adjacent to consumer; small decode blocks may be Frames or leaf groups. Never add a common pipeline wrapper. Preserve schema/IDs of MAP_ITEMS (Knots, Stations, Valid) and CUT_CHECKS (Sections, Support stations, Flat guide, Slices, Bend, Planar supports) as long as semantics unchanged. Typed fields interface planned and verified against actual dev.3 source. Guard flags and stage artifact availability explicit, not assumed from only final Result.

| Component | Producer/consumer intent |
|---|---|
| Display Request | mode + Show Bounds + Is Viewport -> demand flags, no candidate geometry; early lazy gates for cuts/deform/tri/status; no cycles |
| Selective | raw, FACE mask, realize -> selected surface, unchanged bypass, has_faces |
| Prepare Mesh & Bounds | selected, orientation/mirror, bounds mode/input -> working mesh, Design/Effective bounds and validity; raw never transformed |
| Decode Bend Size/Build Guide | pair controls and profile/angle/segments -> initial guide pair and length/status; exact special and general cases |
| Straight Margins | initial guides, independent margins, snap -> adjusted pair, length/valid |
| Map Length | prepared effective min/max, after-margins guide, mode, alignment/offset/manual/freeze/snap -> one chosen map Bundle |
| Thickness Sections | mapping and guide, weights/zones/transition/snap -> augmented station map, section table and flags; unchanged knots |
| Resolve Supports | map/guide + supports config -> station rows, planar planes, validity |
| Build Cut Plan | augmented stations/knots + sections + support rows + optimize -> final canonical rows, wire Flat Guide, validity |
| Process Islands | prepared, canonical plan, knots, sections, support planes, controls -> actual cut, cutters, complete bent, final planar candidate and statuses; one original-island transaction |
| Triangulate | last complete mesh + mapping/sections/reference + method -> result and status |
| Restore Selected | selected only -> local-space, reserved attributes removed; no bypass |
| Resolve Anchor/Final Position | initial guide + anchor/axis/invert/offset -> shared local delta; apply to selected result only, same delta for Bent Guide |
| Bounds Display | raw + Design Bounds + axis/mirror -> raw plus wire/status; viewport override only |
| Preview & Output | raw/bypass + result and 5 other candidates + status + controls -> single geometry output and diagnostics |

Preview:
```mermaid
flowchart LR
 P[Stage geometry and stage validity] --> S[Select candidate and status]
 S --> R[Restore non-Result coordinates]
 R --> M[Guide markers only]
 M --> A[Bent Guide anchor only]
 A --> J[Join untouched bypass unless Only Selective]
 J --> F[Invalid: exact raw recovery]
 B[Bounds display] --> O[Viewport Bounds override]
 F --> O
 O --> G[Output]
```
Result already restored and positioned; not processed twice. Validate all-false semantics, Only Selective, candidate-specific guards, warning precedence and optional recovery. Demand matrix (target intended, not yet verified performance): Result needs full pipeline; Bent needs guide + margins; Prepared needs Selective/Prepare; Flat needs mapping/sections/supports/plan but no island processing; Sliced/Cutters need actual slice path (preserve original per-island transaction, do not arbitrarily split); Bounds needs raw/design min/max wire, not full model. Render ordinary selected mode even if Show Bounds checked. Prove actual lazy evaluation on native dirty timings and stage evidence; no new debug in shipping graph.

## P2 — flatten ALL components with layout, not just ROOT
Every extraction must have typed interface, local frames/ports, route zones/capacity, logical validation, and direct A/B in same working draft. Record proposed depth and actual depth after build. L2 components can call L3 Functions and L4 leaf tools directly; L3 can call L4 tools only. If a function itself needs sub-algorithms with dependencies, promote these to sibling L3 calls at L2 or inline unique portions in semantic Frames. Native repeat bodies must remain in same per-island scope, not lifted as unrelated global functions. Never reduce depth by wholesale flattening into an unreadable unframed graph.

| Region / current dev.3 builders | Intended decomposition / responsibilities |
|---|---|
| D01/D02/D03 (size, selective, prepare, bounds) | simple native operations and frames, share distance pair decoding and coordinate conversion where exact; use direct leaf tools |
| D04/D05 (guide pair candidate, general/special guide, seed, bent guide, profile field/delta, PCR, chord measure, equal chord, station pair) | expose regular/exact alternatives and station pairing, no dispatcher chains; lift shared profile/evaluation functions to appropriate sibling region; preserve equal-chord Repeat and endpoint semantics |
| D06 Straight Margins (snap straights, conversions) | request/limits, rank compatible stations, rebuild guide; separate meaningful frames, common Snap tools only when semantic match |
| D06 Map Length (affine/paired field, automatic, manual fixed/unsnapped, checked interval, positive root, fit joint, exterior joint, mapping choice) | four candidate branches side by side, common interface, choose once; preserve eligibility/ranking and native repeat solver; no eager wrong-branch eval |
| D09 Thickness (section table, thickness zone snap/limits, thickness zones, deform sections) | Main/offset/uniform tables, limits, four named boundaries Start outer/inner, End inner/outer, compare/dedup, augment stations, shared end-region blend, section output; same no-zone Main, exact 0/1 blends and actual shoulder normals |
| D07/D10 Supports/Plan (support stations, planar rows, follow union/plan, finalized flat candidate, filter plan) | expose support resolution and full plan at ROOT, local per-island filter inside island scope; merge only exact mandatory station duplicates, unchanged cut source |
| D08/D10 Process Islands (axis cut, birth, cleanup UV, cleanup one, cleanup slice vertices, boundary agreement, peel pair, repeat choice, axis repeat, island slicing, planar support repeat) | remove dispatcher wrappers; inside L2 native Repeat keep source island, immutable plan, ascending peel/legacy branches, provenance birth, clean/certify both halves, final weld, deform and optional planar support. Promote native Repeat bodies/operations appropriately; L3 independent dissolve/cleanup operation and L4 UV linearity/other leaf tools. Preserve pair acceptance, rollback and last-complete checkpoints. Do not split into three global loops. |
| D11 (reflection witness, quad cycle, general cycle/convex/simple, common feasibility, quad diagonal, triangulation, fan pose/native n-gon, coordinate order, quad plan, alternate parity, regular strip, components, graph, roots, transfer, n-gon/symmetric/final topology) | visible reflection -> n-gon and quad candidate/certification -> alternate strip/component/phase -> native emission -> validity/recovery; disabled/Beauty bypass irrelevant work, actual native triangulation. Reuse identical check of actual n-gon triangles across Beauty/Clip/Clip Fan only after proof. Preserve reflection and corner/cycle order. No extra topology. |
| D12/D13 (finish, origin anchor, preview candidate, public output) | restore selected and cleanup; resolve delta once, apply separately; one display group (all candidates), bounds wire, switch/markers/validity/warnings. Leaf helpers, no repeated transformations or bypass join inside Restore. |

Known deepest path in dev.3: ROOT -> D06 D10 Support candidate -> Original island pipeline -> Local peel or pre.4 comparison -> Local ascending peel guarded -> Clean and certify both halves -> Cleanup slice vertices -> Dissolve one internal point -> Cleanup UV linearity. Target example ROOT -> Process Islands -> Dissolve One Point -> Check UV Linearity (4). This is a planning example, not sufficient to certify the whole graph. Inventory every other >4 path and solve within scope. Keep legacy helpers only outside the shipped reachable product graph if historical tests require them, never instantiate unused groups silently.
```mermaid
flowchart LR
 R[ROOT L1] --> I[Process Islands L2: native Repeat zones]
 I --> D[Dissolve One Point L3]
 D --> U[Check UV Linearity L4: native nodes]
```

## P3 — tool extraction inventory (in parallel with P2)
Previous static text-site counts are leads, not measurements of current GN instances. Recount exact dev.3 generated instances and equivalent subgraphs across all reachable trees. Review repeated math, vector, boolean, sampling, geometry, validation, start/end and candidate symmetry, including 3–4-node blocks; record count/signature/domain/precision and consumers. Tool criterion C03. Candidate table:
| Tool | Prior source sites / action |
|---|---|
| Has Flag (divide/floor/floored modulo/compare) | 24, exact int/tag semantics |
| Vector Scale Add | 17, same operation order |
| Safe Positive Denominator | 13; not substitute for signed span |
| Is Finite | 11, retain float bound |
| Project Difference dot(P-O,D) | 10 |
| Conditional Validity | 10 |
| Normalize Offset | 10 |
| Distance Within Tolerance | 7 |
| Scalar Scale Add | 7 |
| Add If | 7 |
| Parity | 7, modulo types distinct |
| Abs Difference | 6+, recheck actual motif |
| In Closed Interval | 28 candidate source sites |
| In Open Interval | 14 |
| Select Exact Value | 8, preserve endpoint semantics |
| Last Point Index | 6; domain/context |
| Select Matching Integer | 6 |
| And All | frequent multi-node 3+ inputs; exact typed semantics; 2-input native not group |
| Axis Coordinates / Sample Section Basis | 5 prior sites; shared semantic rule |
| Resolve Transition Boundary, Compare Transition Boundaries, Blend Section Vectors | 4/6/8 calls in dev.5 research; recreate from dev.3 only after verifying actual repeated rules, exact endpoints |
| Resolve End Region | same rule on two sides; avoid accidental differences |
| Verify Native N-gon Triangles | 3 candidate modes; keep distinct geometry sources |
Search more: distance/squared distance, sign and endpoint guards, station samples, port matching, index/interval algebra, unit conversions, positive-root/feasibility subexpressions, provenance and domain checks, geometry-native patterns. Do not bundle a single node or semantically different occurrences. Give tool input/output examples and independent tests; no L4->L4 calls. Count actual saved nodes/links/port overhead and readable local footprint, never a blind quota.

## P4 — shared layout/router integrated during P1–P3
Follow DF3_ROUTING. Before any large extraction create bounded test regions based on actual dev.3: simple leaf, multi-source turn, fanout branch, multi-input geometry, dense Repeat and large solver. Implement minimum sufficient standalone generator helpers in z_bend.py; no separate addon/mandatory package. First small regions verify layout in actual Blender and compare logical connections, then use same primitive contract in ROOT and all Components/Functions/Tools, not a one-off manual layout. Use manual semantic layout constraints for large pieces, automatic local ranks, lane calculation, metrics and routing. After each stage build validate whole reachable graph and record unfulfilled requirements; unversioned draft only. No rejected trial router carried over. Do not postpone routing after all nesting changes; choose interfaces and port order together with zones, redo routing whenever decomposition changes.

## P5 — integrated validation and version
Run G00–G10 from DF3_ACCEPTANCE, preserve baseline full test corpus. Inspect all groups at actual readable viewport and verify product without Python, geometry A/B and warning behavior, performance and human maintenance tasks. If any requirement fails fix in draft, don't assign next dev number. Publish only on separate permission; development acceptance != release acceptance. Track actual execution, status, failure evidence and action below.

## Execution state (initial)
| Step | State | Evidence / next action |
|---|---|---|
| P0 baseline identity | fixed | exact commit/blob; fresh runtime audit and corpus retrieval pending |
| P0 full baseline DAG and all port manifests | pending | generate and audit exact dev.3 |
| P1 ROOT / detailed schema / routing constraints | planned | diagrams above; no code changes in DF3 |
| P2 all components depth<=4 | planned | inventory actual call DAG, redesign in scope |
| P3 complete tool search/extraction | planned | candidate list only |
| P4 routing for all trees | planned | shared rules; prototypes reference only |
| P5 all gates | blocked until implementation | no new version assigned |

## Reference-only history (do not merge)
[dev.4/5 research and comparison](https://github.com/OleksGubanov/Z-Bend/blob/3b761526e173ff3663eee7f9cd9fca21110c57d0/docs/FINAL_PRODUCT_PLAN.md), [full prior comparison manifest](https://github.com/OleksGubanov/Z-Bend/blob/3b761526e173ff3663eee7f9cd9fca21110c57d0/docs/evidence/product/comparison.json), [connection analysis](https://github.com/OleksGubanov/Z-Bend/blob/3b761526e173ff3663eee7f9cd9fca21110c57d0/docs/CONNECTIONS.md), [ordered routing research and corrections](https://github.com/OleksGubanov/Z-Bend/blob/080e8a628910021093002c21d6f352050fcdef2f/docs/ORDERED_LAYOUT.md), [dev.6](https://github.com/OleksGubanov/Z-Bend/blob/f6bbfab0d74e7f602f12a3d9a974ef856557104e/docs/FLAT_ROOT_DEV6.md), [dev.7](https://github.com/OleksGubanov/Z-Bend/blob/3b761526e173ff3663eee7f9cd9fca21110c57d0/docs/FLAT_ROOT_DEV7.md). dev.4/5 had 207 scoped direct matches; dev.6/7 had 115 targeted native matches and warning-order differences, depth 8/7 including ROOT, no accepted layout. These are not transferable passes. Rejected global permutation: estimated 46260 x 3530, 1273 crossings, 10620 segments; local probes excessive reroutes (79 for 6 links); sparse trial failed complete routing. Do not copy any of these implementations. Reference their failure modes and rerun independently.

## MAP-01 — нормативное уточнение ZBR (15.12.2026)
[ZBEND_RULES.md](ZBEND_RULES.md) — единый обязательный стандарт до реализации, в том числе скрытые группы и свойства, именование, максимальное разумное reuse, отмена Tool Library, placement от fork/join, итерационный quality profile и responsive progress. P0–P5 остаются совместными категориями, сначала сверка полной карты, затем integrated draft. Part A включает LayoutBudget, cooperative build scheduler, progress/report; Part B только Z-Bend semantics. Сверить обе карты/crosswalk с новыми правилами при реализации; не считать данный документальный checkpoint новым dev build. Калибровка iteration/slice budgets и реальные GUI/geometry gates NOT RUN.

## BLOCKOUT-01 — отдельный диагностический скелет, 15.12.2026 (NOT PRODUCT ACCEPTANCE)
Автор уточнил порядок: сначала подготовительный visual toolkit и bottom-up макеты, только после отладки переходить к полной Z-Bend geometry. [ZBR revision 2](ZBEND_RULES.md), ZBR-01/06/14: оглавление скрипта, завершение дочернего дерева перед вызовом, stable interface.move, canonical Bundle at producer, pass through unchanged. Правила синхронизированы во всех трех ветках.

[Самостоятельный скрипт](../tools/df3_blockout.py) — четыре секции: preparation / visual toolkit / bottom-up fixtures / build & progress. Отдельный test object, без правки рабочего и frozen dev.3. Run Script в Text Editor или:
```
blender --background --factory-startup --threads 2 --python-exit-code 17 --python tools/df3_blockout.py -- --save blockout.blend --report blockout.json
```
На точной сборке 5.3.0 02f0899d78e3: 14 деревьев, 4 уровня, 100 логических links, 164 reroutes, ROOT 9 links / 0 reroutes. Ordered Down/Up, Straight, Cross (simple turn + outside detour), shared Branch, Track Reuse (2 lanes for 4 independent routes in two disjoint interval pairs), obstacle and reuse, Repeat, Multi Input, Affine frame, Prepare/Route Cases/Output and Bundle transit. Independent unrouted/routed fixture signatures match, 4/4 parameter cases, stable socket order/IDs after move and multi-input ordering, used hidden groups save/reopen without Python. Native GUI: 14 actual dimension records, no body overlap or segment between reroutes passing through a node body, modal running observed and temporary registration/session cleared at completion. [Evidence](evidence/product/df3-blockout-01.json).
First router uses bounded small-grid A*, explicit ordered primitives, channel recognition, same-source taps, local alignment/packing and best valid modeled candidate. Actual final adapters are estimated and may slope slightly; dense Route Cases has 5 proper crossings not assigned to dedicated zones and 80 reroutes/35 logical links. Full scope/collision validation, all planned mixed/blocked primitive variants, GUI cancel/error handling QA, exact port calibration and quality budget evaluation remain OPEN. A diagnostic handoff is explicitly permitted by the latest author instruction; does not satisfy product gate and no new z_bend version. Do not start copying full dev.3 math before reviewing/repairing blockout with author.

## BLOCKOUT-01 — пользовательский review (15.12.2026)
[Визуальный отчет](evidence/product/df3-blockout-01-review.md), [ZBR r3](ZBEND_RULES.md): точные сокеты, общий spatial corridor, straight-through alignment/Branch, controlled transit crossings и Multi Input slots/multiplicity. Имена/usage подтверждены автором, Blender File остается прозрачным. Видео рассмотрено по кадрам, аудио не расшифровано, голосовые замечания OPEN. Следующий шаг — небольшой исправленный макет с регрессиями, после обсуждения с автором. Исходник продукта и blockout не изменены, gate не пройден.

## IMPLEMENTATION — согласованный стандарт и рабочие подзадачи (15.12.2026)

Автор подтвердил принципы BLOCKOUT-01 и исправил пример верхней пары Multi Input. Нормативная фиксация: [ZBR r4](ZBEND_RULES.md), ZBR-08/14. Переходим непосредственно к реализации Z-Bend, а не к новой длительной фазе проектирования. Известные проблемы toolkit (port calibration, shared corridors, native multi-input slots, excess reroutes, GUI/cancel) остаются обязательными исправлениями. Скелет и ручной обзор не доказывают продуктовую готовность. 

P0–P5 выше остаются совместными категориями; W01–W08 — ограниченные пакеты работ по зависимостям, **не отдельные dev-версии**. Перед изменением блока сверить фактические source/target UML и typed endpoints по crosswalk, не откладывать layout/Bundle/reuse/field scopes до конца. Leaf dependencies создавать снизу вверх непосредственно перед потребителями; общий Tool определяется один раз, не нужен дополнительный этап создания всех 80 кандидатов. При появлении нового доказанного общего Tool обновить обе карты и owning packet. W01 включает первые настоящие компоненты, ROOT не переписывается изолированно. Сохранить неизменяемый reference/dev3. Изменения только в рабочем DF3; никаких Actions или release. Не переносить старые экспериментальные ветки.

| ID | Пакет | Источник | Зависимость | Статус |
|---|---|---|---|---|
| W01 | Общий инструментарий + первый реальный срез | ZBR-01/06–12; B001–B005, часть B000 | MAP-01 + BLOCKOUT-01 review | OPEN |
| W02 | Guide, solver и Straight Margins | B006–B018 | W01 | OPEN |
| W03 | Length Mapping и Freeze | B019–B030 | W02 | OPEN |
| W04 | Thickness, Supports и Cut Plan | B031–B042; wrapper B035 split | W03 | OPEN |
| W05 | Original Islands, нарезка, деформация и cleanup | B043–B059; B035 transaction | W04 | OPEN |
| W06 | Triangulation | B060–B082 | W05 | OPEN |
| W07 | Restore, Anchor, Preview, Bounds и ROOT | B083–B087; B000/B035 integration | W06 | OPEN |
| W08 | Интегральная приемка и handoff | G00–G10, ZBR-14 | W07 | OPEN |

### Объем и критерий завершения каждого пакета

#### W01 — Общий инструментарий + первый реальный срез

**Работа:** Встроить минимально достаточные проверенные helpers BLOCKOUT-01 в Part A рабочего draft, исправить port model / shared corridor / straight-through / Multi Input, сохранить progress; зафиксировать порядок публичных интерфейсов и canonical schemas. Не переносить demo fixtures в продукт. Сразу реализовать реальные C.Selective, C.Prepare, C.Size и нужные leaf Tools, build/test bottom-up. Сверить точные поля, типы, IDs и guards по обеим картам. Не тратить отдельный цикл на расширение макета.

**Локальная приемка:** ROOT public interface snapshot (51 controls), exact selected/bypass/realize, axis/mirror, actual/design/effective bounds, size modes; compare native component oracle and real layout; targeted regression fixtures including corrected Multi Input. First complete local slice, not a full product version.

**Целевые ID из DF3_UML/CROSSWALK:** C.Selective, C.Prepare, C.Size, T.IndependentDistances, T.LinkedDistances

#### W02 — Guide, solver и Straight Margins

**Работа:** Сначала leaf Profile/Chord, Five Point Seed, native topology, PCR, measurement, exact cases; затем C.GuideInput/C.EqualChord/C.BuildGuide/C.Margins. Явные артефакты до/после margins, lazy valid/supported branches. Сохранить нативные Repeat scopes и порядок формул.

**Локальная приемка:** Original/exact profiles, regular solver convergence, signed geometry, endpoints, station order, snap margins, flat/bent guide and length against dev.3; all local visual rules.

**Целевые ID из DF3_UML/CROSSWALK:** C.GuideInput, C.EqualChord, C.BuildGuide, C.Margins, F.FivePointSeed, F.NativeBevelTopology, F.FinishRegular, F.ExactProfile, F.StationPair, F.ChordMeasure, F.PCR, F.RankMargins, T.Profile, T.ProfileChord

#### W03 — Length Mapping и Freeze

**Работа:** Leaf affine/paired map, interval/root certificates; four original candidate branches auto/unsnapped manual/Fit Snap/Exterior Snap, preserve selection and exact guards. Canonical MAP_ITEMS Bundle at actual producer, shared definition not shared evaluations.

**Локальная приемка:** Knots/stations, map forward/inverse, protected intervals, width/bias, alignment, manual/auto, Snap Freeze and original validity/fallback, same numeric witnesses; local layout.

**Целевые ID из DF3_UML/CROSSWALK:** C.Mapping, F.AutoMap, F.FixedAllocation, F.RankFit, F.RankExterior, T.AffineMap, T.PairedMap, T.CheckedInterval, T.PositiveRoot

#### W04 — Thickness, Supports и Cut Plan

**Работа:** Main/Offset/Uniform table, limits/snap, 4 boundaries/6 comparisons, region blend, original map and fallback; support station/plane records, canonical full-domain plan and Flat wire. Extract real repeat patterns only after context proof. Preserve order and separate validity contracts.

**Локальная приемка:** Main exact/no zones, shoulder normals and Start/End transitions, snap and rejection flags, knots/stations, support gaps/planes, ordered cut rows/Flat Guide and fallback. Native per-stage tests and local layout.

**Целевые ID из DF3_UML/CROSSWALK:** C.Thickness, C.Supports, C.CutPlan, F.SectionTable, F.SnapCenters, F.ResolveBoundary, F.EndRegion, F.SupportStations, F.PlanarRows, F.BasePlan, F.FollowUnion, T.BoundaryCompatible, T.SectionSample, T.ExactBlend

#### W05 — Original Islands, нарезка, деформация и cleanup

**Работа:** Leaf UVLinearity/DeformSections; native X/planar cuts, birth/classification/seam evidence and shared certified cleanup; in C.Islands preserve original-island Repeat, nested legacy/peel, exact states and complete checkpoints, no cross-island merge. Work in small subcommits for X-cut and planar support inside same packet, not separate versions.

**Локальная приемка:** Sliced/cutters and bend/planar final outputs; actual native topology, loose data, UV, attributes/materials/normals, rollback of failed iteration/last complete mesh; scopes and real routing within Repeat.

**Целевые ID из DF3_UML/CROSSWALK:** C.Islands, F.FilterPlan, F.XCut, F.XBirth, F.ClassifySlice, F.ClassifyPlanar, F.CleanupCertified, F.SeamAgreement, F.PlanarCut, F.PlanarBirth, T.UVLinearity, T.DeformSections

#### W06 — Triangulation

**Работа:** Reflection, N-gon cycles/convex/simple, native Beauty/Clip/Fan and feasibility; quad cycle/diagonal witness; regular strip graph/roots/parity/alternate transfer; native emitter. Divide into native witness, quad/alternate, output subcommits if needed. Preserve disabled/Beauty short path and exact recovery.

**Локальная приемка:** Actual oriented triangles/diagonals, n-gons/quads, reflected symmetry, alternate parity, degenerate/native attributes and fallbacks, no unnecessary evaluation; local depth and layout.

**Целевые ID из DF3_UML/CROSSWALK:** C.Triangulate, F.Reflection, F.NgonCycles, F.Convex, F.Simple, F.NgonBeauty, F.CommonFeasibility, F.NgonClip, F.NgonFan, F.QuadCycle, F.QuadDiagonals, F.RegularStrip, F.StripComponents, F.StripGraph, F.StripRoots, F.StripParity, F.AlternateTransfer, F.EmitTriangles, T.FanPose, T.ComparePoints

#### W07 — Restore, Anchor, Preview, Bounds и ROOT

**Работа:** Restore selected only, initial-guide anchor/delta, placement, raw and bypass lanes; early Display Request, one Preview & Output for six modes and validity/diagnostics; viewport-only Show Bounds. Connect already-built components in ROOT, audit 51 controls, canonical Bundles/ports, all caller scopes and native lazy demand. ROOT public interface is designed in W01; final wiring/verification here, not redesign from scratch.

**Локальная приемка:** Every display/mask/realize/only-selective/anchor/axis/mirror mode, exact raw/bypass fallback, warning activation/precedence, render/apply, stacked modifiers, actual root + all-tree layout.

**Целевые ID из DF3_UML/CROSSWALK:** ROOT, C.DisplayRequest, C.RestoreSelected, C.ResolveAnchor, C.FinalPosition, C.BoundsDisplay, C.PreviewOutput, F.SelectDisplay, F.OutputStatus

#### W08 — Интегральная приемка и handoff

**Работа:** Rebuild exact final source, whole native A/B against pinned dev.3 and historical 207+27 corpus, V01–V16, fixtures and manual visual review of all trees, performance, save/reopen, progress/cancel/error, final crosswalk and metrics. Fix actual defects in owning block and rerun dependent gates, not an independent late layout pass.

**Локальная приемка:** All mandatory PASS with actual evidence, no blockers/estimates as PASS; only then assign next dev version. Release separately authorized.

**Целевые ID из DF3_UML/CROSSWALK:** Все ранее созданные определения/вызовы, включая новые проверенные Tools.

### Общий протокол коммита
Каждый пакет при необходимости делится на небольшие логические коммиты, а не на самостоятельные продукты. До изменения: прочитать ZBR/AGENTS/карты, сверить исходные строки и фактические links; согласовать typed ports, scopes и общие Tools. При реализации: написать/доработать соответствующие Part A/B, завершить дерево снизу вверх, выполнить routing сразу, сравнить логические endpoints и native output с исходной областью/независимым oracle. Сохранить конкретные команды, source hash и PASS/FAIL/BLOCKED по локальным проверкам, обновить DF3_UML и DF3_CROSSWALK по фактическим source ranges и зависимостям, статус пакета здесь. Интегральные тесты по мере доступности, неизменные критерии G00–G10; не заявлять PASS непроверенных частей. Если нужно исправить ранний пакет, сделать локальный fix и rerun consumers. Не создавать новый параллельный план и не заменять выполнение работ документацией.

Покрытие первой проектной карты проверено машинно: 83 из 83 существующих целевых ID имеют ровно один owning пакет W01–W07. Новые shared Tools могут добавляться только с явным соответствием; B035 и B000 — исходные области, разделенные между несколькими целевыми компонентами. Все 88 исходных деревьев по-прежнему трассируются через crosswalk. Статус фиксации: **RULES AGREED / IMPLEMENTATION OPEN**, исходники в данном коммите не изменены, новых native/GUI тестов нет. Следующее фактическое действие W01, не очередная общая исследовательская фаза.


## DATA-FLOW-FIRST — ROOT macro map reviewed / contracts DRAFT (15.12.2026)
Прямое решение автора: сначала полные данные всех деревьев, затем единая сборка от dev.3. W01–W07 — области учета, прежняя команда начинать с реализации W01 заменена этим подготовительным gate (ZBR r5). Автор принял смысловую макросхему, отметил лишние пересечения; визуальная приемка не проводилась. [Data Flow.md](Data%20Flow.md) сохранен в DF3; §10 — уточненные contracts/flow, §11 — дальнейшая декомпозиция. Crosswalk.root_flow_review: 21 proposed definitions, 56 semantic dependency pairs, 110 artifact references, 51/51 public keys referenced, no semantic cycle. Original all 88 source groups and 83 target IDs retained. Новые target source ranges не назначены. Исправлены зависимости Supports/Flat Preview, точная связь Auto→Manual, границы Original Guide/Anchor и last-complete recovery. Текущий скрипт и эталон остаются точным dev.3. Native snapshot предыдущего этапа, текущая среда container недоступна; новых native tests и GUI checks нет. OPEN: все точные внутренние порты/связи, native lazy output boundaries, layout всех деревьев, G00–G10. Следующая подготовительная работа — декомпозиция regions от потребителей в Guide/Mapping/Sections/Islands/Topology и согласование их interfaces до материализации. No Actions/release/version.


## DATA-FLOW-FIRST — Internal review 01 / PROPOSED (15.12.2026)
Prepared B001–B005 source/size contracts and branch diagrams for author review in [Data Flow.md §12](Data%20Flow.md#12-internal-flow-review-01--source-geometry--bend-size). 5 existing definitions + 2 candidate helpers, 4 proposed logical/native contracts, crosswalk.internal_flow_reviews.source_size. Source coverage 144 nodes / 260 links per prior native inventory. Static source reviewed; target physical layout, exact port IDs, scope/demand, native tests OPEN. Existing 83 target IDs/88 source groups and root public interface unchanged. Await review before fixing proposals; next B006–B016 Guide architecture. No implementation or version/release, no Actions.

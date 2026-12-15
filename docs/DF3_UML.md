# DF3 — целевая карта всего модификатора

**Статус: первый проект полной архитектуры, не реализован, не утверждён как эквивалентный.** [Фактическая карта dev.3](DEV3_UML.md) · [Единая база](DF3_CROSSWALK.json) · [Текущий скрипт](../z_bend.py) · [Эталон](../reference/dev3/z_bend.py). C00–C06, RTE01–RTE08, G00–G10 остаются обязательными.

Сначала обе карты и их сверка для всей системы, затем совместная реализация. P1–P4 не независимые шаги и не версии. Ни одна целевая строка пока не привязана к реализованному коду. Сохраняемые блоки опираются на конкретные наблюдавшиеся R-области и исходные сокеты. При переносе: точные типизированные endpoint-соответствия, guard, домен полей и Repeat state сверяются до принятия блока. Если нужная зависимость отсутствует в схеме, правим схему и базу, а не эталон. Дальнейшие карты обновляются синхронно с рабочим скриптом; неопределённость отмечаем OPEN.

## Сравнение верхнего потока

Dev.3 — смысловая проекция ROOT (точные агрегированные физические связи B000 в карте dev.3):

```mermaid
flowchart LR
 Raw[Raw Geometry] --> Select[B003 Selective]
 Select --> Prep[B004 Prepare]
 Size[B005 Effective Setbacks] --> Guide[B006 Unified Guide]
 Guide --> Margin[B017 Straight Margins]
 Prep --> Map[B019 Map Length]
 Margin --> Map
 Map --> Thick[B031 Thickness]
 Thick --> Pipe[B035 Support candidate]
 Prep --> Pipe
 Margin --> Pipe
 Pipe --> Tri[B060 Triangulation]
 Thick --> Tri
 Tri --> Restore[B083 Restore and join]
 Guide --> Place[B084 Final position]
 Restore -->|selected output| Place
 Place --> R[Result join and Only Selective]
 Select -->|Bypass| R
 Raw --> Bounds[B085 Bounds]
 Prep --> Bounds
 Margin --> Preview[B086 x5 isolated]
 Prep --> Preview
 Pipe --> Preview
 Preview --> BentPlace[B084 Bent anchor]
 Guide --> BentPlace
 BentPlace --> PJ[Preview join and Only Selective]
 Select --> PJ
 R --> Norm[Normal selection and raw recovery]
 PJ --> Norm
 Raw --> Norm
 Bounds --> Out[B087 Result and messages]
 Norm --> Out
 Out --> Output[Group Output]
```

DF3 — одновременно меняются границы, интерфейсы, группы, Tools и маршруты:

```mermaid
flowchart LR
 Raw[Raw input] --> Sel[Selective]
 Sel --> Prep[Prepare]
 Sel -->|Bypass reserved lane| Out[Preview and Output]
 Raw -->|Exact recovery| Out
 Raw --> Bounds[Bounds Display]
 Prep -->|Design bounds| Bounds
 Controls[Local controls] --> Demand[Display Request]
 Controls --> Size[Size]
 Size --> GI[Guide Input]
 GI --> Solver[Equal Chord]
 GI --> Guide[Build Guide]
 Solver --> Guide
 Guide --> Margin[Margins]
 Guide --> Anchor[Resolve Anchor]
 Margin --> Map[Mapping]
 Prep -->|Effective bounds| Map
 Sel -->|Has faces| Map
 Map --> Thick[Thickness]
 Margin --> Thick
 Thick --> Support[Supports]
 Margin --> Support
 Thick --> Plan[Cut Plan]
 Support --> Plan
 Prep --> Island[Process Islands]
 Demand -.-> Island
 Plan --> Island
 Thick --> Island
 Support --> Island
 Island -->|Complete bend or planar| Tri[Triangulate]
 Demand -.-> Tri
 Thick --> Tri
 Margin --> Tri
 Tri --> Restore[Restore Selected]
 Restore --> Place[Final Position]
 Anchor --> Place
 Place --> Out
 Anchor -->|Bent only delta| Out
 Margin -->|Bent| Out
 Plan -->|Flat| Out
 Prep -->|Prepared| Out
 Island -->|Sliced and cutters| Out
 Bounds --> Out
 Demand --> Out
 Map -->|Original mapping validity| Out
 Guide -->|Guide status| Out
 Thick -->|Thickness flags| Out
 Island -->|Cut checks| Out
 Tri -->|Complete flag| Out
 Out --> G[Group Output]
 Out --> W[Warning frame]
```

Плановый DAG проверен машинно: 83 целевых ID (ROOT включён), максимальный путь 4 дерева, каждый Tool — лист. Это **не** результат native build. Число групп и состав окончательных инструментов изменяются только через сверяемые соответствия; не цель уменьшать число ради числа.

## Правила построения кода: две части одного z_bend.py

**A — Visual graph toolkit:** стабильные ID, реестр node/socket/typed Bundle, безопасные Python wrappers для native operations (Graph.node/put/wire/call, capture/store/sample/repeat, math/compare/switch, единая проверка), декларация semantic Frame/Repeat scope/port order, cache размеров и socket offsets, sparse occupancy, straight/turn/elbow/cross/branch/port/obstacle, ordered shared trunks and taps, local packing, reroute realization, exact multiset and multi-input validation, collapse/repack and BuildReport. В A нет формул Z-Bend и нет выполнения геометрии на Python. Повторяемые Python инструкции устраняются независимо от GN-групп. Ручной план — только крупные области и ограничения; координаты, вместимость коридоров и локальные маршруты вычисляются общим инструментарием. Один standalone script без runtime external deps.

**B — Z-Bend domain:** неизменные public socket allocation and controls, semantic builders ROOT/C/F/T, нативные операции и типизированные интерфейсы из схем, точные ветви dev.3. Общие Python builder variants (rank, cut, birth, native n-gon witness) не означают смешивание разных geometry queries. Повторяемые GN операции вынести только с доказанной одинаковостью полей, точности, операций, scope и полезностью. Не создавать бессмысленную обёртку над одной штатной нодой; при конфликте с depth или удобством сохранять цельную Frame. Не переносить dev.4–7. Никаких автоматических изменений геометрии ради layout.

## Компоненты, функции и инструменты

Таблица — планируемая иерархия, не цепочка линейного выполнения. Отдельные C-компоненты Guide Input / Equal Chord / Build Guide необходимы, чтобы вложенный solver и измерение не создали пятый уровень; алгоритм не разрушается. Для каждой группы ниже — входной контракт источника, фактические ноды, исходная область, режим переноса и схема. Если порт меняется, прежний контракт указывается как обязательство на границе; новый список сокетов и связи проверяются перед кодированием. Для сохраняемых внутренних операций повторно используется наблюдаемая карта, а не переосмысленная формула.

| ID | L | Исходные группы | Вызовы |
|---|---:|---|---|
| [ROOT](#root) | 1 | [B000](DEV3_UML.md#b000), [B035](DEV3_UML.md#b035) | C.DisplayRequest, C.Selective, C.Prepare, C.Size, C.GuideInput, C.EqualChord, C.BuildGuide, C.Margins, C.Mapping, C.Thickness, C.Supports, C.CutPlan, C.Islands, C.Triangulate, C.RestoreSelected, C.ResolveAnchor, C.FinalPosition, C.BoundsDisplay, C.PreviewOutput, T.IndependentDistances, T.LinkedDistances |
| [C.DisplayRequest](#c-displayrequest) | 2 | [B000](DEV3_UML.md#b000) | нет |
| [C.Selective](#c-selective) | 2 | [B003](DEV3_UML.md#b003) | нет |
| [C.Prepare](#c-prepare) | 2 | [B004](DEV3_UML.md#b004) | нет |
| [C.Size](#c-size) | 2 | [B005](DEV3_UML.md#b005) | нет |
| [C.GuideInput](#c-guideinput) | 2 | [B007](DEV3_UML.md#b007) | F.FivePointSeed, F.NativeBevelTopology |
| [C.EqualChord](#c-equalchord) | 2 | [B010](DEV3_UML.md#b010) | F.ChordMeasure, F.PCR |
| [C.BuildGuide](#c-buildguide) | 2 | [B006](DEV3_UML.md#b006) | F.FinishRegular, F.ExactProfile, F.StationPair |
| [C.Margins](#c-margins) | 2 | [B017](DEV3_UML.md#b017) | F.RankMargins |
| [C.Mapping](#c-mapping) | 2 | [B019](DEV3_UML.md#b019), [B022](DEV3_UML.md#b022), [B027](DEV3_UML.md#b027), [B029](DEV3_UML.md#b029) | F.AutoMap, F.FixedAllocation, F.RankFit, F.RankExterior, T.CheckedInterval, T.PositiveRoot |
| [C.Thickness](#c-thickness) | 2 | [B031](DEV3_UML.md#b031), [B033](DEV3_UML.md#b033) | F.SectionTable, F.SnapCenters, F.ResolveBoundary, F.EndRegion, T.BoundaryCompatible, T.SectionSample |
| [C.Supports](#c-supports) | 2 | [B035](DEV3_UML.md#b035), [B036](DEV3_UML.md#b036) | F.SupportStations, F.PlanarRows |
| [C.CutPlan](#c-cutplan) | 2 | [B035](DEV3_UML.md#b035), [B039](DEV3_UML.md#b039), [B040](DEV3_UML.md#b040) | F.BasePlan, F.FollowUnion |
| [C.Islands](#c-islands) | 2 | [B035](DEV3_UML.md#b035), [B043](DEV3_UML.md#b043), [B045](DEV3_UML.md#b045), [B046](DEV3_UML.md#b046), [B048](DEV3_UML.md#b048), [B050](DEV3_UML.md#b050), [B056](DEV3_UML.md#b056) | F.FilterPlan, F.XCut, F.XBirth, F.ClassifySlice, F.ClassifyPlanar, F.CleanupCertified, F.SeamAgreement, T.PairedMap, T.DeformSections, F.PlanarCut, F.PlanarBirth |
| [C.Triangulate](#c-triangulate) | 2 | [B060](DEV3_UML.md#b060), [B062](DEV3_UML.md#b062), [B063](DEV3_UML.md#b063), [B072](DEV3_UML.md#b072) | F.Reflection, F.NgonCycles, F.Convex, F.Simple, F.NgonBeauty, F.CommonFeasibility, F.NgonClip, F.NgonFan, F.QuadCycle, F.QuadDiagonals, T.ComparePoints, F.RegularStrip, F.StripComponents, F.StripGraph, F.StripRoots, F.StripParity, F.AlternateTransfer, F.EmitTriangles |
| [C.RestoreSelected](#c-restoreselected) | 2 | [B083](DEV3_UML.md#b083) | нет |
| [C.ResolveAnchor](#c-resolveanchor) | 2 | [B084](DEV3_UML.md#b084) | нет |
| [C.FinalPosition](#c-finalposition) | 2 | [B084](DEV3_UML.md#b084) | нет |
| [C.BoundsDisplay](#c-boundsdisplay) | 2 | [B085](DEV3_UML.md#b085) | нет |
| [C.PreviewOutput](#c-previewoutput) | 2 | [B000](DEV3_UML.md#b000), [B083](DEV3_UML.md#b083), [B084](DEV3_UML.md#b084), [B086](DEV3_UML.md#b086), [B087](DEV3_UML.md#b087) | F.SelectDisplay, F.OutputStatus |
| [F.FivePointSeed](#f-fivepointseed) | 3 | [B008](DEV3_UML.md#b008) | нет |
| [F.NativeBevelTopology](#f-nativebeveltopology) | 3 | [B009](DEV3_UML.md#b009) | нет |
| [F.FinishRegular](#f-finishregular) | 3 | [B007](DEV3_UML.md#b007) | T.Profile |
| [F.ExactProfile](#f-exactprofile) | 3 | [B015](DEV3_UML.md#b015) | нет |
| [F.StationPair](#f-stationpair) | 3 | [B016](DEV3_UML.md#b016) | нет |
| [F.ChordMeasure](#f-chordmeasure) | 3 | [B011](DEV3_UML.md#b011) | T.Profile, T.ProfileChord |
| [F.PCR](#f-pcr) | 3 | [B014](DEV3_UML.md#b014) | нет |
| [F.RankMargins](#f-rankmargins) | 3 | [B018](DEV3_UML.md#b018) | нет |
| [F.AutoMap](#f-automap) | 3 | [B020](DEV3_UML.md#b020) | T.AffineMap |
| [F.FixedAllocation](#f-fixedallocation) | 3 | [B023](DEV3_UML.md#b023) | T.PairedMap |
| [F.RankFit](#f-rankfit) | 3 | [B028](DEV3_UML.md#b028) | нет |
| [F.RankExterior](#f-rankexterior) | 3 | [B030](DEV3_UML.md#b030) | нет |
| [F.SectionTable](#f-sectiontable) | 3 | [B032](DEV3_UML.md#b032) | нет |
| [F.SnapCenters](#f-snapcenters) | 3 | [B034](DEV3_UML.md#b034) | нет |
| [F.ResolveBoundary](#f-resolveboundary) | 3 | [B031](DEV3_UML.md#b031) | T.PairedMap, T.BoundaryCompatible |
| [F.EndRegion](#f-endregion) | 3 | [B031](DEV3_UML.md#b031) | T.SectionSample, T.ExactBlend |
| [F.SupportStations](#f-supportstations) | 3 | [B037](DEV3_UML.md#b037) | T.PairedMap |
| [F.PlanarRows](#f-planarrows) | 3 | [B038](DEV3_UML.md#b038) | нет |
| [F.BasePlan](#f-baseplan) | 3 | [B041](DEV3_UML.md#b041) | нет |
| [F.FollowUnion](#f-followunion) | 3 | [B042](DEV3_UML.md#b042) | нет |
| [F.FilterPlan](#f-filterplan) | 3 | [B044](DEV3_UML.md#b044) | нет |
| [F.XCut](#f-xcut) | 3 | [B047](DEV3_UML.md#b047) | нет |
| [F.XBirth](#f-xbirth) | 3 | [B049](DEV3_UML.md#b049) | нет |
| [F.ClassifySlice](#f-classifyslice) | 3 | [B051](DEV3_UML.md#b051) | нет |
| [F.ClassifyPlanar](#f-classifyplanar) | 3 | [B059](DEV3_UML.md#b059) | нет |
| [F.CleanupCertified](#f-cleanupcertified) | 3 | [B051](DEV3_UML.md#b051), [B052](DEV3_UML.md#b052), [B059](DEV3_UML.md#b059) | T.UVLinearity |
| [F.SeamAgreement](#f-seamagreement) | 3 | [B054](DEV3_UML.md#b054) | нет |
| [F.PlanarCut](#f-planarcut) | 3 | [B057](DEV3_UML.md#b057) | нет |
| [F.PlanarBirth](#f-planarbirth) | 3 | [B058](DEV3_UML.md#b058) | нет |
| [F.Reflection](#f-reflection) | 3 | [B061](DEV3_UML.md#b061) | T.PairedMap, T.DeformSections |
| [F.NgonCycles](#f-ngoncycles) | 3 | [B064](DEV3_UML.md#b064) | нет |
| [F.Convex](#f-convex) | 3 | [B065](DEV3_UML.md#b065) | нет |
| [F.Simple](#f-simple) | 3 | [B066](DEV3_UML.md#b066) | нет |
| [F.NgonBeauty](#f-ngonbeauty) | 3 | [B067](DEV3_UML.md#b067) | нет |
| [F.CommonFeasibility](#f-commonfeasibility) | 3 | [B068](DEV3_UML.md#b068) | нет |
| [F.NgonClip](#f-ngonclip) | 3 | [B069](DEV3_UML.md#b069) | нет |
| [F.NgonFan](#f-ngonfan) | 3 | [B070](DEV3_UML.md#b070) | T.FanPose |
| [F.QuadCycle](#f-quadcycle) | 3 | [B073](DEV3_UML.md#b073) | нет |
| [F.QuadDiagonals](#f-quaddiagonals) | 3 | [B074](DEV3_UML.md#b074) | нет |
| [F.RegularStrip](#f-regularstrip) | 3 | [B076](DEV3_UML.md#b076) | нет |
| [F.StripComponents](#f-stripcomponents) | 3 | [B077](DEV3_UML.md#b077) | нет |
| [F.StripGraph](#f-stripgraph) | 3 | [B078](DEV3_UML.md#b078) | нет |
| [F.StripRoots](#f-striproots) | 3 | [B079](DEV3_UML.md#b079) | нет |
| [F.StripParity](#f-stripparity) | 3 | [B080](DEV3_UML.md#b080) | нет |
| [F.AlternateTransfer](#f-alternatetransfer) | 3 | [B081](DEV3_UML.md#b081) | нет |
| [F.EmitTriangles](#f-emittriangles) | 3 | [B082](DEV3_UML.md#b082) | нет |
| [F.SelectDisplay](#f-selectdisplay) | 3 | [B086](DEV3_UML.md#b086) | нет |
| [F.OutputStatus](#f-outputstatus) | 3 | [B087](DEV3_UML.md#b087) | нет |
| [T.IndependentDistances](#t-independentdistances) | 4 | [B001](DEV3_UML.md#b001) | нет |
| [T.LinkedDistances](#t-linkeddistances) | 4 | [B002](DEV3_UML.md#b002) | нет |
| [T.Profile](#t-profile) | 4 | [B012](DEV3_UML.md#b012) | нет |
| [T.ProfileChord](#t-profilechord) | 4 | [B013](DEV3_UML.md#b013) | нет |
| [T.AffineMap](#t-affinemap) | 4 | [B021](DEV3_UML.md#b021) | нет |
| [T.PairedMap](#t-pairedmap) | 4 | [B024](DEV3_UML.md#b024) | нет |
| [T.CheckedInterval](#t-checkedinterval) | 4 | [B025](DEV3_UML.md#b025) | нет |
| [T.PositiveRoot](#t-positiveroot) | 4 | [B026](DEV3_UML.md#b026) | нет |
| [T.BoundaryCompatible](#t-boundarycompatible) | 4 | [B031](DEV3_UML.md#b031) | нет |
| [T.SectionSample](#t-sectionsample) | 4 | [B031](DEV3_UML.md#b031) | нет |
| [T.ExactBlend](#t-exactblend) | 4 | [B031](DEV3_UML.md#b031) | нет |
| [T.UVLinearity](#t-uvlinearity) | 4 | [B053](DEV3_UML.md#b053) | нет |
| [T.DeformSections](#t-deformsections) | 4 | [B055](DEV3_UML.md#b055) | нет |
| [T.FanPose](#t-fanpose) | 4 | [B071](DEV3_UML.md#b071) | нет |
| [T.ComparePoints](#t-comparepoints) | 4 | [B075](DEV3_UML.md#b075) | нет |

## Детализация всех целевых узлов

<a id="root"></a>
### ROOT · L1

**Назначение:** Main geometry lane, independent guide/model lane, local control panels, raw and bypass reserved lanes, status/warnings separate; no common pipeline wrapper.

**Вызовы:** C.DisplayRequest, C.Selective, C.Prepare, C.Size, C.GuideInput, C.EqualChord, C.BuildGuide, C.Margins, C.Mapping, C.Thickness, C.Supports, C.CutPlan, C.Islands, C.Triangulate, C.RestoreSelected, C.ResolveAnchor, C.FinalPosition, C.BoundsDisplay, C.PreviewOutput, T.IndependentDistances, T.LinkedDistances.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B000](DEV3_UML.md#b000) · split: Public sockets and exact allocation order; decode controls near consumers; move display requests before expensive stages; single output with status flags and warning frame. [L7639–7983](../reference/dev3/z_bend.py#L7639-L7983).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `selective:BOOL (Socket_1)`, `origin_anchor:MENU (Socket_53)`, `anchor_offset:VECTOR (Socket_55)`, `axis:MENU (Socket_3)`, `invert:BOOL (Socket_4)`, `mirror_x:BOOL (Socket_5)`, `mirror_y:BOOL (Socket_6)`, `mirror_z:BOOL (Socket_7)`, `angle:ANGLE (Socket_10)`, `length:PAIR (Socket_11)`, `size_mode:MENU (Socket_12)`, `setback:PAIR (Socket_13)`, `radius:PAIR (Socket_14)`, `straight_length:PAIR (Socket_15)`, `profile:FLOAT (Socket_16)`, `segments:INT (Socket_17)`, `optimize:BOOL (Socket_18)`, `curve_depth:DIST (Socket_19)`, `thickness_compensation:PERCENT (Socket_9)`, `thickness_start:PERCENT (Socket_59)`, `thickness_end:PERCENT (Socket_60)`, `thickness_zones:PAIR (Socket_61)`, `thickness_snap:BOOL (Socket_62)`, `thickness_transition:PAIR (Socket_63)`, `bounds_mode:MENU (Socket_21)`, `bounds_min:VECTOR (Socket_22)`, `bounds_max:VECTOR (Socket_23)`, `show_bounds:BOOL (Socket_24)`, `length_mode:MENU (Socket_26)`, `custom_length:DIST (Socket_27)`, `alignment:MENU (Socket_28)`, `placement:DIST (Socket_29)`, `manual:BOOL (Socket_30)`, `width:PERCENT (Socket_31)`, `bias:FLOAT (Socket_32)`, `freeze:PAIR (Socket_34)`, `snap_freeze:BOOL (Socket_35)`, `margins:PAIR (Socket_37)`, `snap_margins:BOOL (Socket_38)`, `support_start:BOOL (Socket_40)`, `support_end:BOOL (Socket_41)`, `support_gap:PAIR (Socket_42)`, `support_placement:MENU (Socket_43)`, `cleanup_cuts:BOOL (Socket_56)`, `triangulate:BOOL (Socket_45)`, `tri_method:MENU (Socket_46)`, `snap_rule:MENU (Socket_48)`, `preview:MENU (Socket_49)`, `only_selective:BOOL (Socket_57)`, `point_size:DIST (Socket_50)`, `realize:BOOL (Socket_51)`; выходы `result:GEO (Socket_52)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×11, IsViewport ×1, JoinGeometry ×3, MenuSwitch ×10, Switch ×25, Warning ×8, NodeSeparateBundle ×2, Math ×6, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B000.R1 ([L7706–7715](../reference/dev3/z_bend.py#L7706-L7715)), B000.R2 ([L7718–7761](../reference/dev3/z_bend.py#L7718-L7761)), B000.R3 ([L7783–7808](../reference/dev3/z_bend.py#L7783-L7808)), B000.R4 ([L7832–7866](../reference/dev3/z_bend.py#L7832-L7866)), B000.R7 ([L7916–7928](../reference/dev3/z_bend.py#L7916-L7928)), B000.R8 ([L7929–7936](../reference/dev3/z_bend.py#L7929-L7936)).

- [B035](DEV3_UML.md#b035) · split: Remove transport wrapper; explicit producers plus root transaction recovery and CutChecks Bundle. Distinguish flat/slice/bend/planar valid flags. [L4853–4980](../reference/dev3/z_bend.py#L4853-L4980).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `guide:GEO (Socket_1)`, `guide_valid:BOOL (Socket_2)`, `angle:ANGLE (Socket_3)`, `depth:DIST (Socket_4)`, `optimize:BOOL (Socket_5)`, `start:BOOL (Socket_6)`, `end:BOOL (Socket_7)`, `g0:FLOAT (Socket_8)`, `g1:FLOAT (Socket_9)`, `placement:INT (Socket_10)`, `map:BUNDLE (Socket_11)`, `collect:BOOL (Socket_12)`, `cleanup:BOOL (Socket_13)`, `section_table:GEO (Socket_14)`, `sections_valid:BOOL (Socket_15)`; выходы `mesh:GEO (Socket_16)`, `sliced:GEO (Socket_17)`, `flat:GEO (Socket_18)`, `checks:BUNDLE (Socket_19)`, `cutters:GEO (Socket_20)`, `preview_flat_valid:BOOL (Socket_21)`, `preview_slicing_valid:BOOL (Socket_22)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Switch ×1, NodeCombineBundle ×1, NodeSeparateBundle ×1.
  - Repeat: нет.
  - Сопоставляемые области: B035.R1 ([L4894–4944](../reference/dev3/z_bend.py#L4894-L4944)).

<a id="c-displayrequest"></a>
### C.DisplayRequest · L2

**Назначение:** Preview/Show Bounds/Is Viewport -> request flags only; no mesh input. Gate expensive stages using actual demand; prove native lazy behavior.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B000](DEV3_UML.md#b000) · split: Public sockets and exact allocation order; decode controls near consumers; move display requests before expensive stages; single output with status flags and warning frame. [L7639–7983](../reference/dev3/z_bend.py#L7639-L7983).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `selective:BOOL (Socket_1)`, `origin_anchor:MENU (Socket_53)`, `anchor_offset:VECTOR (Socket_55)`, `axis:MENU (Socket_3)`, `invert:BOOL (Socket_4)`, `mirror_x:BOOL (Socket_5)`, `mirror_y:BOOL (Socket_6)`, `mirror_z:BOOL (Socket_7)`, `angle:ANGLE (Socket_10)`, `length:PAIR (Socket_11)`, `size_mode:MENU (Socket_12)`, `setback:PAIR (Socket_13)`, `radius:PAIR (Socket_14)`, `straight_length:PAIR (Socket_15)`, `profile:FLOAT (Socket_16)`, `segments:INT (Socket_17)`, `optimize:BOOL (Socket_18)`, `curve_depth:DIST (Socket_19)`, `thickness_compensation:PERCENT (Socket_9)`, `thickness_start:PERCENT (Socket_59)`, `thickness_end:PERCENT (Socket_60)`, `thickness_zones:PAIR (Socket_61)`, `thickness_snap:BOOL (Socket_62)`, `thickness_transition:PAIR (Socket_63)`, `bounds_mode:MENU (Socket_21)`, `bounds_min:VECTOR (Socket_22)`, `bounds_max:VECTOR (Socket_23)`, `show_bounds:BOOL (Socket_24)`, `length_mode:MENU (Socket_26)`, `custom_length:DIST (Socket_27)`, `alignment:MENU (Socket_28)`, `placement:DIST (Socket_29)`, `manual:BOOL (Socket_30)`, `width:PERCENT (Socket_31)`, `bias:FLOAT (Socket_32)`, `freeze:PAIR (Socket_34)`, `snap_freeze:BOOL (Socket_35)`, `margins:PAIR (Socket_37)`, `snap_margins:BOOL (Socket_38)`, `support_start:BOOL (Socket_40)`, `support_end:BOOL (Socket_41)`, `support_gap:PAIR (Socket_42)`, `support_placement:MENU (Socket_43)`, `cleanup_cuts:BOOL (Socket_56)`, `triangulate:BOOL (Socket_45)`, `tri_method:MENU (Socket_46)`, `snap_rule:MENU (Socket_48)`, `preview:MENU (Socket_49)`, `only_selective:BOOL (Socket_57)`, `point_size:DIST (Socket_50)`, `realize:BOOL (Socket_51)`; выходы `result:GEO (Socket_52)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×11, IsViewport ×1, JoinGeometry ×3, MenuSwitch ×10, Switch ×25, Warning ×8, NodeSeparateBundle ×2, Math ×6, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B000.R6 ([L7891–7915](../reference/dev3/z_bend.py#L7891-L7915)), B000.R7 ([L7916–7928](../reference/dev3/z_bend.py#L7916-L7928)), B000.R8 ([L7929–7936](../reference/dev3/z_bend.py#L7929-L7936)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B000 ROOT"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="c-selective"></a>
### C.Selective · L2

**Назначение:** Raw and mask -> selected, unchanged bypass, has_faces. Manual output order: selected central, bypass bottom.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B003](DEV3_UML.md#b003) · retain: Separate selected FACE surface and unchanged bypass including loose/nonmesh; preserve optional Realize and all-false contract. [L702–752](../reference/dev3/z_bend.py#L702-L752).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `mask:BOOL (Socket_1)`, `realize:BOOL (Socket_2)`; выходы `selected:GEO (Socket_3)`, `bypass:GEO (Socket_4)`, `has_faces:BOOL (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×7, AttributeDomainSize ×1, CaptureAttribute ×2, DeleteGeometry ×5, InputMeshEdgeNeighbors ×1, InputMeshVertexNeighbors ×1, JoinGeometry ×1, RealizeInstances ×1, SeparateComponents ×1, SeparateGeometry ×1, Switch ×2.
  - Repeat: нет.
  - Сопоставляемые области: B003.R1 ([L706–716](../reference/dev3/z_bend.py#L706-L716)), B003.R2 ([L717–734](../reference/dev3/z_bend.py#L717-L734)), B003.R3 ([L735–746](../reference/dev3/z_bend.py#L735-L746)), B003.R4 ([L748](../reference/dev3/z_bend.py#L748)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Realize when requested · L706–716 · 8"]
 R2["Former face edges now unused · L717–734 · 8"]
 R3["Former surface points now unused · L735–746 · 8"]
 R4["Empty selection exact bypass · L748–748 · 1"]
 R1 -->|6| R2
 R1 -->|6| R3
 R1 -->|1| R4
 R2 -->|3| R3
 R3 -->|2| R4
 R3 -->|2| O
 R4 -->|1| O
 I -->|3| R1
 I -->|1| R2
 I -->|1| R3
```

<a id="c-prepare"></a>
### C.Prepare · L2

**Назначение:** Selected and controls -> working mesh, actual/design/effective bounds. Manual raw is not an input.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B004](DEV3_UML.md#b004) · retain: Transform only selected geometry; actual, design and effective bounds are different artifacts. [L771–802](../reference/dev3/z_bend.py#L771-L802).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `axis:INT (Socket_1)`, `mx:BOOL (Socket_2)`, `my:BOOL (Socket_3)`, `mz:BOOL (Socket_4)`, `custom:BOOL (Socket_5)`, `min:VECTOR (Socket_6)`, `max:VECTOR (Socket_7)`; выходы `geo_out:GEO (Socket_8)`, `actual_min:VECTOR (Socket_9)`, `actual_max:VECTOR (Socket_10)`, `design_min:VECTOR (Socket_11)`, `design_max:VECTOR (Socket_12)`, `eff_min:VECTOR (Socket_13)`, `eff_max:VECTOR (Socket_14)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×5, BoundBox ×1, FlipFaces ×1, InputPosition ×1, SetPosition ×1, Switch ×13, CombineXYZ ×7, Math ×15, SeparateXYZ ×5, VectorMath ×1.
  - Repeat: нет.
  - Сопоставляемые области: B004.R1 ([L777–780](../reference/dev3/z_bend.py#L777-L780)), B004.R2 ([L781](../reference/dev3/z_bend.py#L781)), B004.R3 ([L782–788](../reference/dev3/z_bend.py#L782-L788)), B004.R4 ([L789–792](../reference/dev3/z_bend.py#L789-L792)), B004.R5 ([L795–796](../reference/dev3/z_bend.py#L795-L796)), B004.R6 ([L797–799](../reference/dev3/z_bend.py#L797-L799)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Position · L777–780 · 8"]
 R2["pos=axis_coordinates(g,mirrored,i  axis  ) · L781–781 · 10"]
 R3["To working coordinates · L782–788 · 9"]
 R4["Order upper · L789–792 · 8"]
 R5["Zero span  · L795–796 · 9"]
 R6["Effective upper  · L797–799 · 8"]
 R1 -->|2| R2
 R1 -->|1| R3
 R2 -->|1| R3
 R3 -->|9| R4
 R3 -->|3| O
 R4 -->|12| R5
 R4 -->|6| R6
 R4 -->|2| O
 R5 -->|6| R6
 R6 -->|2| O
 I -->|6| R1
 I -->|2| R2
 I -->|3| R3
 I -->|2| R4
```

<a id="c-size"></a>
### C.Size · L2

**Назначение:** Decoded pairs and size mode -> s0/s1; local panel inputs.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B005](DEV3_UML.md#b005) · retain: Size mode decoding, setbacks, validity and unchanged units. [L932–975](../reference/dev3/z_bend.py#L932-L975).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `a0:DIST (Socket_2)`, `a1:DIST (Socket_3)`, `r0:DIST (Socket_4)`, `r1:DIST (Socket_5)`, `h0:DIST (Socket_6)`, `h1:DIST (Socket_7)`, `mode:INT (Socket_8)`, `angle:ANGLE (Socket_9)`; выходы `s0:DIST (Socket_10)`, `s1:DIST (Socket_11)`.
  - Нативные типы исходной реализации: Compare ×11, Switch ×16, Math ×20.
  - Repeat: нет.
  - Сопоставляемые области: B005.R1 ([L940–946](../reference/dev3/z_bend.py#L940-L946)), B005.R2 ([L947–953](../reference/dev3/z_bend.py#L947-L953)), B005.R3 ([L957–962](../reference/dev3/z_bend.py#L957-L962)), B005.R4 ([L963–966](../reference/dev3/z_bend.py#L963-L966)), B005.R5 ([L967–969](../reference/dev3/z_bend.py#L967-L969)), B005.R6 ([L970–971](../reference/dev3/z_bend.py#L970-L971)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Abs Angle · L940–946 · 9"]
 R2["Shorter Length · L947–953 · 8"]
 R3["Setback symmetric cap  · L957–962 · 8"]
 R4["Radius cap times cosine  · L963–966 · 8"]
 R5["Zero radius exactly zero  · L967–969 · 10"]
 R6["Select Straight Length  · L970–971 · 4"]
 R1 -->|2| R3
 R1 -->|4| R4
 R2 -->|12| R3
 R2 -->|2| R5
 R2 -->|4| R6
 R3 -->|8| R4
 R3 -->|4| R5
 R4 -->|2| R5
 R5 -->|6| R6
 R6 -->|2| O
 I -->|1| R1
 I -->|12| R2
 I -->|8| R3
 I -->|4| R5
```

<a id="c-guideinput"></a>
### C.GuideInput · L2

**Назначение:** Canonical topology, supported regular scope and normalized solver input; raw guide controls still available to exact case. Keep two native calls only if sharing safe.

**Вызовы:** F.FivePointSeed, F.NativeBevelTopology.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Size and guide controls] --> S[Five Point Seed]
 S --> B[Native Bevel Topology]
 I --> Q[Regular scope and normalize]
 B --> T[Canonical table and curve]
 Q --> T
 Q --> O[Normalized a b angle p N and guards]
 T --> O
```

- [B007](DEV3_UML.md#b007) · split: Separate canonical table and normalized solver input from final coordinate restoration; retain support checks, exact endpoints and signed profile. [L1516–1590](../reference/dev3/z_bend.py#L1516-L1590).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`; выходы `curve:GEO (Socket_7)`, `candidate:GEO (Socket_8)`, `supported:BOOL (Socket_9)`, `valid:BOOL (Socket_10)`, `spread:FLOAT (Socket_11)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×16, CurveToMesh ×1, InputIndex ×1, InputNamedAttribute ×1, SampleIndex ×1, SetPosition ×1, Switch ×10, CombineXYZ ×4, Math ×14, VectorMath ×15.
  - Repeat: нет.
  - Сопоставляемые области: B007.R1 ([L1525–1529](../reference/dev3/z_bend.py#L1525-L1529)), B007.R2 ([L1530–1538](../reference/dev3/z_bend.py#L1530-L1538)), B007.R3 ([L1539–1547](../reference/dev3/z_bend.py#L1539-L1547)).

<a id="c-equalchord"></a>
### C.EqualChord · L2

**Назначение:** Canonical table, a/b/angle/p/N -> converged table, valid, spread; nested native repeats retained; gate regular branch.

**Вызовы:** F.ChordMeasure, F.PCR.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Canonical table and normalized params] --> M[Initial Chord Measure]
 M --> N[Native Newton Repeat]
 N --> P[PCR Solve]
 P --> B[Native Backtracking Repeat]
 B --> M2[Measure candidate]
 M2 --> A[Accept improvement or retain state]
 A --> N
 N --> F[Final exact Chord Measure]
 F --> O[Converged table valid spread]
```

- [B010](DEV3_UML.md#b010) · promote: Newton and backtracking Repeat in one dedicated component; keep convergence, last candidate and all six calls. [L1435–1515](../reference/dev3/z_bend.py#L1435-L1515).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`, `segments:INT (Socket_5)`; выходы `geo_out:GEO (Socket_6)`, `valid:BOOL (Socket_7)`, `spread:FLOAT (Socket_8)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×6, InputIndex ×1, InputNamedAttribute ×4, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×6, StoreNamedAttribute ×4, Switch ×8, CombineXYZ ×1, Math ×23, VectorMath ×4.
  - Repeat: Newton iteration input ↔ Newton iteration output @ L1466; Backtracking search input ↔ Backtracking search output @ L1483.
  - Сопоставляемые области: B010.R1 ([L1444–1450](../reference/dev3/z_bend.py#L1444-L1450)), B010.R2 ([L1451–1462](../reference/dev3/z_bend.py#L1451-L1462)), B010.R3 ([L1463–1473](../reference/dev3/z_bend.py#L1463-L1473)), B010.R4 ([L1474–1483](../reference/dev3/z_bend.py#L1474-L1483)), B010.R5 ([L1484–1490](../reference/dev3/z_bend.py#L1484-L1490)), B010.R6 ([L1491–1496](../reference/dev3/z_bend.py#L1491-L1496)), B010.R7 ([L1497–1508](../reference/dev3/z_bend.py#L1497-L1508)), B010.R8 ([L1509–1511](../reference/dev3/z_bend.py#L1509-L1511)).

<a id="c-buildguide"></a>
### C.BuildGuide · L2

**Назначение:** Regular and exact candidate fork -> original scope choice -> station reduction -> initial bent/flat/curve/valid/length.

**Вызовы:** F.FinishRegular, F.ExactProfile, F.StationPair.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Original guide controls and canonical topology] --> R[Finish Regular]
 S[Solved table and guards] --> R
 I --> E[Exact Profile]
 R --> Q[Original exact or regular scope selection]
 E --> Q
 Q --> P[Station Pair]
 P --> O[Initial bent flat curve length valid]
```

- [B006](DEV3_UML.md#b006) · merge_frame: Choose regular or exact mathematical guide by original scope; reduce semantic stations, not fallback substitution. [L1782–1803](../reference/dev3/z_bend.py#L1782-L1803).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`; выходы `bent:GEO (Socket_7)`, `flat:GEO (Socket_8)`, `curve:GEO (Socket_9)`, `valid:BOOL (Socket_10)`, `length:DIST (Socket_11)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Compare ×5, Switch ×6.
  - Repeat: нет.
  - Сопоставляемые области: B006.R1 ([L1787–1795](../reference/dev3/z_bend.py#L1787-L1795)), B006.R2 ([L1796–1798](../reference/dev3/z_bend.py#L1796-L1798)).

<a id="c-margins"></a>
### C.Margins · L2

**Назначение:** Before guides and controls -> adjusted pair, length, valid, diagnostics. Rank before rebuild.

**Вызовы:** F.RankMargins.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Before guides and margin controls] --> R[Resolve limits and active sides]
 R --> S[Rank Margins]
 R --> B[Rebuild without snap]
 S --> C[Choose represented pair]
 B --> C
 C --> D[Reconstruct actual guides]
 D --> O[Adjusted bent flat length validity]
```

- [B017](DEV3_UML.md#b017) · retain: Local request/limits, rank, geometry reconstruction and validity frames; not a new shape algorithm. [L2034–2189](../reference/dev3/z_bend.py#L2034-L2189).
  - Контракт источника: входы `before_bent:GEO (Socket_0)`, `before_flat:GEO (Socket_1)`, `before_valid:BOOL (Socket_2)`, `before_length:DIST (Socket_3)`, `m0:DIST (Socket_4)`, `m1:DIST (Socket_5)`, `snap:BOOL (Socket_6)`, `rule:INT (Socket_7)`; выходы `bent:GEO (Socket_8)`, `flat:GEO (Socket_9)`, `length:DIST (Socket_10)`, `valid:BOOL (Socket_11)`, `supported:BOOL (Socket_12)`, `m0_out:DIST (Socket_13)`, `m1_out:DIST (Socket_14)`, `snap_found:BOOL (Socket_15)`, `violations:INT (Socket_16)`, `sym_grid:BOOL (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×57, Compare ×61, AttributeDomainSize ×1, AttributeStatistic ×9, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, MeshLine ×1, SampleIndex ×20, SetPosition ×2, StoreNamedAttribute ×3, Switch ×44, CombineXYZ ×1, Math ×64, VectorMath ×15.
  - Repeat: нет.
  - Сопоставляемые области: B017.R1 ([L2056–2067](../reference/dev3/z_bend.py#L2056-L2067)), B017.R2 ([L2068–2088](../reference/dev3/z_bend.py#L2068-L2088)), B017.R3 ([L2089–2097](../reference/dev3/z_bend.py#L2089-L2097)), B017.R4 ([L2116](../reference/dev3/z_bend.py#L2116)), B017.R5 ([L2117–2143](../reference/dev3/z_bend.py#L2117-L2143)), B017.R6 ([L2144–2153](../reference/dev3/z_bend.py#L2144-L2153)), B017.R7 ([L2156–2173](../reference/dev3/z_bend.py#L2156-L2173)), B017.R8 ([L2174–2184](../reference/dev3/z_bend.py#L2174-L2184)).

<a id="c-mapping"></a>
### C.Mapping · L2

**Назначение:** Four demand-driven candidate regions, choose exact map Bundle. Preserve distinct request instances and contract types.

**Вызовы:** F.AutoMap, F.FixedAllocation, F.RankFit, F.RankExterior, T.CheckedInterval, T.PositiveRoot.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Adjusted guide effective bounds and controls] --> A[Automatic request]
 I --> B[Manual unsnapped request]
 I --> F[Fit Snap request]
 I --> E[Exterior Snap request]
 A --> B
 B --> R[Checked intervals and positive roots]
 R --> FA[Fixed Allocation]
 F --> F1[AutoMap distinct request]
 F1 --> F2[Rank Fit]
 F2 --> FF[Fixed Allocation]
 E --> E1[AutoMap distinct request]
 E1 --> E2[Rank Exterior]
 E2 --> EF[Fixed Allocation]
 A --> S[Original mode and valid choice]
 FA --> S
 FF --> S
 EF --> S
 S --> O[Map Bundle: knots stations valid]
```

- [B019](DEV3_UML.md#b019) · merge_frame: Four original automatic/manual/Fit/Exterior routes; same selector and map Bundle; no eager alternative evaluation. [L7325–7361](../reference/dev3/z_bend.py#L7325-L7361).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:DIST (Socket_4)`, `b:DIST (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `snap:BOOL (Socket_12)`, `rule:INT (Socket_13)`, `manual:BOOL (Socket_14)`, `width:PERCENT (Socket_15)`, `bias:FLOAT (Socket_16)`; выходы `map:BUNDLE (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×3, Switch ×3, NodeCombineBundle ×4.
  - Repeat: нет.
  - Сопоставляемые области: B019.R1 ([L7342–7352](../reference/dev3/z_bend.py#L7342-L7352)), B019.R2 ([L7353–7358](../reference/dev3/z_bend.py#L7353-L7358)).

- [B022](DEV3_UML.md#b022) · merge_frame: Unsnapped manual search and analytic allocation cases; sibling calls to FixedAllocation, CheckedInterval and PositiveRoot; preserve all 13 calls. [L2531–2668](../reference/dev3/z_bend.py#L2531-L2668).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `auto_valid:BOOL (Socket_1)`, `a:FLOAT (Socket_2)`, `b:FLOAT (Socket_3)`, `q:FLOAT (Socket_4)`, `r:FLOAT (Socket_5)`, `target_length:FLOAT (Socket_6)`, `f0:FLOAT (Socket_7)`, `f1:FLOAT (Socket_8)`, `fit:BOOL (Socket_9)`, `anchor:FLOAT (Socket_10)`, `width:FLOAT (Socket_11)`, `bias:FLOAT (Socket_12)`; выходы `knots:GEO (Socket_13)`, `stations:GEO (Socket_14)`, `valid:BOOL (Socket_15)`, `supported:BOOL (Socket_16)`, `width_ok:BOOL (Socket_17)`, `q_out:FLOAT (Socket_18)`, `r_out:FLOAT (Socket_19)`.
  - Нативные типы исходной реализации: BooleanMath ×62, Compare ×56, AttributeStatistic ×2, InputNamedAttribute ×2, Switch ×30, Math ×83.
  - Repeat: нет.
  - Сопоставляемые области: B022.R1 ([L2560–2582](../reference/dev3/z_bend.py#L2560-L2582)), B022.R2 ([L2583–2591](../reference/dev3/z_bend.py#L2583-L2591)), B022.R3 ([L2592–2599](../reference/dev3/z_bend.py#L2592-L2599)), B022.R4 ([L2600–2625](../reference/dev3/z_bend.py#L2600-L2625)), B022.R5 ([L2626–2634](../reference/dev3/z_bend.py#L2626-L2634)), B022.R6 ([L2636–2642](../reference/dev3/z_bend.py#L2636-L2642)), B022.R7 ([L2643–2652](../reference/dev3/z_bend.py#L2643-L2652)), B022.R8 ([L2653–2664](../reference/dev3/z_bend.py#L2653-L2664)).

- [B027](DEV3_UML.md#b027) · merge_frame: Fit joint Snap branch: actual AutoMap request, RankFit and FixedAllocation; keep represented and width flags. [L2669–2740](../reference/dev3/z_bend.py#L2669-L2740).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `f0:DIST (Socket_7)`, `f1:DIST (Socket_8)`, `snap:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `manual:BOOL (Socket_11)`, `width:FLOAT (Socket_12)`, `bias:FLOAT (Socket_13)`; выходы `knots:GEO (Socket_14)`, `stations:GEO (Socket_15)`, `valid:BOOL (Socket_16)`, `supported:BOOL (Socket_17)`, `found:BOOL (Socket_18)`, `f0_out:FLOAT (Socket_19)`, `f1_out:FLOAT (Socket_20)`, `u:FLOAT (Socket_21)`, `v:FLOAT (Socket_22)`, `violations:INT (Socket_23)`, `sym_grid:BOOL (Socket_24)`, `represented:BOOL (Socket_25)`, `width_ok:BOOL (Socket_26)`.
  - Нативные типы исходной реализации: BooleanMath ×16, Compare ×16, AttributeDomainSize ×1, AttributeStatistic ×2, InputNamedAttribute ×2, Switch ×2, Math ×16.
  - Repeat: нет.
  - Сопоставляемые области: B027.R1 ([L2696–2701](../reference/dev3/z_bend.py#L2696-L2701)), B027.R2 ([L2704–2709](../reference/dev3/z_bend.py#L2704-L2709)), B027.R3 ([L2710–2713](../reference/dev3/z_bend.py#L2710-L2713)), B027.R4 ([L2714–2722](../reference/dev3/z_bend.py#L2714-L2722)), B027.R5 ([L2723–2724](../reference/dev3/z_bend.py#L2723-L2724)), B027.R6 ([L2725–2731](../reference/dev3/z_bend.py#L2725-L2731)), B027.R7 ([L2732–2733](../reference/dev3/z_bend.py#L2732-L2733)).

- [B029](DEV3_UML.md#b029) · merge_frame: Exterior joint Snap branch, distinct automatic input and rank, fixed allocation and witness. [L2741–2866](../reference/dev3/z_bend.py#L2741-L2866).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `snap:BOOL (Socket_12)`, `rule:INT (Socket_13)`, `manual:BOOL (Socket_14)`, `width:FLOAT (Socket_15)`, `bias:FLOAT (Socket_16)`; выходы `knots:GEO (Socket_17)`, `stations:GEO (Socket_18)`, `valid:BOOL (Socket_19)`, `supported:BOOL (Socket_20)`, `found:BOOL (Socket_21)`, `q:FLOAT (Socket_22)`, `r:FLOAT (Socket_23)`, `anchor:FLOAT (Socket_24)`, `f0_out:FLOAT (Socket_25)`, `f1_out:FLOAT (Socket_26)`, `u:FLOAT (Socket_27)`, `v:FLOAT (Socket_28)`, `violations:INT (Socket_29)`, `sym_grid:BOOL (Socket_30)`, `represented:BOOL (Socket_31)`, `width_ok:BOOL (Socket_32)`, `unsnapped:BOOL (Socket_33)`, `neutral_interior:BOOL (Socket_34)`, `witness:BOOL (Socket_35)`.
  - Нативные типы исходной реализации: BooleanMath ×52, Compare ×32, AttributeDomainSize ×1, AttributeStatistic ×3, InputNamedAttribute ×4, Switch ×11, Math ×24.
  - Repeat: нет.
  - Сопоставляемые области: B029.R1 ([L2773–2784](../reference/dev3/z_bend.py#L2773-L2784)), B029.R2 ([L2785–2794](../reference/dev3/z_bend.py#L2785-L2794)), B029.R3 ([L2795–2813](../reference/dev3/z_bend.py#L2795-L2813)), B029.R4 ([L2814–2822](../reference/dev3/z_bend.py#L2814-L2822)), B029.R5 ([L2823–2826](../reference/dev3/z_bend.py#L2823-L2826)), B029.R6 ([L2827–2840](../reference/dev3/z_bend.py#L2827-L2840)), B029.R7 ([L2841–2854](../reference/dev3/z_bend.py#L2841-L2854)), B029.R8 ([L2855–2859](../reference/dev3/z_bend.py#L2855-L2859)).

<a id="c-thickness"></a>
### C.Thickness · L2

**Назначение:** Main table and limits, ordered boundary records, pairwise compatibility, augmented stations, section sample/side blend; retain original knots and exact Main fallback.

**Вызовы:** F.SectionTable, F.SnapCenters, F.ResolveBoundary, F.EndRegion, T.BoundaryCompatible, T.SectionSample.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Guide and original map] --> M[Main section table]
 I --> L[Zone limits and Snap Centers]
 I --> A[Offset section table]
 I --> U[Uniform section table]
 L --> B[Four ResolveBoundary calls]
 B --> D[Compare six pairs in order]
 B --> K[Preserve original rows and tags]
 D --> K
 K --> S[Ordered augmented stations]
 M --> E[Sample Main Offset Uniform]
 A --> E
 U --> E
 S --> E
 E --> LS[Resolve Start region]
 E --> RS[Resolve End region]
 L --> LS
 L --> RS
 LS --> Q[Start then End blend]
 RS --> Q
 E --> Q
 Q --> V[Guard safe active zones]
 D --> V
 M --> V
 I --> V
 V --> O[Augmented map or original and exact Main fallback]
```

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: B031.R1 ([L4101–4131](../reference/dev3/z_bend.py#L4101-L4131)), B031.R2 ([L4132–4138](../reference/dev3/z_bend.py#L4132-L4138)), B031.R3 ([L4139–4149](../reference/dev3/z_bend.py#L4139-L4149)), B031.R4 ([L4150–4159](../reference/dev3/z_bend.py#L4150-L4159)), B031.R5 ([L4160–4170](../reference/dev3/z_bend.py#L4160-L4170)), B031.R6 ([L4204](../reference/dev3/z_bend.py#L4204)), B031.R7 ([L4205](../reference/dev3/z_bend.py#L4205)), B031.R8 ([L4206–4220](../reference/dev3/z_bend.py#L4206-L4220)).

- [B033](DEV3_UML.md#b033) · merge_frame: Zone limit normalization and validation near boundary construction; call F.SnapCenters directly. [L3966–4049](../reference/dev3/z_bend.py#L3966-L4049).
  - Контракт источника: входы `knots:GEO (Socket_0)`, `stations:GEO (Socket_1)`, `main:FLOAT (Socket_2)`, `start:FLOAT (Socket_3)`, `end:FLOAT (Socket_4)`, `z0:DIST (Socket_5)`, `z1:DIST (Socket_6)`, `t0:DIST (Socket_7)`, `t1:DIST (Socket_8)`, `snap:BOOL (Socket_9)`, `rule:INT (Socket_10)`; выходы `active0:BOOL (Socket_11)`, `active1:BOOL (Socket_12)`, `l0:FLOAT (Socket_13)`, `l1:FLOAT (Socket_14)`, `r0:FLOAT (Socket_15)`, `r1:FLOAT (Socket_16)`, `valid:BOOL (Socket_17)`, `limited:BOOL (Socket_18)`, `zero:BOOL (Socket_19)`, `snap_failed:BOOL (Socket_20)`.
  - Нативные типы исходной реализации: BooleanMath ×44, Compare ×40, AttributeDomainSize ×1, InputNamedAttribute ×1, SampleIndex ×2, Switch ×22, Math ×29.
  - Repeat: нет.
  - Сопоставляемые области: B033.R1 ([L3988–4001](../reference/dev3/z_bend.py#L3988-L4001)), B033.R2 ([L4002–4009](../reference/dev3/z_bend.py#L4002-L4009)), B033.R3 ([L4010–4012](../reference/dev3/z_bend.py#L4010-L4012)), B033.R4 ([L4013–4018](../reference/dev3/z_bend.py#L4013-L4018)), B033.R5 ([L4019–4030](../reference/dev3/z_bend.py#L4019-L4030)), B033.R6 ([L4033–4036](../reference/dev3/z_bend.py#L4033-L4036)), B033.R7 ([L4037–4039](../reference/dev3/z_bend.py#L4037-L4039)), B033.R8 ([L4040–4045](../reference/dev3/z_bend.py#L4040-L4045)).

<a id="c-supports"></a>
### C.Supports · L2

**Назначение:** Reference support rows and plane rows, separate validity.

**Вызовы:** F.SupportStations, F.PlanarRows.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Guide map and support controls] --> S[Support Stations]
 S --> D[Split Follow or Planar rows]
 D --> P[Planar Rows]
 D --> O[Follow rows and station validity]
 P --> O2[Plane rows and validity]
```

- [B035](DEV3_UML.md#b035) · split: Remove transport wrapper; explicit producers plus root transaction recovery and CutChecks Bundle. Distinguish flat/slice/bend/planar valid flags. [L4853–4980](../reference/dev3/z_bend.py#L4853-L4980).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `guide:GEO (Socket_1)`, `guide_valid:BOOL (Socket_2)`, `angle:ANGLE (Socket_3)`, `depth:DIST (Socket_4)`, `optimize:BOOL (Socket_5)`, `start:BOOL (Socket_6)`, `end:BOOL (Socket_7)`, `g0:FLOAT (Socket_8)`, `g1:FLOAT (Socket_9)`, `placement:INT (Socket_10)`, `map:BUNDLE (Socket_11)`, `collect:BOOL (Socket_12)`, `cleanup:BOOL (Socket_13)`, `section_table:GEO (Socket_14)`, `sections_valid:BOOL (Socket_15)`; выходы `mesh:GEO (Socket_16)`, `sliced:GEO (Socket_17)`, `flat:GEO (Socket_18)`, `checks:BUNDLE (Socket_19)`, `cutters:GEO (Socket_20)`, `preview_flat_valid:BOOL (Socket_21)`, `preview_slicing_valid:BOOL (Socket_22)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Switch ×1, NodeCombineBundle ×1, NodeSeparateBundle ×1.
  - Repeat: нет.
  - Сопоставляемые области: B035.R1 ([L4894–4944](../reference/dev3/z_bend.py#L4894-L4944)).

- [B036](DEV3_UML.md#b036) · promote: Resolve reference station records, split Follow/Planar mode, planes validity. [L4837–4852](../reference/dev3/z_bend.py#L4837-L4852).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `knots:GEO (Socket_2)`, `mapping_valid:BOOL (Socket_3)`, `start:BOOL (Socket_4)`, `end:BOOL (Socket_5)`, `g0:DIST (Socket_6)`, `g1:DIST (Socket_7)`, `placement:INT (Socket_8)`; выходы `rows:GEO (Socket_9)`, `planes:GEO (Socket_10)`, `valid:BOOL (Socket_11)`, `stations_valid:BOOL (Socket_12)`, `planes_valid:BOOL (Socket_13)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×2, Switch ×2.
  - Repeat: нет.
  - Сопоставляемые области: B036.R1 ([L4844–4846](../reference/dev3/z_bend.py#L4844-L4846)).

<a id="c-cutplan"></a>
### C.CutPlan · L2

**Назначение:** Canonical full-domain plan and Flat Guide wire, exact dedup before filtering islands.

**Вызовы:** F.BasePlan, F.FollowUnion.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Map sections optimize and support rows] --> B[Base Plan]
 B --> U[Follow Union]
 I --> U
 U --> F[Finalize full domain]
 F --> W[Canonical rows and Flat wire]
```

- [B035](DEV3_UML.md#b035) · split: Remove transport wrapper; explicit producers plus root transaction recovery and CutChecks Bundle. Distinguish flat/slice/bend/planar valid flags. [L4853–4980](../reference/dev3/z_bend.py#L4853-L4980).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `guide:GEO (Socket_1)`, `guide_valid:BOOL (Socket_2)`, `angle:ANGLE (Socket_3)`, `depth:DIST (Socket_4)`, `optimize:BOOL (Socket_5)`, `start:BOOL (Socket_6)`, `end:BOOL (Socket_7)`, `g0:FLOAT (Socket_8)`, `g1:FLOAT (Socket_9)`, `placement:INT (Socket_10)`, `map:BUNDLE (Socket_11)`, `collect:BOOL (Socket_12)`, `cleanup:BOOL (Socket_13)`, `section_table:GEO (Socket_14)`, `sections_valid:BOOL (Socket_15)`; выходы `mesh:GEO (Socket_16)`, `sliced:GEO (Socket_17)`, `flat:GEO (Socket_18)`, `checks:BUNDLE (Socket_19)`, `cutters:GEO (Socket_20)`, `preview_flat_valid:BOOL (Socket_21)`, `preview_slicing_valid:BOOL (Socket_22)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Switch ×1, NodeCombineBundle ×1, NodeSeparateBundle ×1.
  - Repeat: нет.
  - Сопоставляемые области: B035.R1 ([L4894–4944](../reference/dev3/z_bend.py#L4894-L4944)).

- [B039](DEV3_UML.md#b039) · promote: Finalize complete domain rows and wire once, before island filtering; consume BasePlan and FollowUnion as siblings. [L4660–4704](../reference/dev3/z_bend.py#L4660-L4704).
  - Контракт источника: входы `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `optimize:BOOL (Socket_4)`, `support_rows:GEO (Socket_5)`, `support_valid:BOOL (Socket_6)`; выходы `rows:GEO (Socket_7)`, `wire:GEO (Socket_8)`, `valid:BOOL (Socket_9)`.
  - Нативные типы исходной реализации: BooleanMath ×3, Compare ×4, AttributeDomainSize ×1, AttributeStatistic ×1, InputIndex ×1, InputNamedAttribute ×6, InputPosition ×1, MeshLine ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×5, Switch ×3, Math ×1.
  - Repeat: нет.
  - Сопоставляемые области: B039.R1 ([L4672–4683](../reference/dev3/z_bend.py#L4672-L4683)), B039.R2 ([L4684–4690](../reference/dev3/z_bend.py#L4684-L4690)), B039.R3 ([L4691–4697](../reference/dev3/z_bend.py#L4691-L4697)), B039.R4 ([L4698–4700](../reference/dev3/z_bend.py#L4698-L4700)).

- [B040](DEV3_UML.md#b040) · merge_frame: Remove two-call wrapper; preserve base plan then Follow union and flags. [L4646–4659](../reference/dev3/z_bend.py#L4646-L4659).
  - Контракт источника: входы `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`, `optimize:BOOL (Socket_6)`, `support_rows:GEO (Socket_7)`, `support_valid:BOOL (Socket_8)`; выходы `plan:GEO (Socket_9)`, `valid:BOOL (Socket_10)`.
  - Нативные типы исходной реализации: Group calls only.
  - Repeat: нет.
  - Сопоставляемые области: B040.R1 ([L4653–4654](../reference/dev3/z_bend.py#L4653-L4654)).

<a id="c-islands"></a>
### C.Islands · L2

**Назначение:** Native Original Islands Repeat: filter plan -> chosen legacy/peel nested Repeat -> deform -> planar nested Repeat -> accumulate transaction. Manual region boundaries, automatic local routing inside.

**Вызовы:** F.FilterPlan, F.XCut, F.XBirth, F.ClassifySlice, F.ClassifyPlanar, F.CleanupCertified, F.SeamAgreement, T.PairedMap, T.DeformSections, F.PlanarCut, F.PlanarBirth.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Prepared mesh finalized rows sections planes] --> R[Original islands Repeat]
 R --> F[Filter canonical plan]
 F --> C{Cleanup mode}
 C --> L[Legacy ordered X Repeat]
 C --> P[Ascending peel Repeat]
 L --> X1[XCut]
 P --> X2[XCut]
 X2 --> B[XBirth]
 B --> CL[Classify left and right]
 CL --> CC[CleanupCertified each half]
 CC --> A[SeamAgreement and original fallback]
 A --> P
 X1 --> L
 L --> J[Complete sliced island]
 P --> J
 J --> D[PairedMap then DeformSections]
 D --> K[Complete bend checkpoint]
 K --> PR[Planar support Repeat]
 PR --> PC[PlanarCut]
 PC --> PB[PlanarBirth and classify]
 PB --> CQ[CleanupCertified]
 CQ --> PR
 PR --> Z[Commit whole island transaction]
 K --> Z
 Z --> R
 R --> O[Cut cutters complete bend final mesh validity]
```

- [B035](DEV3_UML.md#b035) · split: Remove transport wrapper; explicit producers plus root transaction recovery and CutChecks Bundle. Distinguish flat/slice/bend/planar valid flags. [L4853–4980](../reference/dev3/z_bend.py#L4853-L4980).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `guide:GEO (Socket_1)`, `guide_valid:BOOL (Socket_2)`, `angle:ANGLE (Socket_3)`, `depth:DIST (Socket_4)`, `optimize:BOOL (Socket_5)`, `start:BOOL (Socket_6)`, `end:BOOL (Socket_7)`, `g0:FLOAT (Socket_8)`, `g1:FLOAT (Socket_9)`, `placement:INT (Socket_10)`, `map:BUNDLE (Socket_11)`, `collect:BOOL (Socket_12)`, `cleanup:BOOL (Socket_13)`, `section_table:GEO (Socket_14)`, `sections_valid:BOOL (Socket_15)`; выходы `mesh:GEO (Socket_16)`, `sliced:GEO (Socket_17)`, `flat:GEO (Socket_18)`, `checks:BUNDLE (Socket_19)`, `cutters:GEO (Socket_20)`, `preview_flat_valid:BOOL (Socket_21)`, `preview_slicing_valid:BOOL (Socket_22)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Switch ×1, NodeCombineBundle ×1, NodeSeparateBundle ×1.
  - Repeat: нет.
  - Сопоставляемые области: B035.R1 ([L4894–4944](../reference/dev3/z_bend.py#L4894-L4944)).

- [B043](DEV3_UML.md#b043) · promote: One original-island Repeat; filter, cut, deform, optional planar support, accumulate validity/cutters/geometry. [L4735–4828](../reference/dev3/z_bend.py#L4735-L4828).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `rows:GEO (Socket_1)`, `knots:GEO (Socket_2)`, `sections:GEO (Socket_3)`, `valid_in:BOOL (Socket_4)`, `collect:BOOL (Socket_5)`, `cleanup:BOOL (Socket_6)`, `planes:GEO (Socket_7)`, `planes_valid:BOOL (Socket_8)`, `angle:ANGLE (Socket_9)`, `depth:DIST (Socket_10)`; выходы `cut:GEO (Socket_11)`, `valid:BOOL (Socket_12)`, `cutters:GEO (Socket_13)`, `mesh:GEO (Socket_14)`, `final_valid:BOOL (Socket_15)`, `bent:GEO (Socket_16)`, `deform_valid:BOOL (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×2, AttributeDomainSize ×1, BoundBox ×1, DeleteGeometry ×1, InputMeshIsland ×1, InputPosition ×2, JoinGeometry ×4, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×1, SeparateGeometry ×1, StoreNamedAttribute ×1, Switch ×5, SeparateXYZ ×3.
  - Repeat: Original islands input ↔ Original islands output @ L4761.
  - Сопоставляемые области: B043.R1 ([L4757–4777](../reference/dev3/z_bend.py#L4757-L4777)), B043.R2 ([L4778–4792](../reference/dev3/z_bend.py#L4778-L4792)), B043.R3 ([L4793–4804](../reference/dev3/z_bend.py#L4793-L4804)), B043.R4 ([L4806–4814](../reference/dev3/z_bend.py#L4806-L4814)), B043.R5 ([L4816–4825](../reference/dev3/z_bend.py#L4816-L4825)).

- [B045](DEV3_UML.md#b045) · merge_frame: Remove dispatcher tree; retain mode/cleanup switch and both candidate validities inside original island scope. [L3639–3652](../reference/dev3/z_bend.py#L3639-L3652).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`, `cleanup:BOOL (Socket_4)`; выходы `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutters:GEO (Socket_7)`.
  - Нативные типы исходной реализации: Switch ×3.
  - Repeat: нет.
  - Сопоставляемые области: B045.R1 ([L3646–3649](../reference/dev3/z_bend.py#L3646-L3649)).

- [B046](DEV3_UML.md#b046) · inline_repeat: Keep legacy guarded ordered X-cut Repeat as a native region; direct F.XCut calls. [L3653–3803](../reference/dev3/z_bend.py#L3653-L3803).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`; выходы `cut:GEO (Socket_4)`, `valid:BOOL (Socket_5)`, `cutters:GEO (Socket_6)`.
  - Нативные типы исходной реализации: BooleanMath ×5, Compare ×10, AttributeDomainSize ×3, AttributeStatistic ×1, BoundBox ×1, CornersOfFace ×2, DeleteGeometry ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshEdgeNeighbors ×1, InputMeshVertexNeighbors ×1, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SampleNearest ×2, Switch ×9, CombineXYZ ×2, Math ×15, SeparateXYZ ×4.
  - Repeat: Apply each cut in order input ↔ Apply each cut in order output @ L3680.
  - Сопоставляемые области: B046.R1 ([L3671–3695](../reference/dev3/z_bend.py#L3671-L3695)), B046.R2 ([L3696–3706](../reference/dev3/z_bend.py#L3696-L3706)), B046.R3 ([L3707–3744](../reference/dev3/z_bend.py#L3707-L3744)), B046.R4 ([L3745–3750](../reference/dev3/z_bend.py#L3745-L3750)), B046.R5 ([L3751–3768](../reference/dev3/z_bend.py#L3751-L3768)), B046.R6 ([L3769–3772](../reference/dev3/z_bend.py#L3769-L3772)), B046.R7 ([L3773–3782](../reference/dev3/z_bend.py#L3773-L3782)), B046.R8 ([L3790–3794](../reference/dev3/z_bend.py#L3790-L3794)).

- [B048](DEV3_UML.md#b048) · inline_repeat: Keep ascending local peel Repeat; birth, certify both halves, cleanup and seam agreement in same iteration. [L3653–3803](../reference/dev3/z_bend.py#L3653-L3803).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`, `cleanup:BOOL (Socket_4)`; выходы `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutters:GEO (Socket_7)`.
  - Нативные типы исходной реализации: BooleanMath ×7, Compare ×12, AttributeDomainSize ×3, AttributeStatistic ×2, BoundBox ×1, CornersOfFace ×2, DeleteGeometry ×2, FieldAtIndex ×2, GeometryToInstance ×1, InputIndex ×1, InputMeshEdgeNeighbors ×2, InputMeshVertexNeighbors ×1, InputNamedAttribute ×1, InputPosition ×1, JoinGeometry ×3, MergeByDistance ×1, RealizeInstances ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×12, CombineXYZ ×2, Math ×10, SeparateXYZ ×4.
  - Repeat: Apply each cut in order input ↔ Apply each cut in order output @ L3680.
  - Сопоставляемые области: B048.R1 ([L3671–3686](../reference/dev3/z_bend.py#L3671-L3686)), B048.R2 ([L3699–3716](../reference/dev3/z_bend.py#L3699-L3716)), B048.R3 ([L3717–3744](../reference/dev3/z_bend.py#L3717-L3744)), B048.R4 ([L3745–3751](../reference/dev3/z_bend.py#L3745-L3751)), B048.R5 ([L3759–3769](../reference/dev3/z_bend.py#L3759-L3769)), B048.R6 ([L3770–3779](../reference/dev3/z_bend.py#L3770-L3779)), B048.R7 ([L3780–3789](../reference/dev3/z_bend.py#L3780-L3789)), B048.R8 ([L3790–3794](../reference/dev3/z_bend.py#L3790-L3794)).

- [B050](DEV3_UML.md#b050) · merge_frame: Peel pair frame inside current X Repeat: classify/clean both halves, compare seams, preserve fallback and removed count. [L3578–3638](../reference/dev3/z_bend.py#L3578-L3638).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `plan:GEO (Socket_2)`, `x:FLOAT (Socket_3)`, `step:INT (Socket_4)`; выходы `left:GEO (Socket_5)`, `right:GEO (Socket_6)`, `valid:BOOL (Socket_7)`, `removed:INT (Socket_8)`.
  - Нативные типы исходной реализации: BooleanMath ×5, Compare ×9, AttributeDomainSize ×4, AttributeStatistic ×2, CornersOfFace ×1, EdgesOfVertex ×2, FieldAtIndex ×3, InputIndex ×2, InputMeshVertexNeighbors ×1, InputNamedAttribute ×3, InputPosition ×1, SeparateGeometry ×1, Switch ×5, Math ×5, SeparateXYZ ×1.
  - Repeat: нет.
  - Сопоставляемые области: B050.R1 ([L3589–3595](../reference/dev3/z_bend.py#L3589-L3595)), B050.R2 ([L3596–3601](../reference/dev3/z_bend.py#L3596-L3601)), B050.R3 ([L3602](../reference/dev3/z_bend.py#L3602)), B050.R4 ([L3603–3622](../reference/dev3/z_bend.py#L3603-L3622)), B050.R5 ([L3623–3633](../reference/dev3/z_bend.py#L3623-L3633)), B050.R6 ([L3634](../reference/dev3/z_bend.py#L3634)).

- [B056](DEV3_UML.md#b056) · inline_repeat: Planar support Repeat remains after complete bend of same original island; separate pre-planar checkpoint, both plane-cut calls and failure rollback. [L4510–4587](../reference/dev3/z_bend.py#L4510-L4587).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `planes:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`, `cleanup:BOOL (Socket_3)`; выходы `mesh:GEO (Socket_4)`, `valid:BOOL (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×4, Compare ×8, AccumulateField ×2, AttributeDomainSize ×1, AttributeStatistic ×2, FaceOfCorner ×1, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×2, SetPosition ×2, StoreNamedAttribute ×3, Switch ×11, CombineXYZ ×2, Math ×1, SeparateXYZ ×2, VectorMath ×2.
  - Repeat: Apply requested shoulder planes input ↔ Apply requested shoulder planes output @ L4532.
  - Сопоставляемые области: B056.R1 ([L4522–4531](../reference/dev3/z_bend.py#L4522-L4531)), B056.R2 ([L4532–4539](../reference/dev3/z_bend.py#L4532-L4539)), B056.R3 ([L4542–4550](../reference/dev3/z_bend.py#L4542-L4550)), B056.R4 ([L4551–4563](../reference/dev3/z_bend.py#L4551-L4563)), B056.R5 ([L4564–4569](../reference/dev3/z_bend.py#L4564-L4569)), B056.R6 ([L4570–4578](../reference/dev3/z_bend.py#L4570-L4578)), B056.R7 ([L4579–4583](../reference/dev3/z_bend.py#L4579-L4583)).

<a id="c-triangulate"></a>
### C.Triangulate · L2

**Назначение:** Reflection and candidate branches; actual emitted geometry and validity; no disabled/Beauty unnecessary symmetric solver.

**Вызовы:** F.Reflection, F.NgonCycles, F.Convex, F.Simple, F.NgonBeauty, F.CommonFeasibility, F.NgonClip, F.NgonFan, F.QuadCycle, F.QuadDiagonals, T.ComparePoints, F.RegularStrip, F.StripComponents, F.StripGraph, F.StripRoots, F.StripParity, F.AlternateTransfer, F.EmitTriangles.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Complete mesh and context] --> R[Actual Reflection]
 I --> E[Native Beauty or disabled route]
 R --> N[Ngon cycles convex simple]
 N --> B[Native BEAUTY witness]
 N --> C[Native CLIP witness]
 N --> F[Native Fan witness]
 B --> FB[Common feasibility]
 C --> FC[Common feasibility]
 F --> FF[Common feasibility]
 FB --> P[Original Ngon selection]
 FC --> P
 FF --> P
 R --> Q[QuadCycle and QuadDiagonals]
 Q --> QP[Quad plan ComparePoints]
 QP --> ST[RegularStrip]
 ST --> SC[StripComponents]
 SC --> SG[StripGraph]
 SG --> SR[StripRoots]
 SR --> SP[StripParity]
 SP --> AT[AlternateTransfer]
 QP --> M[Method and validity]
 AT --> M
 P --> M
 M --> EM[EmitTriangles]
 E --> EM
 EM --> O[Result or original complete mesh and complete flag]
```

- [B060](DEV3_UML.md#b060) · merge_frame: Actual reflection witness, topology selector and final recovery; disabled/Beauty bypass unnecessary planning. [L7298–7324](../reference/dev3/z_bend.py#L7298-L7324).
  - Контракт источника: входы `mesh:GEO (Socket_0)`, `map:BUNDLE (Socket_1)`, `guide:GEO (Socket_2)`, `valid:BOOL (Socket_3)`, `a:DIST (Socket_4)`, `b:DIST (Socket_5)`, `angle:ANGLE (Socket_6)`, `depth:DIST (Socket_7)`, `enabled:BOOL (Socket_8)`, `method:INT (Socket_9)`, `section_table:GEO (Socket_10)`, `sections_valid:BOOL (Socket_11)`; выходы `result:GEO (Socket_12)`, `complete:BOOL (Socket_13)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×1, AttributeDomainSize ×1, Switch ×3, NodeSeparateBundle ×1, Math ×1.
  - Repeat: нет.
  - Сопоставляемые области: B060.R1 ([L7306–7317](../reference/dev3/z_bend.py#L7306-L7317)), B060.R2 ([L7318–7320](../reference/dev3/z_bend.py#L7318-L7320)).

- [B062](DEV3_UML.md#b062) · merge_frame: Capture source FACE witness, choose n-gon/quad/alternate candidates, actual native emission and validity. [L7214–7297](../reference/dev3/z_bend.py#L7214-L7297).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `enabled:BOOL (Socket_2)`, `method:INT (Socket_3)`, `context:BOOL (Socket_4)`, `source_sum:FLOAT (Socket_5)`, `origin:VECTOR (Socket_6)`, `normal:VECTOR (Socket_7)`, `match_tol:FLOAT (Socket_8)`, `plane_tol:FLOAT (Socket_9)`; выходы `mesh:GEO (Socket_10)`, `valid:BOOL (Socket_11)`, `plan:GEO (Socket_12)`.
  - Нативные типы исходной реализации: BooleanMath ×12, Compare ×10, AttributeDomainSize ×2, AttributeStatistic ×3, CaptureAttribute ×1, InputMeshFaceArea ×1, InputMeshFaceNeighbors ×2, StoreNamedAttribute ×1, Switch ×13, Math ×1.
  - Repeat: нет.
  - Сопоставляемые области: B062.R1 ([L7228–7243](../reference/dev3/z_bend.py#L7228-L7243)), B062.R2 ([L7244–7252](../reference/dev3/z_bend.py#L7244-L7252)), B062.R3 ([L7253–7261](../reference/dev3/z_bend.py#L7253-L7261)), B062.R4 ([L7262–7268](../reference/dev3/z_bend.py#L7262-L7268)), B062.R5 ([L7269–7279](../reference/dev3/z_bend.py#L7269-L7279)), B062.R6 ([L7280–7286](../reference/dev3/z_bend.py#L7280-L7286)), B062.R7 ([L7287–7293](../reference/dev3/z_bend.py#L7287-L7293)).

- [B063](DEV3_UML.md#b063) · merge_frame: N-gon candidate orchestration frame, three distinct native triangulation modes, common feasibility queries with original input/candidate order. [L7147–7213](../reference/dev3/z_bend.py#L7147-L7213).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `source_sum:FLOAT (Socket_2)`, `origin:VECTOR (Socket_3)`, `normal:VECTOR (Socket_4)`, `match_tol:FLOAT (Socket_5)`, `plane_tol:FLOAT (Socket_6)`; выходы `mesh:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×7, AttributeStatistic ×4, InputMeshFaceNeighbors ×1, InputNamedAttribute ×5, Switch ×10.
  - Repeat: нет.
  - Сопоставляемые области: B063.R1 ([L7163–7172](../reference/dev3/z_bend.py#L7163-L7172)), B063.R2 ([L7173–7178](../reference/dev3/z_bend.py#L7173-L7178)), B063.R3 ([L7179–7183](../reference/dev3/z_bend.py#L7179-L7183)), B063.R4 ([L7189–7196](../reference/dev3/z_bend.py#L7189-L7196)), B063.R5 ([L7198–7205](../reference/dev3/z_bend.py#L7198-L7205)), B063.R6 ([L7206–7209](../reference/dev3/z_bend.py#L7206-L7209)).

- [B072](DEV3_UML.md#b072) · merge_frame: Quad-plan frame: F.QuadCycle and F.QuadDiagonals sibling calls, ComparePoints leaf, retain original ordering/ties and 21 comparisons. [L6430–6599](../reference/dev3/z_bend.py#L6430-L6599).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `source_sum:FLOAT (Socket_2)`, `origin:VECTOR (Socket_3)`, `normal:VECTOR (Socket_4)`, `match_tol:FLOAT (Socket_5)`, `plane_tol:FLOAT (Socket_6)`; выходы `mesh:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.
  - Нативные типы исходной реализации: BooleanMath ×94, Compare ×25, AttributeStatistic ×2, CornersOfFace ×4, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×8, InputPosition ×1, SampleIndex ×15, StoreNamedAttribute ×2, Switch ×37, Math ×3, VectorMath ×3.
  - Repeat: нет.
  - Сопоставляемые области: B072.R1 ([L6445–6469](../reference/dev3/z_bend.py#L6445-L6469)), B072.R2 ([L6473–6503](../reference/dev3/z_bend.py#L6473-L6503)), B072.R3 ([L6516–6520](../reference/dev3/z_bend.py#L6516-L6520)), B072.R4 ([L6523–6538](../reference/dev3/z_bend.py#L6523-L6538)), B072.R5 ([L6539–6546](../reference/dev3/z_bend.py#L6539-L6546)), B072.R6 ([L6547–6562](../reference/dev3/z_bend.py#L6547-L6562)), B072.R7 ([L6563–6578](../reference/dev3/z_bend.py#L6563-L6578)), B072.R8 ([L6580–6589](../reference/dev3/z_bend.py#L6580-L6589)).

<a id="c-restoreselected"></a>
### C.RestoreSelected · L2

**Назначение:** Restore only selected coordinates and winding; remove reserved attrs; bypass excluded.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B083](DEV3_UML.md#b083) · split: Restore coordinates and winding, remove reserved attributes only on selected; unused joined output may be removed after tracing; final bypass join belongs to output. [L7414–7437](../reference/dev3/z_bend.py#L7414-L7437).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `bypass:GEO (Socket_1)`, `has_faces:BOOL (Socket_2)`, `axis:INT (Socket_3)`, `invert:BOOL (Socket_4)`; выходы `result:GEO (Socket_5)`, `selected:GEO (Socket_6)`.
  - Нативные типы исходной реализации: Compare ×2, FlipFaces ×1, InputPosition ×1, JoinGeometry ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×4, CombineXYZ ×3, Math ×4, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B083.R1 ([L7422–7424](../reference/dev3/z_bend.py#L7422-L7424)), B083.R2 ([L7425](../reference/dev3/z_bend.py#L7425)), B083.R3 ([L7426–7434](../reference/dev3/z_bend.py#L7426-L7434)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B083 D12 Restore and join"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="c-resolveanchor"></a>
### C.ResolveAnchor · L2

**Назначение:** Original pre-margin guide -> delta:VECTOR. Preserve position modes and lazy midpoint.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B084](DEV3_UML.md#b084) · split: Resolve Start/Middle/End/Corner using original guide, calculate one uniform delta; apply only selected Result or Bent Guide when demanded. [L7362–7413](../reference/dev3/z_bend.py#L7362-L7413).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `active:BOOL (Socket_1)`, `guide:GEO (Socket_2)`, `mode:INT (Socket_3)`, `before:DIST (Socket_4)`, `axis:INT (Socket_5)`, `invert:BOOL (Socket_6)`, `offset:VECTOR (Socket_7)`; выходы `result:GEO (Socket_8)`.
  - Нативные типы исходной реализации: Compare ×8, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, SampleIndex ×6, Switch ×7, Transform ×1, CombineXYZ ×4, Math ×17, SeparateXYZ ×1, VectorMath ×5.
  - Repeat: нет.
  - Сопоставляемые области: B084.R1 ([L7373–7383](../reference/dev3/z_bend.py#L7373-L7383)), B084.R2 ([L7384–7386](../reference/dev3/z_bend.py#L7384-L7386)), B084.R3 ([L7387–7393](../reference/dev3/z_bend.py#L7387-L7393)), B084.R4 ([L7394–7399](../reference/dev3/z_bend.py#L7394-L7399)), B084.R5 ([L7402–7405](../reference/dev3/z_bend.py#L7402-L7405)), B084.R6 ([L7406](../reference/dev3/z_bend.py#L7406)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B084 Origin Anchor"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="c-finalposition"></a>
### C.FinalPosition · L2

**Назначение:** Selected local mesh + delta + active -> placed selected mesh. Bent preview uses same delta only when requested.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B084](DEV3_UML.md#b084) · split: Resolve Start/Middle/End/Corner using original guide, calculate one uniform delta; apply only selected Result or Bent Guide when demanded. [L7362–7413](../reference/dev3/z_bend.py#L7362-L7413).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `active:BOOL (Socket_1)`, `guide:GEO (Socket_2)`, `mode:INT (Socket_3)`, `before:DIST (Socket_4)`, `axis:INT (Socket_5)`, `invert:BOOL (Socket_6)`, `offset:VECTOR (Socket_7)`; выходы `result:GEO (Socket_8)`.
  - Нативные типы исходной реализации: Compare ×8, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, SampleIndex ×6, Switch ×7, Transform ×1, CombineXYZ ×4, Math ×17, SeparateXYZ ×1, VectorMath ×5.
  - Repeat: нет.
  - Сопоставляемые области: B084.R7 ([L7407–7410](../reference/dev3/z_bend.py#L7407-L7410)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B084 Origin Anchor"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="c-boundsdisplay"></a>
### C.BoundsDisplay · L2

**Назначение:** Raw + Design Bounds, defined, axis/mirror -> setup and valid.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B085](DEV3_UML.md#b085) · retain: Exact raw input plus Design Bounds wire (no deformation or effective bound substitution); separate visibility and validity. [L803–840](../reference/dev3/z_bend.py#L803-L840).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `min:VECTOR (Socket_1)`, `max:VECTOR (Socket_2)`, `defined:BOOL (Socket_3)`, `axis:INT (Socket_4)`, `mx:BOOL (Socket_5)`, `my:BOOL (Socket_6)`, `mz:BOOL (Socket_7)`; выходы `setup:GEO (Socket_8)`, `valid:BOOL (Socket_9)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×14, DeleteGeometry ×1, InputPosition ×1, JoinGeometry ×1, MeshCube ×1, SetPosition ×1, Switch ×10, CombineXYZ ×4, Math ×9, SeparateXYZ ×4, VectorMath ×1.
  - Repeat: нет.
  - Сопоставляемые области: B085.R1 ([L814–819](../reference/dev3/z_bend.py#L814-L819)), B085.R2 ([L821–823](../reference/dev3/z_bend.py#L821-L823)), B085.R3 ([L824–829](../reference/dev3/z_bend.py#L824-L829)), B085.R4 ([L830–831](../reference/dev3/z_bend.py#L830-L831)), B085.R5 ([L832](../reference/dev3/z_bend.py#L832)), B085.R6 ([L835–836](../reference/dev3/z_bend.py#L835-L836)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["One unit cube · L814–819 · 11"]
 R2["Exact design corner · L821–823 · 12"]
 R3["Undo Mirror  · L824–829 · 9"]
 R4["Finite lower  · L830–831 · 12"]
 R5["ok=and_all(g, Defined design bounds ,*valid) · L832–832 · 9"]
 R6["Original input and one wire box · L835–836 · 3"]
 R1 -->|4| R2
 R1 -->|6| R3
 R1 -->|6| R4
 R2 -->|2| R3
 R3 -->|3| R5
 R3 -->|1| R6
 R4 -->|6| R5
 R5 -->|2| R6
 R5 -->|1| O
 R6 -->|1| O
 I -->|2| R1
 I -->|2| R2
 I -->|3| R3
 I -->|1| R5
 I -->|2| R6
```

<a id="c-previewoutput"></a>
### C.PreviewOutput · L2

**Назначение:** Authoritative six candidates with valid flags, raw, bypass and bounds. Select/demand, restore only non-Result, marker decorate, Bent only anchor, join bypass unless Only Selective, exact invalid raw recovery, Show Bounds override, diagnostic outputs. Warning nodes in ROOT.

**Вызовы:** F.SelectDisplay, F.OutputStatus.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Six stage geometry and validity candidates] --> S[SelectDisplay with isolated demand]
 S --> X[Restore standalone nonResult]
 X --> M[Guide marker wire instances]
 M --> A[Apply anchor only Bent]
 P[Already placed selected Result] --> J[Selected output candidate]
 A --> J
 B[Unchanged bypass] --> U[Join unless Only Selective]
 J --> U
 U --> F[Invalid stage raw fallback]
 Raw[Exact raw input] --> F
 F --> O[OutputStatus]
 BS[Bounds display] --> O
 D[Display request and original validity] --> O
 O --> G[Geometry and warning flags]
```

- [B000](DEV3_UML.md#b000) · split: Public sockets and exact allocation order; decode controls near consumers; move display requests before expensive stages; single output with status flags and warning frame. [L7639–7983](../reference/dev3/z_bend.py#L7639-L7983).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `selective:BOOL (Socket_1)`, `origin_anchor:MENU (Socket_53)`, `anchor_offset:VECTOR (Socket_55)`, `axis:MENU (Socket_3)`, `invert:BOOL (Socket_4)`, `mirror_x:BOOL (Socket_5)`, `mirror_y:BOOL (Socket_6)`, `mirror_z:BOOL (Socket_7)`, `angle:ANGLE (Socket_10)`, `length:PAIR (Socket_11)`, `size_mode:MENU (Socket_12)`, `setback:PAIR (Socket_13)`, `radius:PAIR (Socket_14)`, `straight_length:PAIR (Socket_15)`, `profile:FLOAT (Socket_16)`, `segments:INT (Socket_17)`, `optimize:BOOL (Socket_18)`, `curve_depth:DIST (Socket_19)`, `thickness_compensation:PERCENT (Socket_9)`, `thickness_start:PERCENT (Socket_59)`, `thickness_end:PERCENT (Socket_60)`, `thickness_zones:PAIR (Socket_61)`, `thickness_snap:BOOL (Socket_62)`, `thickness_transition:PAIR (Socket_63)`, `bounds_mode:MENU (Socket_21)`, `bounds_min:VECTOR (Socket_22)`, `bounds_max:VECTOR (Socket_23)`, `show_bounds:BOOL (Socket_24)`, `length_mode:MENU (Socket_26)`, `custom_length:DIST (Socket_27)`, `alignment:MENU (Socket_28)`, `placement:DIST (Socket_29)`, `manual:BOOL (Socket_30)`, `width:PERCENT (Socket_31)`, `bias:FLOAT (Socket_32)`, `freeze:PAIR (Socket_34)`, `snap_freeze:BOOL (Socket_35)`, `margins:PAIR (Socket_37)`, `snap_margins:BOOL (Socket_38)`, `support_start:BOOL (Socket_40)`, `support_end:BOOL (Socket_41)`, `support_gap:PAIR (Socket_42)`, `support_placement:MENU (Socket_43)`, `cleanup_cuts:BOOL (Socket_56)`, `triangulate:BOOL (Socket_45)`, `tri_method:MENU (Socket_46)`, `snap_rule:MENU (Socket_48)`, `preview:MENU (Socket_49)`, `only_selective:BOOL (Socket_57)`, `point_size:DIST (Socket_50)`, `realize:BOOL (Socket_51)`; выходы `result:GEO (Socket_52)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×11, IsViewport ×1, JoinGeometry ×3, MenuSwitch ×10, Switch ×25, Warning ×8, NodeSeparateBundle ×2, Math ×6, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B000.R4 ([L7832–7866](../reference/dev3/z_bend.py#L7832-L7866)), B000.R5 ([L7880–7890](../reference/dev3/z_bend.py#L7880-L7890)), B000.R6 ([L7891–7915](../reference/dev3/z_bend.py#L7891-L7915)), B000.R7 ([L7916–7928](../reference/dev3/z_bend.py#L7916-L7928)), B000.R8 ([L7929–7936](../reference/dev3/z_bend.py#L7929-L7936)).

- [B083](DEV3_UML.md#b083) · split: Restore coordinates and winding, remove reserved attributes only on selected; unused joined output may be removed after tracing; final bypass join belongs to output. [L7414–7437](../reference/dev3/z_bend.py#L7414-L7437).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `bypass:GEO (Socket_1)`, `has_faces:BOOL (Socket_2)`, `axis:INT (Socket_3)`, `invert:BOOL (Socket_4)`; выходы `result:GEO (Socket_5)`, `selected:GEO (Socket_6)`.
  - Нативные типы исходной реализации: Compare ×2, FlipFaces ×1, InputPosition ×1, JoinGeometry ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×4, CombineXYZ ×3, Math ×4, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B083.R3 ([L7426–7434](../reference/dev3/z_bend.py#L7426-L7434)).

- [B084](DEV3_UML.md#b084) · split: Resolve Start/Middle/End/Corner using original guide, calculate one uniform delta; apply only selected Result or Bent Guide when demanded. [L7362–7413](../reference/dev3/z_bend.py#L7362-L7413).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `active:BOOL (Socket_1)`, `guide:GEO (Socket_2)`, `mode:INT (Socket_3)`, `before:DIST (Socket_4)`, `axis:INT (Socket_5)`, `invert:BOOL (Socket_6)`, `offset:VECTOR (Socket_7)`; выходы `result:GEO (Socket_8)`.
  - Нативные типы исходной реализации: Compare ×8, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, SampleIndex ×6, Switch ×7, Transform ×1, CombineXYZ ×4, Math ×17, SeparateXYZ ×1, VectorMath ×5.
  - Repeat: нет.
  - Сопоставляемые области: B084.R7 ([L7407–7410](../reference/dev3/z_bend.py#L7407-L7410)).

- [B086](DEV3_UML.md#b086) · merge_frame: One public selector; preserve six-mode candidate contract and five isolated demand paths where required. Local coordinate restoration, faceless markers and cleanup only standalone preview. [L7438–7497](../reference/dev3/z_bend.py#L7438-L7497).
  - Контракт источника: входы `mode:INT (Socket_0)`, `axis:INT (Socket_1)`, `invert:BOOL (Socket_2)`, `radius:DIST (Socket_3)`, `result:GEO (Socket_4)`, `result_valid:BOOL (Socket_5)`, `bent:GEO (Socket_6)`, `bent_valid:BOOL (Socket_7)`, `flat:GEO (Socket_8)`, `flat_valid:BOOL (Socket_9)`, `prepared:GEO (Socket_10)`, `prepared_valid:BOOL (Socket_11)`, `sliced:GEO (Socket_12)`, `sliced_valid:BOOL (Socket_13)`, `cutters:GEO (Socket_14)`, `cutters_valid:BOOL (Socket_15)`; выходы `preview:GEO (Socket_16)`, `valid:BOOL (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×16, DeleteGeometry ×1, InputPosition ×1, InstanceOnPoints ×1, JoinGeometry ×1, MeshIcoSphere ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×17, CombineXYZ ×3, Math ×6, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B086.R1 ([L7453–7458](../reference/dev3/z_bend.py#L7453-L7458)), B086.R2 ([L7459](../reference/dev3/z_bend.py#L7459)), B086.R3 ([L7463–7464](../reference/dev3/z_bend.py#L7463-L7464)), B086.R4 ([L7465–7468](../reference/dev3/z_bend.py#L7465-L7468)), B086.R5 ([L7469–7478](../reference/dev3/z_bend.py#L7469-L7478)), B086.R6 ([L7480–7489](../reference/dev3/z_bend.py#L7480-L7489)), B086.R7 ([L7490–7493](../reference/dev3/z_bend.py#L7490-L7493)).

- [B087](DEV3_UML.md#b087) · merge_frame: Show Bounds viewport override, stage failure precedence, complete fallback, original warning flags; ROOT warning frame emits all eight once. [L7564–7624](../reference/dev3/z_bend.py#L7564-L7624).
  - Контракт источника: входы `normal:GEO (Socket_0)`, `setup:GEO (Socket_1)`, `angle:ANGLE (Socket_2)`, `checks:BUNDLE (Socket_3)`, `map:BUNDLE (Socket_4)`, `setup_active:BOOL (Socket_5)`, `is_result:BOOL (Socket_6)`, `selected:BOOL (Socket_7)`, `guide:BOOL (Socket_8)`, `margins:BOOL (Socket_9)`, `tri_enabled:BOOL (Socket_10)`, `tri_valid:BOOL (Socket_11)`, `preview:BOOL (Socket_12)`, `bounds:BOOL (Socket_13)`; выходы `result:GEO (Socket_14)`, `failed:BOOL (Socket_15)`, `reason:STRING (Socket_16)`, `planar_failed:BOOL (Socket_17)`, `tri_failed:BOOL (Socket_18)`, `large_angle:BOOL (Socket_19)`.
  - Нативные типы исходной реализации: BooleanMath ×23, Compare ×1, Switch ×18, NodeSeparateBundle ×2, Math ×1.
  - Repeat: нет.
  - Сопоставляемые области: B087.R1 ([L7576–7581](../reference/dev3/z_bend.py#L7576-L7581)), B087.R2 ([L7589](../reference/dev3/z_bend.py#L7589)), B087.R3 ([L7591](../reference/dev3/z_bend.py#L7591)), B087.R4 ([L7593–7596](../reference/dev3/z_bend.py#L7593-L7596)), B087.R5 ([L7597–7612](../reference/dev3/z_bend.py#L7597-L7612)), B087.R6 ([L7613–7621](../reference/dev3/z_bend.py#L7613-L7621)).

<a id="f-fivepointseed"></a>
### F.FivePointSeed · L3

**Назначение:** Conserve B008 native operations.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B008](DEV3_UML.md#b008) · retain: Canonical ordered five-point seed; same coordinates and point roles. [L858–881](../reference/dev3/z_bend.py#L858-L881).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`; выходы `seed:GEO (Socket_5)`.
  - Нативные типы исходной реализации: Compare ×5, InputIndex ×1, MeshLine ×1, SetPosition ×1, Switch ×6, CombineXYZ ×4, Math ×10.
  - Repeat: нет.
  - Сопоставляемые области: B008.R1 ([L863–867](../reference/dev3/z_bend.py#L863-L867)), B008.R2 ([L868–871](../reference/dev3/z_bend.py#L868-L871)), B008.R3 ([L872–877](../reference/dev3/z_bend.py#L872-L877)), B008.R4 ([L878](../reference/dev3/z_bend.py#L878)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Cos Angle · L863–867 · 8"]
 R2["Virtual Corner · L868–871 · 9"]
 R3["Five ordered vertices · L872–877 · 10"]
 R4["Set five guide positions · L878–878 · 1"]
 R1 -->|4| R2
 R1 -->|1| R3
 R2 -->|3| R3
 R3 -->|2| R4
 R4 -->|1| O
 I -->|5| R1
 I -->|7| R2
```

<a id="f-nativebeveltopology"></a>
### F.NativeBevelTopology · L3

**Назначение:** Conserve B009 topology, scopes, merge thresholds and validation.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B009](DEV3_UML.md#b009) · retain: Native Bevel and exact topology/certification; same supported case logic. [L976–1171](../reference/dev3/z_bend.py#L976-L1171).
  - Контракт источника: входы `seed:GEO (Socket_0)`, `l0:DIST (Socket_1)`, `l1:DIST (Socket_2)`, `s0:DIST (Socket_3)`, `s1:DIST (Socket_4)`, `angle:ANGLE (Socket_5)`, `profile:FLOAT (Socket_6)`, `segments:INT (Socket_7)`; выходы `curve:GEO (Socket_8)`, `valid:BOOL (Socket_9)`, `supported:BOOL (Socket_10)`.
  - Нативные типы исходной реализации: BooleanMath ×43, Compare ×45, AttributeDomainSize ×10, CurvePrimitiveLine ×1, InputIndex ×2, InputMeshVertexNeighbors ×1, InputPosition ×2, MergeByDistance ×1, MeshBevel ×1, MeshToCurve ×2, ReverseCurve ×1, SampleCurve ×2, SeparateGeometry ×7, SetPosition ×3, Switch ×10, CombineXYZ ×4, Math ×31, VectorMath ×25.
  - Repeat: нет.
  - Сопоставляемые области: B009.R1 ([L988–1001](../reference/dev3/z_bend.py#L988-L1001)), B009.R2 ([L1002–1033](../reference/dev3/z_bend.py#L1002-L1033)), B009.R3 ([L1034–1056](../reference/dev3/z_bend.py#L1034-L1056)), B009.R4 ([L1057–1067](../reference/dev3/z_bend.py#L1057-L1067)), B009.R5 ([L1068–1102](../reference/dev3/z_bend.py#L1068-L1102)), B009.R6 ([L1103–1134](../reference/dev3/z_bend.py#L1103-L1134)), B009.R7 ([L1135–1158](../reference/dev3/z_bend.py#L1135-L1158)), B009.R8 ([L1159–1165](../reference/dev3/z_bend.py#L1159-L1165)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Reference A · L988–1001 · 28"]
 R2["Symmetric setbacks · L1002–1033 · 24"]
 R3["At outer start · L1034–1056 · 30"]
 R4["Raw expected points · L1057–1067 · 25"]
 R5["Only proven boundary endpoint pairs · L1068–1102 · 26"]
 R6["Orient Guide Start to End · L1103–1134 · 25"]
 R7["Circular station · L1135–1158 · 24"]
 R8["Safe chord denominator · L1159–1165 · 9"]
 R1 -->|12| R2
 R1 -->|5| R5
 R1 -->|2| R6
 R1 -->|9| R7
 R1 -->|2| R8
 R1 -->|1| O
 R2 -->|9| R1
 R2 -->|13| R3
 R2 -->|8| R4
 R2 -->|1| R5
 R3 -->|12| R4
 R3 -->|4| R5
 R4 -->|11| R3
 R5 -->|3| R6
 R6 -->|13| R7
 R6 -->|1| R8
 R6 -->|1| O
 R7 -->|7| R8
 R8 -->|1| O
 I -->|14| R1
 I -->|7| R2
 I -->|2| R3
 I -->|1| R5
 I -->|4| R6
 I -->|1| R7
```

<a id="f-finishregular"></a>
### F.FinishRegular · L3

**Назначение:** B007 post-solver restoration, input canonical base and result table, valid flags and original controls.

**Вызовы:** T.Profile.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B007](DEV3_UML.md#b007) · split: Separate canonical table and normalized solver input from final coordinate restoration; retain support checks, exact endpoints and signed profile. [L1516–1590](../reference/dev3/z_bend.py#L1516-L1590).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`; выходы `curve:GEO (Socket_7)`, `candidate:GEO (Socket_8)`, `supported:BOOL (Socket_9)`, `valid:BOOL (Socket_10)`, `spread:FLOAT (Socket_11)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×16, CurveToMesh ×1, InputIndex ×1, InputNamedAttribute ×1, SampleIndex ×1, SetPosition ×1, Switch ×10, CombineXYZ ×4, Math ×14, VectorMath ×15.
  - Repeat: нет.
  - Сопоставляемые области: B007.R3 ([L1539–1547](../reference/dev3/z_bend.py#L1539-L1547)), B007.R4 ([L1548–1554](../reference/dev3/z_bend.py#L1548-L1554)), B007.R5 ([L1555–1561](../reference/dev3/z_bend.py#L1555-L1561)), B007.R6 ([L1562–1569](../reference/dev3/z_bend.py#L1562-L1569)), B007.R7 ([L1570–1572](../reference/dev3/z_bend.py#L1570-L1572)), B007.R8 ([L1573–1576](../reference/dev3/z_bend.py#L1573-L1576)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B007 D04 General profile candidate"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="f-exactprofile"></a>
### F.ExactProfile · L3

**Назначение:** B015 exact branches; canonical topology input now explicit, no nested Bevel call.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B015](DEV3_UML.md#b015) · rewire: Exact straight, sharp, halfturn and degenerate cases. Use same canonical Bevel producer only if demand and validity preserved. [L1598–1722](../reference/dev3/z_bend.py#L1598-L1722).
  - Контракт источника: входы `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`; выходы `curve:GEO (Socket_7)`, `supported:BOOL (Socket_8)`, `valid:BOOL (Socket_9)`, `collapse:BOOL (Socket_10)`, `corner_idx:INT (Socket_11)`.
  - Нативные типы исходной реализации: BooleanMath ×48, Compare ×27, InputIndex ×1, SetPosition ×1, Switch ×23, CombineXYZ ×3, Math ×46, VectorMath ×18.
  - Repeat: нет.
  - Сопоставляемые области: B015.R1 ([L1608–1622](../reference/dev3/z_bend.py#L1608-L1622)), B015.R2 ([L1623–1636](../reference/dev3/z_bend.py#L1623-L1636)), B015.R3 ([L1637–1652](../reference/dev3/z_bend.py#L1637-L1652)), B015.R4 ([L1653–1664](../reference/dev3/z_bend.py#L1653-L1664)), B015.R5 ([L1667–1684](../reference/dev3/z_bend.py#L1667-L1684)), B015.R6 ([L1685–1698](../reference/dev3/z_bend.py#L1685-L1698)), B015.R7 ([L1699–1715](../reference/dev3/z_bend.py#L1699-L1715)), B015.R8 ([L1716–1717](../reference/dev3/z_bend.py#L1716-L1717)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B015 D04 Exact profile cases"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="f-stationpair"></a>
### F.StationPair · L3

**Назначение:** B016 station reduction, roles and unfold.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B016](DEV3_UML.md#b016) · retain: Ordered semantic station reduction and unfolding; preserve role tags, collapse and station lengths. [L1723–1781](../reference/dev3/z_bend.py#L1723-L1781).
  - Контракт источника: входы `curve:GEO (Socket_0)`, `segments:INT (Socket_1)`, `collapse:BOOL (Socket_2)`, `corner_idx:INT (Socket_3)`, `drop_start:BOOL (Socket_4)`, `drop_end:BOOL (Socket_5)`; выходы `curve_out:GEO (Socket_6)`, `bent:GEO (Socket_7)`, `flat:GEO (Socket_8)`, `length:DIST (Socket_9)`, `valid:BOOL (Socket_10)`.
  - Нативные типы исходной реализации: BooleanMath ×11, Compare ×14, AttributeDomainSize ×2, AttributeStatistic ×1, CurveLength ×1, CurveToMesh ×3, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×2, SampleIndex ×1, SetPosition ×1, SplineParameter ×1, StoreNamedAttribute ×3, Switch ×10, CombineXYZ ×1, Math ×10.
  - Repeat: нет.
  - Сопоставляемые области: B016.R1 ([L1733–1739](../reference/dev3/z_bend.py#L1733-L1739)), B016.R2 ([L1740–1744](../reference/dev3/z_bend.py#L1740-L1744)), B016.R3 ([L1747](../reference/dev3/z_bend.py#L1747)), B016.R4 ([L1748–1752](../reference/dev3/z_bend.py#L1748-L1752)), B016.R5 ([L1753–1763](../reference/dev3/z_bend.py#L1753-L1763)), B016.R6 ([L1764–1770](../reference/dev3/z_bend.py#L1764-L1770)), B016.R7 ([L1771–1775](../reference/dev3/z_bend.py#L1771-L1775)), B016.R8 ([L1777](../reference/dev3/z_bend.py#L1777)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original station index · L1733–1739 · 8"]
 R2["Start representative · L1740–1744 · 6"]
 R3["Accumulate tag  · L1747–1747 · 10"]
 R4["After A · L1748–1752 · 8"]
 R5["Or collapsed bend tail · L1753–1763 · 8"]
 R6["Check wire table · L1764–1770 · 12"]
 R7["At least two stations · L1771–1775 · 9"]
 R8["Output  · L1777–1777 · 2"]
 R1 -->|6| R2
 R1 -->|2| R3
 R1 -->|5| R4
 R1 -->|1| R5
 R1 -->|2| R6
 R2 -->|3| R3
 R3 -->|1| R4
 R4 -->|3| R5
 R5 -->|3| R6
 R5 -->|4| R7
 R5 -->|1| O
 R6 -->|4| R7
 R6 -->|1| O
 R7 -->|4| R6
 R7 -->|2| R8
 R7 -->|1| O
 R8 -->|2| O
 I -->|3| R1
 I -->|5| R2
 I -->|4| R4
```

<a id="f-chordmeasure"></a>
### F.ChordMeasure · L3

**Назначение:** B011 exact measurement; original call inputs maintained.

**Вызовы:** T.Profile, T.ProfileChord.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B011](DEV3_UML.md#b011) · retain: Actual chord residual, derivatives, cost, spread and validity; shared by solver queries. [L1391–1434](../reference/dev3/z_bend.py#L1391-L1434).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`, `segments:INT (Socket_5)`; выходы `d:VECTOR (Socket_6)`, `left:VECTOR (Socket_7)`, `right:VECTOR (Socket_8)`, `r:FLOAT (Socket_9)`, `cost:FLOAT (Socket_10)`, `spread:FLOAT (Socket_11)`, `valid:BOOL (Socket_12)`, `converged:BOOL (Socket_13)`.
  - Нативные типы исходной реализации: BooleanMath ×6, Compare ×9, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×1, SampleIndex ×2, Switch ×1, Math ×8, VectorMath ×3.
  - Repeat: нет.
  - Сопоставляемые области: B011.R1 ([L1400–1405](../reference/dev3/z_bend.py#L1400-L1405)), B011.R2 ([L1406–1413](../reference/dev3/z_bend.py#L1406-L1413)), B011.R3 ([L1414–1420](../reference/dev3/z_bend.py#L1414-L1420)), B011.R4 ([L1421–1425](../reference/dev3/z_bend.py#L1421-L1425)), B011.R5 ([L1426–1428](../reference/dev3/z_bend.py#L1426-L1428)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Table index · L1400–1405 · 8"]
 R2["Previous point · L1406–1413 · 8"]
 R3["Squared chord residual · L1414–1420 · 8"]
 R4["Strict order · L1421–1425 · 9"]
 R5["Positive chords · L1426–1428 · 4"]
 R1 -->|2| R2
 R1 -->|2| R3
 R1 -->|1| R4
 R2 -->|7| R3
 R2 -->|3| O
 R3 -->|5| R4
 R3 -->|2| R5
 R3 -->|2| O
 R4 -->|2| R5
 R4 -->|2| O
 R5 -->|2| R4
 R5 -->|1| O
 I -->|1| R1
 I -->|14| R2
 I -->|2| R3
 I -->|1| R4
```

<a id="f-pcr"></a>
### F.PCR · L3

**Назначение:** B014 native PCR Repeat with preserved state.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B014](DEV3_UML.md#b014) · retain: One native PCR reduction Repeat with existing coefficient attributes, pivot guards and row order. [L1320–1390](../reference/dev3/z_bend.py#L1320-L1390).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `count:INT (Socket_1)`; выходы `geo_out:GEO (Socket_2)`, `valid:BOOL (Socket_3)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×11, AttributeStatistic ×1, CaptureAttribute ×1, InputIndex ×1, InputNamedAttribute ×6, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, StoreNamedAttribute ×5, Switch ×6, CombineXYZ ×1, Math ×22, SeparateXYZ ×4.
  - Repeat: PCR reduction input ↔ PCR reduction output @ L1328.
  - Сопоставляемые области: B014.R1 ([L1325–1332](../reference/dev3/z_bend.py#L1325-L1332)), B014.R2 ([L1333–1340](../reference/dev3/z_bend.py#L1333-L1340)), B014.R3 ([L1341](../reference/dev3/z_bend.py#L1341)), B014.R4 ([L1349](../reference/dev3/z_bend.py#L1349)), B014.R5 ([L1352–1354](../reference/dev3/z_bend.py#L1352-L1354)), B014.R6 ([L1358–1374](../reference/dev3/z_bend.py#L1358-L1374)), B014.R7 ([L1375–1381](../reference/dev3/z_bend.py#L1375-L1381)), B014.R8 ([L1382](../reference/dev3/z_bend.py#L1382)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Safe point count · L1325–1332 · 10"]
 R2["Left row exists · L1333–1340 · 10"]
 R3["ly=sample_point(g, Read left rhs ,geo,rhs,left, FLOAT );ry=sample_point(g, Read right rh · L1341–1341 · 2"]
 R4["alpha,alok=factor( Alpha ,a,lb,has_l);gamma,gok=factor( Gamma ,c,rb,has_r) · L1349–1349 · 20"]
 R5["na=mul( New a ,alpha,la);nc=mul( New c ,gamma,rc) · L1352–1354 · 10"]
 R6["Capture next PCR state · L1358–1374 · 10"]
 R7["Reduced diagonal nonzero · L1375–1381 · 11"]
 R8["solved=store_point(g, Store Newton step ,solved,SOLVER_STEP, FLOAT ,dx) · L1382–1382 · 1"]
 R1 -->|6| R2
 R1 -->|4| R3
 R1 -->|1| R6
 R1 -->|1| R7
 R1 -->|1| R8
 R2 -->|2| R3
 R2 -->|12| R4
 R2 -->|6| R5
 R2 -->|1| R6
 R3 -->|2| R5
 R4 -->|6| R5
 R4 -->|2| R6
 R5 -->|4| R6
 R6 -->|1| R1
 R6 -->|3| R7
 R7 -->|1| R8
 R7 -->|1| O
 R8 -->|1| O
 I -->|2| R1
 I -->|1| R2
```

<a id="f-rankmargins"></a>
### F.RankMargins · L3

**Назначение:** B018 rank variant.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B018](DEV3_UML.md#b018) · retain: Before-margins station rank with original flags and pair search Repeat. [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`; выходы `found:BOOL (Socket_11)`, `u:FLOAT (Socket_12)`, `v:FLOAT (Socket_13)`, `m0_out:FLOAT (Socket_14)`, `m1_out:FLOAT (Socket_15)`, `violations:INT (Socket_16)`, `symmetric_grid:BOOL (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×31, Compare ×42, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×9, CombineXYZ ×1, Math ×27, SeparateXYZ ×2.
  - Repeat: Scan original start stations input ↔ Scan original start stations output @ L1950.
  - Сопоставляемые области: B018.R1 ([L1930–1946](../reference/dev3/z_bend.py#L1930-L1946)), B018.R2 ([L1947–1963](../reference/dev3/z_bend.py#L1947-L1963)), B018.R3 ([L1964–1979](../reference/dev3/z_bend.py#L1964-L1979)), B018.R4 ([L1986–1987](../reference/dev3/z_bend.py#L1986-L1987)), B018.R5 ([L1988–1998](../reference/dev3/z_bend.py#L1988-L1998)), B018.R6 ([L1999–2008](../reference/dev3/z_bend.py#L1999-L2008)), B018.R7 ([L2011–2019](../reference/dev3/z_bend.py#L2011-L2019)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Point index · L1930–1946 · 18"]
 R2["One row of End candidates · L1947–1963 · 18"]
 R3["Shorter occupied interval · L1964–1979 · 15"]
 R4["Symmetry priority · L1986–1987 · 20"]
 R5["Longer side distance · L1988–1998 · 20"]
 R6["Undefined nonzero-request proportion · L1999–2008 · 27"]
 R7["Only first winner · L2011–2019 · 26"]
 R1 -->|3| R2
 R1 -->|1| R4
 R1 -->|1| R7
 R1 -->|1| O
 R2 -->|9| R3
 R2 -->|6| R4
 R2 -->|3| R5
 R2 -->|2| R6
 R2 -->|2| R7
 R3 -->|2| R5
 R3 -->|5| R6
 R4 -->|4| R6
 R5 -->|7| R6
 R6 -->|1| R7
 R7 -->|1| R2
 R7 -->|6| O
 I -->|12| R1
 I -->|11| R2
 I -->|6| R3
 I -->|10| R4
 I -->|11| R5
 I -->|12| R7
```

<a id="f-automap"></a>
### F.AutoMap · L3

**Назначение:** B020 automatic mapping, two affine calls preserve distinct contexts.

**Вызовы:** T.AffineMap.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B020](DEV3_UML.md#b020) · retain: All original auto requests remain separate instances with their actual parameters; map span, protected intervals and witnesses. [L2190–2309](../reference/dev3/z_bend.py#L2190-L2309).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `manual:BOOL (Socket_12)`, `snap:BOOL (Socket_13)`, `m0:DIST (Socket_14)`, `m1:DIST (Socket_15)`; выходы `knots:GEO (Socket_16)`, `stations:GEO (Socket_17)`, `valid:BOOL (Socket_18)`, `supported:BOOL (Socket_19)`, `q:FLOAT (Socket_20)`, `r:FLOAT (Socket_21)`, `f0_out:DIST (Socket_22)`, `f1_out:DIST (Socket_23)`, `anchor:FLOAT (Socket_24)`, `target_length:FLOAT (Socket_25)`, `clamped:BOOL (Socket_26)`, `center:BOOL (Socket_27)`, `request_valid:BOOL (Socket_28)`.
  - Нативные типы исходной реализации: BooleanMath ×67, Compare ×69, AttributeDomainSize ×4, AttributeStatistic ×4, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SeparateGeometry ×4, SetPosition ×2, StoreNamedAttribute ×4, Switch ×23, CombineXYZ ×2, Math ×48.
  - Repeat: нет.
  - Сопоставляемые области: B020.R1 ([L2206–2217](../reference/dev3/z_bend.py#L2206-L2217)), B020.R2 ([L2218–2226](../reference/dev3/z_bend.py#L2218-L2226)), B020.R3 ([L2227–2241](../reference/dev3/z_bend.py#L2227-L2241)), B020.R4 ([L2242–2250](../reference/dev3/z_bend.py#L2242-L2250)), B020.R5 ([L2253–2270](../reference/dev3/z_bend.py#L2253-L2270)), B020.R6 ([L2271–2282](../reference/dev3/z_bend.py#L2271-L2282)), B020.R7 ([L2284–2303](../reference/dev3/z_bend.py#L2284-L2303)), B020.R8 ([L2304](../reference/dev3/z_bend.py#L2304)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Source span · L2206–2217 · 35"]
 R2["Source span positive · L2218–2226 · 27"]
 R3["Physical Freeze extent  · L2227–2241 · 44"]
 R4["Start at zero · L2242–2250 · 32"]
 R5["Alignment choice  · L2253–2270 · 30"]
 R6["Equal physical spans · L2271–2282 · 35"]
 R7["Knot count · L2284–2303 · 31"]
 R8["( valid ,valid),( supported ,supported),( q ,q),( r ,r),( f0_out ,f0),( f1_out ,f1),( an · L2304–2304 · 1"]
 R1 -->|7| R2
 R1 -->|4| R5
 R1 -->|3| R6
 R1 -->|1| R8
 R1 -->|2| O
 R2 -->|17| R1
 R2 -->|3| R3
 R3 -->|13| R4
 R3 -->|10| R5
 R3 -->|3| R7
 R3 -->|3| O
 R4 -->|3| R5
 R4 -->|1| R6
 R4 -->|1| R8
 R5 -->|22| R6
 R5 -->|10| R7
 R5 -->|4| O
 R6 -->|5| R7
 R6 -->|1| O
 R7 -->|2| O
 R8 -->|1| O
 I -->|14| R1
 I -->|13| R2
 I -->|12| R3
 I -->|4| R4
 I -->|10| R5
 I -->|2| R6
 I -->|5| R7
```

<a id="f-fixedallocation"></a>
### F.FixedAllocation · L3

**Назначение:** B023 fixed allocation and two paired field calls.

**Вызовы:** T.PairedMap.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B023](DEV3_UML.md#b023) · retain: One shared fixed allocation function, same knots and mapping witnesses. [L2348–2459](../reference/dev3/z_bend.py#L2348-L2459).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `auto_valid:BOOL (Socket_1)`, `a:FLOAT (Socket_2)`, `b:FLOAT (Socket_3)`, `q:FLOAT (Socket_4)`, `r:FLOAT (Socket_5)`, `f0:FLOAT (Socket_6)`, `f1:FLOAT (Socket_7)`, `fit:BOOL (Socket_8)`, `anchor:FLOAT (Socket_9)`, `width:FLOAT (Socket_10)`, `bias:FLOAT (Socket_11)`; выходы `knots:GEO (Socket_12)`, `stations:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `supported:BOOL (Socket_15)`, `width_ok:BOOL (Socket_16)`.
  - Нативные типы исходной реализации: BooleanMath ×34, Compare ×40, AttributeStatistic ×2, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SetPosition ×2, StoreNamedAttribute ×4, Switch ×37, CombineXYZ ×2, Math ×45.
  - Repeat: нет.
  - Сопоставляемые области: B023.R1 ([L2377–2384](../reference/dev3/z_bend.py#L2377-L2384)), B023.R2 ([L2385–2391](../reference/dev3/z_bend.py#L2385-L2391)), B023.R3 ([L2392–2403](../reference/dev3/z_bend.py#L2392-L2403)), B023.R4 ([L2404–2413](../reference/dev3/z_bend.py#L2404-L2413)), B023.R5 ([L2414–2427](../reference/dev3/z_bend.py#L2414-L2427)), B023.R6 ([L2428–2434](../reference/dev3/z_bend.py#L2428-L2434)), B023.R7 ([L2435–2450](../reference/dev3/z_bend.py#L2435-L2450)), B023.R8 ([L2451–2453](../reference/dev3/z_bend.py#L2451-L2453)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["x0=add( Free source start ,a,f0);x1=sub( Free source end ,b,f1) · L2377–2384 · 25"]
 R2["c0=clamp( Free bend start ,A,L,R);c1=clamp( Free bend end ,B,L,R) · L2385–2391 · 23"]
 R3["No free bend width · L2392–2403 · 26"]
 R4["Last class boundary · L2404–2413 · 23"]
 R5["Origin  = protected start · L2414–2427 · 23"]
 R6["Second before R · L2428–2434 · 27"]
 R7["Paired source coordinates · L2435–2450 · 22"]
 R8["Mapped station coordinates · L2451–2453 · 6"]
 R1 -->|13| R2
 R1 -->|5| R3
 R1 -->|6| R4
 R1 -->|8| R5
 R1 -->|5| R6
 R1 -->|4| R7
 R2 -->|13| R3
 R2 -->|5| R4
 R2 -->|3| R5
 R2 -->|5| R6
 R3 -->|6| R4
 R3 -->|1| R6
 R4 -->|1| R6
 R4 -->|1| R7
 R4 -->|1| O
 R5 -->|10| R6
 R5 -->|2| R7
 R6 -->|2| R5
 R6 -->|4| R7
 R7 -->|4| R8
 R7 -->|2| O
 R8 -->|2| O
 I -->|14| R1
 I -->|3| R2
 I -->|3| R3
 I -->|4| R4
 I -->|4| R5
 I -->|4| R6
 I -->|4| R7
 I -->|1| R8
```

<a id="f-rankfit"></a>
### F.RankFit · L3

**Назначение:** B028 rank variant.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B028](DEV3_UML.md#b028) · retain: Fit-specific native rank Repeat; common Python builder variant, no merging with exterior until proven. [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `source_span:FLOAT (Socket_11)`, `shoulder0:FLOAT (Socket_12)`, `shoulder1:FLOAT (Socket_13)`; выходы `found:BOOL (Socket_14)`, `u:FLOAT (Socket_15)`, `v:FLOAT (Socket_16)`, `m0_out:FLOAT (Socket_17)`, `m1_out:FLOAT (Socket_18)`, `violations:INT (Socket_19)`, `symmetric_grid:BOOL (Socket_20)`.
  - Нативные типы исходной реализации: BooleanMath ×33, Compare ×45, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×9, CombineXYZ ×1, Math ×27, SeparateXYZ ×2.
  - Repeat: Scan original start stations input ↔ Scan original start stations output @ L1950.
  - Сопоставляемые области: B028.R1 ([L1930–1947](../reference/dev3/z_bend.py#L1930-L1947)), B028.R2 ([L1949–1971](../reference/dev3/z_bend.py#L1949-L1971)), B028.R3 ([L1972–1979](../reference/dev3/z_bend.py#L1972-L1979)), B028.R4 ([L1986–1987](../reference/dev3/z_bend.py#L1986-L1987)), B028.R5 ([L1988–1998](../reference/dev3/z_bend.py#L1988-L1998)), B028.R6 ([L1999–2008](../reference/dev3/z_bend.py#L1999-L2008)), B028.R7 ([L2011–2019](../reference/dev3/z_bend.py#L2011-L2019)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Point index · L1930–1947 · 20"]
 R2["One row of End candidates · L1949–1971 · 19"]
 R3["Start inside bend · L1972–1979 · 18"]
 R4["Symmetry priority · L1986–1987 · 20"]
 R5["Longer side distance · L1988–1998 · 19"]
 R6["Undefined nonzero-request proportion · L1999–2008 · 27"]
 R7["Only first winner · L2011–2019 · 26"]
 R1 -->|5| R2
 R1 -->|1| R4
 R1 -->|1| R7
 R1 -->|1| O
 R2 -->|11| R3
 R2 -->|6| R4
 R2 -->|5| R5
 R2 -->|5| R6
 R2 -->|2| R7
 R3 -->|2| R6
 R4 -->|4| R6
 R5 -->|7| R6
 R6 -->|1| R7
 R7 -->|1| R2
 R7 -->|6| O
 I -->|14| R1
 I -->|10| R2
 I -->|7| R3
 I -->|10| R4
 I -->|11| R5
 I -->|12| R7
```

<a id="f-rankexterior"></a>
### F.RankExterior · L3

**Назначение:** B030 rank variant.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B030](DEV3_UML.md#b030) · retain: Exterior-specific rank Repeat and target span. [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `source_span:FLOAT (Socket_11)`, `shoulder0:FLOAT (Socket_12)`, `shoulder1:FLOAT (Socket_13)`, `target_span:FLOAT (Socket_14)`; выходы `found:BOOL (Socket_15)`, `u:FLOAT (Socket_16)`, `v:FLOAT (Socket_17)`, `m0_out:FLOAT (Socket_18)`, `m1_out:FLOAT (Socket_19)`, `violations:INT (Socket_20)`, `symmetric_grid:BOOL (Socket_21)`.
  - Нативные типы исходной реализации: BooleanMath ×33, Compare ×45, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×11, CombineXYZ ×1, Math ×26, SeparateXYZ ×2.
  - Repeat: Scan original start stations input ↔ Scan original start stations output @ L1950.
  - Сопоставляемые области: B030.R1 ([L1930–1947](../reference/dev3/z_bend.py#L1930-L1947)), B030.R2 ([L1949–1970](../reference/dev3/z_bend.py#L1949-L1970)), B030.R3 ([L1971–1979](../reference/dev3/z_bend.py#L1971-L1979)), B030.R4 ([L1986–1987](../reference/dev3/z_bend.py#L1986-L1987)), B030.R5 ([L1988–1998](../reference/dev3/z_bend.py#L1988-L1998)), B030.R6 ([L1999–2008](../reference/dev3/z_bend.py#L1999-L2008)), B030.R7 ([L2011–2019](../reference/dev3/z_bend.py#L2011-L2019)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Point index · L1930–1947 · 20"]
 R2["One row of End candidates · L1949–1970 · 19"]
 R3["Less than physical capacity · L1971–1979 · 19"]
 R4["Symmetry priority · L1986–1987 · 20"]
 R5["Longer side distance · L1988–1998 · 19"]
 R6["Undefined nonzero-request proportion · L1999–2008 · 27"]
 R7["Only first winner · L2011–2019 · 26"]
 R1 -->|5| R2
 R1 -->|1| R4
 R1 -->|1| R7
 R1 -->|1| O
 R2 -->|11| R3
 R2 -->|6| R4
 R2 -->|5| R5
 R2 -->|5| R6
 R2 -->|2| R7
 R3 -->|2| R6
 R4 -->|4| R6
 R5 -->|7| R6
 R6 -->|1| R7
 R7 -->|1| R2
 R7 -->|6| O
 I -->|13| R1
 I -->|13| R2
 I -->|8| R3
 I -->|10| R4
 I -->|11| R5
 I -->|12| R7
```

<a id="f-sectiontable"></a>
### F.SectionTable · L3

**Назначение:** B032 actual reference section table; retain three requests.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B032](DEV3_UML.md#b032) · retain: One section table definition, three original requests (Main, Offset, Uniform) remain distinct. [L3804–3907](../reference/dev3/z_bend.py#L3804-L3907).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `mode:FLOAT (Socket_2)`; выходы `table:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×16, Compare ×24, AttributeDomainSize ×1, AttributeStatistic ×5, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×9, SetPosition ×1, StoreNamedAttribute ×3, Switch ×11, CombineXYZ ×5, Math ×21, SeparateXYZ ×4, VectorMath ×18.
  - Repeat: нет.
  - Сопоставляемые области: B032.R1 ([L3813–3831](../reference/dev3/z_bend.py#L3813-L3831)), B032.R2 ([L3832–3842](../reference/dev3/z_bend.py#L3832-L3842)), B032.R3 ([L3843–3847](../reference/dev3/z_bend.py#L3843-L3847)), B032.R4 ([L3848–3856](../reference/dev3/z_bend.py#L3848-L3856)), B032.R5 ([L3857–3878](../reference/dev3/z_bend.py#L3857-L3878)), B032.R6 ([L3879–3885](../reference/dev3/z_bend.py#L3879-L3885)), B032.R7 ([L3886–3894](../reference/dev3/z_bend.py#L3886-L3894)), B032.R8 ([L3896–3898](../reference/dev3/z_bend.py#L3896-L3898)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Guide point count · L3813–3831 · 16"]
 R2["Last outgoing is incoming · L3832–3842 · 17"]
 R3["Penultimate station · L3843–3847 · 20"]
 R4["At or past A · L3848–3856 · 17"]
 R5["Uniform bend basis · L3857–3878 · 16"]
 R6["Exact Uniform validity or remaining validity · L3879–3885 · 16"]
 R7["Ordinary or fully straight endpoint collapse · L3886–3894 · 16"]
 R8["Index sections by monotone reference distance · L3896–3898 · 5"]
 R1 -->|6| R2
 R1 -->|4| R3
 R1 -->|10| R4
 R1 -->|3| R5
 R1 -->|2| R6
 R1 -->|2| R7
 R2 -->|2| R3
 R2 -->|4| R5
 R2 -->|1| R8
 R3 -->|2| R4
 R3 -->|2| R5
 R3 -->|1| R6
 R4 -->|2| R5
 R4 -->|10| R6
 R4 -->|2| R7
 R5 -->|3| R6
 R5 -->|2| R7
 R6 -->|4| R7
 R7 -->|2| R8
 R7 -->|1| O
 R8 -->|1| O
 I -->|3| R1
 I -->|2| R2
 I -->|2| R3
 I -->|4| R4
 I -->|5| R5
 I -->|1| R6
 I -->|5| R7
```

<a id="f-snapcenters"></a>
### F.SnapCenters · L3

**Назначение:** B034 compatible-center Repeat.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B034](DEV3_UML.md#b034) · retain: Native start-center scan and ordered compatible winner; preserve previous/nearest/next behavior. [L3908–3965](../reference/dev3/z_bend.py#L3908-L3965).
  - Контракт источника: входы `stations:GEO (Socket_0)`, `q:FLOAT (Socket_1)`, `r:FLOAT (Socket_2)`, `z0:FLOAT (Socket_3)`, `z1:FLOAT (Socket_4)`, `h0:FLOAT (Socket_5)`, `h1:FLOAT (Socket_6)`, `active0:BOOL (Socket_7)`, `active1:BOOL (Socket_8)`, `cap:FLOAT (Socket_9)`, `rule:INT (Socket_10)`; выходы `found:BOOL (Socket_11)`, `z0_out:FLOAT (Socket_12)`, `z1_out:FLOAT (Socket_13)`.
  - Нативные типы исходной реализации: BooleanMath ×21, Compare ×23, AttributeDomainSize ×2, AttributeStatistic ×5, DeleteGeometry ×8, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SetPosition ×1, Switch ×3, CombineXYZ ×1, Math ×11, SeparateXYZ ×2.
  - Repeat: Scan start centers input ↔ Scan start centers output @ L3927.
  - Сопоставляемые области: B034.R1 ([L3922–3931](../reference/dev3/z_bend.py#L3922-L3931)), B034.R2 ([L3932–3937](../reference/dev3/z_bend.py#L3932-L3937)), B034.R3 ([L3938–3942](../reference/dev3/z_bend.py#L3938-L3942)), B034.R4 ([L3947](../reference/dev3/z_bend.py#L3947)), B034.R5 ([L3948–3950](../reference/dev3/z_bend.py#L3948-L3950)), B034.R6 ([L3951–3953](../reference/dev3/z_bend.py#L3951-L3953)), B034.R7 ([L3954–3955](../reference/dev3/z_bend.py#L3954-L3955)), B034.R8 ([L3958–3961](../reference/dev3/z_bend.py#L3958-L3961)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Station count · L3922–3931 · 12"]
 R2["End candidate row · L3932–3937 · 13"]
 R3["Start half fits · L3938–3942 · 11"]
 R4["direction=add( Direction violations ,violation( Start ,x,i  z0  ,i  active0  ),violation · L3947–3947 · 17"]
 R5["Exact symmetric candidate priority · L3948–3950 · 11"]
 R6["End absolute error · L3951–3953 · 7"]
 R7["Not best  · L3954–3955 · 12"]
 R8["Winner count · L3958–3961 · 5"]
 R1 -->|4| R2
 R1 -->|1| R7
 R1 -->|2| R8
 R2 -->|7| R3
 R2 -->|4| R4
 R2 -->|3| R5
 R2 -->|3| R6
 R2 -->|2| R7
 R3 -->|5| R2
 R3 -->|1| R6
 R3 -->|1| R7
 R4 -->|1| R6
 R4 -->|1| R7
 R5 -->|2| R6
 R5 -->|2| R7
 R6 -->|1| R5
 R6 -->|5| R7
 R7 -->|1| R1
 R7 -->|4| R6
 R8 -->|3| O
 I -->|8| R1
 I -->|2| R2
 I -->|5| R3
 I -->|10| R4
 I -->|7| R5
 I -->|1| R6
```

<a id="f-resolveboundary"></a>
### F.ResolveBoundary · L3

**Назначение:** B031 one active boundary: inverse -> exact original station X -> Station/Knot compatibility -> candidate record. Cross-boundary pair comparisons and tags remain in C.Thickness in original l0/l1/r0/r1 order.

**Вызовы:** T.PairedMap, T.BoundaryCompatible.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Act S original knots and stations] --> P[PairedMap inverse]
 P --> N[Sample nearest station X S]
 N --> X[Exact station X override]
 X --> K[Station compatibility]
 X --> L[Knot compatibility]
 K --> O[Boundary record X S exact and guards]
 L --> O
```

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: B031.R1 ([L4101–4131](../reference/dev3/z_bend.py#L4101-L4131)), B031.R2 ([L4132–4138](../reference/dev3/z_bend.py#L4132-L4138)).

<a id="f-endregion"></a>
### F.EndRegion · L3

**Назначение:** B031 region helper, side-dependent <=/>=, actual shoulder tangent, signed span, exact inner Main and plateau.

**Вызовы:** T.SectionSample, T.ExactBlend.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Main Offset Uniform samples and zone bounds] --> N[Actual outer tangent to perpendicular normal]
 N --> R[Regional Offset on true shoulder]
 R --> B[ExactBlend regional basis]
 I --> F[Signed guarded fraction clamp]
 I --> U[Sample outer Uniform and inner Main]
 U --> ST[Straight endpoint blend]
 F --> ST
 B --> CV[Curved local blend]
 F --> CV
 ST --> Q[Entire transition on shoulder]
 CV --> Q
 Q --> P[Preserve plateau and exact Main at inner]
 B --> P
 P --> O[Regional section basis]
```

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: B031.R6 ([L4204](../reference/dev3/z_bend.py#L4204)), B031.R7 ([L4205](../reference/dev3/z_bend.py#L4205)).

<a id="f-supportstations"></a>
### F.SupportStations · L3

**Назначение:** B037 support station resolver.

**Вызовы:** T.PairedMap.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B037](DEV3_UML.md#b037) · retain: Reference support stations with inverse PairedMap, exact gaps and clamp flags. [L4397–4460](../reference/dev3/z_bend.py#L4397-L4460).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `knots:GEO (Socket_2)`, `mapping_valid:BOOL (Socket_3)`, `start:BOOL (Socket_4)`, `end:BOOL (Socket_5)`, `g0:FLOAT (Socket_6)`, `g1:FLOAT (Socket_7)`; выходы `rows:GEO (Socket_8)`, `valid:BOOL (Socket_9)`, `g0_out:FLOAT (Socket_10)`, `g1_out:FLOAT (Socket_11)`, `clamp0:BOOL (Socket_12)`, `clamp1:BOOL (Socket_13)`.
  - Нативные типы исходной реализации: BooleanMath ×17, Compare ×16, AttributeStatistic ×4, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SetPosition ×1, StoreNamedAttribute ×3, Switch ×8, CombineXYZ ×1, Math ×16.
  - Repeat: нет.
  - Сопоставляемые области: B037.R1 ([L4411–4414](../reference/dev3/z_bend.py#L4411-L4414)), B037.R2 ([L4415–4425](../reference/dev3/z_bend.py#L4415-L4425)), B037.R3 ([L4426–4428](../reference/dev3/z_bend.py#L4426-L4428)), B037.R4 ([L4429–4436](../reference/dev3/z_bend.py#L4429-L4436)), B037.R5 ([L4437–4445](../reference/dev3/z_bend.py#L4437-L4445)), B037.R6 ([L4446–4447](../reference/dev3/z_bend.py#L4446-L4447)), B037.R7 ([L4448–4451](../reference/dev3/z_bend.py#L4448-L4451)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["s=read_point(g, Immutable guide reference S ,MAP_S, FLOAT ) · L4411–4414 · 12"]
 R2["L=point_stat(g, Actual guide end ,i  guide  ,s) · L4415–4425 · 12"]
 R3["enabled.append(and_all(g,key+  positive enabled gap ,side,g.compare(key+  positive gap , · L4426–4428 · 12"]
 R4["Start exact endpoint · L4429–4436 · 10"]
 R5["Support row active · L4437–4445 · 10"]
 R6["Support source positions · L4446–4447 · 10"]
 R7["Guide A nonnegative · L4448–4451 · 8"]
 R1 -->|3| R2
 R1 -->|3| R4
 R1 -->|4| R7
 R2 -->|2| R3
 R2 -->|6| R4
 R2 -->|2| R7
 R2 -->|4| O
 R3 -->|2| R5
 R3 -->|2| R6
 R4 -->|4| R5
 R5 -->|2| R6
 R5 -->|1| R7
 R6 -->|3| R7
 R6 -->|1| O
 R7 -->|5| R6
 R7 -->|1| O
 I -->|2| R1
 I -->|9| R2
 I -->|6| R3
 I -->|1| R5
 I -->|2| R6
```

<a id="f-planarrows"></a>
### F.PlanarRows · L3

**Назначение:** B038 plane record calculation.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B038](DEV3_UML.md#b038) · retain: Actual guide-space support plane records; valid inputs preserved. [L4461–4509](../reference/dev3/z_bend.py#L4461-L4509).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `rows:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`; выходы `planes:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×5, Compare ×11, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×2, Switch ×9, Math ×10, VectorMath ×5.
  - Repeat: нет.
  - Сопоставляемые области: B038.R1 ([L4470–4476](../reference/dev3/z_bend.py#L4470-L4476)), B038.R2 ([L4477–4480](../reference/dev3/z_bend.py#L4477-L4480)), B038.R3 ([L4481–4484](../reference/dev3/z_bend.py#L4481-L4484)), B038.R4 ([L4485–4490](../reference/dev3/z_bend.py#L4485-L4490)), B038.R5 ([L4491–4496](../reference/dev3/z_bend.py#L4491-L4496)), B038.R6 ([L4497–4500](../reference/dev3/z_bend.py#L4497-L4500)), B038.R7 ([L4501–4505](../reference/dev3/z_bend.py#L4501-L4505)), B038.R8 ([L4506](../reference/dev3/z_bend.py#L4506)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Guide point index · L4470–4476 · 11"]
 R2["Jb=point_stat(g, Bend end index ,guide,idx,tag_flag(g, Bend end role ,tags,TAG_B)) · L4477–4480 · 9"]
 R3["End support row · L4481–4484 · 8"]
 R4["Shoulder starting metric · L4485–4490 · 8"]
 R5["Normalize actual shoulder · L4491–4496 · 8"]
 R6["Actual shoulder direction nonzero · L4497–4500 · 8"]
 R7["Invalid plane flag · L4501–4505 · 8"]
 R8["g.put(g.ins(o, planes ),empty_when(g, Defined planes ,valid,planes));g.put(g.ins(o, vali · L4506–4506 · 1"]
 R1 -->|8| R2
 R1 -->|5| R3
 R2 -->|5| R3
 R3 -->|8| R4
 R3 -->|5| R5
 R3 -->|2| R6
 R4 -->|6| R5
 R4 -->|3| R6
 R5 -->|2| R6
 R5 -->|2| R7
 R6 -->|1| R7
 R7 -->|2| R8
 R7 -->|1| O
 R8 -->|1| O
 I -->|2| R1
 I -->|5| R2
 I -->|3| R3
 I -->|3| R7
```

<a id="f-baseplan"></a>
### F.BasePlan · L3

**Назначение:** B041 ordered source cut plan.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B041](DEV3_UML.md#b041) · retain: Mandatory source cuts, optimize only proven redundant basic subdivisions, preserve order and epsilon. [L4294–4396](../reference/dev3/z_bend.py#L4294-L4396).
  - Контракт источника: входы `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`, `optimize:BOOL (Socket_6)`; выходы `plan:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.
  - Нативные типы исходной реализации: BooleanMath ×30, Compare ×29, AttributeDomainSize ×4, AttributeStatistic ×2, DeleteGeometry ×3, InputIndex ×1, InputNamedAttribute ×6, JoinGeometry ×1, SampleIndex ×14, SetPosition ×1, SortElements ×1, StoreNamedAttribute ×4, Switch ×5, CombineXYZ ×1, Math ×9, SeparateXYZ ×2, VectorMath ×10.
  - Repeat: нет.
  - Сопоставляемые области: B041.R1 ([L4311–4323](../reference/dev3/z_bend.py#L4311-L4323)), B041.R2 ([L4334–4337](../reference/dev3/z_bend.py#L4334-L4337)), B041.R3 ([L4338](../reference/dev3/z_bend.py#L4338)), B041.R4 ([L4341–4354](../reference/dev3/z_bend.py#L4341-L4354)), B041.R5 ([L4355–4367](../reference/dev3/z_bend.py#L4355-L4367)), B041.R6 ([L4368–4379](../reference/dev3/z_bend.py#L4368-L4379)), B041.R7 ([L4380–4386](../reference/dev3/z_bend.py#L4380-L4386)), B041.R8 ([L4387–4389](../reference/dev3/z_bend.py#L4387-L4389)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Point index · L4311–4323 · 16"]
 R2["Has preceding station · L4334–4337 · 12"]
 R3["unchanged( Position slope ,P),unchanged( Basis slope ,M)) · L4338–4338 · 28"]
 R4["Union mapped guide and mandatory knots · L4341–4354 · 16"]
 R5["Has previous sorted row · L4355–4367 · 16"]
 R6["Sorted next X gap · L4368–4379 · 16"]
 R7["Section corresponds to mapped station · L4380–4386 · 16"]
 R8["Actual interval nonnegative · L4387–4389 · 3"]
 R1 -->|6| R2
 R1 -->|16| R3
 R1 -->|8| R4
 R1 -->|12| R5
 R1 -->|3| R6
 R1 -->|6| R7
 R2 -->|1| R4
 R3 -->|2| R2
 R4 -->|6| R5
 R4 -->|3| R6
 R5 -->|8| R6
 R5 -->|1| R7
 R6 -->|1| R7
 R6 -->|1| R8
 R7 -->|2| R8
 R7 -->|1| O
 R8 -->|2| R7
 R8 -->|1| O
 I -->|4| R1
 I -->|1| R2
 I -->|6| R3
 I -->|4| R4
 I -->|4| R7
 I -->|2| R8
```

<a id="f-followunion"></a>
### F.FollowUnion · L3

**Назначение:** B042 Follow Profile union.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B042](DEV3_UML.md#b042) · retain: Union support rows before island filtering; same domain, priorities and exact dedup. [L4588–4645](../reference/dev3/z_bend.py#L4588-L4645).
  - Контракт источника: входы `base_plan:GEO (Socket_0)`, `base_valid:BOOL (Socket_1)`, `rows:GEO (Socket_2)`, `support_valid:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`; выходы `plan:GEO (Socket_6)`, `valid:BOOL (Socket_7)`.
  - Нативные типы исходной реализации: BooleanMath ×6, Compare ×9, AccumulateField ×4, AttributeStatistic ×1, DeleteGeometry ×2, InputIndex ×1, InputNamedAttribute ×3, JoinGeometry ×1, RemoveAttribute ×1, SampleIndex ×1, SetPosition ×1, SortElements ×1, StoreNamedAttribute ×5, Switch ×3, CombineXYZ ×1, Math ×2.
  - Repeat: нет.
  - Сопоставляемые области: B042.R1 ([L4601–4608](../reference/dev3/z_bend.py#L4601-L4608)), B042.R2 ([L4609–4615](../reference/dev3/z_bend.py#L4609-L4615)), B042.R3 ([L4616–4626](../reference/dev3/z_bend.py#L4616-L4626)), B042.R4 ([L4627–4632](../reference/dev3/z_bend.py#L4627-L4632)), B042.R5 ([L4633–4639](../reference/dev3/z_bend.py#L4633-L4639)), B042.R6 ([L4640–4641](../reference/dev3/z_bend.py#L4640-L4641)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["After actual minimum · L4601–4608 · 8"]
 R2["Not interior · L4609–4615 · 8"]
 R3["First row · L4616–4626 · 8"]
 R4["First row in cluster · L4627–4632 · 8"]
 R5["Not canonical row · L4633–4639 · 8"]
 R6["No multi-base conflict · L4640–4641 · 2"]
 R1 -->|5| R2
 R1 -->|3| R3
 R1 -->|1| R4
 R2 -->|3| R3
 R2 -->|1| R4
 R2 -->|1| R5
 R3 -->|5| R4
 R4 -->|2| R5
 R4 -->|1| R6
 R5 -->|2| R6
 R5 -->|1| O
 R6 -->|1| R5
 R6 -->|1| O
 I -->|4| R1
 I -->|2| R5
```

<a id="f-filterplan"></a>
### F.FilterPlan · L3

**Назначение:** B044 original island filter.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B044](DEV3_UML.md#b044) · retain: Filter same finalized rows within actual original-island bounds; no recalculation of canonical positions. [L4705–4724](../reference/dev3/z_bend.py#L4705-L4724).
  - Контракт источника: входы `rows:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `min_x:FLOAT (Socket_2)`, `max_x:FLOAT (Socket_3)`; выходы `plan:GEO (Socket_4)`, `valid:BOOL (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×3, Compare ×3, DeleteGeometry ×1, InputNamedAttribute ×1, Switch ×1.
  - Repeat: нет.
  - Сопоставляемые области: B044.R1 ([L4711–4715](../reference/dev3/z_bend.py#L4711-L4715)), B044.R2 ([L4716](../reference/dev3/z_bend.py#L4716)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Above island lower · L4711–4715 · 8"]
 R2["g.put(g.ins(o, plan ),empty_when(g, Valid filtered plan only ,valid,plan)) · L4716–4716 · 1"]
 R1 -->|2| R2
 R1 -->|1| O
 R2 -->|1| O
 I -->|6| R1
```

<a id="f-xcut"></a>
### F.XCut · L3

**Назначение:** B047 X-plane cutter; native Boolean, domain captures, weld.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B047](DEV3_UML.md#b047) · retain: Exact native Mesh Boolean, cutter plane, captures and weld choices; preserve defer_weld. [L2887–3139](../reference/dev3/z_bend.py#L2887-L3139).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `x:DIST (Socket_1)`, `defer_weld:BOOL (Socket_2)`, `bound_min:VECTOR (Socket_3)`, `bound_max:VECTOR (Socket_4)`; выходы `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutter:GEO (Socket_7)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×18, AttributeDomainSize ×2, AttributeStatistic ×1, BoundBox ×1, CaptureAttribute ×1, CornersOfFace ×2, DeleteGeometry ×6, FieldAtIndex ×2, FieldOnDomain ×1, InputIndex ×2, InputMeshEdgeNeighbors ×3, InputMeshVertexNeighbors ×2, InputNamedAttribute ×3, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, MeshBoolean ×2, MeshCircle ×1, SetPosition ×2, StoreNamedAttribute ×2, Switch ×7, CombineXYZ ×2, Math ×18, SeparateXYZ ×3.
  - Repeat: нет.
  - Сопоставляемые области: B047.R1 ([L2918–2944](../reference/dev3/z_bend.py#L2918-L2944)), B047.R2 ([L2945–3006](../reference/dev3/z_bend.py#L2945-L3006)), B047.R3 ([L3007–3026](../reference/dev3/z_bend.py#L3007-L3026)), B047.R4 ([L3027–3038](../reference/dev3/z_bend.py#L3027-L3038)), B047.R5 ([L3039–3057](../reference/dev3/z_bend.py#L3039-L3057)), B047.R6 ([L3061–3081](../reference/dev3/z_bend.py#L3061-L3081)), B047.R7 ([L3082–3086](../reference/dev3/z_bend.py#L3082-L3086)), B047.R8 ([L3109–3114](../reference/dev3/z_bend.py#L3109-L3114)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Mark original edges · L2918–2944 · 14"]
 R2["Triangle from Mesh Circle · L2945–3006 · 12"]
 R3["Triangle Y by vertex · L3007–3026 · 12"]
 R4["Join both FLOAT partitions · L3027–3038 · 12"]
 R5["New cut boundary · L3039–3057 · 17"]
 R6["Leave partitions unwelded until island end · L3061–3081 · 12"]
 R7["Retained source face mark · L3082–3086 · 6"]
 R8["Count original source faces · L3109–3114 · 7"]
 R1 -->|9| R2
 R1 -->|3| R3
 R1 -->|1| R5
 R1 -->|1| R8
 R2 -->|8| R3
 R3 -->|4| R4
 R3 -->|1| O
 R4 -->|5| R5
 R5 -->|6| R6
 R6 -->|4| R7
 R6 -->|1| R8
 R6 -->|1| O
 R7 -->|1| R6
 R7 -->|1| R8
 R8 -->|1| O
 I -->|5| R1
 I -->|1| R3
 I -->|2| R5
 I -->|1| R6
```

<a id="f-xbirth"></a>
### F.XBirth · L3

**Назначение:** B049 X-cut birth evidence.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B049](DEV3_UML.md#b049) · retain: Point/edge birth against immutable prior stage; preserve attribute domains and station. [L3170–3245](../reference/dev3/z_bend.py#L3170-L3245).
  - Контракт источника: входы `mesh:GEO (Socket_0)`, `prior:GEO (Socket_1)`, `step:INT (Socket_2)`, `station:FLOAT (Socket_3)`; выходы `mesh_out:GEO (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×6, Compare ×8, AttributeDomainSize ×1, CaptureAttribute ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×6, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×5, Math ×15, SeparateXYZ ×3, VectorMath ×20.
  - Repeat: нет.
  - Сопоставляемые области: B049.R1 ([L3181–3189](../reference/dev3/z_bend.py#L3181-L3189)), B049.R2 ([L3190–3211](../reference/dev3/z_bend.py#L3190-L3211)), B049.R3 ([L3212–3219](../reference/dev3/z_bend.py#L3212-L3219)), B049.R4 ([L3226](../reference/dev3/z_bend.py#L3226)), B049.R5 ([L3227–3228](../reference/dev3/z_bend.py#L3227-L3228)), B049.R6 ([L3229–3238](../reference/dev3/z_bend.py#L3229-L3238)), B049.R7 ([L3239–3241](../reference/dev3/z_bend.py#L3239-L3241)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual output position · L3181–3189 · 11"]
 R2["At current actual plane · L3190–3211 · 11"]
 R3["Nearest previous actual edge · L3212–3219 · 7"]
 R4["a_in=on_ancestor( First endpoint ,ea);b_in=on_ancestor( Second endpoint ,eb) · L3226–3226 · 18"]
 R5["Previous edge count · L3227–3228 · 10"]
 R6["Prior edges exist · L3229–3238 · 15"]
 R7["Unproven edge birth stays unknown · L3239–3241 · 3"]
 R1 -->|5| R2
 R2 -->|3| R3
 R2 -->|4| R4
 R2 -->|2| R5
 R2 -->|2| R6
 R2 -->|1| R7
 R3 -->|10| R4
 R3 -->|5| R5
 R3 -->|1| R7
 R4 -->|2| R6
 R5 -->|2| R6
 R6 -->|2| R7
 R7 -->|1| O
 I -->|5| R1
 I -->|3| R2
 I -->|4| R3
 I -->|1| R5
 I -->|2| R6
 I -->|1| R7
```

<a id="f-classifyslice"></a>
### F.ClassifySlice · L3

**Назначение:** B051 lines 3505-3522: classify source X and birth plane; return marked GEO, normal and candidate count.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B051](DEV3_UML.md#b051) · split: Separate classification from common certified cleanup repeat. Preserve point/edge reference, X stamp, candidate count and normal. [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `plan:GEO (Socket_2)`; выходы `mesh:GEO (Socket_3)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×10, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×5, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×1, SampleNearest ×1, StoreNamedAttribute ×2, Switch ×5, CombineXYZ ×1, Math ×4, SeparateXYZ ×2.
  - Repeat: Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output @ L3525.
  - Сопоставляемые области: B051.R1 ([L3505–3516](../reference/dev3/z_bend.py#L3505-L3516)), B051.R2 ([L3518–3521](../reference/dev3/z_bend.py#L3518-L3521)), B051.R3 ([L3522](../reference/dev3/z_bend.py#L3522)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B051 D08 Cleanup slice vertices"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="f-classifyplanar"></a>
### F.ClassifyPlanar · L3

**Назначение:** B059 lines 3505-3522: classify signed plane and origin; same marked GEO/count/normal interface but different field math.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B059](DEV3_UML.md#b059) · split: Planar classification uses p,n and immutable reference; shared certified repeat uses its own normal and potential count. [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `p:VECTOR (Socket_2)`, `n:VECTOR (Socket_3)`; выходы `mesh:GEO (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×7, Compare ×9, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×4, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, StoreNamedAttribute ×2, Switch ×5, Math ×1, VectorMath ×2.
  - Repeat: Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output @ L3525.
  - Сопоставляемые области: B059.R1 ([L3505–3516](../reference/dev3/z_bend.py#L3505-L3516)), B059.R2 ([L3522](../reference/dev3/z_bend.py#L3522)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B059 D10 Cleanup support vertices"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="f-cleanupcertified"></a>
### F.CleanupCertified · L3

**Назначение:** B051/B059 repeat suffix and B052 one dissolve body. One definition called for each half/planar request; each evaluated on own geometry. Keep Continue state and original count.

**Вызовы:** T.UVLinearity.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 I[Marked mesh normal potential count] --> R[Native Repeat with Continue]
 R --> C[One certified dissolve: B052]
 C --> U[UVLinearity]
 U --> D[Verify attributes and safe rollback]
 D --> S[Continue flag and new mesh]
 S --> R
 R --> O[Cleaned mesh]
```

- [B051](DEV3_UML.md#b051) · split: Separate classification from common certified cleanup repeat. Preserve point/edge reference, X stamp, candidate count and normal. [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `plan:GEO (Socket_2)`; выходы `mesh:GEO (Socket_3)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×10, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×5, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×1, SampleNearest ×1, StoreNamedAttribute ×2, Switch ×5, CombineXYZ ×1, Math ×4, SeparateXYZ ×2.
  - Repeat: Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output @ L3525.
  - Сопоставляемые области: B051.R4 ([L3523–3530](../reference/dev3/z_bend.py#L3523-L3530)).

- [B052](DEV3_UML.md#b052) · inline_body: Inline one dissolve transaction inside common cleanup Repeat; call leaf UVLinearity. Preserve candidate ordering, rollback and all attribute restoration. [L3338–3500](../reference/dev3/z_bend.py#L3338-L3500).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `normal:VECTOR (Socket_1)`; выходы `mesh:GEO (Socket_2)`, `more:BOOL (Socket_3)`.
  - Нативные типы исходной реализации: BooleanMath ×43, Compare ×46, AttributeDomainSize ×2, AttributeStatistic ×6, CornersOfVertex ×2, EdgesOfVertex ×4, FaceOfCorner ×1, FieldAtIndex ×25, InputIndex ×2, InputMeshEdgeNeighbors ×1, InputMeshEdgeVertices ×1, InputMeshFaceIsPlanar ×1, InputMeshFaceNeighbors ×1, InputMeshVertexNeighbors ×2, InputNamedAttribute ×14, InputPosition ×1, MergeByDistance ×1, OffsetCornerInFace ×2, RemoveAttribute ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×5, Switch ×15, TransferAttributes ×1, VertexOfCorner ×1, Math ×5, VectorMath ×14.
  - Repeat: нет.
  - Сопоставляемые области: B052.R1 ([L3349–3372](../reference/dev3/z_bend.py#L3349-L3372)), B052.R2 ([L3373–3394](../reference/dev3/z_bend.py#L3373-L3394)), B052.R3 ([L3395–3397](../reference/dev3/z_bend.py#L3395-L3397)), B052.R4 ([L3398–3406](../reference/dev3/z_bend.py#L3398-L3406)), B052.R5 ([L3409–3435](../reference/dev3/z_bend.py#L3409-L3435)), B052.R6 ([L3436–3457](../reference/dev3/z_bend.py#L3436-L3457)), B052.R7 ([L3458–3480](../reference/dev3/z_bend.py#L3458-L3480)), B052.R8 ([L3481–3496](../reference/dev3/z_bend.py#L3481-L3496)).

- [B059](DEV3_UML.md#b059) · split: Planar classification uses p,n and immutable reference; shared certified repeat uses its own normal and potential count. [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `p:VECTOR (Socket_2)`, `n:VECTOR (Socket_3)`; выходы `mesh:GEO (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×7, Compare ×9, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×4, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, StoreNamedAttribute ×2, Switch ×5, Math ×1, VectorMath ×2.
  - Repeat: Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output @ L3525.
  - Сопоставляемые области: B059.R3 ([L3523–3530](../reference/dev3/z_bend.py#L3523-L3530)).

<a id="f-seamagreement"></a>
### F.SeamAgreement · L3

**Назначение:** B054 current seam certificate.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B054](DEV3_UML.md#b054) · retain: Compare actual seam sets before accepting cleaned halves; preserve edge/point evidence. [L3535–3577](../reference/dev3/z_bend.py#L3535-L3577).
  - Контракт источника: входы `left:GEO (Socket_0)`, `right:GEO (Socket_1)`, `step:INT (Socket_2)`; выходы `agree:BOOL (Socket_3)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×14, AttributeDomainSize ×2, AttributeStatistic ×2, InputMeshEdgeNeighbors ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×1, SampleIndex ×4, SampleNearest ×2, SeparateGeometry ×2, Switch ×4, VectorMath ×10.
  - Repeat: нет.
  - Сопоставляемые области: B054.R1 ([L3543–3554](../reference/dev3/z_bend.py#L3543-L3554)), B054.R2 ([L3555–3572](../reference/dev3/z_bend.py#L3555-L3572)), B054.R3 ([L3573](../reference/dev3/z_bend.py#L3573)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Only current cut edges · L3543–3554 · 9"]
 R2["Actual seam edge endpoints · L3555–3572 · 4"]
 R3["Only compare equally segmented seams · L3573–3573 · 38"]
 R1 -->|2| R2
 R1 -->|9| R3
 R2 -->|15| R3
 R3 -->|1| O
 I -->|3| R1
```

<a id="f-planarcut"></a>
### F.PlanarCut · L3

**Назначение:** B057 planar cutter, distinct p,n contract.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B057](DEV3_UML.md#b057) · retain: Planar variant of native cutter with p,n; same shared Python builder allowed, not same physical query. [L2887–3139](../reference/dev3/z_bend.py#L2887-L3139).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `p:VECTOR (Socket_1)`, `n:VECTOR (Socket_2)`; выходы `cut:GEO (Socket_3)`, `valid:BOOL (Socket_4)`, `cutter:GEO (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×5, Compare ×18, AccumulateField ×2, AttributeDomainSize ×2, AttributeStatistic ×6, DeleteGeometry ×6, FaceOfCorner ×1, InputIndex ×2, InputMeshEdgeNeighbors ×2, InputMeshVertexNeighbors ×2, InputNamedAttribute ×3, InputPosition ×2, JoinGeometry ×1, MergeByDistance ×1, MeshBoolean ×2, MeshCircle ×1, SetPosition ×1, StoreNamedAttribute ×2, Switch ×5, CombineXYZ ×2, Math ×17, SeparateXYZ ×2, VectorMath ×7.
  - Repeat: нет.
  - Сопоставляемые области: B057.R1 ([L2924–2934](../reference/dev3/z_bend.py#L2924-L2934)), B057.R2 ([L2942–2945](../reference/dev3/z_bend.py#L2942-L2945)), B057.R3 ([L2997–3007](../reference/dev3/z_bend.py#L2997-L3007)), B057.R4 ([L3008–3026](../reference/dev3/z_bend.py#L3008-L3026)), B057.R5 ([L3027–3034](../reference/dev3/z_bend.py#L3027-L3034)), B057.R6 ([L3050–3057](../reference/dev3/z_bend.py#L3050-L3057)), B057.R7 ([L3089–3101](../reference/dev3/z_bend.py#L3089-L3101)), B057.R8 ([L3102–3114](../reference/dev3/z_bend.py#L3102-L3114)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Transverse plane unit axis · L2924–2934 · 12"]
 R2["Y span · L2942–2945 · 8"]
 R3["Twice envelope padding · L2997–3007 · 13"]
 R4["Triangle Z by vertex · L3008–3026 · 13"]
 R5["Join both FLOAT partitions · L3027–3034 · 12"]
 R6["Distance to current plane · L3050–3057 · 9"]
 R7["Actual post-merge corner index · L3089–3101 · 12"]
 R8["Post-merge source provenance · L3102–3114 · 13"]
 R1 -->|5| R2
 R1 -->|2| R3
 R1 -->|3| R4
 R1 -->|1| R8
 R2 -->|8| R3
 R2 -->|1| R4
 R3 -->|4| R4
 R4 -->|4| R5
 R4 -->|1| O
 R5 -->|2| R6
 R5 -->|2| R7
 R6 -->|1| R7
 R6 -->|2| R8
 R6 -->|1| O
 R7 -->|1| R8
 R8 -->|1| O
 I -->|3| R1
 I -->|1| R4
 I -->|2| R5
```

<a id="f-planarbirth"></a>
### F.PlanarBirth · L3

**Назначение:** B058 support birth.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B058](DEV3_UML.md#b058) · retain: Planar birth evidence with plane origin/normal; distinguish support and X-cut attributes. [L3170–3245](../reference/dev3/z_bend.py#L3170-L3245).
  - Контракт источника: входы `mesh:GEO (Socket_0)`, `prior:GEO (Socket_1)`, `step:INT (Socket_2)`, `station:FLOAT (Socket_3)`, `p:VECTOR (Socket_4)`, `n:VECTOR (Socket_5)`; выходы `mesh_out:GEO (Socket_6)`.
  - Нативные типы исходной реализации: BooleanMath ×6, Compare ×8, AttributeDomainSize ×1, CaptureAttribute ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×6, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×5, Math ×12, VectorMath ×26.
  - Repeat: нет.
  - Сопоставляемые области: B058.R1 ([L3181–3189](../reference/dev3/z_bend.py#L3181-L3189)), B058.R2 ([L3190–3211](../reference/dev3/z_bend.py#L3190-L3211)), B058.R3 ([L3212–3219](../reference/dev3/z_bend.py#L3212-L3219)), B058.R4 ([L3226](../reference/dev3/z_bend.py#L3226)), B058.R5 ([L3227–3228](../reference/dev3/z_bend.py#L3227-L3228)), B058.R6 ([L3229–3238](../reference/dev3/z_bend.py#L3229-L3238)), B058.R7 ([L3239–3241](../reference/dev3/z_bend.py#L3239-L3241)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual output position · L3181–3189 · 11"]
 R2["At current actual plane · L3190–3211 · 11"]
 R3["Nearest previous actual edge · L3212–3219 · 7"]
 R4["a_in=on_ancestor( First endpoint ,ea);b_in=on_ancestor( Second endpoint ,eb) · L3226–3226 · 18"]
 R5["Previous edge count · L3227–3228 · 10"]
 R6["Prior edges exist · L3229–3238 · 15"]
 R7["Unproven edge birth stays unknown · L3239–3241 · 3"]
 R1 -->|5| R2
 R2 -->|3| R3
 R2 -->|4| R4
 R2 -->|2| R5
 R2 -->|2| R6
 R2 -->|1| R7
 R3 -->|10| R4
 R3 -->|5| R5
 R3 -->|1| R7
 R4 -->|2| R6
 R5 -->|2| R6
 R6 -->|2| R7
 R7 -->|1| O
 I -->|6| R1
 I -->|3| R2
 I -->|4| R3
 I -->|1| R5
 I -->|4| R6
 I -->|1| R7
```

<a id="f-reflection"></a>
### F.Reflection · L3

**Назначение:** B061 actual reflection witness, five independent query pairs.

**Вызовы:** T.PairedMap, T.DeformSections.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B061](DEV3_UML.md#b061) · retain: Five actual mapped/reflected deform queries, not one cached field evaluated on different geometry. [L4981–5059](../reference/dev3/z_bend.py#L4981-L5059).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `stations:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `angle:ANGLE (Socket_6)`, `depth:DIST (Socket_7)`, `tol:FLOAT (Socket_8)`, `section_table:GEO (Socket_9)`, `sections_valid:BOOL (Socket_10)`; выходы `rows:GEO (Socket_11)`, `origin:VECTOR (Socket_12)`, `normal:VECTOR (Socket_13)`, `defined:BOOL (Socket_14)`, `valid:BOOL (Socket_15)`, `error:FLOAT (Socket_16)`.
  - Нативные типы исходной реализации: BooleanMath ×11, Compare ×7, AttributeStatistic ×1, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×6, JoinGeometry ×1, MeshLine ×1, SampleIndex ×6, SetPosition ×6, StoreNamedAttribute ×4, Switch ×1, CombineXYZ ×6, Math ×5, SeparateXYZ ×5, VectorMath ×15.
  - Repeat: нет.
  - Сопоставляемые области: B061.R1 ([L5005–5018](../reference/dev3/z_bend.py#L5005-L5018)), B061.R2 ([L5019–5028](../reference/dev3/z_bend.py#L5019-L5028)), B061.R3 ([L5029–5034](../reference/dev3/z_bend.py#L5029-L5034)), B061.R4 ([L5037](../reference/dev3/z_bend.py#L5037)), B061.R5 ([L5038](../reference/dev3/z_bend.py#L5038)), B061.R6 ([L5040–5044](../reference/dev3/z_bend.py#L5040-L5044)), B061.R7 ([L5045–5049](../reference/dev3/z_bend.py#L5045-L5049)), B061.R8 ([L5050–5054](../reference/dev3/z_bend.py#L5050-L5054)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Nonzero source interval · L5005–5018 · 14"]
 R2["Actual evaluated sample Position · L5019–5028 · 11"]
 R3["All actual mapping and guide breakpoints · L5029–5034 · 10"]
 R4["L=evaluate_at( Direct depth  +str(k),rows,xfield,float(k),i  depth  ) · L5037–5037 · 12"]
 R5["R=evaluate_at( Mirrored depth  +str(k),rows,mirror,float(k),i  depth  ) · L5038–5038 · 12"]
 R6["Relative actual sample  · L5040–5044 · 12"]
 R7["Twice sample signed distance  · L5045–5049 · 13"]
 R8["All samples satisfy diagnostic bound · L5050–5054 · 4"]
 R1 -->|5| R2
 R1 -->|4| R3
 R1 -->|4| R4
 R1 -->|2| R5
 R1 -->|4| R6
 R2 -->|1| R3
 R2 -->|10| R6
 R2 -->|1| R7
 R2 -->|2| R8
 R2 -->|3| O
 R3 -->|2| R4
 R3 -->|4| R5
 R3 -->|1| R7
 R3 -->|1| R8
 R4 -->|2| R6
 R4 -->|2| R7
 R5 -->|2| R6
 R5 -->|2| R7
 R6 -->|6| R7
 R7 -->|2| R6
 R7 -->|2| R8
 R7 -->|2| O
 R8 -->|1| R7
 R8 -->|1| O
 I -->|9| R1
 I -->|6| R3
 I -->|8| R4
 I -->|8| R5
 I -->|1| R7
 I -->|1| R8
```

<a id="f-ngoncycles"></a>
### F.NgonCycles · L3

**Назначение:** B064 native correspondence.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B064](DEV3_UML.md#b064) · retain: Actual polygon cycle matching with two native Repeat regions and reciprocal reflection. [L5366–5479](../reference/dev3/z_bend.py#L5366-L5479).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`, `origin:VECTOR (Socket_2)`, `normal:VECTOR (Socket_3)`, `tol:FLOAT (Socket_4)`; выходы `mesh:GEO (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×12, Compare ×14, AccumulateField ×1, AttributeDomainSize ×2, CornersOfFace ×3, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×8, InputPosition ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×10, StoreNamedAttribute ×9, Switch ×3, CombineXYZ ×1, Math ×9, SeparateXYZ ×1, VectorMath ×8.
  - Repeat: Every actual candidate polygon input ↔ Every actual candidate polygon output @ L5429; Every actual cyclic reversal shift input ↔ Every actual cyclic reversal shift output @ L5437.
  - Сопоставляемые области: B064.R1 ([L5379–5400](../reference/dev3/z_bend.py#L5379-L5400)), B064.R2 ([L5401–5411](../reference/dev3/z_bend.py#L5401-L5411)), B064.R3 ([L5412–5427](../reference/dev3/z_bend.py#L5412-L5427)), B064.R4 ([L5429–5441](../reference/dev3/z_bend.py#L5429-L5441)), B064.R5 ([L5442–5448](../reference/dev3/z_bend.py#L5442-L5448)), B064.R6 ([L5449–5459](../reference/dev3/z_bend.py#L5449-L5459)), B064.R7 ([L5460–5469](../reference/dev3/z_bend.py#L5460-L5469)), B064.R8 ([L5470–5472](../reference/dev3/z_bend.py#L5470-L5472)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L5379–5400 · 12"]
 R2["Nonnegative diagnostic match tolerance · L5401–5411 · 12"]
 R3["Actual final corner reflection · L5412–5427 · 12"]
 R4["Candidate repeat only in supported range · L5429–5441 · 12"]
 R5["Actual reversed cyclic ordinal · L5442–5448 · 12"]
 R6["Count mismatched corners for each actual FACE · L5449–5459 · 13"]
 R7["Current shift hit FACE · L5460–5469 · 13"]
 R8["Mate maps to current FACE · L5470–5472 · 5"]
 R1 -->|11| R2
 R1 -->|4| R3
 R1 -->|4| R4
 R1 -->|2| R5
 R1 -->|4| R6
 R1 -->|1| R8
 R2 -->|1| R1
 R2 -->|2| R3
 R2 -->|1| R4
 R2 -->|2| R5
 R2 -->|1| R6
 R3 -->|3| R4
 R3 -->|1| R5
 R4 -->|4| R5
 R4 -->|2| R6
 R4 -->|3| R7
 R4 -->|3| R8
 R5 -->|1| R6
 R6 -->|5| R7
 R7 -->|1| R4
 R7 -->|6| R8
 R8 -->|2| R7
 R8 -->|1| O
 I -->|3| R1
 I -->|4| R2
 I -->|2| R3
 I -->|2| R4
 I -->|4| R5
 I -->|1| R6
```

<a id="f-convex"></a>
### F.Convex · L3

**Назначение:** B065 actual convex polygon witness.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B065](DEV3_UML.md#b065) · retain: Actual polygon convexity and oriented half-space certificate. [L5480–5547](../reference/dev3/z_bend.py#L5480-L5547).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`; выходы `mesh:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×10, AccumulateField ×1, AttributeDomainSize ×1, AttributeStatistic ×1, CornersOfFace ×2, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, InputNormal ×1, InputPosition ×1, OffsetCornerInFace ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×6, StoreNamedAttribute ×2, Math ×2, VectorMath ×7.
  - Repeat: Every actual boundary vertex input ↔ Every actual boundary vertex output @ L5512.
  - Сопоставляемые области: B065.R1 ([L5492–5504](../reference/dev3/z_bend.py#L5492-L5504)), B065.R2 ([L5505–5512](../reference/dev3/z_bend.py#L5505-L5512)), B065.R3 ([L5513–5522](../reference/dev3/z_bend.py#L5513-L5522)), B065.R4 ([L5523–5528](../reference/dev3/z_bend.py#L5523-L5528)), B065.R5 ([L5529–5534](../reference/dev3/z_bend.py#L5529-L5534)), B065.R6 ([L5535–5540](../reference/dev3/z_bend.py#L5535-L5540)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L5492–5504 · 9"]
 R2["Finite private address range · L5505–5512 · 9"]
 R3["Next actual boundary corner · L5513–5522 · 8"]
 R4["Absolute distance to actual polygon plane · L5523–5528 · 9"]
 R5["Candidate is next endpoint · L5529–5534 · 8"]
 R6["Actual polygon bad-corner count · L5535–5540 · 7"]
 R1 -->|5| R2
 R1 -->|10| R3
 R1 -->|3| R4
 R1 -->|3| R6
 R2 -->|4| R1
 R2 -->|1| R3
 R2 -->|1| R5
 R2 -->|1| R6
 R2 -->|1| O
 R3 -->|7| R4
 R3 -->|3| R5
 R4 -->|3| R5
 R5 -->|1| R4
 R5 -->|1| R6
 R6 -->|1| R2
 I -->|1| R1
 I -->|3| R2
 I -->|5| R3
 I -->|1| R5
 I -->|1| R6
```

<a id="f-simple"></a>
### F.Simple · L3

**Назначение:** B066 actual simplicity.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B066](DEV3_UML.md#b066) · retain: Actual simple planar polygon certificate; nonadjacent segment scan. [L5548–5633](../reference/dev3/z_bend.py#L5548-L5633).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`; выходы `mesh:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×32, Compare ×31, AccumulateField ×1, AttributeDomainSize ×1, AttributeStatistic ×1, CornersOfFace ×2, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceArea ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, InputNormal ×1, InputPosition ×1, OffsetCornerInFace ×3, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×8, StoreNamedAttribute ×2, Math ×2, VectorMath ×37.
  - Repeat: Check every actual nonadjacent boundary segment input ↔ Check every actual nonadjacent boundary segment output @ L5582.
  - Сопоставляемые области: B066.R1 ([L5560–5578](../reference/dev3/z_bend.py#L5560-L5578)), B066.R2 ([L5579–5590](../reference/dev3/z_bend.py#L5579-L5590)), B066.R3 ([L5596](../reference/dev3/z_bend.py#L5596)), B066.R4 ([L5597](../reference/dev3/z_bend.py#L5597)), B066.R5 ([L5603](../reference/dev3/z_bend.py#L5603)), B066.R6 ([L5606–5613](../reference/dev3/z_bend.py#L5606-L5613)), B066.R7 ([L5614–5623](../reference/dev3/z_bend.py#L5614-L5623)), B066.R8 ([L5624–5626](../reference/dev3/z_bend.py#L5624-L5626)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L5560–5578 · 17"]
 R2["Actual maximum polygon boundary size · L5579–5590 · 15"]
 R3["ABC=orient( ABC ,A,B,C);ABD=orient( ABD ,A,B,D);CDA=orient( CDA ,C,D,A);CDB=orient( CDB  · L5596–5596 · 16"]
 R4["proper=and_all(g, Actual proper segment crossing ,opposite( C-D against AB ,ABC,ABD),opp · L5597–5597 · 15"]
 R5["touches=g.boolean(key+  or prior touching , OR ,touches,onseg(key,a,b,p,v)) · L5603–5603 · 28"]
 R6["Shared endpoint  · L5606–5613 · 17"]
 R7["Adjacent edges oppose · L5614–5623 · 17"]
 R8["No bad actual corners · L5624–5626 · 4"]
 R1 -->|14| R2
 R1 -->|5| R3
 R1 -->|4| R5
 R1 -->|4| R6
 R1 -->|5| R7
 R2 -->|15| R3
 R2 -->|12| R5
 R2 -->|9| R6
 R2 -->|6| R7
 R2 -->|1| R8
 R2 -->|1| O
 R3 -->|8| R4
 R3 -->|4| R5
 R4 -->|1| R6
 R5 -->|1| R6
 R6 -->|4| R7
 R7 -->|1| R6
 R7 -->|1| R8
 R8 -->|1| R2
 I -->|2| R1
 I -->|8| R2
 I -->|3| R7
```

<a id="f-ngonbeauty"></a>
### F.NgonBeauty · L3

**Назначение:** B067 native BEAUTY and child witness.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B067](DEV3_UML.md#b067) · retain: Native BEAUTY candidate with actual ordinal/child verification; two native Repeat regions. [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×19, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.
  - Repeat: Every actual native triangle candidate input ↔ Every actual native triangle candidate output @ L6182; Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output @ L6208.
  - Сопоставляемые области: B067.R1 ([L6123–6150](../reference/dev3/z_bend.py#L6123-L6150)), B067.R2 ([L6151–6157](../reference/dev3/z_bend.py#L6151-L6157)), B067.R3 ([L6161–6165](../reference/dev3/z_bend.py#L6161-L6165)), B067.R4 ([L6178–6188](../reference/dev3/z_bend.py#L6178-L6188)), B067.R5 ([L6192–6194](../reference/dev3/z_bend.py#L6192-L6194)), B067.R6 ([L6195–6214](../reference/dev3/z_bend.py#L6195-L6214)), B067.R7 ([L6215–6234](../reference/dev3/z_bend.py#L6215-L6234)), B067.R8 ([L6235–6248](../reference/dev3/z_bend.py#L6235-L6248)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L6123–6150 · 21"]
 R2["Native child exactly triangle · L6151–6157 · 26"]
 R3["Reflect original ordinal  · L6161–6165 · 14"]
 R4["Native child triangle · L6178–6188 · 19"]
 R5["for l,q in enumerate(Q):same=g.boolean(f Compare reflected {k} to candidate {l} , OR ,sa · L6192–6194 · 24"]
 R6["Candidate is actual mate FACE child · L6195–6214 · 21"]
 R7["One actual reflected native triangle · L6215–6234 · 20"]
 R8["Update emission evidence for current FACE · L6235–6248 · 13"]
 R1 -->|16| R2
 R1 -->|10| R3
 R1 -->|17| R4
 R1 -->|1| R5
 R1 -->|3| R6
 R1 -->|2| R7
 R1 -->|1| R8
 R2 -->|1| R1
 R2 -->|4| R3
 R2 -->|1| R5
 R3 -->|1| R4
 R3 -->|9| R5
 R4 -->|9| R5
 R4 -->|3| R6
 R4 -->|3| R7
 R4 -->|1| O
 R5 -->|1| R6
 R6 -->|1| R4
 R6 -->|2| R5
 R6 -->|7| R7
 R6 -->|3| R8
 R7 -->|2| R6
 R7 -->|2| R8
 R8 -->|1| R7
 R8 -->|1| O
 I -->|5| R1
 I -->|3| R6
 I -->|1| R7
```

<a id="f-commonfeasibility"></a>
### F.CommonFeasibility · L3

**Назначение:** B068 actual interval feasibility.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B068](DEV3_UML.md#b068) · retain: Actual interval feasibility: polygon, subchain spans, internal triangle split ordinals; three native Repeat regions. [L5634–5758](../reference/dev3/z_bend.py#L5634-L5758).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`.
  - Нативные типы исходной реализации: BooleanMath ×19, Compare ×14, AttributeDomainSize ×2, CornersOfFace ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×12, InputNormal ×1, InputPosition ×1, MeshLine ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×3, RepeatOutput ×3, SampleIndex ×21, StoreNamedAttribute ×5, Switch ×3, Math ×27, VectorMath ×8.
  - Repeat: Solve each actual polygon correspondence input ↔ Solve each actual polygon correspondence output @ L5684; Increasing polygon subchain spans input ↔ Increasing polygon subchain spans output @ L5715; All internal triangle split ordinals input ↔ All internal triangle split ordinals output @ L5717.
  - Сопоставляемые области: B068.R1 ([L5650–5671](../reference/dev3/z_bend.py#L5650-L5671)), B068.R2 ([L5672–5690](../reference/dev3/z_bend.py#L5672-L5690)), B068.R3 ([L5691–5699](../reference/dev3/z_bend.py#L5691-L5699)), B068.R4 ([L5700–5715](../reference/dev3/z_bend.py#L5700-L5715)), B068.R5 ([L5716–5730](../reference/dev3/z_bend.py#L5716-L5730)), B068.R6 ([L5731–5735](../reference/dev3/z_bend.py#L5731-L5735)), B068.R7 ([L5736–5745](../reference/dev3/z_bend.py#L5736-L5745)), B068.R8 ([L5746–5748](../reference/dev3/z_bend.py#L5746-L5748)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L5650–5671 · 16"]
 R2["Distinct polygon · L5672–5690 · 16"]
 R3["a0=read( Current actual first corner , FACE , INT ,first_field,j) · L5691–5699 · 16"]
 R4["Distinct reciprocal polygon · L5700–5715 · 18"]
 R5["Current interval span · L5716–5730 · 16"]
 R6["U,V,W=(pt(key,b0,v,True) for key,v in (( Mate i ,a),( Mate k ,k),( Mate j ,b))) · L5731–5735 · 23"]
 R7["Current increasing interval span · L5736–5745 · 16"]
 R8["Only current actual polygon · L5746–5748 · 4"]
 R1 -->|8| R2
 R1 -->|4| R3
 R1 -->|2| R4
 R1 -->|3| R5
 R1 -->|3| R6
 R1 -->|1| R8
 R2 -->|4| R1
 R2 -->|7| R3
 R2 -->|6| R4
 R2 -->|3| R6
 R2 -->|2| R8
 R2 -->|1| O
 R3 -->|2| R4
 R3 -->|3| R5
 R3 -->|5| R6
 R3 -->|1| R7
 R4 -->|4| R3
 R4 -->|9| R5
 R4 -->|8| R6
 R4 -->|5| R7
 R5 -->|1| R4
 R5 -->|5| R6
 R5 -->|8| R7
 R6 -->|2| R7
 R7 -->|1| R5
 R7 -->|1| R8
 R8 -->|1| R2
 I -->|2| R1
 I -->|4| R2
 I -->|7| R3
 I -->|1| R4
 I -->|3| R5
 I -->|3| R6
```

<a id="f-ngonclip"></a>
### F.NgonClip · L3

**Назначение:** B069 native CLIP and child witness.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B069](DEV3_UML.md#b069) · retain: Native CLIP candidate, distinct from BEAUTY; shared Python construction and common verified tools only. [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×19, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.
  - Repeat: Every actual native triangle candidate input ↔ Every actual native triangle candidate output @ L6182; Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output @ L6208.
  - Сопоставляемые области: B069.R1 ([L6123–6150](../reference/dev3/z_bend.py#L6123-L6150)), B069.R2 ([L6151–6157](../reference/dev3/z_bend.py#L6151-L6157)), B069.R3 ([L6161–6165](../reference/dev3/z_bend.py#L6161-L6165)), B069.R4 ([L6178–6188](../reference/dev3/z_bend.py#L6178-L6188)), B069.R5 ([L6192–6194](../reference/dev3/z_bend.py#L6192-L6194)), B069.R6 ([L6195–6214](../reference/dev3/z_bend.py#L6195-L6214)), B069.R7 ([L6215–6234](../reference/dev3/z_bend.py#L6215-L6234)), B069.R8 ([L6235–6248](../reference/dev3/z_bend.py#L6235-L6248)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L6123–6150 · 21"]
 R2["Native child exactly triangle · L6151–6157 · 26"]
 R3["Reflect original ordinal  · L6161–6165 · 14"]
 R4["Native child triangle · L6178–6188 · 19"]
 R5["for l,q in enumerate(Q):same=g.boolean(f Compare reflected {k} to candidate {l} , OR ,sa · L6192–6194 · 24"]
 R6["Candidate is actual mate FACE child · L6195–6214 · 21"]
 R7["One actual reflected native triangle · L6215–6234 · 20"]
 R8["Update emission evidence for current FACE · L6235–6248 · 13"]
 R1 -->|16| R2
 R1 -->|10| R3
 R1 -->|17| R4
 R1 -->|1| R5
 R1 -->|3| R6
 R1 -->|2| R7
 R1 -->|1| R8
 R2 -->|1| R1
 R2 -->|4| R3
 R2 -->|1| R5
 R3 -->|1| R4
 R3 -->|9| R5
 R4 -->|9| R5
 R4 -->|3| R6
 R4 -->|3| R7
 R4 -->|1| O
 R5 -->|1| R6
 R6 -->|1| R4
 R6 -->|2| R5
 R6 -->|7| R7
 R6 -->|3| R8
 R7 -->|2| R6
 R7 -->|2| R8
 R8 -->|1| R7
 R8 -->|1| O
 I -->|5| R1
 I -->|3| R6
 I -->|1| R7
```

<a id="f-ngonfan"></a>
### F.NgonFan · L3

**Назначение:** B070 native CLIP fan and isolated pose.

**Вызовы:** T.FanPose.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B070](DEV3_UML.md#b070) · retain: Native CLIP fan candidate with leaf FanPose; keep actual child checks. [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×20, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, SetPosition ×1, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.
  - Repeat: Every actual native triangle candidate input ↔ Every actual native triangle candidate output @ L6182; Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output @ L6208.
  - Сопоставляемые области: B070.R1 ([L6123–6149](../reference/dev3/z_bend.py#L6123-L6149)), B070.R2 ([L6150–6157](../reference/dev3/z_bend.py#L6150-L6157)), B070.R3 ([L6161–6165](../reference/dev3/z_bend.py#L6161-L6165)), B070.R4 ([L6178–6188](../reference/dev3/z_bend.py#L6178-L6188)), B070.R5 ([L6192–6194](../reference/dev3/z_bend.py#L6192-L6194)), B070.R6 ([L6195–6214](../reference/dev3/z_bend.py#L6195-L6214)), B070.R7 ([L6215–6235](../reference/dev3/z_bend.py#L6215-L6235)), B070.R8 ([L6238–6248](../reference/dev3/z_bend.py#L6238-L6248)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L6123–6149 · 21"]
 R2["Native child exactly triangle · L6150–6157 · 29"]
 R3["Reflect original ordinal  · L6161–6165 · 14"]
 R4["Native child triangle · L6178–6188 · 19"]
 R5["for l,q in enumerate(Q):same=g.boolean(f Compare reflected {k} to candidate {l} , OR ,sa · L6192–6194 · 24"]
 R6["Candidate is actual mate FACE child · L6195–6214 · 21"]
 R7["One actual reflected native triangle · L6215–6235 · 22"]
 R8["Actual native class or unknown scope · L6238–6248 · 11"]
 R1 -->|16| R2
 R1 -->|10| R3
 R1 -->|17| R4
 R1 -->|1| R5
 R1 -->|3| R6
 R1 -->|3| R7
 R2 -->|1| R1
 R2 -->|4| R3
 R2 -->|1| R5
 R3 -->|1| R4
 R3 -->|9| R5
 R4 -->|9| R5
 R4 -->|3| R6
 R4 -->|3| R7
 R4 -->|1| O
 R5 -->|1| R6
 R6 -->|1| R4
 R6 -->|2| R5
 R6 -->|8| R7
 R6 -->|2| R8
 R7 -->|2| R6
 R8 -->|1| O
 I -->|5| R1
 I -->|3| R6
 I -->|1| R7
```

<a id="f-quadcycle"></a>
### F.QuadCycle · L3

**Назначение:** B073 indexed cycle, native range repeats.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B073](DEV3_UML.md#b073) · retain: Indexed actual quad cycle witness; two binary range scans and local mirror candidates; three native Repeat regions. [L5160–5365](../reference/dev3/z_bend.py#L5160-L5365).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`, `origin:VECTOR (Socket_2)`, `normal:VECTOR (Socket_3)`, `tol:FLOAT (Socket_4)`; выходы `mesh:GEO (Socket_5)`.
  - Нативные типы исходной реализации: BooleanMath ×61, Compare ×51, IntegerMath ×10, AttributeDomainSize ×2, AttributeStatistic ×2, CaptureAttribute ×4, CornersOfFace ×8, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×14, InputPosition ×2, MeshToPoints ×1, PointsToVertices ×1, RemoveAttribute ×1, RepeatInput ×3, RepeatOutput ×3, SampleIndex ×22, SortElements ×1, StoreNamedAttribute ×16, Switch ×12, CombineXYZ ×5, Math ×30, SeparateXYZ ×13, VectorMath ×50.
  - Repeat: Lower binary range bound input ↔ Lower binary range bound output @ L5291; Upper binary range bound input ↔ Upper binary range bound output @ L5292; Only candidates in local mirror ranges input ↔ Only candidates in local mirror ranges output @ L5299.
  - Сопоставляемые области: B073.R1 ([L5176–5206](../reference/dev3/z_bend.py#L5176-L5206)), B073.R2 ([L5207–5218](../reference/dev3/z_bend.py#L5207-L5218)), B073.R3 ([L5237–5264](../reference/dev3/z_bend.py#L5237-L5264)), B073.R4 ([L5291–5292](../reference/dev3/z_bend.py#L5291-L5292)), B073.R5 ([L5293–5309](../reference/dev3/z_bend.py#L5293-L5309)), B073.R6 ([L5310–5311](../reference/dev3/z_bend.py#L5310-L5311)), B073.R7 ([L5314–5324](../reference/dev3/z_bend.py#L5314-L5324)), B073.R8 ([L5325–5356](../reference/dev3/z_bend.py#L5325-L5356)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Number of actual faces · L5176–5206 · 43"]
 R2["Capture immutable query fields once · L5207–5218 · 27"]
 R3["One private row per actual quad · L5237–5264 · 23"]
 R4["ranges,lo=bound( Lower ,cached,False) · L5291–5292 · 51"]
 R5["Maximum local candidate count · L5293–5309 · 55"]
 R6["final_ok=g.compare(tag+  final match , LESS_EQUAL ,vdist(g,tag+  final error ,p,q),i  to · L5310–5311 · 48"]
 R7["Number of matching shifts  · L5314–5324 · 40"]
 R8["Accumulate all matching face shifts · L5325–5356 · 27"]
 R1 -->|24| R2
 R1 -->|3| R3
 R1 -->|13| R5
 R1 -->|12| R7
 R1 -->|4| R8
 R2 -->|5| R3
 R2 -->|3| R4
 R2 -->|16| R5
 R2 -->|16| R6
 R3 -->|13| R4
 R3 -->|1| R5
 R4 -->|5| R5
 R5 -->|32| R6
 R5 -->|4| R7
 R5 -->|10| R8
 R6 -->|16| R7
 R7 -->|7| R8
 R8 -->|1| R5
 R8 -->|1| O
 I -->|20| R1
 I -->|1| R2
 I -->|2| R3
 I -->|24| R5
 I -->|16| R6
```

<a id="f-quaddiagonals"></a>
### F.QuadDiagonals · L3

**Назначение:** B074 planar diagonal evidence.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B074](DEV3_UML.md#b074) · retain: Planar quad diagonal witness, allowed/certified diagonals. [L5759–5838](../reference/dev3/z_bend.py#L5759-L5838).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`; выходы `mesh:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×22, Compare ×16, CornersOfFace ×4, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×6, StoreNamedAttribute ×4, Switch ×5, Math ×8, VectorMath ×25.
  - Repeat: нет.
  - Сопоставляемые области: B074.R1 ([L5768–5780](../reference/dev3/z_bend.py#L5768-L5780)), B074.R2 ([L5781–5785](../reference/dev3/z_bend.py#L5781-L5785)), B074.R3 ([L5787–5789](../reference/dev3/z_bend.py#L5787-L5789)), B074.R4 ([L5794–5800](../reference/dev3/z_bend.py#L5794-L5800)), B074.R5 ([L5803–5819](../reference/dev3/z_bend.py#L5803-L5819)), B074.R6 ([L5822–5827](../reference/dev3/z_bend.py#L5822-L5827)), B074.R7 ([L5828–5834](../reference/dev3/z_bend.py#L5828-L5834)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual FACE index · L5768–5780 · 17"]
 R2["Oriented polygon area vector · L5781–5785 · 12"]
 R3["Absolute corner plane distance  · L5787–5789 · 17"]
 R4["planar=and_all(g, Quad has usable oriented projection ,*checks :3 ) · L5794–5800 · 14"]
 R5["At least one valid diagonal · L5803–5819 · 13"]
 R6["Reflection swaps native diagonals · L5822–5827 · 13"]
 R7["Face reflects to itself · L5828–5834 · 12"]
 R1 -->|11| R2
 R1 -->|6| R3
 R1 -->|2| R4
 R1 -->|1| R7
 R2 -->|6| R3
 R2 -->|9| R4
 R4 -->|5| R5
 R5 -->|7| R6
 R5 -->|3| R7
 R6 -->|5| R7
 R7 -->|1| O
 I -->|4| R1
 I -->|1| R2
 I -->|3| R3
 I -->|1| R5
```

<a id="f-regularstrip"></a>
### F.RegularStrip · L3

**Назначение:** B076 strip witness.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B076](DEV3_UML.md#b076) · retain: Actual eligible strip faces and edges, semantic frames for large witness; don't split geometry field context. [L6684–6813](../reference/dev3/z_bend.py#L6684-L6813).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`; выходы `mesh:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×100, Compare ×71, CornersOfEdge ×2, CornersOfFace ×4, FaceOfCorner ×1, InputIndex ×1, InputMeshEdgeVertices ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×9, OffsetCornerInFace ×4, SampleIndex ×22, StoreNamedAttribute ×8, Switch ×17, VertexOfCorner ×1, Math ×51, SeparateXYZ ×6, VectorMath ×2.
  - Repeat: нет.
  - Сопоставляемые области: B076.R1 ([L6696–6720](../reference/dev3/z_bend.py#L6696-L6720)), B076.R2 ([L6725–6728](../reference/dev3/z_bend.py#L6725-L6728)), B076.R3 ([L6735](../reference/dev3/z_bend.py#L6735)), B076.R4 ([L6738–6762](../reference/dev3/z_bend.py#L6738-L6762)), B076.R5 ([L6765–6784](../reference/dev3/z_bend.py#L6765-L6784)), B076.R6 ([L6785–6797](../reference/dev3/z_bend.py#L6785-L6797)), B076.R7 ([L6798–6806](../reference/dev3/z_bend.py#L6798-L6806)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L6696–6720 · 47"]
 R2["Adjacent lower pair  · L6725–6728 · 16"]
 R3["choose.append(and_all(g, Canonical lower corner  +str(j),low j ,*(g.boolean(f Other low  · L6735–6735 · 96"]
 R4["Geometric phase code  · L6738–6762 · 39"]
 R5["Exactly two actual incident corners · L6765–6784 · 39"]
 R6["Shared source endpoint  · L6785–6797 · 38"]
 R7["Unsupported eligible adjacency · L6798–6806 · 26"]
 R1 -->|16| R2
 R1 -->|88| R3
 R1 -->|13| R4
 R1 -->|6| R5
 R1 -->|4| R6
 R2 -->|3| R4
 R3 -->|8| R4
 R4 -->|29| R5
 R4 -->|2| R6
 R4 -->|5| R7
 R5 -->|19| R6
 R5 -->|8| R7
 R6 -->|6| R7
 R7 -->|2| R6
 R7 -->|1| O
 I -->|5| R1
 I -->|3| R4
 I -->|6| R5
 I -->|4| R6
```

<a id="f-stripcomponents"></a>
### F.StripComponents · L3

**Назначение:** B077 longitudinal groups.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B077](DEV3_UML.md#b077) · retain: Native longitudinal groups on actual geometry. [L6871–6890](../reference/dev3/z_bend.py#L6871-L6890).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`.
  - Нативные типы исходной реализации: Compare ×1, EdgesToFaceGroups ×1, FieldMinAndMax ×1, InputIndex ×1, InputNamedAttribute ×2, StoreNamedAttribute ×1, Switch ×1.
  - Repeat: нет.
  - Сопоставляемые области: B077.R1 ([L6875–6882](../reference/dev3/z_bend.py#L6875-L6882)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original FACE identity · L6875–6882 · 8"]
 R1 -->|1| O
 I -->|1| R1
```

<a id="f-stripgraph"></a>
### F.StripGraph · L3

**Назначение:** B078 quotient graph.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B078](DEV3_UML.md#b078) · retain: Actual quotient graph, transverse edge record Repeat. [L6891–6987](../reference/dev3/z_bend.py#L6891-L6987).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `graph:GEO (Socket_1)`, `valid:BOOL (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×7, Compare ×12, AccumulateField ×2, AttributeDomainSize ×1, InputIndex ×1, InputNamedAttribute ×11, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, MeshLine ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×8, SetPosition ×2, StoreNamedAttribute ×6, Switch ×6, CombineXYZ ×3, Math ×15, SeparateXYZ ×1.
  - Repeat: Assemble actual transverse edge records input ↔ Assemble actual transverse edge records output @ L6930.
  - Сопоставляемые области: B078.R1 ([L6905–6923](../reference/dev3/z_bend.py#L6905-L6923)), B078.R2 ([L6924–6936](../reference/dev3/z_bend.py#L6924-L6936)), B078.R3 ([L6937–6942](../reference/dev3/z_bend.py#L6937-L6942)), B078.R4 ([L6943–6954](../reference/dev3/z_bend.py#L6943-L6954)), B078.R5 ([L6959–6963](../reference/dev3/z_bend.py#L6959-L6963)), B078.R6 ([L6964–6975](../reference/dev3/z_bend.py#L6964-L6975)), B078.R7 ([L6976–6982](../reference/dev3/z_bend.py#L6976-L6982)), B078.R8 ([L6983](../reference/dev3/z_bend.py#L6983)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L6905–6923 · 13"]
 R2["Representative graph vertices · L6924–6936 · 11"]
 R3["Transverse adjacency · L6937–6942 · 11"]
 R4["Encode actual edge endpoints · L6943–6954 · 11"]
 R5["Round private low address digit · L6959–6963 · 11"]
 R6["Local diagonal zero allowed · L6964–6975 · 14"]
 R7["Intersection of all local phase masks · L6976–6982 · 11"]
 R8["g.put(g.ins(o, graph ),empty_when(g, Address encoding supported ,valid,graph)) · L6983–6983 · 1"]
 R1 -->|4| R2
 R1 -->|2| R3
 R1 -->|2| R6
 R1 -->|1| R8
 R1 -->|1| O
 R2 -->|7| R3
 R2 -->|2| R4
 R3 -->|5| R4
 R4 -->|1| R2
 R4 -->|3| R5
 R5 -->|1| R7
 R6 -->|2| R7
 R7 -->|1| R8
 R8 -->|1| O
 I -->|2| R1
 I -->|5| R2
 I -->|3| R7
```

<a id="f-striproots"></a>
### F.StripRoots · L3

**Назначение:** B079 grouped roots.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B079](DEV3_UML.md#b079) · retain: Actual grouped roots; preserve source/graph mapping. [L7013–7033](../reference/dev3/z_bend.py#L7013-L7033).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Compare ×2, FieldMinAndMax ×2, InputMeshIsland ×1, InputNamedAttribute ×2, StoreNamedAttribute ×1, Switch ×1.
  - Repeat: нет.
  - Сопоставляемые области: B079.R1 ([L7017–7026](../reference/dev3/z_bend.py#L7017-L7026)), B079.R2 ([L7027](../reference/dev3/z_bend.py#L7027)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual graph components · L7017–7026 · 9"]
 R2["g.put(g.ins(o, mesh ),store_point(g, Root flag ,i  geo  ,ALT_ROOT, BOOLEAN ,root)) · L7027–7027 · 1"]
 R1 -->|1| R2
 R2 -->|1| O
 I -->|1| R2
```

<a id="f-stripparity"></a>
### F.StripParity · L3

**Назначение:** B080 component phase.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B080](DEV3_UML.md#b080) · retain: Independent strip-component Repeat and parity solve, same validity guard. [L6600–6683](../reference/dev3/z_bend.py#L6600-L6683).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`; выходы `mesh:GEO (Socket_2)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×13, AttributeStatistic ×5, InputMeshEdgeVertices ×1, InputMeshIsland ×1, InputNamedAttribute ×4, InputShortestEdgePaths ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, StoreNamedAttribute ×4, Switch ×15, Math ×2.
  - Repeat: Solve independent strip components input ↔ Solve independent strip components output @ L6642.
  - Сопоставляемые области: B080.R1 ([L6615–6628](../reference/dev3/z_bend.py#L6615-L6628)), B080.R2 ([L6629–6634](../reference/dev3/z_bend.py#L6629-L6634)), B080.R3 ([L6635–6641](../reference/dev3/z_bend.py#L6635-L6641)), B080.R4 ([L6642–6649](../reference/dev3/z_bend.py#L6642-L6649)), B080.R5 ([L6650–6654](../reference/dev3/z_bend.py#L6650-L6654)), B080.R6 ([L6655–6661](../reference/dev3/z_bend.py#L6655-L6661)), B080.R7 ([L6662–6667](../reference/dev3/z_bend.py#L6662-L6667)), B080.R8 ([L6668](../reference/dev3/z_bend.py#L6668)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Read uniquely identified geometric roots · L6615–6628 · 8"]
 R2["Phase one allowed · L6629–6634 · 9"]
 R3["Flipped parity compatible · L6635–6641 · 8"]
 R4["Current connected component · L6642–6649 · 10"]
 R5["All phase records known · L6650–6654 · 8"]
 R6["Base phase satisfies every strip · L6655–6661 · 8"]
 R7["Forced mask or no conflict · L6662–6667 · 8"]
 R8["Modify only current component reason · L6668–6668 · 2"]
 R1 -->|8| R2
 R1 -->|4| R3
 R1 -->|3| R4
 R1 -->|2| R6
 R2 -->|2| R3
 R2 -->|1| R4
 R2 -->|1| R5
 R3 -->|1| R4
 R3 -->|2| R5
 R4 -->|4| R5
 R4 -->|1| R6
 R4 -->|3| R7
 R4 -->|1| R8
 R4 -->|1| O
 R5 -->|1| R4
 R5 -->|3| R6
 R5 -->|1| R7
 R6 -->|3| R7
 R7 -->|3| R8
 R8 -->|1| R4
 I -->|1| R1
 I -->|3| R3
 I -->|3| R4
 I -->|3| R5
```

<a id="f-alternatetransfer"></a>
### F.AlternateTransfer · L3

**Назначение:** B081 actual plan transfer.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B081](DEV3_UML.md#b081) · retain: Transfer actual reflected Alternate plan to original mesh, preserve graph/source fields. [L7034–7146](../reference/dev3/z_bend.py#L7034-L7146).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `graph:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`; выходы `mesh:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×52, Compare ×32, AttributeDomainSize ×1, AttributeStatistic ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×13, SampleIndex ×10, SampleNearest ×1, StoreNamedAttribute ×2, Switch ×12, CombineXYZ ×1, Math ×10.
  - Repeat: нет.
  - Сопоставляемые области: B081.R1 ([L7048–7067](../reference/dev3/z_bend.py#L7048-L7067)), B081.R2 ([L7068–7080](../reference/dev3/z_bend.py#L7068-L7080)), B081.R3 ([L7081–7090](../reference/dev3/z_bend.py#L7081-L7090)), B081.R4 ([L7091–7105](../reference/dev3/z_bend.py#L7091-L7105)), B081.R5 ([L7106–7113](../reference/dev3/z_bend.py#L7106-L7113)), B081.R6 ([L7119–7125](../reference/dev3/z_bend.py#L7119-L7125)), B081.R7 ([L7126–7142](../reference/dev3/z_bend.py#L7126-L7142)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual FACE address · L7048–7067 · 18"]
 R2["Not central self pair · L7068–7080 · 20"]
 R3["Private graph point count · L7081–7090 · 18"]
 R4["Actual reflection reverses diagonal parity · L7091–7105 · 26"]
 R5["No regular strip pair · L7106–7113 · 18"]
 R6["Neither face eligible · L7119–7125 · 18"]
 R7["Certified Alternate plan · L7126–7142 · 19"]
 R1 -->|11| R2
 R1 -->|1| R3
 R1 -->|7| R4
 R1 -->|10| R5
 R1 -->|11| R6
 R1 -->|1| R7
 R2 -->|2| R1
 R2 -->|11| R3
 R2 -->|3| R4
 R2 -->|1| R7
 R3 -->|4| R4
 R4 -->|2| R5
 R4 -->|1| R6
 R4 -->|4| R7
 R5 -->|2| R6
 R5 -->|1| R7
 R6 -->|3| R7
 R7 -->|2| O
 I -->|1| R1
 I -->|9| R2
 I -->|1| R3
 I -->|2| R7
```

<a id="f-emittriangles"></a>
### F.EmitTriangles · L3

**Назначение:** B082 native triangulation and certification.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B082](DEV3_UML.md#b082) · retain: Native triangle emission and validation, original method and fallback. [L5931–5976](../reference/dev3/z_bend.py#L5931-L5976).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `enabled:BOOL (Socket_2)`, `method:INT (Socket_3)`, `plan_valid:BOOL (Socket_4)`; выходы `mesh:GEO (Socket_5)`, `valid:BOOL (Socket_6)`.
  - Нативные типы исходной реализации: BooleanMath ×17, Compare ×11, AttributeStatistic ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, Switch ×4, Triangulate ×4.
  - Repeat: нет.
  - Сопоставляемые области: B082.R1 ([L5942–5948](../reference/dev3/z_bend.py#L5942-L5948)), B082.R2 ([L5949–5954](../reference/dev3/z_bend.py#L5949-L5954)), B082.R3 ([L5955–5961](../reference/dev3/z_bend.py#L5955-L5961)), B082.R4 ([L5962–5968](../reference/dev3/z_bend.py#L5962-L5968)), B082.R5 ([L5969–5972](../reference/dev3/z_bend.py#L5969-L5972)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Polygon vertex count · L5942–5948 · 9"]
 R2["Either explicit diagonal · L5949–5954 · 9"]
 R3["No invalid class · L5955–5961 · 8"]
 R4["Beauty method · L5962–5968 · 8"]
 R5["Disabled or valid triangulation · L5969–5972 · 5"]
 R1 -->|8| R2
 R1 -->|6| R3
 R1 -->|1| R4
 R2 -->|1| R3
 R3 -->|1| R4
 R3 -->|1| R5
 R4 -->|4| R5
 R4 -->|1| O
 R5 -->|1| R4
 R5 -->|1| O
 I -->|1| R2
 I -->|2| R3
 I -->|5| R4
 I -->|3| R5
```

<a id="f-selectdisplay"></a>
### F.SelectDisplay · L3

**Назначение:** B086 selection, per-mode validity and restoration. Retain lazy demand; use native Switch/Index Switch only after exact proof; no forced all-stage evaluation.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B086](DEV3_UML.md#b086) · merge_frame: One public selector; preserve six-mode candidate contract and five isolated demand paths where required. Local coordinate restoration, faceless markers and cleanup only standalone preview. [L7438–7497](../reference/dev3/z_bend.py#L7438-L7497).
  - Контракт источника: входы `mode:INT (Socket_0)`, `axis:INT (Socket_1)`, `invert:BOOL (Socket_2)`, `radius:DIST (Socket_3)`, `result:GEO (Socket_4)`, `result_valid:BOOL (Socket_5)`, `bent:GEO (Socket_6)`, `bent_valid:BOOL (Socket_7)`, `flat:GEO (Socket_8)`, `flat_valid:BOOL (Socket_9)`, `prepared:GEO (Socket_10)`, `prepared_valid:BOOL (Socket_11)`, `sliced:GEO (Socket_12)`, `sliced_valid:BOOL (Socket_13)`, `cutters:GEO (Socket_14)`, `cutters_valid:BOOL (Socket_15)`; выходы `preview:GEO (Socket_16)`, `valid:BOOL (Socket_17)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×16, DeleteGeometry ×1, InputPosition ×1, InstanceOnPoints ×1, JoinGeometry ×1, MeshIcoSphere ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×17, CombineXYZ ×3, Math ×6, SeparateXYZ ×2.
  - Repeat: нет.
  - Сопоставляемые области: B086.R1 ([L7453–7458](../reference/dev3/z_bend.py#L7453-L7458)), B086.R2 ([L7459](../reference/dev3/z_bend.py#L7459)), B086.R3 ([L7463–7464](../reference/dev3/z_bend.py#L7463-L7464)), B086.R4 ([L7465–7468](../reference/dev3/z_bend.py#L7465-L7468)), B086.R5 ([L7469–7478](../reference/dev3/z_bend.py#L7469-L7478)), B086.R6 ([L7480–7489](../reference/dev3/z_bend.py#L7480-L7489)), B086.R7 ([L7490–7493](../reference/dev3/z_bend.py#L7490-L7493)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B086 D13 Internal Preview selector"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="f-outputstatus"></a>
### F.OutputStatus · L3

**Назначение:** B087 messages, precedence and validity. Preserve original mapping flags, not just augmented mapping.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B087](DEV3_UML.md#b087) · merge_frame: Show Bounds viewport override, stage failure precedence, complete fallback, original warning flags; ROOT warning frame emits all eight once. [L7564–7624](../reference/dev3/z_bend.py#L7564-L7624).
  - Контракт источника: входы `normal:GEO (Socket_0)`, `setup:GEO (Socket_1)`, `angle:ANGLE (Socket_2)`, `checks:BUNDLE (Socket_3)`, `map:BUNDLE (Socket_4)`, `setup_active:BOOL (Socket_5)`, `is_result:BOOL (Socket_6)`, `selected:BOOL (Socket_7)`, `guide:BOOL (Socket_8)`, `margins:BOOL (Socket_9)`, `tri_enabled:BOOL (Socket_10)`, `tri_valid:BOOL (Socket_11)`, `preview:BOOL (Socket_12)`, `bounds:BOOL (Socket_13)`; выходы `result:GEO (Socket_14)`, `failed:BOOL (Socket_15)`, `reason:STRING (Socket_16)`, `planar_failed:BOOL (Socket_17)`, `tri_failed:BOOL (Socket_18)`, `large_angle:BOOL (Socket_19)`.
  - Нативные типы исходной реализации: BooleanMath ×23, Compare ×1, Switch ×18, NodeSeparateBundle ×2, Math ×1.
  - Repeat: нет.
  - Сопоставляемые области: B087.R1 ([L7576–7581](../reference/dev3/z_bend.py#L7576-L7581)), B087.R2 ([L7589](../reference/dev3/z_bend.py#L7589)), B087.R3 ([L7591](../reference/dev3/z_bend.py#L7591)), B087.R4 ([L7593–7596](../reference/dev3/z_bend.py#L7593-L7596)), B087.R5 ([L7597–7612](../reference/dev3/z_bend.py#L7597-L7612)), B087.R6 ([L7613–7621](../reference/dev3/z_bend.py#L7613-L7621)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B087 Result and messages"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="t-independentdistances"></a>
### T.IndependentDistances · L4

**Назначение:** B001 native Math/Separate XYZ.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B001](DEV3_UML.md#b001) · retain: Clamp independent distances; preserve no inheritance. [L849–857](../reference/dev3/z_bend.py#L849-L857).
  - Контракт источника: входы `pair:PAIR (Socket_0)`; выходы `first:DIST (Socket_1)`, `second:DIST (Socket_2)`.
  - Нативные типы исходной реализации: Math ×2, SeparateXYZ ×1.
  - Repeat: нет.
  - Сопоставляемые области: B001.R1 ([L852](../reference/dev3/z_bend.py#L852)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["first,second=decode_pair(g, Distance ,i  pair  ,inherit) · L852–852 · 3"]
 R1 -->|2| O
 I -->|1| R1
```

<a id="t-linkeddistances"></a>
### T.LinkedDistances · L4

**Назначение:** B002 native Math/Compare/Switch/Separate XYZ.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B002](DEV3_UML.md#b002) · retain: Preserve linked distance sentinel and nonnegative values. [L849–857](../reference/dev3/z_bend.py#L849-L857).
  - Контракт источника: входы `pair:PAIR (Socket_0)`; выходы `first:DIST (Socket_1)`, `second:DIST (Socket_2)`.
  - Нативные типы исходной реализации: Compare ×1, Switch ×1, Math ×2, SeparateXYZ ×1.
  - Repeat: нет.
  - Сопоставляемые области: B002.R1 ([L852](../reference/dev3/z_bend.py#L852)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["first,second=decode_pair(g, Distance ,i  pair  ,inherit) · L852–852 · 5"]
 R1 -->|2| O
 I -->|1| R1
```

<a id="t-profile"></a>
### T.Profile · L4

**Назначение:** B012 leaf analytic profile.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B012](DEV3_UML.md#b012) · retain: Exact analytic profile point and derivative; typed leaf, no hidden field context. [L1180–1229](../reference/dev3/z_bend.py#L1180-L1229).
  - Контракт источника: входы `u:FLOAT (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`; выходы `point:VECTOR (Socket_5)`, `derivative:VECTOR (Socket_6)`.
  - Нативные типы исходной реализации: Compare ×4, Switch ×8, CombineXYZ ×3, Math ×61, VectorMath ×4.
  - Repeat: нет.
  - Сопоставляемые области: B012.R1 ([L1192–1199](../reference/dev3/z_bend.py#L1192-L1199)), B012.R2 ([L1200–1201](../reference/dev3/z_bend.py#L1200-L1201)), B012.R3 ([L1218](../reference/dev3/z_bend.py#L1218)), B012.R4 ([L1219](../reference/dev3/z_bend.py#L1219)), B012.R5 ([L1220–1226](../reference/dev3/z_bend.py#L1220-L1226)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["One minus u · L1192–1199 · 11"]
 R2["Before sharp corner · L1200–1201 · 2"]
 R3["a,da=weight( A ,v,-1.,first) · L1218–1218 · 26"]
 R4["b,db=weight( B ,u,1.,after) · L1219–1219 · 26"]
 R5["Outgoing tangent · L1220–1226 · 15"]
 R1 -->|13| R3
 R1 -->|9| R4
 R2 -->|1| R3
 R2 -->|1| R4
 R3 -->|2| R5
 R4 -->|2| R5
 R5 -->|2| O
 I -->|4| R1
 I -->|2| R2
 I -->|4| R4
 I -->|6| R5
```

<a id="t-profilechord"></a>
### T.ProfileChord · L4

**Назначение:** B013 leaf stable chord delta.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B013](DEV3_UML.md#b013) · retain: Stable analytic chord delta between u and v; do not replace with subtraction of independently rounded positions. [L1230–1286](../reference/dev3/z_bend.py#L1230-L1286).
  - Контракт источника: входы `u:FLOAT (Socket_0)`, `v:FLOAT (Socket_1)`, `s0:FLOAT (Socket_2)`, `s1:FLOAT (Socket_3)`, `angle:ANGLE (Socket_4)`, `p:FLOAT (Socket_5)`; выходы `delta:VECTOR (Socket_6)`.
  - Нативные типы исходной реализации: BooleanMath ×1, Compare ×4, Switch ×5, CombineXYZ ×3, Math ×55, VectorMath ×3.
  - Repeat: нет.
  - Сопоставляемые области: B013.R1 ([L1242–1247](../reference/dev3/z_bend.py#L1242-L1247)), B013.R2 ([L1251–1252](../reference/dev3/z_bend.py#L1251-L1252)), B013.R3 ([L1253–1260](../reference/dev3/z_bend.py#L1253-L1260)), B013.R4 ([L1261–1266](../reference/dev3/z_bend.py#L1261-L1266)), B013.R5 ([L1267–1268](../reference/dev3/z_bend.py#L1267-L1268)), B013.R6 ([L1269–1275](../reference/dev3/z_bend.py#L1269-L1275)), B013.R7 ([L1276–1280](../reference/dev3/z_bend.py#L1276-L1280)), B013.R8 ([L1281–1282](../reference/dev3/z_bend.py#L1281-L1282)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Unsigned half angle · L1242–1247 · 10"]
 R2["A parameter sum · L1251–1252 · 11"]
 R3["A chord difference · L1253–1260 · 9"]
 R4["Chord to arc · L1261–1266 · 11"]
 R5["B blended chord weight · L1267–1268 · 10"]
 R6["Outgoing tangent · L1269–1275 · 9"]
 R7["Twice setback · L1276–1280 · 9"]
 R8["Profile chord · L1281–1282 · 2"]
 R1 -->|8| R2
 R1 -->|1| R3
 R1 -->|2| R5
 R1 -->|3| R7
 R2 -->|3| R4
 R2 -->|3| R5
 R3 -->|3| R4
 R3 -->|1| R5
 R4 -->|4| R5
 R5 -->|2| R6
 R6 -->|2| R8
 R7 -->|2| R8
 R8 -->|1| O
 I -->|5| R1
 I -->|4| R3
 I -->|2| R4
 I -->|1| R5
 I -->|6| R6
 I -->|2| R7
```

<a id="t-affinemap"></a>
### T.AffineMap · L4

**Назначение:** B021 leaf piecewise mapping.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B021](DEV3_UML.md#b021) · retain: Piecewise affine field; preserve branch and zero-span guards. [L1840–1884](../reference/dev3/z_bend.py#L1840-L1884).
  - Контракт источника: входы `x:FLOAT (Socket_0)`, `a:FLOAT (Socket_1)`, `b:FLOAT (Socket_2)`, `q:FLOAT (Socket_3)`, `r:FLOAT (Socket_4)`, `f0:FLOAT (Socket_5)`, `f1:FLOAT (Socket_6)`, `cx:FLOAT (Socket_7)`, `cy:FLOAT (Socket_8)`, `center:BOOL (Socket_9)`; выходы `value:FLOAT (Socket_10)`.
  - Нативные типы исходной реализации: Compare ×7, Switch ×8, Math ×19.
  - Repeat: нет.
  - Сопоставляемые области: B021.R1 ([L1856–1862](../reference/dev3/z_bend.py#L1856-L1862)), B021.R2 ([L1863–1870](../reference/dev3/z_bend.py#L1863-L1870)), B021.R3 ([L1871–1875](../reference/dev3/z_bend.py#L1871-L1875)), B021.R4 ([L1877–1880](../reference/dev3/z_bend.py#L1877-L1880)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Domain start protected boundary · L1856–1862 · 9"]
 R2["Free image · L1863–1870 · 8"]
 R3["Stable free reference · L1871–1875 · 9"]
 R4["Exact free start · L1877–1880 · 8"]
 R1 -->|7| R2
 R1 -->|2| R3
 R1 -->|4| R4
 R2 -->|2| R3
 R3 -->|1| R4
 R4 -->|1| O
 I -->|9| R1
 I -->|3| R2
 I -->|9| R3
 I -->|8| R4
```

<a id="t-pairedmap"></a>
### T.PairedMap · L4

**Назначение:** B024 leaf paired field.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B024](DEV3_UML.md#b024) · retain: Shared forward/inverse paired knot sampler. Preserve sampling domain and signed endpoint rules. [L2310–2347](../reference/dev3/z_bend.py#L2310-L2347).
  - Контракт источника: входы `knots:GEO (Socket_0)`, `x:FLOAT (Socket_1)`, `inverse:BOOL (Socket_2)`; выходы `value:FLOAT (Socket_3)`.
  - Нативные типы исходной реализации: Compare ×5, AttributeDomainSize ×1, InputNamedAttribute ×2, SampleIndex ×10, SampleNearest ×1, SetPosition ×1, Switch ×7, CombineXYZ ×2, Math ×16.
  - Repeat: нет.
  - Сопоставляемые области: B024.R1 ([L2317–2323](../reference/dev3/z_bend.py#L2317-L2323)), B024.R2 ([L2325–2330](../reference/dev3/z_bend.py#L2325-L2330)), B024.R3 ([L2331–2335](../reference/dev3/z_bend.py#L2331-L2335)), B024.R4 ([L2336–2340](../reference/dev3/z_bend.py#L2336-L2340)), B024.R5 ([L2341–2342](../reference/dev3/z_bend.py#L2341-L2342)), B024.R6 ([L2343](../reference/dev3/z_bend.py#L2343)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Lookup domain · L2317–2323 · 8"]
 R2["Nearest domain row · L2325–2330 · 9"]
 R3["Upper row · L2331–2335 · 8"]
 R4["Interval fraction · L2336–2340 · 9"]
 R5["val=g.switch(key+  tail , FLOAT ,g.compare(key+  outside ,op,i  x  ,d),val, · L2341–2342 · 8"]
 R6["Return exact paired row · L2343–2343 · 3"]
 R1 -->|4| R2
 R1 -->|8| R3
 R1 -->|10| R4
 R1 -->|2| R6
 R2 -->|3| R3
 R2 -->|2| R6
 R3 -->|5| R4
 R4 -->|7| R5
 R5 -->|1| R6
 R6 -->|1| O
 I -->|3| R1
 I -->|2| R2
 I -->|1| R4
 I -->|4| R5
 I -->|1| R6
```

<a id="t-checkedinterval"></a>
### T.CheckedInterval · L4

**Назначение:** B025 leaf interval certificate.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B025](DEV3_UML.md#b025) · retain: Validate candidate interval and anchors with exact comparison order. [L2460–2485](../reference/dev3/z_bend.py#L2460-L2485).
  - Контракт источника: входы `q:FLOAT (Socket_0)`, `span:FLOAT (Socket_1)`, `free:FLOAT (Socket_2)`, `f0:FLOAT (Socket_3)`, `f1:FLOAT (Socket_4)`, `anchor:FLOAT (Socket_5)`, `domain:BOOL (Socket_6)`; выходы `end:FLOAT (Socket_7)`, `lo:FLOAT (Socket_8)`, `hi:FLOAT (Socket_9)`, `valid:BOOL (Socket_10)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×8, Math ×9.
  - Repeat: нет.
  - Сопоставляемые области: B025.R1 ([L2472–2474](../reference/dev3/z_bend.py#L2472-L2474)), B025.R2 ([L2475–2477](../reference/dev3/z_bend.py#L2475-L2477)), B025.R3 ([L2478–2480](../reference/dev3/z_bend.py#L2478-L2480)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["r=add( occupied end ,q,T0) · L2472–2474 · 11"]
 R2["finite( finite start ,q),finite( finite end ,r), · L2475–2477 · 8"]
 R3["eq( exact free length ,sub( represented free length ,R,L),T), · L2478–2480 · 6"]
 R1 -->|4| R2
 R1 -->|5| R3
 R1 -->|4| O
 R2 -->|5| R1
 R3 -->|3| R1
 I -->|6| R1
 I -->|5| R2
 I -->|4| R3
```

<a id="t-positiveroot"></a>
### T.PositiveRoot · L4

**Назначение:** B026 leaf positive root.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B026](DEV3_UML.md#b026) · retain: Solve positive-root candidate and finite checks, unchanged arithmetic. [L2486–2530](../reference/dev3/z_bend.py#L2486-L2530).
  - Контракт источника: входы `a:FLOAT (Socket_0)`, `b:FLOAT (Socket_1)`, `c:FLOAT (Socket_2)`; выходы `value:FLOAT (Socket_3)`, `valid:BOOL (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×10, Compare ×18, Switch ×7, Math ×19.
  - Repeat: нет.
  - Сопоставляемые области: B026.R1 ([L2503–2508](../reference/dev3/z_bend.py#L2503-L2508)), B026.R2 ([L2509–2511](../reference/dev3/z_bend.py#L2509-L2511)), B026.R3 ([L2512–2513](../reference/dev3/z_bend.py#L2512-L2513)), B026.R4 ([L2516](../reference/dev3/z_bend.py#L2516)), B026.R5 ([L2517–2518](../reference/dev3/z_bend.py#L2517-L2518)), B026.R6 ([L2519–2521](../reference/dev3/z_bend.py#L2519-L2521)), B026.R7 ([L2522–2524](../reference/dev3/z_bend.py#L2522-L2524)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["discriminant root · L2503–2508 · 8"]
 R2["linear nonnegative · L2509–2511 · 9"]
 R3["stable quadratic root · L2512–2513 · 5"]
 R4["ok=and_all(g, finite positive root ,finite( coefficient A ,c2),finite( coefficient B ,c1 · L2516–2516 · 10"]
 R5["valid degree · L2517–2518 · 7"]
 R6["radical denominator valid · L2519–2521 · 8"]
 R7["finite( finite double quadratic ,twice_a), · L2522–2524 · 7"]
 R1 -->|5| R2
 R1 -->|1| R3
 R1 -->|1| R5
 R1 -->|2| R6
 R1 -->|3| R7
 R2 -->|3| R3
 R2 -->|1| R6
 R3 -->|2| R5
 R3 -->|1| O
 R4 -->|1| O
 R5 -->|5| R4
 R6 -->|1| R5
 R7 -->|1| R5
 R7 -->|2| R6
 I -->|7| R1
 I -->|3| R2
 I -->|3| R3
 I -->|2| R4
 I -->|2| R5
 I -->|1| R6
 I -->|1| R7
```

<a id="t-boundarycompatible"></a>
### T.BoundaryCompatible · L4

**Назначение:** B031 exact equality of X and S OR abs(X difference)>EPS_GUIDE. Preserve inactive guards outside and exact operation order.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 X[Boundary X and sampled X] --> EQ[Compare X equal]
 S[Boundary S and sampled S] --> ES[Compare S equal]
 EQ --> A[AND same]
 ES --> A
 X --> D[Subtract and Abs]
 D --> C[Greater than EPS_GUIDE]
 A --> R[OR compatible]
 C --> R
```

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: B031.R1 ([L4101–4131](../reference/dev3/z_bend.py#L4101-L4131)), B031.R2 ([L4132–4138](../reference/dev3/z_bend.py#L4132-L4138)), B031.R3 ([L4139–4149](../reference/dev3/z_bend.py#L4139-L4149)).

<a id="t-sectionsample"></a>
### T.SectionSample · L4

**Назначение:** B031 shared sampling helper: bracket and exact endpoints, P/M/T or M contract; no nested Tool call.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: B031.R4 ([L4150–4159](../reference/dev3/z_bend.py#L4150-L4159)), B031.R5 ([L4160–4170](../reference/dev3/z_bend.py#L4160-L4170)).

**Схема локальных обязанностей (проект; не вывод новых фактических связей):**
```mermaid
flowchart LR
 I[Typed inputs]
  S0["B031 Thickness compensation sections"]
 I --> S0
 S0 --> O[Typed outputs and guards]
```
Поточную последовательность уточнять по каждому исходному R-блоку, не интерпретировать эту карту обязанностей как подтверждённую разводку.

<a id="t-exactblend"></a>
### T.ExactBlend · L4

**Назначение:** B031 mix helper: a+(b-a)*f then exact first/second switches at 0/1. Native vector math and compare/switch only.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

```mermaid
flowchart LR
 A[A] --> D[Vector Subtract B minus A]
 B[B] --> D
 D --> M[Vector Scale f]
 F[f] --> M
 A --> S[Vector Add]
 M --> S
 F --> Q0[Compare f equal 0]
 S --> X[Switch exact A]
 Q0 --> X
 A --> X
 X --> Y[Switch exact B]
 F --> Q1[Compare f equal 1]
 Q1 --> Y
 B --> Y
 Y --> O[Vector]
```

- [B031](DEV3_UML.md#b031) · split: Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback. [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226).
  - Контракт источника: входы `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`; выходы `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.
  - Нативные типы исходной реализации: BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.
  - Repeat: нет.
  - Сопоставляемые области: см. split_source_slices и вызовы источника.

<a id="t-uvlinearity"></a>
### T.UVLinearity · L4

**Назначение:** B053 leaf native UV Repeat; preserve CORNER attributes.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B053](DEV3_UML.md#b053) · retain: Leaf native Repeat over 2D CORNER attributes, exact linearity witness; no new calls. [L3288–3337](../reference/dev3/z_bend.py#L3288-L3337).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`.
  - Нативные типы исходной реализации: BooleanMath ×4, Compare ×3, CornersOfVertex ×2, FieldAtIndex ×6, GetAttributeNames ×1, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, ListGetItem ×1, ListLength ×1, OffsetCornerInFace ×2, RepeatInput ×1, RepeatOutput ×1, StoreNamedAttribute ×2, Switch ×1, Math ×1, VectorMath ×8.
  - Repeat: Check each 2D corner attribute input ↔ Check each 2D corner attribute output @ L3301.
  - Сопоставляемые области: B053.R1 ([L3294–3307](../reference/dev3/z_bend.py#L3294-L3307)), B053.R2 ([L3308–3318](../reference/dev3/z_bend.py#L3308-L3318)), B053.R3 ([L3319–3323](../reference/dev3/z_bend.py#L3319-L3323)), B053.R4 ([L3324–3328](../reference/dev3/z_bend.py#L3324-L3328)), B053.R5 ([L3329–3331](../reference/dev3/z_bend.py#L3329-L3331)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Discover all corner 2D attributes · L3294–3307 · 8"]
 R2["Actual corner location · L3308–3318 · 10"]
 R3["Interpolated UV · L3319–3323 · 8"]
 R4["UV deviation · L3324–3328 · 8"]
 R5["Store UV validity only on topology candidates · L3329–3331 · 5"]
 R1 -->|2| R2
 R1 -->|3| R3
 R1 -->|3| R4
 R1 -->|1| R5
 R1 -->|1| O
 R2 -->|4| R3
 R3 -->|3| R4
 R4 -->|1| R3
 R4 -->|2| R5
 R5 -->|1| R1
 I -->|2| R1
```

<a id="t-deformsections"></a>
### T.DeformSections · L4

**Назначение:** B055 leaf actual deformation.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B055](DEV3_UML.md#b055) · retain: Apply actual section table to evaluated field on supplied geometry, preserve all sample and validity behavior; reused in reflection. [L4227–4293](../reference/dev3/z_bend.py#L4227-L4293).
  - Контракт источника: входы `geo:GEO (Socket_0)`, `table:GEO (Socket_1)`, `valid:BOOL (Socket_2)`, `s:FLOAT (Socket_3)`, `angle:ANGLE (Socket_4)`, `depth:DIST (Socket_5)`; выходы `mesh:GEO (Socket_6)`, `deform_valid:BOOL (Socket_7)`.
  - Нативные типы исходной реализации: BooleanMath ×2, Compare ×6, AttributeDomainSize ×1, AttributeStatistic ×1, CaptureAttribute ×1, InputNamedAttribute ×4, InputPosition ×1, SampleIndex ×15, SampleNearest ×1, SetPosition ×1, Switch ×7, CombineXYZ ×2, Math ×16, SeparateXYZ ×2, VectorMath ×13.
  - Repeat: нет.
  - Сопоставляемые области: B055.R1 ([L4240–4254](../reference/dev3/z_bend.py#L4240-L4254)), B055.R2 ([L4255–4260](../reference/dev3/z_bend.py#L4255-L4260)), B055.R3 ([L4261–4265](../reference/dev3/z_bend.py#L4261-L4265)), B055.R4 ([L4267–4270](../reference/dev3/z_bend.py#L4267-L4270)), B055.R5 ([L4271–4276](../reference/dev3/z_bend.py#L4271-L4276)), B055.R6 ([L4277–4288](../reference/dev3/z_bend.py#L4277-L4288)), B055.R7 ([L4289–4290](../reference/dev3/z_bend.py#L4289-L4290)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Section table count · L4240–4254 · 11"]
 R2["Previous nearest index · L4255–4260 · 10"]
 R3["Fraction clamp high · L4261–4265 · 14"]
 R4["endpoint=sample(key+  endpoint S ,ds,j, FLOAT ) · L4267–4270 · 14"]
 R5["Original sliced vertex · L4271–4276 · 11"]
 R6["Apply cross-section displacement · L4277–4288 · 11"]
 R7["Deform only sliced mesh positions · L4289–4290 · 2"]
 R1 -->|5| R2
 R1 -->|4| R3
 R1 -->|9| R4
 R1 -->|3| R5
 R1 -->|1| R6
 R2 -->|1| R1
 R2 -->|6| R3
 R3 -->|2| R5
 R4 -->|6| R5
 R5 -->|4| R6
 R6 -->|3| R7
 R6 -->|1| O
 R7 -->|1| O
 I -->|5| R1
 I -->|2| R2
 I -->|5| R3
 I -->|10| R4
 I -->|4| R5
 I -->|2| R6
```

<a id="t-fanpose"></a>
### T.FanPose · L4

**Назначение:** B071 leaf isolated fan pose.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B071](DEV3_UML.md#b071) · retain: Isolated convex reciprocal fan pose; leaf calculation. [L6031–6110](../reference/dev3/z_bend.py#L6031-L6110).
  - Контракт источника: входы `geo:GEO (Socket_0)`; выходы `mesh:GEO (Socket_1)`.
  - Нативные типы исходной реализации: BooleanMath ×9, Compare ×10, AccumulateField ×1, CornersOfFace ×4, CornersOfVertex ×1, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×13, SetPosition ×1, StoreNamedAttribute ×1, Switch ×6, VertexOfCorner ×1, CombineXYZ ×1, Math ×15, SeparateXYZ ×1.
  - Repeat: нет.
  - Сопоставляемые области: B071.R1 ([L6043–6059](../reference/dev3/z_bend.py#L6043-L6059)), B071.R2 ([L6061–6065](../reference/dev3/z_bend.py#L6061-L6065)), B071.R3 ([L6066–6076](../reference/dev3/z_bend.py#L6066-L6076)), B071.R4 ([L6078–6084](../reference/dev3/z_bend.py#L6078-L6084)), B071.R5 ([L6085–6095](../reference/dev3/z_bend.py#L6085-L6095)), B071.R6 ([L6096–6102](../reference/dev3/z_bend.py#L6096-L6102)), B071.R7 ([L6103–6105](../reference/dev3/z_bend.py#L6103-L6105)), B071.R8 ([L6106–6107](../reference/dev3/z_bend.py#L6106-L6107)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original domain index · L6043–6059 · 10"]
 R2["Original face has only isolated points · L6061–6065 · 11"]
 R3["At least five original corners · L6066–6076 · 10"]
 R4["Source X tied with actual minimum · L6078–6084 · 10"]
 R5["Safe polygon corner count · L6085–6095 · 10"]
 R6["Point has exactly one incident face · L6096–6102 · 10"]
 R7["Parabola X · L6103–6105 · 10"]
 R8["Pose isolated certified convex pair only · L6106–6107 · 3"]
 R1 -->|2| R2
 R1 -->|3| R3
 R1 -->|2| R4
 R1 -->|5| R5
 R1 -->|3| R6
 R1 -->|2| R8
 R2 -->|7| R3
 R2 -->|1| R5
 R3 -->|4| R2
 R3 -->|8| R4
 R3 -->|2| R5
 R4 -->|1| R5
 R5 -->|6| R6
 R6 -->|3| R7
 R6 -->|1| R8
 R7 -->|1| R8
 R8 -->|1| O
 I -->|1| R1
 I -->|1| R2
 I -->|3| R3
 I -->|2| R4
 I -->|2| R5
 I -->|4| R6
 I -->|1| R8
```

<a id="t-comparepoints"></a>
### T.ComparePoints · L4

**Назначение:** B075 leaf point ordering.

**Вызовы:** нет; только штатные ноды и допустимые native Repeat/Frames.

**Размещение:** ручной порядок входов/выходов и смысловых Frames, шины на границах; автоматические локальные метрики, ordered Turn/Branch/Cross, capacity and occupancy. Сначала сохранить реальные зависимости, затем компактность. Целевой source: OPEN.

- [B075](DEV3_UML.md#b075) · retain: Exact lexicographic coordinate ordering; preserve equality/tie behavior. [L6410–6429](../reference/dev3/z_bend.py#L6410-L6429).
  - Контракт источника: входы `a:VECTOR (Socket_0)`, `b:VECTOR (Socket_1)`; выходы `less:BOOL (Socket_2)`, `greater:BOOL (Socket_3)`, `equal:BOOL (Socket_4)`.
  - Нативные типы исходной реализации: BooleanMath ×8, Compare ×9, SeparateXYZ ×2, VectorMath ×1.
  - Repeat: нет.
  - Сопоставляемые области: B075.R1 ([L6419–6422](../reference/dev3/z_bend.py#L6419-L6422)), B075.R2 ([L6423–6425](../reference/dev3/z_bend.py#L6423-L6425)), B075.R3 ([L6426](../reference/dev3/z_bend.py#L6426)).

**Сохраняемая внутренняя схема:** (фактические связи исходных областей; новую физическую раскладку не копируем)

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Same X · L6419–6422 · 10"]
 R2["yz=g.boolean(key+  XY tie , AND ,same_y,dz) · L6423–6425 · 8"]
 R3["Coincident · L6426–6426 · 2"]
 R1 -->|10| R2
 R2 -->|2| O
 R3 -->|1| O
 I -->|2| R1
 I -->|2| R3
```

## Инструментарий: повторяющиеся реальные вычисления

Первый нативный поиск дал 80 типизированных шаблонов из 3–6 связанных pure nodes с ≥6 неперекрывающимися употреблениями **внутри каждого шаблона**. Разные шаблоны могут пересекаться. Не суммировать экономию. Операции, параметры, литералы, идентичность граничных входов и порядок учитывались; совпадение field scope и фактическая польза ещё не доказаны. Полные fingerprint и sites воспроизводятся [поиском](../tools/mine_df3_motifs.py). Все кандидаты в базе, статус OPEN; это не 80 новых обязательных групп.

| Fingerprint | Ноды | Употребления | Пример |
|---|---:|---:|---|
| 0beb1baf0e8d | 3 | 58 | (a AND b) AND (c OR d) B009 [L1001](../reference/dev3/z_bend.py#L1001); B010 [L1503](../reference/dev3/z_bend.py#L1503); B014 [L1358](../reference/dev3/z_bend.py#L1358) |
| c0dc8864ab81 | 3 | 32 | (a AND b) OR (c AND d) B016 [L1752](../reference/dev3/z_bend.py#L1752); B017 [L2150](../reference/dev3/z_bend.py#L2150); B018 [L1986](../reference/dev3/z_bend.py#L1986) |
| 7ab53eeed269 | 5 | 16 | Two vector distance <= tolerance, then AND B073 [L5311](../reference/dev3/z_bend.py#L5311) |
| 8be72b2c086e | 3 | 27 | NOT a OR (b OR c) B031 [L4134](../reference/dev3/z_bend.py#L4134); B031 [L4140](../reference/dev3/z_bend.py#L4140) |
| c76d7b946a85 | 3 | 27 | Floor -> Floored Modulo 2 -> Equal 1 B017 [L2061](../reference/dev3/z_bend.py#L2061); B017 [L2146](../reference/dev3/z_bend.py#L2146) |
| 5579985295f5 | 3 | 25 | Four bool inputs, AND chain B017 [L2170](../reference/dev3/z_bend.py#L2170); B022 [L2645](../reference/dev3/z_bend.py#L2645) |
| d4fd5714b707 | 3 | 23 | Контекст проверить по fingerprint/sites  |
| c9c224aba9b8 | 4 | 15 | Контекст проверить по fingerprint/sites  |
| 3ca0c0ccddd4 | 3 | 20 | Контекст проверить по fingerprint/sites  |
| 0bb5d16b75ca | 3 | 19 | Контекст проверить по fingerprint/sites  |
| a09d0d0eca8a | 5 | 10 | Signed guarded clamped fraction B031 [L4205](../reference/dev3/z_bend.py#L4205) |
| ae3d794264fc | 3 | 19 | Контекст проверить по fingerprint/sites  |
| 33028b9d09e7 | 6 | 8 | Same X and S OR abs X difference > epsilon B031 [L4133](../reference/dev3/z_bend.py#L4133) |
| a7ad97909948 | 6 | 8 | Контекст проверить по fingerprint/sites  |
| a9111eaff13e | 3 | 18 | Guarded normalized delta B011 [L1424](../reference/dev3/z_bend.py#L1424); B017 [L2116](../reference/dev3/z_bend.py#L2116) |
| 281c2e2762e9 | 5 | 9 | Safe normalized interval fraction B024 [L2336](../reference/dev3/z_bend.py#L2336); B031 [L4205](../reference/dev3/z_bend.py#L4205) |
| 44df7daf897d | 3 | 17 | Контекст проверить по fingerprint/sites  |
| a09c06a847f2 | 5 | 9 | Контекст проверить по fingerprint/sites  |
| 3a243874a8a6 | 4 | 11 | Tag flag divide 2 B017 [L2061](../reference/dev3/z_bend.py#L2061); B020 [L2241](../reference/dev3/z_bend.py#L2241); B022 [L2571](../reference/dev3/z_bend.py#L2571) |
| 4c4dd40a6138 | 4 | 11 | Tag flag divide 4 B017 [L2061](../reference/dev3/z_bend.py#L2061); B020 [L2241](../reference/dev3/z_bend.py#L2241); B022 [L2572](../reference/dev3/z_bend.py#L2572) |
| 68307c0aca09 | 3 | 16 | Контекст проверить по fingerprint/sites  |
| 18b9b9150899 | 5 | 8 | Контекст проверить по fingerprint/sites  |
| 474783496178 | 3 | 15 | Контекст проверить по fingerprint/sites  |
| 96ca2f0eeafd | 4 | 10 | Контекст проверить по fingerprint/sites  |
| 15853f32746b | 3 | 14 | Контекст проверить по fingerprint/sites  |
| 4d7a119b9b58 | 3 | 14 | Контекст проверить по fingerprint/sites  |
| 522290450bba | 3 | 14 | Контекст проверить по fingerprint/sites  |
| 902c733b72ac | 3 | 14 | Контекст проверить по fingerprint/sites  |
| 93ee0ea8bdc3 | 3 | 14 | Контекст проверить по fingerprint/sites  |
| b7a755ec3a9d | 6 | 6 | Контекст проверить по fingerprint/sites  |
| e4afdce4ff0f | 6 | 6 | Контекст проверить по fingerprint/sites  |
| 03e76da67fe2 | 4 | 9 | Контекст проверить по fingerprint/sites  |
| 781601301131 | 4 | 9 | Контекст проверить по fingerprint/sites  |
| 9ebc26e443fb | 5 | 7 | Контекст проверить по fingerprint/sites  |
| a06aa7212134 | 3 | 12 | Контекст проверить по fingerprint/sites  |
| a2c90b3a76aa | 3 | 12 | Контекст проверить по fingerprint/sites  |
| ed69b027ba58 | 3 | 12 | Контекст проверить по fingerprint/sites  |
| 4aa7abd8e7b5 | 5 | 6 | Контекст проверить по fingerprint/sites  |
| 75cd9bf607d1 | 3 | 11 | Контекст проверить по fingerprint/sites  |
| 794017b5cfed | 3 | 11 | Контекст проверить по fingerprint/sites  |
| 8f8bd31ce072 | 5 | 6 | Контекст проверить по fingerprint/sites  |
| 9040355bcbf9 | 3 | 11 | Контекст проверить по fingerprint/sites  |
| a5ecf4dbdf96 | 3 | 11 | Контекст проверить по fingerprint/sites  |
| 49355a6842c4 | 3 | 10 | Контекст проверить по fingerprint/sites  |
| 6115e9dbea89 | 3 | 10 | Контекст проверить по fingerprint/sites  |
| 8e37df996cb9 | 3 | 10 | Контекст проверить по fingerprint/sites  |
| ee35bf2cb6dc | 4 | 7 | Контекст проверить по fingerprint/sites  |
| 172758e716e1 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| 21f2f63d9235 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| 8a45d10b5d85 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| a49280cf882f | 3 | 9 | Контекст проверить по fingerprint/sites  |
| d22a77d13da5 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| e5d2bc320116 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| efce9bca0421 | 3 | 9 | Контекст проверить по fingerprint/sites  |
| 7a79a84d6998 | 4 | 6 | Контекст проверить по fingerprint/sites  |
| a670736a6b63 | 4 | 6 | Контекст проверить по fingerprint/sites  |
| c27a02af2d57 | 4 | 6 | Контекст проверить по fingerprint/sites  |
| dd22bfe20a13 | 4 | 6 | Контекст проверить по fingerprint/sites  |
| 206fd5fd7759 | 3 | 8 | Контекст проверить по fingerprint/sites  |
| 471c53ef5018 | 3 | 8 | Контекст проверить по fingerprint/sites  |
| 838681536341 | 3 | 8 | Контекст проверить по fingerprint/sites  |
| 18c7d227b746 | 3 | 7 | Контекст проверить по fingerprint/sites  |
| 77bfbcd722ab | 3 | 7 | Контекст проверить по fingerprint/sites  |
| b7247dbe1873 | 3 | 7 | Контекст проверить по fingerprint/sites  |
| c2349faaffa4 | 3 | 7 | Контекст проверить по fingerprint/sites  |
| e7f6cd246513 | 3 | 7 | Контекст проверить по fingerprint/sites  |
| eb37f1369c1d | 3 | 7 | Контекст проверить по fingerprint/sites  |
| 035222742300 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 21ee8833e995 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 36003753c850 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 4cc73759c38f | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 4d80c76d1d26 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 5e7469defe68 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| 7680df603667 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| a9a8d5d1d8ce | 3 | 6 | Контекст проверить по fingerprint/sites  |
| b173737614f8 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| b543128d4893 | 3 | 6 | Контекст проверить по fingerprint/sites  |
| db1fd93e43cf | 3 | 6 | Контекст проверить по fingerprint/sites  |
| ea32af3c5fff | 3 | 6 | Контекст проверить по fingerprint/sites  |
| f764159a3ca1 | 3 | 6 | Контекст проверить по fingerprint/sites  |

## Контроль перед кодом

Все 88 исходных деревьев имеют плановое назначение, все 531 области ссылаются на одно или несколько целевых ID. Это первый проход полного покрытия, не подтверждение 14 567 поштучных целевых связей. Приоритет OPEN: точные границы переноса B007/B031/B035/B051/B059/B084/B086; повторные native запросы и lazy demand; новая структура scope Repeat; все новые typed port endpoints; unused ports только после проверки; польза каждого Tool. Не назначать L4 библиотеке новые вызовы. Перед реализацией каждого блока уточнить обе схемы и записи базы, указать исходные порты/линии и целевые порты/линии, затем native A/B и layout той же целостной сборки. После реализации всех компонентов — G00–G10 без исключений. Не менять dev.3. Не выпускать версию.

## BLOCKOUT-01 — diagnostic only, not replacement of target UML
[Diagnostic script](../tools/df3_blockout.py) · [Evidence](evidence/product/df3-blockout-01.json) · [ZBR revision 2](ZBEND_RULES.md). Actual standalone mock: ROOT -> C.Prepare -> C.Route Cases -> C.Output; C.Route Cases calls F.Straight, Turn Down, Turn Up, Track Reuse, Cross, Branch, Obstacle and Reuse, Repeat; C.Output calls F.Multi Input. F.Obstacle and Reuse and F.Repeat share T.Affine. One canonical Demo.Stream Bundle (Mesh, A, B, C, D, Valid) packed in Prepare, unchanged transit through Route Cases, consumed in Output; scalar Signal separate. Four levels. Mock node IDs and source ranges are not actual Z-Bend target IDs, leave target_source OPEN. The blockout exercises the common toolkit without claiming that DF3 product ports/flows or geometry have been implemented.
```mermaid
flowchart LR
 I[Input] --> P[Prepare and pack]
 P -->|Stream Bundle| C[Route Cases]
 C -->|Same Stream| O[Output]
 C -->|Signal| O
 O --> G[Group Output]
 C -.-> F[Route fixture Functions]
 F -.-> T[Shared Affine Tool]
```



## DATA-FLOW-FIRST — ROOT contract review (15.12.2026)
[Data Flow.md](Data%20Flow.md), §10–11, уточняет согласованную макросхему и предварительные контракты 19 Components + 2 shared pair Tools. Machine-readable: `DF3_CROSSWALK.json / root_flow_review`. Все 51 public controls покрыты ссылками; семантический dependency graph из 21 definitions / 56 pairs ацикличен. Это не exact native endpoints, target source ranges или finished layout. Уточнения: B036 Supports не получает Section Table; B039 напрямую производит Flat/valid; отдельные original/section mapping; B007/B015 canonical topology sharing только кандидат; B086 fixed-mode lazy branches сохранить. C.PreviewOutput пока semantic region, граница native groups OPEN. При расхождении с первоначальным рисунком использовать §10; физические пересечения не оценены. W01.1–W01.3 не база; не начинать partial implementation до полной DATA-FLOW-FIRST / FULL-LAYOUT-FIRST подготовки. Все G00–G10 сохранены.


## Internal flow review 01 — Source / Size (15.12.2026)
See [Data Flow.md §12](Data%20Flow.md#12-internal-flow-review-01--source-geometry--bend-size) and `DF3_CROSSWALK.json / internal_flow_reviews.source_size`. Five original B001–B005 (144 nodes / 260 links), five existing target definitions, F.SizeSide and T.EffectiveInterval proposals. DistancePair logical two sockets; SourceBounds proposed four fields (Actual extrema local), BendDimensions and local BendSizeContext Bundle candidates. Preserve exact native branches, scopes, all-false Selective, halfturn radius guard, two nested mode switches and zero-span padding. Actual layout and native endpoints OPEN. No source change, no target DAG change until review.

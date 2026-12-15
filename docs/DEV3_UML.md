# Карта dev.3 — фактически собранный GN

**Неизменяемый эталон.** 40af22641ded53b043a93439a24ebeab44bf220b; Blender 5.3.0 02f0899d78e3. [Скрипт](../reference/dev3/z_bend.py) · [База соответствий](DF3_CROSSWALK.json) · [Целевая карта](DF3_UML.md).

Нативная инвентаризация: 88 деревьев, 8326 нод (6 Frames), 14567 связей, 168 вызовов групп, 912 сокетов интерфейса, 32 пар Repeat, 531 агрегированных областей исходного кода, 1559 направленных пар областей. Максимум 9 деревьев с ROOT. Все вычислительные ноды имеют трассу Python. 513 связей после localize_inputs не имеют исходного Graph.put trace, но реальные endpoints записаны. Это не статический подсчёт функций.

**Как читать.** Bnnn — ID дерева по DFS native export; Bnnn.Kxx — фактический экземпляр вызова, не название функции; Bnnn.Rx — блок вычислительных нод, объединённых по исходным строкам. I/O агрегируют Group Input/Output; вес стрелки — число наблюдавшихся физических связей между блоками. Стрелки внутри одного агрегата опущены, обратные стрелки могут возникать от interleaved вычислений и Repeat; это не новые циклы. Frame не уровень дерева. Это карта потока, не физическая раскладка и не доказательство равнозначности будущего переноса. Полная нативная трасса каждого сокета и связи воспроизводится [экспортёром](../tools/extract_df3_atlas.py). Метки R-блоков — краткие подписи из исходных строк, а не замена семантического контракта.

## Индекс всех групп

| ID | Группа | Уровни | Ноды / связи | Repeat | Цель |
|---|---|---|---|---|---|
| [B000](#b000) | ROOT | 1 | 124 / 298 | 0 | ROOT, C.DisplayRequest, C.PreviewOutput |
| [B001](#b001) | Independent distances | 2 | 5 / 5 | 0 | T.IndependentDistances |
| [B002](#b002) | Linked distances | 2 | 7 / 9 | 0 | T.LinkedDistances |
| [B003](#b003) | D02 Selective | 2 | 27 / 45 | 0 | C.Selective |
| [B004](#b004) | D03 Prepare | 2 | 55 / 106 | 0 | C.Prepare |
| [B005](#b005) | D01 Effective Setbacks | 2 | 50 / 95 | 0 | C.Size |
| [B006](#b006) | D04 D05 Unified guide candidate | 2 | 17 / 50 | 0 | C.BuildGuide |
| [B007](#b007) | D04 General profile candidate | 3 | 82 / 141 | 0 | C.GuideInput, F.FinishRegular |
| [B008](#b008) | D04 Five Point Seed | 4 | 30 / 46 | 0 | F.FivePointSeed |
| [B009](#b009) | D04 Native Bent Guide Candidate | 4 | 195 / 306 | 0 | F.NativeBevelTopology |
| [B010](#b010) | D04 Equal chord candidate | 4 | 83 / 153 | 2 | C.EqualChord |
| [B011](#b011) | Check chord spacing | 5 | 39 / 83 | 0 | F.ChordMeasure |
| [B012](#b012) | D04 Profile field | 4,6 | 83 / 133 | 0 | T.Profile |
| [B013](#b013) | D04 Profile chord field | 6 | 74 / 117 | 0 | T.ProfileChord |
| [B014](#b014) | D04 PCR tridiagonal | 5 | 76 / 117 | 1 | F.PCR |
| [B015](#b015) | D04 Exact profile cases | 3 | 173 / 291 | 0 | F.ExactProfile |
| [B016](#b016) | D05 Ordered semantic guide pair | 3 | 66 / 103 | 0 | F.StationPair |
| [B017](#b017) | D06 Straight Margins candidate | 2 | 291 / 551 | 0 | C.Margins |
| [B018](#b018) | D06 Before Margins pair rank | 3 | 149 / 263 | 1 | F.RankMargins |
| [B019](#b019) | Map length | 2 | 22 / 85 | 0 | C.Mapping |
| [B020](#b020) | D06 Automatic mapping candidate | 3,4 | 240 / 408 | 0 | F.AutoMap |
| [B021](#b021) | D06 Piecewise affine field | 4,5 | 37 / 75 | 0 | T.AffineMap |
| [B022](#b022) | D06 Unsnapped preserved Manual placement | 3 | 258 / 526 | 0 | C.Mapping |
| [B023](#b023) | D06 Fixed placement Manual allocation | 4 | 180 / 321 | 0 | F.FixedAllocation |
| [B024](#b024) | D06 Paired knot field | 3,4,5 | 48 / 92 | 0 | T.PairedMap |
| [B025](#b025) | Check interval | 4 | 27 / 50 | 0 | T.CheckedInterval |
| [B026](#b026) | Positive root | 4 | 59 / 85 | 0 | T.PositiveRoot |
| [B027](#b027) | D06 Fit Guide joint Snap Freeze Manual candidate | 3 | 61 / 132 | 0 | C.Mapping |
| [B028](#b028) | D06 Fit Freeze pair rank | 4 | 154 / 274 | 1 | F.RankFit |
| [B029](#b029) | D06 Fixed placement joint Snap extended | 3 | 134 / 275 | 0 | C.Mapping |
| [B030](#b030) | D06 Fixed exterior Freeze pair rank | 4 | 155 / 277 | 1 | F.RankExterior |
| [B031](#b031) | Thickness compensation sections | 2 | 666 / 1232 | 0 | C.Thickness, F.ResolveBoundary, F.EndRegion, T.BoundaryCompatible, T.SectionSample, T.ExactBlend |
| [B032](#b032) | D09 Reference section table | 3 | 127 / 209 | 0 | F.SectionTable |
| [B033](#b033) | Thickness zone limits | 3 | 143 / 264 | 0 | C.Thickness |
| [B034](#b034) | Thickness snap centers | 4 | 90 / 152 | 1 | F.SnapCenters |
| [B035](#b035) | D06 D10 Support candidate | 2 | 9 / 46 | 0 | ROOT, C.Supports, C.CutPlan, C.Islands |
| [B036](#b036) | Support guides | 3 | 10 / 26 | 0 | C.Supports |
| [B037](#b037) | D10 Support reference stations | 4 | 77 / 121 | 0 | F.SupportStations |
| [B038](#b038) | D10 Planar support plane records | 4 | 65 / 105 | 0 | F.PlanarRows |
| [B039](#b039) | D07 Full-domain finalized Flat Guide candidate | 3 | 38 / 64 | 0 | C.CutPlan |
| [B040](#b040) | D07 Ordered Follow Profile plan | 4 | 4 / 15 | 0 | C.CutPlan |
| [B041](#b041) | D07 Ordered source cut plan | 5 | 126 / 212 | 0 | F.BasePlan |
| [B042](#b042) | D07 Follow Profile cut union | 5 | 45 / 62 | 0 | F.FollowUnion |
| [B043](#b043) | D08 D10 Original island pipeline | 3 | 42 / 91 | 1 | C.Islands |
| [B044](#b044) | D07 Filter finalized rows for original island | 4 | 11 / 17 | 0 | F.FilterPlan |
| [B045](#b045) | D08 Local peel or pre.4 comparison | 4 | 7 / 20 | 0 | C.Islands |
| [B046](#b046) | D08 Single Island X Repeat guarded | 5 | 74 / 113 | 1 | C.Islands |
| [B047](#b047) | D08 Single Island X Cut | 6 | 96 / 135 | 0 | F.XCut |
| [B048](#b048) | D08 Local ascending peel guarded | 5 | 88 / 142 | 1 | C.Islands |
| [B049](#b049) | D08 Slice point and edge birth | 6 | 79 / 128 | 0 | F.XBirth |
| [B050](#b050) | D08 Clean and certify both halves | 6 | 52 / 86 | 0 | C.Islands |
| [B051](#b051) | D08 Cleanup slice vertices | 7 | 55 / 74 | 1 | F.ClassifySlice, F.CleanupCertified |
| [B052](#b052) | D08 D10 Dissolve one internal point | 6,8 | 212 / 352 | 0 | F.CleanupCertified |
| [B053](#b053) | D08 D10 Cleanup UV linearity | 7,9 | 41 / 60 | 1 | T.UVLinearity |
| [B054](#b054) | D08 Current cut boundary agreement | 7 | 53 / 84 | 0 | F.SeamAgreement |
| [B055](#b055) | D09 Deform sliced mesh | 4 | 77 / 139 | 0 | T.DeformSections |
| [B056](#b056) | D10 Planar cuts one original island | 4 | 58 / 99 | 1 | C.Islands |
| [B057](#b057) | D08 Single Island Planar Cut | 5 | 95 / 132 | 0 | F.PlanarCut |
| [B058](#b058) | D10 Support point and edge birth | 5 | 79 / 131 | 0 | F.PlanarBirth |
| [B059](#b059) | D10 Cleanup support vertices | 5 | 46 / 63 | 1 | F.ClassifyPlanar, F.CleanupCertified |
| [B060](#b060) | Final triangulation | 2 | 14 / 37 | 0 | C.Triangulate |
| [B061](#b061) | D11 Actual mapped reflection witness | 3 | 92 / 169 | 0 | F.Reflection |
| [B062](#b062) | D11 Requested native topology | 3 | 59 / 108 | 0 | C.Triangulate |
| [B063](#b063) | D11 Certified actual n-gon topology | 4 | 47 / 71 | 0 | C.Triangulate |
| [B064](#b064) | D11 General actual polygon cycle witness | 5 | 95 / 151 | 2 | F.NgonCycles |
| [B065](#b065) | D11 General strictly convex polygon witness | 5 | 54 / 84 | 1 | F.Convex |
| [B066](#b066) | D11 General simple planar polygon witness | 5 | 133 / 219 | 1 | F.Simple |
| [B067](#b067) | D11 Actual n-gon BEAUTY compatibility witness | 5 | 160 / 264 | 2 | F.NgonBeauty |
| [B068](#b068) | D11 Native common polygon interval feasibility | 5 | 130 / 221 | 3 | F.CommonFeasibility |
| [B069](#b069) | D11 Actual n-gon CLIP compatibility witness | 5 | 160 / 264 | 2 | F.NgonClip |
| [B070](#b070) | D11 Actual n-gon CLIP fan compatibility witness | 5 | 163 / 267 | 2 | F.NgonFan |
| [B071](#b071) | D11 Isolated convex reciprocal fan pose | 6 | 77 / 131 | 0 | T.FanPose |
| [B072](#b072) | D11 Quad symmetric plan witness | 4 | 221 / 418 | 0 | C.Triangulate |
| [B073](#b073) | D11 Indexed quad cycle witness | 5 | 320 / 584 | 3 | F.QuadCycle |
| [B074](#b074) | D11 Planar quad diagonal witness | 5 | 101 / 166 | 0 | F.QuadDiagonals |
| [B075](#b075) | Compare points | 5 | 22 / 40 | 0 | T.ComparePoints |
| [B076](#b076) | D11 Regular source strip edge witness | 4 | 303 / 536 | 0 | F.RegularStrip |
| [B077](#b077) | D11 Native longitudinal groups | 4 | 10 / 9 | 0 | F.StripComponents |
| [B078](#b078) | D11 Actual quotient graph witness | 4 | 86 / 121 | 1 | F.StripGraph |
| [B079](#b079) | D11 Grouped actual graph roots | 4 | 12 / 15 | 0 | F.StripRoots |
| [B080](#b080) | D11 Alternate component parity witness | 4 | 63 / 100 | 1 | F.StripParity |
| [B081](#b081) | D11 Alternate reflected face plan witness | 4 | 141 / 217 | 0 | F.AlternateTransfer |
| [B082](#b082) | D11 Native triangulation emitter | 4 | 42 / 65 | 0 | F.EmitTriangles |
| [B083](#b083) | D12 Restore and join | 2 | 23 / 38 | 0 | C.RestoreSelected, C.PreviewOutput |
| [B084](#b084) | Origin Anchor | 2 | 62 / 99 | 0 | C.ResolveAnchor, C.FinalPosition, C.PreviewOutput |
| [B085](#b085) | D13 Bounds setup | 2 | 59 / 92 | 0 | C.BoundsDisplay |
| [B086](#b086) | D13 Internal Preview selector | 2 | 63 / 111 | 0 | C.PreviewOutput, F.SelectDisplay |
| [B087](#b087) | Result and messages | 2 | 48 / 84 | 0 | C.PreviewOutput, F.OutputStatus |

## Детальные схемы

<a id="b000"></a>
### B000 · ROOT

Исходник `generate` [L7639–7983](../reference/dev3/z_bend.py#L7639-L7983), создание группы [L7657](../reference/dev3/z_bend.py#L7657). Уровни: 1. Ноды/связи: 124/298.

**Входы:** `geo:GEO (Socket_0)`, `selective:BOOL (Socket_1)`, `origin_anchor:MENU (Socket_53)`, `anchor_offset:VECTOR (Socket_55)`, `axis:MENU (Socket_3)`, `invert:BOOL (Socket_4)`, `mirror_x:BOOL (Socket_5)`, `mirror_y:BOOL (Socket_6)`, `mirror_z:BOOL (Socket_7)`, `angle:ANGLE (Socket_10)`, `length:PAIR (Socket_11)`, `size_mode:MENU (Socket_12)`, `setback:PAIR (Socket_13)`, `radius:PAIR (Socket_14)`, `straight_length:PAIR (Socket_15)`, `profile:FLOAT (Socket_16)`, `segments:INT (Socket_17)`, `optimize:BOOL (Socket_18)`, `curve_depth:DIST (Socket_19)`, `thickness_compensation:PERCENT (Socket_9)`, `thickness_start:PERCENT (Socket_59)`, `thickness_end:PERCENT (Socket_60)`, `thickness_zones:PAIR (Socket_61)`, `thickness_snap:BOOL (Socket_62)`, `thickness_transition:PAIR (Socket_63)`, `bounds_mode:MENU (Socket_21)`, `bounds_min:VECTOR (Socket_22)`, `bounds_max:VECTOR (Socket_23)`, `show_bounds:BOOL (Socket_24)`, `length_mode:MENU (Socket_26)`, `custom_length:DIST (Socket_27)`, `alignment:MENU (Socket_28)`, `placement:DIST (Socket_29)`, `manual:BOOL (Socket_30)`, `width:PERCENT (Socket_31)`, `bias:FLOAT (Socket_32)`, `freeze:PAIR (Socket_34)`, `snap_freeze:BOOL (Socket_35)`, `margins:PAIR (Socket_37)`, `snap_margins:BOOL (Socket_38)`, `support_start:BOOL (Socket_40)`, `support_end:BOOL (Socket_41)`, `support_gap:PAIR (Socket_42)`, `support_placement:MENU (Socket_43)`, `cleanup_cuts:BOOL (Socket_56)`, `triangulate:BOOL (Socket_45)`, `tri_method:MENU (Socket_46)`, `snap_rule:MENU (Socket_48)`, `preview:MENU (Socket_49)`, `only_selective:BOOL (Socket_57)`, `point_size:DIST (Socket_50)`, `realize:BOOL (Socket_51)`.

**Выходы:** `result:GEO (Socket_52)`.

**Нативные операции (фактические типы/число):** BooleanMath ×9, Compare ×11, IsViewport ×1, JoinGeometry ×3, MenuSwitch ×10, Switch ×25, Warning ×8, NodeSeparateBundle ×2, Math ×6, SeparateXYZ ×2.

**Вызовы:** B000.K01 → [B001](#b001) [L7715](../reference/dev3/z_bend.py#L7715); B000.K02 → [B002](#b002) [L7715](../reference/dev3/z_bend.py#L7715); B000.K03 → [B001](#b001) [L7715](../reference/dev3/z_bend.py#L7715); B000.K04 → [B002](#b002) [L7715](../reference/dev3/z_bend.py#L7715); B000.K05 → [B002](#b002) [L7715](../reference/dev3/z_bend.py#L7715); B000.K06 → [B002](#b002) [L7715](../reference/dev3/z_bend.py#L7715); B000.K07 → [B002](#b002) [L7715](../reference/dev3/z_bend.py#L7715); B000.K08 → [B001](#b001) [L7715](../reference/dev3/z_bend.py#L7715); B000.K09 → [B001](#b001) [L7715](../reference/dev3/z_bend.py#L7715); B000.K10 → [B003](#b003) [L7718](../reference/dev3/z_bend.py#L7718); B000.K11 → [B004](#b004) [L7721](../reference/dev3/z_bend.py#L7721); B000.K12 → [B005](#b005) [L7725](../reference/dev3/z_bend.py#L7725); B000.K13 → [B006](#b006) [L7739](../reference/dev3/z_bend.py#L7739); B000.K14 → [B017](#b017) [L7745](../reference/dev3/z_bend.py#L7745); B000.K15 → [B019](#b019) [L7761](../reference/dev3/z_bend.py#L7761); B000.K16 → [B031](#b031) [L7785](../reference/dev3/z_bend.py#L7785); B000.K17 → [B035](#b035) [L7804](../reference/dev3/z_bend.py#L7804); B000.K18 → [B060](#b060) [L7832](../reference/dev3/z_bend.py#L7832); B000.K19 → [B083](#b083) [L7844](../reference/dev3/z_bend.py#L7844); B000.K20 → [B084](#b084) [L7858](../reference/dev3/z_bend.py#L7858); B000.K21 → [B085](#b085) [L7864](../reference/dev3/z_bend.py#L7864); B000.K22 → [B086](#b086) [L7886](../reference/dev3/z_bend.py#L7886); B000.K23 → [B086](#b086) [L7886](../reference/dev3/z_bend.py#L7886); B000.K24 → [B086](#b086) [L7886](../reference/dev3/z_bend.py#L7886); B000.K25 → [B086](#b086) [L7886](../reference/dev3/z_bend.py#L7886); B000.K26 → [B086](#b086) [L7886](../reference/dev3/z_bend.py#L7886); B000.K27 → [B084](#b084) [L7908](../reference/dev3/z_bend.py#L7908); B000.K28 → [B087](#b087) [L7919](../reference/dev3/z_bend.py#L7919).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Uniform weight from thickness compensation · L7706–7715 · 21"]
 R2["D02 Selective · L7718–7761 · 9"]
 R3["Thickness compensation · L7783–7808 · 8"]
 R4["Triangulate · L7832–7866 · 11"]
 R5["Prepared mesh and actual slicing cutters · L7880–7890 · 17"]
 R6["Validity of requested  · L7891–7915 · 14"]
 R7["Is viewport setup · L7916–7928 · 15"]
 R8["Original mapping validity for warnings · L7929–7936 · 10"]
 R1 -->|21| R2
 R1 -->|10| R3
 R1 -->|6| R4
 R1 -->|10| R5
 R1 -->|5| R6
 R1 -->|2| R7
 R2 -->|6| R3
 R2 -->|13| R4
 R2 -->|6| R5
 R2 -->|2| R6
 R2 -->|6| R7
 R2 -->|1| R8
 R3 -->|7| R4
 R3 -->|6| R5
 R3 -->|1| R7
 R3 -->|4| R8
 R4 -->|2| R6
 R4 -->|3| R7
 R5 -->|12| R6
 R6 -->|4| R7
 R7 -->|2| R8
 R7 -->|1| O
 R8 -->|1| R7
 I -->|20| R1
 I -->|19| R2
 I -->|9| R3
 I -->|11| R4
 I -->|10| R5
 I -->|4| R6
 I -->|3| R7
```

**Переход:** [ROOT](DF3_UML.md#root), [C.DisplayRequest](DF3_UML.md#c-displayrequest), [C.PreviewOutput](DF3_UML.md#c-previewoutput). Public sockets and exact allocation order; decode controls near consumers; move display requests before expensive stages; single output with status flags and warning frame.

<a id="b001"></a>
### B001 · Independent distances

Исходник `build_distance_pair` [L849–857](../reference/dev3/z_bend.py#L849-L857), создание группы [L851](../reference/dev3/z_bend.py#L851). Уровни: 2. Ноды/связи: 5/5.

**Входы:** `pair:PAIR (Socket_0)`.

**Выходы:** `first:DIST (Socket_1)`, `second:DIST (Socket_2)`.

**Нативные операции (фактические типы/число):** Math ×2, SeparateXYZ ×1.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["first,second=decode_pair(g, Distance ,i  pair  ,inherit) · L852–852 · 3"]
 R1 -->|2| O
 I -->|1| R1
```

**Переход:** [T.IndependentDistances](DF3_UML.md#t-independentdistances). Clamp independent distances; preserve no inheritance.

<a id="b002"></a>
### B002 · Linked distances

Исходник `build_distance_pair` [L849–857](../reference/dev3/z_bend.py#L849-L857), создание группы [L851](../reference/dev3/z_bend.py#L851). Уровни: 2. Ноды/связи: 7/9.

**Входы:** `pair:PAIR (Socket_0)`.

**Выходы:** `first:DIST (Socket_1)`, `second:DIST (Socket_2)`.

**Нативные операции (фактические типы/число):** Compare ×1, Switch ×1, Math ×2, SeparateXYZ ×1.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["first,second=decode_pair(g, Distance ,i  pair  ,inherit) · L852–852 · 5"]
 R1 -->|2| O
 I -->|1| R1
```

**Переход:** [T.LinkedDistances](DF3_UML.md#t-linkeddistances). Preserve linked distance sentinel and nonnegative values.

<a id="b003"></a>
### B003 · D02 Selective

Исходник `build_selective` [L702–752](../reference/dev3/z_bend.py#L702-L752), создание группы [L704](../reference/dev3/z_bend.py#L704). Уровни: 2. Ноды/связи: 27/45.

**Входы:** `geo:GEO (Socket_0)`, `mask:BOOL (Socket_1)`, `realize:BOOL (Socket_2)`.

**Выходы:** `selected:GEO (Socket_3)`, `bypass:GEO (Socket_4)`, `has_faces:BOOL (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×7, AttributeDomainSize ×1, CaptureAttribute ×2, DeleteGeometry ×5, InputMeshEdgeNeighbors ×1, InputMeshVertexNeighbors ×1, JoinGeometry ×1, RealizeInstances ×1, SeparateComponents ×1, SeparateGeometry ×1, Switch ×2.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [C.Selective](DF3_UML.md#c-selective). Separate selected FACE surface and unchanged bypass including loose/nonmesh; preserve optional Realize and all-false contract.

<a id="b004"></a>
### B004 · D03 Prepare

Исходник `build_prepare` [L771–802](../reference/dev3/z_bend.py#L771-L802), создание группы [L775](../reference/dev3/z_bend.py#L775). Уровни: 2. Ноды/связи: 55/106.

**Входы:** `geo:GEO (Socket_0)`, `axis:INT (Socket_1)`, `mx:BOOL (Socket_2)`, `my:BOOL (Socket_3)`, `mz:BOOL (Socket_4)`, `custom:BOOL (Socket_5)`, `min:VECTOR (Socket_6)`, `max:VECTOR (Socket_7)`.

**Выходы:** `geo_out:GEO (Socket_8)`, `actual_min:VECTOR (Socket_9)`, `actual_max:VECTOR (Socket_10)`, `design_min:VECTOR (Socket_11)`, `design_max:VECTOR (Socket_12)`, `eff_min:VECTOR (Socket_13)`, `eff_max:VECTOR (Socket_14)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×5, BoundBox ×1, FlipFaces ×1, InputPosition ×1, SetPosition ×1, Switch ×13, CombineXYZ ×7, Math ×15, SeparateXYZ ×5, VectorMath ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [C.Prepare](DF3_UML.md#c-prepare). Transform only selected geometry; actual, design and effective bounds are different artifacts.

<a id="b005"></a>
### B005 · D01 Effective Setbacks

Исходник `build_size` [L932–975](../reference/dev3/z_bend.py#L932-L975), создание группы [L939](../reference/dev3/z_bend.py#L939). Уровни: 2. Ноды/связи: 50/95.

**Входы:** `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `a0:DIST (Socket_2)`, `a1:DIST (Socket_3)`, `r0:DIST (Socket_4)`, `r1:DIST (Socket_5)`, `h0:DIST (Socket_6)`, `h1:DIST (Socket_7)`, `mode:INT (Socket_8)`, `angle:ANGLE (Socket_9)`.

**Выходы:** `s0:DIST (Socket_10)`, `s1:DIST (Socket_11)`.

**Нативные операции (фактические типы/число):** Compare ×11, Switch ×16, Math ×20.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [C.Size](DF3_UML.md#c-size). Size mode decoding, setbacks, validity and unchanged units.

<a id="b006"></a>
### B006 · D04 D05 Unified guide candidate

Исходник `build_guide_pair_candidate` [L1782–1803](../reference/dev3/z_bend.py#L1782-L1803), создание группы [L1785](../reference/dev3/z_bend.py#L1785). Уровни: 2. Ноды/связи: 17/50.

**Входы:** `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`.

**Выходы:** `bent:GEO (Socket_7)`, `flat:GEO (Socket_8)`, `curve:GEO (Socket_9)`, `valid:BOOL (Socket_10)`, `length:DIST (Socket_11)`.

**Нативные операции (фактические типы/число):** BooleanMath ×1, Compare ×5, Switch ×6.

**Вызовы:** B006.K01 → [B007](#b007) [L1787](../reference/dev3/z_bend.py#L1787); B006.K02 → [B015](#b015) [L1788](../reference/dev3/z_bend.py#L1788); B006.K03 → [B016](#b016) [L1797](../reference/dev3/z_bend.py#L1797).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Regular numerical guide · L1787–1795 · 9"]
 R2["Zero end shoulder · L1796–1798 · 6"]
 R1 -->|8| R2
 R2 -->|5| O
 I -->|18| R1
 I -->|4| R2
```

**Переход:** [C.BuildGuide](DF3_UML.md#c-buildguide). Choose regular or exact mathematical guide by original scope; reduce semantic stations, not fallback substitution.

<a id="b007"></a>
### B007 · D04 General profile candidate

Исходник `build_general_guide` [L1516–1590](../reference/dev3/z_bend.py#L1516-L1590), создание группы [L1523](../reference/dev3/z_bend.py#L1523). Уровни: 3. Ноды/связи: 82/141.

**Входы:** `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`.

**Выходы:** `curve:GEO (Socket_7)`, `candidate:GEO (Socket_8)`, `supported:BOOL (Socket_9)`, `valid:BOOL (Socket_10)`, `spread:FLOAT (Socket_11)`.

**Нативные операции (фактические типы/число):** BooleanMath ×10, Compare ×16, CurveToMesh ×1, InputIndex ×1, InputNamedAttribute ×1, SampleIndex ×1, SetPosition ×1, Switch ×10, CombineXYZ ×4, Math ×14, VectorMath ×15.

**Вызовы:** B007.K01 → [B008](#b008) [L1537](../reference/dev3/z_bend.py#L1537); B007.K02 → [B009](#b009) [L1538](../reference/dev3/z_bend.py#L1538); B007.K03 → [B010](#b010) [L1547](../reference/dev3/z_bend.py#L1547); B007.K04 → [B012](#b012) [L1550](../reference/dev3/z_bend.py#L1550).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Profile magnitude · L1525–1529 · 11"]
 R2["Non-sharp profile · L1530–1538 · 10"]
 R3["Canonical point table · L1539–1547 · 10"]
 R4["Ordered station ID · L1548–1554 · 10"]
 R5["Normalized chord · L1555–1561 · 11"]
 R6["Signed profile · L1562–1569 · 11"]
 R7["Bend End index · L1570–1572 · 10"]
 R8["Restore ordered Bevel station positions · L1573–1576 · 5"]
 R1 -->|1| R2
 R1 -->|2| R3
 R1 -->|1| R8
 R1 -->|1| O
 R2 -->|6| R1
 R2 -->|1| R3
 R2 -->|1| R8
 R3 -->|6| R4
 R3 -->|1| R6
 R3 -->|2| R8
 R3 -->|1| O
 R4 -->|6| R5
 R4 -->|3| R6
 R4 -->|4| R7
 R5 -->|1| R6
 R5 -->|1| R8
 R6 -->|8| R7
 R7 -->|1| R8
 R8 -->|3| O
 I -->|2| R1
 I -->|8| R2
 I -->|7| R3
 I -->|3| R4
 I -->|6| R6
 I -->|2| R7
```

**Переход:** [C.GuideInput](DF3_UML.md#c-guideinput), [F.FinishRegular](DF3_UML.md#f-finishregular). Separate canonical table and normalized solver input from final coordinate restoration; retain support checks, exact endpoints and signed profile.

<a id="b008"></a>
### B008 · D04 Five Point Seed

Исходник `build_seed` [L858–881](../reference/dev3/z_bend.py#L858-L881), создание группы [L860](../reference/dev3/z_bend.py#L860). Уровни: 4. Ноды/связи: 30/46.

**Входы:** `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`.

**Выходы:** `seed:GEO (Socket_5)`.

**Нативные операции (фактические типы/число):** Compare ×5, InputIndex ×1, MeshLine ×1, SetPosition ×1, Switch ×6, CombineXYZ ×4, Math ×10.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.FivePointSeed](DF3_UML.md#f-fivepointseed). Canonical ordered five-point seed; same coordinates and point roles.

<a id="b009"></a>
### B009 · D04 Native Bent Guide Candidate

Исходник `build_bent_guide` [L976–1171](../reference/dev3/z_bend.py#L976-L1171), создание группы [L987](../reference/dev3/z_bend.py#L987). Уровни: 4. Ноды/связи: 195/306.

**Входы:** `seed:GEO (Socket_0)`, `l0:DIST (Socket_1)`, `l1:DIST (Socket_2)`, `s0:DIST (Socket_3)`, `s1:DIST (Socket_4)`, `angle:ANGLE (Socket_5)`, `profile:FLOAT (Socket_6)`, `segments:INT (Socket_7)`.

**Выходы:** `curve:GEO (Socket_8)`, `valid:BOOL (Socket_9)`, `supported:BOOL (Socket_10)`.

**Нативные операции (фактические типы/число):** BooleanMath ×43, Compare ×45, AttributeDomainSize ×10, CurvePrimitiveLine ×1, InputIndex ×2, InputMeshVertexNeighbors ×1, InputPosition ×2, MergeByDistance ×1, MeshBevel ×1, MeshToCurve ×2, ReverseCurve ×1, SampleCurve ×2, SeparateGeometry ×7, SetPosition ×3, Switch ×10, CombineXYZ ×4, Math ×31, VectorMath ×25.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.NativeBevelTopology](DF3_UML.md#f-nativebeveltopology). Native Bevel and exact topology/certification; same supported case logic.

<a id="b010"></a>
### B010 · D04 Equal chord candidate

Исходник `build_equal_chord` [L1435–1515](../reference/dev3/z_bend.py#L1435-L1515), создание группы [L1442](../reference/dev3/z_bend.py#L1442). Уровни: 4. Ноды/связи: 83/153.

**Входы:** `geo:GEO (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`, `segments:INT (Socket_5)`.

**Выходы:** `geo_out:GEO (Socket_6)`, `valid:BOOL (Socket_7)`, `spread:FLOAT (Socket_8)`.

**Нативные операции (фактические типы/число):** BooleanMath ×10, Compare ×6, InputIndex ×1, InputNamedAttribute ×4, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×6, StoreNamedAttribute ×4, Switch ×8, CombineXYZ ×1, Math ×23, VectorMath ×4.

**Вызовы:** B010.K01 → [B011](#b011) [L1461](../reference/dev3/z_bend.py#L1461); B010.K02 → [B011](#b011) [L1467](../reference/dev3/z_bend.py#L1467); B010.K03 → [B014](#b014) [L1480](../reference/dev3/z_bend.py#L1480); B010.K04 → [B011](#b011) [L1497](../reference/dev3/z_bend.py#L1497); B010.K05 → [B011](#b011) [L1501](../reference/dev3/z_bend.py#L1501); B010.K06 → [B011](#b011) [L1511](../reference/dev3/z_bend.py#L1511).

**Repeat:** Newton iteration input ↔ Newton iteration output ([L1466](../reference/dev3/z_bend.py#L1466)); Backtracking search input ↔ Backtracking search output ([L1483](../reference/dev3/z_bend.py#L1483)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Total table points · L1444–1450 · 11"]
 R2["Clamp upper one · L1451–1462 · 10"]
 R3["Converged seed needs no iteration · L1463–1473 · 11"]
 R4["Jacobian upper · L1474–1483 · 11"]
 R5["Backtracking factor · L1484–1490 · 11"]
 R6["Reflected proposed u · L1491–1496 · 10"]
 R7["Not already converged · L1497–1508 · 11"]
 R8["Retain converged or invalid state · L1509–1511 · 2"]
 R1 -->|1| R2
 R1 -->|2| R3
 R1 -->|3| R4
 R1 -->|3| R5
 R1 -->|1| R6
 R2 -->|2| R3
 R2 -->|1| R6
 R3 -->|7| R4
 R3 -->|2| R5
 R3 -->|1| R6
 R3 -->|2| R7
 R3 -->|2| R8
 R3 -->|1| O
 R4 -->|2| R5
 R4 -->|1| R6
 R4 -->|3| R7
 R4 -->|1| R8
 R5 -->|6| R6
 R6 -->|2| R7
 R7 -->|1| R4
 R7 -->|1| R8
 R8 -->|1| R3
 R8 -->|2| O
 I -->|3| R1
 I -->|10| R2
 I -->|5| R3
 I -->|1| R5
 I -->|10| R7
 I -->|5| R8
```

**Переход:** [C.EqualChord](DF3_UML.md#c-equalchord). Newton and backtracking Repeat in one dedicated component; keep convergence, last candidate and all six calls.

<a id="b011"></a>
### B011 · Check chord spacing

Исходник `build_chord_measure` [L1391–1434](../reference/dev3/z_bend.py#L1391-L1434), создание группы [L1397](../reference/dev3/z_bend.py#L1397). Уровни: 5. Ноды/связи: 39/83.

**Входы:** `geo:GEO (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`, `segments:INT (Socket_5)`.

**Выходы:** `d:VECTOR (Socket_6)`, `left:VECTOR (Socket_7)`, `right:VECTOR (Socket_8)`, `r:FLOAT (Socket_9)`, `cost:FLOAT (Socket_10)`, `spread:FLOAT (Socket_11)`, `valid:BOOL (Socket_12)`, `converged:BOOL (Socket_13)`.

**Нативные операции (фактические типы/число):** BooleanMath ×6, Compare ×9, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×1, SampleIndex ×2, Switch ×1, Math ×8, VectorMath ×3.

**Вызовы:** B011.K01 → [B012](#b012) [L1408](../reference/dev3/z_bend.py#L1408); B011.K02 → [B013](#b013) [L1412](../reference/dev3/z_bend.py#L1412); B011.K03 → [B013](#b013) [L1413](../reference/dev3/z_bend.py#L1413).

**Repeat:** нет.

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

**Переход:** [F.ChordMeasure](DF3_UML.md#f-chordmeasure). Actual chord residual, derivatives, cost, spread and validity; shared by solver queries.

<a id="b012"></a>
### B012 · D04 Profile field

Исходник `build_profile_field` [L1180–1229](../reference/dev3/z_bend.py#L1180-L1229), создание группы [L1186](../reference/dev3/z_bend.py#L1186). Уровни: 4, 6. Ноды/связи: 83/133.

**Входы:** `u:FLOAT (Socket_0)`, `s0:FLOAT (Socket_1)`, `s1:FLOAT (Socket_2)`, `angle:ANGLE (Socket_3)`, `p:FLOAT (Socket_4)`.

**Выходы:** `point:VECTOR (Socket_5)`, `derivative:VECTOR (Socket_6)`.

**Нативные операции (фактические типы/число):** Compare ×4, Switch ×8, CombineXYZ ×3, Math ×61, VectorMath ×4.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.Profile](DF3_UML.md#t-profile). Exact analytic profile point and derivative; typed leaf, no hidden field context.

<a id="b013"></a>
### B013 · D04 Profile chord field

Исходник `build_profile_delta` [L1230–1286](../reference/dev3/z_bend.py#L1230-L1286), создание группы [L1236](../reference/dev3/z_bend.py#L1236). Уровни: 6. Ноды/связи: 74/117.

**Входы:** `u:FLOAT (Socket_0)`, `v:FLOAT (Socket_1)`, `s0:FLOAT (Socket_2)`, `s1:FLOAT (Socket_3)`, `angle:ANGLE (Socket_4)`, `p:FLOAT (Socket_5)`.

**Выходы:** `delta:VECTOR (Socket_6)`.

**Нативные операции (фактические типы/число):** BooleanMath ×1, Compare ×4, Switch ×5, CombineXYZ ×3, Math ×55, VectorMath ×3.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.ProfileChord](DF3_UML.md#t-profilechord). Stable analytic chord delta between u and v; do not replace with subtraction of independently rounded positions.

<a id="b014"></a>
### B014 · D04 PCR tridiagonal

Исходник `build_pcr` [L1320–1390](../reference/dev3/z_bend.py#L1320-L1390), создание группы [L1322](../reference/dev3/z_bend.py#L1322). Уровни: 5. Ноды/связи: 76/117.

**Входы:** `geo:GEO (Socket_0)`, `count:INT (Socket_1)`.

**Выходы:** `geo_out:GEO (Socket_2)`, `valid:BOOL (Socket_3)`.

**Нативные операции (фактические типы/число):** BooleanMath ×10, Compare ×11, AttributeStatistic ×1, CaptureAttribute ×1, InputIndex ×1, InputNamedAttribute ×6, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, StoreNamedAttribute ×5, Switch ×6, CombineXYZ ×1, Math ×22, SeparateXYZ ×4.

**Вызовы:** нет.

**Repeat:** PCR reduction input ↔ PCR reduction output ([L1328](../reference/dev3/z_bend.py#L1328)).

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

**Переход:** [F.PCR](DF3_UML.md#f-pcr). One native PCR reduction Repeat with existing coefficient attributes, pivot guards and row order.

<a id="b015"></a>
### B015 · D04 Exact profile cases

Исходник `build_special_guide` [L1598–1722](../reference/dev3/z_bend.py#L1598-L1722), создание группы [L1604](../reference/dev3/z_bend.py#L1604). Уровни: 3. Ноды/связи: 173/291.

**Входы:** `l0:DIST (Socket_0)`, `l1:DIST (Socket_1)`, `s0:DIST (Socket_2)`, `s1:DIST (Socket_3)`, `angle:ANGLE (Socket_4)`, `profile:FLOAT (Socket_5)`, `segments:INT (Socket_6)`.

**Выходы:** `curve:GEO (Socket_7)`, `supported:BOOL (Socket_8)`, `valid:BOOL (Socket_9)`, `collapse:BOOL (Socket_10)`, `corner_idx:INT (Socket_11)`.

**Нативные операции (фактические типы/число):** BooleanMath ×48, Compare ×27, InputIndex ×1, SetPosition ×1, Switch ×23, CombineXYZ ×3, Math ×46, VectorMath ×18.

**Вызовы:** B015.K01 → [B008](#b008) [L1673](../reference/dev3/z_bend.py#L1673); B015.K02 → [B009](#b009) [L1674](../reference/dev3/z_bend.py#L1674).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Magnitude · L1608–1622 · 28"]
 R2["Positive resolution · L1623–1636 · 22"]
 R3["More than one segment · L1637–1652 · 22"]
 R4["Sum normalized spans · L1653–1664 · 27"]
 R5["No interior sharp corner · L1667–1684 · 23"]
 R6["Before leg parameter · L1685–1698 · 22"]
 R7["True collapse · L1699–1715 · 22"]
 R8["valid=and_all(g, Exact topology valid ,defined,canon  valid  ,reflection_ok) · L1716–1717 · 3"]
 R1 -->|15| R2
 R1 -->|10| R3
 R1 -->|5| R5
 R1 -->|1| R6
 R1 -->|5| R7
 R2 -->|5| R1
 R2 -->|3| R3
 R2 -->|1| O
 R3 -->|2| R2
 R3 -->|7| R4
 R3 -->|2| R5
 R3 -->|1| R6
 R3 -->|2| R7
 R3 -->|1| R8
 R3 -->|1| O
 R4 -->|1| R5
 R4 -->|4| R6
 R5 -->|12| R6
 R5 -->|16| R7
 R5 -->|1| R8
 R5 -->|1| O
 R6 -->|2| R7
 R7 -->|2| R8
 R8 -->|2| O
 I -->|12| R1
 I -->|7| R2
 I -->|4| R3
 I -->|4| R4
 I -->|8| R5
 I -->|1| R6
 I -->|1| R7
```

**Переход:** [F.ExactProfile](DF3_UML.md#f-exactprofile). Exact straight, sharp, halfturn and degenerate cases. Use same canonical Bevel producer only if demand and validity preserved.

<a id="b016"></a>
### B016 · D05 Ordered semantic guide pair

Исходник `build_station_pair` [L1723–1781](../reference/dev3/z_bend.py#L1723-L1781), создание группы [L1730](../reference/dev3/z_bend.py#L1730). Уровни: 3. Ноды/связи: 66/103.

**Входы:** `curve:GEO (Socket_0)`, `segments:INT (Socket_1)`, `collapse:BOOL (Socket_2)`, `corner_idx:INT (Socket_3)`, `drop_start:BOOL (Socket_4)`, `drop_end:BOOL (Socket_5)`.

**Выходы:** `curve_out:GEO (Socket_6)`, `bent:GEO (Socket_7)`, `flat:GEO (Socket_8)`, `length:DIST (Socket_9)`, `valid:BOOL (Socket_10)`.

**Нативные операции (фактические типы/число):** BooleanMath ×11, Compare ×14, AttributeDomainSize ×2, AttributeStatistic ×1, CurveLength ×1, CurveToMesh ×3, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×2, SampleIndex ×1, SetPosition ×1, SplineParameter ×1, StoreNamedAttribute ×3, Switch ×10, CombineXYZ ×1, Math ×10.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.StationPair](DF3_UML.md#f-stationpair). Ordered semantic station reduction and unfolding; preserve role tags, collapse and station lengths.

<a id="b017"></a>
### B017 · D06 Straight Margins candidate

Исходник `build_straight_margins` [L2034–2189](../reference/dev3/z_bend.py#L2034-L2189), создание группы [L2054](../reference/dev3/z_bend.py#L2054). Уровни: 2. Ноды/связи: 291/551.

**Входы:** `before_bent:GEO (Socket_0)`, `before_flat:GEO (Socket_1)`, `before_valid:BOOL (Socket_2)`, `before_length:DIST (Socket_3)`, `m0:DIST (Socket_4)`, `m1:DIST (Socket_5)`, `snap:BOOL (Socket_6)`, `rule:INT (Socket_7)`.

**Выходы:** `bent:GEO (Socket_8)`, `flat:GEO (Socket_9)`, `length:DIST (Socket_10)`, `valid:BOOL (Socket_11)`, `supported:BOOL (Socket_12)`, `m0_out:DIST (Socket_13)`, `m1_out:DIST (Socket_14)`, `snap_found:BOOL (Socket_15)`, `violations:INT (Socket_16)`, `sym_grid:BOOL (Socket_17)`.

**Нативные операции (фактические типы/число):** BooleanMath ×57, Compare ×61, AttributeDomainSize ×1, AttributeStatistic ×9, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, MeshLine ×1, SampleIndex ×20, SetPosition ×2, StoreNamedAttribute ×3, Switch ×44, CombineXYZ ×1, Math ×64, VectorMath ×15.

**Вызовы:** B017.K01 → [B018](#b018) [L2079](../reference/dev3/z_bend.py#L2079).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Point index · L2056–2067 · 39"]
 R2["Physical extent  · L2068–2088 · 36"]
 R3["Actual shape changed · L2089–2097 · 22"]
 R4["P,T0,ok0=boundary( Start ,j0,U);Q,T1,ok1=boundary( End ,j1,V) · L2116–2116 · 52"]
 R5["Shared bend boundary · L2117–2143 · 36"]
 R6["No start conversion · L2144–2153 · 36"]
 R7["After tag sum  · L2156–2173 · 38"]
 R8["Positive actual After gaps · L2174–2184 · 24"]
 R1 -->|16| R2
 R1 -->|9| R3
 R1 -->|8| R4
 R1 -->|12| R5
 R1 -->|7| R6
 R1 -->|8| R7
 R1 -->|1| R8
 R2 -->|8| R3
 R2 -->|10| R4
 R2 -->|11| R5
 R2 -->|4| R6
 R2 -->|6| R7
 R2 -->|1| R8
 R2 -->|6| O
 R3 -->|6| R4
 R3 -->|3| R5
 R3 -->|2| R7
 R3 -->|3| R8
 R4 -->|6| R5
 R4 -->|2| R7
 R5 -->|21| R6
 R5 -->|7| R7
 R6 -->|3| R7
 R7 -->|13| R8
 R8 -->|3| R7
 R8 -->|3| O
 I -->|14| R1
 I -->|9| R2
 I -->|5| R3
 I -->|8| R4
 I -->|5| R5
 I -->|6| R6
 I -->|1| R7
 I -->|7| R8
 I -->|1| O
```

**Переход:** [C.Margins](DF3_UML.md#c-margins). Local request/limits, rank, geometry reconstruction and validity frames; not a new shape algorithm.

<a id="b018"></a>
### B018 · D06 Before Margins pair rank

Исходник `build_snap_straights` [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024), создание группы [L1925](../reference/dev3/z_bend.py#L1925). Уровни: 3. Ноды/связи: 149/263.

**Входы:** `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`.

**Выходы:** `found:BOOL (Socket_11)`, `u:FLOAT (Socket_12)`, `v:FLOAT (Socket_13)`, `m0_out:FLOAT (Socket_14)`, `m1_out:FLOAT (Socket_15)`, `violations:INT (Socket_16)`, `symmetric_grid:BOOL (Socket_17)`.

**Нативные операции (фактические типы/число):** BooleanMath ×31, Compare ×42, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×9, CombineXYZ ×1, Math ×27, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** Scan original start stations input ↔ Scan original start stations output ([L1950](../reference/dev3/z_bend.py#L1950)).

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

**Переход:** [F.RankMargins](DF3_UML.md#f-rankmargins). Before-margins station rank with original flags and pair search Repeat.

<a id="b019"></a>
### B019 · Map length

Исходник `build_mapping_choice` [L7325–7361](../reference/dev3/z_bend.py#L7325-L7361), создание группы [L7333](../reference/dev3/z_bend.py#L7333). Уровни: 2. Ноды/связи: 22/85.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:DIST (Socket_4)`, `b:DIST (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `snap:BOOL (Socket_12)`, `rule:INT (Socket_13)`, `manual:BOOL (Socket_14)`, `width:PERCENT (Socket_15)`, `bias:FLOAT (Socket_16)`.

**Выходы:** `map:BUNDLE (Socket_17)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×3, Switch ×3, NodeCombineBundle ×4.

**Вызовы:** B019.K01 → [B020](#b020) [L7342](../reference/dev3/z_bend.py#L7342); B019.K02 → [B022](#b022) [L7345](../reference/dev3/z_bend.py#L7345); B019.K03 → [B027](#b027) [L7348](../reference/dev3/z_bend.py#L7348); B019.K04 → [B029](#b029) [L7349](../reference/dev3/z_bend.py#L7349).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Automatic · L7342–7352 · 8"]
 R2["End frozen · L7353–7358 · 8"]
 R1 -->|14| R2
 R2 -->|1| R1
 R2 -->|1| O
 I -->|51| R1
 I -->|2| R2
```

**Переход:** [C.Mapping](DF3_UML.md#c-mapping). Four original automatic/manual/Fit/Exterior routes; same selector and map Bundle; no eager alternative evaluation.

<a id="b020"></a>
### B020 · D06 Automatic mapping candidate

Исходник `build_auto_mapping` [L2190–2309](../reference/dev3/z_bend.py#L2190-L2309), создание группы [L2200](../reference/dev3/z_bend.py#L2200). Уровни: 3, 4. Ноды/связи: 240/408.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `manual:BOOL (Socket_12)`, `snap:BOOL (Socket_13)`, `m0:DIST (Socket_14)`, `m1:DIST (Socket_15)`.

**Выходы:** `knots:GEO (Socket_16)`, `stations:GEO (Socket_17)`, `valid:BOOL (Socket_18)`, `supported:BOOL (Socket_19)`, `q:FLOAT (Socket_20)`, `r:FLOAT (Socket_21)`, `f0_out:DIST (Socket_22)`, `f1_out:DIST (Socket_23)`, `anchor:FLOAT (Socket_24)`, `target_length:FLOAT (Socket_25)`, `clamped:BOOL (Socket_26)`, `center:BOOL (Socket_27)`, `request_valid:BOOL (Socket_28)`.

**Нативные операции (фактические типы/число):** BooleanMath ×67, Compare ×69, AttributeDomainSize ×4, AttributeStatistic ×4, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SeparateGeometry ×4, SetPosition ×2, StoreNamedAttribute ×4, Switch ×23, CombineXYZ ×2, Math ×48.

**Вызовы:** B020.K01 → [B021](#b021) [L2258](../reference/dev3/z_bend.py#L2258); B020.K02 → [B021](#b021) [L2300](../reference/dev3/z_bend.py#L2300).

**Repeat:** нет.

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

**Переход:** [F.AutoMap](DF3_UML.md#f-automap). All original auto requests remain separate instances with their actual parameters; map span, protected intervals and witnesses.

<a id="b021"></a>
### B021 · D06 Piecewise affine field

Исходник `build_affine_map_field` [L1840–1884](../reference/dev3/z_bend.py#L1840-L1884), создание группы [L1847](../reference/dev3/z_bend.py#L1847). Уровни: 4, 5. Ноды/связи: 37/75.

**Входы:** `x:FLOAT (Socket_0)`, `a:FLOAT (Socket_1)`, `b:FLOAT (Socket_2)`, `q:FLOAT (Socket_3)`, `r:FLOAT (Socket_4)`, `f0:FLOAT (Socket_5)`, `f1:FLOAT (Socket_6)`, `cx:FLOAT (Socket_7)`, `cy:FLOAT (Socket_8)`, `center:BOOL (Socket_9)`.

**Выходы:** `value:FLOAT (Socket_10)`.

**Нативные операции (фактические типы/число):** Compare ×7, Switch ×8, Math ×19.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.AffineMap](DF3_UML.md#t-affinemap). Piecewise affine field; preserve branch and zero-span guards.

<a id="b022"></a>
### B022 · D06 Unsnapped preserved Manual placement

Исходник `build_manual_unsnapped` [L2531–2668](../reference/dev3/z_bend.py#L2531-L2668), создание группы [L2557](../reference/dev3/z_bend.py#L2557). Уровни: 3. Ноды/связи: 258/526.

**Входы:** `guide:GEO (Socket_0)`, `auto_valid:BOOL (Socket_1)`, `a:FLOAT (Socket_2)`, `b:FLOAT (Socket_3)`, `q:FLOAT (Socket_4)`, `r:FLOAT (Socket_5)`, `target_length:FLOAT (Socket_6)`, `f0:FLOAT (Socket_7)`, `f1:FLOAT (Socket_8)`, `fit:BOOL (Socket_9)`, `anchor:FLOAT (Socket_10)`, `width:FLOAT (Socket_11)`, `bias:FLOAT (Socket_12)`.

**Выходы:** `knots:GEO (Socket_13)`, `stations:GEO (Socket_14)`, `valid:BOOL (Socket_15)`, `supported:BOOL (Socket_16)`, `width_ok:BOOL (Socket_17)`, `q_out:FLOAT (Socket_18)`, `r_out:FLOAT (Socket_19)`.

**Нативные операции (фактические типы/число):** BooleanMath ×62, Compare ×56, AttributeStatistic ×2, InputNamedAttribute ×2, Switch ×30, Math ×83.

**Вызовы:** B022.K01 → [B023](#b023) [L2560](../reference/dev3/z_bend.py#L2560); B022.K02 → [B025](#b025) [L2606](../reference/dev3/z_bend.py#L2606); B022.K03 → [B026](#b026) [L2627](../reference/dev3/z_bend.py#L2627); B022.K04 → [B026](#b026) [L2628](../reference/dev3/z_bend.py#L2628); B022.K05 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K06 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K07 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K08 → [B026](#b026) [L2627](../reference/dev3/z_bend.py#L2627); B022.K09 → [B026](#b026) [L2628](../reference/dev3/z_bend.py#L2628); B022.K10 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K11 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K12 → [B025](#b025) [L2637](../reference/dev3/z_bend.py#L2637); B022.K13 → [B023](#b023) [L2660](../reference/dev3/z_bend.py#L2660).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Exact fixed placement allocation · L2560–2582 · 33"]
 R2["Invert signed Bias · L2583–2591 · 30"]
 R3["Not Fit · L2592–2599 · 32"]
 R4["eq( Represented source Start Freeze ,sub( Source start Freeze span ,x0,a),f0), · L2600–2625 · 32"]
 R5["clip_b=sub(name+  clipped protection linear coefficient ,add(name+  clipped linear sum , · L2626–2634 · 33"]
 R6["q=sub(label+  occupied start ,sub(label+  calculated free start ,H,u),f0) · L2636–2642 · 33"]
 R7["full=g.compare(label+  entire Start Freeze inside bend , GREATER_EQUAL ,q,A) · L2643–2652 · 37"]
 R8["No exact preserved q_auto · L2653–2664 · 18"]
 R1 -->|12| R2
 R1 -->|8| R3
 R1 -->|14| R4
 R1 -->|7| R5
 R1 -->|21| R6
 R1 -->|3| R7
 R1 -->|6| R8
 R2 -->|3| R3
 R2 -->|5| R4
 R2 -->|8| R5
 R2 -->|1| R7
 R3 -->|1| R4
 R3 -->|6| R6
 R4 -->|2| R3
 R4 -->|16| R5
 R4 -->|4| R7
 R4 -->|2| R8
 R5 -->|6| R6
 R5 -->|7| R7
 R6 -->|20| R7
 R6 -->|6| R8
 R7 -->|9| R8
 R8 -->|7| O
 I -->|23| R1
 I -->|7| R2
 I -->|7| R3
 I -->|14| R4
 I -->|6| R5
 I -->|30| R6
 I -->|1| R7
 I -->|12| R8
```

**Переход:** [C.Mapping](DF3_UML.md#c-mapping). Unsnapped manual search and analytic allocation cases; sibling calls to FixedAllocation, CheckedInterval and PositiveRoot; preserve all 13 calls.

<a id="b023"></a>
### B023 · D06 Fixed placement Manual allocation

Исходник `build_manual_fixed` [L2348–2459](../reference/dev3/z_bend.py#L2348-L2459), создание группы [L2359](../reference/dev3/z_bend.py#L2359). Уровни: 4. Ноды/связи: 180/321.

**Входы:** `guide:GEO (Socket_0)`, `auto_valid:BOOL (Socket_1)`, `a:FLOAT (Socket_2)`, `b:FLOAT (Socket_3)`, `q:FLOAT (Socket_4)`, `r:FLOAT (Socket_5)`, `f0:FLOAT (Socket_6)`, `f1:FLOAT (Socket_7)`, `fit:BOOL (Socket_8)`, `anchor:FLOAT (Socket_9)`, `width:FLOAT (Socket_10)`, `bias:FLOAT (Socket_11)`.

**Выходы:** `knots:GEO (Socket_12)`, `stations:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `supported:BOOL (Socket_15)`, `width_ok:BOOL (Socket_16)`.

**Нативные операции (фактические типы/число):** BooleanMath ×34, Compare ×40, AttributeStatistic ×2, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SetPosition ×2, StoreNamedAttribute ×4, Switch ×37, CombineXYZ ×2, Math ×45.

**Вызовы:** B023.K01 → [B024](#b024) [L2442](../reference/dev3/z_bend.py#L2442); B023.K02 → [B024](#b024) [L2450](../reference/dev3/z_bend.py#L2450).

**Repeat:** нет.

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

**Переход:** [F.FixedAllocation](DF3_UML.md#f-fixedallocation). One shared fixed allocation function, same knots and mapping witnesses.

<a id="b024"></a>
### B024 · D06 Paired knot field

Исходник `build_paired_map_field` [L2310–2347](../reference/dev3/z_bend.py#L2310-L2347), создание группы [L2312](../reference/dev3/z_bend.py#L2312). Уровни: 3, 4, 5. Ноды/связи: 48/92.

**Входы:** `knots:GEO (Socket_0)`, `x:FLOAT (Socket_1)`, `inverse:BOOL (Socket_2)`.

**Выходы:** `value:FLOAT (Socket_3)`.

**Нативные операции (фактические типы/число):** Compare ×5, AttributeDomainSize ×1, InputNamedAttribute ×2, SampleIndex ×10, SampleNearest ×1, SetPosition ×1, Switch ×7, CombineXYZ ×2, Math ×16.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.PairedMap](DF3_UML.md#t-pairedmap). Shared forward/inverse paired knot sampler. Preserve sampling domain and signed endpoint rules.

<a id="b025"></a>
### B025 · Check interval

Исходник `build_checked_interval` [L2460–2485](../reference/dev3/z_bend.py#L2460-L2485), создание группы [L2464](../reference/dev3/z_bend.py#L2464). Уровни: 4. Ноды/связи: 27/50.

**Входы:** `q:FLOAT (Socket_0)`, `span:FLOAT (Socket_1)`, `free:FLOAT (Socket_2)`, `f0:FLOAT (Socket_3)`, `f1:FLOAT (Socket_4)`, `anchor:FLOAT (Socket_5)`, `domain:BOOL (Socket_6)`.

**Выходы:** `end:FLOAT (Socket_7)`, `lo:FLOAT (Socket_8)`, `hi:FLOAT (Socket_9)`, `valid:BOOL (Socket_10)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×8, Math ×9.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.CheckedInterval](DF3_UML.md#t-checkedinterval). Validate candidate interval and anchors with exact comparison order.

<a id="b026"></a>
### B026 · Positive root

Исходник `build_positive_root` [L2486–2530](../reference/dev3/z_bend.py#L2486-L2530), создание группы [L2488](../reference/dev3/z_bend.py#L2488). Уровни: 4. Ноды/связи: 59/85.

**Входы:** `a:FLOAT (Socket_0)`, `b:FLOAT (Socket_1)`, `c:FLOAT (Socket_2)`.

**Выходы:** `value:FLOAT (Socket_3)`, `valid:BOOL (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×10, Compare ×18, Switch ×7, Math ×19.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.PositiveRoot](DF3_UML.md#t-positiveroot). Solve positive-root candidate and finite checks, unchanged arithmetic.

<a id="b027"></a>
### B027 · D06 Fit Guide joint Snap Freeze Manual candidate

Исходник `build_fit_snap_manual` [L2669–2740](../reference/dev3/z_bend.py#L2669-L2740), создание группы [L2685](../reference/dev3/z_bend.py#L2685). Уровни: 3. Ноды/связи: 61/132.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `f0:DIST (Socket_7)`, `f1:DIST (Socket_8)`, `snap:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `manual:BOOL (Socket_11)`, `width:FLOAT (Socket_12)`, `bias:FLOAT (Socket_13)`.

**Выходы:** `knots:GEO (Socket_14)`, `stations:GEO (Socket_15)`, `valid:BOOL (Socket_16)`, `supported:BOOL (Socket_17)`, `found:BOOL (Socket_18)`, `f0_out:FLOAT (Socket_19)`, `f1_out:FLOAT (Socket_20)`, `u:FLOAT (Socket_21)`, `v:FLOAT (Socket_22)`, `violations:INT (Socket_23)`, `sym_grid:BOOL (Socket_24)`, `represented:BOOL (Socket_25)`, `width_ok:BOOL (Socket_26)`.

**Нативные операции (фактические типы/число):** BooleanMath ×16, Compare ×16, AttributeDomainSize ×1, AttributeStatistic ×2, InputNamedAttribute ×2, Switch ×2, Math ×16.

**Вызовы:** B027.K01 → [B020](#b020) [L2704](../reference/dev3/z_bend.py#L2704); B027.K02 → [B028](#b028) [L2714](../reference/dev3/z_bend.py#L2714); B027.K03 → [B023](#b023) [L2731](../reference/dev3/z_bend.py#L2731).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Any active raw request · L2696–2701 · 10"]
 R2["Preliminary unsnapped Fit clamp · L2704–2709 · 8"]
 R3["Actual after station count · L2710–2713 · 8"]
 R4["Rank entire After-Margins candidate table · L2714–2722 · 12"]
 R5["Physically compatible free intervals · L2723–2724 · 10"]
 R6["Allocate chosen Fit Freeze pair · L2725–2731 · 8"]
 R7["Effective Manual Width · L2732–2733 · 2"]
 R1 -->|2| R4
 R1 -->|1| R6
 R1 -->|1| O
 R2 -->|2| R3
 R2 -->|3| R4
 R2 -->|1| R6
 R3 -->|4| R4
 R4 -->|7| R5
 R4 -->|7| R6
 R4 -->|7| O
 R5 -->|1| R6
 R5 -->|1| O
 R6 -->|2| R5
 R6 -->|4| O
 R7 -->|2| R6
 I -->|6| R1
 I -->|10| R2
 I -->|4| R3
 I -->|9| R4
 I -->|6| R6
 I -->|4| R7
```

**Переход:** [C.Mapping](DF3_UML.md#c-mapping). Fit joint Snap branch: actual AutoMap request, RankFit and FixedAllocation; keep represented and width flags.

<a id="b028"></a>
### B028 · D06 Fit Freeze pair rank

Исходник `build_snap_straights` [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024), создание группы [L1925](../reference/dev3/z_bend.py#L1925). Уровни: 4. Ноды/связи: 154/274.

**Входы:** `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `source_span:FLOAT (Socket_11)`, `shoulder0:FLOAT (Socket_12)`, `shoulder1:FLOAT (Socket_13)`.

**Выходы:** `found:BOOL (Socket_14)`, `u:FLOAT (Socket_15)`, `v:FLOAT (Socket_16)`, `m0_out:FLOAT (Socket_17)`, `m1_out:FLOAT (Socket_18)`, `violations:INT (Socket_19)`, `symmetric_grid:BOOL (Socket_20)`.

**Нативные операции (фактические типы/число):** BooleanMath ×33, Compare ×45, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×9, CombineXYZ ×1, Math ×27, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** Scan original start stations input ↔ Scan original start stations output ([L1950](../reference/dev3/z_bend.py#L1950)).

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

**Переход:** [F.RankFit](DF3_UML.md#f-rankfit). Fit-specific native rank Repeat; common Python builder variant, no merging with exterior until proven.

<a id="b029"></a>
### B029 · D06 Fixed placement joint Snap extended

Исходник `build_exterior_snap_manual` [L2741–2866](../reference/dev3/z_bend.py#L2741-L2866), создание группы [L2766](../reference/dev3/z_bend.py#L2766). Уровни: 3. Ноды/связи: 134/275.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `length:DIST (Socket_2)`, `selected:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `mode:INT (Socket_6)`, `custom:DIST (Socket_7)`, `alignment:INT (Socket_8)`, `offset:DIST (Socket_9)`, `f0:DIST (Socket_10)`, `f1:DIST (Socket_11)`, `snap:BOOL (Socket_12)`, `rule:INT (Socket_13)`, `manual:BOOL (Socket_14)`, `width:FLOAT (Socket_15)`, `bias:FLOAT (Socket_16)`.

**Выходы:** `knots:GEO (Socket_17)`, `stations:GEO (Socket_18)`, `valid:BOOL (Socket_19)`, `supported:BOOL (Socket_20)`, `found:BOOL (Socket_21)`, `q:FLOAT (Socket_22)`, `r:FLOAT (Socket_23)`, `anchor:FLOAT (Socket_24)`, `f0_out:FLOAT (Socket_25)`, `f1_out:FLOAT (Socket_26)`, `u:FLOAT (Socket_27)`, `v:FLOAT (Socket_28)`, `violations:INT (Socket_29)`, `sym_grid:BOOL (Socket_30)`, `represented:BOOL (Socket_31)`, `width_ok:BOOL (Socket_32)`, `unsnapped:BOOL (Socket_33)`, `neutral_interior:BOOL (Socket_34)`, `witness:BOOL (Socket_35)`.

**Нативные операции (фактические типы/число):** BooleanMath ×52, Compare ×32, AttributeDomainSize ×1, AttributeStatistic ×3, InputNamedAttribute ×4, Switch ×11, Math ×24.

**Вызовы:** B029.K01 → [B020](#b020) [L2788](../reference/dev3/z_bend.py#L2788); B029.K02 → [B030](#b030) [L2798](../reference/dev3/z_bend.py#L2798); B029.K03 → [B023](#b023) [L2843](../reference/dev3/z_bend.py#L2843).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original Length · L2773–2784 · 18"]
 R2["Preliminary unsnapped automatic placement · L2785–2794 · 20"]
 R3["Actual After station count · L2795–2813 · 18"]
 R4["After guide end · L2814–2822 · 17"]
 R5["full=and_all(g, Full equal Freeze spans ,eq( Equal source target lengths ,span,T),eq( Fr · L2823–2826 · 18"]
 R6["Not neutral interior · L2827–2840 · 17"]
 R7["Selected exterior Manual allocation · L2841–2854 · 18"]
 R8["No snapped direction count on fallback · L2855–2859 · 4"]
 R1 -->|7| R2
 R1 -->|3| R3
 R1 -->|1| R6
 R1 -->|1| R7
 R1 -->|1| O
 R2 -->|12| R3
 R2 -->|9| R4
 R2 -->|2| R5
 R2 -->|5| R6
 R2 -->|7| R7
 R2 -->|3| O
 R3 -->|6| R4
 R3 -->|3| R5
 R3 -->|2| R6
 R3 -->|2| R8
 R3 -->|2| O
 R4 -->|1| R3
 R4 -->|8| R5
 R4 -->|9| R6
 R4 -->|2| R7
 R4 -->|1| R8
 R4 -->|5| O
 R5 -->|1| R6
 R6 -->|2| R5
 R6 -->|3| R7
 R6 -->|2| O
 R7 -->|5| R8
 R7 -->|2| O
 R8 -->|4| O
 I -->|11| R1
 I -->|15| R2
 I -->|8| R3
 I -->|3| R4
 I -->|3| R6
 I -->|7| R7
```

**Переход:** [C.Mapping](DF3_UML.md#c-mapping). Exterior joint Snap branch, distinct automatic input and rank, fixed allocation and witness.

<a id="b030"></a>
### B030 · D06 Fixed exterior Freeze pair rank

Исходник `build_snap_straights` [L1911–2024](../reference/dev3/z_bend.py#L1911-L2024), создание группы [L1925](../reference/dev3/z_bend.py#L1925). Уровни: 4. Ноды/связи: 155/277.

**Входы:** `guide:GEO (Socket_0)`, `A:FLOAT (Socket_1)`, `B:FLOAT (Socket_2)`, `length:FLOAT (Socket_3)`, `ai:INT (Socket_4)`, `bi:INT (Socket_5)`, `m0:FLOAT (Socket_6)`, `m1:FLOAT (Socket_7)`, `active0:BOOL (Socket_8)`, `active1:BOOL (Socket_9)`, `rule:INT (Socket_10)`, `source_span:FLOAT (Socket_11)`, `shoulder0:FLOAT (Socket_12)`, `shoulder1:FLOAT (Socket_13)`, `target_span:FLOAT (Socket_14)`.

**Выходы:** `found:BOOL (Socket_15)`, `u:FLOAT (Socket_16)`, `v:FLOAT (Socket_17)`, `m0_out:FLOAT (Socket_18)`, `m1_out:FLOAT (Socket_19)`, `violations:INT (Socket_20)`, `symmetric_grid:BOOL (Socket_21)`.

**Нативные операции (фактические типы/число):** BooleanMath ×33, Compare ×45, AttributeDomainSize ×1, AttributeStatistic ×8, DeleteGeometry ×10, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×4, SetPosition ×1, Switch ×11, CombineXYZ ×1, Math ×26, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** Scan original start stations input ↔ Scan original start stations output ([L1950](../reference/dev3/z_bend.py#L1950)).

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

**Переход:** [F.RankExterior](DF3_UML.md#f-rankexterior). Exterior-specific rank Repeat and target span.

<a id="b031"></a>
### B031 · Thickness compensation sections

Исходник `build_thickness_zones` [L4089–4226](../reference/dev3/z_bend.py#L4089-L4226), создание группы [L4098](../reference/dev3/z_bend.py#L4098). Уровни: 2. Ноды/связи: 666/1232.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `map:BUNDLE (Socket_2)`, `main:FLOAT (Socket_3)`, `start:FLOAT (Socket_4)`, `end:FLOAT (Socket_5)`, `z0:DIST (Socket_6)`, `z1:DIST (Socket_7)`, `t0:DIST (Socket_8)`, `t1:DIST (Socket_9)`, `snap:BOOL (Socket_10)`, `rule:INT (Socket_11)`.

**Выходы:** `mapped_out:BUNDLE (Socket_12)`, `table:GEO (Socket_13)`, `valid:BOOL (Socket_14)`, `limited:BOOL (Socket_15)`, `zero:BOOL (Socket_16)`, `snap_failed:BOOL (Socket_17)`, `rejected:BOOL (Socket_18)`.

**Нативные операции (фактические типы/число):** BooleanMath ×120, Compare ×103, AttributeDomainSize ×8, AttributeStatistic ×2, InputNamedAttribute ×22, JoinGeometry ×1, MeshLine ×4, SampleIndex ×78, SampleNearest ×19, SetPosition ×5, SortElements ×1, StoreNamedAttribute ×16, Switch ×65, NodeCombineBundle ×1, NodeSeparateBundle ×1, CombineXYZ ×26, Math ×129, SeparateXYZ ×2, VectorMath ×52.

**Вызовы:** B031.K01 → [B032](#b032) [L4102](../reference/dev3/z_bend.py#L4102); B031.K02 → [B033](#b033) [L4103](../reference/dev3/z_bend.py#L4103); B031.K03 → [B024](#b024) [L4116](../reference/dev3/z_bend.py#L4116); B031.K04 → [B024](#b024) [L4116](../reference/dev3/z_bend.py#L4116); B031.K05 → [B024](#b024) [L4116](../reference/dev3/z_bend.py#L4116); B031.K06 → [B024](#b024) [L4116](../reference/dev3/z_bend.py#L4116); B031.K07 → [B032](#b032) [L4156](../reference/dev3/z_bend.py#L4156); B031.K08 → [B032](#b032) [L4157](../reference/dev3/z_bend.py#L4157).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original mapping · L4101–4131 · 95"]
 R2["same=and_all(g,key+  same  +label,eq(key+  same  +label+  X ,X,sx),eq(key+  same  +label · L4132–4138 · 86"]
 R3["delta=g.math(key+  distance  +oldkey, ABSOLUTE ,g.math(key+  X difference  +oldkey, SUBT · L4139–4149 · 86"]
 R4["Add mandatory role on coincident original row · L4150–4159 · 96"]
 R5["Original section count · L4160–4170 · 45"]
 R6["left=region( Start ,i  start  ,lim  l0  ,lim  l1  ,A,0,True) · L4204–4204 · 110"]
 R7["right=region( End ,i  end  ,lim  r1  ,lim  r0  ,B,last,False) · L4205–4205 · 110"]
 R8["Use Start regional sections · L4206–4220 · 35"]
 R1 -->|78| R2
 R1 -->|44| R3
 R1 -->|34| R4
 R1 -->|6| R5
 R1 -->|26| R6
 R1 -->|26| R7
 R1 -->|15| R8
 R1 -->|4| O
 R2 -->|9| R3
 R2 -->|8| R8
 R3 -->|4| R4
 R3 -->|6| R8
 R4 -->|9| R5
 R4 -->|13| R6
 R4 -->|13| R7
 R4 -->|7| R8
 R5 -->|5| R6
 R5 -->|6| R7
 R6 -->|1| R8
 R7 -->|1| R8
 R8 -->|3| O
 I -->|13| R1
 I -->|4| R4
 I -->|2| R5
 I -->|6| R6
 I -->|6| R7
```

**Переход:** [C.Thickness](DF3_UML.md#c-thickness), [F.ResolveBoundary](DF3_UML.md#f-resolveboundary), [F.EndRegion](DF3_UML.md#f-endregion), [T.BoundaryCompatible](DF3_UML.md#t-boundarycompatible), [T.SectionSample](DF3_UML.md#t-sectionsample), [T.ExactBlend](DF3_UML.md#t-exactblend). Main and limits, four boundary records, six ordered pair comparisons, original stations/knots, augmented table, offset/uniform samples, actual shoulder normals, exact endpoint blend and full Main fallback.

<a id="b032"></a>
### B032 · D09 Reference section table

Исходник `build_section_table` [L3804–3907](../reference/dev3/z_bend.py#L3804-L3907), создание группы [L3809](../reference/dev3/z_bend.py#L3809). Уровни: 3. Ноды/связи: 127/209.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `mode:FLOAT (Socket_2)`.

**Выходы:** `table:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×16, Compare ×24, AttributeDomainSize ×1, AttributeStatistic ×5, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×9, SetPosition ×1, StoreNamedAttribute ×3, Switch ×11, CombineXYZ ×5, Math ×21, SeparateXYZ ×4, VectorMath ×18.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.SectionTable](DF3_UML.md#f-sectiontable). One section table definition, three original requests (Main, Offset, Uniform) remain distinct.

<a id="b033"></a>
### B033 · Thickness zone limits

Исходник `build_thickness_zone_limits` [L3966–4049](../reference/dev3/z_bend.py#L3966-L4049), создание группы [L3976](../reference/dev3/z_bend.py#L3976). Уровни: 3. Ноды/связи: 143/264.

**Входы:** `knots:GEO (Socket_0)`, `stations:GEO (Socket_1)`, `main:FLOAT (Socket_2)`, `start:FLOAT (Socket_3)`, `end:FLOAT (Socket_4)`, `z0:DIST (Socket_5)`, `z1:DIST (Socket_6)`, `t0:DIST (Socket_7)`, `t1:DIST (Socket_8)`, `snap:BOOL (Socket_9)`, `rule:INT (Socket_10)`.

**Выходы:** `active0:BOOL (Socket_11)`, `active1:BOOL (Socket_12)`, `l0:FLOAT (Socket_13)`, `l1:FLOAT (Socket_14)`, `r0:FLOAT (Socket_15)`, `r1:FLOAT (Socket_16)`, `valid:BOOL (Socket_17)`, `limited:BOOL (Socket_18)`, `zero:BOOL (Socket_19)`, `snap_failed:BOOL (Socket_20)`.

**Нативные операции (фактические типы/число):** BooleanMath ×44, Compare ×40, AttributeDomainSize ×1, InputNamedAttribute ×1, SampleIndex ×2, Switch ×22, Math ×29.

**Вызовы:** B033.K01 → [B034](#b034) [L4021](../reference/dev3/z_bend.py#L4021).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Mapping knot count · L3988–4001 · 22"]
 R2["Single or two-sided capacity · L4002–4009 · 17"]
 R3["normalized= divide( Normalize  +k,v,largest) for k,v in zip(( z0 , z1 , h0 , h1 ),z+h)  · L4010–4012 · 18"]
 R4["Proportional limiting needed · L4013–4018 · 19"]
 R5["Resolved active half  · L4019–4030 · 18"]
 R6["finite.append(and_all(g,key+  finite nonnegative ,g.compare(key+  lower , GREATER_EQUAL  · L4033–4036 · 18"]
 R7["Start within occupied interval · L4037–4039 · 18"]
 R8["Transitions do not overlap · L4040–4045 · 10"]
 R1 -->|10| R2
 R1 -->|2| R4
 R1 -->|6| R5
 R1 -->|3| R7
 R1 -->|2| R8
 R2 -->|13| R3
 R2 -->|5| R4
 R2 -->|1| R5
 R2 -->|2| R8
 R3 -->|9| R4
 R4 -->|12| R5
 R4 -->|3| R8
 R4 -->|2| O
 R5 -->|2| R7
 R5 -->|6| R8
 R5 -->|5| O
 R6 -->|7| R7
 R7 -->|3| R6
 R7 -->|1| O
 R8 -->|3| R7
 R8 -->|2| O
 I -->|13| R1
 I -->|8| R2
 I -->|3| R5
 I -->|11| R6
 I -->|3| R7
```

**Переход:** [C.Thickness](DF3_UML.md#c-thickness). Zone limit normalization and validation near boundary construction; call F.SnapCenters directly.

<a id="b034"></a>
### B034 · Thickness snap centers

Исходник `build_thickness_zone_snap` [L3908–3965](../reference/dev3/z_bend.py#L3908-L3965), создание группы [L3915](../reference/dev3/z_bend.py#L3915). Уровни: 4. Ноды/связи: 90/152.

**Входы:** `stations:GEO (Socket_0)`, `q:FLOAT (Socket_1)`, `r:FLOAT (Socket_2)`, `z0:FLOAT (Socket_3)`, `z1:FLOAT (Socket_4)`, `h0:FLOAT (Socket_5)`, `h1:FLOAT (Socket_6)`, `active0:BOOL (Socket_7)`, `active1:BOOL (Socket_8)`, `cap:FLOAT (Socket_9)`, `rule:INT (Socket_10)`.

**Выходы:** `found:BOOL (Socket_11)`, `z0_out:FLOAT (Socket_12)`, `z1_out:FLOAT (Socket_13)`.

**Нативные операции (фактические типы/число):** BooleanMath ×21, Compare ×23, AttributeDomainSize ×2, AttributeStatistic ×5, DeleteGeometry ×8, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×2, JoinGeometry ×1, MeshLine ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SetPosition ×1, Switch ×3, CombineXYZ ×1, Math ×11, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** Scan start centers input ↔ Scan start centers output ([L3927](../reference/dev3/z_bend.py#L3927)).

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

**Переход:** [F.SnapCenters](DF3_UML.md#f-snapcenters). Native start-center scan and ordered compatible winner; preserve previous/nearest/next behavior.

<a id="b035"></a>
### B035 · D06 D10 Support candidate

Исходник `build_paired_deform_pipeline` [L4853–4980](../reference/dev3/z_bend.py#L4853-L4980), создание группы [L4892](../reference/dev3/z_bend.py#L4892). Уровни: 2. Ноды/связи: 9/46.

**Входы:** `geo:GEO (Socket_0)`, `guide:GEO (Socket_1)`, `guide_valid:BOOL (Socket_2)`, `angle:ANGLE (Socket_3)`, `depth:DIST (Socket_4)`, `optimize:BOOL (Socket_5)`, `start:BOOL (Socket_6)`, `end:BOOL (Socket_7)`, `g0:FLOAT (Socket_8)`, `g1:FLOAT (Socket_9)`, `placement:INT (Socket_10)`, `map:BUNDLE (Socket_11)`, `collect:BOOL (Socket_12)`, `cleanup:BOOL (Socket_13)`, `section_table:GEO (Socket_14)`, `sections_valid:BOOL (Socket_15)`.

**Выходы:** `mesh:GEO (Socket_16)`, `sliced:GEO (Socket_17)`, `flat:GEO (Socket_18)`, `checks:BUNDLE (Socket_19)`, `cutters:GEO (Socket_20)`, `preview_flat_valid:BOOL (Socket_21)`, `preview_slicing_valid:BOOL (Socket_22)`.

**Нативные операции (фактические типы/число):** BooleanMath ×1, Switch ×1, NodeCombineBundle ×1, NodeSeparateBundle ×1.

**Вызовы:** B035.K01 → [B036](#b036) [L4904](../reference/dev3/z_bend.py#L4904); B035.K02 → [B039](#b039) [L4922](../reference/dev3/z_bend.py#L4922); B035.K03 → [B043](#b043) [L4933](../reference/dev3/z_bend.py#L4933).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Mapping · L4894–4944 · 7"]
 R1 -->|7| O
 I -->|17| R1
```

**Переход:** [ROOT](DF3_UML.md#root), [C.Supports](DF3_UML.md#c-supports), [C.CutPlan](DF3_UML.md#c-cutplan), [C.Islands](DF3_UML.md#c-islands). Remove transport wrapper; explicit producers plus root transaction recovery and CutChecks Bundle. Distinguish flat/slice/bend/planar valid flags.

<a id="b036"></a>
### B036 · Support guides

Исходник `build_support_guides` [L4837–4852](../reference/dev3/z_bend.py#L4837-L4852), создание группы [L4843](../reference/dev3/z_bend.py#L4843). Уровни: 3. Ноды/связи: 10/26.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `knots:GEO (Socket_2)`, `mapping_valid:BOOL (Socket_3)`, `start:BOOL (Socket_4)`, `end:BOOL (Socket_5)`, `g0:DIST (Socket_6)`, `g1:DIST (Socket_7)`, `placement:INT (Socket_8)`.

**Выходы:** `rows:GEO (Socket_9)`, `planes:GEO (Socket_10)`, `valid:BOOL (Socket_11)`, `stations_valid:BOOL (Socket_12)`, `planes_valid:BOOL (Socket_13)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×2, Switch ×2.

**Вызовы:** B036.K01 → [B037](#b037) [L4844](../reference/dev3/z_bend.py#L4844); B036.K02 → [B038](#b038) [L4846](../reference/dev3/z_bend.py#L4846).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Support stations · L4844–4846 · 8"]
 R1 -->|5| O
 I -->|11| R1
```

**Переход:** [C.Supports](DF3_UML.md#c-supports). Resolve reference station records, split Follow/Planar mode, planes validity.

<a id="b037"></a>
### B037 · D10 Support reference stations

Исходник `build_support_stations` [L4397–4460](../reference/dev3/z_bend.py#L4397-L4460), создание группы [L4403](../reference/dev3/z_bend.py#L4403). Уровни: 4. Ноды/связи: 77/121.

**Входы:** `guide:GEO (Socket_0)`, `guide_valid:BOOL (Socket_1)`, `knots:GEO (Socket_2)`, `mapping_valid:BOOL (Socket_3)`, `start:BOOL (Socket_4)`, `end:BOOL (Socket_5)`, `g0:FLOAT (Socket_6)`, `g1:FLOAT (Socket_7)`.

**Выходы:** `rows:GEO (Socket_8)`, `valid:BOOL (Socket_9)`, `g0_out:FLOAT (Socket_10)`, `g1_out:FLOAT (Socket_11)`, `clamp0:BOOL (Socket_12)`, `clamp1:BOOL (Socket_13)`.

**Нативные операции (фактические типы/число):** BooleanMath ×17, Compare ×16, AttributeStatistic ×4, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×4, MeshLine ×1, SetPosition ×1, StoreNamedAttribute ×3, Switch ×8, CombineXYZ ×1, Math ×16.

**Вызовы:** B037.K01 → [B024](#b024) [L4443](../reference/dev3/z_bend.py#L4443).

**Repeat:** нет.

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

**Переход:** [F.SupportStations](DF3_UML.md#f-supportstations). Reference support stations with inverse PairedMap, exact gaps and clamp flags.

<a id="b038"></a>
### B038 · D10 Planar support plane records

Исходник `build_planar_support_rows` [L4461–4509](../reference/dev3/z_bend.py#L4461-L4509), создание группы [L4466](../reference/dev3/z_bend.py#L4466). Уровни: 4. Ноды/связи: 65/105.

**Входы:** `guide:GEO (Socket_0)`, `rows:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`.

**Выходы:** `planes:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×5, Compare ×11, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×2, Switch ×9, Math ×10, VectorMath ×5.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.PlanarRows](DF3_UML.md#f-planarrows). Actual guide-space support plane records; valid inputs preserved.

<a id="b039"></a>
### B039 · D07 Full-domain finalized Flat Guide candidate

Исходник `build_finalized_flat_candidate` [L4660–4704](../reference/dev3/z_bend.py#L4660-L4704), создание группы [L4670](../reference/dev3/z_bend.py#L4670). Уровни: 3. Ноды/связи: 38/64.

**Входы:** `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `optimize:BOOL (Socket_4)`, `support_rows:GEO (Socket_5)`, `support_valid:BOOL (Socket_6)`.

**Выходы:** `rows:GEO (Socket_7)`, `wire:GEO (Socket_8)`, `valid:BOOL (Socket_9)`.

**Нативные операции (фактические типы/число):** BooleanMath ×3, Compare ×4, AttributeDomainSize ×1, AttributeStatistic ×1, InputIndex ×1, InputNamedAttribute ×6, InputPosition ×1, MeshLine ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×5, Switch ×3, Math ×1.

**Вызовы:** B039.K01 → [B040](#b040) [L4672](../reference/dev3/z_bend.py#L4672).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual D07 full-domain canonical union · L4672–4683 · 9"]
 R2["Order failure indicator · L4684–4690 · 8"]
 R3["Exact canonical source coordinates · L4691–4697 · 12"]
 R4["wire=store_point(g, Guide row metadata  +attr,wire,attr,kind,value) · L4698–4700 · 7"]
 R1 -->|5| R2
 R1 -->|12| R3
 R1 -->|1| R4
 R2 -->|2| R3
 R2 -->|2| R4
 R2 -->|1| O
 R3 -->|6| R4
 R4 -->|2| O
 I -->|7| R1
```

**Переход:** [C.CutPlan](DF3_UML.md#c-cutplan). Finalize complete domain rows and wire once, before island filtering; consume BasePlan and FollowUnion as siblings.

<a id="b040"></a>
### B040 · D07 Ordered Follow Profile plan

Исходник `build_follow_cut_plan` [L4646–4659](../reference/dev3/z_bend.py#L4646-L4659), создание группы [L4650](../reference/dev3/z_bend.py#L4650). Уровни: 4. Ноды/связи: 4/15.

**Входы:** `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`, `optimize:BOOL (Socket_6)`, `support_rows:GEO (Socket_7)`, `support_valid:BOOL (Socket_8)`.

**Выходы:** `plan:GEO (Socket_9)`, `valid:BOOL (Socket_10)`.

**Нативные операции (фактические типы/число):** Group calls only.

**Вызовы:** B040.K01 → [B041](#b041) [L4653](../reference/dev3/z_bend.py#L4653); B040.K02 → [B042](#b042) [L4654](../reference/dev3/z_bend.py#L4654).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Base mandatory and basic cut plan · L4653–4654 · 2"]
 R1 -->|2| O
 I -->|11| R1
```

**Переход:** [C.CutPlan](DF3_UML.md#c-cutplan). Remove two-call wrapper; preserve base plan then Follow union and flags.

<a id="b041"></a>
### B041 · D07 Ordered source cut plan

Исходник `build_cut_plan` [L4294–4396](../reference/dev3/z_bend.py#L4294-L4396), создание группы [L4301](../reference/dev3/z_bend.py#L4301). Уровни: 5. Ноды/связи: 126/212.

**Входы:** `stations:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `sections:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`, `optimize:BOOL (Socket_6)`.

**Выходы:** `plan:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.

**Нативные операции (фактические типы/число):** BooleanMath ×30, Compare ×29, AttributeDomainSize ×4, AttributeStatistic ×2, DeleteGeometry ×3, InputIndex ×1, InputNamedAttribute ×6, JoinGeometry ×1, SampleIndex ×14, SetPosition ×1, SortElements ×1, StoreNamedAttribute ×4, Switch ×5, CombineXYZ ×1, Math ×9, SeparateXYZ ×2, VectorMath ×10.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.BasePlan](DF3_UML.md#f-baseplan). Mandatory source cuts, optimize only proven redundant basic subdivisions, preserve order and epsilon.

<a id="b042"></a>
### B042 · D07 Follow Profile cut union

Исходник `build_follow_cut_union` [L4588–4645](../reference/dev3/z_bend.py#L4588-L4645), создание группы [L4596](../reference/dev3/z_bend.py#L4596). Уровни: 5. Ноды/связи: 45/62.

**Входы:** `base_plan:GEO (Socket_0)`, `base_valid:BOOL (Socket_1)`, `rows:GEO (Socket_2)`, `support_valid:BOOL (Socket_3)`, `min_x:FLOAT (Socket_4)`, `max_x:FLOAT (Socket_5)`.

**Выходы:** `plan:GEO (Socket_6)`, `valid:BOOL (Socket_7)`.

**Нативные операции (фактические типы/число):** BooleanMath ×6, Compare ×9, AccumulateField ×4, AttributeStatistic ×1, DeleteGeometry ×2, InputIndex ×1, InputNamedAttribute ×3, JoinGeometry ×1, RemoveAttribute ×1, SampleIndex ×1, SetPosition ×1, SortElements ×1, StoreNamedAttribute ×5, Switch ×3, CombineXYZ ×1, Math ×2.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.FollowUnion](DF3_UML.md#f-followunion). Union support rows before island filtering; same domain, priorities and exact dedup.

<a id="b043"></a>
### B043 · D08 D10 Original island pipeline

Исходник `build_island_slicing` [L4735–4828](../reference/dev3/z_bend.py#L4735-L4828), создание группы [L4756](../reference/dev3/z_bend.py#L4756). Уровни: 3. Ноды/связи: 42/91.

**Входы:** `geo:GEO (Socket_0)`, `rows:GEO (Socket_1)`, `knots:GEO (Socket_2)`, `sections:GEO (Socket_3)`, `valid_in:BOOL (Socket_4)`, `collect:BOOL (Socket_5)`, `cleanup:BOOL (Socket_6)`, `planes:GEO (Socket_7)`, `planes_valid:BOOL (Socket_8)`, `angle:ANGLE (Socket_9)`, `depth:DIST (Socket_10)`.

**Выходы:** `cut:GEO (Socket_11)`, `valid:BOOL (Socket_12)`, `cutters:GEO (Socket_13)`, `mesh:GEO (Socket_14)`, `final_valid:BOOL (Socket_15)`, `bent:GEO (Socket_16)`, `deform_valid:BOOL (Socket_17)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×2, AttributeDomainSize ×1, BoundBox ×1, DeleteGeometry ×1, InputMeshIsland ×1, InputPosition ×2, JoinGeometry ×4, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×1, SeparateGeometry ×1, StoreNamedAttribute ×1, Switch ×5, SeparateXYZ ×3.

**Вызовы:** B043.K01 → [B044](#b044) [L4781](../reference/dev3/z_bend.py#L4781); B043.K02 → [B045](#b045) [L4788](../reference/dev3/z_bend.py#L4788); B043.K03 → [B024](#b024) [L4799](../reference/dev3/z_bend.py#L4799); B043.K04 → [B055](#b055) [L4800](../reference/dev3/z_bend.py#L4800); B043.K05 → [B056](#b056) [L4812](../reference/dev3/z_bend.py#L4812).

**Repeat:** Original islands input ↔ Original islands output ([L4761](../reference/dev3/z_bend.py#L4761)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original mesh island field · L4757–4777 · 8"]
 R2["Filter finalized rows to this original island · L4778–4792 · 8"]
 R3["Accumulate per-island actual cutters · L4793–4804 · 8"]
 R4["Bent island retains faces · L4806–4814 · 8"]
 R5["passed=and_all(g, No partial final result ,g.output(ro, AllValid ),g.output(ro, AllFinal · L4816–4825 · 6"]
 R1 -->|5| R2
 R1 -->|1| R3
 R1 -->|4| R4
 R1 -->|10| R5
 R1 -->|1| O
 R2 -->|2| R1
 R2 -->|3| R3
 R3 -->|1| R1
 R3 -->|4| R4
 R4 -->|4| R1
 R5 -->|6| O
 I -->|6| R1
 I -->|4| R2
 I -->|4| R3
 I -->|3| R4
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). One original-island Repeat; filter, cut, deform, optional planar support, accumulate validity/cutters/geometry.

<a id="b044"></a>
### B044 · D07 Filter finalized rows for original island

Исходник `build_finalized_plan_filter` [L4705–4724](../reference/dev3/z_bend.py#L4705-L4724), создание группы [L4707](../reference/dev3/z_bend.py#L4707). Уровни: 4. Ноды/связи: 11/17.

**Входы:** `rows:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `min_x:FLOAT (Socket_2)`, `max_x:FLOAT (Socket_3)`.

**Выходы:** `plan:GEO (Socket_4)`, `valid:BOOL (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×3, Compare ×3, DeleteGeometry ×1, InputNamedAttribute ×1, Switch ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.FilterPlan](DF3_UML.md#f-filterplan). Filter same finalized rows within actual original-island bounds; no recalculation of canonical positions.

<a id="b045"></a>
### B045 · D08 Local peel or pre.4 comparison

Исходник `build_repeat_choice` [L3639–3652](../reference/dev3/z_bend.py#L3639-L3652), создание группы [L3641](../reference/dev3/z_bend.py#L3641). Уровни: 4. Ноды/связи: 7/20.

**Входы:** `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`, `cleanup:BOOL (Socket_4)`.

**Выходы:** `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutters:GEO (Socket_7)`.

**Нативные операции (фактические типы/число):** Switch ×3.

**Вызовы:** B045.K01 → [B046](#b046) [L3646](../reference/dev3/z_bend.py#L3646); B045.K02 → [B048](#b048) [L3647](../reference/dev3/z_bend.py#L3647).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["OFF pre.4 center-out repeat · L3646–3649 · 5"]
 R1 -->|3| O
 I -->|11| R1
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). Remove dispatcher tree; retain mode/cleanup switch and both candidate validities inside original island scope.

<a id="b046"></a>
### B046 · D08 Single Island X Repeat guarded

Исходник `build_axis_repeat` [L3653–3803](../reference/dev3/z_bend.py#L3653-L3803), создание группы [L3669](../reference/dev3/z_bend.py#L3669). Уровни: 5. Ноды/связи: 74/113.

**Входы:** `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`.

**Выходы:** `cut:GEO (Socket_4)`, `valid:BOOL (Socket_5)`, `cutters:GEO (Socket_6)`.

**Нативные операции (фактические типы/число):** BooleanMath ×5, Compare ×10, AttributeDomainSize ×3, AttributeStatistic ×1, BoundBox ×1, CornersOfFace ×2, DeleteGeometry ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshEdgeNeighbors ×1, InputMeshVertexNeighbors ×1, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SampleNearest ×2, Switch ×9, CombineXYZ ×2, Math ×15, SeparateXYZ ×4.

**Вызовы:** B046.K01 → [B047](#b047) [L3706](../reference/dev3/z_bend.py#L3706).

**Repeat:** Apply each cut in order input ↔ Apply each cut in order output ([L3680](../reference/dev3/z_bend.py#L3680)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Count cut plan points · L3671–3695 · 9"]
 R2["Even steps · L3696–3706 · 9"]
 R3["Record actual point and edge creation after this Boolean · L3707–3744 · 9"]
 R4["Only vertices at actual plan planes · L3745–3750 · 10"]
 R5["Actual plan is nonempty · L3751–3768 · 10"]
 R6["Low corner outside plane tolerance · L3769–3772 · 9"]
 R7["Any face crosses final plan · L3773–3782 · 9"]
 R8["No-cut plan needs no end validation · L3790–3794 · 5"]
 R1 -->|5| R2
 R1 -->|4| R3
 R1 -->|1| R4
 R1 -->|1| R5
 R1 -->|1| R6
 R1 -->|2| R8
 R2 -->|3| R3
 R3 -->|3| R1
 R3 -->|2| R4
 R3 -->|4| R5
 R4 -->|2| R7
 R4 -->|1| R8
 R5 -->|3| R6
 R5 -->|2| R8
 R6 -->|1| R7
 R7 -->|1| R8
 R8 -->|3| O
 I -->|4| R1
 I -->|2| R2
 I -->|3| R3
 I -->|2| R6
 I -->|1| R7
 I -->|1| R8
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). Keep legacy guarded ordered X-cut Repeat as a native region; direct F.XCut calls.

<a id="b047"></a>
### B047 · D08 Single Island X Cut

Исходник `build_axis_cut` [L2887–3139](../reference/dev3/z_bend.py#L2887-L3139), создание группы [L2903](../reference/dev3/z_bend.py#L2903). Уровни: 6. Ноды/связи: 96/135.

**Входы:** `geo:GEO (Socket_0)`, `x:DIST (Socket_1)`, `defer_weld:BOOL (Socket_2)`, `bound_min:VECTOR (Socket_3)`, `bound_max:VECTOR (Socket_4)`.

**Выходы:** `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutter:GEO (Socket_7)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×18, AttributeDomainSize ×2, AttributeStatistic ×1, BoundBox ×1, CaptureAttribute ×1, CornersOfFace ×2, DeleteGeometry ×6, FieldAtIndex ×2, FieldOnDomain ×1, InputIndex ×2, InputMeshEdgeNeighbors ×3, InputMeshVertexNeighbors ×2, InputNamedAttribute ×3, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, MeshBoolean ×2, MeshCircle ×1, SetPosition ×2, StoreNamedAttribute ×2, Switch ×7, CombineXYZ ×2, Math ×18, SeparateXYZ ×3.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.XCut](DF3_UML.md#f-xcut). Exact native Mesh Boolean, cutter plane, captures and weld choices; preserve defer_weld.

<a id="b048"></a>
### B048 · D08 Local ascending peel guarded

Исходник `build_axis_repeat` [L3653–3803](../reference/dev3/z_bend.py#L3653-L3803), создание группы [L3669](../reference/dev3/z_bend.py#L3669). Уровни: 5. Ноды/связи: 88/142.

**Входы:** `geo:GEO (Socket_0)`, `plan:GEO (Socket_1)`, `plan_valid:BOOL (Socket_2)`, `collect:BOOL (Socket_3)`, `cleanup:BOOL (Socket_4)`.

**Выходы:** `cut:GEO (Socket_5)`, `valid:BOOL (Socket_6)`, `cutters:GEO (Socket_7)`.

**Нативные операции (фактические типы/число):** BooleanMath ×7, Compare ×12, AttributeDomainSize ×3, AttributeStatistic ×2, BoundBox ×1, CornersOfFace ×2, DeleteGeometry ×2, FieldAtIndex ×2, GeometryToInstance ×1, InputIndex ×1, InputMeshEdgeNeighbors ×2, InputMeshVertexNeighbors ×1, InputNamedAttribute ×1, InputPosition ×1, JoinGeometry ×3, MergeByDistance ×1, RealizeInstances ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×12, CombineXYZ ×2, Math ×10, SeparateXYZ ×4.

**Вызовы:** B048.K01 → [B047](#b047) [L3706](../reference/dev3/z_bend.py#L3706); B048.K02 → [B049](#b049) [L3710](../reference/dev3/z_bend.py#L3710); B048.K03 → [B050](#b050) [L3714](../reference/dev3/z_bend.py#L3714).

**Repeat:** Apply each cut in order input ↔ Apply each cut in order output ([L3680](../reference/dev3/z_bend.py#L3680)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Count cut plan points · L3671–3686 · 9"]
 R2["Immutable original island envelope · L3699–3716 · 11"]
 R3["Store completed piece as a geometry instance · L3717–3744 · 13"]
 R4["Only vertices at actual plan planes · L3745–3751 · 11"]
 R5["Actual final face index · L3759–3769 · 13"]
 R6["Low corner outside plane tolerance · L3770–3779 · 11"]
 R7["Input island already empty · L3780–3789 · 11"]
 R8["No-cut plan needs no end validation · L3790–3794 · 5"]
 R1 -->|8| R2
 R1 -->|6| R3
 R1 -->|1| R4
 R1 -->|1| R5
 R1 -->|2| R8
 R2 -->|1| R1
 R2 -->|5| R3
 R3 -->|3| R1
 R3 -->|3| R4
 R3 -->|4| R5
 R4 -->|2| R6
 R4 -->|1| R7
 R4 -->|3| R8
 R5 -->|4| R6
 R6 -->|4| R7
 R7 -->|2| R6
 R7 -->|1| R8
 R8 -->|3| O
 I -->|6| R1
 I -->|4| R2
 I -->|3| R3
 I -->|2| R5
 I -->|1| R6
 I -->|1| R8
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). Keep ascending local peel Repeat; birth, certify both halves, cleanup and seam agreement in same iteration.

<a id="b049"></a>
### B049 · D08 Slice point and edge birth

Исходник `build_cut_birth` [L3170–3245](../reference/dev3/z_bend.py#L3170-L3245), создание группы [L3180](../reference/dev3/z_bend.py#L3180). Уровни: 6. Ноды/связи: 79/128.

**Входы:** `mesh:GEO (Socket_0)`, `prior:GEO (Socket_1)`, `step:INT (Socket_2)`, `station:FLOAT (Socket_3)`.

**Выходы:** `mesh_out:GEO (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×6, Compare ×8, AttributeDomainSize ×1, CaptureAttribute ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×6, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×5, Math ×15, SeparateXYZ ×3, VectorMath ×20.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.XBirth](DF3_UML.md#f-xbirth). Point/edge birth against immutable prior stage; preserve attribute domains and station.

<a id="b050"></a>
### B050 · D08 Clean and certify both halves

Исходник `build_peel_pair` [L3578–3638](../reference/dev3/z_bend.py#L3578-L3638), создание группы [L3584](../reference/dev3/z_bend.py#L3584). Уровни: 6. Ноды/связи: 52/86.

**Входы:** `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `plan:GEO (Socket_2)`, `x:FLOAT (Socket_3)`, `step:INT (Socket_4)`.

**Выходы:** `left:GEO (Socket_5)`, `right:GEO (Socket_6)`, `valid:BOOL (Socket_7)`, `removed:INT (Socket_8)`.

**Нативные операции (фактические типы/число):** BooleanMath ×5, Compare ×9, AttributeDomainSize ×4, AttributeStatistic ×2, CornersOfFace ×1, EdgesOfVertex ×2, FieldAtIndex ×3, InputIndex ×2, InputMeshVertexNeighbors ×1, InputNamedAttribute ×3, InputPosition ×1, SeparateGeometry ×1, Switch ×5, Math ×5, SeparateXYZ ×1.

**Вызовы:** B050.K01 → [B051](#b051) [L3621](../reference/dev3/z_bend.py#L3621); B050.K02 → [B051](#b051) [L3622](../reference/dev3/z_bend.py#L3622); B050.K03 → [B054](#b054) [L3623](../reference/dev3/z_bend.py#L3623); B050.K04 → [B054](#b054) [L3624](../reference/dev3/z_bend.py#L3624).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual output position · L3589–3595 · 8"]
 R2["Partition actual unwelded faces by side · L3596–3601 · 4"]
 R3["candidate=cleanup_cut_candidate(g, Quick current cut decision ,birth) · L3602–3602 · 15"]
 R4["Candidate or unknown birth needs full cleanup · L3603–3622 · 10"]
 R5["Agree on cleaned seam · L3623–3633 · 9"]
 R6["Clean both half point count · L3634–3634 · 3"]
 R1 -->|1| R2
 R2 -->|3| R3
 R2 -->|9| R4
 R2 -->|6| R5
 R3 -->|1| R4
 R4 -->|4| R5
 R5 -->|2| R6
 R5 -->|4| O
 R6 -->|1| R5
 I -->|1| R1
 I -->|2| R2
 I -->|4| R4
 I -->|2| R5
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). Peel pair frame inside current X Repeat: classify/clean both halves, compare seams, preserve fallback and removed count.

<a id="b051"></a>
### B051 · D08 Cleanup slice vertices

Исходник `build_cleanup_slice_vertices` [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534), создание группы [L3504](../reference/dev3/z_bend.py#L3504). Уровни: 7. Ноды/связи: 55/74.

**Входы:** `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `plan:GEO (Socket_2)`.

**Выходы:** `mesh:GEO (Socket_3)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×10, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×5, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×1, SampleNearest ×1, StoreNamedAttribute ×2, Switch ×5, CombineXYZ ×1, Math ×4, SeparateXYZ ×2.

**Вызовы:** B051.K01 → [B052](#b052) [L3528](../reference/dev3/z_bend.py#L3528).

**Repeat:** Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output ([L3525](../reference/dev3/z_bend.py#L3525)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Classify final station position · L3505–3516 · 9"]
 R2["Birth station residual · L3518–3521 · 5"]
 R3["marked=cleanup_classify(g,i  geo  ,i  reference  ,SUPPORT_BIRTH if planar else SLICE_BIR · L3522–3522 · 30"]
 R4["Only proven new interior points · L3523–3530 · 8"]
 R1 -->|2| R2
 R2 -->|1| R3
 R3 -->|2| R4
 R4 -->|1| O
 I -->|2| R1
 I -->|2| R3
```

**Переход:** [F.ClassifySlice](DF3_UML.md#f-classifyslice), [F.CleanupCertified](DF3_UML.md#f-cleanupcertified). Separate classification from common certified cleanup repeat. Preserve point/edge reference, X stamp, candidate count and normal.

<a id="b052"></a>
### B052 · D08 D10 Dissolve one internal point

Исходник `build_cleanup_one` [L3338–3500](../reference/dev3/z_bend.py#L3338-L3500), создание группы [L3345](../reference/dev3/z_bend.py#L3345). Уровни: 6, 8. Ноды/связи: 212/352.

**Входы:** `geo:GEO (Socket_0)`, `normal:VECTOR (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`, `more:BOOL (Socket_3)`.

**Нативные операции (фактические типы/число):** BooleanMath ×43, Compare ×46, AttributeDomainSize ×2, AttributeStatistic ×6, CornersOfVertex ×2, EdgesOfVertex ×4, FaceOfCorner ×1, FieldAtIndex ×25, InputIndex ×2, InputMeshEdgeNeighbors ×1, InputMeshEdgeVertices ×1, InputMeshFaceIsPlanar ×1, InputMeshFaceNeighbors ×1, InputMeshVertexNeighbors ×2, InputNamedAttribute ×14, InputPosition ×1, MergeByDistance ×1, OffsetCornerInFace ×2, RemoveAttribute ×1, SampleIndex ×7, SetPosition ×1, StoreNamedAttribute ×5, Switch ×15, TransferAttributes ×1, VertexOfCorner ×1, Math ×5, VectorMath ×14.

**Вызовы:** B052.K01 → [B053](#b053) [L3411](../reference/dev3/z_bend.py#L3411).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual domain index · L3349–3372 · 37"]
 R2["Neighbour span · L3373–3394 · 28"]
 R3["Second face if present · L3395–3397 · 25"]
 R4["Exactly two incident edges · L3398–3406 · 27"]
 R5["Any topological candidate · L3409–3435 · 27"]
 R6["Choose neighbour corner on same face · L3436–3457 · 27"]
 R7["Corner point matches · L3458–3480 · 26"]
 R8["Bad edge correspondence · L3481–3496 · 9"]
 R1 -->|16| R2
 R1 -->|2| R3
 R1 -->|5| R4
 R1 -->|12| R5
 R1 -->|5| R6
 R1 -->|4| R7
 R1 -->|4| R8
 R2 -->|8| R3
 R2 -->|7| R4
 R2 -->|2| R7
 R3 -->|1| R2
 R3 -->|2| R5
 R4 -->|11| R3
 R5 -->|15| R6
 R5 -->|6| R7
 R5 -->|1| R8
 R6 -->|10| R7
 R6 -->|7| R8
 R7 -->|3| R8
 R8 -->|1| R7
 R8 -->|2| O
 I -->|2| R2
 I -->|7| R5
 I -->|1| R6
 I -->|4| R7
 I -->|2| R8
```

**Переход:** [F.CleanupCertified](DF3_UML.md#f-cleanupcertified). Inline one dissolve transaction inside common cleanup Repeat; call leaf UVLinearity. Preserve candidate ordering, rollback and all attribute restoration.

<a id="b053"></a>
### B053 · D08 D10 Cleanup UV linearity

Исходник `build_cleanup_uv_witness` [L3288–3337](../reference/dev3/z_bend.py#L3288-L3337), создание группы [L3293](../reference/dev3/z_bend.py#L3293). Уровни: 7, 9. Ноды/связи: 41/60.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`.

**Нативные операции (фактические типы/число):** BooleanMath ×4, Compare ×3, CornersOfVertex ×2, FieldAtIndex ×6, GetAttributeNames ×1, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, ListGetItem ×1, ListLength ×1, OffsetCornerInFace ×2, RepeatInput ×1, RepeatOutput ×1, StoreNamedAttribute ×2, Switch ×1, Math ×1, VectorMath ×8.

**Вызовы:** нет.

**Repeat:** Check each 2D corner attribute input ↔ Check each 2D corner attribute output ([L3301](../reference/dev3/z_bend.py#L3301)).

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

**Переход:** [T.UVLinearity](DF3_UML.md#t-uvlinearity). Leaf native Repeat over 2D CORNER attributes, exact linearity witness; no new calls.

<a id="b054"></a>
### B054 · D08 Current cut boundary agreement

Исходник `build_cut_boundary_agreement` [L3535–3577](../reference/dev3/z_bend.py#L3535-L3577), создание группы [L3540](../reference/dev3/z_bend.py#L3540). Уровни: 7. Ноды/связи: 53/84.

**Входы:** `left:GEO (Socket_0)`, `right:GEO (Socket_1)`, `step:INT (Socket_2)`.

**Выходы:** `agree:BOOL (Socket_3)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×14, AttributeDomainSize ×2, AttributeStatistic ×2, InputMeshEdgeNeighbors ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×1, SampleIndex ×4, SampleNearest ×2, SeparateGeometry ×2, Switch ×4, VectorMath ×10.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.SeamAgreement](DF3_UML.md#f-seamagreement). Compare actual seam sets before accepting cleaned halves; preserve edge/point evidence.

<a id="b055"></a>
### B055 · D09 Deform sliced mesh

Исходник `build_deform_sections` [L4227–4293](../reference/dev3/z_bend.py#L4227-L4293), создание группы [L4233](../reference/dev3/z_bend.py#L4233). Уровни: 4. Ноды/связи: 77/139.

**Входы:** `geo:GEO (Socket_0)`, `table:GEO (Socket_1)`, `valid:BOOL (Socket_2)`, `s:FLOAT (Socket_3)`, `angle:ANGLE (Socket_4)`, `depth:DIST (Socket_5)`.

**Выходы:** `mesh:GEO (Socket_6)`, `deform_valid:BOOL (Socket_7)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×6, AttributeDomainSize ×1, AttributeStatistic ×1, CaptureAttribute ×1, InputNamedAttribute ×4, InputPosition ×1, SampleIndex ×15, SampleNearest ×1, SetPosition ×1, Switch ×7, CombineXYZ ×2, Math ×16, SeparateXYZ ×2, VectorMath ×13.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.DeformSections](DF3_UML.md#t-deformsections). Apply actual section table to evaluated field on supplied geometry, preserve all sample and validity behavior; reused in reflection.

<a id="b056"></a>
### B056 · D10 Planar cuts one original island

Исходник `build_planar_support_repeat` [L4510–4587](../reference/dev3/z_bend.py#L4510-L4587), создание группы [L4520](../reference/dev3/z_bend.py#L4520). Уровни: 4. Ноды/связи: 58/99.

**Входы:** `geo:GEO (Socket_0)`, `planes:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`, `cleanup:BOOL (Socket_3)`.

**Выходы:** `mesh:GEO (Socket_4)`, `valid:BOOL (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×4, Compare ×8, AccumulateField ×2, AttributeDomainSize ×1, AttributeStatistic ×2, FaceOfCorner ×1, InputIndex ×1, InputNamedAttribute ×3, InputPosition ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×2, SetPosition ×2, StoreNamedAttribute ×3, Switch ×11, CombineXYZ ×2, Math ×1, SeparateXYZ ×2, VectorMath ×2.

**Вызовы:** B056.K01 → [B057](#b057) [L4554](../reference/dev3/z_bend.py#L4554); B056.K02 → [B057](#b057) [L4564](../reference/dev3/z_bend.py#L4564); B056.K03 → [B058](#b058) [L4572](../reference/dev3/z_bend.py#L4572); B056.K04 → [B059](#b059) [L4574](../reference/dev3/z_bend.py#L4574).

**Repeat:** Apply requested shoulder planes input ↔ Apply requested shoulder planes output ([L4532](../reference/dev3/z_bend.py#L4532)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Planar support row count · L4522–4531 · 8"]
 R2["Deformed vertex position · L4532–4539 · 9"]
 R3["Current corner index · L4542–4550 · 9"]
 R4["Any crossed face corners · L4551–4563 · 8"]
 R5["Cut unfolded polygons · L4564–4569 · 8"]
 R6["Polygon partition valid · L4570–4578 · 8"]
 R7["No supports preserves exact bend · L4579–4583 · 4"]
 R1 -->|3| R2
 R1 -->|1| R7
 R2 -->|2| R3
 R2 -->|5| R4
 R2 -->|4| R5
 R2 -->|10| R6
 R2 -->|2| R7
 R2 -->|1| O
 R3 -->|1| R4
 R4 -->|5| R5
 R4 -->|3| R6
 R5 -->|3| R6
 R6 -->|1| R2
 R6 -->|2| R7
 R7 -->|1| R2
 R7 -->|1| O
 I -->|5| R1
 I -->|2| R2
 I -->|1| R6
 I -->|1| R7
```

**Переход:** [C.Islands](DF3_UML.md#c-islands). Planar support Repeat remains after complete bend of same original island; separate pre-planar checkpoint, both plane-cut calls and failure rollback.

<a id="b057"></a>
### B057 · D08 Single Island Planar Cut

Исходник `build_axis_cut` [L2887–3139](../reference/dev3/z_bend.py#L2887-L3139), создание группы [L2903](../reference/dev3/z_bend.py#L2903). Уровни: 5. Ноды/связи: 95/132.

**Входы:** `geo:GEO (Socket_0)`, `p:VECTOR (Socket_1)`, `n:VECTOR (Socket_2)`.

**Выходы:** `cut:GEO (Socket_3)`, `valid:BOOL (Socket_4)`, `cutter:GEO (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×5, Compare ×18, AccumulateField ×2, AttributeDomainSize ×2, AttributeStatistic ×6, DeleteGeometry ×6, FaceOfCorner ×1, InputIndex ×2, InputMeshEdgeNeighbors ×2, InputMeshVertexNeighbors ×2, InputNamedAttribute ×3, InputPosition ×2, JoinGeometry ×1, MergeByDistance ×1, MeshBoolean ×2, MeshCircle ×1, SetPosition ×1, StoreNamedAttribute ×2, Switch ×5, CombineXYZ ×2, Math ×17, SeparateXYZ ×2, VectorMath ×7.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.PlanarCut](DF3_UML.md#f-planarcut). Planar variant of native cutter with p,n; same shared Python builder allowed, not same physical query.

<a id="b058"></a>
### B058 · D10 Support point and edge birth

Исходник `build_cut_birth` [L3170–3245](../reference/dev3/z_bend.py#L3170-L3245), создание группы [L3180](../reference/dev3/z_bend.py#L3180). Уровни: 5. Ноды/связи: 79/131.

**Входы:** `mesh:GEO (Socket_0)`, `prior:GEO (Socket_1)`, `step:INT (Socket_2)`, `station:FLOAT (Socket_3)`, `p:VECTOR (Socket_4)`, `n:VECTOR (Socket_5)`.

**Выходы:** `mesh_out:GEO (Socket_6)`.

**Нативные операции (фактические типы/число):** BooleanMath ×6, Compare ×8, AttributeDomainSize ×1, CaptureAttribute ×1, InputMeshEdgeVertices ×1, InputNamedAttribute ×3, InputPosition ×1, SampleIndex ×6, SampleNearest ×2, StoreNamedAttribute ×3, Switch ×5, Math ×12, VectorMath ×26.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.PlanarBirth](DF3_UML.md#f-planarbirth). Planar birth evidence with plane origin/normal; distinguish support and X-cut attributes.

<a id="b059"></a>
### B059 · D10 Cleanup support vertices

Исходник `build_cleanup_slice_vertices` [L3501–3534](../reference/dev3/z_bend.py#L3501-L3534), создание группы [L3504](../reference/dev3/z_bend.py#L3504). Уровни: 5. Ноды/связи: 46/63.

**Входы:** `geo:GEO (Socket_0)`, `reference:GEO (Socket_1)`, `p:VECTOR (Socket_2)`, `n:VECTOR (Socket_3)`.

**Выходы:** `mesh:GEO (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×7, Compare ×9, AttributeStatistic ×1, EdgesOfVertex ×2, FieldAtIndex ×2, InputIndex ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×4, InputPosition ×2, Proximity ×1, RepeatInput ×1, RepeatOutput ×1, StoreNamedAttribute ×2, Switch ×5, Math ×1, VectorMath ×2.

**Вызовы:** B059.K01 → [B052](#b052) [L3528](../reference/dev3/z_bend.py#L3528).

**Repeat:** Dissolve certified subset of new points input ↔ Dissolve certified subset of new points output ([L3525](../reference/dev3/z_bend.py#L3525)).

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Classify final station position · L3505–3516 · 5"]
 R2["marked=cleanup_classify(g,i  geo  ,i  reference  ,SUPPORT_BIRTH if planar else SLICE_BIR · L3522–3522 · 30"]
 R3["Only proven new interior points · L3523–3530 · 8"]
 R1 -->|1| R2
 R2 -->|2| R3
 R3 -->|1| O
 I -->|2| R1
 I -->|2| R2
 I -->|1| R3
```

**Переход:** [F.ClassifyPlanar](DF3_UML.md#f-classifyplanar), [F.CleanupCertified](DF3_UML.md#f-cleanupcertified). Planar classification uses p,n and immutable reference; shared certified repeat uses its own normal and potential count.

<a id="b060"></a>
### B060 · Final triangulation

Исходник `build_final_topology` [L7298–7324](../reference/dev3/z_bend.py#L7298-L7324), создание группы [L7305](../reference/dev3/z_bend.py#L7305). Уровни: 2. Ноды/связи: 14/37.

**Входы:** `mesh:GEO (Socket_0)`, `map:BUNDLE (Socket_1)`, `guide:GEO (Socket_2)`, `valid:BOOL (Socket_3)`, `a:DIST (Socket_4)`, `b:DIST (Socket_5)`, `angle:ANGLE (Socket_6)`, `depth:DIST (Socket_7)`, `enabled:BOOL (Socket_8)`, `method:INT (Socket_9)`, `section_table:GEO (Socket_10)`, `sections_valid:BOOL (Socket_11)`.

**Выходы:** `result:GEO (Socket_12)`, `complete:BOOL (Socket_13)`.

**Нативные операции (фактические типы/число):** BooleanMath ×2, Compare ×1, AttributeDomainSize ×1, Switch ×3, NodeSeparateBundle ×1, Math ×1.

**Вызовы:** B060.K01 → [B061](#b061) [L7308](../reference/dev3/z_bend.py#L7308); B060.K02 → [B062](#b062) [L7312](../reference/dev3/z_bend.py#L7312).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Mapping · L7306–7317 · 8"]
 R2["Check enabled · L7318–7320 · 3"]
 R1 -->|2| R2
 R2 -->|2| O
 I -->|16| R1
 I -->|4| R2
```

**Переход:** [C.Triangulate](DF3_UML.md#c-triangulate). Actual reflection witness, topology selector and final recovery; disabled/Beauty bypass unnecessary planning.

<a id="b061"></a>
### B061 · D11 Actual mapped reflection witness

Исходник `build_reflection_witness` [L4981–5059](../reference/dev3/z_bend.py#L4981-L5059), создание группы [L5000](../reference/dev3/z_bend.py#L5000). Уровни: 3. Ноды/связи: 92/169.

**Входы:** `guide:GEO (Socket_0)`, `knots:GEO (Socket_1)`, `stations:GEO (Socket_2)`, `valid_in:BOOL (Socket_3)`, `a:FLOAT (Socket_4)`, `b:FLOAT (Socket_5)`, `angle:ANGLE (Socket_6)`, `depth:DIST (Socket_7)`, `tol:FLOAT (Socket_8)`, `section_table:GEO (Socket_9)`, `sections_valid:BOOL (Socket_10)`.

**Выходы:** `rows:GEO (Socket_11)`, `origin:VECTOR (Socket_12)`, `normal:VECTOR (Socket_13)`, `defined:BOOL (Socket_14)`, `valid:BOOL (Socket_15)`, `error:FLOAT (Socket_16)`.

**Нативные операции (фактические типы/число):** BooleanMath ×11, Compare ×7, AttributeStatistic ×1, DeleteGeometry ×1, InputIndex ×1, InputNamedAttribute ×1, InputPosition ×6, JoinGeometry ×1, MeshLine ×1, SampleIndex ×6, SetPosition ×6, StoreNamedAttribute ×4, Switch ×1, CombineXYZ ×6, Math ×5, SeparateXYZ ×5, VectorMath ×15.

**Вызовы:** B061.K01 → [B024](#b024) [L5018](../reference/dev3/z_bend.py#L5018); B061.K02 → [B055](#b055) [L5018](../reference/dev3/z_bend.py#L5018); B061.K03 → [B024](#b024) [L5037](../reference/dev3/z_bend.py#L5037); B061.K04 → [B055](#b055) [L5037](../reference/dev3/z_bend.py#L5037); B061.K05 → [B024](#b024) [L5038](../reference/dev3/z_bend.py#L5038); B061.K06 → [B055](#b055) [L5038](../reference/dev3/z_bend.py#L5038); B061.K07 → [B024](#b024) [L5037](../reference/dev3/z_bend.py#L5037); B061.K08 → [B055](#b055) [L5037](../reference/dev3/z_bend.py#L5037); B061.K09 → [B024](#b024) [L5038](../reference/dev3/z_bend.py#L5038); B061.K10 → [B055](#b055) [L5038](../reference/dev3/z_bend.py#L5038).

**Repeat:** нет.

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

**Переход:** [F.Reflection](DF3_UML.md#f-reflection). Five actual mapped/reflected deform queries, not one cached field evaluated on different geometry.

<a id="b062"></a>
### B062 · D11 Requested native topology

Исходник `build_symmetric_topology` [L7214–7297](../reference/dev3/z_bend.py#L7214-L7297), создание группы [L7226](../reference/dev3/z_bend.py#L7226). Уровни: 3. Ноды/связи: 59/108.

**Входы:** `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `enabled:BOOL (Socket_2)`, `method:INT (Socket_3)`, `context:BOOL (Socket_4)`, `source_sum:FLOAT (Socket_5)`, `origin:VECTOR (Socket_6)`, `normal:VECTOR (Socket_7)`, `match_tol:FLOAT (Socket_8)`, `plane_tol:FLOAT (Socket_9)`.

**Выходы:** `mesh:GEO (Socket_10)`, `valid:BOOL (Socket_11)`, `plan:GEO (Socket_12)`.

**Нативные операции (фактические типы/число):** BooleanMath ×12, Compare ×10, AttributeDomainSize ×2, AttributeStatistic ×3, CaptureAttribute ×1, InputMeshFaceArea ×1, InputMeshFaceNeighbors ×2, StoreNamedAttribute ×1, Switch ×13, Math ×1.

**Вызовы:** B062.K01 → [B063](#b063) [L7237](../reference/dev3/z_bend.py#L7237); B062.K02 → [B072](#b072) [L7241](../reference/dev3/z_bend.py#L7241); B062.K03 → [B076](#b076) [L7243](../reference/dev3/z_bend.py#L7243); B062.K04 → [B077](#b077) [L7244](../reference/dev3/z_bend.py#L7244); B062.K05 → [B078](#b078) [L7245](../reference/dev3/z_bend.py#L7245); B062.K06 → [B079](#b079) [L7246](../reference/dev3/z_bend.py#L7246); B062.K07 → [B080](#b080) [L7247](../reference/dev3/z_bend.py#L7247); B062.K08 → [B081](#b081) [L7248](../reference/dev3/z_bend.py#L7248); B062.K09 → [B082](#b082) [L7269](../reference/dev3/z_bend.py#L7269).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual face corner count · L7228–7243 · 8"]
 R2["Actual strip components · L7244–7252 · 8"]
 R3["No correspondence work outside certified context · L7253–7261 · 8"]
 R4["Already triangle · L7262–7268 · 8"]
 R5["Native requested emission · L7269–7279 · 8"]
 R6["Invalid emitted face · L7280–7286 · 8"]
 R7["Every output face triangle · L7287–7293 · 7"]
 R1 -->|4| R2
 R1 -->|4| R3
 R1 -->|2| R4
 R1 -->|1| R5
 R1 -->|1| R6
 R2 -->|2| R3
 R3 -->|5| R4
 R3 -->|1| O
 R4 -->|1| R3
 R4 -->|2| R5
 R5 -->|3| R6
 R5 -->|3| R7
 R6 -->|1| R5
 R6 -->|5| R7
 R7 -->|3| R6
 R7 -->|2| O
 I -->|14| R1
 I -->|1| R2
 I -->|3| R3
 I -->|3| R5
 I -->|2| R6
 I -->|4| R7
```

**Переход:** [C.Triangulate](DF3_UML.md#c-triangulate). Capture source FACE witness, choose n-gon/quad/alternate candidates, actual native emission and validity.

<a id="b063"></a>
### B063 · D11 Certified actual n-gon topology

Исходник `build_ngon_topology` [L7147–7213](../reference/dev3/z_bend.py#L7147-L7213), создание группы [L7160](../reference/dev3/z_bend.py#L7160). Уровни: 4. Ноды/связи: 47/71.

**Входы:** `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `source_sum:FLOAT (Socket_2)`, `origin:VECTOR (Socket_3)`, `normal:VECTOR (Socket_4)`, `match_tol:FLOAT (Socket_5)`, `plane_tol:FLOAT (Socket_6)`.

**Выходы:** `mesh:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×7, AttributeStatistic ×4, InputMeshFaceNeighbors ×1, InputNamedAttribute ×5, Switch ×10.

**Вызовы:** B063.K01 → [B064](#b064) [L7168](../reference/dev3/z_bend.py#L7168); B063.K02 → [B065](#b065) [L7170](../reference/dev3/z_bend.py#L7170); B063.K03 → [B066](#b066) [L7171](../reference/dev3/z_bend.py#L7171); B063.K04 → [B067](#b067) [L7172](../reference/dev3/z_bend.py#L7172); B063.K05 → [B068](#b068) [L7173](../reference/dev3/z_bend.py#L7173); B063.K06 → [B069](#b069) [L7189](../reference/dev3/z_bend.py#L7189); B063.K07 → [B068](#b068) [L7190](../reference/dev3/z_bend.py#L7190); B063.K08 → [B070](#b070) [L7198](../reference/dev3/z_bend.py#L7198); B063.K09 → [B068](#b068) [L7199](../reference/dev3/z_bend.py#L7199).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Actual boundary count · L7163–7172 · 8"]
 R2["Actual common planar feasibility · L7173–7178 · 8"]
 R3["Accepted actual native n-gon class · L7179–7183 · 9"]
 R4["Second actual native n-gon candidate · L7189–7196 · 8"]
 R5["Third actual certified convex pair candidate · L7198–7205 · 8"]
 R6["No n-gons needs no planning · L7206–7209 · 3"]
 R1 -->|1| R2
 R1 -->|1| R3
 R1 -->|3| R4
 R1 -->|2| R5
 R1 -->|2| R6
 R2 -->|5| R3
 R3 -->|3| R4
 R3 -->|1| R5
 R4 -->|3| R5
 R5 -->|2| R6
 R6 -->|2| O
 I -->|8| R1
 I -->|1| R3
 I -->|1| R4
 I -->|1| R5
 I -->|2| R6
```

**Переход:** [C.Triangulate](DF3_UML.md#c-triangulate). N-gon candidate orchestration frame, three distinct native triangulation modes, common feasibility queries with original input/candidate order.

<a id="b064"></a>
### B064 · D11 General actual polygon cycle witness

Исходник `build_general_cycle_witness` [L5366–5479](../reference/dev3/z_bend.py#L5366-L5479), создание группы [L5374](../reference/dev3/z_bend.py#L5374). Уровни: 5. Ноды/связи: 95/151.

**Входы:** `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`, `origin:VECTOR (Socket_2)`, `normal:VECTOR (Socket_3)`, `tol:FLOAT (Socket_4)`.

**Выходы:** `mesh:GEO (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×12, Compare ×14, AccumulateField ×1, AttributeDomainSize ×2, CornersOfFace ×3, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×8, InputPosition ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×10, StoreNamedAttribute ×9, Switch ×3, CombineXYZ ×1, Math ×9, SeparateXYZ ×1, VectorMath ×8.

**Вызовы:** нет.

**Repeat:** Every actual candidate polygon input ↔ Every actual candidate polygon output ([L5429](../reference/dev3/z_bend.py#L5429)); Every actual cyclic reversal shift input ↔ Every actual cyclic reversal shift output ([L5437](../reference/dev3/z_bend.py#L5437)).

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

**Переход:** [F.NgonCycles](DF3_UML.md#f-ngoncycles). Actual polygon cycle matching with two native Repeat regions and reciprocal reflection.

<a id="b065"></a>
### B065 · D11 General strictly convex polygon witness

Исходник `build_general_convex_witness` [L5480–5547](../reference/dev3/z_bend.py#L5480-L5547), создание группы [L5489](../reference/dev3/z_bend.py#L5489). Уровни: 5. Ноды/связи: 54/84.

**Входы:** `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×9, Compare ×10, AccumulateField ×1, AttributeDomainSize ×1, AttributeStatistic ×1, CornersOfFace ×2, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, InputNormal ×1, InputPosition ×1, OffsetCornerInFace ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×6, StoreNamedAttribute ×2, Math ×2, VectorMath ×7.

**Вызовы:** нет.

**Repeat:** Every actual boundary vertex input ↔ Every actual boundary vertex output ([L5512](../reference/dev3/z_bend.py#L5512)).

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

**Переход:** [F.Convex](DF3_UML.md#f-convex). Actual polygon convexity and oriented half-space certificate.

<a id="b066"></a>
### B066 · D11 General simple planar polygon witness

Исходник `build_general_simple_witness` [L5548–5633](../reference/dev3/z_bend.py#L5548-L5633), создание группы [L5557](../reference/dev3/z_bend.py#L5557). Уровни: 5. Ноды/связи: 133/219.

**Входы:** `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×32, Compare ×31, AccumulateField ×1, AttributeDomainSize ×1, AttributeStatistic ×1, CornersOfFace ×2, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceArea ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, InputNormal ×1, InputPosition ×1, OffsetCornerInFace ×3, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×8, StoreNamedAttribute ×2, Math ×2, VectorMath ×37.

**Вызовы:** нет.

**Repeat:** Check every actual nonadjacent boundary segment input ↔ Check every actual nonadjacent boundary segment output ([L5582](../reference/dev3/z_bend.py#L5582)).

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

**Переход:** [F.Simple](DF3_UML.md#f-simple). Actual simple planar polygon certificate; nonadjacent segment scan.

<a id="b067"></a>
### B067 · D11 Actual n-gon BEAUTY compatibility witness

Исходник `build_ngon_native_witness` [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279), создание группы [L6120](../reference/dev3/z_bend.py#L6120). Уровни: 5. Ноды/связи: 160/264.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×19, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.

**Вызовы:** нет.

**Repeat:** Every actual native triangle candidate input ↔ Every actual native triangle candidate output ([L6182](../reference/dev3/z_bend.py#L6182)); Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output ([L6208](../reference/dev3/z_bend.py#L6208)).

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

**Переход:** [F.NgonBeauty](DF3_UML.md#f-ngonbeauty). Native BEAUTY candidate with actual ordinal/child verification; two native Repeat regions.

<a id="b068"></a>
### B068 · D11 Native common polygon interval feasibility

Исходник `build_ngon_common_feasibility` [L5634–5758](../reference/dev3/z_bend.py#L5634-L5758), создание группы [L5647](../reference/dev3/z_bend.py#L5647). Уровни: 5. Ноды/связи: 130/221.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`.

**Нативные операции (фактические типы/число):** BooleanMath ×19, Compare ×14, AttributeDomainSize ×2, CornersOfFace ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×12, InputNormal ×1, InputPosition ×1, MeshLine ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×3, RepeatOutput ×3, SampleIndex ×21, StoreNamedAttribute ×5, Switch ×3, Math ×27, VectorMath ×8.

**Вызовы:** нет.

**Repeat:** Solve each actual polygon correspondence input ↔ Solve each actual polygon correspondence output ([L5684](../reference/dev3/z_bend.py#L5684)); Increasing polygon subchain spans input ↔ Increasing polygon subchain spans output ([L5715](../reference/dev3/z_bend.py#L5715)); All internal triangle split ordinals input ↔ All internal triangle split ordinals output ([L5717](../reference/dev3/z_bend.py#L5717)).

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

**Переход:** [F.CommonFeasibility](DF3_UML.md#f-commonfeasibility). Actual interval feasibility: polygon, subchain spans, internal triangle split ordinals; three native Repeat regions.

<a id="b069"></a>
### B069 · D11 Actual n-gon CLIP compatibility witness

Исходник `build_ngon_native_witness` [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279), создание группы [L6120](../reference/dev3/z_bend.py#L6120). Уровни: 5. Ноды/связи: 160/264.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×19, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.

**Вызовы:** нет.

**Repeat:** Every actual native triangle candidate input ↔ Every actual native triangle candidate output ([L6182](../reference/dev3/z_bend.py#L6182)); Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output ([L6208](../reference/dev3/z_bend.py#L6208)).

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

**Переход:** [F.NgonClip](DF3_UML.md#f-ngonclip). Native CLIP candidate, distinct from BEAUTY; shared Python construction and common verified tools only.

<a id="b070"></a>
### B070 · D11 Actual n-gon CLIP fan compatibility witness

Исходник `build_ngon_native_witness` [L6111–6279](../reference/dev3/z_bend.py#L6111-L6279), создание группы [L6120](../reference/dev3/z_bend.py#L6120). Уровни: 5. Ноды/связи: 163/267.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`, `native:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×34, Compare ×33, AttributeDomainSize ×4, AttributeStatistic ×3, CornersOfFace ×7, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×20, MeshToPoints ×2, PointsToVertices ×2, RepeatInput ×2, RepeatOutput ×2, SampleIndex ×16, SetPosition ×1, StoreNamedAttribute ×12, Switch ×3, Triangulate ×1, Math ×15.

**Вызовы:** B070.K01 → [B071](#b071) [L6134](../reference/dev3/z_bend.py#L6134).

**Repeat:** Every actual native triangle candidate input ↔ Every actual native triangle candidate output ([L6182](../reference/dev3/z_bend.py#L6182)); Verify actual native children per original FACE input ↔ Verify actual native children per original FACE output ([L6208](../reference/dev3/z_bend.py#L6208)).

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

**Переход:** [F.NgonFan](DF3_UML.md#f-ngonfan). Native CLIP fan candidate with leaf FanPose; keep actual child checks.

<a id="b071"></a>
### B071 · D11 Isolated convex reciprocal fan pose

Исходник `build_convex_pair_fan_pose` [L6031–6110](../reference/dev3/z_bend.py#L6031-L6110), создание группы [L6040](../reference/dev3/z_bend.py#L6040). Уровни: 6. Ноды/связи: 77/131.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`.

**Нативные операции (фактические типы/число):** BooleanMath ×9, Compare ×10, AccumulateField ×1, CornersOfFace ×4, CornersOfVertex ×1, FaceOfCorner ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputMeshVertexNeighbors ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×13, SetPosition ×1, StoreNamedAttribute ×1, Switch ×6, VertexOfCorner ×1, CombineXYZ ×1, Math ×15, SeparateXYZ ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.FanPose](DF3_UML.md#t-fanpose). Isolated convex reciprocal fan pose; leaf calculation.

<a id="b072"></a>
### B072 · D11 Quad symmetric plan witness

Исходник `build_quad_symmetry_plan` [L6430–6599](../reference/dev3/z_bend.py#L6430-L6599), создание группы [L6439](../reference/dev3/z_bend.py#L6439). Уровни: 4. Ноды/связи: 221/418.

**Входы:** `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `source_sum:FLOAT (Socket_2)`, `origin:VECTOR (Socket_3)`, `normal:VECTOR (Socket_4)`, `match_tol:FLOAT (Socket_5)`, `plane_tol:FLOAT (Socket_6)`.

**Выходы:** `mesh:GEO (Socket_7)`, `valid:BOOL (Socket_8)`.

**Нативные операции (фактические типы/число):** BooleanMath ×94, Compare ×25, AttributeStatistic ×2, CornersOfFace ×4, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×8, InputPosition ×1, SampleIndex ×15, StoreNamedAttribute ×2, Switch ×37, Math ×3, VectorMath ×3.

**Вызовы:** B072.K01 → [B073](#b073) [L6445](../reference/dev3/z_bend.py#L6445); B072.K02 → [B074](#b074) [L6446](../reference/dev3/z_bend.py#L6446); B072.K03 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K04 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K05 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K06 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K07 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K08 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K09 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K10 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K11 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K12 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K13 → [B075](#b075) [L6516](../reference/dev3/z_bend.py#L6516); B072.K14 → [B075](#b075) [L6517](../reference/dev3/z_bend.py#L6517); B072.K15 → [B075](#b075) [L6537](../reference/dev3/z_bend.py#L6537); B072.K16 → [B075](#b075) [L6537](../reference/dev3/z_bend.py#L6537); B072.K17 → [B075](#b075) [L6537](../reference/dev3/z_bend.py#L6537); B072.K18 → [B075](#b075) [L6537](../reference/dev3/z_bend.py#L6537); B072.K19 → [B075](#b075) [L6537](../reference/dev3/z_bend.py#L6537); B072.K20 → [B075](#b075) [L6544](../reference/dev3/z_bend.py#L6544); B072.K21 → [B075](#b075) [L6544](../reference/dev3/z_bend.py#L6544); B072.K22 → [B075](#b075) [L6544](../reference/dev3/z_bend.py#L6544); B072.K23 → [B075](#b075) [L6544](../reference/dev3/z_bend.py#L6544).

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Reciprocal face cycle · L6445–6469 · 30"]
 R2["Reflection swaps diagonal parity · L6473–6503 · 26"]
 R3["src_order=compare_points(f Source corners {j} and {k} ,source_corners j ,source_corners  · L6516–6520 · 36"]
 R4["Geometric diagonal code  · L6523–6538 · 29"]
 R5["Sorted source high  · L6539–6546 · 29"]
 R6["Reflect mate chosen diagonal · L6547–6562 · 29"]
 R7["Central common feasible choices · L6563–6578 · 28"]
 R8["Read actual reciprocal written quad diagonal · L6580–6589 · 12"]
 R1 -->|32| R2
 R1 -->|2| R4
 R1 -->|8| R5
 R1 -->|8| R6
 R1 -->|10| R7
 R1 -->|1| R8
 R2 -->|24| R3
 R2 -->|12| R4
 R2 -->|4| R5
 R2 -->|1| R6
 R2 -->|4| R7
 R2 -->|1| R8
 R3 -->|12| R4
 R4 -->|12| R5
 R4 -->|6| R6
 R4 -->|2| R7
 R5 -->|6| R4
 R5 -->|7| R6
 R6 -->|6| R5
 R6 -->|9| R7
 R7 -->|2| R6
 R7 -->|5| R8
 R7 -->|1| O
 R8 -->|1| O
 I -->|10| R1
```

**Переход:** [C.Triangulate](DF3_UML.md#c-triangulate). Quad-plan frame: F.QuadCycle and F.QuadDiagonals sibling calls, ComparePoints leaf, retain original ordering/ties and 21 comparisons.

<a id="b073"></a>
### B073 · D11 Indexed quad cycle witness

Исходник `build_quad_cycle_indexed` [L5160–5365](../reference/dev3/z_bend.py#L5160-L5365), создание группы [L5170](../reference/dev3/z_bend.py#L5170). Уровни: 5. Ноды/связи: 320/584.

**Входы:** `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`, `origin:VECTOR (Socket_2)`, `normal:VECTOR (Socket_3)`, `tol:FLOAT (Socket_4)`.

**Выходы:** `mesh:GEO (Socket_5)`.

**Нативные операции (фактические типы/число):** BooleanMath ×61, Compare ×51, IntegerMath ×10, AttributeDomainSize ×2, AttributeStatistic ×2, CaptureAttribute ×4, CornersOfFace ×8, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×14, InputPosition ×2, MeshToPoints ×1, PointsToVertices ×1, RemoveAttribute ×1, RepeatInput ×3, RepeatOutput ×3, SampleIndex ×22, SortElements ×1, StoreNamedAttribute ×16, Switch ×12, CombineXYZ ×5, Math ×30, SeparateXYZ ×13, VectorMath ×50.

**Вызовы:** нет.

**Repeat:** Lower binary range bound input ↔ Lower binary range bound output ([L5291](../reference/dev3/z_bend.py#L5291)); Upper binary range bound input ↔ Upper binary range bound output ([L5292](../reference/dev3/z_bend.py#L5292)); Only candidates in local mirror ranges input ↔ Only candidates in local mirror ranges output ([L5299](../reference/dev3/z_bend.py#L5299)).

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

**Переход:** [F.QuadCycle](DF3_UML.md#f-quadcycle). Indexed actual quad cycle witness; two binary range scans and local mirror candidates; three native Repeat regions.

<a id="b074"></a>
### B074 · D11 Planar quad diagonal witness

Исходник `build_quad_diagonal_witness` [L5759–5838](../reference/dev3/z_bend.py#L5759-L5838), создание группы [L5765](../reference/dev3/z_bend.py#L5765). Уровни: 5. Ноды/связи: 101/166.

**Входы:** `geo:GEO (Socket_0)`, `tol:FLOAT (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×22, Compare ×16, CornersOfFace ×4, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×5, InputPosition ×1, SampleIndex ×6, StoreNamedAttribute ×4, Switch ×5, Math ×8, VectorMath ×25.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.QuadDiagonals](DF3_UML.md#f-quaddiagonals). Planar quad diagonal witness, allowed/certified diagonals.

<a id="b075"></a>
### B075 · Compare points

Исходник `build_coordinate_order` [L6410–6429](../reference/dev3/z_bend.py#L6410-L6429), создание группы [L6412](../reference/dev3/z_bend.py#L6412). Уровни: 5. Ноды/связи: 22/40.

**Входы:** `a:VECTOR (Socket_0)`, `b:VECTOR (Socket_1)`.

**Выходы:** `less:BOOL (Socket_2)`, `greater:BOOL (Socket_3)`, `equal:BOOL (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×8, Compare ×9, SeparateXYZ ×2, VectorMath ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [T.ComparePoints](DF3_UML.md#t-comparepoints). Exact lexicographic coordinate ordering; preserve equality/tie behavior.

<a id="b076"></a>
### B076 · D11 Regular source strip edge witness

Исходник `build_regular_strip_witness` [L6684–6813](../reference/dev3/z_bend.py#L6684-L6813), создание группы [L6693](../reference/dev3/z_bend.py#L6693). Уровни: 4. Ноды/связи: 303/536.

**Входы:** `geo:GEO (Socket_0)`, `source_sum:FLOAT (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×100, Compare ×71, CornersOfEdge ×2, CornersOfFace ×4, FaceOfCorner ×1, InputIndex ×1, InputMeshEdgeVertices ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×9, OffsetCornerInFace ×4, SampleIndex ×22, StoreNamedAttribute ×8, Switch ×17, VertexOfCorner ×1, Math ×51, SeparateXYZ ×6, VectorMath ×2.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.RegularStrip](DF3_UML.md#f-regularstrip). Actual eligible strip faces and edges, semantic frames for large witness; don't split geometry field context.

<a id="b077"></a>
### B077 · D11 Native longitudinal groups

Исходник `build_strip_components_grouped` [L6871–6890](../reference/dev3/z_bend.py#L6871-L6890), создание группы [L6873](../reference/dev3/z_bend.py#L6873). Уровни: 4. Ноды/связи: 10/9.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`.

**Нативные операции (фактические типы/число):** Compare ×1, EdgesToFaceGroups ×1, FieldMinAndMax ×1, InputIndex ×1, InputNamedAttribute ×2, StoreNamedAttribute ×1, Switch ×1.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Original FACE identity · L6875–6882 · 8"]
 R1 -->|1| O
 I -->|1| R1
```

**Переход:** [F.StripComponents](DF3_UML.md#f-stripcomponents). Native longitudinal groups on actual geometry.

<a id="b078"></a>
### B078 · D11 Actual quotient graph witness

Исходник `build_strip_graph_witness` [L6891–6987](../reference/dev3/z_bend.py#L6891-L6987), создание группы [L6902](../reference/dev3/z_bend.py#L6902). Уровни: 4. Ноды/связи: 86/121.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `graph:GEO (Socket_1)`, `valid:BOOL (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×7, Compare ×12, AccumulateField ×2, AttributeDomainSize ×1, InputIndex ×1, InputNamedAttribute ×11, InputPosition ×1, JoinGeometry ×1, MergeByDistance ×1, MeshLine ×1, MeshToPoints ×1, PointsToVertices ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×8, SetPosition ×2, StoreNamedAttribute ×6, Switch ×6, CombineXYZ ×3, Math ×15, SeparateXYZ ×1.

**Вызовы:** нет.

**Repeat:** Assemble actual transverse edge records input ↔ Assemble actual transverse edge records output ([L6930](../reference/dev3/z_bend.py#L6930)).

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

**Переход:** [F.StripGraph](DF3_UML.md#f-stripgraph). Actual quotient graph, transverse edge record Repeat.

<a id="b079"></a>
### B079 · D11 Grouped actual graph roots

Исходник `build_strip_roots_grouped` [L7013–7033](../reference/dev3/z_bend.py#L7013-L7033), создание группы [L7015](../reference/dev3/z_bend.py#L7015). Уровни: 4. Ноды/связи: 12/15.

**Входы:** `geo:GEO (Socket_0)`.

**Выходы:** `mesh:GEO (Socket_1)`.

**Нативные операции (фактические типы/число):** BooleanMath ×1, Compare ×2, FieldMinAndMax ×2, InputMeshIsland ×1, InputNamedAttribute ×2, StoreNamedAttribute ×1, Switch ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.StripRoots](DF3_UML.md#f-striproots). Actual grouped roots; preserve source/graph mapping.

<a id="b080"></a>
### B080 · D11 Alternate component parity witness

Исходник `build_alternate_parity_witness` [L6600–6683](../reference/dev3/z_bend.py#L6600-L6683), создание группы [L6611](../reference/dev3/z_bend.py#L6611). Уровни: 4. Ноды/связи: 63/100.

**Входы:** `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`.

**Выходы:** `mesh:GEO (Socket_2)`.

**Нативные операции (фактические типы/число):** BooleanMath ×10, Compare ×13, AttributeStatistic ×5, InputMeshEdgeVertices ×1, InputMeshIsland ×1, InputNamedAttribute ×4, InputShortestEdgePaths ×1, RepeatInput ×1, RepeatOutput ×1, SampleIndex ×3, StoreNamedAttribute ×4, Switch ×15, Math ×2.

**Вызовы:** нет.

**Repeat:** Solve independent strip components input ↔ Solve independent strip components output ([L6642](../reference/dev3/z_bend.py#L6642)).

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

**Переход:** [F.StripParity](DF3_UML.md#f-stripparity). Independent strip-component Repeat and parity solve, same validity guard.

<a id="b081"></a>
### B081 · D11 Alternate reflected face plan witness

Исходник `build_alt_transfer_witness` [L7034–7146](../reference/dev3/z_bend.py#L7034-L7146), создание группы [L7044](../reference/dev3/z_bend.py#L7044). Уровни: 4. Ноды/связи: 141/217.

**Входы:** `geo:GEO (Socket_0)`, `graph:GEO (Socket_1)`, `valid_in:BOOL (Socket_2)`.

**Выходы:** `mesh:GEO (Socket_3)`, `valid:BOOL (Socket_4)`.

**Нативные операции (фактические типы/число):** BooleanMath ×52, Compare ×32, AttributeDomainSize ×1, AttributeStatistic ×1, InputIndex ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×13, SampleIndex ×10, SampleNearest ×1, StoreNamedAttribute ×2, Switch ×12, CombineXYZ ×1, Math ×10.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.AlternateTransfer](DF3_UML.md#f-alternatetransfer). Transfer actual reflected Alternate plan to original mesh, preserve graph/source fields.

<a id="b082"></a>
### B082 · D11 Native triangulation emitter

Исходник `build_triangulation` [L5931–5976](../reference/dev3/z_bend.py#L5931-L5976), создание группы [L5938](../reference/dev3/z_bend.py#L5938). Уровни: 4. Ноды/связи: 42/65.

**Входы:** `geo:GEO (Socket_0)`, `valid_in:BOOL (Socket_1)`, `enabled:BOOL (Socket_2)`, `method:INT (Socket_3)`, `plan_valid:BOOL (Socket_4)`.

**Выходы:** `mesh:GEO (Socket_5)`, `valid:BOOL (Socket_6)`.

**Нативные операции (фактические типы/число):** BooleanMath ×17, Compare ×11, AttributeStatistic ×1, InputMeshFaceNeighbors ×1, InputNamedAttribute ×1, Switch ×4, Triangulate ×4.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [F.EmitTriangles](DF3_UML.md#f-emittriangles). Native triangle emission and validation, original method and fallback.

<a id="b083"></a>
### B083 · D12 Restore and join

Исходник `build_finish` [L7414–7437](../reference/dev3/z_bend.py#L7414-L7437), создание группы [L7418](../reference/dev3/z_bend.py#L7418). Уровни: 2. Ноды/связи: 23/38.

**Входы:** `geo:GEO (Socket_0)`, `bypass:GEO (Socket_1)`, `has_faces:BOOL (Socket_2)`, `axis:INT (Socket_3)`, `invert:BOOL (Socket_4)`.

**Выходы:** `result:GEO (Socket_5)`, `selected:GEO (Socket_6)`.

**Нативные операции (фактические типы/число):** Compare ×2, FlipFaces ×1, InputPosition ×1, JoinGeometry ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×4, CombineXYZ ×3, Math ×4, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Final canonical position · L7422–7424 · 4"]
 R2["Canonical reflected position · L7425–7425 · 11"]
 R3["Restore local coordinates · L7426–7434 · 5"]
 R1 -->|3| R2
 R2 -->|1| R3
 R3 -->|2| O
 I -->|1| R1
 I -->|2| R2
 I -->|5| R3
```

**Переход:** [C.RestoreSelected](DF3_UML.md#c-restoreselected), [C.PreviewOutput](DF3_UML.md#c-previewoutput). Restore coordinates and winding, remove reserved attributes only on selected; unused joined output may be removed after tracing; final bypass join belongs to output.

<a id="b084"></a>
### B084 · Origin Anchor

Исходник `build_origin_anchor` [L7362–7413](../reference/dev3/z_bend.py#L7362-L7413), создание группы [L7371](../reference/dev3/z_bend.py#L7371). Уровни: 2. Ноды/связи: 62/99.

**Входы:** `geo:GEO (Socket_0)`, `active:BOOL (Socket_1)`, `guide:GEO (Socket_2)`, `mode:INT (Socket_3)`, `before:DIST (Socket_4)`, `axis:INT (Socket_5)`, `invert:BOOL (Socket_6)`, `offset:VECTOR (Socket_7)`.

**Выходы:** `result:GEO (Socket_8)`.

**Нативные операции (фактические типы/число):** Compare ×8, AttributeDomainSize ×1, AttributeStatistic ×3, InputIndex ×1, InputNamedAttribute ×2, InputPosition ×1, SampleIndex ×6, Switch ×7, Transform ×1, CombineXYZ ×4, Math ×17, SeparateXYZ ×1, VectorMath ×5.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Position · L7373–7383 · 8"]
 R2["tags=read_point(g, Station roles ,GUIDE_TAG, INT ) · L7384–7386 · 11"]
 R3["Half bend · L7387–7393 · 8"]
 R4["Edge fraction · L7394–7399 · 8"]
 R5["Middle or start · L7402–7405 · 8"]
 R6["Orient anchor · L7406–7406 · 11"]
 R7["Place anchor at offset · L7407–7410 · 3"]
 R1 -->|2| R2
 R1 -->|4| R3
 R1 -->|2| R4
 R1 -->|3| R5
 R2 -->|3| R3
 R3 -->|6| R4
 R4 -->|1| R5
 R5 -->|2| R6
 R6 -->|1| R7
 R7 -->|1| O
 I -->|4| R1
 I -->|2| R2
 I -->|3| R3
 I -->|2| R4
 I -->|4| R5
 I -->|2| R6
 I -->|4| R7
```

**Переход:** [C.ResolveAnchor](DF3_UML.md#c-resolveanchor), [C.FinalPosition](DF3_UML.md#c-finalposition), [C.PreviewOutput](DF3_UML.md#c-previewoutput). Resolve Start/Middle/End/Corner using original guide, calculate one uniform delta; apply only selected Result or Bent Guide when demanded.

<a id="b085"></a>
### B085 · D13 Bounds setup

Исходник `build_bounds_preview` [L803–840](../reference/dev3/z_bend.py#L803-L840), создание группы [L813](../reference/dev3/z_bend.py#L813). Уровни: 2. Ноды/связи: 59/92.

**Входы:** `geo:GEO (Socket_0)`, `min:VECTOR (Socket_1)`, `max:VECTOR (Socket_2)`, `defined:BOOL (Socket_3)`, `axis:INT (Socket_4)`, `mx:BOOL (Socket_5)`, `my:BOOL (Socket_6)`, `mz:BOOL (Socket_7)`.

**Выходы:** `setup:GEO (Socket_8)`, `valid:BOOL (Socket_9)`.

**Нативные операции (фактические типы/число):** BooleanMath ×9, Compare ×14, DeleteGeometry ×1, InputPosition ×1, JoinGeometry ×1, MeshCube ×1, SetPosition ×1, Switch ×10, CombineXYZ ×4, Math ×9, SeparateXYZ ×4, VectorMath ×1.

**Вызовы:** нет.

**Repeat:** нет.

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

**Переход:** [C.BoundsDisplay](DF3_UML.md#c-boundsdisplay). Exact raw input plus Design Bounds wire (no deformation or effective bound substitution); separate visibility and validity.

<a id="b086"></a>
### B086 · D13 Internal Preview selector

Исходник `build_preview_candidate` [L7438–7497](../reference/dev3/z_bend.py#L7438-L7497), создание группы [L7452](../reference/dev3/z_bend.py#L7452). Уровни: 2. Ноды/связи: 63/111.

**Входы:** `mode:INT (Socket_0)`, `axis:INT (Socket_1)`, `invert:BOOL (Socket_2)`, `radius:DIST (Socket_3)`, `result:GEO (Socket_4)`, `result_valid:BOOL (Socket_5)`, `bent:GEO (Socket_6)`, `bent_valid:BOOL (Socket_7)`, `flat:GEO (Socket_8)`, `flat_valid:BOOL (Socket_9)`, `prepared:GEO (Socket_10)`, `prepared_valid:BOOL (Socket_11)`, `sliced:GEO (Socket_12)`, `sliced_valid:BOOL (Socket_13)`, `cutters:GEO (Socket_14)`, `cutters_valid:BOOL (Socket_15)`.

**Выходы:** `preview:GEO (Socket_16)`, `valid:BOOL (Socket_17)`.

**Нативные операции (фактические типы/число):** BooleanMath ×9, Compare ×16, DeleteGeometry ×1, InputPosition ×1, InstanceOnPoints ×1, JoinGeometry ×1, MeshIcoSphere ×1, RemoveAttribute ×1, SetPosition ×1, Switch ×17, CombineXYZ ×3, Math ×6, SeparateXYZ ×2.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Working position · L7453–7458 · 6"]
 R2["Reflection only for bent guide · L7459–7459 · 11"]
 R3["Preview choice  · L7463–7464 · 12"]
 R4["Select  · L7465–7468 · 9"]
 R5["Axis upper · L7469–7478 · 8"]
 R6["Instance guide markers directly on vertices · L7480–7489 · 9"]
 R7["Result already in local space or valid basis · L7490–7493 · 5"]
 R1 -->|3| R2
 R1 -->|1| R5
 R2 -->|1| R5
 R3 -->|4| R4
 R3 -->|1| R6
 R4 -->|1| R5
 R4 -->|1| R6
 R4 -->|1| R7
 R5 -->|1| R4
 R5 -->|5| R6
 R5 -->|2| R7
 R6 -->|4| R7
 R6 -->|1| O
 R7 -->|2| R6
 R7 -->|1| O
 I -->|2| R1
 I -->|2| R2
 I -->|13| R3
 I -->|8| R4
 I -->|4| R5
 I -->|1| R6
 I -->|1| R7
```

**Переход:** [C.PreviewOutput](DF3_UML.md#c-previewoutput), [F.SelectDisplay](DF3_UML.md#f-selectdisplay). One public selector; preserve six-mode candidate contract and five isolated demand paths where required. Local coordinate restoration, faceless markers and cleanup only standalone preview.

<a id="b087"></a>
### B087 · Result and messages

Исходник `build_public_output` [L7564–7624](../reference/dev3/z_bend.py#L7564-L7624), создание группы [L7572](../reference/dev3/z_bend.py#L7572). Уровни: 2. Ноды/связи: 48/84.

**Входы:** `normal:GEO (Socket_0)`, `setup:GEO (Socket_1)`, `angle:ANGLE (Socket_2)`, `checks:BUNDLE (Socket_3)`, `map:BUNDLE (Socket_4)`, `setup_active:BOOL (Socket_5)`, `is_result:BOOL (Socket_6)`, `selected:BOOL (Socket_7)`, `guide:BOOL (Socket_8)`, `margins:BOOL (Socket_9)`, `tri_enabled:BOOL (Socket_10)`, `tri_valid:BOOL (Socket_11)`, `preview:BOOL (Socket_12)`, `bounds:BOOL (Socket_13)`.

**Выходы:** `result:GEO (Socket_14)`, `failed:BOOL (Socket_15)`, `reason:STRING (Socket_16)`, `planar_failed:BOOL (Socket_17)`, `tri_failed:BOOL (Socket_18)`, `large_angle:BOOL (Socket_19)`.

**Нативные операции (фактические типы/число):** BooleanMath ×23, Compare ×1, Switch ×18, NodeSeparateBundle ×2, Math ×1.

**Вызовы:** нет.

**Repeat:** нет.

```mermaid
flowchart LR
 I[Group Input]
 O[Group Output]
 R1["Cut checks · L7576–7581 · 6"]
 R2["message=g.switch(label+  message , STRING ,i key , · L7589–7589 · 8"]
 R3["valid=g.boolean(label+  valid , AND ,i key ,valid) · L7591–7591 · 8"]
 R4["Only requested result checks stages · L7593–7596 · 8"]
 R5["Only a failed result needs stage details · L7597–7612 · 8"]
 R6["Check triangles only for requested triangulation · L7613–7621 · 7"]
 R1 -->|6| R2
 R1 -->|6| R3
 R1 -->|2| R4
 R1 -->|3| R5
 R1 -->|1| R6
 R1 -->|1| O
 R2 -->|1| R5
 R3 -->|1| R4
 R4 -->|6| R5
 R5 -->|1| R6
 R5 -->|3| O
 R6 -->|2| O
 I -->|8| R1
 I -->|2| R2
 I -->|2| R3
 I -->|4| R4
 I -->|4| R6
```

**Переход:** [C.PreviewOutput](DF3_UML.md#c-previewoutput), [F.OutputStatus](DF3_UML.md#f-outputstatus). Show Bounds viewport override, stage failure precedence, complete fallback, original warning flags; ROOT warning frame emits all eight once.

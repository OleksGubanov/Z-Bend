# Z-Bend — согласованный проект интерфейса модификатора (M10)
26.11.2026. Раунды 23–25 согласованы (R20–R22), не проверенный Blender interface. П — принято по смыслу; Р — конкретное оставшееся предложение. Утвержденные семантики в REQUIREMENTS R01–R31. Конкретные возможность conditional visibility, toggle panels, 2D vector sockets, меню и описания необходимо проверить в Blender 5.3; не заменять UI молча. Все длины в Blender Units (BU); Angle UI degrees, внутренние вычисления radians. Shape и Supports pairs: second=0 inherits first; Supports independent side toggles. Freeze и Straight Margins: independent distances, 0=inactive, без наследования. Не превышать расчетные limits/guards, не ставить произвольных hard caps на число сегментов/положительный Bend Width. UI сохраняет введенные значения inactive controls.

## Adopted order and sockets (API verification pending)
| Панель / имя | Тип / смысл | Default | Доступность / limits | Статус |
|---|---|---|---|---|
| Geometry (вход) | Geometry | incoming | всегда | П |
| Selective | Boolean FIELD, FACE | True | первый после Geometry | П |
| Orientation / Bend Axis | Menu X/Y/Z, локальная ось вращения | Z | всегда | П (R30) |
| Orientation / Invert Bend | Boolean | OFF | самостоятельное отражение результата по локальной Length, не знак Angle | П (122 C) |
| Orientation / Mirror X, Y, Z | 3 Booleans | OFF/OFF/OFF | независимы, в локальных осях объекта | П |
| Final Position / Origin Anchor | Menu Start / Middle / End / Corner | Start | Опорная точка исходной направляющей до Straight Margins | TEST 11 |
| Final Position / Anchor Offset | Vector, локальные XYZ | (0, 0, 0) | Координаты этой опоры в готовом Result и Bent Guide | TEST 11 |
| Shape / Bend Mode | Menu Offset Bend / Uniform Fillet | Offset Bend | всегда | П |
| Shape / Angle | signed Angle | 90° | -180°..180° включительно; abs(Angle)>120° не рекомендовано (R25) | П (112 C, R25) |
| Shape / Length Before/After | 2D Distance | (1.5,0) | nonnegative, длина от Corner; 0=inherit only second | П |
| Shape / Size Mode | Menu Setback/Radius/Straight Length | Setback | всегда | П |
| Shape / Setback | 2D Distance | (0.5,0) | Size Mode Setback | П |
| Shape / Radius | Distance | 0.5 | Radius | П (R49) |
| Shape / Straight Length | 2D Distance | (1,0) | Straight Length | П (116 A) |
| Shape / Profile | Float | +0.5 | -1..1 | П |
| Shape / Segments | Integer | 8 | >=1; не произвольный hard max | П |
| Shape / Optimize Cuts | Boolean | ON | сразу под Segments | П |
| Shape / Curve Depth | signed Distance | 0 | оба режима | П default |
| Bounds / Bounds Mode | Menu Auto/Custom | Auto | всегда | П (trial A) |
| Bounds / Min | Vector3 Distance | (0,-0.5,0) | Custom only, canonical coordinates | П |
| Bounds / Max | Vector3 Distance | (4,0.5,1) | Custom only, canonical coordinates | П |
| Bounds / Show Bounds | Boolean | OFF | Auto/Custom, viewport setup, before Apply switch OFF | П (R31) |
| Mapping / Length Mode | Menu Fit Guide / Original Length / Custom Length / Custom on Guide | Fit Guide | всегда | П (R48–49) |
| Mapping / Cut Length | Distance | 0 | Оба Custom, 0 берёт исходную длину | П (R49) |
| Mapping / Guide Alignment | Menu Guide Start/Bend Start/Bend Middle/Bend End/Guide End | Guide Start | Original Length / Custom Length / Custom on Guide | П anchor |
| Mapping / Placement Offset | signed Distance | 0 | Original Length / Custom Length / Custom on Guide | П |
| Mapping / Manual Mapping | Boolean | OFF | все Length Modes | П |
| Mapping / Bend Width | signed Percent | 0% | Manual; UI range -100..+100; >=-100% mathematical request, no new graph upper clamp; step .1 if exposed | П (TEST 06 UI) |
| Mapping / Allocation Bias | Float | 0 | Manual; -1..1 | П |
| Freeze / Distance | 2D Distance | (0,0) | independently >=0; 0 inactive | П (128 A) |
| Freeze / Snap Freeze | Boolean | OFF | хотя бы одна Distance >0 | П |
| Straight Margins / Distance | 2D Distance | (0,0) | independent endpoint minimum shoulder length; <= natural shoulder gives no conversion; reserve/Snap may limit | П (128 A, Q139 A / R33) |
| Straight Margins / Snap Straights | Boolean | OFF | положительный дефицит хотя бы одного плеча после R33 | П |
| Supports / Start, End | 2 Booleans | OFF/OFF | независимые | П |
| Supports / Gap | 2D Distance | (0.02,0) | любая сторона ON; >=0 | П |
| Supports / Placement | Menu Planar/Follow Profile | Planar | любая сторона ON | П default |
| Topology / Triangulate | Boolean | OFF | всем выбранным faces, без scope | П |
| Topology / Method | Menu Beauty/Symmetric/Symmetric Alternate | Symmetric | Triangulate ON | П |
| Advanced / Snap Rule | Menu Previous/Nearest/Next | Nearest | при активном Snap | П |
| Advanced / Preview | Menu Result/Bent Guide/Flat Guide/Prepared Mesh/Sliced Mesh/Slicing Cutters | Result | всегда | П |
| Advanced / Point Size | Distance | 0.025 | Preview Bent/Flat Guide; положительный radius, min effective 1e-5 | Р |
| Advanced / Realize Instances | Boolean | OFF | последний input | П |
| Geometry (выход) | Geometry | computed | Result/Preview | П |

Примечания:
- Порядок панелей в TEST 11 — Orientation, Shape, Bounds, Mapping, Freeze, Straight Margins, Supports, Topology, Advanced, Final Position. Панели Freeze/Margins/Supports/Advanced по умолчанию свернуты (111 A). Shape, Orientation и Final Position открыты. Geometry и Selective находятся вне панелей. Три Size Modes хранят свои размеры независимо.
- Все preview геометрии в локальном пространстве объекта с теми же anchor/offset, что соответствующая стадия Result; Preview заменяет Result, не overlay и не auto-fit. R31: Show Bounds — отдельный режим исходного меша с единственным каркасом активных Design Bounds в viewport; обычный Preview в Render.
- Исторические F08 Origin Anchor, F09 Mesh Offset, F28 Source Alignment, F53 text debug — не добавлять автоматически как новые публичные controls. F08 покрывается Guide Alignment по текущим правилам; F09 отдельная финальная трансляция не утверждена свежим R-контрактом; Source Alignment отложен; BuildReport Info и runtime diagnostics обязательны, отдельный checkbox debug не требуется для базового интерфейса. 115 A подтверждает этот scope.
- Уведомление о reserved Z_Bend_* и Render/Apply Preview. Не обещать conditional UI, пока не подтвержден API. Если native interface ограничивает видимость, согласовать вынужденный UI compromise отдельно.

113 C: Bounds Auto/Custom — пробное решение; Length Mode изменен 126 A на единое меню трех состояний. Radius/Straight Length defaults утверждены 116 A. R21. Другие UI details и API verification M10 остаются.

R22: 41 public logical sockets без Geometry input/output, включая Selective и 3 independent Mirror Booleans, Supports Start/End. Optimize Cuts и Manual Mapping остаются default ON/OFF соответственно. Auto symmetry и End Alignment внутренние, Extra Cuts отсутствует. Snap Priority внутренний Distance-first ranking. [MATH_AUDIT_02](MATH_AUDIT_02.md).

R31: 42 public logical sockets; R22 + Show Bounds. Advanced Preview теперь пять modes; исторический Bounds entry удалён.

TEST 06: Straight Margins tooltip states distance into original arc, zero inactive; 42 sockets unchanged. Q139 open.

R32: no new sockets. Separate warning messages for invalid guide/map/cut/deformation, Planar Supports and topology; source or latest complete bend visible; fix before Apply.


## G3-58 / TEST 09 — Straight Margins от внешнего конца (28.11.2026)
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.
G3-58 / TEST 09: endpoint conversion перед существующим D06 clamp/Snap; 42 sockets, defaults (0,0), независимые стороны сохранены. Синтаксис PASS; host 19/19, включая новую scalar expression regression (8 примеров). Исторические внутренние arc-distance fixtures явно используют прежний внутренний контракт; добавлены 14 endpoint native trials и проверка public RNA/Preview, нативно не запускались. Blender 5.3.x manual acceptance pending. TEST 06–08 исправления сохранены; draft only.
[Implementation 58](IMPLEMENTATION_58.md).

29.11.2026: 43 публичных управляющих сокета, включая новый Origin Anchor.

TEST 11 добавляет 44-й управляющий сокет Anchor Offset. Final Position находится под Advanced. Меню Origin Anchor сохранило четыре значения и прежний RNA ID Socket_53. Старый Placement Offset остаётся в Mapping и задаёт продольное размещение материала вдоль направляющей. Anchor Offset задаёт перемещение в локальных осях объекта после восстановления ориентации.

В 0.1.0-pre.2 Final Position перенесена на первое место среди панелей, сразу после общего входа Selective и перед Orientation. Origin Anchor и Anchor Offset следуют в прежнем порядке. Перемещение уже созданной панели сохраняет идентификаторы и значения всех 44 параметров.

G3-64 / TEST 12: шестой элемент Advanced / Preview — Slicing Cutters (индекс 5); прежние индексы 0–4 и количество 44 публичных параметров сохраняются. Это Prepared Mesh + фактические pre-deform D08 triangles, включая Follow Profile, не post-deform Planar Supports. Point Size по-прежнему только Bent/Flat Guide. Show Bounds может временно перекрывать Preview в viewport. Preview заменяет выход, поэтому Apply диагностического вида оставляет резаки в меше.

29.11.2026, TEST 14 experiment: Topology / Cleanup Cut Vertices — BOOL, default ON; certificate-based cleanup of Z-Bend-created cut points, OFF uses pre.4. 45 control sockets; allocate the new socket after existing IDs, move to first item in Topology, preserving preceding public RNA identifiers. Not a public pre.4 interface change.

30.11.2026 — TEST23 / R41: Advanced / Only Selective — BOOL OFF, сразу после Preview; общий для шести Preview modes, включая Result. ON скрывает неизменный bypass, OFF присоединяет его; Render/Apply соответственно. Show Bounds и R32 raw error recovery неизменны. 46 публичных controls, прежние 45 IDs сохранены (проверено в native A/B с TEST22); новый ID выделяется последним. Все меню, defaults и значения остальных сокетов неизменны.

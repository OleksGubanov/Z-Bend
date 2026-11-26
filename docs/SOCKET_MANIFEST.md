# Z-Bend — проект интерфейса модификатора (M10)
26.11.2026. Проект для раунда 23, не финальный Blender interface. П — ранее утверждено; Р — предложение нового имени, default, диапазона или размещения. Утвержденные семантики в REQUIREMENTS R01–R19. Конкретные возможность conditional visibility, toggle panels, 2D vector sockets, меню и описания необходимо проверить в Blender 5.3; не заменять UI молча. Все длины в Blender Units (BU); Angle UI degrees, внутренние вычисления radians. Парные параметры (Start/End или Before/After): second=0 inherits first, независимые side toggles для optional. Не превышать расчетные limits/guards, не ставить произвольных hard caps на число сегментов/Extra Cuts/положительный Bend Width. UI сохраняет введенные значения inactive controls.

## Proposed order and sockets
| Панель / имя | Тип / смысл | Default | Доступность / limits | Статус |
|---|---|---|---|---|
| Geometry (вход) | Geometry | incoming | всегда | П |
| Selective | Boolean FIELD, FACE | True | первый после Geometry | П |
| Orientation / Bend Axis | Menu X/Y/Z | X | всегда | Р default |
| Orientation / Invert Bend | Boolean | OFF | всегда | Р default |
| Orientation / Mirror X, Y, Z | 3 Booleans | OFF/OFF/OFF | независимы, в локальных осях объекта | Р default |
| Shape / Bend Mode | Menu Offset Bend / Uniform Fillet | Offset Bend | всегда | П |
| Shape / Angle | signed Angle | 90° | -179°..179° (исторический диапазон F13, R) | Р default/range |
| Shape / Length Before/After | 2D Distance | (2,0) | nonnegative, длина от Corner; 0=inherit only second | Р default |
| Shape / Size Mode | Menu Setback/Radius/Straight Length | Setback | всегда | Р default |
| Shape / Setback | 2D Distance | (1,0) | Size Mode Setback | Р default / separate sockets |
| Shape / Radius | 2D Distance | (1,0) | Radius | Р default / separate sockets |
| Shape / Straight Length | 2D Distance | (1,0) | Straight Length | Р default / separate sockets |
| Shape / Preserve Symmetry | Boolean | ON | при симметричном запросе Setback; показывать всегда рядом с Size | П default |
| Shape / Profile | Float | +0.5 | -1..1 | Р default |
| Shape / Segments | Integer | 8 | >=1; не произвольный hard max | Р default |
| Shape / Optimize Cuts | Boolean | ON | сразу под Segments | П |
| Shape / Curve Depth | signed Distance | 0 | оба режима | П default |
| Shape / Start Alignment, End Alignment | 2 menus Natural/Align Faces/Align Segments | Natural/Natural | отображать всегда; effective only при полном setback на стороне | П default, Р placement |
| Bounds / Bounds Mode | Menu Auto/Custom | Auto | всегда | Р default/interface |
| Bounds / Min | Vector3 Distance | (0,-0.5,0) | Custom only, canonical coordinates | Р default |
| Bounds / Max | Vector3 Distance | (4,0.5,1) | Custom only, canonical coordinates | Р default |
| Mapping / Stretching | Boolean | ON | всегда | П |
| Mapping / Length Mode | Menu Auto/Custom | Auto | Stretching ON | Р interface/default |
| Mapping / Custom Mesh Length | Distance | 4 | ON + Custom only, >0 effective | Р default |
| Mapping / Guide Alignment | Menu Guide Start/Bend Start/Bend Middle/Bend End/Guide End | Guide Start | OFF или ON+Custom | П anchor |
| Mapping / Placement Offset | signed Distance | 0 | OFF или ON+Custom | Р default |
| Mapping / Manual Mapping | Boolean | OFF | ON/OFF Stretching | Р default |
| Mapping / Bend Width | signed Percent | 0% | Manual; >=-100%, no arbitrary upper limit | П |
| Mapping / Allocation Bias | Float | 0 | Manual; -1..1 | П |
| Freeze / Start, End | 2 Booleans | OFF/OFF | независимые | Р default |
| Freeze / Distance | 2D Distance | (0,0) | любая сторона ON; >=0 | Р default |
| Freeze / Snap Freeze | Boolean | OFF | любая сторона ON | Р default |
| Straight Margins / Start, End | 2 Booleans | OFF/OFF | независимые | Р default |
| Straight Margins / Distance | 2D Distance | (0,0) | любая сторона ON; >=0 | Р default |
| Straight Margins / Snap Straights | Boolean | OFF | любая сторона ON | Р default |
| Supports / Start, End | 2 Booleans | OFF/OFF | независимые | Р default |
| Supports / Gap | 2D Distance | (0.02,0) | любая сторона ON; >=0 | Р default |
| Supports / Placement | Menu Planar/Follow Profile | Planar | любая сторона ON | П default |
| Topology / Extra Cuts | Integer | 0 | >=0 additional per actual deforming segment; no arbitrary hard max | Р default |
| Topology / Triangulate | Boolean | OFF | всем выбранным faces, без scope | П |
| Topology / Method | Menu Beauty/Symmetric/Symmetric Alternate | Symmetric | Triangulate ON | П |
| Advanced / Snap Rule | Menu Previous/Nearest/Next | Nearest | при активном Snap | Р default |
| Advanced / Snap Priority | Menu Proportions/Distance | Proportions | при активном Snap; эффект лишь если обе стороны данной операции ON | П R19 |
| Advanced / Snap to Extra Cuts | Boolean | OFF | при Snap Freeze | П |
| Advanced / Preview | Menu Result/Bounds/Bent Guide/Flat Guide/Prepared Mesh/Sliced Mesh | Result | всегда | П |
| Advanced / Point Size | Distance | 0.025 | Preview Bent/Flat Guide; положительный radius (Р), min effective 1e-5 | Р |
| Advanced / Realize Instances | Boolean | OFF | последний input | П |
| Geometry (выход) | Geometry | computed | Result/Preview | П |

Примечания:
- UI панелей по рабочему сценарию, не порядок вычислений; Shape, Orientation, Bounds, Mapping, Freeze, Straight Margins, Supports, Topology, Advanced. Панели Freeze/Margins/Supports/Advanced по умолчанию свернуты (предложение); Shape/Orientation открыты. Geometry и Selective вне панелей. Размеры трех Size Modes хранятся независимо: не переинтерпретировать Setback при смене Size Mode.
- Все preview геометрии в локальном пространстве объекта с теми же anchor/offset, что соответствующая стадия Result; Bounds показывает actual/design/envelope как диагностические элементы (точное отображение требуют M09/M10). Preview заменяет Result, не overlay и не auto-fit.
- Исторические F08 Origin Anchor, F09 Mesh Offset, F28 Source Alignment, F53 text debug — не добавлять автоматически как новые публичные controls. F08 покрывается Guide Alignment по текущим правилам; F09 отдельная финальная трансляция не утверждена свежим R-контрактом; Source Alignment отложен; BuildReport Info и runtime diagnostics обязательны, отдельный checkbox debug не требуется для базового интерфейса. Предложение 115 подтверждает этот scope.
- Уведомление о reserved Z_Bend_* и Render/Apply Preview. Не обещать conditional UI, пока не подтвержден API. Если native interface ограничивает видимость, согласовать вынужденный UI compromise отдельно.

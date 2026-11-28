# G3-54 / TEST 05 — Show Bounds

28.11.2026: автор пока не видит артефактов нарезки TEST 04; это предварительное наблюдение, не полное подтверждение качества. Просит отдельную опцию настройки Bounds с исходным мешем и каркасом заданных габаритов вместо нескольких диагностических коробок.

## R31 / Scope
Bounds / Show Bounds — Boolean, OFF, доступен в Auto и Custom. В viewport заменяет любой Preview на исходную входную геометрию без изгиба, разрезов, зеркалирования и изменения исходных атрибутов + единственный каркас активных Design Bounds (8 vertices, 12 edges, без faces). В Auto это Actual выбранной ветки; в Custom — введенные Min/Max в рабочем пространстве после Mirror/Axis (51 A); каркас возвращается в локальное пространство исходного меша обратными преобразованиями. Actual и Cutter Envelope отдельно не визуализируются. При неопределенных bounds показывать исходный меш без каркаса и предупреждение. Render сохраняет обычный выбранный Preview; перед Apply выключить Show Bounds. Никаких изменений математических bounds, нарезки или ориентации.

## Реализация
- Public input Show Bounds в Bounds, OFF по умолчанию; пять Advanced Preview modes.
- D13 использует raw Group Input + D03 Design Min/Max/defined, один wire cube и обратный R30 Axis/Mirror transform каркаса. Выход setup не использует mapping, sliced mesh, guide или deform. Входная геометрия сохраняется напрямую.
- Root viewport gate GeometryNodeIsViewport; setup имеет приоритет над Advanced Preview; при OFF обычный output. Диагностика downstream подавлена в setup; собственное предупреждение при неопределенных bounds.
- D03/D08/R30 и численные параметры не изменены. Архив 4.0.9 послужил образом интерфейса, не заменяет текущий контракт Custom coordinates.

## Проверки
CPython syntax и 18/18 host tests passed. Существующие native fixture expectations адаптированы; Blender/CI не запускались. Для ручной проверки: Bounds → Custom → Show Bounds, изменять Min/Max; сравнить с исходной геометрией, проверить Auto и разные axis/mirror; отключить для возврата к Result. Не применять modifier в setup. Сохранность UV, topology и другие функции требуют дальнейшей ручной проверки.

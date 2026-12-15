# Состав собранного графа Z-Bend

Сравнение 0.1.1-dev.3 и 0.1.1-dev.4 в Blender 5.3.0. Счётчик на уровне определений групп. Одна общая группа учитывается один раз при любом числе вызовов. Колонки после количества связей относятся к dev.4. В строках исключены шесть рамок NodeFrame. Имена взяты из свойства `Z_Bend_stage`.

Поиск соответствует Sample Nearest, выборка соответствует Sample Index, статистика соответствует Attribute Statistic, запись соответствует Store Named Attribute. Repeat обозначает количество зон. Число узлов не определяет частоту вычисления или время по стадиям.

[Исследование](../../OPTIMIZATION_RESEARCH.md) · [Типы узлов, неиспользуемые цепочки, идентификаторы входов](graph.json)

| Группа | Ноды до | Ноды после | Связи до | Связи после | Repeat | Boolean меша | Поиск | Выборка | Статистика | Запись |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| ROOT | 124 | 125 | 298 | 300 | 0 | 0 | 0 | 0 | 0 | 0 |
| Independent distances | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| Linked distances | 7 | 7 | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| D02 Selective | 27 | 27 | 45 | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| D03 Prepare | 55 | 46 | 106 | 89 | 0 | 0 | 0 | 0 | 0 | 0 |
| D01 Effective Setbacks | 50 | 50 | 95 | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 D05 Unified guide candidate | 17 | 17 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 General profile candidate | 82 | 82 | 141 | 141 | 0 | 0 | 0 | 1 | 0 | 0 |
| D04 Five Point Seed | 30 | 30 | 46 | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 Native Bent Guide Candidate | 195 | 195 | 306 | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 Equal chord candidate | 83 | 83 | 153 | 153 | 2 | 0 | 0 | 6 | 0 | 4 |
| Check chord spacing | 39 | 39 | 83 | 83 | 0 | 0 | 0 | 2 | 3 | 0 |
| D04 Profile field | 83 | 83 | 133 | 133 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 Profile chord field | 74 | 74 | 117 | 117 | 0 | 0 | 0 | 0 | 0 | 0 |
| D04 PCR tridiagonal | 76 | 76 | 117 | 117 | 1 | 0 | 0 | 4 | 1 | 5 |
| D04 Exact profile cases | 173 | 173 | 291 | 291 | 0 | 0 | 0 | 0 | 0 | 0 |
| D05 Ordered semantic guide pair | 66 | 66 | 103 | 103 | 0 | 0 | 0 | 1 | 1 | 3 |
| D06 Straight Margins candidate | 291 | 288 | 551 | 547 | 0 | 0 | 0 | 20 | 9 | 3 |
| D06 Before Margins pair rank | 149 | 148 | 263 | 261 | 1 | 0 | 0 | 4 | 8 | 0 |
| Map length | 22 | 22 | 85 | 85 | 0 | 0 | 0 | 0 | 0 | 0 |
| D06 Automatic mapping candidate | 240 | 240 | 408 | 408 | 0 | 0 | 0 | 0 | 4 | 4 |
| D06 Piecewise affine field | 37 | 37 | 75 | 75 | 0 | 0 | 0 | 0 | 0 | 0 |
| D06 Unsnapped preserved Manual placement | 254 | 252 | 526 | 522 | 0 | 0 | 0 | 0 | 2 | 0 |
| D06 Fixed placement Manual allocation | 180 | 180 | 321 | 321 | 0 | 0 | 0 | 0 | 2 | 4 |
| D06 Paired knot field | 48 | 48 | 92 | 92 | 0 | 0 | 1 | 10 | 0 | 0 |
| Check interval | 27 | 27 | 50 | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| Positive root | 57 | 57 | 85 | 85 | 0 | 0 | 0 | 0 | 0 | 0 |
| D06 Fit Guide joint Snap Freeze Manual candidate | 61 | 61 | 132 | 132 | 0 | 0 | 0 | 0 | 2 | 0 |
| D06 Fit Freeze pair rank | 154 | 154 | 274 | 274 | 1 | 0 | 0 | 4 | 8 | 0 |
| D06 Fixed placement joint Snap extended | 134 | 134 | 275 | 275 | 0 | 0 | 0 | 0 | 3 | 0 |
| D06 Fixed exterior Freeze pair rank | 155 | 155 | 277 | 277 | 1 | 0 | 0 | 4 | 8 | 0 |
| Thickness compensation sections | 666 | 487 | 1232 | 908 | 0 | 0 | 13 | 42 | 2 | 16 |
| D09 Reference section table | 127 | 127 | 209 | 209 | 0 | 0 | 0 | 9 | 5 | 3 |
| Thickness zone limits | 143 | 141 | 264 | 262 | 0 | 0 | 0 | 2 | 0 | 0 |
| Thickness snap centers | 90 | 94 | 152 | 160 | 1 | 0 | 0 | 3 | 5 | 0 |
| Sample section basis | — | 34 | — | 57 | 0 | 0 | 1 | 6 | 0 | 0 |
| D06 D10 Support candidate | 9 | 9 | 46 | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| Support guides | 10 | 10 | 26 | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| D10 Support reference stations | 77 | 77 | 121 | 121 | 0 | 0 | 0 | 0 | 4 | 3 |
| D10 Planar support plane records | 65 | 65 | 105 | 105 | 0 | 0 | 0 | 7 | 3 | 2 |
| D07 Full-domain finalized Flat Guide candidate | 38 | 38 | 64 | 64 | 0 | 0 | 0 | 7 | 1 | 5 |
| D07 Ordered Follow Profile plan | 4 | 4 | 15 | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| D07 Ordered source cut plan | 126 | 126 | 212 | 212 | 0 | 0 | 0 | 14 | 2 | 4 |
| D07 Follow Profile cut union | 45 | 45 | 62 | 62 | 0 | 0 | 0 | 1 | 1 | 5 |
| D08 D10 Original island pipeline | 42 | 42 | 91 | 91 | 1 | 0 | 0 | 1 | 0 | 1 |
| D07 Filter finalized rows for original island | 11 | 11 | 17 | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| D08 Local peel or pre.4 comparison | 7 | 7 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| D08 Single Island X Repeat guarded | 74 | 74 | 113 | 113 | 1 | 0 | 2 | 3 | 1 | 0 |
| D08 Single Island X Cut | 96 | 94 | 135 | 134 | 0 | 2 | 0 | 0 | 1 | 2 |
| D08 Local ascending peel guarded | 88 | 87 | 142 | 141 | 1 | 0 | 2 | 3 | 2 | 3 |
| D08 Slice point and edge birth | 79 | 79 | 128 | 128 | 0 | 0 | 2 | 6 | 0 | 3 |
| D08 Clean and certify both halves | 52 | 51 | 86 | 86 | 0 | 0 | 0 | 0 | 2 | 0 |
| D08 Cleanup slice vertices | 55 | 54 | 74 | 74 | 1 | 0 | 1 | 1 | 1 | 2 |
| D08 D10 Dissolve one internal point | 212 | 205 | 352 | 345 | 0 | 0 | 0 | 7 | 6 | 5 |
| D08 D10 Cleanup UV linearity | 41 | 41 | 60 | 60 | 1 | 0 | 0 | 0 | 0 | 2 |
| D08 Current cut boundary agreement | 53 | 53 | 84 | 84 | 0 | 0 | 2 | 4 | 2 | 0 |
| D09 Deform sliced mesh | 77 | 77 | 139 | 139 | 0 | 0 | 1 | 15 | 1 | 0 |
| D10 Planar cuts one original island | 58 | 58 | 99 | 99 | 1 | 0 | 0 | 2 | 2 | 3 |
| D08 Single Island Planar Cut | 95 | 91 | 132 | 127 | 0 | 2 | 0 | 0 | 4 | 2 |
| D10 Support point and edge birth | 79 | 79 | 131 | 131 | 0 | 0 | 2 | 6 | 0 | 3 |
| D10 Cleanup support vertices | 46 | 45 | 63 | 63 | 1 | 0 | 0 | 0 | 1 | 2 |
| Final triangulation | 14 | 14 | 37 | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| D11 Actual mapped reflection witness | 92 | 92 | 169 | 169 | 0 | 0 | 0 | 6 | 1 | 4 |
| D11 Requested native topology | 59 | 59 | 108 | 108 | 0 | 0 | 0 | 0 | 3 | 1 |
| D11 Certified actual n-gon topology | 47 | 47 | 71 | 71 | 0 | 0 | 0 | 0 | 4 | 0 |
| D11 General actual polygon cycle witness | 95 | 95 | 151 | 151 | 2 | 0 | 0 | 10 | 0 | 9 |
| D11 General strictly convex polygon witness | 54 | 54 | 84 | 84 | 1 | 0 | 0 | 6 | 1 | 2 |
| D11 General simple planar polygon witness | 133 | 133 | 219 | 219 | 1 | 0 | 0 | 8 | 1 | 2 |
| D11 Actual n-gon BEAUTY compatibility witness | 160 | 158 | 264 | 262 | 2 | 0 | 0 | 16 | 3 | 12 |
| D11 Native common polygon interval feasibility | 130 | 129 | 221 | 220 | 3 | 0 | 0 | 21 | 0 | 5 |
| D11 Actual n-gon CLIP compatibility witness | 160 | 158 | 264 | 262 | 2 | 0 | 0 | 16 | 3 | 12 |
| D11 Actual n-gon CLIP fan compatibility witness | 163 | 161 | 267 | 265 | 2 | 0 | 0 | 16 | 3 | 12 |
| D11 Isolated convex reciprocal fan pose | 77 | 77 | 131 | 131 | 0 | 0 | 0 | 13 | 0 | 1 |
| D11 Quad symmetric plan witness | 221 | 221 | 418 | 418 | 0 | 0 | 0 | 15 | 2 | 2 |
| D11 Indexed quad cycle witness | 320 | 317 | 584 | 580 | 3 | 0 | 0 | 22 | 2 | 16 |
| D11 Planar quad diagonal witness | 101 | 84 | 166 | 135 | 0 | 0 | 0 | 6 | 0 | 4 |
| Compare points | 22 | 22 | 40 | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| D11 Regular source strip edge witness | 303 | 303 | 536 | 536 | 0 | 0 | 0 | 22 | 0 | 8 |
| D11 Native longitudinal groups | 10 | 10 | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| D11 Actual quotient graph witness | 86 | 86 | 121 | 121 | 1 | 0 | 0 | 8 | 0 | 6 |
| D11 Grouped actual graph roots | 12 | 12 | 15 | 15 | 0 | 0 | 0 | 0 | 0 | 1 |
| D11 Alternate component parity witness | 63 | 63 | 100 | 100 | 1 | 0 | 0 | 3 | 5 | 4 |
| D11 Alternate reflected face plan witness | 141 | 141 | 217 | 217 | 0 | 0 | 1 | 10 | 1 | 2 |
| D11 Native triangulation emitter | 42 | 42 | 65 | 65 | 0 | 0 | 0 | 0 | 1 | 0 |
| D12 Restore and join | 23 | 21 | 38 | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| Origin Anchor | 62 | 60 | 99 | 97 | 0 | 0 | 0 | 6 | 3 | 0 |
| D13 Bounds setup | 59 | 57 | 92 | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| D13 Internal Preview selector | 63 | 61 | 111 | 109 | 0 | 0 | 0 | 0 | 0 | 0 |
| Result and messages | 48 | 48 | 84 | 84 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Итого** | 8320 | 8111 | 14567 | 14217 | 32 | 4 | 28 | 399 | 130 | 193 |

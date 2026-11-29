# TEST 12 / G3-64 — фактические резаки и лишние вершины

29.11.2026. Основание: скриншоты автора pre.3, SM_Buildings_B_Facade_01.001/002, Prepared Mesh 166 V / 312 E / 148 F, Sliced Mesh 414 V / 768 E / 356 F. На линиях новых резов отмечены лишние точки. На кадрах Bounds Auto, Fit Guide, Optimize Cuts ON, Segments 8, Supports OFF, Triangulate Symmetric Alternate ON. Sliced Mesh выводится до деформации/триангуляции, так что переключатель Topology не объясняет этот дефект. Исходный авторский .blend не получен.

## Реализация
- Новый шестой режим Advanced → Preview → Slicing Cutters. D08 Single Island X Cut выводит тот же marked triangle, который подан в FLOAT Difference и Intersect. Никакой дополнительной генерации или аппроксимации резаков.
- Cutters собираются отдельными Geometry repeat items в последовательном резе и по исходным островам, только по явному запросу preview. На публичном выходе Join с Prepared Mesh; без Merge, деформации, триангуляции. Обратное преобразование рабочих осей как в Sliced Mesh. Reserved attributes убираются как в старых Preview, Show Bounds по-прежнему имеет приоритет в viewport.
- Design bounds/Mapping, Optimize, Support Follow Profile определяют канонические станции; строгий фильтр только внутри фактического X каждого острова. Треугольник берёт фактический Y/Z bounds предыдущего состояния именно этого острова: pad=max(.01, .02*max(Yspan,Zspan)); padded width W=Yspan+2*pad, height H=Zspan+2*pad, вершины (CutX, yc, zmax+pad+H), (CutX,yc-W,zmin-pad), (CutX,yc+W,zmin-pad). Custom transverse bounds не уменьшают охват исходного меша. Ничего не менялось в формуле и FLOAT.
- Follow Profile входит в эту стадию; Planar Supports режут уже деформированный меш, поэтому в этом представлении намеренно отсутствуют. При невалидном D08 действует существующий fail-closed preview. При Apply в этом режиме резаки станут настоящими гранями — только на копии объекта.

## Проверки
Blender 5.3.0, build hash 02f0899d78e3, SHA256 точного standalone script `5cb5706998042529ca40864148b70966fa588cb4a2617911fb4ca19a83878b60`.
- 10/10 `tests/blender_53_slicing_cutters.py`: 7 public root случаев (два раздельных острова со смещёнными transverse bounds, Auto/Custom, Optimize ON/OFF, Follow Profile, X/Y/Z, Mirror + Invert). Проверены реальные треугольники, покрытие поперечного прямоугольника и ровно 3 V/3 E/1 F на каждый эффектный per-island cut; координаты соответствуют фактическому Flat Guide, Prepared Mesh не пропадает, повторное переключение не меняет Sliced Mesh. Три независимых простых сечения (quad, convex n-gon, concave n-gon) дают ровно расчётные точки на исходных рёбрах.
- 27/27 изолированных кейсов native selector: 18 валидных, 9 ожидаемых guard. Host contract 23/23.
- Диагностический стенд `tests/blender_53_slicing_asset_diagnostic.py`: на Kenney wall (4 исходные точки) ни одной новой вне пересечений исходных рёбер при Auto (9 cutters) или Custom (11 cutters). На window-white-detailed (52 prepared points) из 302 sliced points при Auto (63 cutters) обнаружены 7 дополнительных, из 337 при Custom (71 cutters) — 6. Все 13 лежат на реальных плоскостях реза, степень 2, оба соседних ребра коллинеарны и тоже на плоскости. Диагностическая проверка расстояния до ожидаемых пересечений 1e-5 BU не является новым production tolerance. Это воспроизведение того же геометрического симптома; не доказано, что конкретный авторский mesh имеет ту же причину. Вероятный источник — native FLOAT на повторно нарезаемых полигонах. Для установления точной причины нужен stepwise lineage. Наличие лишней вершины не разрешает автоматическое dissolve: отдельно проверить CORNER UV, sharp/seam, материалы, неплоские грани и авторские вершины.
- Отдельно pre.4 candidate G3-63 включает ограниченный mirrored fan для строго выпуклых пар n-gons. TEST 12 основан на этом кандидате, а не на pre.3 в main. Действующий общий CI G3-63 красный: stable joint mapping/Freeze/Snap и старые isolated FLOAT diagnostics. Нативный продуктовый gate V01–V16 ещё закрыт; TEST 12 диагностика, не stable release. Main не изменять без отдельного согласования.

## Ручная проверка
1. Сделать копию проблемного объекта и выключить старый Z-Bend. Запустить новый z_bend.py в Blender 5.3.0, установить те же параметры.
2. Advanced → Preview → Slicing Cutters. Bounds → Show Bounds выключить. В Wireframe или X-Ray (Alt+Z) посмотреть на настоящие треугольники с торца и сверху. Проверить, что они целиком проходят остров и нет внезапных поперечных границ рядом с дефектом.
3. С теми же параметрами переключаться Prepared Mesh, Flat Guide, Slicing Cutters, Sliced Mesh. На отдельной копии Apply только Sliced Mesh и посмотреть в Edit Mode. Проверить наличие лишних degree-2 вершин; отдельно Auto/Custom и Optimize ON/OFF, по возможности сохранить копии Prepared/Sliced/Cutters или минимальный .blend с исходным мешем и параметрами.
4. Перед работой с рабочим объектом вернуть Preview = Result; Apply диагностического режима никогда не делать на основном меше.

## Дополнительная проверка после кадра автора Slicing Cutters
На кадре 247 V / 393 E / 175 F против предыдущего Prepared 166 V / 312 E / 148 F: ровно 27 треугольников (81 новые вершины и ребро, 27 faces). Девять станций × три острова — вероятная интерпретация, не доказанная без авторского .blend. D08 intentionally per original island (R26). Высота и ширина действующего треугольника равны двум padded span, а не произвольному глобальному радиусу: A/B/C рассчитаны для полного перекрытия прямоугольника. Большая вершина вверху и мелкие triangles на других островах сами по себе не означают лишние пересечения. Не следует объединять per-island cutters в один глобальный Boolean.

Получен stepwise trace на Kenney window-white-detailed в точных Auto stations TEST 12, Blender 5.3.0 hash 02f0899d78e3. Ручная изоляция через native Mesh Island и последовательная материализация D08 даёт ровно 302 точки, те же позиции с округлением 1e-6, что публичный Sliced Mesh. Все семь лишних возникают на исходном острове 10 (8 points / 8 faces до первого реза), уже присутствуют в отфильтрованных выходах обеих native FLOAT операций до Join/Weld. У двух есть точное (в диагностическом 1e-5) пересечение с loop-triangle diagonal предыдущего source; для остальных пяти совпадение с данной tessellation не доказано. Таким образом Merge и финальная триангуляция не порождают эти точки. Не делать вывод, что внутренние диагонали объясняют все случаи.

Сравнили пять форм с сохранением исходного production path (edge capture, projection, marker-removal, merge и exact-X), на том же изолированном острове и тех же девяти станциях. Результат: действующий треугольник 7 extra / 69 vertices; right 8 / 70; flipped right 10 / 72; side apex 11 / 73; squat 10 / 72. Все 44 faces, 0 straddling faces. Данные доказывают, что форма влияет на численное поведение FLOAT, но формой из этих вариантов дефект не ликвидирован. Ни одна экспериментальная форма не подключена в продукт. Текущая формула остаётся неизменной.

`tests/blender_53_slicing_step_trace.py -- <trace.json>` сохраняет свидетельство по итерациям, `tests/blender_53_cutter_shape_diagnostic.py -- <trace.json> <shapes.json>` повторяет isolated comparison. Запуск только Blender 5.3.0. Evidence: `docs/diagnostics/cutter_step_trace_test12.json`, `docs/diagnostics/cutter_shape_compare_test12.json`. Следующий кандидат решения требует отдельной проверки точной lineage новых вершин в текущей плоскости и всех CORNER UV, seam/sharp, материал/нормали, исходные degree-2 вершины; глобальное dissolve, увеличение EPS или подмена solver не допускаются.

## Проверка изоляции островов после следующих кадров автора
Автор сообщил, что при удалении центральной исходной границы артефакт переносится, а при переключении на Edit Mode внешний вид становится корректнее. В стеке перед TEST 12 видны Selective Symmetry, Edge Prepare, Decimate, Edge Restore; данные меняются при удалении или перестановке этих модификаторов. Скриншоты Result имеют 414 или 426 points, Edit Mode — 236 исходных points; эти статистики не доказывают разницу вычисленного геометрического выхода, поскольку Edit Mode показывает статистику редактируемой сетки. При headless проверке простого входа D02 + Decimate 64→32 faces получали 23 points/32 faces и в Object, и в Edit Mode (в том числе при различном show_in_editmode). При отключении Decimate в Object Mode — 45 points/64 faces. Не доказано, что на авторском viewport именно Decimate пропускается: требуется сравнить один и тот же Prepared Mesh после upstream stack. На копии Apply только upstream modifiers, затем проверить тот же Sliced Mesh с Triangulate OFF, не сравнивать cage с финальными triangles.

Нативный `tests/blender_53_island_isolation.py` на точном TEST 12, Blender 5.3.0 02f0899d78e3: 8/8, в том числе совпадающие координаты отдельных мешей, 0.5e-6 BU расстояние (меньше R26), overlapping coplanar, пересекающиеся плоскости, соприкасающаяся граница, различные X lengths, соединение loose edge, общая индексная вершина. D02 убирает loose edge из selected surface и сохраняет в bypass. В каждом из первых семи случаев сравнивались native D08 canonical dispatch двух островов и два самостоятельных прохода на тех же фиксированных global stations. Совпали multisets points/edges, ориентированные циклы faces с FACE lineage/material/CORNER UV, actual cutter positions; сохранились два connected components и исходник. Только общая индексная вершина даёт один остров, как задано Mesh Island. На пересекающихся/совпадающих, но индексно раздельных мешах не происходит межостровного weld. Независимость доказана при фиксированном Cut Plan; добавление другого острова может изменить global Actual Bounds и mapping. D11 symmetries після D08 — отдельная стадия и не объясняет точки в Sliced Mesh. В предыдущем stepwise trace 7 extra получались на одном отдельно обрабатываемом острове.

`docs/diagnostics/island_isolation_test12.json`, `docs/diagnostics/edit_mode_input_test12.json`; алгоритм генератора и release assets не изменялись.

## Историческое A/B — автор сообщил, что Apply upstream stack не устраняет дефект

29.11.2026. На кадрах автора один TEST 12 после применения предыдущих модификаторов. Result при Triangulate ON и OFF сохраняет одинаковые 442 vertices; 1192→824 edges, 752→384 faces. Это исключает создание этих вершин финальной triangulation, но не даёт доступа к точному авторскому Prepared Mesh. По истории автор подтвердил идеальную нарезку на 3.9.0 Triangle Cutter 14.11.2026. Исходники 3.9.0, 4.0.9 rev2 и 5.1 получены из предыдущих материалов автора без модификации. 3.9.0 default CUT_PIPELINE=END_WELD: bounds исходного острова, две FLOAT Boolean на одном предыдущем результате, Join, следующая итерация без промежуточного weld/проекции/cleanup, единый island weld в конце (max(Epsilon*4, 1e-6)). 4.0.9 rev2 также использует end weld и дополнительное collapse cut collinear. 5.1 raw slicer оставляет разъединённые части для последующих стадий. TEST 12 — R26, weld только текущей плоскости на каждой итерации, дополненный коррекцией X новых boundary points, очисткой face-less и пересчётом bounds. Не считать старые исходники доказательством приемки текущего контракта.

**Нативный эксперимент**: Blender 5.3.0 02f0899d78e3, без изменений z_bend.py (sha256 5cb5706998042529ca40864148b70966fa588cb4a2617911fb4ca19a83878b60), тот же window_frame island 10 (8 vertices, 8 faces), девять неизменных станций из step trace. Независимый oracle исходных вершин + пересечений исходных рёбер: 62 уникальных точки (метрика наблюдения 1e-5, не изменение R26). Оригинальные legacy GN-группы подключены непосредственно к тому же острову и плану. Для текущего D08 добавлены только диагностические taps; в вариантах end weld применяется один Merge в конце, Selection по ближайшей фактической плоскости, Distance=1e-6, отдельно для этого острова. Не менялись формула triangle, порядок/solver Boolean, исходный mesh, Cut Plan. Динамические bounds следующих итераций могут зависеть от полученного меша. Исходный mesh не исправляется.

| Вариант | Vertices | Extra unique | Missing | Duplicate surface | Crossed faces |
|---|---:|---:|---:|---:|---:|
| TEST 12 | 69 | 7 | 0 | 0 | 0 |
| TEST 12 без X projection, weld каждый шаг | 65 | 3 | 0 | 0 | 0 |
| Raw FLOAT Join; weld в конце | 62 | 0 | 0 | 0 | 0 |
| Face filter; weld в конце | 62 | 0 | 0 | 0 | 0 |
| Face filter + loose cleanup; weld в конце | 62 | 0 | 0 | 0 | 0 |
| Face filter + loose cleanup + X projection; weld в конце | 62 | 0 | 0 | 0 | 0 |
| Оригинальный 3.9.0 END_WELD | 62 | 0 | 0 | 0 | 0 |
| Оригинальный 4.0.9 rev2 | 62 | 0 | 0 | 0 | 0 |
| Оригинальный 5.1 raw output (до дальнейшей обработки) | 116 | 0 | 0 | 54 | 0 |

Во всех 9 базовых прогонах 44 faces, площадь сохранена с относительной погрешностью < 3e-8; ни одной loose вершины/ребра. Сравнение projected/end против production изолирует перенос Merge из цикла: на исходном witness это устраняет все 7 extra при неизменной X projection, фильтрации, формуле резака и EPS. Предыдущая поитерационная трасса доказывает, что появление extra происходит уже в обеих raw FLOAT ветках следующего реза, а не в Merge и не D11. Две extra соответствуют пересечению внутренней loop-triangle diagonal, точная внутренняя причина остальных не доказана. Вариант no_projection/weld_each показывает отдельную чувствительность solver к координатам. Не приписывать все лишние точки одной внутренней диагонали и не считать изменение формы резака исчерпывающим исправлением.

**Sensitivity sweep**: те же физические вершины и станции при масштабе 0.1, 10, 100; также исходный масштаб со смещением всех координат на +10 или +100. В таблице extra/missing; только при scale 100 у cleaned end остаются 14 duplicate surface и 15 straddling face-plane pairs, у legacy 3.9 — 15 straddling pairs (несмотря на номинальные 62 vertices).

| Scale / offset | TEST 12 | Cleaned END_WELD | Projected END_WELD | 3.9.0 END_WELD |
|---|---:|---:|---:|---:|
| 0.1 / 0 | 7/0 | 3/0 | 3/0 | 9/0 |
| 1 / 0 | 7/0 | 0/0 | 0/0 | 0/0 |
| 10 / 0 | 0/0 | 0/0 | 0/0 | 0/0 |
| 100 / 0 | 10/0 | 0/0* | 0/0 | 0/0* |
| 1 / 10 | 8/0 | 9/0 | 9/0 | 4/0 |
| 1 / 100 | 10/10 | 0/0 | 0/0 | 0/0 |

* Непрошедшие topology/partition метрики несмотря на нулевой extra count. Координатная статистика относительно oracle предназначена для локальной диагностики, не заменяет полную проверку topology/lineage, UV/material, normals или seam/sharp, не проверяет корректность далеко от origin в произвольном масштабе. 29/29 запусков групп успешно вычислены — это НЕ 29 PASS приемки.

Вывод: перенос weld за Repeat с сохранением коррекции X — лучший первый кандидат для изолированной следующей пробы, но не универсальное решение: дефект ещё проявляется при 0.1 и +10. Старая схема 3.9.0 также имеет extra/straddling при изменённых координатах. R26 прямо требует промежуточный Merge, поэтому не изменён; изменение контракта требует согласования. Отдельно исследовать численную стабильность FLOAT и влияние текущих vs неизменных bounds / рабочего локального frame на оставшиеся extra; сохранять per-original-island, точные станции, порог 1e-6 и native UV/material. Не переносить глобальный weld, не добавлять dissolve/увеличенный EPS, не скрывать симптомы. Для авторской геометрии нужен Prepared Mesh до нарезки (можно один problematic island) + точный Cut Plan/settings. Никакого изменения релизной ветки, генератора или допуска к ручной проверке.

Повтор: `blender -b -t 4 --python-exit-code 1 --python tests/blender_53_historical_cut_compare.py -- <legacy_dir> docs/diagnostics/cutter_step_trace_test12.json <result.json> --sweep`. Исторические исходники (см. sha256 в JSON) предоставляются отдельно; не внесены в repo. Evidence: [historical_cut_compare_test12.json](diagnostics/historical_cut_compare_test12.json). 

## TEST 13 / G3-65: center-out end weld

Автор разрешил попробовать новую схему и подготовить новый TEST release. Реализация D08 X: immutable envelope исходного острова, тот же треугольник, те же FLOAT Difference/Intersect, удаление cutter faces + face-less remnants и projection X, partitions без промежуточной сварки. Единственный end weld по настоящим cut planes отдельно на каждом исходном island (EPS неизменен); после него независимая проверка каждой конечной грани против ближайшей к середине её X-interval плановой станции. Если станция лежит внутри интервала с EPS inset, выход невалиден. No-cut не изменяет вход. D10 Planar не изменён.

Первый кандидат (ascending) дал Auto 1 extra, Custom 9 extra; оставлять его как решение было нельзя. Сравнение 15 вариантов envelope и 30 вариантов order/shape/pad/forward archive: [envelope](diagnostics/results/test-13/envelope-comparison.json), [order](diagnostics/results/test-13/order-comparison.json). На обоих настоящих планах из корневого Flat Guide все девять center-out комбинаций (исходный, right, dyadic triangle × min padding .01/.02/.05) дали 0 extra, 0 missing; совпала площадь. Выбран центр→края с исходным triangle и padding .01 (не подгонять размер резака под модель). Две сравниваемые схемы используют один Cut Plan, а не новый оптимизатор. Ни одного fallback, solver switch, растворения или расширения EPS.

Публичный root Sliced Mesh Blender 5.3.0 (02f0899d78e3):
| Fixture | TEST 12 points / extra | TEST 13 points / extra |
|---|---:|---:|
| Window Auto | 302 / 7 | 295 / 0 |
| Window Custom | 337 / 6 | 331 / 0 |
| Wall Auto | 31 / 0 | 31 / 0 |
| Wall Custom | 37 / 0 | 37 / 0 |

Отдельный native A/B tests/blender_53_end_weld_regression.py на 23 одинаковых fixture/plan для каждой версии: 12/23 без наблюдаемых дефектов у TEST 13 против 6/23 TEST 12; total extra 95 vs 230, missing 45 vs 78 (coordinate oracle 1e-5 или scale*3e-7 диагностически; actual weld 1e-6). Два точных window plans — PASS с marked UV per-corner, FACE parent/material, source EDGE markers/Seam/Sharp, area, no missing/crossing/loose. Пользовательская сцена не предоставлена. Остальные 11/23 — открытые наблюдения, не удалось сертифицировать (например 8/12 равномерно расположенных cuts и +100 BU). У отдельных settings с 6/8/10/12 cuts количество extra выросло, так что это экспериментальный targeted improvement, не универсальное исправление. Не скрывать этот факт. [Нативный A/B](diagnostics/results/test-13/end-weld-ab.json) · [Публичные планы](diagnostics/results/test-13/slicing-assets.json) · [Production one-cut 42/42](diagnostics/results/test-13/production-cuts.json) · [Original-island isolation 8/8](diagnostics/results/test-13/island-isolation.json). 

Повтор A/B с точным baseline из commit 47b37ce1034192206d6c3f2cb101171bdd79c293:
    blender -b --python-exit-code 1 --python tests/blender_53_end_weld_regression.py -- result.json /path/to/test12-z_bend.py

## Support Edge dissolve

29.11.2026, автор: чистый вход проходит TEST 13; upstream stack SS_Window → Z Edge Prepare → Decimate (Planar) → Z Edge Restore → Z-Bend даёт паразитные вершины, при отключении растворителя они исчезают. Дополнительный Triangulate после Slicing Cutters показывает разбиение **подготовленного исходника вместе с резаками**, а не внутреннего Boolean output. После Sliced Mesh Triangulate не добавляет вершин — лишь рёбра; показанные диагонали не обязательно тождественны Boolean FLOAT tessellation.

Воспроизведена историческая схема атрибутов: сохранить sharp_edge/uv_seam, sharp_edge = NOT support_edge, native Planar Decimate angle limit 0.1°, Delimit Sharp, вернуть sharp/UV seam на сохранившихся рёбрах и удалить временные атрибуты. Это не восстановление исходной топологии. Данный тест использует настоящую операцию Blender, имитирует записи атрибутов; оригинальные node groups и .blend автора не предоставлены. Оконная fixture (52 points, 34 faces) действительным source-X D08 на двух корневых планах даёт:

| Маска растворения | Prepared faces | Extra Auto / Custom | Из них совпадают с пересечениями входных loop-triangle diagonals |
|---|---:|---:|---:|
| Original | 34 | 0 / 0 | 0 / 0 |
| shared_5_0 (2 edges) | 32 | 8 / 9 | 4 / 5 |
| shared_2_1 | 19 | 16 / 21 | 10 / 13 |
| all_shared_near_planar | 13 | 8 / 12 | 5 / 8 |

Нативные 32 оконных cases + 40 синтетических cases (20 пар) в [report](diagnostics/results/test-13/support-dissolve.json). В синтетике при объединении 6 квадов получается n-gon, симметричные координаты не гарантируют зеркальные loop triangles: наблюдались 7 из 11 unmatched reflected diagonals даже на симметричной геометрии; при малой складке допустимый 0.1° может объединять нестрого копланарные грани. Синтетические случаи не дали лишних точек; не каждый n-gon вызывает дефект, и совпадения с loop diagonals объясняют часть extra, но не доказывают точный механизм каждого Boolean. Дефект на чистом исходнике и stress cases не исключён; точную сцену можно проверить только с .blend до Z-Bend.

Не растворять Support Edges до Z-Bend, если вход после этой операции воспроизводит артефакт. Не добавлять глобальную предварительную Triangulate/dissolve: новые authored diagonals сами могут пересекать станции. Возможное post-bend растворение — самостоятельная задача с маской исходных support edges, сохранением новых станций, UV, seam/sharp, материалов, геометрии. Никакого такого изменения в pre.4.

Reproduce: `blender -b -t 2 --python-exit-code 1 --python tests/blender_53_support_dissolve_interaction.py -- report.json`. Диагностика измеряет, не сертифицирует совместимость. Исходник TEST 13 SHA-256 3130c6afe5ae53c8ab2810c710b5f5a21d8915d753637075c70fe61243581ead.

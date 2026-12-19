# Каталог функций Z-Bend

> В [Z-Bend 1.4](LOCAL_TRANSIT_1_4.md) изменения R45 затрагивают F61 и F66.

25.11.2026 · Каталог исторических и текущих функций с постоянными ID. Статус каждой функции указан в описании; действующий сводный контракт — [REQUIREMENTS.md](REQUIREMENTS.md), очередь согласования — [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md). ID не являются именами UI, исторические значения не являются новыми defaults.

## 1. Вход, ориентация, позиционирование

| ID | Функция | Историческое назначение |
|---|---|---|
| F01 | Bend Axis X/Y/Z | Локальная ось вращения (R30), default Z; перевод в каноническое пространство. |
| F02 | Bend Plane / Depth Vector | Отдельный пользовательский параметр поворота плоскости отклонен автором. Ориентация через Bend Axis, Angle, Invert Bend; R30: X=(+Z,+Y,-X), Y=(+X,+Z,-Y), Z=(+X,+Y,+Z), положительный Angle от Length к Depth. |
| F03 | Invert Bend | R22/122 C: независимое отражение bent result вдоль local Length, не смена знака Angle; 4 квадранта на ось, 12 всего. |
| F04 | Mirror Input | Утверждены три независимых Boolean X/Y/Z; отражение выбранного mesh относительно Object Origin до bounds, после отражения Flip Faces только при нечетном числе активных осей (1 или 3). |
| F05 | Mirror Output | Окончательно исключен (32Г). |
| F06 | Auto/Custom Bounds, Min/Max | Единая design-коробка для разных модулей; не обрезает меш. Custom Min/Max в рабочем локальном пространстве после Mirror/оси; Auto fit по Actual, Custom fit по Design; хвосты не обрезать (51–52 A). |
| F07 | Show Bounds | R31: отдельный Boolean в Bounds, OFF; исходный mesh + единственный каркас активных Design Bounds, только viewport. Выключить перед Apply. |
| F08 | Origin Anchor | Размещение результата относительно origin: Start/Center/End/Corner. |
| F09 | Mesh Offset | Финальная локальная трансляция, независимая от mapping. |
| F10 | Curve Depth / Depth Origin | Curve Depth утвержден: позволяет сместить опорную линию по глубине и менять форму изгиба (в т.ч. расширять профиль). Утверждены default 0, положительный знак расширяет профиль, отрицательный сужает; точные формулы открыты. 45 A: действует в обоих Bend Mode; точная формула открыта. |
| F11 | Reference Depth | Опорный слой для длины/Offset Bend. Ранее ручной, в 5.0 автоматический из Design Bounds. 46 A: reference depth=0 от Object Origin, не центр Design Bounds. |
| F12 | Realize Instances | Утвержден опциональный boolean switch в Advanced в конце интерфейса; default OFF; ON до FACE selection и bounds; OFF сохраняет нереализованные instances неизмененными. |

## 2. Изгиб и форма

| ID | Функция | Историческое назначение |
|---|---|---|
| F13 | Angle | Знаковый угол -180..180° (R25); основной случай 90°, abs(Angle)>120° не рекомендован. |
| F14 | Bend Mode | Оба режима утверждены, default Offset Bend. 43 A: Offset Bend через пересечение смещенных линий; 44 B: Uniform Fillet через центральную guide и перенос сечений. Точное различие открыто. |
| F15 | Length Before / After | Утвержден ручной Vector 2D; Y=0 наследует X. Без автоматического расчета из Bounds. Length включает Setback, измеряется от Corner до внешнего конца (41А). |
| F16 | Size Mode: Setback | Утвержден; парные отступы от виртуального угла, не превышают соответствующий Length. При включенной обработке краев, достижении конца и N>=3 крайний сегмент выровнен с плечом, переход к дуге плавный. При N<=2 выравнивание сегментов не применяется; опциональное сохранение симметрии при clamp утверждено (F64). |
| F17 | Size Mode: Radius | R49. Один радиус R. Оба отступа S=R*tan(abs(Angle)/2). Profile доступен. |
| F18 | Size Mode: Straight Length | Утвержден; парные длины прямых плеч. Straight Length = Length - Setback. Не путать с Straight Margins. |
| F19 | Symmetric | Отдельный toggle заменен общим правилом Vector 2D: Y=0 наследует X, иначе независимое значение. |
| F20 | Profile | Утверждена собственная шкала -1..1: 0 плоская фаска, ±.5 круговая дуга при симметричных отступах, ±1 острый профиль. Знак — направление выпуклости; 42А: отражать положительный профиль относительно хорды после асимметрии. 42А.1: приоритет стыковки над строгим отражением, минимизировать искажение симметрии. |
| F21 | Segments | N>=1; N=1 flat, N=2 sharp допустим, N>=3 равные chords кроме ±1 и согласованных исключений. Optimize Cuts опционален; no Align Segments after R22. |
| F22 | Offset Clearance | Исторический запас от коллапса внутреннего слоя. Не наследовать автоматическую коррекцию. 47 A: не ограничивать скрыто, фактический результат и предупреждение при определимой операции; guards отложены. |

## 3. Соответствие исходной геометрии направляющей

| ID | Функция | Историческое назначение |
|---|---|---|
| F23 | Stretching | Оба режима утверждены, default ON. OFF — исходная суммарная длина на reference guide; Manual Mapping может локально растягивать/сжимать. |
| F24 | Manual Mapping | Утвержден для обоих режимов Stretching; OFF сохраняет суммарную длину, допускает локальное перераспределение (15В). Прежние версии выключали в OFF. |
| F25 | Manual Bend Width | Ширина исходной полосы, отводимой под изгиб; не радиус/размер дуги. |
| F26 | Allocation Bias | Баланс остатка исходной длины между плечами. |
| F27 | Guide Alignment Point | Все пять точек утверждены; активны при OFF и ON + Custom Length, в обычном ON не действуют. |
| F28 | Source Alignment Point | Дополнительные source anchors отложены; исходная опора Object Origin. |
| F29 | Placement Offset | Утвержден при OFF и ON + Custom Length; в обычном ON не действует; знак еще открыт. 56 A: положительный offset к Guide End. |
| F30 | Freeze Start / End | Утверждены независимые toggles и парный Vector 2D; Freeze допустим по всей области, включая арку; сохраняет продольную длину, не обеспечивает прямолинейность. При конфликте пропорционально ограничивать обе стороны. 57 A: Freeze приоритетнее Manual Mapping, 1:1 на опорной линии. |
| F31 | Snap Freeze | Один общий переключатель для Start/End; позиции из Finalized Flat Guide; общий Snap Rule. |
| F32 | Straight Start / End Margin | R33/Q139 A: независимая пара Distance от внешних концов, минимум итогового reference shoulder; 0/ниже естественной длины — без изменения, включая Snap. `L_margin=max(0,Distance-L_old)`, далее резерв 0.02 BU, пропорциональный clamp и Snap. Касательная внутреннего сохраненного сегмента; Mapping пересчитывается по новой guide; ненужные коллинеарные cuts исключаются. |
| F33 | Snap Straights | Утвержден один общий переключатель для Start/End; позиции из Finalized Flat Guide. |
| F34 | Snap Rule | Один глобальный Previous / Nearest / Next; Previous уменьшает, Next увеличивает запрошенное расстояние для обеих сторон. 36Б: исключать недопустимые точки, при выходе за предел — последняя допустимая. 38В: при отсутствии кандидата в выбранном направлении использовать последнюю допустимую точку в обратном направлении. 38Г: при конфликте после пропорционального ограничения отступать к допустимым точкам, максимально сохраняя пропорции и симметрию при симметричной сетке. 38В.1: при отсутствии всех кандидатов оставить ограниченную величину без Snap; при равном расстоянии Nearest выбрать меньшую. Точная метрика совместного выбора и равенство пар открыты. |
| F35 | Snap Source | Только Finalized Flat Guide; не вычислять независимые позиции базовых разрезов. |
| F36 | Straight Snap Selection / Cut Index | Выбор по индексу исключен. Остаются расстояние и Snap. |
| F37 | Fit Policy | Auto Fit / Strict / Extend Arms. Старые политики увеличивали плечи или ограничивали Freeze; в 5.0 не наследовались. |
| F38 | Minimum unfrozen reserve | Утвержден запас 0.02 BU для ограничения суммарного Freeze относительно min(sourceLength,targetLength); не EPS. Не наследовать 0.001 автоматически. |

## 4. Нарезка, поддерживающие ребра и результат

| ID | Функция | Историческое назначение |
|---|---|---|
| F39 | Support Start / End | Независимые switches и парный Vector 2D Gap; дополнительное ребро у соответствующей границы изгиба. |
| F40 | Support Placement | Оба режима утверждены. Follow Profile — cut до deform; Planar (default) — плоское сечение после deform тем же Triangle Slicer. 61 A: Planar перпендикулярна направлению соответствующего плеча. |
| F41 | Support Gap | Парный Vector 2D; Y=0 наследует X, side switches определяют активность. 59 A: gap от актуальной границы изгиба к плечу; 60 D — невозможный/нулевой gap. |
| F42 | Support Gap Origin | Только Reference Guide. Mesh Boundary и отдельное меню исключены. |
| F43 | Extra Cuts | Исключено полностью R22/130 C; исторический ID сохранен. |
| F44 | Geometry Tolerance | Исторический адаптивный критерий не нужен; Extra Cuts исключены R22. |
| F45 | Triangulate | Опционально; default OFF (интерпретация 25Б из сообщения автора). После Planar Supports. |
| F46 | Triangulation Method | Утверждены Beauty / Symmetric / Symmetric Alternate; default Symmetric (интерпретация 25Б). 65 A: OFF/Symmetric явно подтверждено. |
| F47 | Triangulation Scope | Утверждено All Faces, без меню выбора области. |
| F48 | Cutter Padding / Envelope | Утвержден Mesh Circle(3), N-Gon, FLOAT, запас max(2% максимального поперечного размера, 0.01 BU). Все углы Cutter Envelope должны находиться внутри треугольника. |
| F49 | Cleanup generated geometry | Удалять только доказанные фрагменты cutter; не исправлять пользовательскую топологию. Точная идентификация открыта. 62 A: только доказанные cutter faces, проверить критерии в Blender; при неоднозначности диагностировать. |
| F50 | Merge / per-island | R26: отдельный исходный остров, один Merge by Distance внутри Repeat после Join, только вершины текущей плоскости, EPS=1e-6. Без парного seam matching/пакетов; FACE cutter provenance отдельно. |
| F51 | Loose geometry | Loose vertices/edges без faces сохраняются неизмененными и исключаются из bounds (37Б). |
| F52 | Validation / failure policy | Best effort: завершать вычисление, не скрывать плохой результат, не возвращать raw fallback, не менять solver, не исправлять пользовательскую топологию. Только необходимые guards от заранее определимых опасных операций; конкретика открыта. |

## 5. UX, диагностика и сборка

| ID | Функция | Историческое назначение |
|---|---|---|
| F53 | Debug View / Show Diagnostics | Краткие текстовые статусы внизу, точки направляющих вместо трубок, эффективные значения; developer-only. |
| F54 | Temporary Attributes | Зарезервированный префикс Z_Bend_; примечание в модификаторе; Remove Named Attribute Pattern Z_Bend_* только для обработанной ветки. 67 C: финальная очистка; точная позиция относительно Group Output/Join/Preview требует уточнения, False неизменна. |
| F55 | Preview | Result / Bent Guide / Finalized Flat Guide / Prepared Mesh / Sliced Mesh, одно меню Advanced (R31; Bounds отдельно F07). Guides: mesh + Mesh to Points + Join, регулируемый размер точек. 68–69 A: Result default; Preview является выходом и может попасть в Render/Apply, предупреждать. |
| F56 | Conditional controls | Неактивные параметры скрываются/отключаются без потери пользовательских значений. Панели по рабочим сценариям, а не внутреннему порядку. 70 A: скрывать неактивные параметры без потери значений. |
| F57 | Generator layout | Semantic groups, frames, straight buses, local inputs, Bundles; Z Node Director как возможная независимая библиотека. 71 D: layout/Bundles/зависимость отложены; возможный оркестратор — отдельный addon/repo (73 C). |
| F58 | Install lifecycle | Новая независимая группа на запуск против старого upgrade/reuse; формат доставки и миграция открыты. 72 A: каждый запуск новая группа, без auto upgrade. 73 C: поставка только Python script. |
| F59 | Progress / build failure | Видимый прогресс сборки, ясное сообщение об ошибке; старые 5-минутные rollback механизмы layout отдельно от GN runtime. |

## 6. Исторические функции, исключенные текущим геометрическим контрактом

- UV Mode Preserve/Longitudinal Density с собственными UV restore nodes, UV Map, UV Strength, UV Anchor, UV density/gradient/chart analysis, UV Preview/Apply инструменты.
- Прямое чтение, восстановление или назначение material indices отдельным алгоритмом.
- Exact box-cell cutter, замкнутая призма вместо утвержденной плоской треугольной грани; Points + Convex Hull вместо исторически выбранного Mesh Circle(3).
- Автоматический перенос старого кода, старой структуры или safety systems. Исторические решения не являются текущими требованиями.

## 6.1. Новая утвержденная функция

| ID | Функция | Статус |
|---|---|---|
| F60 | Custom Mesh Length | Утверждена опциональная ручная целевая длина при Stretching ON; Alignment/Placement Offset активны. При выходе за guide продолжать прямые плечи без обрезки. UI и формула открыты. |

| F61 | Selective | Первый Boolean field после Geometry, FACE mask default True. Только True участвует во всех расчетах и обработке. False неизменна, Join без автоматического Merge; вся маска False — возврат исходного входа без вычислений. Loose geometry неизменна и исключена из bounds. |
| F62 | Snap to Extra Cuts | Исключено вместе с Extra Cuts (R22/130 C). |
| F63 | Optimize Cuts | R22/125 B: ON/OFF сохранен, default ON. Удалять строго redundant base stations без обязательных ролей/изменения функции, при OFF сохранять разрешение. Dedup обязательна. |
| F64 | Preserve Symmetry | R22/123 A: auto symmetric clamp для равных effective setback; отдельного toggle нет. |
| F65 | End Alignment | R22/124 A: automatic Natural / Align Faces; no menus, no Align Segments/ears. |

## 6.2. Подтвержденный архитектурный принцип

Finalized Flat Guide — единственный источник координат основной нарезки. После расчета итоговой длины и mapping, mesh и направляющая находятся в едином пространстве. Сохранять соответствие сегментов Bent Guide; не строить независимый план базовых cuts. См. ARCHITECTURE A.6.

Ответы 15В и 19А–19В повторно подтверждены автором, см. ARCHITECTURE A.7. Пробел закрыт по смыслу.

## 7. Открытые вопросы (согласование по AGENTS.md обязательно до реализации)

- Q01. Рабочие оси X=Length, Y=Depth, Z=Height, восстановление исходного смещения и отсутствие отдельного поворота плоскости подтверждены. 40А–Б: Blender 5.3 minimum и таблица осей утверждены. Открыто: точное обратимое техническое преобразование и тест round-trip. Вопрос 5 закрыт по размещению: Object Origin — начало guide по умолчанию; сохранять signed X/Y/Z, не центрировать по bounds; отдельные source anchors отложены. См. ARCHITECTURE A.3.
- Q02. Утверждено: 5 исходных точек (Guide Start, Bend Start, Corner, Bend End, Guide End), Bevel центральной вершины с сохранением краев. 42А: отражение по хорде утверждено. 41В: нулевые плечи допустимы, крайние сегменты выравнивать только при включенной опции; N>=3: равные длины кроме ±1, плавные крайние сегменты; N<=2 не выравнивать сегменты, не повышать N. Приоритет стыковки утвержден. 41В.4: при несовместимости допустимы неравные длины, N не увеличивать. Режимы F65 утверждены, открыт точный Bevel и плавное распределение направлений. Считать направляющую единственным источником метрики.
- Q03. Утверждены Mesh Circle(3) + FLOAT, запас покрытия 2%/0.01 BU, поостровная обработка и Merge только текущей плоскости внутри Repeat, EPS=1e-6. Открыта точная очистка cutter и проверка близких исходных вершин; внутреннюю точность solver EPS не переопределяет.
- Q04. Design Bounds / Actual Bounds / Cutter Envelope подтверждены. Утверждено: выход по Y/Z расширяет только Cutter Envelope; по X — продолжение соответствующих прямых плеч без обрезки. Открыто: Preview, предупреждения и детали mapping хвостов.
- Q05. Утверждены все три Size Mode, ручные парные Length Before/After, асимметрия фаски, собственная шкала Profile, оба Bend Mode (default Offset Bend), знак Curve Depth. 41А–Б: Length/Radius семантика утверждена; 41В/42А–Б: основные правила крайних сегментов, отражения, минимум Segments утверждены. F63–F65: интерфейс и взаимодействие утверждены; открыты точный Bevel-алгоритм, плавное выравнивание и Offset Clearance. Общее правило парных параметров см. ARCHITECTURE A.4.
- Q06. Утверждены оба Stretching (default ON), Manual Mapping в обоих, Freeze во всей области и пропорциональный clamp max(min(sourceLength,targetLength) - 0.02, 0). Утверждено локальное перераспределение при OFF при сохранении суммарной длины. Открыты: точная математическая метрика Freeze в арке, формула распределения после Freeze. Утверждено разделение: Freeze сохраняет длину, Straight Margins — прямолинейность.
- Q07. Утверждены tangent Straight Margins, направление внутреннего сегмента (26Б), L_new=L_old+L_margin, резерв 0.02, глобальный Previous/Nearest/Next, отдельные общие Snap toggles, отказ от индексов. Mapping по новой guide и правило необходимых cuts утверждены (O01 закрыт). 36Б: фильтрация недопустимых точек утверждена. 38В: сохранять Snap при наличии допустимого кандидата. 38Г: пропорциональное ограничение и отступ к допустимым точкам с сохранением пропорций и симметрии утверждены. 38А/38А.1: порядок Snap/финализации утвержден. 38В.1: отсутствие всех кандидатов — ограниченная величина без Snap; Nearest при равенстве — меньшая. Открыта точная метрика совместного выбора и равенство пар.
- Q08. Пять guide anchors и Placement Offset утверждены при OFF и ON + Custom Length; в обычном ON fit всего mesh на guide. Custom Mesh Length утверждена; при выходе за guide продолжать плечи. Открыты порядок mapping, ограничения вырожденных интервалов, взаимодействие с bounds и знак Offset. Source anchors отложены. Curve Depth утвержден, точные формулы открыты.
- Q09. Утверждены оба Support Placement (default Planar), повторный вызов Triangle Slicer после deform для Planar, только Reference Guide и парные gaps. Открыты точные плоскости сечения, поведение невозможного support.
- Q10. Утверждены равномерные Extra Cuts после Straight Margins только внутри guide и на деформируемых участках, все три метода Triangulate и All Faces; default OFF/Symmetric (25Б интерпретировано из контекста). 39А: область изгиба и растянутые/сжатые плечи, без недеформируемых прямых. 39А.1: критерий фактической деформации утвержден, включая OFF + Manual Mapping. 38А.1: предварительные кандидаты → Freeze → фильтрация Extra Cuts утверждены. Открыт алгоритм симметричных диагоналей.
- Q11. Утверждены Selective, разъединение True/False без weld, пустая selection возвращает вход, best effort, зарезервированный namespace Z_Bend_* с примечанием. Loose geometry и Realize Instances default OFF/порядок утверждены. Открыты минимальные guards и другие неподдерживаемые компоненты.
- Q12. Утверждены Mirror Input X/Y/Z до bounds, без Mirror Output, 6 Preview modes в Advanced с mesh + points и регулируемым размером. Открыты UI layout, Preview defaults/Render/Apply, Debug, Z Node Director, lifecycle, формат поставки, версия и лицензия.

Источники: предыдущие чаты, ZBend_3.3.1_RE.md (§6), ZBend_4.0.9_RE.md, сравнительный анализ 3.3.1/4.0.9, FINAL-R4 (§2, §10), аудит 5.0 и опыт 5.1. Полнота ограничена доступной историей и сохраненными документами.

## Раунд 18
Актуальные решения: REQUIREMENTS R14. Отложенные 48/53/55/58/60/63/64/66/71 и технические контракты: [REMAINING_POOL](REMAINING_POOL.md). Исторические Q01–Q12 выше не отменяют R14.

## Уточнения раунда 19 (приоритет над ранними строками)
- F10/F11: Curve Depth — R15/80 A: d=y-sign(Angle_eff)*CurveDepth, включая плечи, без действия при Angle=0; reference = исходная нулевая глубина. 
- F14: 79 A с поправкой и 81: оба режима совпадают на остром угле; Offset Bend — веерная арка, Uniform Fillet — равномерно вдоль биссектрисы, сохранять толщину через нормали/биссекторную компенсацию. [Авторский рисунок](images/round19-bend-modes.png); нормализованная биссектриса без компенсации не утверждена, точная формула 84/M03. 
- F20/F21 и Bent Guide: 76–78 A: Mesh Bevel как первый кандидат, независимые эталоны Profile 0/.5/1, интерполяция и асимметрия/отражение; равные фактические длины ребер при N>=3 кроме ±1, прежние исключения. Формулы в R15, M02 не закрыт.
- F63–F65: прежние требования Optimize Cuts/Preserve Symmetry/End Alignment остаются. 82: технические coincident guide points и близкие точки будущих cuts объединяются при 1e-5 BU; не распространять на меш; правило выбора 85. 81: торцы через нормали/биссекторную компенсацию, точная формула открыта.
- Guards: 83 A различает определенный коллапс (видимый результат) и неопределенную операцию (не исполнять). Пороги и диагностика 66/M09 открыты.

## Уточнения раунда 20 (R16; приоритет над ранними строками)
- F14: [визуальный эталон двух режимов](images/round20-bend-modes.svg) утвержден автором, M03 — generalized формула.
- Bounds: 86 A упорядочивать Min/Max внутри; 87 с поправкой добавлять минимальный effective bounds при нулевой оси (94), не менять Actual geometry.
- F25: относительная поправка ширины изгиба, 0% нейтрально, +30% = 1.3x, -40%=0.6x; база/Freeze 95. F26: 91 A пропорциональный нейтральный Bias, диапазон -1..1. 
- Fit/Placement 88–89 A: Auto Length весь расчетный интервал на guide; OFF/Custom Length source origin на anchor+offset. 93 A по пропуску: 1:1 tails и Freeze от расчетных границ.
- Snap: 85 A dedup 1e-5 с приоритетом и semantic tags; 92 опция приоритета пропорций/расстояний, 96 интерфейс/default, M05.

## Уточнения раунда 21 (R17; приоритет над прежними строками)
- Bounds: 94 A — effective span 1e-4 BU симметрично при нулевом размере, Actual/input не менять.
- F25: 95 A, W_auto после Freeze до Bias, процент signed, 0 neutral, -100% физический минимум, -80/+100 демонстрационные значения, не hard UI limits; feasible clamp после запроса.
- Snap: 96 О (104), опциональность 92 сохраняется, default и интерфейс не приняты.
- F39–F42: 97 B — gap clamp к ближайшему допустимому положению на reference-плече, gap=0 использует край арки; точные позиции M06.
- F50 и Slicer: 98–99 A, provenance FACE, соединение только доказанных соответствующих seam-vertices на текущей плоскости per island; историческая маркировка подтверждается архивным описанием, но текущий solver не проверен.
- F45–F47: 100 A / 101 B с уточнением — симметрично триангулировать реально зеркальные пары faces (включая n-gons при допустимой схеме), прочие Beauty; центральный self-symmetric face и matching уточнить 105–106/M08. Не добавлять вершины по 100 A.
- Guards: 102–103 A, явно диагностированное последнее валидное промежуточное состояние (или пустая selected ветка); не raw fallback; реальные лимиты после fixtures. 

## Уточнения раунда 22 (R18)
- F45–F47: 105/106 A: зеркальные pairs по source/prepared plane + конечное соответствие, центральный face без новых вершин, Beauty если зеркальная диагональ невозможна. M08.
- Finish: 107 A, cleanup выбранного Result/Preview перед Join/Group Output, bypass неизменен.
- Snap 96/104 О, автор запросил схему. 92 опциональность сохраняется, default не утвержден.
- 108–110 A с авторскими уточнениями: typed canonical Bundles, semantic group/frame, именованные/цветовые nodes, per-output routing registry, локальные Group Input, collapse + repack, встроенный mini-orchestrator, Info report и сохранение диагностического modifier при ошибке. [GN_LAYOUT](GN_LAYOUT.md).

## Уточнения R19
- F31/F33–F35: 96/104 A, Snap Priority Proportions (default)/Distance; равная суммарная ошибка Distance — приоритет длинного плеча, при равенстве плеч Proportions. M05 точные допуски.
- F57: адаптивная семантическая декомпозиция, N/L только метрики; oversized Frame → Group + внутренние смысловые Frames/Groups; GN_LAYOUT. Интерфейсный проект SOCKET_MANIFEST, раунд 23 не утвержден.

## Уточнения R20
- F13–F21: начальная форма 90°, 8 segments, Length(1.5,0), Setback(.5,0), Offset Bend; Profile +.5 по непротиворечащей рекомендации. Radius/straight defaults согласовать 116.
- F06/F23/F60: пробный Auto/Custom menus; при неудобстве вернуться к Boolean toggles. F31–F43/F55: defaults 114 A, UI scope 115 A. См. SOCKET_MANIFEST. [MATH_CONTRACTS](MATH_CONTRACTS.md), [BUNDLE_CONTRACTS](BUNDLE_CONTRACTS.md), [VALIDATION_PLAN](VALIDATION_PLAN.md) — проекты, не проверенные реализации.

## Уточнения R21
116 A — defaults трех Size Modes дают одну стартовую геометрию (F13–F21, SOCKET_MANIFEST). 117 A — приоритет anchor/длины/Freeze 1:1 над Manual Width/Bias (F23–F36). 118 A — Uniform Fillet: общий miter-перенос арки, линейный переход к нормальному сечению на прямых плечах; полный setback/Align по R21 (F14). 119 A — прочие Geometry компоненты passthrough, Realize до обработки mesh. 120 A — четырехуровневая приемка (VALIDATION_PLAN). 121 A — прямой внешний хвост 1:1 от точки выхода по касательной, не продолжать арку за custom bounds (Mapping). Все П; вычислительные реализации не проверены. [MATH_AUDIT_01](MATH_AUDIT_01.md).

## Уточнения R22 (приоритет над историей)
122 C Invert independent (F03); 123–124 auto symmetry/end alignment (F64–65), 125 B Optimize Cuts сохранен (F63); F23/F60 единое Length Mode Fit Guide / Original Length / Custom Length, Manual toggle сохранен; Freeze/Margins independent zero distances; F31/F33–F35 единый Distance-first ranking; F43/F62 удалены (130 C), обязательные cuts сохранены; 131 joint placement solver with explicit no-snap diagnostic; F45–F47 все три triangulation modes, supports оба вида. 41 logical sockets. [R22](REQUIREMENTS.md), [MATH_AUDIT_02](MATH_AUDIT_02.md).

## Уточнение R23
F14/F20: 134 A, при асимметричном отраженном остром Profile=-1 Offset и Uniform могут отличаться. Не создавать отдельную ветку точно при -1. Симметричный sharp example сохраняется. П, [R23](REQUIREMENTS.md), [MATH_AUDIT_04](MATH_AUDIT_04.md).

## Уточнение R24
F23/F29–F36: 135 A, preserve Manual within best direction/applicable symmetry tier before Distance; only additional toward-neutral correction if no compatible preserved candidate in that tier. Existing controls unchanged, no new socket. П, [R24](REQUIREMENTS.md).

## R25 — F13/F40
Angle диапазон от -180° до +180° включительно; |Angle|>120° не рекомендован, не блокировать и не вводить специальную защиту/коррекцию для этой зоны. F40 Planar scope high-angle risk не требует обязательной отдельной ветви. Общие finite/undefined guards продолжают действовать. П, прямое уточнение автора.

## R26 — F50
Один Merge by Distance на текущей плоскости после Join внутри каждого cut Repeat per-original-island, EPS 1e-6 BU. Дополнительный seam correspondence/grouper/пакеты отвергнуты автором. Допустимо слияние разных близких исходных вершин внутри области отбора в этом допуске. FACE cutter provenance остается отдельным обязательным условием очистки. П.

## Audit 08 — F46 (статус, не утвержденное изменение)
Symmetric Alternate сохранен (132 B). Доказано наличие conforming strips с несовместимой чётностью даже при правильной зеркальной геометрии. Q136 О; поведение infeasible component ещё требует ответа, базовые Beauty/Symmetric/центральный face и default без изменений. [MATH_AUDIT_08](MATH_AUDIT_08.md).

## R27 — F46
136 A (П). Symmetric Alternate: строгая общая фаза на согласуемых компонентах; обычный Symmetric + диагностика только для несогласуемого компонента. Независимые компоненты, Beauty, self-pair, тумблер, меню и default Symmetric сохраняются. Реальный алгоритм M08 еще не завершен.

## Audit 09 — Manual Mapping / Snap (статус)
F25 Bend Width и Allocation Bias, Snap без новых controls или изменения R24. Проверка generic event rank over compatible domains выполнена; Q137 О о выборе необходимой коррекции Width/Bias при фиксированных Anchor/Freeze/Snap/Placement. [MATH_AUDIT_09](MATH_AUDIT_09.md).

## R28 — F25 / Manual Mapping
137 A (П): в необходимой дополнительной коррекции выбранного совместимого allocation приоритет эффективной ширины Bend Width, лишь затем Allocation Bias. R24 сохраняется; нет дополнительных UI inputs, изменения исходных значений или нарушения Anchor/Freeze. Точная реализация M04/M05 пока проектируется.

## Audit 10 — F25/F26, F34 (статус)
R28 Width-first fixed-q allocation tested in exact math model; F34 Q138 О (partial direction fallback), no elected new tie behavior. Input and all previously approved controls unchanged. [MATH_AUDIT_10](MATH_AUDIT_10.md).

## R29 — F31/F33/F34
138 A (П): Previous/Next — direction tier number of violated active snapped sides (0/1/2), Nearest=0. Then existing applicable symmetry/Manual preservation/Distance/ties. Inactive side never activated. No added input, fallback or priority menu.

## Audit 11 — Triangle Slicer (инженерный статус)
[MATH_AUDIT_11](MATH_AUDIT_11.md): source/cutter FACE lineage and native UV/material checks pass on sampled legacy FAST outputs; partition not universally valid, even when provenance and area pass. Target FLOAT/Join/Merge unverified. No feature change, no added controls, no change to R26.

## R25 reaffirmed — F13 Angle
Signed [-180°,180°] inclusive, default 90°, abs>120° not recommended; do not clamp to 179°. Exact endpoint math/guard distinction in [MATH_AUDIT_14](MATH_AUDIT_14.md). No new public control.

## G3-55 / TEST 06 — release candidate (28.11.2026)
F46 D11: G3-55/TEST 06: Bend Width UI range -100…+100%, step 0.1 если доступен в RNA target snapshot; без нового math clamp. D11: убрать angle==0 и обязательный global reflection certificate, использовать defined candidate plane и actual reciprocal source/final cycles, сравнение 1e-5 BU только для D11 (не Merge). Projected orientation checks для quad; общий допустимый diagonal mirror, при двух вариантах выбирать по канонической геометрической стороне, native Beauty quality и геометрический tie-break. Unmatched/ambiguous и невозможная зеркальная диагональ — ранее согласованный Beauty. Центральный quad без инвариантной диагонали — Beauty/geometric tie. Неразрешенный D11 не уничтожает корректный bent mesh: явно показывать untriangulated bend с предупреждением; не подменять Symmetric целиком Beauty и не возвращать исходный меш. D04–D10, R26, R30/R31 и текущий R07 не изменены.
F Straight Margins R07 unchanged pending Q139. Недостатки: парные n-gons с несовместимой native triangulation, некоторые tied-centroid/degenerate quad cases, Alternate strip roots/parity и общая численная приемка остаются открыты. Изменения TEST 06 еще не проверены в Blender. Existing host 18/18 + syntax; existing native root fixture теперь проверяет curved Symmetric, не запускалась. Это кандидат на первый полноценный релиз, а не опубликованный stable. Релиз после ручного подтверждения измененного Symmetric и Bend Width. Optimization — следующий этап после baseline.

## G3-56 / TEST 07 — visible result on failure (28.11.2026)
R32 (прямое уточнение R11): в обработанных ошибочных ситуациях публичный output должен показывать последний полный доступный результат. Не выдавать failed/partial topology как успех и не менять параметры или Boolean solver. Если D09 полностью построен, а пост-деформ Planar D10 не прошёл, вернуть полный D09 без Planar Supports; D11 при незавершённой triangulation — вернуть доступный bend до D11. Если полный bend получен быть не может (guide/mapping/cut/deform или Follow Profile preplan invalid), вывести точный raw Group Input со всеми атрибутами/компонентами; если standalone Preview невалиден — тоже raw input. Не скрывать причину: отдельные короткие сообщения с явно названным отображаемым результатом. Это применяется к публичному выходу (viewport/render/apply); Show Bounds unchanged. Перед Apply исправить предупреждение. Изменение не обещает предотвращение native crash, не создаёт фиктивную геометрию для пустого входа. Внутренние проверки и abort не отменены, вместо выдачи пустого Result переключается публичный выход. Предыдущий запрет скрывать ошибку fallback сохраняется.


## G3-58 / TEST 09 — Straight Margins от внешнего конца (28.11.2026)
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.
G3-58 / TEST 09: endpoint conversion перед существующим D06 clamp/Snap; 42 sockets, defaults (0,0), независимые стороны сохранены. Синтаксис PASS; host 19/19, включая новую scalar expression regression (8 примеров). Исторические внутренние arc-distance fixtures явно используют прежний внутренний контракт; добавлены 14 endpoint native trials и проверка public RNA/Preview, нативно не запускались. Blender 5.3.x manual acceptance pending. TEST 06–08 исправления сохранены; draft only.
[Implementation 58](IMPLEMENTATION_58.md).


## R40 — TEST22 / G3-74: Selective и утверждённая очистка (30.11.2026)
Прямое решение автора после ручного теста TEST20: версия жизнеспособна и приятна в работе; Cleanup Cut Vertices уже принят, не экспериментальная функция. ON по умолчанию, OFF сохраняет прежнюю неочищенную нарезку. Алгоритм, сокеты и защиты R36–R39 остаются неизменны. Цель ускорения — 16–32 мс на полном dirty evaluation, без потери качества. Final Position (Start/Center/End/Corner, Anchor Offset) применяется только к обработанной ветке Selective, включая её Bent Guide; FALSE-часть не участвует в расчёте Bounds/Anchor и возвращается без геометрического изменения. Join выполняется после позиционирования; пустая маска и прежняя политика обработки невалидных параметров сохраняются. Это заменяет ошибочную формулировку TEST11 о переносе всей смешанной маски. Два Z-Bend с независимыми Boolean FACE атрибутами Bend_1/Bend_2 должны допускать последовательную обработку в обоих порядках, не перемещая уже обработанный или исключённый остров. Не менять main, pre.5, TEST17 и опубликованный TEST20. Новый TEST22 — отдельный кандидат на базе TEST21, не разрешение публикации. [Реализация и проверка](TEST22_SELECTIVE_POSITION.md).

## R44 · Ветка 1.3

- F23, F30 и F31. Custom Mesh Length использует фактический Freeze из выбранного решения маппинга. Самостоятельный Snap Freeze сохранён.
- F66. Start / End Transit, Scale, Pivot, Cut Angle. Два независимых перехода по границам прямых участков. Блоки расположены в Thickness Compensation и не требуют отдельного Snap Zones. [Параметры F66](TRANSIT_1_3.md).

## R45 · Ветка 1.4

- F61. Invert Selective рядом с Selective меняет выбранную часть, сохраняя исходный атрибут. Для стека из двух модификаторов оставить Only Selective выключенным на обоих.
- F66. Thickness Compensation → Transit Mode. По умолчанию Automatic, Symmetric включён. Position задаёт долю доступного прямого плеча. При выключенной связи End Position управляет второй стороной. В Manual действуют пары параметров из Thickness Compensation → Manual Transit (R46). Коррекция масштаба и угла локальная в обоих режимах.

## R46 · F66

Панель Manual Transit вложена в Thickness Compensation. У Start Scale и End Scale рабочий диапазон мыши 50–150%, начальное значение 100%. Числовой ввод сохраняет более широкий диапазон. [Установка](LOCAL_TRANSIT_1_4.md).

## R47 · F66

В Automatic угол и масштаб свободного реза рассчитываются совместно и отдельно для каждого плеча. Symmetric по-прежнему связывает Position. При различии профиля, компенсации или доступной длины плеч итоговые углы и масштабы могут различаться. Параметры Manual сохранены. [Примеры и ограничения](LOCAL_TRANSIT_1_4.md).

## R48 · [Guide Mapping](GUIDE_MAPPING.md)

F67. Custom on Guide и независимые Cut Length / Final Length. F68. Общие вершины Snap Freeze и Straight, сохранение угла на границе.

## R49 · [Radius и Cut Length](GUIDE_MAPPING.md)

F17 использует одно поле Radius. Парные поля F16 и F18 сохранены. В F67 остался только Cut Length. Привязка F68 не меняется.

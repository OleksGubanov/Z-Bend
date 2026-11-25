# Каталог функций Z-Bend

25.11.2026 · Каталог исторических и текущих функций с постоянными ID. Статус каждой функции указан в описании; действующий сводный контракт — [REQUIREMENTS.md](REQUIREMENTS.md), очередь согласования — [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md). ID не являются именами UI, исторические значения не являются новыми defaults.

## 1. Вход, ориентация, позиционирование

| ID | Функция | Историческое назначение |
|---|---|---|
| F01 | Bend Axis X/Y/Z | Продольная ось исходного меша, перевод в каноническое пространство. |
| F02 | Bend Plane / Depth Vector | Отдельный пользовательский параметр поворота плоскости отклонен автором. Ориентация через Bend Axis, Angle, Invert Bend; внутренняя таблица осей еще открыта. |
| F03 | Invert Bend | Перевернуть сторону изгиба, не отражая сам входной меш. |
| F04 | Mirror Input | Утверждены три независимых Boolean X/Y/Z; отражение выбранного mesh относительно Object Origin до bounds, после отражения Flip Faces только при нечетном числе активных осей (1 или 3). |
| F05 | Mirror Output | Окончательно исключен (32Г). |
| F06 | Auto/Custom Bounds, Min/Max | Единая design-коробка для разных модулей; не обрезает меш. |
| F07 | Preview Bounds | Утвержден в общем меню Preview (33). Поведение Render/Apply еще согласовать. |
| F08 | Origin Anchor | Размещение результата относительно origin: Start/Center/End/Corner. |
| F09 | Mesh Offset | Финальная локальная трансляция, независимая от mapping. |
| F10 | Curve Depth / Depth Origin | Curve Depth утвержден: позволяет сместить опорную линию по глубине и менять форму изгиба (в т.ч. расширять профиль). Утверждены default 0, положительный знак расширяет профиль, отрицательный сужает; точные формулы открыты. |
| F11 | Reference Depth | Опорный слой для длины/Offset Bend. Ранее ручной, в 5.0 автоматический из Design Bounds. |
| F12 | Realize Instances | Утвержден опциональный boolean switch в Advanced в конце интерфейса; default OFF; ON до FACE selection и bounds; OFF сохраняет нереализованные instances неизмененными. |

## 2. Изгиб и форма

| ID | Функция | Историческое назначение |
|---|---|---|
| F13 | Angle | Знаковый угол -179..179°; основной случай 90°. |
| F14 | Bend Mode | Оба режима утверждены, default Offset Bend. Uniform Fillet — общий размер фаски по глубине; Offset Bend — параллельные смещенные профили. Точные формулы открыты. |
| F15 | Length Before / After | Утвержден ручной Vector 2D; Y=0 наследует X. Без автоматического расчета из Bounds. |
| F16 | Size Mode: Setback | Утвержден; парные отступы от виртуального угла. |
| F17 | Size Mode: Radius | Утвержден; асимметрия и некруговые профили требуют определения семантики радиуса. |
| F18 | Size Mode: Straight Length | Утвержден; парные длины прямых плеч. Не путать с Straight Margins. |
| F19 | Symmetric | Отдельный toggle заменен общим правилом Vector 2D: Y=0 наследует X, иначе независимое значение. |
| F20 | Profile | Утверждена собственная шкала -1..1: 0 плоская фаска, ±.5 круговая дуга при симметричных отступах, ±1 острый профиль. Знак — направление выпуклости; точный закон отрицательного профиля надо согласовать с Bevel. |
| F21 | Segments | Число сегментов профиля, определяющих базовые срезы. |
| F22 | Offset Clearance | Исторический запас от коллапса внутреннего слоя. Не наследовать автоматическую коррекцию. |

## 3. Соответствие исходной геометрии направляющей

| ID | Функция | Историческое назначение |
|---|---|---|
| F23 | Stretching | Оба режима утверждены, default ON. OFF — исходная суммарная длина на reference guide; Manual Mapping может локально растягивать/сжимать. |
| F24 | Manual Mapping | Утвержден для обоих режимов Stretching; OFF сохраняет суммарную длину, допускает локальное перераспределение (15В). Прежние версии выключали в OFF. |
| F25 | Manual Bend Width | Ширина исходной полосы, отводимой под изгиб; не радиус/размер дуги. |
| F26 | Allocation Bias | Баланс остатка исходной длины между плечами. |
| F27 | Guide Alignment Point | Все пять точек утверждены; активны при OFF и ON + Custom Length, в обычном ON не действуют. |
| F28 | Source Alignment Point | Дополнительные source anchors отложены; исходная опора Object Origin. |
| F29 | Placement Offset | Утвержден при OFF и ON + Custom Length; в обычном ON не действует; знак еще открыт. |
| F30 | Freeze Start / End | Утверждены независимые toggles и парный Vector 2D; Freeze допустим по всей области, включая арку; сохраняет продольную длину, не обеспечивает прямолинейность. При конфликте пропорционально ограничивать обе стороны. |
| F31 | Snap Freeze | Один общий переключатель для Start/End; позиции из Finalized Flat Guide; общий Snap Rule. |
| F32 | Straight Start / End Margin | Утверждены касательная внутреннего сохраненного сегмента в узле, L_new=L_old+L_margin, резерв 0.02 BU, side switches + Vector 2D. Mapping пересчитывается по новой guide; ненужные коллинеарные cuts исключаются, полностью прямой результат допустим (34А–В). |
| F33 | Snap Straights | Утвержден один общий переключатель для Start/End; позиции из Finalized Flat Guide. |
| F34 | Snap Rule | Один глобальный Previous / Nearest / Next; Previous уменьшает, Next увеличивает запрошенное расстояние для обеих сторон. 36Б: исключать недопустимые точки, при выходе за предел — последняя допустимая. Fallback, совместный выбор и tie-break открыты. |
| F35 | Snap Source | Только Finalized Flat Guide; не вычислять независимые позиции базовых разрезов. |
| F36 | Straight Snap Selection / Cut Index | Выбор по индексу исключен. Остаются расстояние и Snap. |
| F37 | Fit Policy | Auto Fit / Strict / Extend Arms. Старые политики увеличивали плечи или ограничивали Freeze; в 5.0 не наследовались. |
| F38 | Minimum unfrozen reserve | Утвержден запас 0.02 BU для ограничения суммарного Freeze относительно min(sourceLength,targetLength); не EPS. Не наследовать 0.001 автоматически. |

## 4. Нарезка, поддерживающие ребра и результат

| ID | Функция | Историческое назначение |
|---|---|---|
| F39 | Support Start / End | Независимые switches и парный Vector 2D Gap; дополнительное ребро у соответствующей границы изгиба. |
| F40 | Support Placement | Оба режима утверждены. Follow Profile — cut до deform; Planar (default) — плоское сечение после deform тем же Triangle Slicer. |
| F41 | Support Gap | Парный Vector 2D; Y=0 наследует X, side switches определяют активность. |
| F42 | Support Gap Origin | Только Reference Guide. Mesh Boundary и отдельное меню исключены. |
| F43 | Extra Cuts | Равномерные cuts после Straight Margins на окончательных сегментах только внутри guide и там, где происходит деформация; вне guide исключены. Критерий деформируемого участка открыт. |
| F44 | Geometry Tolerance | Исторический адаптивный критерий не нужен для утвержденного равномерного Extra Cuts. |
| F45 | Triangulate | Опционально; default OFF (интерпретация 25Б из сообщения автора). После Planar Supports. |
| F46 | Triangulation Method | Утверждены Beauty / Symmetric / Symmetric Alternate; default Symmetric (интерпретация 25Б). |
| F47 | Triangulation Scope | Утверждено All Faces, без меню выбора области. |
| F48 | Cutter Padding / Envelope | Утвержден Mesh Circle(3), N-Gon, FLOAT, запас max(2% максимального поперечного размера, 0.01 BU). Все углы Cutter Envelope должны находиться внутри треугольника. |
| F49 | Cleanup generated geometry | Удалять только доказанные фрагменты cutter; не исправлять пользовательскую топологию. Точная идентификация открыта. |
| F50 | Merge / per-island | Каждый исходный остров выбранного mesh отдельно; Merge внутри Repeat после Join, только вершины текущей плоскости, EPS=1e-6. |
| F51 | Loose geometry | Loose vertices/edges без faces сохраняются неизмененными и исключаются из bounds (37Б). |
| F52 | Validation / failure policy | Best effort: завершать вычисление, не скрывать плохой результат, не возвращать raw fallback, не менять solver, не исправлять пользовательскую топологию. Только необходимые guards от заранее определимых опасных операций; конкретика открыта. |

## 5. UX, диагностика и сборка

| ID | Функция | Историческое назначение |
|---|---|---|
| F53 | Debug View / Show Diagnostics | Краткие текстовые статусы внизу, точки направляющих вместо трубок, эффективные значения; developer-only. |
| F54 | Temporary Attributes | Зарезервированный префикс Z_Bend_; примечание в модификаторе; Remove Named Attribute Pattern Z_Bend_* только для обработанной ветки. |
| F55 | Preview | Result / Bounds / Bent Guide / Finalized Flat Guide / Prepared Mesh / Sliced Mesh, одно меню Advanced. Guides: mesh + Mesh to Points + Join, регулируемый размер точек. |
| F56 | Conditional controls | Неактивные параметры скрываются/отключаются без потери пользовательских значений. Панели по рабочим сценариям, а не внутреннему порядку. |
| F57 | Generator layout | Semantic groups, frames, straight buses, local inputs, Bundles; Z Node Director как возможная независимая библиотека. |
| F58 | Install lifecycle | Новая независимая группа на запуск против старого upgrade/reuse; формат доставки и миграция открыты. |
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

## 6.2. Подтвержденный архитектурный принцип

Finalized Flat Guide — единственный источник координат основной нарезки. После расчета итоговой длины и mapping, mesh и направляющая находятся в едином пространстве. Сохранять соответствие сегментов Bent Guide; не строить независимый план базовых cuts. См. ARCHITECTURE A.6.

Ответы 15В и 19А–19В повторно подтверждены автором, см. ARCHITECTURE A.7. Пробел закрыт по смыслу.

## 7. Открытые вопросы (ответ автора обязателен до реализации)

- Q01. Рабочие оси X=Length, Y=Depth, Z=Height, восстановление исходного смещения и отсутствие отдельного поворота плоскости подтверждены. Открыто: Blender 5.3, конкретная таблица осей и обратимое техническое преобразование. Вопрос 5 закрыт по размещению: Object Origin — начало guide по умолчанию; сохранять signed X/Y/Z, не центрировать по bounds; отдельные source anchors отложены. См. ARCHITECTURE A.3.
- Q02. Утверждено: 5 исходных точек (Guide Start, Bend Start, Corner, Bend End, Guide End), Bevel центральной вершины с сохранением краев. Открыто: точное совмещение с точками 1/3, отрицательный Profile, асимметрия и вырожденные плечи. Считать направляющую единственным источником метрики.
- Q03. Утверждены Mesh Circle(3) + FLOAT, запас покрытия 2%/0.01 BU, поостровная обработка и Merge только текущей плоскости внутри Repeat, EPS=1e-6. Открыта точная очистка cutter и проверка близких исходных вершин; внутреннюю точность solver EPS не переопределяет.
- Q04. Design Bounds / Actual Bounds / Cutter Envelope подтверждены. Утверждено: выход по Y/Z расширяет только Cutter Envelope; по X — продолжение соответствующих прямых плеч без обрезки. Открыто: Preview, предупреждения и детали mapping хвостов.
- Q05. Утверждены все три Size Mode, ручные парные Length Before/After, асимметрия фаски, собственная шкала Profile, оба Bend Mode (default Offset Bend), знак Curve Depth. Открыты: точное определение Radius при асимметрии и некруговом профиле, Bevel-алгоритм, пределы Segments и вырожденные случаи, Offset Clearance. Общее правило парных параметров см. ARCHITECTURE A.4.
- Q06. Утверждены оба Stretching (default ON), Manual Mapping в обоих, Freeze во всей области и пропорциональный clamp max(min(sourceLength,targetLength) - 0.02, 0). Утверждено локальное перераспределение при OFF при сохранении суммарной длины. Открыты: точная математическая метрика Freeze в арке, формула распределения после Freeze. Утверждено разделение: Freeze сохраняет длину, Straight Margins — прямолинейность.
- Q07. Утверждены tangent Straight Margins, направление внутреннего сегмента (26Б), L_new=L_old+L_margin, резерв 0.02, глобальный Previous/Nearest/Next, отдельные общие Snap toggles, отказ от индексов. Mapping по новой guide и правило необходимых cuts утверждены (O01 закрыт). 36Б: фильтрация недопустимых точек утверждена. Открыты порядок Snap/финализации, совместный выбор, fallback и tie-break.
- Q08. Пять guide anchors и Placement Offset утверждены при OFF и ON + Custom Length; в обычном ON fit всего mesh на guide. Custom Mesh Length утверждена; при выходе за guide продолжать плечи. Открыты порядок mapping, ограничения вырожденных интервалов, взаимодействие с bounds и знак Offset. Source anchors отложены. Curve Depth утвержден, точные формулы открыты.
- Q09. Утверждены оба Support Placement (default Planar), повторный вызов Triangle Slicer после deform для Planar, только Reference Guide и парные gaps. Открыты точные плоскости сечения, поведение невозможного support.
- Q10. Утверждены равномерные Extra Cuts после Straight Margins только внутри guide и на деформируемых участках, все три метода Triangulate и All Faces; default OFF/Symmetric (25Б интерпретировано из контекста). Открыты точный критерий деформируемого участка, взаимодействие со Snap и алгоритм симметричных диагоналей.
- Q11. Утверждены Selective, разъединение True/False без weld, пустая selection возвращает вход, best effort, зарезервированный namespace Z_Bend_* с примечанием. Loose geometry и Realize Instances default OFF/порядок утверждены. Открыты минимальные guards и другие неподдерживаемые компоненты.
- Q12. Утверждены Mirror Input X/Y/Z до bounds, без Mirror Output, 6 Preview modes в Advanced с mesh + points и регулируемым размером. Открыты UI layout, Preview defaults/Render/Apply, Debug, Z Node Director, lifecycle, формат поставки, версия и лицензия.

Источники: предыдущие чаты, ZBend_3.3.1_RE.md (§6), ZBend_4.0.9_RE.md, сравнительный анализ 3.3.1/4.0.9, FINAL-R4 (§2, §10), аудит 5.0 и опыт 5.1. Полнота ограничена доступной историей и сохраненными документами.
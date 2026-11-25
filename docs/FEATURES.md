# Каталог исторических функций Z-Bend

25.11.2026 · Не утвержденный интерфейс. ID предназначены для обсуждения, не для названий UI. Все опции ниже — кандидаты, кроме явно исключенных текущим контрактом. Исторические значения не являются новыми defaults.

## 1. Вход, ориентация, позиционирование

| ID | Функция | Историческое назначение |
|---|---|---|
| F01 | Bend Axis X/Y/Z | Продольная ось исходного меша, перевод в каноническое пространство. |
| F02 | Bend Plane / Depth Vector | Отдельный пользовательский параметр поворота плоскости отклонен автором. Ориентация через Bend Axis, Angle, Invert Bend; внутренняя таблица осей еще открыта. |
| F03 | Invert Bend | Перевернуть сторону изгиба, не отражая сам входной меш. |
| F04 | Mirror Input + Mirror Axis | Отразить входной меш до расчета, исправить winding через Flip Faces. |
| F05 | Mirror Output | Старый отдельный выходной mirror; исключен в FINAL-R4, не возвращать автоматически. |
| F06 | Auto/Custom Bounds, Min/Max | Единая design-коробка для разных модулей; не обрезает меш. |
| F07 | Preview Bounds | Исходный меш с выбранными границами во viewport, без влияния на render. Перед Apply отключить. |
| F08 | Origin Anchor | Размещение результата относительно origin: Start/Center/End/Corner. |
| F09 | Mesh Offset | Финальная локальная трансляция, независимая от mapping. |
| F10 | Curve Depth / Depth Origin | Curve Depth утвержден: позволяет сместить опорную линию по глубине и менять форму изгиба (в т.ч. расширять профиль). Утверждены default 0, положительный знак расширяет профиль, отрицательный сужает; точные формулы открыты. |
| F11 | Reference Depth | Опорный слой для длины/Offset Bend. Ранее ручной, в 5.0 автоматический из Design Bounds. |
| F12 | Realize Instances | Утвержден опциональный boolean switch в Advanced в конце интерфейса; при включении перед bounds. Default и поведение OFF еще открыты. |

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
| F23 | Stretching | Автоматическое распределение длины source между плечами и изгибом. OFF — сохранение длины на reference guide, не обязательно на всех слоях. |
| F24 | Manual Mapping | Переключение автоматического распределения в ручное. |
| F25 | Manual Bend Width | Ширина исходной полосы, отводимой под изгиб; не радиус/размер дуги. |
| F26 | Allocation Bias | Баланс остатка исходной длины между плечами. |
| F27 | Guide Alignment Point | Guide Start / Bend Start / Bend Middle / Bend End / Guide End. |
| F28 | Source Alignment Point | Actual Source Start / End. Ранее были Center и отдельный Alignment Reference Bend/Guide. |
| F29 | Placement Offset | Продольный сдвиг относительно выбранной опоры; прежний знак — к Bend Middle. |
| F30 | Freeze Start / End | Сохраняют исходную продольную длину крайних зон 1:1. В разных версиях отдельные toggles или нулевые значения. |
| F31 | Snap Freeze Start / End | Привязка границ Freeze к допустимым срезам. |
| F32 | Straight Start / End Margin | Прямолинейное продолжение выбранных участков около изгиба; изменяет форму, не равнозначно Freeze. Отдельные toggles или нулевые длины. |
| F33 | Snap Straight Start / End | Привязка границ спрямления к узлам guide. |
| F34 | Snap Rule | Старые Nearest / Previous / Next; позже только Nearest. |
| F35 | Straight Snap Source | Исторические Source + Bend Cuts / Bend Cuts / Source Vertices; позже guide-only; также обсуждались source/final guide snap. |
| F36 | Straight Snap Selection / Cut Index | Distance или порядковый индекс разреза Start/End. |
| F37 | Fit Policy | Auto Fit / Strict / Extend Arms. Старые политики увеличивали плечи или ограничивали Freeze; в 5.0 не наследовались. |
| F38 | Minimum source bend strip | Исторически 0.02, позднее 0.001 BU. Отдельно от eps нарезки. Не утверждено для нового цикла. |

## 4. Нарезка, поддерживающие ребра и результат

| ID | Функция | Историческое назначение |
|---|---|---|
| F39 | Support Start / End | Независимые дополнительные ребра рядом с границами для качества деформации текстур и швов. Не ручная UV-коррекция. |
| F40 | Support Placement | Follow Profile — source cut; Planar — прямое конечное сечение, в FINAL-R4 допускался post-deform cut. |
| F41 | Support Gap / Start Gap / End Gap | Дистанция от выбранной границы; ранее независимые gaps, позже общий + End Override (0 = наследовать). |
| F42 | Support Gap Origin | Reference Guide или фактическая Mesh Boundary. |
| F43 | Extra Cuts / Extra Cuts Limit | Дополнительная детализация сверх обязательных точек; раньше адаптивный лимит, позже явное количество. |
| F44 | Geometry Tolerance | Старый критерий адаптивной детализации; не Merge Distance. |
| F45 | Triangulate | Опционально, ранее выключено по умолчанию. |
| F46 | Triangulation Method | Beauty / Symmetric / Symmetric Alternate; симметрия диагоналей на зеркальных модулях. |
| F47 | Triangulation Scope | Старые Transitions / All Faces; FINAL-R4 только All Faces. |
| F48 | Cutter Padding / Envelope | Запас покрытия реальных поперечных границ; не толщина разреза. Ранее >=2% и >=0.01 BU. |
| F49 | Cleanup generated geometry | Удаление cutter fragments; опциональное устранение лишь доказанно новых лишних collinear vertices/edges; не растворять исходные ребра. |
| F50 | Merge / per-island | Локальная сшивка разреза, исторически обработка островов отдельно. Точные eps/selection открыты. |
| F51 | Loose geometry | Деформация loose edges/points; их подразделение отдельно не было гарантировано. |
| F52 | Validation / failure policy | Ранее area/provenance, orientation, Jacobian, raw fallback и island rollback. FINAL-R4 исключал silent rollback и скрытую смену solver. Новая политика открыта. |

## 5. UX, диагностика и сборка

| ID | Функция | Историческое назначение |
|---|---|---|
| F53 | Debug View / Show Diagnostics | Краткие текстовые статусы внизу, точки направляющих вместо трубок, эффективные значения; developer-only. |
| F54 | Debug Attributes | Сохранить только внутренние диагностические атрибуты для Spreadsheet при необходимости. |
| F55 | Preview / source and bent guides | Визуализация bounds и рабочих направляющих/точек; прежний auto-fit debug удален. |
| F56 | Conditional controls | Неактивные параметры скрываются/отключаются без потери пользовательских значений. Панели по рабочим сценариям, а не внутреннему порядку. |
| F57 | Generator layout | Semantic groups, frames, straight buses, local inputs, Bundles; Z Node Director как возможная независимая библиотека. |
| F58 | Install lifecycle | Новая независимая группа на запуск против старого upgrade/reuse; формат доставки и миграция открыты. |
| F59 | Progress / build failure | Видимый прогресс сборки, ясное сообщение об ошибке; старые 5-минутные rollback механизмы layout отдельно от GN runtime. |

## 6. Исторические функции, исключенные текущим геометрическим контрактом

- UV Mode Preserve/Longitudinal Density с собственными UV restore nodes, UV Map, UV Strength, UV Anchor, UV density/gradient/chart analysis, UV Preview/Apply инструменты.
- Прямое чтение, восстановление или назначение material indices отдельным алгоритмом.
- Exact box-cell cutter, замкнутая призма вместо утвержденной плоской треугольной грани; Points + Convex Hull вместо исторически выбранного Mesh Circle(3).
- Автоматический перенос старого кода, старой структуры или safety systems. Исторические решения не являются текущими требованиями.

## 7. Открытые вопросы (ответ автора обязателен до реализации)

- Q01. Рабочие оси X=Length, Y=Depth, Z=Height, восстановление исходного смещения и отсутствие отдельного поворота плоскости подтверждены. Открыто: Blender 5.3, конкретная таблица осей и обратимое техническое преобразование. Вопрос 5 закрыт по размещению: Object Origin — начало guide по умолчанию; сохранять signed X/Y/Z, не центрировать по bounds; отдельные source anchors отложены. См. ARCHITECTURE A.3.
- Q02. Утверждено: 5 исходных точек (Guide Start, Bend Start, Corner, Bend End, Guide End), Bevel центральной вершины с сохранением краев. Открыто: точное совмещение с точками 1/3, отрицательный Profile, асимметрия и вырожденные плечи. Считать направляющую единственным источником метрики.
- Q03. Утвержден единый проектный EPS=1e-6 BU. Открыто: подтвердить Mesh Circle(3) + FLOAT, точную маску merge, способ очистки cutter и обработку отдельных островов. Внутренняя точность solver не задается этим контрактом автоматически.
- Q04. Design Bounds / Actual Bounds / Cutter Envelope подтверждены. Утверждено: выход по Y/Z расширяет только Cutter Envelope; по X — продолжение соответствующих прямых плеч без обрезки. Открыто: Preview, предупреждения и детали mapping хвостов.
- Q05. Утверждены все три Size Mode, ручные парные Length Before/After, асимметрия фаски, собственная шкала Profile, оба Bend Mode (default Offset Bend), знак Curve Depth. Открыты: точное определение Radius при асимметрии и некруговом профиле, Bevel-алгоритм, пределы Segments и вырожденные случаи, Offset Clearance. Общее правило парных параметров см. ARCHITECTURE A.4.
- Q06. Stretching, Manual Mapping, Freeze: как делить source между плечами и дугой; сохраняем ли 0.001 BU резерв? При конфликте Freeze пропорционально уменьшать (FINAL-R4) или Start-priority (4.0.9)? Freeze только на плечах или допускаем иные случаи?
- Q07. Straight Margins: точная семантика, source/final snap, отдельные toggles; Snap только к guide, к authored вершинам или оба? Nearest only или другие режимы/индексы?
- Q08. Alignment: по умолчанию Guide Start в Object Origin, исходное положение mesh сохраняется. Дополнительный выбор точек самого mesh и независимые Length/Depth/Height Reference отложены. Curve Depth утвержден. Открыты: дополнительные guide anchors, продольный Placement Offset, точные формулы Curve Depth и Reference Depth.
- Q09. Supports: остаются ли Follow Profile и Planar? Допустим ли второй вызов того же slicer после деформации для Planar, или строго все cuts по Flat Guide? Источник gap и override.
- Q10. Extra Cuts: явное количество, адаптивный лимит либо удалить; Triangulation — нужен ли весь набор методов и scopes?
- Q11. Нестандартные meshes: открытые, non-manifold, пересекающиеся острова, loose geometry. Realize Instances утвержден как переключатель Advanced; default и поведение OFF открыты. При ошибке — предупреждение, остановка или рассчитанный результат? Не возвращать raw молча. Какие временные технические атрибуты допустимы?
- Q12. UI и дистрибуция: Bend/Mesh или иные панели, debug/preview, Z Node Director, новый модификатор или обновление, standalone .py / asset .blend / addon. Не назначать версию и лицензию без решения автора.

Источники: предыдущие чаты, ZBend_3.3.1_RE.md (§6), ZBend_4.0.9_RE.md, сравнительный анализ 3.3.1/4.0.9, FINAL-R4 (§2, §10), аудит 5.0 и опыт 5.1. Полнота ограничена доступной историей и сохраненными документами.
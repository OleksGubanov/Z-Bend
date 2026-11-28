# AGENTS.md — правила работы над Z-Bend

## Источники и статус
- 26.11.2026 автор явно разрешил писать скрипт, собирающий Z-Bend. Стадия G3 — внутренняя реализация, не релиз и не разрешение ручной QA. Не менять согласованную семантику без вопроса; релиз требует отдельного разрешения.
- Начинать с docs/REQUIREMENTS.md (действующий контракт), docs/OPEN_QUESTIONS.md (открытые вопросы), docs/DESIGN_MAP.md (зависимости), docs/FEATURES.md (стабильные ID), docs/QUESTIONNAIRE.md (вопросы/ответы), docs/ARCHITECTURE.md (история).
- Последнее решение автора имеет приоритет. Исторические реализации — только справочный материал; не переносить автоматически.
## Согласование
1. До отправки вопросов записывать в QUESTIONNAIRE.md постоянные ID, варианты, конкретную рекомендуемую альтернативу и статус О. Рекомендация должна быть однозначной; не добавлять ее задним числом.
2. С раунда 17: если автор отвечает на раунд, но пропускает отдельный вопрос с заранее записанной однозначной рекомендацией агента, считать рекомендацию принятой по пропуску; фиксировать основание отдельно от прямого ответа. Не применять к старым открытым вопросам задним числом, к вопросам без однозначной рекомендации, к явно отложенным вопросам или к противоречащим ответу деталям. Само отсутствие ответа на весь раунд не считается согласием.
3. Помечать принятие по пропуску как «П (по пропуску)», прямой ответ как «П»; сохранять исходные формулировки и историю пересмотров. При частичном ответе не подменять явно выраженную неопределенность согласием; при необходимости уточнять.
4. После раунда синхронизировать REQUIREMENTS, FEATURES, ARCHITECTURE, DESIGN_MAP, OPEN_QUESTIONS и QUESTIONNAIRE; проверять записи и статусы. README должен указывать актуальные документы и этап.
5. Не принимать самостоятельные продуктовые решения вне согласованной рекомендации; не считать эскиз проверенным алгоритмом. Указывать допущения, ошибки и ограничения. Не объявлять реальную проверку Blender без ее выполнения.
## Технические инварианты
- Целевая ветка для всех нативных проверок: только Blender 5.3.x. Будущая совместимость — пожелание к архитектуре, не разрешение тестировать в других версиях.
- Python только собирает GN-граф; модификатор неразрушающий. Соблюдать утвержденные контракты Selective, Bent/Flat Guide, Triangle Slicer; без скрытого fallback, автоисправления меша и собственного восстановления UV/материалов.
- Статические/численные проверки не заменяют тестирование в Blender. До реализации закрыть математический контракт, интерфейс и критерии приемки.

## Разрешенный диагностический этап (26.11.2026)
После вопроса о разрешении начать только изолированные P01–P06 автор ответил «продолжай». Это трактуется как разрешение на диагностические GN-скрипты и их тестирование на отдельной тестовой геометрии; не распространяется на полноценный генератор, релиз или изменение согласованных функций. [Native diagnostics 01](docs/NATIVE_DIAGNOSTICS_01.md).

## Обязательный режим автоматической проверки (26.11.2026, прямое указание автора)
- Нативные GN-пробы, скрипт, модификатор и продуктовые тесты запускать только в Blender 5.3.x (проверять major/minor до загрузки скрипта и в самом скрипте). Не использовать старые или новые ветки вместо целевой. Внешняя проверка Python-оракулов, синтаксиса и самого gate без запуска Blender разрешена, но не является нативным PASS.
- При недоступности 5.3 продолжать проектирование, подготовку fixtures и проверок без bpy; зафиксировать блокер, не подменять окружение. Legacy 4.3.2 — архив исследований, не доказательство приемки и не инструкция к повторному запуску.
- Допуск к ручной проверке автором закрыт до прохождения **всех** обязательных автоматических тестов именно в 5.3.x: нет FAIL, SKIP, UNSUPPORTED, INCOMPLETE, пропущенных кейсов, ошибок выполнения/очистки. Нужны реальные version/build hash, точная версия исходников, fixtures, отчет и лог; независимые эталоны и регрессии V01–V16. Отдельно отмечать диагностику и приемку продукта.
- Не поручать автору запуск проб или ошибочного/неполностью протестированного билда. Если текущая среда не позволяет исследование, подготовить воспроизводимый запуск для CI или отдельного рабочего чата в Blender 5.3. Разрешение на разработку генератора получено 26.11.2026; сохранять строгий native gate до пользовательских тестов.
- [Обязательный gate и handoff](docs/BLENDER_53_TEST_GATE.md).

## Начало реализации G3 (26.11.2026)
Прямое разрешение автора: «А хорошо, тогда пиши скрипт который соберет модифкатор зет бенд». Продуктовая семантика R01–R29 не меняется. Незакрытые M-контракты исследовать внутри изолированных стадий; не подменять отсутствующую реализацию упрощённым Result. Сборка G3-01 находится в отдельной ветке impl/first-generator на базе диагностической qa/blender-5.3-modular-meshes, не сливать в main до проверки. [Implementation checkpoint](docs/IMPLEMENTATION_01.md).

## G3-02: рабочий CI
Продолжаем в impl/first-generator; внутренний draft PR к qa/blender-5.3-modular-meshes только для наблюдаемых pull_request CI runs. Не переводить в Ready и не сливать ветки без отдельного согласования; не считать checkpoint готовым модификатором. D04/D05 scoped candidates: [IMPLEMENTATION_02](docs/IMPLEMENTATION_02.md).

## G3-03: равные хорды
Изолированный regular D04 candidate по M02/Audit04/Audit13, сохранять исходные G3-02 регрессии. [IMPLEMENTATION_03](docs/IMPLEMENTATION_03.md). Не считать численную несходимость доказательством несовместимости и не маршрутизировать незакрытый промежуточный результат как Result.

## G3-04: exact cases and station semantics
[IMPLEMENTATION_04](docs/IMPLEMENTATION_04.md). Keep all prior native cases and new exact-case regressions. Distinguish true zero span, nonadjacent XYZ overlap and future-cut dedup; do not widen R26. Unified group isolated until verified. No hidden fallback for unresolved halfturn or undefined reflection.

## G3-05
D06 automatic Mapping candidate consumes unified GuidePair. [IMPLEMENTATION_05](docs/IMPLEMENTATION_05.md). Preserve scope guard (no implicit Manual/Snap/Margins fallback), all prior tests, and disabled Result until product acceptance.

## G3-06
[IMPLEMENTATION_06](docs/IMPLEMENTATION_06.md): preserve immutable before/after station semantics and all prior fixtures. Active Snap Straights is not silently substituted. No routing to Result.


## G3-07
[Implementation 07](docs/IMPLEMENTATION_07.md): independent D08 ordered X Repeat on one original island, only upstream validated plan. No Result routing, no new tolerance or alternate solver; preserve prior fixtures and separate product gate.

## 28.11.2026 — первая ручная тестовая сборка без новых запусков Blender
Прямое указание автора: «окей делаем без блендера, я в блендере сам проверю». Для **первой внутренней тестовой сборки** отменено требование предварительного PASS всех нативных автоматических тестов и прежнего manual QA gate. Это не product acceptance, не разрешение release/merge, не изменение R01–R29 и не разрешение другой версии Blender. Агент не запускает Blender/нативный CI до нового указания; при GitHub commits использовать [skip ci]. Существующие тесты не удалять, результаты не менять. CPython syntax/contract checks и статический review разрешены. Ручная проверка автора — только Blender 5.3.x. Явно маркировать непроверенные изменения и известные scope blocks; не объявлять native PASS. Оставить продуктовый gate V01–V16 закрытым до приемки. Новый приоритет — [план первой тестовой сборки](docs/FIRST_MANUAL_TEST_PLAN.md). Более ранний запрет передачи до полного автоматического PASS относится к прежнему порядку и не блокирует разрешенный внутренний тестовый handoff.

## 28.11.2026 — передача ручных TEST-сборок через Draft Releases
По просьбе автора каждую новую сборку, предназначенную для ручной проверки, оформлять отдельным черновиком GitHub Release (например Z-Bend TEST 02 / G3-51), привязанным к точному коммиту исходника. Прикреплять самостоятельный `z_bend.py` как release asset; указывать версию Blender 5.3.x, изменения и известные ограничения. Не публиковать черновики и не сливать ветки без отдельного разрешения. Если создать черновик или загрузить файл технически невозможно, явно сообщить об этом и дать ссылку на точный коммит с `z_bend.py`, не выдавать ссылку на blob за release asset. Не запускать CI/Blender ради упаковки.

Технический механизм: отдельная ветка `impl/test-releases`, workflow `.github/workflows/build-test-draft.yml`. Для следующей ручной сборки обновить `.github/test-release.json` в этой ветке (точный `source_commit`, `checkpoint`, двухзначный `test`, `notes`). Push только этой ветки запускает упаковку, без `[skip ci]` для packaging-коммита; все коммиты разработки по-прежнему `[skip ci]`. Не создавать PR из ветки упаковки. Нативный workflow игнорирует push в `impl/**`. Упаковщик использует штатный GITHUB_TOKEN с contents:write только на один job, создаёт `gh release create --draft` с точным source commit и `z_bend.py`, не перезаписывает версии и проверяет draft и asset. Не запрашивать вход пользователя в браузере для этой операции. Проверять результат через GitHub Releases API/Actions; при ошибке явно сообщать.

## 28.11.2026 — R30, после TEST 02
28.11.2026, прямая обратная связь TEST 02: Bend Axis — ось вращения в локальной системе объекта, не продольная ось. X должен давать прежний TEST 02 Z, Z — прежний X, Y восстановить из 3.3.1 Fix14.5/Fix14.6 и 4.0.9 rev2. Working (Length, Depth, Height): X=(+Z,+Y,-X), Y=(+X,+Z,-Y), Z=(+X,+Y,+Z); default Z. Положительный Angle по-прежнему от +Length к +Depth; T^T для возврата, J и Mirror независимы. Это заменяет таблицу 40Б в R02; не менять другие требования. Blender-приемка всех осей ожидает ручной тест автора. Не запускать Blender/нативный CI; для TEST 03 подготовить separate draft с z_bend.py, не публиковать. Скриншоты меню подтверждают наличие значений, не функциональную приемку.

## 28.11.2026 — TEST 03 acceptance / TEST 04 slicer correction
28.11.2026: автор подтвердил корректность трёх осей TEST 03. На его modular wall в Sliced Mesh и Result видны длинные паразитные рёбра; при 66 faces наблюдались 2108 points и 1169 edges. Не считать другие функции принятыми. Оси R30 не изменять.
D08: restored analytical bounding triangle (4.0.9 rev2 / 5.1.0) using Mesh Circle(3)/N-Gon and Set Position; after proven cutter FACE removal and Join, remove all face-less edges then face-less points from D02's guaranteed surface-only selected branch; perform R26 current-plane Merge (1e-6) within each Repeat, and repeat incidence cleanup after Merge. Existing original loose geometry is isolated in unchanged bypass. Shared Planar support cutter receives the same fix. No collinear dissolve, UV restoration, global weld, new solver or tolerance. Blender/CI не запускать. Native fixtures not executed; do not claim geometry acceptance.

## G3-54 / TEST 05 — Show Bounds (28.11.2026)
28.11.2026: автор пока не видит артефактов нарезки TEST 04; это предварительное наблюдение, не полное подтверждение качества. Просит отдельную опцию настройки Bounds с исходным мешем и каркасом заданных габаритов вместо нескольких диагностических коробок.
Bounds / Show Bounds — Boolean, OFF, доступен в Auto и Custom. В viewport заменяет любой Preview на исходную входную геометрию без изгиба, разрезов, зеркалирования и изменения исходных атрибутов + единственный каркас активных Design Bounds (8 vertices, 12 edges, без faces). В Auto это Actual выбранной ветки; в Custom — введенные Min/Max в рабочем пространстве после Mirror/Axis (51 A); каркас возвращается в локальное пространство исходного меша обратными преобразованиями. Actual и Cutter Envelope отдельно не визуализируются. При неопределенных bounds показывать исходный меш без каркаса и предупреждение. Render сохраняет обычный выбранный Preview; перед Apply выключить Show Bounds. Никаких изменений математических bounds, нарезки или ориентации.
[Implementation 54](docs/IMPLEMENTATION_54.md). Host 18/18 и синтаксис; Blender и native fixtures не запускались.

## G3-55 / TEST 06 — release candidate (28.11.2026)
28.11.2026: автор TEST 05 сообщил, что остальные функции в его ручной проверке в целом отработали очень хорошо; Beauty работает; Symmetric при изгибе скрыл mesh с D11 warning; Bend Width слишком чувствителен (до 10000%); обсуждает отсчет Straight Margins от внешних концов плеч. Просит зафиксировать рабочую версию, довести небольшие исправления до релиза, затем оптимизировать.
G3-55/TEST 06: Bend Width UI range -100…+100%, step 0.1 если доступен в RNA target snapshot; без нового math clamp. D11: убрать angle==0 и обязательный global reflection certificate, использовать defined candidate plane и actual reciprocal source/final cycles, сравнение 1e-5 BU только для D11 (не Merge). Projected orientation checks для quad; общий допустимый diagonal mirror, при двух вариантах выбирать по канонической геометрической стороне, native Beauty quality и геометрический tie-break. Unmatched/ambiguous и невозможная зеркальная диагональ — ранее согласованный Beauty. Центральный quad без инвариантной диагонали — Beauty/geometric tie. Неразрешенный D11 не уничтожает корректный bent mesh: явно показывать untriangulated bend с предупреждением; не подменять Symmetric целиком Beauty и не возвращать исходный меш. D04–D10, R26, R30/R31 и текущий R07 не изменены.
Недостатки: парные n-gons с несовместимой native triangulation, некоторые tied-centroid/degenerate quad cases, Alternate strip roots/parity и общая численная приемка остаются открыты. Изменения TEST 06 еще не проверены в Blender. Existing host 18/18 + syntax; existing native root fixture теперь проверяет curved Symmetric, не запускалась. Это кандидат на первый полноценный релиз, а не опубликованный stable. Релиз после ручного подтверждения измененного Symmetric и Bend Width. Optimization — следующий этап после baseline.
Q139 (О): Straight Margins. A (рекомендуется): Distance X/Y задает минимальную итоговую прямую длину от внешнего конца соответствующей reference guide, 0=inactive, conversion=max(0,request-original shoulder length), затем действующие резерв 0.02, proportion clamp и Snap. При меньшем запросе не сокращать естественное плечо и не менять retained profile; fixed exact length потребовала бы отдельной семантики. B: оставить текущий отсчет от начала/конца дуги внутрь. Требуется прямое подтверждение, поскольку автор спросил мнение, а не однозначно меняет R07. До подтверждения R07 неизменен.

# Z-Bend

## Guide Mapping · экспериментальная ветка от 1.4

[Сцена для Blender 5.3.x](examples/Z-Bend-Guide-Mapping.blend?raw=true) · [Генератор](z_bend.py?raw=true) · [Управление, проверки и ограничения](docs/GUIDE_MAPPING.md)

На раме откройте **Guide Shape → Size Mode → Radius**. Одно значение задаёт радиус направляющей. В примере он равен 4200 мм. Setback и Straight Length сохраняют два поля.

В **Mapping** оба режима Custom используют только **Cut Length**. При изменении ширины рамы Freeze сохраняет масштаб краёв. Для более плавной формы можно увеличить Segments на раме и стене. Резы внутри стоек допустимы.

## Z-Bend 1.4 · Local Transit

[Скачать настроенную раму для Blender 5.3.x](examples/Z-Bend-1.4-Local-Transit.blend?raw=true) · [Генератор](z_bend.py?raw=true) · [Настройки и проверки](docs/LOCAL_TRANSIT_1_4.md)

**Automatic** теперь рассчитывает угол и масштаб свободного реза для каждого плеча по его профилю и длинам после изгиба. Цель — выровнять продольный шаг текстуры до и после реза на каждой стенке. Для сравнения в Manual сохранены прежние ±22,5° и 100%. [Замеры на двух настройках рамы и ограничения](docs/LOCAL_TRANSIT_1_4.md#что-происходит-с-текстурой).

В файле уже есть модификатор, материалы и встроенная сетка с шагом 50 мм. Раму можно открыть без запуска Python. Для изменения обеих сторон достаточно переместить **Thickness Compensation → Position**. Чтобы управлять сторонами отдельно, отключите **Symmetric**. Для независимых углов и масштаба выберите **Manual** и откройте **Thickness Compensation → Manual Transit**.

[Обновить только интерфейс прежней 1.4](tools/update_transit_controls.py?raw=true) · [Измерения до изменения Automatic](docs/TRANSIT_AUDIT_1_4.md)

**Start Scale** и **End Scale** регулируются мышью от 50% до 150%. Числа за пределами этого диапазона можно ввести с клавиатуры. Для нового расчёта используйте группу из обновлённого .blend или генератор. Скрипт обновления интерфейса меняет только панель и ползунки.

Во второй сцене **Selective** уже настроены два модификатора с общим атрибутом граней **Bend_A**. Укажите один атрибут на обоих модификаторах и включите инверсию на втором. Оставьте **Only Selective** выключенным.

Ветка 1.4 экспериментальная. Для сравнения сохранены [сцена 1.3](examples/Z-Bend-1.3-Transit.blend?raw=true) и [описание 1.3](docs/TRANSIT_1_3.md).

## Стабильный релиз и история

**Z-Bend 0.1.0 для Blender 5.3.0** — первая рабочая версия, принятая автором после ручного тестирования TEST24. Она включает Selective/Final Position, Only Selective во всех Preview, Cleanup Cut Vertices, совместную работу Straight Margins и Freeze, исправленное правило R42 (0.02 только для конфликтующих входов). Алгоритмы, параметры и номера сокетов совпадают с принятым TEST24; изменено только версионное оформление. [Релиз 0.1.0](https://github.com/OleksGubanov/Z-Bend/releases/tag/v0.1.0) · [Скачать z_bend.py](https://github.com/OleksGubanov/Z-Bend/releases/download/v0.1.0/z_bend.py) · [Состояние проверок и ограничения](docs/RELEASE_0.1.0.md) · [Предыдущий стабильный эталон pre.5](https://github.com/OleksGubanov/Z-Bend/releases/tag/v0.1.0-pre.5)

> **Разработка без GitHub Actions.** Actions отключены; не включать и не использовать платные сервисы. [Локальный pipeline](docs/LOCAL_PIPELINE.md) заменяет исторические CI-инструкции ниже. После выпуска 0.1.0 не менять принятую версию. Оптимизация в независимых исследовательских ветках с A/B против 0.1.0; прежние pre.5 и TEST17/22/24 сохраняются.

Скачайте приложенный к нужной версии `z_bend.py`, выберите меш в Object Mode, откройте скрипт в Text Editor и нажмите **Run Script**. Каждый запуск создаёт отдельный модификатор. Для сравнения двух версий включайте по одному Z-Bend на одном и том же меше.

Z-Bend — неразрушающий Geometry Nodes модификатор для преобразования прямых low-poly модулей в изогнутые. Исходный меш может иметь UV, материалы и текстуры, но они не обязательны. Модификатор работает с геометрией, а не с UV или материалами. Python нужен для автоматической сборки и организации нод; вычисление модификатора выполняется в GN.

## Правила агентов
[AGENTS.md](AGENTS.md) — обязательный протокол согласования и работы с документацией, включая принятие заранее записанной рекомендации при пропуске вопроса.

## Исторические контрольные снимки
- [Pit Stop №1 — 25.11.2026](docs/PIT_STOP_01.md): согласованный функционал, архитектура, оставшаяся очередь и этапы готовности после раунда 17.
- [Pit Stop №2 — 26.11.2026](docs/PIT_STOP_02.md): состояние после R29/аудита №11, критический путь и предложенные этапы первых внутренних тестовых скриптов; генератор не разрешён.
- [Pit Stop №3 — 27.11.2026](docs/PIT_STOP_03.md): аудит G3-07 по фактическому коду и проверкам Blender 5.3.
- [Pit Stop №4 — 28.11.2026](docs/PIT_STOP_04.md): актуальный аудит G3-46, остаток реализации, критический путь и критерии допуска к ручной проверке.

## Документация

Порядок чтения при продолжении работы без истории чата:
1. [Действующие требования](docs/REQUIREMENTS.md) — единый сводный контракт утвержденных решений.
2. [Открытые вопросы](docs/OPEN_QUESTIONS.md) — очередь согласования, нерешенные альтернативы и технические пробелы.
3. [Карта проекта](docs/DESIGN_MAP.md) — связи геометрических блоков, инварианты, этапы и условия перехода.
4. [Каталог функций](docs/FEATURES.md) — постоянные ID F01–F65, назначение и статус функций.
5. [Опросник](docs/QUESTIONNAIRE.md) — история восстановленных и последующих вопросов, ответов и пересмотров; новые вопросы записываются до отправки автору.
6. [Архитектура и журнал решений](docs/ARCHITECTURE.md) — подробная история, проект стадий и исторические источники.

Сводный контракт не является завершенным математическим ТЗ. При неоднозначности применять протокол AGENTS.md; история не должна отменять позднейшие явно утвержденные решения. После согласования обновлять контракт, каталог, опросник, карту, журнал и открытые вопросы по необходимости.

**Историческая точка проектирования (до реализации):** раунды 18–27 согласованы; R29 действует, раунды 28–30 / Q136–138 закрыты (все A). [Интерфейс](docs/SOCKET_MANIFEST.md), [адаптивный layout](docs/GN_LAYOUT.md), [математические контракты](docs/MATH_CONTRACTS.md), [Bundle contracts](docs/BUNDLE_CONTRACTS.md), [план приемки](docs/VALIDATION_PLAN.md), [остаток проектирования](docs/REMAINING_POOL.md). Раунд 24 закрыт, все A. Раунд 25 (122–133) закрыт, R22: [аудит опциональности и зависимостей](docs/OPTIONALITY_AUDIT_01.md) одновременно с численным анализом M04/M05/M06. 41 публичных логических socket вместо 52, Extra Cuts исключены, Invert Bend независим, [математический аудит №2](docs/MATH_AUDIT_02.md), [аудит №3 — Manual Mapping](docs/MATH_AUDIT_03.md): конечная кусочно-полиномиальная inverse-anchor model, 12k witnesses, 8k arbitrary cases; joint Snap ranking and clamp still pending. [Аудит №4 — signed/asymmetric guide и сечения](docs/MATH_AUDIT_04.md): 2205/2205 equal-chord numerical grid, stable miter/endpoint formulas, Q134 закрыт (134 A, R23: общие алгоритмы). [Аудит №5 — совместный Snap и Manual](docs/MATH_AUDIT_05.md): 4400 range-filter ranking tests, 6000 two-snapped correction interval tests, Q135 закрыт (135 A, R24: сохранить Manual при совместимом Snap). [Аудит №6 — общий Mapping domain и Planar Supports](docs/MATH_AUDIT_06.md): 9600 trials / 470400 direct comparisons across four assignments, exact block plane-range certifier and scope ambiguity. Global ranking/precision and native slicing still pending. [Аудит №7 — ±180°, шов Slicer и центральная триангуляция](docs/MATH_AUDIT_07.md): 1344 Radius cases, 1280 self-symmetric polygons vs exhaustive; seam matching/batching research rejected in R26. R26: простой Merge by Distance 1e-6 на текущей плоскости/исходном острове; без дополнительных защит суб-EPS authored vertices. R25: Angle −180…+180°; выше 120° не рекомендовано, без специальной обязательной защиты. R26/R25/R24/R23 уточняют R22; имеют приоритет над прежними вариантами. [Первый математический аудит](docs/MATH_AUDIT_01.md) — частичная численная проверка, не доказательство работы GN. Математическая разрешимость сложных случаев и Blender 5.3 API требуют дальнейшей проверки. Поставка Z-Bend — только Python generator/script. Внутри скрипта mini-orchestrator, без обязательной внешней зависимости; отдельный addon не начат. Код Z-Bend не начат. [Аудит №8 — M08 correspondence и Alternate parity](docs/MATH_AUDIT_08.md): 1000 pair fixtures, 3000 graph fixtures и 600 regular strip chains; conforming 9-quad counterexample. 136 A (Р27): при конфликте чётности компонент использует обычный Symmetric + диагностику; прочие компоненты Alternate. R26 без изменений. [Аудит №9 — global interval ranking](docs/MATH_AUDIT_09.md): 4000 abstract feasible-domain cases и 1500 global tolerance-band cases, 0 discrepancies vs enumeration. 137 A (R28): при необходимой Manual correction сохранять Width насколько возможно, затем Bias. [Аудит №10 — R28 fixed-q allocation](docs/MATH_AUDIT_10.md): 4700 exact polygon comparisons, 40500 round-trips, 217 joint finite-lattice fixtures (2619 pairs); 138 A (R29) — count violated active snapped directions before symmetry/Manual/Distance. [Аудит №11 — M07 Triangle Slicer](docs/MATH_AUDIT_11.md): 8400 exact convex partition scenarios; 288 pairs of isolated legacy Blender 4.3.2 FAST Boolean modifier operations. FACE provenance and material checks passed, but missed nonmanifold cuts and large-scale plane-distance errors remain; R26 unchanged. Blender 5.3 FLOAT/Join/Merge not verified. [Аудит №12 — непрерывная совместимость Mapping](docs/MATH_AUDIT_12.md): <=6 residual extrema per q, 10000 exact comparisons, 800 continuous cases, 14652 rational sample comparisons, 534 recovered witnesses. Algebraic reference, not runtime; combined rank/float32/GN remain. [Исторический Blender feedback H01–H07](docs/HISTORICAL_REGRESSIONS.md) — регрессионные fixtures по сообщениям автора, без переноса старой семантики. [Аудит №13 — Guide и сечения](docs/MATH_AUDIT_13.md): 3888 legacy BMesh wire paths, 945+945 equal-chord numerical shapes (PCR candidate), affine local section determinant and 28080 cases; actual Mesh Bevel 5.3/Profile compatibility pending. [Аудит №14 — точные ±180° и guards](docs/MATH_AUDIT_14.md): R25 confirmed no clamp to 179°, 2200 precision cases/450 exact profiles/10800 illustrative paths; [M09 guard contracts](docs/GUARD_CONTRACTS.md). [Аудит №15 — численные события Mapping](docs/MATH_AUDIT_15.md): 6605 polynomial/cell pairs across same 800 problems, 1744/1744 root occurrences covered, 1468 unique-simple certificates; 42 separate stress polynomials. [План реализации D06](docs/MAPPING_SOLVER_PLAN.md): one MappingSolution pipeline and uncertainty/verification gates. [Аудит №16 — интеграция Mapping/Snap](docs/MATH_AUDIT_16.md): 360 exact continuous station-set problems, 334 exact winners incl 81 irrational, 192/192 witnesses, 584 algebraic events vs independent polygon, Q137/Q138/R24 and separate unsnapped fixture. [Аудит №17 — зеркальная триангуляция](docs/MATH_AUDIT_17.md): 1000 pairing collections/17002 faces, 1200 shared triangulation fixtures vs exhaustive, 5000 abstract quad method mappings. [План D11 и диагностические пробы](docs/TRIANGULATION_PLAN.md): native quad route candidate, arbitrary n-gon topology emission pending. [Native diagnostics 01](docs/NATIVE_DIAGNOSTICS_01.md): автор разрешил изолированные P01–P06; actual Blender 4.3.2 GN baseline 30 scoped records (25 pass/4 fail/1 unsupported), 129/129 quad diagonals, actual two-cut Repeat, CORNER source reference candidate; [diagnostic script and instructions](docs/diagnostics/README.md). Legacy 4.3.2 — только история, не приемка. [Обязательный gate Blender 5.3 и handoff](docs/BLENDER_53_TEST_GATE.md): нативный запуск целевой версии ожидается, 12/12 host-only tests gate прошли. Mapping representation, n-gon plan emission, UI/Bundle and native acceptance remain; см. первый внутренний checkpoint; полная сборка ещё не готова.

## Правила разработки
1. Текущие указания автора имеют приоритет над историческими версиями.
2. Историческая функциональность не переносится автоматически. Противоречия и альтернативы обсуждаются по AGENTS.md; пропущенный вопрос с заранее записанной рекомендацией считается согласованным при ответе на раунд.
3. Сначала утвердить семантику функций, интерфейс, математический контракт, порядок стадий и критерии проверки. Автор явно разрешил создание генератора 26.11.2026; незавершённые технические стадии не заменять приближённым Result.
4. Не читать, переопределять, восстанавливать или корректировать UV и материалы собственным алгоритмом. Использовать естественный перенос данных средствами геометрических операций Blender.
5. Не менять утвержденный принцип пары Bent/Flat Guide и Triangle Slicer без отдельного согласования.
6. Статический анализ и численные тесты не заменяют реальную оценку GN в Blender. Не объявлять релиз готовым до проверки автором.

**Нативные тесты — исключительно Blender 5.3.x.** Будущая совместимость — пожелание, не разрешение на проверку в другой ветке. Ручная проверка автором — только после всех обязательных автоматических тестов PASS. Номер будущего релиза, лицензия и окончательный состав параметров пока не назначены.

## Первый скрипт сборки (G3-01)
[z_bend.py](z_bend.py) — реальный автономный Python generator GN, внутренний checkpoint, создаёт отключённый диагностический модификатор. D01–D03 candidates, D04 five-point seed, D08 single-island X-plane primitive; D04 full bevel/equal chords, D05/D06/D07/D09–D13 остаются. [Статус, тесты и порядок продолжения](docs/IMPLEMENTATION_01.md). CI Blender 5.3.0 на qa branch run 45887974728: 24 PASS / 3 FAIL / 3 INCOMPLETE; никакого ручного допуска.

## G3-02 — направляющие
[Checkpoint G3-02](docs/IMPLEMENTATION_02.md): GN size decode Setback/Radius/Straight Length, exact ±180° seed, native Bevel candidate for symmetric round/flat profiles, guide-only seam stitching, ordered poly curve, Flat Guide S/Station/Role. General profiles/asymmetry, full guards, Mapping/Slicer integration remain. Host 18/18; native evidence for generator pending. Internal draft PR intended exclusively for observable Blender 5.3 CI; no merge/release/manual QA.

## G3-03 — асимметрия и профиль
[Checkpoint G3-03](docs/IMPLEMENTATION_03.md): подтвержденный G3-02 (8/8, 14/14), новый изолированный GN-кандидат профильного поля и совместного Newton/PCR решателя равных хорд на канонической native Bevel topology. Нативный checkpoint пройден: 12/12 категорий, 12/12 новых и 14/14 прежних guide fixtures, 630+630 field checks, 7 PCR systems; [run 45899844007](https://github.com/OleksGubanov/Z-Bend/actions/runs/45899844007). Общий CI красный, manual QA закрыт; general D04 candidate пока изолирован.

## G3-04 — особые формы и семантика станций
[Implementation 04](docs/IMPLEMENTATION_04.md): unified D04/D05 research candidate, ±1 sharp, zero/full setbacks, straight and defined exact ±180 cases, ordered semantic tags and removal of declared zero spans. Native 5.3.0: 13/13 scoped categories, 33/33 new fixture outcomes (28 geometries and five expected blocks), [run 45901369844](https://github.com/OleksGubanov/Z-Bend/actions/runs/45901369844). Overall gate red, no manual QA.

## G3-05 — автоматический Mapping
[Implementation 05](docs/IMPLEMENTATION_05.md): единая GuidePair → D06, все три Length Mode, unsnapped Freeze, точный автоматический anchor, paired knots и inverse stations. 14 scoped native categories pending; Manual/Snap/Margins, D07–D13 and overall gate open.

Initial run [45902619139](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902619139), code 07841ef: actual 5.3.0 build 02f0899d78e3; 13/14 scoped categories, 29/30 Mapping outcomes. Trial 18 (Custom Length 0.01, source span 4, Bend Middle alignment) exposed inverse cancellation: guide station at represented anchor maps to 0.00002384185791015625 rather than 0. The overall gate is still closed. Original evidence archived in diagnostics/results (suffix 07841ef); source and fixture digests verified. Follow-up evaluates the same affine free class relative to the known interior Origin/anchor pair, keeping paired boundaries exact; no extra station or product policy. Exact represented anchor roundtrip and actual station inverse now separately asserted. Roundtrip of an arbitrary FLOAT S has unavoidable half-ULP quantization amplified by inverse slope; test bound is point-specific, derived from actual paired knots, with the prior 2e-5 floor retained; independent oracle knot/station/forward thresholds unchanged. Follow-up native run pending; represented continuity/error bounds at extreme ratios remain open.

## G3-05 native evidence — iteration 02
[Run 45902983406](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902983406), tested code [df383ea](https://github.com/OleksGubanov/Z-Bend/commit/df383eac64bd1c21236247de52ca0c756f56db23), Blender 5.3.0 build 02f0899d78e3: **18/18 host, 14/14 scoped native checkpoint categories, 30/30 Mapping fixture outcomes** (23 defined maps + 7 expected blocked; scope guards are not completed Manual/Snap/Margins). Max tested paired knot error 2.21724e-7 BU; max tested FLOAT roundtrip error 2.37823e-5 BU within its 2.47956e-5 bound; independent forward/station/knot tolerances unchanged, actual represented interior anchor exact. Reports and per-trial data in diagnostics/results with suffix df383ea, verified source + fixture SHA-256. No change in R01–R29. Overall gate still FAIL: three scale100 rotated P02 failures, P01/P04/P06 incomplete; manual_qa_ready=false. Remaining D06: active Straight Margins, Manual Width/Bias and joint Snap ranking with represented precision guards; D07–D13 and guide stress/corner cases pending. No release, no manual testing.

## G3-06 — Straight Margins
[Implementation 06](docs/IMPLEMENTATION_06.md): unsnapped Before→After GuidePair and Mapping integration; 15 scoped native categories pending. Overall gate closed.


## G3-07 — текущий checkpoint (27.11.2026)
[D08 ordered axis Repeat](docs/IMPLEMENTATION_07.md): single original island, validated order, no Result. G3-06 15/15 native checkpoint categories; G3-07 adds required repeat/attribute fixtures, large-scale seam topology currently FAIL. [Gate](docs/BLENDER_53_TEST_GATE.md). Manual/Snap D06 and remaining integration open; manual QA blocked.


## G3-08 — current checkpoint (27.11.2026)
[Isolated actual mesh deformation](docs/IMPLEMENTATION_08.md): Blender 5.3.0 native G09 15/15 outcomes (12 real deformed closed presliced meshes, 3 expected blocked), max positional error 5.313e-7 BU. Generator 17/18 categories including diagnostic collection; G08 still FAIL. Next D07 and first integrated path; Result disabled and manual QA blocked.


## G3-09 — current checkpoint (27.11.2026)
[Cut Plan and real cut-to-bend pipeline](docs/IMPLEMENTATION_09.md): verified 5.3.0; 4/4 standalone D07, 8/8 unsliced original open-island integration, 19/20 generator categories incl. diagnostic collection. G08 large-scale issue remains; root disabled, manual QA blocked. Next per-island restoration/bypass integration and remaining contracts.


## G3-10 — current checkpoint (27.11.2026)
[Original-island dispatch and Finish](docs/IMPLEMENTATION_10.md): Blender 5.3.0 native 5/5 integrated fixture outcomes (four selected + unchanged bypass, one exact all-False); 20/21 generator categories incl. diagnostic collection. Near-coincident disconnected islands remain separate; closed seam trim preserves native FACE/CORNER/UV/material transfer, 44 vertices/42 faces. R26 unchanged. Root disabled, G08 large-scale failures remain, manual QA blocked. Next D06 Manual/Snap and broader integration regression.


## G3-11 — current checkpoint (27.11.2026)
[Fixed-placement Manual Mapping and paired knot field](docs/IMPLEMENTATION_11.md): Blender 5.3.0 native 13/13 new outcomes (8 defined maps, 5 expected scope/allocation blocks), 21/22 generator categories incl. diagnostic collection. Width/Bias and Freeze at validated fixed q tested; free-interior placement, physical saturation, joint Snap and actual Manual cut/deformation integration still open. Result disabled, overall gate FAIL.


## G3-12 — current checkpoint (27.11.2026)
[Actual Manual cut/deform integration](docs/IMPLEMENTATION_12.md): Blender 5.3.0 native 8/8 integration outcomes (7 defined meshes, 1 scope guard), fixed Manual 14/14 outcomes (9 defined maps, 5 blocks); generator 22/23 incl. diagnostic collection. Closed trim 44 vertices, 42 faces, all 84 edges and native UV/material intact. Exact interior anchor at q_auto and neutral equivalence tested. General joint Manual/Snap, physical saturation and remaining D10–D13 open; root disabled, overall gate FAIL.

## G3-13 — current checkpoint (27.11.2026)
[Snap Straights on immutable before-margin stations](docs/IMPLEMENTATION_13.md): Blender 5.3.0 native 22/22 new outcomes, 23/24 generator categories, host 18/18. Joint Previous/Nearest/Next rank, inactive sides, reserve 0.02 BU and actual After guide tested; max tested error 1.668e-7 BU. Exact represented rank only; near-symmetry/tolerance and performance stress remain. Next combined Freeze Snap / Manual placement. G08 scale100 failure persists; root disabled, overall gate FAIL, manual QA blocked.

## G3-14 — current checkpoint (27.11.2026)
[Fit Snap Freeze + Manual](docs/IMPLEMENTATION_14.md): Blender 5.3.0 native 21/21 scoped outcomes (13 maps, 8 expected blocks), 24/25 generator categories, 18/18 host. Joint rank on actual After-Margins guide, exact selected knots and protected 1:1, changed margins and partial Next conflicts tested. Max tested error 2.384e-7 BU. Fit q=0 branch only; Original/Custom joint search and physical saturation open. G08 scale100 FAIL persists, root disabled and overall manual QA gate closed.

## G3-15 — current checkpoint (27.11.2026)
[Fit joint Snap to actual cut/deform pipeline](docs/IMPLEMENTATION_15.md): native Blender 5.3.0 13/13 new outcomes (11 actual meshes, 2 expected blocks), 25/26 generator categories, 18/18 host. Shared internal D06→D09 group, closed trim watertight (28 vertices/26 faces/52 edges), two near-coincident original islands independent, native UV/material transfer, max tested positional error 1.758e-7 BU. Original/Custom coupled solver and physical saturation open; G08 scale100 FAIL persists, Result bypass-only and manual QA gate closed.

## G3-16 — current checkpoint (27.11.2026)
[Fixed exterior Origin joint Snap Freeze](docs/IMPLEMENTATION_16.md): original/custom with Origin outside/on source boundaries, exact occupied length/anchor and original immutable guide station rank. Native 5.3.0 17/17 outcomes (13 actual meshes, 4 scope/representation blocks), 26/27 generator categories, 18/18 host. Initial root node-name regression fixed and rerun. Neutral interior and proven-empty fallback next; general Manual continuous placement, saturation, scale100 and product gate open. Result remains disabled.

## G3-17 — current checkpoint (27.11.2026)
[Fixed placement extension and proved-empty fallback](docs/IMPLEMENTATION_17.md): neutral Original interior Origin and agreed diagnostic unsnapped Freeze for strictly disjoint guide/occupied domain. Native 5.3.0 13/13 outcomes (10 meshes, 3 expected blocks; 4 actual fallbacks, 7 neutral interior including one fallback), 27/28 generator categories, 18/18 host. General nonneutral interior/Custom placement and saturation remain open. No Result delivery or manual QA.

## G3-18 — current checkpoint (27.11.2026)
[Exact request-distance witness](docs/IMPLEMENTATION_18.md): native Blender 5.3.0 28/29 generator categories, new scoped witness 10/10 (7 actual meshes; 3 guards), host 18/18. General joint continuous placement, R28 correction/saturation, D08 large-scale numerical failures, D10/D11 and final product acceptance remain open. Result disabled; no manual QA, release or merge. No changes based on UVPackmaster.

## G3-19 — current checkpoint (27.11.2026)
[Follow Profile Supports](docs/IMPLEMENTATION_19.md): actual Blender 5.3.0, 30/31 generator categories, 20/20 new scoped trial outcomes (10 actual sliced/deformed meshes, 8 defined plan cases, 2 expected guards), host 18/18. Planar Supports next; continuous D06/R28/saturation, large-scale precision, symmetry, final integration and mandatory V01–V16 remain open. Root Result is disabled/bypass-only; no manual QA, release or merge.

## G3-20 — current checkpoint (27.11.2026)
[Planar Supports and shared Triangle Slicer](docs/IMPLEMENTATION_20.md): actual Blender 5.3.0, 32/33 generator categories, 19/19 new scoped trial outcomes (5 actual cutting fixtures, 3 no-ops, 10 integrated native meshes, 1 expected guard), host 18/18. Both support placement modes operate in tested scope. Continuous joint D06/R28/saturation, large-scale FLOAT precision, D11 symmetry, D12/D13 integration and mandatory V01–V16 remain open. Root Result disabled/bypass-only; no manual QA, release or merge.


## G3-21 — confirmed checkpoint (27.11.2026)
[Native triangulation emitter and source CORNER lineage](docs/IMPLEMENTATION_21.md): Blender 5.3.0, 34/35 generator categories, 17/17 new trials (12 emitter, 5 integrated lineage), 18/18 host. Native Beauty and certified quad diagonal emission proven in scope, max reference error 1.1921e-7 BU. Real matching and Alternate not yet product paths. Root disabled/bypass-only; full gate still blocked.

## G3-22 — confirmed checkpoint (27.11.2026)
[Reciprocal quad cycle witness](docs/IMPLEMENTATION_22.md): diagnostic comparison of both source/final cyclic records for all candidates; explicit experimental tolerance. Native 5.3.0 35/36 generator categories, 34/34 FACE witness outcomes (2 native trials on 17 faces, independent exact/tolerant oracle), 18/18 host. Not a full symmetry classification or Result.



## G3-23 — confirmed checkpoint (27.11.2026)
[Planar quad common diagonal feasibility](docs/IMPLEMENTATION_23.md): actual Blender 5.3.0 36/37 generator categories; 14/14 diagonal masks and 38/38 extended cycle FACE outcomes, 18/18 host. Diagnostic planar/convex/concave masks and central invariance; no new tolerance or quality metric. Product gate remains blocked.


## G3-24 — confirmed checkpoint (27.11.2026)
[Forced native Symmetric quad candidate](docs/IMPLEMENTATION_24.md): actual joint cycle and diagonal validity -> native emission for unique feasible diagonals, explicit guards for choices outside scope. Native Blender 5.3.0 37/38 generator categories, 11/11 new trials (3 actual dynamically symmetric meshes, 1 existing triangle, 7 guards), 18/18 host. D11 unique planar pair/central diagonal candidate proven; actual plane derivation, tolerance, general quality, n-gon and Alternate remain open. No Result routing.

## G3-25 — confirmed checkpoint (27.11.2026)
[Native Beauty diagonal witness](docs/IMPLEMENTATION_25.md): inspect actual native diagonal choice on diagnostic branch, retaining original topology. Native Blender 5.3.0: 38/39 generator categories; 136/136 quad witnesses in 4/4 native trials, 18/18 host. No quality policy or Result routing change.


## G3-26 — first evidence (27.11.2026)
[Actual mapped reflection witness](docs/IMPLEMENTATION_26.md): plane from actual mapped endpoints and breakpoint checks of D09 function, separate actual post-support face pairing. Native 5.3.0: 7/8 trials PASS, real partial correspondence 4/7; invalid expectation for width=-100 with two Freeze sides retained and corrected with an independent known-invalid fixture in G3-27. 38/40 generator categories; no product tolerance or Result routing.


## G3-27 — confirmed checkpoint (27.11.2026)
[Compatible native quad plan](docs/IMPLEMENTATION_27.md): forced and mutually compatible native choices, genuine proven unmatched/ambiguous and no-common fallbacks in scoped geometry, unresolved guards. Native Blender 5.3.0: 20/20 quad plan and 9/9 corrected actual reflection trials; 40/41 generator categories, 18/18 host. Stable geometric quality tie and unresolved general topology remain open.

## G3-28/29 — confirmed checkpoint (27.11.2026)
[Native Alternate parity](docs/IMPLEMENTATION_28.md) and [actual regular strip topology witness](docs/IMPLEMENTATION_29.md): certified graph component phase solver and actual mesh edge incidence classification, independently scoped diagnostics. Native Blender 5.3.0: 102/102 graph components, 3/3 actual edge incidence trials, 42/43 generator categories, 18/18 host. Strip graph construction and Result remain unimplemented.

## G3-30 — confirmed checkpoint (27.11.2026)
[Native longitudinal strip membership](docs/IMPLEMENTATION_30.md): synchronous exact integer label propagation across certified actual longitudinal edges; independent DFS fixture oracle. Native 5.3.0: 4/4 trials, 12 actual strips, 43/44 generator categories and 18/18 host. No root/quality tie chosen or public behavior change.

## G3-31 — initial native evidence (27.11.2026)
[Actual quotient graph and component phase witness](docs/IMPLEMENTATION_31.md): private graph construction from certified strip labels and transverse edge incidences, mask intersection, geometric-root witness, native parity solver. Native 5.3.0: 6/7 graph fixture trials; one failure in exact private graph position after merge, corrected and verified 7/7 in G3-32; initial 43/45 generator categories. No product routing.

## G3-32 — confirmed checkpoint (27.11.2026)
[Actual Alternate emission witness](docs/IMPLEMENTATION_32.md): exact strip graph lookup, mirrored diagonal transfer, witnessed R27 ordinary fallback, active native emitter and guard fixtures. Native 5.3.0: 6/6 actual Alternate emission trials, 3 accepted meshes with 80 triangles, 7/7 corrected graph trials, 46/47 generator categories and 18/18 host. No full product triangulation or Result.

## G3-33 — confirmed checkpoint (27.11.2026)
[General polygon cycle witness](docs/IMPLEMENTATION_33.md): exact native variable boundary count and actual reciprocal cyclic correspondence, independent exhaustive mixed-polygon fixture oracles. Native 5.3.0: 6/6 trials, 52 face outcomes, 47/48 generator categories and 18/18 host. Still does not emit arbitrary n-gon plans.

## G3-34 — confirmed checkpoint (27.11.2026)
[Strict convex polygon domain and native modes](docs/IMPLEMENTATION_34.md): actual boundary certification, native Beauty/Clip reciprocal triangle set witness. Native 5.3.0: 4/4 trials, 49 actual face outcomes, Beauty compatible 23/37 and Clip 5/37 certified convex reciprocal faces. 48/49 generator categories, 18/18 host. No arbitrary diagonal emitter or product routing.

## G3-35 — initial native attempt (27.11.2026)
[Simple planar and common interval feasibility](docs/IMPLEMENTATION_35.md): actual segment boundary certificate and native interval DP for distinct reciprocal polygons, independent exhaustive triangle oracle. Initial native build blocked by Blender node-name truncation; 48/50 categories, no geometry evaluation. Corrected in G3-36: 4/4 actual common-feasibility trials, 28 face outcomes. No arbitrary n-gon plan emission.

## G3-36 — confirmed checkpoint (27.11.2026)
[Selected-polygon proxy emission experiment](docs/IMPLEMENTATION_36.md): native selected FACE triangulation from independently supplied proxy boundaries followed by exact point restoration, no separation, weld or layer reconstruction. Native 5.3.0: 9/9 unique proxy plans, 18/18 native mode trials with exact restoration; 51/52 generator categories and 18/18 host. Arbitrary proxy generation not solved.

## G3-37 — confirmed diagnostic checkpoint (27.11.2026)
[Finite native proxy atlas diagnostic](docs/IMPLEMENTATION_37.md): host-proof catalogue 20 templates covers 193 labeled plans of 5–8 corners; actual GN lookup exhaustive fixture, no public n-gon limit or product routing. Native 5.3.0: 193/193 requests, 4/4 expected guards; 52/53 generator categories, 18/18 host; G08 repeat still failing.

## G3-38 — confirmed scoped native evidence (28.11.2026)
[D13 scoped preview selector and internal automatic Result path](docs/IMPLEMENTATION_38.md): native selection of six supplied stage payloads with object-space transform, guide mesh + points and branch-local cleanup; actual default automatic D06–D12 connected to a private diagnostic D13 node, not Group Output. Bounds/Finalized Flat Guide generation remains blocked. Host 18/18; Blender 5.3.0 54/55 categories, 30/30 D13 selector trials and 5/5 actual root trials (22 vertices, 10 faces, exact bypass). G08 repeat remains FAIL. No change to product gate.

## G3-39 — confirmed native evidence (28.11.2026)
[Native partition postcondition and exact dyadic cutter experiment](docs/IMPLEMENTATION_39.md): sticky validity through ordered axial/Planar repeats and original-island dispatch; detect actual faces straddling cut beyond the unchanged R26 EPS, retained ambiguous FACE provenance and total source loss. No repair or fallback; historical raw failing fixtures retained. Separate dyadic cutter geometry experiment in five-variant matrix, rejected (4/7 vs direct circle 5/7). Host 18/18; native 55/56; 9/9 new guard fixtures and 9 invalid-plan checks PASS. G08 raw repeat still FAIL.


## G3-40 — confirmed isolated implementation (28.11.2026)
[Canonical full-domain Flat Guide row/wire candidate](docs/IMPLEMENTATION_40.md): actual D07 full union, exact one-to-one mesh wire with role metadata and strict filtering for each original island. New fixture covers ordinary/optimized/Follow Profile, endpoint and zero-span intervals, upstream guard, and a cross-boundary support cluster that differentiates the old restricted planner from canonical-first filtering. No root routing or change to requirements. Host 18/18; native 56/57, new Flat Guide fixture 8/8 PASS.


## G3-41 — confirmed internal root integration (28.11.2026)
[Unified requested Mapping and canonical Flat Guide pipeline](docs/IMPLEMENTATION_41.md): four request-selected mapping paths (automatic, fixed Manual, Fit snapped, other snapped) feed one actual internal D06–D13 chain. Finalized canonical row table now supplies every original island’s strict cut filter and the actual Flat Guide preview; separate repeated planning removed from this root route. R85 global dedup first, no fallback. Extended existing root fixture only; host 18/18, native 56/57; actual root 8/8 PASS. Bounds, unresolved D06/D11 scopes and G08 gate remain blocked. Public modifier disabled.


## G3-42 — confirmed topology and bounds integration (28.11.2026)
[Requested native topology and actual Bounds reference](docs/IMPLEMENTATION_42.md): actual reciprocal quad plan and Alternate graph chain integrated into requested D11 route; only exact straight reflection context, not a new product tolerance. All-triangle identity, explicitly requested Beauty and disabled pass-through remain native. D13 Bounds displays Actual, Design and conservative padded Effective/Actual envelope wires from real Prepare values. Existing root/Alternate fixtures adapted, no added test categories. Host 18/18; native 56/57; root 10/10 and Alternate 6/6. General D11/M06 and R26 numerical blockers remain; no public output or release.


## G3-43 — native n-gon topology integration (28.11.2026)
[Actual certified n-gon stage](docs/IMPLEMENTATION_43.md): consume the actual native n-gon triangulation measured by reflection/child-set checks; accept authorized unmatched/ambiguous, proved no common planar triangulation or certified convex reciprocal actual triangle sets. No re-emission and no invalid fallback. Quads are unchanged for their existing solver. Same mandatory test inventory, host 18/18; native 55/57 (G08 repeated FLOAT cuts and a fixture variable-shadowing error in G11). Arbitrary compatible triangulation emission is still open, exact reflection context only.


## G3-44 — unsnapped Manual placement (28.11.2026)
[Analytic preserved interior placement](docs/IMPLEMENTATION_44.md): use the same fixed-q paired allocator after solving the neutral-Width, zero-Freeze, interior-Bend-Anchor two-shoulder problem in GN. Exact forward Origin and positive represented intervals remain required. Fix the G3-43 n-gon fixture reference; no test categories added. Host 18/18, native 52/57: four construction failures from duplicate q/r interface keys, persistent G08 failure; corrected G11 native n-gon integration passed. All other unresolved cases remain blocked.


## G3-45 — affine interior anchor solver (28.11.2026)
[Preserved Manual placement across three overlap regimes](docs/IMPLEMENTATION_45.md): fix duplicate logical socket keys and extend the actual unsnapped Mapping solver to admissible non-neutral Width and partial bend overlap, with no Freeze and the Origin anchored strictly inside the bend. Exactly one represented root, exact requested length, valid positive classes and exact actual Origin are mandatory. Same native categories; host 18/18, native 56/57 (only persistent G08); G06 20/20, including all six new analytic examples, and root 10/10.


## G3-46 — unsnapped active Freeze placement (28.11.2026)
[Preserved placement with protected bend overlap](docs/IMPLEMENTATION_46.md): extend the interior anchor solver to effective Freeze intervals; use the complete requested bend width including frozen overlap and solve the piecewise linear/quadratic anchor equations, with exact positive classes, occupied length, Freeze spans and Origin. Same required test categories; host 18/18, native 56/57 (G08 only); preserved Manual fixture 24/24, root 10/10.


## G3-50 — TEST 01 (28.11.2026)
[Первая ручная тестовая сборка](docs/IMPLEMENTATION_50.md): G3-47–50 объединены; фактический Result и шесть Preview выведены в публичный Group Output, невалидный selected Result исключается с сохранением bypass и stage warnings. Все 41 input сохраняются; modifier включается после успешной сборки, при ошибке disabled. CPython syntax + 18/18 host tests; для TEST 01 Blender/CI не запускались. Исторические G3-46 56/57 native и 24/30 probes не являются результатом TEST 01. Product acceptance закрыта.


## G3-51 — TEST 02 (28.11.2026)
[Исправление публичного интерфейса после ручного теста](docs/IMPLEMENTATION_51.md): завершить интерфейс и enum propagation до назначения node_group; явно выставить и прочитать 41 значение через 5.3 modifier.properties.inputs.<identifier>.value; при ошибке не активировать modifier. Axis T/T^T unchanged (R02), actual public axis/preview controls added to existing root fixture. Host 18/18, native run not performed.

## G3-52 — TEST 03 (28.11.2026)
[Исправление осей](docs/IMPLEMENTATION_52.md): R30 уточняет R02; X/Y/Z — локальные оси вращения, default Z. D03/D12/D13 используют одну обратимую таблицу legacy. 18/18 host; Blender/CI не запускались, остальные возможности не приняты.

## G3-53 — TEST 04 (28.11.2026)
28.11.2026: автор подтвердил корректность трёх осей TEST 03. На его modular wall в Sliced Mesh и Result видны длинные паразитные рёбра; при 66 faces наблюдались 2108 points и 1169 edges. Не считать другие функции принятыми. Оси R30 не изменять.
D08: restored analytical bounding triangle (4.0.9 rev2 / 5.1.0) using Mesh Circle(3)/N-Gon and Set Position; after proven cutter FACE removal and Join, remove all face-less edges then face-less points from D02's guaranteed surface-only selected branch; perform R26 current-plane Merge (1e-6) within each Repeat, and repeat incidence cleanup after Merge. Existing original loose geometry is isolated in unchanged bypass. Shared Planar support cutter receives the same fix. No collinear dissolve, UV restoration, global weld, new solver or tolerance. [Implementation 53](docs/IMPLEMENTATION_53.md). Host 18/18 and syntax only; native acceptance pending.

## G3-54 / TEST 05 — Show Bounds (28.11.2026)
28.11.2026: автор пока не видит артефактов нарезки TEST 04; это предварительное наблюдение, не полное подтверждение качества. Просит отдельную опцию настройки Bounds с исходным мешем и каркасом заданных габаритов вместо нескольких диагностических коробок.
Bounds / Show Bounds — Boolean, OFF, доступен в Auto и Custom. В viewport заменяет любой Preview на исходную входную геометрию без изгиба, разрезов, зеркалирования и изменения исходных атрибутов + единственный каркас активных Design Bounds (8 vertices, 12 edges, без faces). В Auto это Actual выбранной ветки; в Custom — введенные Min/Max в рабочем пространстве после Mirror/Axis (51 A); каркас возвращается в локальное пространство исходного меша обратными преобразованиями. Actual и Cutter Envelope отдельно не визуализируются. При неопределенных bounds показывать исходный меш без каркаса и предупреждение. Render сохраняет обычный выбранный Preview; перед Apply выключить Show Bounds. Никаких изменений математических bounds, нарезки или ориентации.
[Implementation 54](docs/IMPLEMENTATION_54.md). Host 18/18 и синтаксис; Blender и native fixtures не запускались.

## G3-55 / TEST 06 — release candidate (28.11.2026)
28.11.2026: автор TEST 05 сообщил, что остальные функции в его ручной проверке в целом отработали очень хорошо; Beauty работает; Symmetric при изгибе скрыл mesh с D11 warning; Bend Width слишком чувствителен (до 10000%); обсуждает отсчет Straight Margins от внешних концов плеч. Просит зафиксировать рабочую версию, довести небольшие исправления до релиза, затем оптимизировать.
G3-55/TEST 06: Bend Width UI range -100…+100%, step 0.1 если доступен в RNA target snapshot; без нового math clamp. D11: убрать angle==0 и обязательный global reflection certificate, использовать defined candidate plane и actual reciprocal source/final cycles, сравнение 1e-5 BU только для D11 (не Merge). Projected orientation checks для quad; общий допустимый diagonal mirror, при двух вариантах выбирать по канонической геометрической стороне, native Beauty quality и геометрический tie-break. Unmatched/ambiguous и невозможная зеркальная диагональ — ранее согласованный Beauty. Центральный quad без инвариантной диагонали — Beauty/geometric tie. Неразрешенный D11 не уничтожает корректный bent mesh: явно показывать untriangulated bend с предупреждением; не подменять Symmetric целиком Beauty и не возвращать исходный меш. D04–D10, R26, R30/R31 и текущий R07 не изменены.
Недостатки: парные n-gons с несовместимой native triangulation, некоторые tied-centroid/degenerate quad cases, Alternate strip roots/parity и общая численная приемка остаются открыты. Изменения TEST 06 еще не проверены в Blender. Existing host 18/18 + syntax; existing native root fixture теперь проверяет curved Symmetric, не запускалась. Это кандидат на первый полноценный релиз, а не опубликованный stable. Релиз после ручного подтверждения измененного Symmetric и Bend Width. Optimization — следующий этап после baseline.
[Implementation 55](docs/IMPLEMENTATION_55.md).

## G3-56 / TEST 07 — visible result on failure (28.11.2026)
28.11.2026: ручной TEST 05: при оси Y исходный modular wall намеренно заворачивается в себя; D09 D10 deformation / Deformation or Planar supports invalid скрывает всю выбранную геометрию. Автор требует всегда оставлять видимую геометрию и понятное объяснение. TEST 06 ещё не проверен. Самопересечение как таковое допустимо, не менять ориентацию/ограничивать геометрию.
G3-56 / TEST 07: D08/D10 repeat stores complete pre-Planar BentMesh and sticky AllDeformValid independently from FinalMesh/AllFinalValid, with nonempty per-island face check. Public D06-D10 pipeline recover=True selects full pre-support mesh only when Planar transaction fails; no partial rolled-back islands. D11 can still run on that complete bend; if it fails, use pre-D11 mesh and explicit message. D09/D10 separate status; root raw input switch for invalid Result or Preview. No change to actual D08 FLOAT cutter, local merge tolerance 1e-6, geometry deformation, supports location, or TEST 06 width/Symmetric changes. Additional complete bent accumulator may cost memory; profile in optimization phase.
Exact failed predicate on user's mesh is unknown: TEST 05 conflated D09/D10, plausible native FLOAT partition on folded mesh if Planar active. Code inspection confirms failed D10 partition invalidates all islands. No Blender or native CI run; existing host checks 18/18 and syntax passed. Existing root fixture adapted to visible unchanged raw input for invalid mapping/preview (not run). Manual check TEST 07 same asset, axis Y, Planar Start/End with positive gap, toggle supports; inspect bend visibility and separate warning. Native geometry and TEST 06 Symmetric acceptance still pending. Release candidate remains draft, no merge/publication.
[Implementation 56](docs/IMPLEMENTATION_56.md).

## G3-57 / TEST 08 — real symmetric triangulation (28.11.2026)
Author corrected interpretation of TEST 05: Beauty worked; both Symmetric modes failed to triangulate normal geometry and showed an error. No Beauty substitution observed. TEST 08 directly solves actual reciprocal quad diagonals independently of Beauty, using canonical geometric ordering and validates reciprocal choices; Alternate uses private station tolerance and actual mirrored non-strip quads, preserving R27. Actual n-gon candidates are checked for reflected child sets before use; general prescribed n-gons and unresolved roots remain open. Native output acceptance now checks all triangles, expected face count and unchanged vertex count; R32 recovery is not success. No Blender/native CI run; 18 existing host-only checks and syntax PASS. Manual acceptance still pending. [Implementation 57](docs/IMPLEMENTATION_57.md).


## G3-58 / TEST 09 — Straight Margins от внешнего конца (28.11.2026)
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.
G3-58 / TEST 09: endpoint conversion перед существующим D06 clamp/Snap; 42 sockets, defaults (0,0), независимые стороны сохранены. Синтаксис PASS; host 19/19, включая новую scalar expression regression (8 примеров). Исторические внутренние arc-distance fixtures явно используют прежний внутренний контракт; добавлены 14 endpoint native trials и проверка public RNA/Preview, нативно не запускались. Blender 5.3.x manual acceptance pending. TEST 06–08 исправления сохранены; draft only.
[Implementation 58](docs/IMPLEMENTATION_58.md).

## Эксперимент TEST 14
Эта ветка содержит экспериментальную очистку созданных Z-Bend паразитных вершин с маркировкой происхождения. Публичный pre.4 не изменён. [Описание, ограничения и native A/B](docs/CUT_VERTEX_CLEANUP.md).

## Эксперимент TEST 15
Уточнение TEST 14: маркировка происхождения рёбер по ID фактического реза и положительный критерий удаления точки. [Контракт и отчёты](docs/CUT_EDGE_PROVENANCE.md). Публичный pre.4 не меняется.

## TEST 16 / G3-68 — эксперимент локальной последовательной нарезки
[Описание и нативные замеры](docs/LOCAL_PEEL_SLICING.md). По авторскому решению вариант 3: левая готовая часть больше не поступает в Boolean; парная очистка обеих половин, сертификат общей границы, один финальный weld на исходный остров. 32/32 A/B, 192 паразитных точек → 0; TEST 15 и pre.4 сохранены. На 11–33 резах накладные расходы выше; приблизительное равенство на 65 и выигрыш на 129 в одном сравнительном fixture. Отдельный TEST draft, не stable.

## TEST23 / G3-75 — кандидат на заморозку рабочей версии
Автор подтвердил работоспособность опубликованного TEST22. R41 добавляет Advanced / Only Selective (OFF): все Preview по умолчанию показывают неизменённую обходную геометрию. Остальные алгоритмы не меняются. Локальная целевая проверка 97 native records, 36 host tests PASS; full gate и ручная проверка TEST23 не завершены. [Отчёт, QA, Straight Margins, план полировки](docs/TEST23_SELECTIVE_PREVIEW.md). Main/pre.5 и TEST22 не изменены; никаких Actions.

## Текущая точка продолжения после релиза 0.1.0

[Отчёт релиза](docs/RELEASE_0.1.0.md) · [Контракт R42 и TEST24](docs/TEST24_INPUT_RESERVE.md) · [План независимой оптимизации](docs/OPTIMIZATION_ROADMAP.md). Записи о TEST и pre-release выше — исторические, не текущая версия.

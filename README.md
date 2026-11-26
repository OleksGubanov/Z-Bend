# Z-Bend

**Статус: проектирование. Не релиз.** Начало нового проектного цикла: 25.11.2026.

Z-Bend — неразрушающий Geometry Nodes модификатор для преобразования прямых low-poly модулей в изогнутые. Исходный меш может иметь UV, материалы и текстуры, но они не обязательны. Модификатор работает с геометрией, а не с UV или материалами. Python нужен для автоматической сборки и организации нод; вычисление модификатора выполняется в GN.

## Правила агентов
[AGENTS.md](AGENTS.md) — обязательный протокол согласования и работы с документацией, включая принятие заранее записанной рекомендации при пропуске вопроса.

## Контрольные снимки
- [Pit Stop №1 — 25.11.2026](docs/PIT_STOP_01.md): согласованный функционал, архитектура, оставшаяся очередь и этапы готовности после раунда 17.
- [Pit Stop №2 — 26.11.2026](docs/PIT_STOP_02.md): состояние после R29/аудита №11, критический путь и предложенные этапы первых внутренних тестовых скриптов; генератор не разрешён.

## Документация

Порядок чтения при продолжении работы без истории чата:
1. [Действующие требования](docs/REQUIREMENTS.md) — единый сводный контракт утвержденных решений.
2. [Открытые вопросы](docs/OPEN_QUESTIONS.md) — очередь согласования, нерешенные альтернативы и технические пробелы.
3. [Карта проекта](docs/DESIGN_MAP.md) — связи геометрических блоков, инварианты, этапы и условия перехода.
4. [Каталог функций](docs/FEATURES.md) — постоянные ID F01–F65, назначение и статус функций.
5. [Опросник](docs/QUESTIONNAIRE.md) — история восстановленных и последующих вопросов, ответов и пересмотров; новые вопросы записываются до отправки автору.
6. [Архитектура и журнал решений](docs/ARCHITECTURE.md) — подробная история, проект стадий и исторические источники.

Сводный контракт не является завершенным математическим ТЗ. При неоднозначности применять протокол AGENTS.md; история не должна отменять позднейшие явно утвержденные решения. После согласования обновлять контракт, каталог, опросник, карту, журнал и открытые вопросы по необходимости.

**Текущая точка продолжения:** раунды 18–27 согласованы; R29 действует, раунды 28–30 / Q136–138 закрыты (все A). [Интерфейс](docs/SOCKET_MANIFEST.md), [адаптивный layout](docs/GN_LAYOUT.md), [математические контракты](docs/MATH_CONTRACTS.md), [Bundle contracts](docs/BUNDLE_CONTRACTS.md), [план приемки](docs/VALIDATION_PLAN.md), [остаток проектирования](docs/REMAINING_POOL.md). Раунд 24 закрыт, все A. Раунд 25 (122–133) закрыт, R22: [аудит опциональности и зависимостей](docs/OPTIONALITY_AUDIT_01.md) одновременно с численным анализом M04/M05/M06. 41 публичных логических socket вместо 52, Extra Cuts исключены, Invert Bend независим, [математический аудит №2](docs/MATH_AUDIT_02.md), [аудит №3 — Manual Mapping](docs/MATH_AUDIT_03.md): конечная кусочно-полиномиальная inverse-anchor model, 12k witnesses, 8k arbitrary cases; joint Snap ranking and clamp still pending. [Аудит №4 — signed/asymmetric guide и сечения](docs/MATH_AUDIT_04.md): 2205/2205 equal-chord numerical grid, stable miter/endpoint formulas, Q134 закрыт (134 A, R23: общие алгоритмы). [Аудит №5 — совместный Snap и Manual](docs/MATH_AUDIT_05.md): 4400 range-filter ranking tests, 6000 two-snapped correction interval tests, Q135 закрыт (135 A, R24: сохранить Manual при совместимом Snap). [Аудит №6 — общий Mapping domain и Planar Supports](docs/MATH_AUDIT_06.md): 9600 trials / 470400 direct comparisons across four assignments, exact block plane-range certifier and scope ambiguity. Global ranking/precision and native slicing still pending. [Аудит №7 — ±180°, шов Slicer и центральная триангуляция](docs/MATH_AUDIT_07.md): 1344 Radius cases, 1280 self-symmetric polygons vs exhaustive; seam matching/batching research rejected in R26. R26: простой Merge by Distance 1e-6 на текущей плоскости/исходном острове; без дополнительных защит суб-EPS authored vertices. R25: Angle −180…+180°; выше 120° не рекомендовано, без специальной обязательной защиты. R26/R25/R24/R23 уточняют R22; имеют приоритет над прежними вариантами. [Первый математический аудит](docs/MATH_AUDIT_01.md) — частичная численная проверка, не доказательство работы GN. Математическая разрешимость сложных случаев и Blender 5.3 API требуют дальнейшей проверки. Поставка Z-Bend — только Python generator/script. Внутри скрипта mini-orchestrator, без обязательной внешней зависимости; отдельный addon не начат. Код Z-Bend не начат. [Аудит №8 — M08 correspondence и Alternate parity](docs/MATH_AUDIT_08.md): 1000 pair fixtures, 3000 graph fixtures и 600 regular strip chains; conforming 9-quad counterexample. 136 A (Р27): при конфликте чётности компонент использует обычный Symmetric + диагностику; прочие компоненты Alternate. R26 без изменений. [Аудит №9 — global interval ranking](docs/MATH_AUDIT_09.md): 4000 abstract feasible-domain cases и 1500 global tolerance-band cases, 0 discrepancies vs enumeration. 137 A (R28): при необходимой Manual correction сохранять Width насколько возможно, затем Bias. [Аудит №10 — R28 fixed-q allocation](docs/MATH_AUDIT_10.md): 4700 exact polygon comparisons, 40500 round-trips, 217 joint finite-lattice fixtures (2619 pairs); 138 A (R29) — count violated active snapped directions before symmetry/Manual/Distance. [Аудит №11 — M07 Triangle Slicer](docs/MATH_AUDIT_11.md): 8400 exact convex partition scenarios; 288 pairs of isolated legacy Blender 4.3.2 FAST Boolean modifier operations. FACE provenance and material checks passed, but missed nonmanifold cuts and large-scale plane-distance errors remain; R26 unchanged. Blender 5.3 FLOAT/Join/Merge not verified. [Аудит №12 — непрерывная совместимость Mapping](docs/MATH_AUDIT_12.md): <=6 residual extrema per q, 10000 exact comparisons, 800 continuous cases, 14652 rational sample comparisons, 534 recovered witnesses. Algebraic reference, not runtime; combined rank/float32/GN remain. [Исторический Blender feedback H01–H07](docs/HISTORICAL_REGRESSIONS.md) — регрессионные fixtures по сообщениям автора, без переноса старой семантики. M02/M03 concrete guide, M07 target acceptance and M08–M11 pending.

## Правила разработки
1. Текущие указания автора имеют приоритет над историческими версиями.
2. Историческая функциональность не переносится автоматически. Противоречия и альтернативы обсуждаются по AGENTS.md; пропущенный вопрос с заранее записанной рекомендацией считается согласованным при ответе на раунд.
3. Сначала утвердить семантику функций, интерфейс, математический контракт, порядок стадий и критерии проверки. До этого не писать генератор.
4. Не читать, переопределять, восстанавливать или корректировать UV и материалы собственным алгоритмом. Использовать естественный перенос данных средствами геометрических операций Blender.
5. Не менять утвержденный принцип пары Bent/Flat Guide и Triangle Slicer без отдельного согласования.
6. Статический анализ и численные тесты не заменяют реальную оценку GN в Blender. Не объявлять релиз готовым до проверки автором.

Минимальная целевая версия — Blender 5.3; стремиться к совместимости с будущими версиями. Номер будущего релиза, лицензия и окончательный состав параметров пока не назначены.

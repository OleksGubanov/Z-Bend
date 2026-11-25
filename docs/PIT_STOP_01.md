# Z-Bend — Pit Stop №1

Дата: 25.11.2026. Контрольный снимок после раунда 17, до обсуждения Offset Bend / Uniform Fillet / Curve Depth.

**Статус: G0 — функциональное проектирование. Не релиз, не готовое ТЗ, не тестирование.**
65 зарегистрированных функциональных позиций F01–F65 (включая исключенные, исторические и отложенные); опросник дошел до вопроса 42 с уточнениями. Это не 65 реализованных функций и не процент готовности. Автор подтвердил итоговые визуализации раунда 17. Код нового цикла не начат.

## 1. Согласованный функциональный фундамент

| Блок | Что сформировано | Что еще требуется |
|---|---|---|
| Назначение | Неразрушающий Geometry Nodes modifier; Blender 5.3 минимум, будущая совместимость; Python только сборка и организация графа | Техническая проверка целевой версии и зависимости |
| Вход | Selective FACE default True, False bypass без weld; Realize OFF, loose geometry unchanged; Mirror XYZ и Flip Faces при нечетном числе осей; рабочие оси утверждены | Round-trip, неподдерживаемые компоненты |
| Bounds | Design/Actual/Envelope — разные сущности; выход за design по Y/Z расширяет envelope, по X продолжает плечи | Формулы auto/custom, fit и min/max |
| Bent Guide | 5 исходных точек; Length включает Setback; Setback/Radius/Straight Length; signed Profile, Segments >=1, равные длины N>=3 кроме ±1 и несовместимых ограничений | Точный Bevel, асимметрия, пределы Angle, вырожденные случаи |
| Стыковка | Preserve Symmetry ON, Optimize Cuts ON; независимые End Alignment Start/End с Natural/Align Faces/Align Segments, default Natural, ушки сохраняются оптимизацией | Плавное распределение поворотов, endpoint frames, проверка симметрии |
| Bend Mode / Curve Depth | Offset Bend default, Uniform Fillet; Depth 0, положительный расширяет, отрицательный сужает | Семантика на примерах и точные формулы, offset clearance |
| Flat Guide | Накопленные фактические длины ребер и однозначное соответствие сегментов | Обработка вырожденных сегментов |
| Mapping | Stretching ON/OFF, Custom Mesh Length, Manual Bend Width, Allocation Bias, Alignment, Placement Offset; OFF допускает локальный stretch; хвосты вдоль плеч | Математика распределения, source/target lengths, anchors, offset sign |
| Freeze / Straight Margins | Раздельная ответственность: Freeze сохраняет длину, Straights форму прямых участков; пропорциональные ограничения с резервом 0.02; пересчет mapping после Straights | Точные интервалы, metric, совместимость с mapping |
| Snap / Extra Cuts | Previous/Nearest/Next, допустимые точки, fallback, симметрия; Snap to Extra Cuts OFF; подразделение только в реально деформируемой области внутри guide | Метрика совместного выбора пары, равенство пар, точный cut plan |
| Supports | Follow Profile до deform; Planar default после deform тем же slicer | Положение, ориентация, невозможные/нулевые gaps |
| Triangle Slicer | Mesh Circle(3) N-Gon, покрытие envelope с padding max(2%,0.01 BU), FLOAT Difference+Intersect от одного mesh текущей итерации, per island, merge текущей плоскости в Repeat, EPS 1e-6 | Provenance cutter fragments, проверка риска merge, реальные GN fixtures |
| Результат | Triangulate All Faces выбранной ветки, Beauty/Symmetric/Symmetric Alternate; Z_Bend_* cleanup; best effort без скрытого fallback/ремонта исходного меша | Точная триангуляция, guards, cleanup order; default OFF/Symmetric ранее интерпретирован, отметить для сверки |
| Preview | Result/Bounds/Bent Guide/Flat Guide/Prepared Mesh/Sliced Mesh, mesh + points, регулируемый размер точек | Default, диапазон, Render/Apply, UI |
| Документация | REQUIREMENTS, FEATURES, DESIGN_MAP, QUESTIONNAIRE, ARCHITECTURE, OPEN_QUESTIONS, AGENTS.md | Полный socket manifest, контракты групп, критерии приемки, релиз |

## 2. Архитектурный поток

```mermaid
flowchart TD
  A[Decode / optional Realize / Selective] --> B[Prepare Source / Mirror / axes / Bounds]
  A -->|False bypass| Z[Join without weld]
  B --> C[Bent Guide / Flat Guide]
  C --> D[Straight Margins + Snap]
  D --> E[Length / Placement / preliminary Mapping]
  E --> F[Extra Cuts candidates if Snap enabled]
  F --> G[Freeze + Snap / final Mapping]
  G --> H[Finalized guide pair + Prepared Mesh]
  H --> I[Cut Plan: required cuts / Extra Cuts / Follow Profile]
  I --> J[Triangle Slicer]
  H --> K[Deform]
  J --> K
  K --> L[Planar Supports / Triangulate]
  L --> M[Cleanup / coordinate restore]
  M --> Z
```

Пара направляющих — единый источник соответствия и базовых cuts. Предварительные кандидаты Extra Cuts не являются отдельным планом нарезки. Preview выбирает промежуточные представления. Схема концептуальная, не готовая GN-топология.

## 3. Оставшаяся очередь согласования

Ниже рекомендуемая очередность, а не новые утвержденные решения или жесткий график. Вопросы добавляются в QUESTIONNAIRE до отправки автору.

1. **Следующий блок — форма и деформация.** Offset Bend, Uniform Fillet, Curve Depth, clearance; примеры при разных знаках Profile/Angle и Depth. Математика Bent Guide: асимметрия, равные длины, плавные крайние сегменты, торцевые frames, предельные случаи.
2. **Метрика источника и координаты.** Actual/Design Bounds, auto/custom, источник длины, рабочая матрица/round-trip, независимое нулевое второе значение пары, остальные компоненты geometry.
3. **Mapping и финализация.** Формулы Stretching/Custom Length, распределение ширины и bias, регистрация Origin и знак Offset, Freeze на кривой, Snap пары и окончательный Cut Plan. Порядок 38А уже утвержден.
4. **Supports и нарезка.** Направление и gap, вырожденные случаи, аналитическое покрытие triangle, provenance и локальный merge; Symmetric/Symmetric Alternate; численные допуски и guards.
5. **Полный интерфейс и GN architecture.** Список sockets, типы, значения по умолчанию, пределы, видимость, панели, Preview/Render/Apply, атрибуты; контракты групп и Bundles, layout standard, решение о зависимости Z Node Director, установочный lifecycle.
6. **Спецификация и критерии проверки.** Независимые математические эталоны, тестовые meshes, критерии геометрии, стыковки, естественного переноса UV/материалов, производительности и ошибок. Автор утверждает технический план и явно разрешает код.
7. **После разрешения — реализация, Blender evaluation, выпуск.** Генератор, проверка в Blender, исправление дефектов, формат поставки, версия, лицензия и релиз.

## 4. Контрольные этапы

| Gate | Состояние |
|---|---|
| G0 Functional design | Текущий; значительная часть поведения согласована, остались открытые функциональные вопросы |
| G1 Mathematics | Частично определены формулы/инварианты; полного математического контракта нет |
| G2 Interface / GN architecture | Предварительная структура; manifest и schema не утверждены |
| G3 Implementation | Не начата; требуется явное разрешение автора |
| G4 Blender validation | Не начата для нового цикла |
| G5 Release | Не начат |

Не назначать процент готовности по числу вопросов. Не считать исторические успешные тесты Triangle Slicer доказательством текущей реализации. В следующем цикле не переоткрывать согласованную семантику без конкретного противоречия или нового требования.

## 5. Источники и продолжение

- [AGENTS](../AGENTS.md) — правило пропущенного ответа (однозначная заранее записанная рекомендация при ответе на раунд), без ретроактивного закрытия прежних вопросов.
- [REQUIREMENTS](REQUIREMENTS.md) — нормативный контракт R01–R13, включая R11.1.
- [FEATURES](FEATURES.md) — позиции F01–F65.
- [QUESTIONNAIRE](QUESTIONNAIRE.md) — история раундов, включая реконструированную раннюю историю; не считать ее дословным архивом.
- [DESIGN_MAP](DESIGN_MAP.md) — D01–D13 и G0–G5.
- [OPEN_QUESTIONS](OPEN_QUESTIONS.md) — актуальная очередь.
- [ARCHITECTURE](ARCHITECTURE.md) — журнал, проект стадий, исторические референсы.

Снимок фиксирует состояние проектирования, не заменяет живые требования. Следующий вопрос — №43, с учетом существующих ID уточнений. Не добавлять новый вопрос до его записи в опросник.

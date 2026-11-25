# Z-Bend — карта проекта и зависимостей

Статус: рабочая карта проектирования, не утвержденная схема реализации. Источник нормативных требований: [REQUIREMENTS.md](REQUIREMENTS.md); история вопросов и ответов: [QUESTIONNAIRE.md](QUESTIONNAIRE.md); нерешенные вопросы: [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md). Карта покрывает все согласованные блоки, но не подменяет математические контракты и окончательный UI.

## 1. Поток геометрии и данных

```mermaid
flowchart TD
    I[Geometry + public inputs] --> D[Decode User Inputs]
    I --> RI[Optional Realize Instances]
    D --> RI
    RI --> S[Selective FACE]
    D --> S
    S -->|False| U[Unchanged branch]
    S -->|True| P[Prepare Source: Mirror + working axes]
    D --> P
    P --> B[Actual / Design Bounds]
    B --> G[Build Bent Guide]
    D --> G
    G --> F[Build Flat Guide]
    F --> M[Resolve shape and mapping]
    D --> M
    B --> M
    M --> FG[Finalized Flat Guide]
    M --> PM[Prepared Mesh]
    M --> BG[Corresponding Bent Guide]
    FG --> CP[Cut Plan]
    D --> CP
    B --> CE[Cutter Envelope]
    PM --> C[Triangle Slicer]
    CP --> C
    CE --> C
    C --> DF[Deform Mesh]
    FG --> DF
    BG --> DF
    DF --> PS[Planar Supports]
    PS --> T[Triangulate]
    T --> O[Cleanup + restore coordinates]
    O --> J[Join without weld]
    U --> J
    J --> R[Result]
```

Realize Instances default OFF; ON до FACE selection и bounds, OFF пропускает instances. Loose vertices/edges без faces неизменны и исключены из bounds. При полностью False расчет выбранной ветки не требуется, Result возвращает исходный вход. Preview выбирает согласованные промежуточные представления в Advanced; их координаты, Render/Apply и исключение ненужных вычислений еще согласовать. Straight Margins, Freeze, Snap, Extra Cuts, Alignment и Custom Length входят в совместный блок Resolve shape and mapping — порядок внутри утвержден в 38А: Bent/Flat Guide → Straight Margins + Snap → Length/Placement/предварительный Mapping → Extra Cuts Candidates (при включенном Snap to Extra Cuts) → Freeze + Snap и окончательный Mapping → Finalization → Cut Plan. Follow Profile входит в Cut Plan, Planar использует тот же Slicer после deformation. Не строить второй независимый базовый Cut Plan.

## 2. Карта блоков

| Блок | Вход / результат | Зависимости | Требования | Состояние |
|---|---|---|---|---|
| D01 Decode | Public sockets → effective values | R03 pair convention, side toggles | R02–R11.1 | Семантика частично утверждена; полный socket manifest открыт |
| D02 Selective | Geometry + FACE mask → True/False | Realize Instances, empty selection, loose geometry | R02, R11 | Порядок и loose geometry утверждены; прочие компоненты открыты |
| D03 Prepare Source | True → mirror + Flip Faces при нечетном числе осей, reversible axes, bounds | D02, Object Origin, custom bounds | R02 | Поведение утверждено; axis table, transforms открыты |
| D04 Bent Guide | Angle, length pair, size, profile, segments, depth → ordered mesh guide | D01, D03 | R04 | Size Mode/Radius, отражение Profile, нулевые плечи, равные сегменты N>=3 кроме ±1, опциональные Preserve Symmetry / End Alignment / Optimize Cuts утверждены по принципам; 41В.4 допускает неравные сегменты при несовместимости; точные Bevel и UI/взаимодействие опций открыты |
| D05 Flat Guide | Bent Guide → cumulative arc lengths and segment correspondence | D04 | R05 | Принцип утвержден; degeneracy handling открыт |
| D06 Resolve shape & mapping | guides + source metrics + Straights/Freeze/Snap/Length/Placement → finalized pair + prepared mesh | D03–D05 | R05–R08 | Mapping после Margins утвержден; точная математика и ациклический порядок открыты |
| D07 Cut Plan | Finalized Flat Guide + Extra Cuts + Follow Profile → unique cut positions | D06 | R07–R10 | Единый источник и правило обязательного cut утверждены; точный алгоритм открыт |
| D08 Triangle Slicer | Prepared mesh + cut plan + envelope → sliced mesh | D03, D07, island separation | R10 | FLOAT + two booleans + local merge утверждены; provenance/fixtures открыты |
| D09 Deform Mesh | Sliced mesh + finalized guide correspondence → bent mesh | D06, D08 | R04, R05 | Точные формулы Uniform Fillet/Offset Bend открыты |
| D10 Planar Supports | Deformed mesh + reference guide → final support planes | D09, D08 reusable | R09, R10 | Режим утвержден; направление/невозможные случаи открыты |
| D11 Triangulate | Selected result → optionally triangulated faces | D10 | R11 | Методы/область утверждены; symmetric algorithm открыт |
| D12 Finish | Selected result → cleanup, coordinate restore, Join False | D02, D03, D11 | R02, R11 | Принцип утвержден; cleanup ordering открыт |
| D13 Preview / UI | Intermediate outputs + menu + point size → diagnostic geometry | D03–D12 | R11.1 | Режимы утверждены; defaults/render/apply/layout открыты |

## 3. Ключевые зависимости и инварианты

- Bent Guide определяет форму, Finalized Flat Guide — координаты нарезки, mapping связывает их. Нельзя независимо вычислять базовые разрезы.
- Straight Margins меняют профиль и касательные плеч, но сохраняют длину опорной линии. Freeze сохраняет длину участков, не выпрямляет. O01 закрыт: Mapping по новым плечам и оставшейся кривой. Freeze budget ограничен min(sourceLength,targetLength)-0.02 с нижней границей 0. Extra Cuts после Straights, только в пределах guide и деформируемых участках; 39А: изгиб и растянутые/сжатые плечи; прямые без деформации исключены. 39А.1: проверять фактическую деформацию, включая OFF + Manual Mapping.
- Snap использует опорные узлы единой направляющей и исключает недопустимые кандидаты (36Б); при выходе за предел выбирает последнюю допустимую точку. 38В: при отсутствии кандидата в заданном направлении использовать последнюю допустимую точку в противоположном. 38Б: Advanced Boolean включает Extra Cuts в Snap Freeze, default OFF. 38Г: после пропорционального ограничения при конфликте Snap отступать к допустимым точкам, максимально сохраняя пропорции и симметрию. Не вводить цикл «snap зависит от итоговой позиции, которая зависит от snap». 38А.1: предварительные кандидаты на той же guide → Freeze Snap → окончательная фильтрация Extra Cuts; выбранная граница Freeze остается необходимым cut при смене коэффициента деформации. Последовательность утверждена. 38В.1: если кандидатов нет, ограниченная величина без Snap; равный Nearest — меньшая величина.
- Ручная длина и Manual Mapping не изменяют исходную форму Bent Guide произвольно. Выход за guide продолжается по прямым плечам.
- False не участвует ни в bounds, ни в mirror, ни в cut, ни в deformation, ни в cleanup; после Join не выполнять автоматический weld.
- EPS 1e-6, геометрический резерв 0.02 и padding резака max(2%, 0.01) — разные понятия. Не смешивать.
- Не добавлять специальный UV/material algorithm; не исправлять пользовательскую топологию, не скрывать результат ошибки.

## 4. Этапы проектирования и будущей реализации

| Этап | Что завершить | Условие перехода |
|---|---|---|
| G0 — согласование функций | Закрыть оставшиеся открытые вопросы; уточнить scope, defaults и UI | Автор утверждает функции |
| G1 — математические контракты | Оси и bounds, signed profile, two modes, guide construction, mapping, snap, cutter planes, triangulation | Определены входы/выходы, единицы, формулы, крайние случаи и инварианты |
| G2 — интерфейс и GN architecture | Socket manifest; зависимости видимости; Bundle/group schema; node layout; preview; временные атрибуты | Автор утверждает технический план и явно разрешает код |
| G3 — будущая реализация | Python generator по блокам, независимые проверки расчетов и графа | Сборка без ошибок; не считать это проверкой GN |
| G4 — будущая проверка | Реальное выполнение в целевой Blender, ручные fixtures, ошибки, topology/UV visual checks | Результаты подтверждены; дефекты зафиксированы |
| G5 — будущий выпуск | Согласованный формат поставки, версия, лицензия, документация | Явное одобрение автора |

Все этапы после G2 — будущие, код еще не начат. Точная методика тестирования, число fixtures и релизный процесс согласуются отдельно.

## 5. Точка продолжения

Раунд 38–39 закрыт по принципам; точная метрика совместного выбора Snap и математическая реализация остаются в O05. 40А–42А подтверждены по основным принципам, 41В и 42Б уточнены автором. Раунд 15: N>=3 равные длины кроме ±1, плавное выравнивание концов, N<=2 без увеличения N; приоритет стыковки и Optimize Cuts утверждены по принципам. Раунд 16: 41В.1 опциональная симметрия clamp, 41В.4 исключение для неравных сегментов, 41В.5/42Б.4 опциональная обработка торцов и ушки при Profile=0. Следующий раунд 17: 41В.6–8, 42Б.3 (повтор), 42Б.5 — UI/default, область применения и приоритет Optimize Cuts. Записано в QUESTIONNAIRE. Новые вопросы сначала записывать в QUESTIONNAIRE, затем отправлять автору.

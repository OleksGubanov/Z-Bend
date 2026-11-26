# Z-Bend — архитектура генератора и layout (M11, проект)
26.11.2026. Авторские принципы — R18/108–110. Ниже стартовый инженерный стандарт, по поручению автора установить численные лимиты; пороги выбраны агентом как первоначальные, не измерены в Blender и могут уточняться по QA. Это документ проектирования, не код.

## 1. Единицы декомпозиции
Считать N = число смысловых вычислительных нод внутри кандидата (вложенная Group считается одной в родительском блоке); L = количество логических связей между вычислительными нодами и интерфейсными сокетами до вставки reroutes. Каждый fan-out endpoint считается отдельной связью. Не считать Frames, reroutes, визуальные labels, дополнительные Group Input/Output instances; исходные интерфейсные links входят в L однократно, независимо от физических прикладных копий, а чисто визуальные пересечения не увеличивают L.

| Критерий | Представление |
|---|---|
| Повторяемый смысловой вычислительный блок, >=2 места использования, стабильный интерфейс | Reusable Node Group, независимо от N/L |
| Уникальная крупная операция, N>=32 или L>=64 | Node Group с контрактом входов/выходов; декомпозиция по смыслу |
| Уникальный средний блок, 12<=N<=31 или 24<=L<=63, не попавший в крупный | Semantic Frame |
| Уникальный малый блок, N<12 и L<24 | Внутри текущего Frame/Group; отдельный Frame только если это улучшает смысловую навигацию |

Приоритет: повторяемость/семантика > крупная группа > frame > малый блок. Не дробить связанный алгоритм или Repeat/Simulation Zone на произвольной границе ради порога; оценивать всю zone как связанную область. При превышении порога искать естественный контракт и декомпозицию, иначе документировать исключение. Пороги не ограничивают пользовательскую геометрию, Segments или Extra Cuts. Измерить actual group counts, link crossings, occupied area и layout runtime на будущем graph; пересмотреть лимиты только при необходимости.

## 2. Bundle schema registry
- Один канонический schema ID для одного семантического набора данных. Имя stage-qualified, например UserParams, SourceBounds, InitialGuidePair, FinalGuidePair; отдельная schema только если семантика, форма или гарантии реально отличаются. Это примеры имен, не окончательный список полей.
- Для каждого schema фиксировать fields: стабильное имя/тип/domain/units/description/default либо обязательность, producer, consumers, semantic stage, version. Повторная упаковка той же структуры не создает новую схему. Передавать Bundle через границы групп без распаковки и вновь упаковки, если не требуется преобразование.
- При переходе этапа с явным изменением данных назвать переход и его контракт. Запретить несовместимые подключения и одинаковые структуры с разными идентификаторами без обоснованного семантического различия.
- Python registry строит interfaces до wiring; проверяет fields/types/producer-consumer. GN вычисляет mesh, Python не исполняет деформацию. Полный перечень полей в будущих M10/M11 manifests.

## 3. Встроенный mini-orchestrator (самостоятельный Python)
Проект структур: NodeSpec (semantic ID, role/name/label/color, group/frame, node handle, dimensions/position), SocketRef (node handle + стабильный socket identifier/type/direction), OutputRoute (source socket, known reroutes/segments/consumers), LogicalLink (source->target без routing nodes), PhysicalRoute (ordered node/reroute handles, polylines/obstacles), BundleSchema, BuildReport. Не считать эти структуры реализованным Python API.
- Всегда идентифицировать выход не только по имени ноды, а по ID ноды и стабильной идентичности сокета; не зависеть от локализованного label.
- Хранить registry для каждого generated tree, node refs и per-output reroutes; routes scoped по конкретному node tree, frame/zone scope. Не использовать чужой output как reroute source.
- Подбор существующей точки подключения: допустимый source/socket/schema/scope, затем минимизация коллизий, пересечений, длины и числа поворотов; детерминированный tie-break. Если существующей трассы нет — построить новый reroute-маршрут по свободному коридору, учитывать body нод, socket sides, frame/zone boundaries, избегать пересечений связи с body. Если без коллизий невозможно, расширить layout/repack; после ограниченных попыток диагностировать.
- Для исходных public inputs размещать дополнительные Group Input рядом с локальным потребителем, раскрывать необходимое подмножество сокетов, избегать длинной шины. Не менять смысл graph.
- Смысловые имена/labels всех nodes, согласованная палитра ролей; reroutes имеют стабильный внутренний ID и при доступности UI label. Точные цвета и naming schema в M11, не выдавать выбранную палитру за утвержденную.

## 4. Порядок сборки и повторной раскладки
1. Создать новый независимый modifier/node tree и BuildReport.
2. Зарегистрировать канонические интерфейсы/Schemas, создать semantic groups, Frames, nodes; назначить имена/цвета.
3. Построить логические связи; начальная расстановка слева направо, порядок стадий D01–D13.
4. Для каждого target выбрать подходящую существующую трассу или построить новую; локальные Group Input при необходимости.
5. После wiring свернуть Group Input и Bundle nodes; скрыть неиспользуемые inputs там, где это поддерживается. Переоценить габариты после collapse. Повторно упаковать Frames/Groups, уплотнить расположение и скорректировать routes; не пересекать тела нод. Проверить не только до collapse.
6. Валидация logical graph: обязательные sockets/links, schema types, stage dependencies, no broken references, repeat zone pairing. Validation layout: body overlap, route-body collision, width/height, excess reroutes; отдельно от вычислительной корректности. Фактические измерения отдельно проверить в Blender 5.3, при недоступности геометрии UI явно отмечать оценку как estimate.
7. BuildReport: стадии, node/group/frame counts, logical/physical link counts, reroutes, collisions, warnings/errors, elapsed time. Вывести отчет об ошибках в Info (точный путь через Blender API исследовать), при необходимости дополнительно диагностический log. Modifier оставлять доступным даже при ошибке сборки, пометить неготовым, если logical graph invalid; при layout-only error корректный graph остается. Никакой автоматической очистки старых групп или выдачи частичного graph за рабочий. Если API не создал сам modifier, явная ошибка.
8. Никакой зависимости от внешнего оркестратора, возможность извлечения mini-orchestrator в отдельный проект — будущий отдельный выбор.

## 5. Что еще специфицировать и проверить
- Socket manifest M10, полные Bundle/group interfaces, role palette/naming, размещение Group Inputs, фактические размеры collapsed nodes (Blender 5.3 API), routing obstacles/clearance и детерминированность.
- Статический численный тест layout на синтетических графах + реальный визуальный QA в Blender, включая плотные Repeat Zones, Bundle routes, node body overlap после collapse, сохранность links.
- Не утверждать поддерживаемость Bundle/menu/collapse/Info API до сверки целевой версии. Код и Blender-тесты не начаты.

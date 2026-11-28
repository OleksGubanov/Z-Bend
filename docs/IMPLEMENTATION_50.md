# Z-Bend TEST 01 — первая ручная тестовая сборка (G3-50)

28.11.2026. Только Blender 5.3.x. G3-47–50 из FIRST_MANUAL_TEST_PLAN объединены без нового нативного запуска. R01–R29 без изменений. TEST 01 — кандидат для ручной проверки автором, не релиз, не подтвержденная готовность продукта.

## Запуск
1. Сохранить копию тестового .blend. Скачать один файл [z_bend.py](../z_bend.py) из ветки impl/first-generator; зависимости/аддон не требуются.
2. В Blender 5.3.x выбрать активный Mesh в Object Mode. Для первого опыта удобна одна плоская четырехугольная полоса длиной 3 BU вдоль локальной X и шириной 0.25 BU вдоль Y: (0,-.125,0), (3,-.125,0), (3,.125,0), (0,.125,0). Не требуется специальная подготовка атрибутов.
3. Scripting → Text Editor → Open → z_bend.py → Run Script (один раз на выбранном объекте). Сборка нескольких тысяч узлов может занять время; дождаться завершения.
4. На успешной сборке появится новый GN modifier Z-Bend [TEST 01] с включенным viewport/render. Не применять (Apply) и не сохранять поверх оригинала. Повторный запуск добавляет отдельный modifier, не обновляет существующий; для повторного теста отключить предыдущий на копии.
5. По умолчанию Fit Guide / Offset Bend / 90° / Profile +0.5 / Segments 8 / Triangulate OFF / Result. В Advanced → Preview: Result, Bounds, Bent Guide, Flat Guide, Prepared Mesh, Sliced Mesh. Preview заменяет весь выход (включая Render/Apply), это не overlay. Вернуть Result после диагностики. Z_Bend_* — зарезервированные временные атрибуты.

## Что изменилось
- G3-47: публичный выход теперь выбирает между фактическим D12 restored Result и D13 requested standalone Preview. D12 получает только валидную selected branch. При невалидном selected Result возвращается точный D02 bypass, без raw-selected/fallback/подмены стадий; all-False identity сохраняется.
- G3-48: все 41 существующих публичных inputs/меню/пары/defaults сохранены, каждый проверяется на физическую связь при сборке. Семантические названия стадий и исходный layout; runtime предупреждения по первому невалидному dependency Result, отсутствующему Preview и углу >120°. Вывод BuildReport содержит стадию, статус, traceback при исключении, elapsed_seconds. Ошибочная сборка остается disabled с явным именем. Никаких Apply, Save или изменения исходного mesh.
- G3-49: математика, D01–D13 operative stage definitions, R26 EPS=1e-6, solver и схемы данных не изменены. Ни один запрошенный режим не подменяется другим. Незакрытые сочетания по-прежнему блокируются существующими guards.
- G3-50: существующие две native root fixtures адаптированы к публичному выходу без перепайки Group Output. Не запускались и не являются новым evidence. Состав категорий сохранен.

## Известные ограничения
- G3-46: historical native 56/57; G08 repeated FLOAT cuts может сбоить на больших координатах (точность/partition), P probes 24 PASS / 3 FAIL / 3 INCOMPLETE. Нового native PASS нет.
- Не все сочетания Guide/Profile/Sections/Mapping/Freeze/Snap и широкие support/экстремальные параметры определены; полноценный общий D06 resolver и R28 correction открыты.
- D11 curved/partial Symmetric и Symmetric Alternate не сертифицированы; произвольное общее n-gon emission открыто. Для первого теста оставить Triangulate OFF; Beauty можно тестировать отдельно как явно выбранный режим. Не подменяем Symmetric на Beauty автоматически.
- M09–M11: Bounds visual acceptance, conditional UI, adaptive layout, Bundle roundtrip не подтверждены. Начальный layout — ориентировочный. Параметры доступны без непроверенных conditional visibility.
- Native warnings, modifier UI, выполнение скрипта, геометрия и производительность именно TEST 01 требуют реальной ручной проверки. Не утверждаем заранее, что bpy сборка пройдёт.

## Минимальная проверка
CPython syntax compile: PASS. Существующие host-only unittest: 18/18 PASS. Все 41 inputs сверены с SOCKET_MANIFEST по существующим definitions; defaults/layout/стадии не изменялись. Product gate `manual_qa_ready=false` остается закрытым. `ready_for_manual_test=true` в BuildReport означает только успешную сборку графа на машине автора, не acceptance. `native_validation=NOT_RUN_FOR_TEST_01`.

## Что сообщить при ручной проверке
Сначала default Result на простой полосе; проверить Shape и 6 Preview. Потом Mapping/Freeze/Snap, Supports, Triangulate, Selective на копиях меша, UV/material. Если что-либо не работает, прислать скриншот модификатора/ошибки (консоль Blender: строка ZB_BUILD_REPORT и traceback), Blender version, настройки и описание/минимальный меш. Если Result пуст, проверить stage warning и Prepared/Flat/Sliced, не пытаться Apply. Нативно отладить после обратной связи. Release/merge только после отдельного согласования и обязательной V01–V16 приемки.

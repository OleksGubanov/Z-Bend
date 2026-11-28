# Z-Bend — первая ручная тестовая сборка (28.11.2026)

Основание: G3-46 и [Pit Stop №4](PIT_STOP_04.md). Автор: «окей делаем без блендера, я в блендере сам проверю». Ближайшая цель — один самостоятельный z_bend.py: Run Script в Text Editor Blender 5.3.x на активном mesh object создаёт отдельный неразрушающий GN TEST modifier с реальной геометрией. Не аддон, не .blend, не диагностические скрипты, не релиз. R01–R29 неизменны. Агент не запускает Blender/нативный CI до нового указания; старый gate полного автоматического PASS не препятствует разрешенной первой ручной тестовой сборке, но остается условием продуктовой приемки.

## 1. Реальный выход и lifecycle (G3-47)
- Взять существующую private цепочку D01–D13 G3-46: Selective/Prepare → Bent/Flat Guide → Mapping → Cut Plan → per-original-island Triangle Slicer → Deform → Supports → Triangulate → Finish → Preview. Подключить её фактический выход к Group Output вместо hardcoded bypass-only. Точная all-False identity, сохранение bypass и отсутствие raw mesh fallback. R17/102: неопределенные операции останавливают только зависимую часть, явная диагностика, только идентифицированное валидное промежуточное представление либо пустая selected branch. Не выдавать промежуточную геометрию за Result.
- Сохранять target guard до изменения данных, проверять активный mesh, создавать независимый именованный TEST modifier; не удалять/менять исходный mesh и старые группы. При build error оставить disabled partial graph и конкретный BuildReport. На успешном завершении сборки включить viewport, без Apply или Save. Preview влияет на выход Render/Apply согласно R11.1; предупредить явно. Не обещать bpy runtime без нативной проверки.
- Проверить реальное подключение существующего default пути: Fit Guide, Offset Bend, 90°, +.5 Profile, 8 Segments, Triangulate OFF, Preview Result. Не изменять defaults и не подгонять алгоритм под тест.

## 2. Управление и диагностика (G3-48)
- Сверить все 41 logical inputs с SOCKET_MANIFEST, identifiers, socket types, defaults, menu wiring, pairs, Face Selective, panels, visibility где API подтверждён. Не добавлять произвольные controls/limits. Углы [-180,180], Extra Cuts исключены.
- Подключить все шесть Preview: Result, Bounds, Bent Guide, Flat Guide, Prepared Mesh, Sliced Mesh. Реальные артефакты стадий, guide wire+points, без overlay/новой дискретизации. Независимая валидность. Явные предупреждения о stage/unsupported/undefined; не оставлять безусловный INCOMPLETE warning при валидном запросе.
- Читаемая структура: semantic groups, labels, организация доступных групп. Полный adaptive layout/Bundle compression остается product task, если требует реального Blender; не блокировать первый handoff только ради косметики.

## 3. Проверка реализации известных проблем без Blender (G3-49)
- R26 unchanged: Mesh Circle(3), native FLOAT Difference/Intersect, cutter FACE proof, Join, обычный current-plane/per-original-island Merge EPS=1e-6. Известная точность G08/P02 сохраняется в списке ограничений. Не менять solver, EPS, не чинить швы, не считать проблему решенной без фактической проверки.
- Не оставлять фиктивных controls; существующие scoped Manual/Freeze/Snap, Symmetric/Alternate/Beauty, оба Supports и Bend Modes реально подключены. Неподдерживаемые сочетания явно диагностировать, не менять mode/запрос. General D06 joint resolver, физическое ограничение/коррекция R28, D11 curved/partial symmetry и произвольные common n-gon plans, крайние профили/секции остаются работой полного продукта. Это первая внутренняя тестовая сборка со всей нынешней реализацией, а не утверждение полной готовности. Не удалять будущие функции. При необходимости новых продуктовых решений запросить согласование.
- Сохранять геометрический контракт, UV/material native transfer, source/bypass, reserved cleanup, no hidden fallback. Проверять функционал, не плодить изолированные пробы.

## 4. Минимальная проверка перед передачей (без Blender)
- Python syntax compile, существующие host-only checks (18), логические identifiers/links, manifest, lifecycle, public output/Preview, cleanup, fail behavior. Сверить изменяемые маршруты с ранее подтвержденной G3-46 private fixture. Не запускать Blender (в том числе GitHub Actions native job), не удалять старые тесты. Коммиты [skip ci], сохранять реальные предыдущие evidence: 56/57 generator, 24 PASS/3 FAIL/3 INCOMPLETE probes. Не объявлять native PASS нового кода.
- Отдельный TEST version/commit in impl/first-generator: z_bend.py, известные ограничения, короткая инструкция запуска, прямая ссылка для скачивания.
- Автор проверяет в Blender 5.3.x на копии файла: сначала простой low-poly strip с defaults; потом Shape, Preview, Mapping/Freeze/Snap, UV/material, Selective, Supports, Triangulate. При ошибке сообщает traceback, версию, параметры/скриншот или минимальный меш.

## Строгий критерий handoff
Один Run Script, без ручной перепайки нод, пытается создать на выбранном mesh рабочий TEST modifier. На успешной сборке он активен, actual geometry путь и Preview подключены, параметры работают в реализованной области, known limitations явно указаны, static checks PASS. Не утверждать успех запуска/геометрии до фактической проверки автора; не путать разрешение внутренней ручной проверки с product acceptance.

## После первого запуска
Исправить ошибки, полученные на реальном Blender автора. Завершить D08 precision, D06 general mapping/ranking/correction, D11 symmetry/emission, остальные geometry cases и M09–M11. Полная product acceptance V01–V16 остается непрошедшей; релиз/merge только по отдельному согласованию. Не обещать сроки/готовность на основе доли scoped PASS.

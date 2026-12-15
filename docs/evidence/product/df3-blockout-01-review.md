# BLOCKOUT-01 — пользовательский визуальный обзор (15.12.2026)

**Status: VISUAL_REVIEW / AUDIO_NOT_TRANSCRIBED / IMPLEMENTATION_OPEN.** Не новый product build.
Источник: предоставленные автором скриншоты Blender 5.3.1 Windows и запись 20261215-1127-00.2766553.mp4 (280.6 s, 1874×1078, AAC audio present). Видеоряд изучен покадрово в выбранных точках, включая до/после ручных действий. Звуковая дорожка не расшифрована: доступный анализатор файлов не предоставил транскрипт. Не утверждаем, что услышали или согласовали все голосовые комментарии. Исходная запись не публикуется в репозитории. Текст автора: блок-аут в целом хороший, имена читаемы, Modifier Usage только ROOT подтвержден после самоисправления автора; вопрос об Outliner Blender File. 
Тестируемый скрипт: [tools/df3_blockout.py](../../../tools/df3_blockout.py), blob d41d602ae09db55fb21ececa3567e18dcaafa6d5; [первичный отчет](df3-blockout-01.json); [правила ZBR r3](../../ZBEND_RULES.md).

## Наблюдения по видеоряду
Времена приблизительные, не таймкоды расшифровки речи.

| Время | Наблюдаемое действие/состояние | Вывод и правило |
|---|---|---|
| 00:00–00:27 | Общий Route Cases, последовательные шины Straight/Down/Up/Reuse Tracks, верхняя магистраль Stream | Общая организация читаема. Сохранить, не переделывать макет целиком. |
| 00:27–00:56 | Cross.B → Obstacle.A: удаление короткого поперечного уступа и выравнивание вертикали. Соседний C → Obstacle.B отдельный; Cross.A → Branch.Value пересекает вертикальный транзит | Одна зона для всех маршрутов, не только одинаковая пара нод. Один контролируемый перпендикулярный crossing самостоятельных flows не обязательно требует П-обхода; отделить от swap порядка одной шины. ZBR-08/10. |
| 01:03–01:17 | Group Output перемещается, два колена Signal удаляются; Signal → Output напрямую, Stream отдельно | Выравнивать сокеты и переупаковывать до маршрутизации. ZBR-07/09. |
| 01:27–01:46 | Просмотр Turn, Track Reuse и Cross | Отдельные примитивы присутствуют; отсутствие всех ошибок не доказано. |
| 01:53–02:08 | Repeat Input/Repeat Affine/Repeat Output, вручную убираются лишние изгибы, соединения становятся прямыми | Реальный Repeat socket Y и scope; не создавать ненужных Reroute. ZBR-07/09. |
| 02:18–02:26 | Branch: источник и Middle выровнены, вертикаль с Upper/Middle/Lower taps | Straight-through при совпадении Y, общий stem, не ступень перед разветвлением. ZBR-08. |
| 02:33–02:44 | Obstacle and Reuse, общий Affine Tool | Показаны обход и повторное использование, менять семантику не требуется. |
| 02:48–03:08 | Output: смещение Multi Input, прямой Mesh → Move, корректировка адаптеров Selection/Offset | Приоритет реальной линии geometry; перепроверять остальные порты после смещения. ZBR-07/09. |
| 03:10–03:42 | Multi Input: Original/Copy → Join Geometry; выравнивание входного Mesh tap и геометрии, исправление перекрещивающихся адаптеров | Native fan-in slots, порядок входящих связей, отдельные nets, общая колонка только на непересекающихся интервалах. ZBR-08/09. |
| 03:43–04:26 | Добавляются повторные соединения Copy и Original, формируются отдельные отводы к расширяющемуся Join; в позднем кадре 5 incoming links | Новый regression fixture с 2–5+ occurrences, повторным source и разными source, сохранение multiplicity. Короткая native fan-in зона может быть наклонной при визуальном разделении slots; это предложенное ограниченное исключение, не расшифровка речи. Изменение геометрии при добавлении links — намеренный эксперимент автора, не требование изменить oracle исходного макета. |
| 04:27–04:40 | Возврат к Output/ROOT | Обзор завершен. |

Скриншоты ROOT/Prepare: виден одинаковый небольшой наклон рядов сокетов, в том числе Bundle; это дефект точности, а не необходимость добавлять Reroute ко всем связям. Скриншот Blender File: все 14 групп перечислены; selector modifier: только публичный ROOT. Официальный [Blender manual](https://docs.blender.org/manual/en/5.3/editors/outliner/interface.html) объясняет full data listing, а [dot prefix](https://docs.blender.org/manual/en/5.3/files/data_blocks.html#dot-prefixed-names-hidden-data) скрывает helper IDs в большинстве обычных selectors. Дополнительное скрытие не нужно.

## Связь с текущей реализацией
- L148–164 metrics: целочисленные приблизительные ряды, generic first-row heuristics; реальный port center/slot не доказан.
- L185–204 Plan.__init__: endpoint positions from grid; Multi Input slots use count of earlier list entries, not native sort order. L386–399 restores sort order separately. Logical PASS не гарантирует visual order. Не назначать направление сортировки без native calibration.
- L291–321 ordered_channels: ключ по паре source/destination node, не общему пространственному коридору. L230–257 per-net A* and occupancy can produce detours; layout L447–481 selects global best estimated score but does not guarantee local simplification.
- L281–289 Branch and L500–503 fixture: фиксированные approximate anchor rows, not guaranteed straight-through at actual center.
- L402–444 placement: approximate Y median; требуется connected-port alignment and remeasure.
- L518–524 Repeat/Multi Input fixtures: первый макет имеет 2 Join occurrences, запись показывает тест более высокой кратности; не выдавать за уже имеющийся automated PASS.
- Продуктовая логика, naming, public usage flags не требуют изменения по данному обзору.

## Предлагаемый следующий небольшой BLOCKOUT
1. Ввести native-calibrated port model independent of grid pitch, real per-occurrence fan-in centers/order.
2. На тех же fixtures добавить общий пространственный corridor solver и local normalization: straight → simple Turn → shared stem → controlled crossing, затем bounded obstacle routing.
3. До/после проверить новые случаи ZBR-14, реальные GUI adapters, endpoints and order, evaluation oracle. Не увеличивать общий scope, не переносить математику Z-Bend, не подменять проверку красивым скриншотом.

Никакие правки генератора или версии не выполнены в этой документационной операции. Все выводы из нерасшифрованных голосовых замечаний остаются OPEN.

## Итоговое уточнение автора и закрытие согласования (15.12.2026)
Автор подтвердил остальные визуальные принципы, но поправил верхнюю пару Original в иллюстрации Multi Input: дальний нижний отвод поворачивает раньше, ближний верхний позже. Нижняя тройка Copy была правильной. См. точный пример [ZBR-08, редакция 4](../../ZBEND_RULES.md#zbr-08-шины-и-примитивы-маршрутизации). Это поправка к рисунку и правило будущего роутинга, не доказательство уже исправленного скрипта. Автор переходит к реализации Z-Bend; прежнее предложение отдельной второй фазы макета заменено W01 в [DF3_PLAN](../../DF3_PLAN.md). Регрессии макета остаются обязательными и проверяются вместе с первыми реальными компонентами. Статус RULES AGREED / IMPLEMENTATION OPEN; никаких новых native/GUI PASS.

# Z-Bend — открытые вопросы и очередь согласования

> Q140Б и Q141А закрыты прямым ответом. Порядок проверок приведён в [описании Z-Bend 1.4](LOCAL_TRANSIT_1_4.md).

Статус: раунды 18–23 согласованы по смыслу (R20), интерфейс принят с пробным Auto/Custom и уточнением альтернативных Size Modes. Раунд 24 открыт (116–121). M01–M12 в работе, код не начат. [REMAINING_POOL](REMAINING_POOL.md).

## O01. Закрыт: Straight Margins и Mapping
34А — B: пересчитывать Mapping по новым плечам и оставшейся кривой. 34Б — объединять коллинеарные участки при неизменной функции деформации, сохранять необходимые cuts и authored topology. 34В — допустима прямая guide при соблюденном резерве. Точная математика остается в O05.

## O06. Закрыт по принципам: 38–39
38А/38А.1 — порядок утвержден, предварительные кандидаты Extra Cuts до Freeze, окончательная фильтрация после. 38Б — Advanced toggle default OFF. 38В/38В.1 — сохранять последнюю допустимую привязку; при отсутствии всех кандидатов ограниченная величина без Snap; равный Nearest — меньшая величина. 38Г — резерв, пропорции и симметрия. 39А/39А.1 — фактическая деформация, включая OFF + Manual Mapping; прямые без деформации и хвосты исключены. Точная метрика совместного выбора и математическая реализация — O05.

## O07. Раунд 40–42: Bent Guide, основные принципы утверждены
40А–Б: Blender 5.3 minimum, будущая совместимость по возможности, таблица осей. 41А–Б: Length включает Setback, Radius преобразуется в Setback, Profile доступен. 41В: полное скругление допустимо; Setback <= Length, крайний сегмент выровнен с плечом, равные длины в примерах. 42А: отражение по хорде после асимметрии. 42Б: минимум 1, один сегмент — плоская фаска; при ±1 упрощать до начала, угла и конца, точное число ребер открыто.
Раунд 15: N=1 плоская фаска; N=2 острый угол допустим; N>=3 равные длины кроме Profile ±1, плавное выравнивание краев; не повышать N. 42А.1: стыковка важнее строгого отражения. 42Б.1–2: три точки = два сегмента; опциональный Optimize Cuts для Profile 0/±1, место/default не утверждены. 41В.1 не получил ответа о размерах. Раунд 16: 41В.1 опциональное сохранение симметрии Setback; 41В.4 допускает неравные длины при несовместимости; 41В.5/42Б.4 опциональный блок торцов и ушки при Profile=0 только по включению. 42Б.3 без ответа. Раунд 17 закрыт: 41В.6 принят по пропуску, 41В.7 три режима, 41В.8 независимые Start/End, 42Б.3 Optimize Cuts default ON под Segments, 42Б.5 сохранять необходимые ушки/углы. Открыта точная математика плавного выравнивания и равных длин. Следующий блок: Offset Bend, Uniform Fillet, Curve Depth.

## O02–O04. Закрыты
Вопросы 31–33 подтверждены автором. Полные вопросы и ответы перенесены в [QUESTIONNAIRE.md](QUESTIONNAIRE.md), действующий контракт — REQUIREMENTS R02/R11/R11.1. ID сохранены для истории.

## O05. Остальные технические вопросы (без новой нумерации чата)
| Тема | Что требуется согласовать |
|---|---|
| Координаты и вход | Blender 5.3 minimum и таблица ориентаций X/Y/Z утверждены; рабочая матрица, Round-trip; прочие неподдерживаемые компоненты; Realize Instances и loose geometry утверждены. |
| Границы | Auto/Custom Bounds, preview, роль Design Bounds при fit и хвостах, точные параметры min/max. |
| Форма | Radius/Length и отражение Profile утверждены; нативный Mesh Bevel на пяти точках, точная реализация равных сегментов и плавного выравнивания краев при N>=3, F63–F65 согласованы; Angle limits, offset clearance, точные формулы обоих Bend Mode и Curve Depth. |
| Mapping и длина | Точная функция соответствия segment ↔ source ↔ final guide; как одновременно реализовать Custom Length, Manual Mapping, Freeze; положение Object Origin, Alignment/Offset sign и anchors; источник длины при custom bounds. |
| Freeze | Лимит min(sourceLength,targetLength)-0.02 утвержден; согласовать сохранение длины внутри арки, точную метрику и совместимость с Manual Mapping. |
| Snap | Порядок, fallback, Nearest tie-break, Extra Cuts/Freeze и default OFF утверждены. Открыта точная метрика совместного выбора после пропорционального clamp и разрешение равенства пар. |
| Supports и Extra Cuts | Положение/ориентация Follow Profile и Planar, невозможные/нулевые gaps, Extra Cuts и взаимодействие со Snap утверждены; включать OFF + Manual Mapping при фактической деформации. Изгиб и растянутые плечи включены, недеформируемые прямые и хвосты исключены. |
| Triangle Slicer | Доказуемая идентификация cutter fragments без удаления исходных faces; локальная merge selection и проверка совпадений на плоскости; реальные Blender tests, edge cases. |
| Триангуляция | Точный алгоритм Symmetric / Symmetric Alternate, n-gons; подтвердить интерпретированный default 25Б при необходимости. |
| Ошибки и атрибуты | Минимальные guards от вырожденных/неопределенных операций и чрезмерных вычислений; не создавать сложную систему fallback; точная область cleanup (не менять False ветку). |
| UI и выпуск | Полная таблица socket type/default/limits/visibility, панели, Preview defaults/Render/Apply, Debug, layout standard, Bundles, Z Node Director, install lifecycle, формат поставки, версия/лицензия. |
| Проверка | Независимый математический контракт, fixtures, GN evaluation, визуальная проверка, критерии приема. |

## O08. Ускоренный опрос завершен
Все ответы 43–75 сохранены. D: 48, 53, 55, 58, 60, 63, 64, 66, 71. Уточнения: 44.1, 47.1, 52.1, 67.1, 73.1; M01–M12 — математические/технические контракты. 74 отложен до выпуска по принятому A. См. [REMAINING_POOL](REMAINING_POOL.md), при расхождении с исторической таблицей O05 использовать этот актуальный пул и R14.

## Правило ведения
Новые вопросы записываются в QUESTIONNAIRE до отправки автору; применяется AGENTS.md (принятие заранее записанной рекомендации по пропуску при ответе на раунд, не задним числом); после ответа обновляются QUESTIONNAIRE, REQUIREMENTS, FEATURES, ARCHITECTURE и DESIGN_MAP по необходимости. Соответствующий вопрос закрывается или уточняется здесь. Документы должны быть достаточны для продолжения проектирования без чата, но не объявляются завершенным ТЗ до закрытия вопросов и утверждения математических контрактов.

## O09. Раунд 19: результаты и уточнения
76–78 A: Mesh Bevel первый кандидат, независимые эталоны, точные равные ребра; M02 требует реализации/проверки. 79/81 исправлены автором: острый угол одинаков, арка веерная vs равномерная вдоль биссектрисы; нормали/компенсация сохраняют толщину. Открыта 84 (реальная толщина по локальной нормали vs одинаковая форма арок). 80 A; 82 A + допуск 1e-5 BU для близких точек будущих cuts (85); 83 A (точные guards/диагностика 66/M09). Исходный рисунок: [round19-bend-modes.png](images/round19-bend-modes.png).
Раунд 20: 84–85 уточнения, 86–93 Bounds, mapping, bias, joint snap, tails/Freeze. См. QUESTIONNAIRE; ни один вариант еще не утвержден.

## O10. Раунд 20
### Ответы автора, раунд 20 (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 84 | Автор не выбирает букву: визуализация раунда 20 верна, сделать как на ней; такой результат уже получался в предыдущих версиях. [Утвержденный эталон раунда 20](images/round20-bend-modes.svg). Для показанного симметричного изгиба это соответствует геометрическому принципу A (арки одной формы, сдвиг по биссектрисе), но не считать все словесные формулы и произвольные крайние случаи явно утвержденными. | П (визуальный эталон), О (M03) |
| 85 | A. | П |
| 86 | Поменять местами Min/Max; соответствует A. | П |
| 87 | A с поправкой: при нулевом bounds обрабатывать отдельно, добавляя минимальный bounds. Отменяет часть рекомендации «не добавлять искусственный размер» для расчетного bounds; Actual mesh не изменять, минимальная величина и положение уточняются в 94. | П (направление), О (94) |
| 88 | A. | П |
| 89 | «Да» — A. | П |
| 90 | Собственное решение: пользователь задает относительную поправку к фактической автоматически определенной ширине полосы изгиба, например на 30% больше или на 40% меньше; не абсолютная ширина, не доля всей свободной длины. Нейтральное значение 0%; конкретная база с Freeze и диапазон — 95. | П (уточнение), О (95) |
| 91 | A. | П |
| 92 | «Думаю тут можно опционально сделать.» Поддержать альтернативные критерии выбора пары как опцию, не считать ни один default выбранным. 96 уточняет интерфейс/default. | П (направление), О (96) |
| 93 | A — не указан в ответе на раунд, рекомендация была заранее однозначно записана, прямого противоречия нет; согласно AGENTS.md. | П (по пропуску) |

9 явных ответов включая авторские уточнения; 93 принят по пропуску. 

Раунд 21: 94–96 — три уточнения, 97–103 — Supports, provenance, Merge, triangulation, guards. M01–M12 не объявлять завершенными. См. [QUESTIONNAIRE](QUESTIONNAIRE.md).

## O11. Раунд 21
### Ответы автора, раунд 21 (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 94 | A — симметричный effective bounds шириной 1e-4 BU для нулевого span; исходную геометрию и Actual не менять. | П |
| 95 | A, визуализация верна. Автор не хочет произвольных ограничений -80/+100%, если это только демонстрационный диапазон. Эти значения были условными, не UI-пределами. Нейтрально 0%, естественный нижний предел запроса -100% (неотрицательная ширина), произвольного верхнего продуктового предела не вводить; эффективная ширина ограничена физической доступностью и Freeze, finite representable value/guards. | П (A + уточнение) |
| 96 | Не понял назначение Snap Priority и почему две стратегии. Не считать A/B согласованными и не применять правило пропуска; объяснить на примере и уточнить 104. | О |
| 97 | Нулевой gap совпадает с краем арки, второй cut не нужен. Автор выбирает ограничивать ближайшим допустимым значением (B), без изменения input; недопустимый gap за длиной плеча ограничить диапазоном, gap=0/end boundary использовать без лишних cuts; точная физическая позиция/применимость в M06. | П (B с уточнением) |
| 98 | A; автор указывает, что раньше уже так делали, просит посмотреть. Исторический механизм найден в доступном архивном описании 3.3.2, см. ARCHITECTURE; текущая реализация не проверена. | П |
| 99 | A. | П |
| 100 | A, рисунок верен; требуется определить поведение единственного центрального полигона/сегмента. Уточнение 106. | П (принцип), О (центральный случай) |
| 101 | B: разработать собственную симметричную triangulation n-gons. Автор дополнительно уточнил общий принцип: искать действительно идентичные зеркально соответствующие полигоны меша и гарантировать симметрию только им, остальные — Blender Beauty. Не считать все полигоны симметричными по guide; точная плоскость/критерий сопоставления 105/M08, центральный случай 106. | П (B + уточнение), О (M08) |
| 102 | A. | П |
| 103 | A. | П |

Все 10 вопросов получили явные реакции; 96 остается открытым, 9 направлений согласованы с поправками, принятия по пропуску нет.

Раунд 22: 104–106 (Snap и зеркальное сопоставление/центральный polygon), 107–110 (cleanup, Bundle/layout, standalone generator, build error). M01–M12 еще не завершены. См. QUESTIONNAIRE и R17.

## O12. Раунд 22
### Ответы автора, раунд 22 (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 104 (96) | Не понял, что именно означает pair Snap и откуда/куда привязываются границы. Просит схему на изгибах, не слайдеры; разобрать 104 вместе с 96. Ни интерфейс, ни default не согласованы; не принимать по пропуску. | О |
| 105 | A. | П |
| 106 | A — центральный самосимметричный face: зеркально-инвариантная триангуляция, если существует без новых вершин; иначе Beauty + геометрический tie-break, без центра. | П |
| 107 | A — конечная очистка Z_Bend_* до Join с bypass, непосредственно у выхода; False/loose/instances не изменять. | П |
| 108 | A с детализированным авторским контрактом: модульность; Bundles как типизированные структуры с заранее определенными интерфейсами, без семантически дублирующих схем под разными именами; различные стадии разрешены, стадию явно отражать в названии. Все nodes именовать, содержательные labels и цвета. Генератор хранит ссылки на nodes и per-output reroutes в структуре данных; алгоритмически выбирает доступный маршрут, при коллизии строит новый reroute/маршрут. Для Group Input можно создавать дополнительную локальную ноду рядом с потребителем. После построения всех links collapse Group Inputs и Bundles, повторная упаковка. Frames для уникальных средних вычислительных блоков; Groups для крупных и повторяемых. Автор поручил установить численные лимиты nodes/links. Стартовый проект лимитов в GN_LAYOUT.md, допуски и Blender QA открыты. | П (A + уточнение), О (M11 реализация/лимиты) |
| 109 | A: самостоятельный Python script, внутри небольшой собственный оркестратор для рутинной сборки/организации нод. Сейчас строго Z-Bend, отдельный addon/репозиторий не начинать; полезные решения возможно позже перенести в отдельный оркестратор. | П (A + уточнение) |
| 110 | Автор: «Модифкатор должен всегда создавтаь, с отчетом об ошибках в инфо. Так что вариант А». Приоритет первой фразы: не скрывать и не удалять автоматически частично созданный modifier при ошибке построения; создать/оставить диагностируемую независимую группу, насколько позволяет Blender. Указывать ошибки графа отдельно от layout, не считать ошибочный graph рабочим. Исходный A содержал удаление незавершенных групп и непубликацию неполного modifier; эти части заменены авторской поправкой. Невозможность создать сам modifier из-за отказа Blender API должна быть явно сообщена, без обещания невозможного. | П (A с поправкой) |

6 явных согласований, 104/96 явно открыто. Нет принятия по пропуску.


### Уточнение 96/104 (повтор к раунду 22)
Применение: Snap Straight Margins — две запрошенные дистанции от актуальных границ арки внутрь; Snap Freeze — две защищенные дистанции от краев расчетного занятого интервала, которые могут попасть на арку или плечи. Кандидаты — точки соответствующей опорной guide в нужной метрике; не вершины пользовательского mesh. Схема [схема на изгибах](images/snap-pair.svg). Первый этап — допустимость (резерв 0.02 BU, стороны, пределы, направление Previous/Nearest/Next, symmetry); если оба активны, сравнивать допустимые пары. Иллюстрация: арка 8 равных ребер по 1 BU, запрос Straight Margins (5.2,2.6), Previous. Допустимая пара (4,2) сохраняет долю 2/3, (5,2) ближе к запросу; обе соблюдают направление и резерв. Иллюстрация показывает участки до Straight Margins, не итоговую форму. При одной активной стороне pair priority не применяется.
Повтор 104 (варианты не меняются): A — общее Advanced Menu Snap Priority Proportions (default)/Distance, видимое при активном Snap; B — общий Boolean Preserve Proportions default ON, та же математика; C — собственный вариант (в т.ч. отказаться от настройки); D — отложить. Автор еще не ответил, не считать A принятым. О.

Следующий этап: socket manifest M10, точные M01–M12 и приемка; инженерный проект [GN_LAYOUT](GN_LAYOUT.md).
## O13. Закрытие 96/104 и адаптивный layout

### Дополнительный ответ 96/104 (26.11.2026)
Автор явно выбрал A: после схемы на изгибах оба алгоритма понятны и нужны. Одна общая Advanced menu Snap Priority, Proportions (default) / Distance; не заменяет Previous/Nearest/Next. Новая поправка: при равном отклонении кандидатов Distance приоритет у более длинного плеча; при одинаковой длине плеч использовать Proportions. Инженерная трактовка: среди допустимых пар с одинаковой суммой абсолютных отклонений минимизировать абсолютное отклонение на стороне более длинного straight shoulder соответствующей reference guide до данной операции (для Freeze после Margins; для Margins до них). Если после этого остается равенство либо длины плеч равны в допуске, применить метрику Proportions, затем прежний deterministic tie-break (92). Не применять к одноактивной стороне. Точная метрика/численный tolerance M05; уточнить, если выявится конфликт. Статус П (A + поправка); 96 и 104 закрыты по смыслу.
Дополнение 108: автор отверг жесткие лимиты N/L для выбора Frame/Group. 48 nodes в Frame допустимы, если объединены одним смыслом. Обязателен анализ логической связности/семантики и реального footprint Frame относительно читаемой рабочей области экрана. Если Frame слишком велик, инкапсулировать в Group и декомпозировать внутреннее содержимое на связанные frames/подгруппы (аналог decomposition класса). Численные параметры эвристики из GN_LAYOUT — не продуктовые пороги, должны дорабатываться по фактическому layout/QA. Статус П (уточнение архитектуры), M11 открыт.

Раунд 23: [SOCKET_MANIFEST](SOCKET_MANIFEST.md), 111–115 в QUESTIONNAIRE. Не объявлять математический/интерфейсный контракт завершенным до проверки.

## O14. Раунд 23 и спецификация

### Ответы автора, раунд 23 (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 111 | A. | П |
| 112 | C: 90°, 8 сегментов, Length Before/After 1.5 BU, bevel 0.5 BU, веерный Offset Bend. Остальные непротиворечащие defaults A сохраняются как рекомендация, принятая вместе с уточнением; Profile +0.5, Size Mode Setback, Length pair (1.5,0), Setback pair (0.5,0). Для Radius и Straight Length предложены согласованные стартовые значения (0.5,0) и (1.0,0); это вывод при Angle 90°, а не прямой ответ о каждом socket. | П (авторские значения), Р (согласованные defaults альтернативных размеров) |
| 113 | C: попробовать A (Auto/Custom Menu), если не понравится — вернуться к B (Boolean Custom Bounds/Custom Length). Остальные defaults A. Пробный интерфейс, проверка Blender обязательна. | П (пробный A) |
| 114 | A. | П |
| 115 | A. | П |

Все пять ответов явные. Не применять правило пропуска к дополнительным еще не отправленным вариантам. M10 пользовательский scope и layout согласованы по смыслу, API и конкретные details еще требуют верификации.

Открыты 116–121: defaults, placement, Uniform Fillet end sections, unsupported components, validation, tails. [MATH_CONTRACTS](MATH_CONTRACTS.md), [BUNDLE_CONTRACTS](BUNDLE_CONTRACTS.md), [VALIDATION_PLAN](VALIDATION_PLAN.md), [SOCKET_MANIFEST](SOCKET_MANIFEST.md).

## O15. Раунд 24 — ответы автора (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 116 | A: одинаковая начальная геометрия Size Modes, Radius(.5,0), Straight Length(1,0). | П |
| 117 | A: сохранять Anchor/занятую длину/Freeze 1:1, при необходимости ограничивать Manual Width/Bias и диагностировать. | П |
| 118 | A: Uniform Fillet — translation арок, линейное изменение вектора сечения плеч, Natural/Align при полном setback по исходному варианту. | П |
| 119 | A: немешевые компоненты passthrough, Realize до mesh selection. | П |
| 120 | A: независимые oracle, проверка generated graph, Blender fixtures и visual QA; все обязательные критерии. | П |
| 121 | A: прямой 1:1 хвост по касательной от выхода из Design Bounds, секция из занятой стороны. | П |

Все шесть прямые ответы A, без уточнений и без принятия по пропуску. Раунд закрыт. См. R21; открыты инженерные задачи M01–M12 (не новые вопросы о функциях). [MATH_AUDIT_01](MATH_AUDIT_01.md). 74 номер версии/лицензия остаются на этап выпуска. Код генератора не разрешен.

## O16. Аудит опциональности — раунд 25 (122–133, историческое предложение; закрыто R22)
Автор запросил повторную проверку общей картины одновременно с алгоритмами. [OPTIONALITY_AUDIT_01](OPTIONALITY_AUDIT_01.md) содержит измерение интерфейсного manifest, инженерные эксперименты на совместном Anchor/Freeze/Snap (M04/M05), критерий безопасной дедупликации (M05), оценку эквивалентности supports (M06), карту ветвлений. 122–133 записаны в [QUESTIONNAIRE](QUESTIONNAIRE.md), все О, пока ничего не удалять и не менять R01–R21. Основной блокер — совместимость локального Snap с точным anchor: 681/5580 тестовых случаев упрощенного одного Freeze Start не имеет strict root; варианты в 131. Не считать эти комбинации репрезентативной статистикой Blender workloads.

## Раунд 25 — ответы автора (26.11.2026)
| ID | Ответ | Статус |
|---|---|---|
| 122 | C: Invert Bend не равен знаку Angle. 3 оси × 4 квадранта; знак угла и Invert действуют по перпендикулярным направлениям. Оставить Invert. См. R22 и исторический 4.0.9. | П |
| 123 | A: auto Preserve Symmetry при равном запросе. | П |
| 124 | A: автоматический Natural / Align Faces, без Align Segments menus. | П |
| 125 | B: сохранить Optimize Cuts ON/OFF. | П |
| 126 | A: единое меню Fit Guide / Original Length / Custom Length. | П |
| 127 | B: сохранить Manual Mapping toggle; общий solver. | П |
| 128 | A: независимые Freeze/Margins пары, ноль отключает соответствующую сторону; Supports не меняется. | П |
| 129 | A: единый Distance-first Snap ranking с tie long shoulder, proportions. | П |
| 130 | C: отказаться от Extra Cuts полностью, вместе с Snap to Extra Cuts. | П |
| 131 | A: joint compatible candidates, exact anchor и Freeze 1:1, explicit unsnapped diagnosis если compatible snap невозможен. | П |
| 132 | B: сохранить Symmetric Alternate. | П |
| 133 | A: сохранить Planar и Follow Profile, переиспользовать Slicer. | П |
Все 12 прямые, правило пропусков не потребовалось. Раунд закрыт. [REQUIREMENTS R22](REQUIREMENTS.md#r22-раунд-25--сокращение-опциональности-и-исправление-invert-bend-26112026), [MATH_AUDIT_02](MATH_AUDIT_02.md).

Остались технические M02–M11 (M12 структура приемки принята): совместный Manual solver, symmetry alternate, Bevel, cutter provenance и Blender 5.3 API. Новые продуктовые вопросы в данном раунде не открыты, 74 на этап выпуска.

## Инженерный статус 26.11.2026 — аудит №3
Новых продуктовых вопросов нет. 122–133 закрыты. M04/M05: finite inverse-anchor model degree<=4 tested (12k feasible witnesses, 8k arbitrary fixed-Freeze requests, 404 candidate clamp recovery). Still need joint ranking across station assignments, manual correction global feasibility, exact boundary behavior and numerical tolerance. [MATH_AUDIT_03](MATH_AUDIT_03.md). R22 unchanged, no code permission.

## O17 — раунд 26 (134, О)
[MATH_AUDIT_04](MATH_AUDIT_04.md#6-open-product-ambiguity--q134): острый отрицательный асимметричный Profile=-1 отражает corner относительно наклонной хорды; в общем случае Offset normal-distance miters и Uniform same-arc translation дают разные результаты, хотя симметричный пример 84 остается одинаковым. **134 A рекомендован**: сохранить общие правила обоих modes, разрешить различие в этом случае; B: принудить Uniform к Offset точно при -1 (discontinuity); C: свой вариант; D: отложить. О. Не применять до ответа. Другие проблемы M02/M03 инженерные; M04/M05 full ranking/Manual clamp and M06–M11 remain. 74 — до выпуска.

## Раунд 26 — закрыт R23
134 A (П), разрешено различие режимов на асимметричном отраженном остром Profile=-1. Новых продуктовых вопросов пока нет, инженерные M02–M11 и 74 перед выпуском.

## O18 — раунд 27 (135, О)
[MATH_AUDIT_05](MATH_AUDIT_05.md#6-q135--avoid-unnecessary-manual-correction-vs-best-snap-distance). 135: при одинаково допустимом anchor/статусе Snap можно сохранить Manual Bias +.5 с effective Freeze (.75,.25), либо ради более близкого Freeze (.6,.4) уменьшить Bias до +.2. **A рекомендован**: внутри лучшего direction/symmetry tier предпочесть решения без дополнительного clamp Manual относительно обычной физической saturation, затем Distance; корректировать только если в этой группе нет решения без коррекции. B: Distance до предпочтения неизменной Manual настройки. C свой вариант, D отложить. No new UI. 134 closed R23. До ответа сохранять R22.

## Раунд 27 — закрыт R24
135 A (П). В лучшей direction/symmetry группе приоритет сохранения Manual перед Distance; correction только при отсутствии решения без дополнительной коррекции. Новых продуктовых вопросов из этого раунда нет. Инженерные M04/M05 и остальные M02–M11, 74 перед выпуском.

## Инженерный статус — аудит №6 (26.11.2026)
Раунд 27 закрыт R24. Новых продуктовых вопросов не открыто. General variable-q domain solved as finite polynomial sign partition candidate and numerically tested; final global interval ranking/correction metric/float precision remain. M06 exact unrelated plane overlap demonstrates need for source scope (technical blocker, not a new feature). Native scope preservation/FLOAT provenance M07 pending. [MATH_AUDIT_06](MATH_AUDIT_06.md).

## Уточнение R25 (П)
Angle ±180°, |Angle|>120° не рекомендовано; специальная high-angle local-scope correction не требуется. В рекомендуемой зоне проверять реальные fixtures и обычные ранее утвержденные guards. Точный endpoint ±180°, radius/setbacks, miter/chord degeneracy инженерная проверка; M07 provenance/weld и M08 остаются. Нового продуктового вопроса от автора нет.

## Инженерный статус — аудит №7
R25 accepted. Exact ±180 range and radius candidate derived; true undefined operations guarded, no high-angle special protection. M07 numerical seam candidate and M08 planar self-symmetric triangulation tested; native provenance/merge, standard-range Supports and actual geometry/triangulation parity remain engineering tasks. [MATH_AUDIT_07](MATH_AUDIT_07.md). No new product question.

## R26 — Merge selection закрыт
Прямое уточнение автора: обычный plane-local/per-island Merge by Distance 1e-6, без дополнительных seam matching/batches и защиты различных authored vertices ближе EPS. Не возвращать вопрос 99 A. Остается native FLOAT/доказуемая маркировка cutter FACE и проверка области Selection/атрибутов. M08 Alternate, M05, M09–M11 далее.

## O19 — раунд 28 (136, О)
[MATH_AUDIT_08](MATH_AUDIT_08.md): Q136 о невозможности полного Symmetric Alternate при конфликте чётности. A рекомендован: обычный Symmetric только внутри конфликтующего связного компонента, остальные Alternate; диагностика, валидные диагонали и зеркальность сохраняются. B частичный Alternate с детерминированным нарушением отдельных соседств; C свой вариант, D отложить. Не применять до ответа. M08 joint source/final cycle test и parity solver проверены на exact/abstract oracle, native correspondence/3D/quality ещё открыты. M07 provenance и R26, M04/M05, M09–M11 остаются независимыми.

## Раунд 28 закрыт R27
136 A (П). Независимые согласуемые компоненты Alternate, конфликтующие обычный Symmetric с диагностикой; зеркальность/валидность и topology неизменны. Из раунда 28 новых открытых продуктовых вопросов нет. M08 native correspondence, точность, диагональное качество и общий strip grouping остаются техническими задачами, M05 global ranking/float precision далее.

## O20 — раунд 29 (137, О)
[MATH_AUDIT_09](MATH_AUDIT_09.md): при необходимой Manual correction выбранный q и Snap могут иметь несколько совместимых allocation. A рекомендован: сначала сохранять эффективный Bend Width насколько возможно, затем Bias; B balanced minimax normalized toward-neutral fractions; C свой, D отложить. Не применять до ответа. R24/R26/R27 действуют. M05 global ranking on given domains validated independently with exact candidates/ordered global tolerance bands; actual full domain generation, direction/zero tie cases, precision and GN remain.

## Раунд 29 закрыт R28
137 A (П): необходимая коррекция при выбранном q/stations Width прежде Bias. Из раунда 29 открытых продуктовых вопросов нет. Remaining M04/M05 joint anchor/domain/rank, fixed-q exact allocation, precision, reachable station ties; M07–M11. R24/R26/R27 действуют.

## O21 — раунд 30 (138, О)
[MATH_AUDIT_10](MATH_AUDIT_10.md): exact reachable exterior-origin fixture различает binary vs count direction fallback. A рекомендован: минимизировать количество нарушенных активных snapped направлений, затем прежние R22/R24 tiers; B binary fallback, C собственный, D отложить. Не применять до ответа. R28 fixed-q allocation exact model verified; full continuous domain/native precision remain. R26/R27 unchanged.

## Раунд 30 закрыт R29
138 A (П): partial direction tier is count of violated active snapped sides; Nearest=0. No new open product question from this round. Continuous M04/M05 domain, numeric precision and native target verification remain. Next M07 cutter FACE provenance and native partition feasibility; R26 weld simplified and unchanged.

## После инженерного аудита №11
No new product question. M07 partial engineering evidence: 8400 exact convex partition scenarios; two 144-pair isolated Blender 4.3.2 FAST experiments. Nonmanifold misses at scale100 and plane-distance errors beyond R26 EPS 1e-6 remain. Target 5.3 unavailable here; actual 5.3 FLOAT/Join/Merge acceptance blocking. Do not change R26 from these older-runtime results. M08–M11 and continuous M04/M05 still pending. [MATH_AUDIT_11](MATH_AUDIT_11.md).

## После инженерного аудита №12
No new product question. M04/M05 continuous per-assignment exact algebraic compatibility reference tested, <=6 residual values at fixed q, four assignments. Native numeric root handling, combined global ranking and precision remain. H01–H07 historical observations tracked as regression fixtures, not product decisions; no directly retrieved old screenshots/videos. Target 5.3/other M work unchanged. [Audit12](MATH_AUDIT_12.md), [Historical regressions](HISTORICAL_REGRESSIONS.md).

## После инженерного аудита №13
No new product question. M02/M03 concrete reference candidates and old native Bevel evidence recorded; actual 5.3 wire/profile/semantic stations and Repeat field tests remain. PCR mixed float32 near-179° exception and local determinant diagnostic not production tolerances/mandatory geometry corrections. Need separate explicit permission if preparing isolated target GN diagnostic script; generator still not authorized. [Audit13](MATH_AUDIT_13.md).

## После инженерного аудита №14
R25 directly reconfirmed: [-180,180] inclusive, no new question or clamp. Exact endpoint/chord/station examples and M09 precondition draft recorded. Target-specific numeric tolerances, lazy branching, diagnostics representation, actual Bevel/FLOAT/API unverified. No separate GN probe authorization; no generator. [Audit14](MATH_AUDIT_14.md), [Guard contracts](GUARD_CONTRACTS.md).

## После инженерного аудита №15
No new product question. M04/M05 numerical event coverage/certification candidate tested, complete event identity/order, represented coefficient bounds and rank/knots pending; unresolved search does not imply no Snap. D06 stage handoff plan; R22–R29 unchanged. Target M07/M08/M09–M11 and 5.3 remain. [Audit15](MATH_AUDIT_15.md), [D06 plan](MAPPING_SOLVER_PLAN.md).

## После инженерного аудита №16
No new product question. Joint exact-real D06 reference validated for tested actual station sets and interior/exterior anchors; 81/334 winners irrational illustrate representation risk. Actual Fit/upstream q_auto, zero-total/ties/tolerance, coefficient/event ordering and represented knots remain engineering. M08/M10–M11, native M02/M03/M07 proof and explicit implementation permission remain. [Audit16](MATH_AUDIT_16.md).

## После инженерного аудита №17
No new product question. M08 tolerant matching and common projected triangle DP tested; native quad method candidate, general nonplanar validity/quality/strip grouping and n-gon diagonal emission remain. Native proof requires explicit permission for isolated GN diagnostics (P01–P06 [D11 plan](TRIANGULATION_PLAN.md)); no generator authorization. No R26/R27 change. [Audit17](MATH_AUDIT_17.md).

## Native diagnostics 01
Isolated P01–P06 probe scope authorized by reply «продолжай» following Audit17; product generator still needs separate permission. Actual 4.3.2 GN baseline: P03 129 exact selected diagonals, P02 20/24 single-cut cases + repeat pass, four scale100 failures, P05 CORNER vs failing POINT. P04 arbitrary n-gon emission and actual 5.3, P01/P06 full capabilities, M04/M05 represented ranking remain. No new product question; R26 EPS unchanged. [Report](NATIVE_DIAGNOSTICS_01.md).

## Blender 5.3 / gate (26.11.2026)
Process rule directly stated by author, no questionnaire question: native exclusively 5.3.x; manual QA only after all mandatory automatic checks pass. Target environment still blocked (403 download; not run), 12 host-only gate checks pass. [Gate and handoff](BLENDER_53_TEST_GATE.md). P01–P06, represented Mapping M04/M05, V01–V16 remain; no new product question, no generator authorization.

## G3-01 (26.11.2026) — начало реализации
Автор прямо разрешил написать generator; продуктовые R01–R29 неизменны. [G3-01](IMPLEMENTATION_01.md): root + D01–D03 candidates + D04 seed + isolated D08 single X cut; incomplete/disabled, no user test. Target QA branch 24 PASS / 3 FAIL scale100 rotation / 3 INCOMPLETE, build 02f0899d78e3; no full native acceptance. G3 fixtures now executable in CI; 18/18 host-only tests. Still open D04 full, D05–D13 integration, M10/M11, all V01–V16. This supersedes historical design-only restriction.

## G3-02 (26.11.2026)
[Implementation 02](IMPLEMENTATION_02.md): D01 size modes, exact halfturn seed, native Bevel scoped to round/flat symmetric with two positive shoulders, local guide seam stitch, single-chain orientation, negative chord reflection, matching Flat Guide station IDs/S/Role. Profile/degenerate/asymmetric general solver and D06 onward remain open. 18/18 host tests, 8 required native checkpoint categories pending actual results. Workflow pull_request instrumentation only, manual gate remains false. No R-contract change or merge.

## G3-03 (26.11.2026)
Regular D04 profile field + ordered equal-chord Newton/PCR candidate in GN; native evaluation pending. No R changes; all remaining M02/M03/M04–M11 and V01–V16 still tracked. [Implementation 03](IMPLEMENTATION_03.md).

G3-03 native checkpoint 12/12 PASS, no general acceptance; regular solver still needs broader extreme cases and singular/represented precision guards, exact sharp/zero/full/halfturn and D05 semantic station dedup. Existing unresolved diagnostics and D06–D13 remain. [Evidence](IMPLEMENTATION_03.md).

## G3-04
[Implementation 04](IMPLEMENTATION_04.md): isolated exact case and ordered station candidate; native validation pending. Exact halfturn retracing intermediate nonsharp, extreme regular ratios, final guards, future-cut dedup/Optimize Cuts and D06–D13 remain open. No new R.

G3-04 scoped 13/13 actual native PASS. Scope guard for exact intermediate retracing halfturn explicitly still unresolved; other expected blocks are mathematical degeneracy. Stress, final cut dedup, D06–D13 and overall gate remain. [Evidence](IMPLEMENTATION_04.md).

## G3-05
[Implementation 05](IMPLEMENTATION_05.md): automatic fixed/anchor placement and unsnapped Freeze candidate; actual native validation pending. Coupled Manual/Snap, active Margins, final dedup, complex guide stress and D07–D13 remain open. No new R.

Initial run [45902619139](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902619139), code 07841ef: actual 5.3.0 build 02f0899d78e3; 13/14 scoped categories, 29/30 Mapping outcomes. Trial 18 (Custom Length 0.01, source span 4, Bend Middle alignment) exposed inverse cancellation: guide station at represented anchor maps to 0.00002384185791015625 rather than 0. The overall gate is still closed. Original evidence archived in diagnostics/results (suffix 07841ef); source and fixture digests verified. Follow-up evaluates the same affine free class relative to the known interior Origin/anchor pair, keeping paired boundaries exact; no extra station or product policy. Exact represented anchor roundtrip and actual station inverse now separately asserted. Roundtrip of an arbitrary FLOAT S has unavoidable half-ULP quantization amplified by inverse slope; test bound is point-specific, derived from actual paired knots, with the prior 2e-5 floor retained; independent oracle knot/station/forward thresholds unchanged. Follow-up native run pending; represented continuity/error bounds at extreme ratios remain open.

## G3-05 native evidence — iteration 02
[Run 45902983406](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902983406), tested code [df383ea](https://github.com/OleksGubanov/Z-Bend/commit/df383eac64bd1c21236247de52ca0c756f56db23), Blender 5.3.0 build 02f0899d78e3: **18/18 host, 14/14 scoped native checkpoint categories, 30/30 Mapping fixture outcomes** (23 defined maps + 7 expected blocked; scope guards are not completed Manual/Snap/Margins). Max tested paired knot error 2.21724e-7 BU; max tested FLOAT roundtrip error 2.37823e-5 BU within its 2.47956e-5 bound; independent forward/station/knot tolerances unchanged, actual represented interior anchor exact. Reports and per-trial data in diagnostics/results with suffix df383ea, verified source + fixture SHA-256. No change in R01–R29. Overall gate still FAIL: three scale100 rotated P02 failures, P01/P04/P06 incomplete; manual_qa_ready=false. Remaining D06: active Straight Margins, Manual Width/Bias and joint Snap ranking with represented precision guards; D07–D13 and guide stress/corner cases pending. No release, no manual testing.

## G3-06
[Implementation 06](IMPLEMENTATION_06.md): continuous Straight Margins and after-guide Mapping candidate. Native verification pending; snapped margins, coupled Manual/Snap Freeze, guide stress, D07–D13 remain open. No new R.

## TEST 03 — проверка ориентации
R30 исправляет прежнюю таблицу 40Б по прямой обратной связи TEST 02. Семантика закрыта; ручная проверка X/Y/Z, Invert Bend и Preview ожидается. Прочие функции TEST 02 автор ещё не проверял; не считать принятыми по скриншотам меню.

## TEST 04 — Triangle Slicer
28.11.2026: автор подтвердил корректность трёх осей TEST 03. На его modular wall в Sliced Mesh и Result видны длинные паразитные рёбра; при 66 faces наблюдались 2108 points и 1169 edges. Не считать другие функции принятыми. Оси R30 не изменять. Sliced Mesh artifact cleanup fixed in code; verify same modular asset in Blender, then confirm real cuts, seam connectivity and material/UV preservation. Existing FLOAT precision and other scope blockers remain open.

## TEST 05 — Show Bounds
28.11.2026: автор пока не видит артефактов нарезки TEST 04; это предварительное наблюдение, не полное подтверждение качества. Просит отдельную опцию настройки Bounds с исходным мешем и каркасом заданных габаритов вместо нескольких диагностических коробок.
R31 реализован; ручная проверка Auto/Custom, исходного mesh и одного каркаса, X/Y/Z/Mirror, OFF и Render ожидается. Другие открытые вопросы не закрыты.

## G3-55 / TEST 06 — release candidate (28.11.2026)
28.11.2026: автор TEST 05 сообщил, что остальные функции в его ручной проверке в целом отработали очень хорошо; Beauty работает; Symmetric при изгибе скрыл mesh с D11 warning; Bend Width слишком чувствителен (до 10000%); обсуждает отсчет Straight Margins от внешних концов плеч. Просит зафиксировать рабочую версию, довести небольшие исправления до релиза, затем оптимизировать.
Q139 (П — закрыт 28.11.2026; историческая формулировка вопроса): Straight Margins. A (рекомендуется): Distance X/Y задает минимальную итоговую прямую длину от внешнего конца соответствующей reference guide, 0=inactive, conversion=max(0,request-original shoulder length), затем действующие резерв 0.02, proportion clamp и Snap. При меньшем запросе не сокращать естественное плечо и не менять retained profile; fixed exact length потребовала бы отдельной семантики. B: оставить текущий отсчет от начала/конца дуги внутрь. Требуется прямое подтверждение, поскольку автор спросил мнение, а не однозначно меняет R07. До подтверждения R07 неизменен.
Недостатки: парные n-gons с несовместимой native triangulation, некоторые tied-centroid/degenerate quad cases, Alternate strip roots/parity и общая численная приемка остаются открыты. Изменения TEST 06 еще не проверены в Blender. Existing host 18/18 + syntax; existing native root fixture теперь проверяет curved Symmetric, не запускалась. Это кандидат на первый полноценный релиз, а не опубликованный stable. Релиз после ручного подтверждения измененного Symmetric и Bend Width. Optimization — следующий этап после baseline.

## G3-56 / TEST 07 — visible result on failure (28.11.2026)
28.11.2026: ручной TEST 05: при оси Y исходный modular wall намеренно заворачивается в себя; D09 D10 deformation / Deformation or Planar supports invalid скрывает всю выбранную геометрию. Автор требует всегда оставлять видимую геометрию и понятное объяснение. TEST 06 ещё не проверен. Самопересечение как таковое допустимо, не менять ориентацию/ограничивать геометрию.
Exact failed predicate on user's mesh is unknown: TEST 05 conflated D09/D10, plausible native FLOAT partition on folded mesh if Planar active. Code inspection confirms failed D10 partition invalidates all islands. No Blender or native CI run; existing host checks 18/18 and syntax passed. Existing root fixture adapted to visible unchanged raw input for invalid mapping/preview (not run). Manual check TEST 07 same asset, axis Y, Planar Start/End with positive gap, toggle supports; inspect bend visibility and separate warning. Native geometry and TEST 06 Symmetric acceptance still pending. Release candidate remains draft, no merge/publication.
Q139 then unchanged (historical TEST 07 status).

## G3-57 / TEST 08 — real symmetric triangulation (28.11.2026)
Author corrected interpretation of TEST 05: Beauty worked; both Symmetric modes failed to triangulate normal geometry and showed an error. No Beauty substitution observed. TEST 08 directly solves actual reciprocal quad diagonals independently of Beauty, using canonical geometric ordering and validates reciprocal choices; Alternate uses private station tolerance and actual mirrored non-strip quads, preserving R27. Actual n-gon candidates are checked for reflected child sets before use; general prescribed n-gons and unresolved roots remain open. Native output acceptance now checks all triangles, expected face count and unchanged vertex count; R32 recovery is not success. No Blender/native CI run; 18 existing host-only checks and syntax PASS. Manual acceptance still pending. [Implementation 57](IMPLEMENTATION_57.md).


## G3-58 / TEST 09 — Straight Margins от внешнего конца (28.11.2026)
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.
G3-58 / TEST 09: endpoint conversion перед существующим D06 clamp/Snap; 42 sockets, defaults (0,0), независимые стороны сохранены. Синтаксис PASS; host 19/19, включая новую scalar expression regression (8 примеров). Исторические внутренние arc-distance fixtures явно используют прежний внутренний контракт; добавлены 14 endpoint native trials и проверка public RNA/Preview, нативно не запускались. Blender 5.3.x manual acceptance pending. TEST 06–08 исправления сохранены; draft only.
[Implementation 58](IMPLEMENTATION_58.md).

Q139 закрыт прямым ответом автора: «4.4 да используй спою рекомендацию и потом я проверю билд». A. Новая продуктовая семантика R33 утверждена; ручная проверка реализации остаётся открытой (не повторно согласовывать).


## R40 — закрыто прямым решением автора (30.11.2026)
Cleanup Cut Vertices — принятая функция, не экспериментальная. Final Position изолируется Selective; FALSE неизменен, независимый стек Bend_1/Bend_2 обязателен. Повторного согласования не требуется. Открыта проверка полного native gate, GUI и производительности TEST22; не считать новой ручной приёмкой или разрешением релиза. [R40](REQUIREMENTS.md), [TEST22](TEST22_SELECTIVE_POSITION.md).

## R45 · После 1.3

Q140Б, Q141А и дополнение Invert Selective согласованы. Остаётся оценка на исходном ассете автора в Unity. Угол в четверть поворота служит начальной оценкой для симметричного случая. Подтверждения универсального минимума искажений нет.

## R46 · Итоги проверки ручных переходов

Перенос и диапазон ползунков реализованы. После [проверки](TRANSIT_AUDIT_1_4.md) остаются открытыми контроль итогового порядка сечений, предельное растяжение перед контактом и пояснение неактивных настроек. Универсальный диапазон безопасных позиций не установлен.

## R47 · Границы расчёта Automatic

Пункт 3 реализован. Для каждого слоя выравнивается продольный шаг. На верхней площадке сдвиг в поперечном направлении может увеличиться. Внутренняя и наружная поверхности сохраняют разную среднюю плотность. Контроль разворота после изгиба и ограничение сильного сжатия по решению автора остаются вне задачи.

## R48 · [Guide Mapping](GUIDE_MAPPING.md)

Открыт выбор стратегии размещения стоек. Предлагается сначала сохранить длину и искать ближайшее смещение. Вариант с изменением ширины требует отдельного решения.

## R49 · [Radius и Cut Length](GUIDE_MAPPING.md)

Автоматическое размещение между сгибами отложено. При плотной нарезке автор допускает резы внутри стоек и при необходимости удаляет их вручную после Apply. Автоматический Dissolve не запрошен.

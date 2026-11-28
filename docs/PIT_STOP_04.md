# Pit Stop №4 — G3-46 (28.11.2026)

Срез состояния по [реально проверенному исходнику c1556e2](https://github.com/OleksGubanov/Z-Bend/commit/c1556e2d25d8a2e32cb1fadbb76f1354e1e40691), ветка impl/first-generator. Никаких изменений R01–R29, кода генератора, fixtures, допусков или продуктовых решений. Этот документ уточняет исторические статусы в предыдущих планах.

## Что реально подтверждено

[CI Blender 5.3.0, run 46125836919](https://github.com/OleksGubanov/Z-Bend/actions/runs/46125836919): host 18/18; generator native 56/57 категорий, только G08_axis_repeat FAIL. G01_public_build: 41 публичный input, 62 graph objects включая root, 6010 nodes. Manual 24/24 (19 определённых отображений, 5 ожидаемо заблокированных); 4 новых Freeze примера PASS. Manual cut/deform 8/8 (7 определённых), Fit Snap pipeline 13/13, Exterior Snap 17/17, extended Snap 13/13, exact request witness 10/10. Root candidate 10/10, в частном fixture с внутренним подключением выхода. Доказаны реальные UV/материалы в соответствующих fixtures. PASS scope guard или сбор диагностики не равнозначен успешному выходу геометрии.

Отдельный обязательный native probe gate: 24 PASS, 3 FAIL (P02_cube_100_rotation, P02_open_100_rotation, P02_nonmanifold_100_rotation), 3 INCOMPLETE (P01_bevel_capability, P04_ngon_native_modes, P06_interface_capability). V01–V16 product acceptance не завершена. manual_qa_ready=false. Источник результатов — actual job logs; [artifact 15256110308](https://github.com/OleksGubanov/Z-Bend/actions/runs/46125836919/artifacts/15256110308) сохранён в CI, ZIP не скачан и не проверен независимо. Локальные SHA256 исходника 712a82ed20d85eb529c5922574412a46b5e66052e9fe3dcd7b2b340bef1387ed, fixtures 945f56efc77cb39490bf6e306f4cf205e574bbda0568106f71e311b5c8cbf9cc.

## Карта этапов

| Этап | Реализация на сегодня | Остаток |
|---|---|---|
| D01–D03 | Реальные параметры, Selective, размер/Bounds, рабочие оси, mirror; tested scope | Полная проверка UI, instances/mixed geometry, all-False/bypass, границы и orientation в end-to-end |
| D04–D05 | Native five-point guide, signed profile, general equal-chord solver, unified Bent/Flat, immutable tags | Полный допустимый domain (endpoint/full rounding/reversal), все semantic role и dedup, отсутствие дрейфа |
| D06 | Auto, три Length Modes, Straights, Freeze, Manual, несколько Snap scopes, analytic affine/quadratic interior roots | Общий continuous joint resolver, Snap совместно с Manual на всех placement/anchor cases, physical saturation и correction Width-first по R28, represented numeric roots/ranks |
| D07 | Реальный Cut Plan, finalized Flat, оптимизация, Follow Profile, фильтрация | Все mandatory cuts/near-boundary cases и неизменяемые Snap stations, полный end-to-end |
| D08 | Actual per-original-island native FLOAT difference/intersect, planar cutter/support, cleanup/ordinary local Merge | G08/P02 scale100, arbitrary-plane precision, полная partition/lineage на coplanar, nonmanifold, repeated cuts |
| D09–D10 | Offset и Uniform Fillet в tested scope, фактические deformation + both supports | Full rounding/zero shoulders, крайние секции, поддерживаемый domain/diagnostics, combined pipelines |
| D11 | Native Beauty, certified reciprocal quad and Alternate, component R27, scoped actual n-gon emission | Curved/partial reflection and tolerance policy, compatible diagonal tie/central cases, arbitrary admissible n-gon emission (including feasible common plans differing from native Beauty) without added vertices |
| D12 | Restore orientation, Invert winding, remove Z_Bend_* selected branch, join bypass | Full end-to-end invariants including failures, no leaked attributes or lost bypass |
| D13 | Actual bounds, common six preview selectors, stage routing internally | Public Result/Preview, per-stage diagnostics/debug, real panel/visibility, readable adaptive layout, canonical Bundles and roundtrip (M09–M11/P06) |

The actual root already connects D01–D13 private candidate stages; public Group Output remains connected to bypass only and modifier is disabled. It is not safe to hand this file to the author as a production script. No stage is "complete" solely due to passing isolated fixtures.

## Критический путь

1. D08 — главный внешний технический риск. При plane X=50 фактический шов X=50.00000762939453, при plane X=0 X=-0.000003814697265625; оба вне EPS=1e-6, швы не соединяются. Большие повернутые случаи P02 также падают. Не продолжать бессистемные cutter experiments. Найти решение, строго соответствующее R26; если target native solver не позволяет, предъявить автору конкретные варианты с доказательством перед изменением утверждённой семантики.
2. D06 — самый большой остающийся блок математической инженерии. Довести общий preserved/correctable domain и ranking immutable Snap assignments, physical saturation и Width-first correction к единой MappingSolution. Не заменять Manual Auto; не использовать grid вместо полного решения.
3. D11 — закончить реальное mirror pairing/selection и испускание общей n-gon triangulation; R27 сохранён. Если нужна новая техника или компромисс, согласовать. Не считать native Beauty совместимым по одному факту возможности common plan.
4. Завершить остаточные геометрические cases D04/D05/D07/D09/D10 и общий D12, затем M09–M11 интерфейс/diagnostics/Bundle/layout. Не расширять число исследовательских тестов без необходимости; использовать существующий набор и целевую регрессию при исправлении.
5. Интеграция G4: public output и Preview, весь V01–V16 product acceptance на Blender 5.3.x, обязательные P/M gates (без FAIL/SKIP/INCOMPLETE), только затем ручная QA автора и отдельное разрешение на merge/release.

Оценка: архитектура и основные вычислительные этапы построены; остался качественно важный финальный слой и три сложных алгоритмических блока, а не ещё один параллельный проект. Нативный счёт 56/57 не является процентом готовности. Не обещать дату выпуска по количеству checkpoints. Предлагаемый следующий инженерный приоритет — устранение G08/P02 или явная эскалация его технической неосуществимости, затем закрытие D06/D11 до общих V01–V16. Эта очерёдность — рекомендация, не новое продуктовое решение. Новый нативный прогон для данного документального среза не нужен; исходники не меняются.

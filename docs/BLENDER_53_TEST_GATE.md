# Z-Bend — Blender 5.3 only / автоматический gate
26.11.2026. Прямое указание автора: запускать скрипт только в Blender 5.3, не использовать другие версии для проверки; сначала все автоматические тесты PASS, затем ручное тестирование. Возможен отдельный рабочий чат для развёртывания 5.3 и исследований. Это правило процесса, не новое продуктовое решение. R25 (±180° inclusive), R26 (plane-local Merge, EPS=1e-6), R27 и последующие согласованные контракты не меняются.

## Что сделано
- [Native probe schema 2](diagnostics/z_bend_native_probes.py): версия проверяется до fixture creation; версия, build hash, SHA256 скрипта, 30 уникальных cases; INCOMPLETE вместо PASS для P01/P04/P06 наблюдений без полного доказательства; проверки стадий CORNER; исключение при FAIL/UNSUPPORTED/INCOMPLETE/cleanup error.
- [Host runner](../tools/run_blender_checks.py): путь бинарника только явно, строго 5.3.x до запуска скрипта; factory-startup, timeout, --python-exit-code, проверка case inventory/отчёта/хеша/кода выхода. Нет fallback на PATH. Старый отчет очищается перед запуском. Статусы diagnostics_passed и manual_qa_ready разделены; продуктовый допуск намеренно false до реализации всех обязательных проверок, даже если все ограниченные пробы прошли.
- [Host self-tests](../tests/test_blender_gate.py): 12/12 PASS в CPython, py_compile PASS. Тесты моделируют отчеты и процесс, не запускают Blender. Wrong version, absent/duplicate/extra case, unsupported/skip/incomplete, timeout, wrong digest/metadata, stale evidence, nonzero exit, and no premature manual QA.
- План CI: строго официальный Linux x64 Blender 5.3.0, скачивание архива и официального SHA256 manifest, сверка checksum, запуск через runner, сохранение evidence независимо от исхода. Автоматизация не подменяет реальные тесты. Пин 5.3.0 — воспроизводимая первая цель, другие patch-релизы 5.3.x только после фиксации точного build в отчете.

## Реальный статус
| Проверка | Статус |
|---|---|
| 12 host-only tests gate | PASS |
| Python syntax | PASS |
| Развёртывание 5.3.0 локально | BLOCKED: запрос официального Blender release archive HEAD и GET получили HTTP 403 |
| 30 нативных записей новой schema 2 | NOT RUN в 5.3.x |
| Все P01–P06 и M04/M05 | OPEN |
| Генератор продукта / V01–V16 | NOT IMPLEMENTED — отдельное разрешение требуется |
| Ручная QA | BLOCKED |

Официальный архив: https://download.blender.org/release/Blender5.3/blender-5.3.0-linux-x64.tar.xz ; манифест: https://download.blender.org/release/Blender5.3/blender-5.3.0.sha256 . Доступ/подлинность загруженного архива здесь не проверены: архив не получен, Blender 5.3 не установлен и не запущен. Результаты [4.3.2](NATIVE_DIAGNOSTICS_01.md) — история, не целевая приемка. В этом проходе никакой Blender не запускался.

## Engineering handoff
1. Получить официальную целевую 5.3.x сборку на исполнителе с разрешенным доступом, проверить авторитетный checksum; зафиксировать версию/commit/build/binary provenance. Если недоступна, оставить BLOCKED; не заменять версию.
2. Из корня актуального commit:
   ```sh
   python3 -m unittest discover -s tests -v
   python3 tools/run_blender_checks.py --blender /absolute/path/to/blender-5.3.0-linux-x64/blender --out native-evidence
   ```
   Сохранить лог и JSON; отсутствие отчета/timeout — failure, не PASS. Ограниченный probe gate сейчас не может разрешить manual QA.
3. Запустить и исправить диагностические failures по фактическому 5.3 API/solver, не подменять контракт. Первый приоритет: native FLOAT/scale/plane-local Merge/duplicate seam P02 (проверять старые проблемные fixtures с нуля), wire & custom profile ±180° P01, CORNER P05. Затем реальный mirror/Alternate P03, arbitrary valid n-gon native emission P04, интерфейс/Bundle/Repeat P06; M04/M05 represented rank/knots. Сохранить отдельные регрессии на каждое исправление.
4. Закончив математический и нативный feasibility этап, получить явное разрешение автора на full generator. Реализовать автоматические V01–V16 по [Validation plan](VALIDATION_PLAN.md), сопоставить независимые oracle/stage results, закрыть обязательные P/M cases. Ни PASS исследовательского fixture, ни отсутствие исключения не означают приемку.
5. Лишь после фактического PASS всех обязательных automatic tests на одном зафиксированном билде в 5.3.x, без SKIP/UNSUPPORTED/INCOMPLETE/missing/cleanup errors, разрешить ручную QA. Для автора — визуальные, интерфейсные, seam/shading, practical workflows, а не поиск базовых ошибок. Если нужна другая продуктовая семантика, вопрос заранее в QUESTIONNAIRE, по существующим правилам.

Список незакрытых capabilities — в runner и [remaining pool](REMAINING_POOL.md). Ни CI-конфигурация, ни факт её публикации не означают, что нативные тесты уже запущены или пройдены.

## Актуализация: запуск CI и разрешение реализации
GitHub Actions [run 45887974728](https://github.com/OleksGubanov/Z-Bend/actions/runs/45887974728), source c00d3a593598d65a3aade036b9d88b5b87ded4f0, actual Blender 5.3.0 build 02f0899d78e3; 24 PASS, 3 FAIL (P02 scale100 rotation), 3 INCOMPLETE (P01/P04/P06). Download verified in CI; local 403 earlier is historical. [Actual JSON](diagnostics/results/blender_5_3_0_qa_c00d3a5.json). The correction to Merge by Distance Mode input is effective; no product acceptance. Автор отдельно разрешил generator development; [G3-01](IMPLEMENTATION_01.md) supersedes earlier request to obtain permission. 18/18 host tests, including manifest; generator native checkpoints pending this commit's CI, V01–V16 still open and manual_qa_ready=false.

## G3-02 (26.11.2026)
[Implementation 02](IMPLEMENTATION_02.md): D01 size modes, exact halfturn seed, native Bevel scoped to round/flat symmetric with two positive shoulders, local guide seam stitch, single-chain orientation, negative chord reflection, matching Flat Guide station IDs/S/Role. Profile/degenerate/asymmetric general solver and D06 onward remain open. 18/18 host tests, 8 required native checkpoint categories pending actual results. Workflow pull_request instrumentation only, manual gate remains false. No R-contract change or merge.

G3-02 first actual CI [45890834079](https://github.com/OleksGubanov/Z-Bend/actions/runs/45890834079): 0/8 native generator categories PASS (7 interface API failures, 1 loose bypass failure); verified 5.3.0, 18/18 host PASS. Candidate API and bypass fixes documented in IMPLEMENTATION_02; native rerun mandatory. manual_qa_ready=false.

G3-02 native iteration 02 [45891277772](https://github.com/OleksGubanov/Z-Bend/actions/runs/45891277772): 7/8 scoped generator checks pass in 5.3.0; G04_G05 at 120° native Bevel discretization FAIL. Candidate correction within R15/76 and stronger tests committed; native run pending; product gate and manual QA still closed.

G3-02 native iteration 03 [45891590411](https://github.com/OleksGubanov/Z-Bend/actions/runs/45891590411): 7/8 scoped categories pass; expanded guide regression hits empty output. Added per-trial raw/stitch fixture telemetry, no weakened tests. Manual gate closed.

G3-02 iteration 04 [45891826985](https://github.com/OleksGubanov/Z-Bend/actions/runs/45891826985): 10/14 guide fixtures PASS, 4 raw bevel terminal offsets ~5e-5 break seam connectivity. Evidence archived; candidate degree-one/strict paired reference correction, no change to tolerances. Gate closed pending verification.

G3-02 iteration 05 [45892095235](https://github.com/OleksGubanov/Z-Bend/actions/runs/45892095235), code d835fb1, Blender 5.3.0/02f0899d78e3, 18/18 host and 8/8 scoped generator categories PASS (14/14 guide trials); archived exact reports in diagnostics/results. Overall workflow FAIL (three P02 failures, three INCOMPLETE P01/P04/P06), full implementation and product V01–V16 pending, manual_qa_ready=false. No user test or release.

G3-03: 11 required generator categories (previous 8 + profile field, PCR and regular guide). 18 host pass, exact native run pending; no manual permission. [Implementation 03](IMPLEMENTATION_03.md).

G3-03 run 45899586533: 10/11 categories, 11/12 regular guides pass; N16 asymmetric residual above threshold. Stable analytic chord field and regression added; 12 mandatory categories next. Gate closed.

G3-03 iteration 03 [45899844007](https://github.com/OleksGubanov/Z-Bend/actions/runs/45899844007), code a9cf720, 5.3.0/02f0899d78e3: 18/18 host, 12/12 generator categories, 14/14 prior and 12/12 regular guide cases, 630+630 field checks, 7 PCR systems. Exact evidence archived; overall workflow FAIL and manual_qa_ready=false, no product acceptance. See IMPLEMENTATION_03.

G3-04: added mandatory G04_G05_unified_guide (33 fixtures for sharp, zero/full setback, exact 0/±180 and semantic tags); 13 scoped categories. Actual native pending, 18 host pass; no manual QA. [Implementation 04](IMPLEMENTATION_04.md).

G3-04 run [45901369844](https://github.com/OleksGubanov/Z-Bend/actions/runs/45901369844), code 3ddf364: actual 5.3.0, 18/18 host, 13/13 scoped categories; 33/33 new fixture outcomes (28 defined paths, five expected blocked including unresolved case), six overlapping paths preserve traversal stations. Archives in diagnostics/results. Overall gate FAIL/manual_qa_ready=false; [Implementation 04](IMPLEMENTATION_04.md).

G3-05: G06_automatic_mapping added (30 fixtures) to all 13 prior categories; exact run pending, host 18/18. [Implementation 05](IMPLEMENTATION_05.md); manual gate closed.

Initial run [45902619139](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902619139), code 07841ef: actual 5.3.0 build 02f0899d78e3; 13/14 scoped categories, 29/30 Mapping outcomes. Trial 18 (Custom Length 0.01, source span 4, Bend Middle alignment) exposed inverse cancellation: guide station at represented anchor maps to 0.00002384185791015625 rather than 0. The overall gate is still closed. Original evidence archived in diagnostics/results (suffix 07841ef); source and fixture digests verified. Follow-up evaluates the same affine free class relative to the known interior Origin/anchor pair, keeping paired boundaries exact; no extra station or product policy. Exact represented anchor roundtrip and actual station inverse now separately asserted. Roundtrip of an arbitrary FLOAT S has unavoidable half-ULP quantization amplified by inverse slope; test bound is point-specific, derived from actual paired knots, with the prior 2e-5 floor retained; independent oracle knot/station/forward thresholds unchanged. Follow-up native run pending; represented continuity/error bounds at extreme ratios remain open.

## G3-05 native evidence — iteration 02
[Run 45902983406](https://github.com/OleksGubanov/Z-Bend/actions/runs/45902983406), tested code [df383ea](https://github.com/OleksGubanov/Z-Bend/commit/df383eac64bd1c21236247de52ca0c756f56db23), Blender 5.3.0 build 02f0899d78e3: **18/18 host, 14/14 scoped native checkpoint categories, 30/30 Mapping fixture outcomes** (23 defined maps + 7 expected blocked; scope guards are not completed Manual/Snap/Margins). Max tested paired knot error 2.21724e-7 BU; max tested FLOAT roundtrip error 2.37823e-5 BU within its 2.47956e-5 bound; independent forward/station/knot tolerances unchanged, actual represented interior anchor exact. Reports and per-trial data in diagnostics/results with suffix df383ea, verified source + fixture SHA-256. No change in R01–R29. Overall gate still FAIL: three scale100 rotated P02 failures, P01/P04/P06 incomplete; manual_qa_ready=false. Remaining D06: active Straight Margins, Manual Width/Bias and joint Snap ranking with represented precision guards; D07–D13 and guide stress/corner cases pending. No release, no manual testing.

G3-06: 29 Straight Margins fixture outcomes added to all 14 prior categories. Host 18/18. Native pending; gate closed. [Implementation 06](IMPLEMENTATION_06.md).

First actual run [45910989304](https://github.com/OleksGubanov/Z-Bend/actions/runs/45910989304), 20fbb9d, 5.3.0 build 02f0899d78e3: 13/15 categories PASS, G01_public_build and G06_straight_margins FAIL at graph construction (duplicate logical interface keys for Before inputs and After outputs), no margin trials executed. Original reports archived with suffix 20fbb9d, verified source and fixture digests. Renamed internal Before keys and added fail-fast Graph.interface key collision guard, no math or public socket change. Repeat CI pending.

Second actual run [45911212443](https://github.com/OleksGubanov/Z-Bend/actions/runs/45911212443), 4877a93, 5.3.0: 14/15 categories PASS, 28/29 margin fixtures PASS. Trial 23 asymmetric exact -180: the double oracle expected an extra station at S=1.200000023841858, only 2.3841858e-8 BU below the actual immutable neighbor. Blender's represented sum is exactly that neighbor, S=1.2000000476837158. Other end retains a genuinely distinct representable neighbor (S=1.3499999046325684 vs 1.350000023841858). No generator/math/threshold change: fixture separately checks the effective clamp with independent doubles, then rounds the arithmetic boundary to binary32 from the effective FLOAT inputs before independent clipping. Added bit-identical retained station assertion and explicit -180 station count/tag regression. Original reports/trial data archived; source/fixture digests verified. Repeat pending.


## G3-06 native evidence — iteration 03
[Run 45911449977](https://github.com/OleksGubanov/Z-Bend/actions/runs/45911449977), source `9a703c10d177101f4c3f9a8cdcc9ef0e7e3c1fb7`: actual Blender 5.3.0 build 02f0899d78e3, host step PASS, 15/15 scoped generator categories PASS, Straight Margins 29/29 (27 defined mapped cases, two expected blocked), max tested position error 1.55567e-7 BU, station error 0, metric error 1.65892e-7 BU. Trial 23 exact -180 now PASS. Evidence from actual job log and retained [artifact](https://github.com/OleksGubanov/Z-Bend/actions/runs/45911449977/artifacts/15160880182). Overall diagnostics still FAIL (P02 three rotated-cutter failures at scale100, P01/P04/P06 incomplete). manual_qa_ready=false. No release or product acceptance.

G3-07: added mandatory G08_axis_repeat (nine ordered-plan and nine rejected-plan fixtures) to the 15 prior categories. Host 18/18, native pending. [Implementation 07](IMPLEMENTATION_07.md); product gate closed.

First actual CI [45972597299](https://github.com/OleksGubanov/Z-Bend/actions/runs/45972597299), dbbd7d7: 15/16 categories PASS; new fixture failed on direct material pointer equality (evaluated mesh material ID vs original). No geometry failure was established before that assertion. Test now checks the actual per-face material by unique datablock name (as existing P02 verify_data does), rather than requiring original ID pointer/index equality. Native rerun pending. No algorithm, tolerance, or UV/material repair.

Second actual CI [45972829493](https://github.com/OleksGubanov/Z-Bend/actions/runs/45972829493), a01c180: material check no longer failed before the large-scale multi-cut fixture; G08_axis_repeat FAIL at scale100 with x=-50,+50 (3 faces, 10 vertices instead of 8). This is a real new topology blocker, not a test-tolerance adjustment. Earlier fixtures reached this point without failure. Added per-failing-fixture full vertex/edge/face coordinates and continued assertion-based collection so both large-scale cases can be investigated. No generator or EPS change; no additional weld or projection. Native rerun pending.

Third actual CI [45973068002](https://github.com/OleksGubanov/Z-Bend/actions/runs/45973068002), 4454897: Blender 5.3.0, host PASS, 15/16 generator categories PASS, repeat 7/9 positive-plan fixtures pass and nine invalid-plan outcomes pass (new category FAIL). Exact native topology evidence from CI log: [JSON](diagnostics/results/axis_repeat_failures_4454897.json). At x=+50, both seam partitions contain identical pairs at x=50.00000762939453 (7.62939453e-6 BU off-plane); at x=0, both contain identical pairs at x=-3.814697265625e-6 (3.81469727e-6 BU off-plane). Vertex pairs are colocated, but plane selection correctly excludes them because FLOAT produced them outside the approved EPS=1e-6. This explains the open seam; no relaxed threshold or global merge. Next isolate native FLOAT interpolation in cut-local working coordinates and cutter envelope construction, verify preservation of authored off-plane geometry and attributes against independent fixtures. No claim of resolution. Overall gate FAIL/manual_qa_ready=false.

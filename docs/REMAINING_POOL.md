# Z-Bend — остаток проектирования после опроса №24

Статус: все девять исходных D и 96/104 согласованы (R19); опрос 23 закрыт по смыслу (R20). Раунд 24 закрыт (116–121, все A, R21). M01–M12 сформулированы; [MATH_AUDIT_01](MATH_AUDIT_01.md) — частичная численная верификация формул, не полные fixtures. Генератор и целевые Blender tests не начаты. [MATH_CONTRACTS](MATH_CONTRACTS.md), [BUNDLE_CONTRACTS](BUNDLE_CONTRACTS.md), [VALIDATION_PLAN](VALIDATION_PLAN.md).

## 1. Первоначальные отложенные вопросы
Все девять согласованы по направлению; это не означает готовность математического ТЗ. 71 — R18, проект [GN_LAYOUT](GN_LAYOUT.md).

## 2. Новые уточнения по ответам
| ID | Тема | Что уточнить |
|---|---|---|
| 44.1 → M03 | Uniform Fillet | 84: [визуализация утверждена](images/round20-bend-modes.svg); 118 A утверждает формулу miter translation и нормальные торцы; full setback/Align и сложные случаи проверить. |
| 82 → M05 | Dedup | 85 A: приоритеты и semantic tags, 1e-5 BU; точный tie-break/correspondence. |
| 47.1 → M09 | Коллапс | 83 + 102–103 A: остановить неопределенную операцию, последнее валидное промежуточное состояние с диагностикой; пороги/реализация. |
| 52.1 → M04 | Custom Bounds + fit | 88/89 A, 93 A (по пропуску): source interval, anchor и хвосты 1:1 утверждены; совместная формула. |
| 87 → M01 | Минимальный bounds | 94 A: effective 1e-4 BU симметрично, не менять Actual. |
| 90 → M04/M10 | Bend Width | 95 A: база после Freeze до Bias, signed %, не произвольный -80/+100 range; формула/manifest. |
| 92/96/104 → M05 | Snap Priority | A с поправкой: Distance tie отдавать длинному плечу, равные плечи → Proportions, default Proportions. Метрика и допуски M05. |
| 100 → M08 | Центральный polygon | 106 A: инвариантная triangulation если возможна без новых вершин, иначе Beauty. |
| 101 → M08 | Реальная симметрия | 105 A: source/prepared matching + проверка конечного correspondence, Beauty для остальных; реализация. |
| 67.1 → M09 | Финальная очистка | 107 A: после restore на обработанной ветке до Join, bypass не трогать. |
| 73.1 → M11 | Оркестратор | 109 A: независимый скрипт с mini-orchestrator внутри, внешний addon не начинать; [GN_LAYOUT](GN_LAYOUT.md). |
| 108/110 → M11 | Архитектура | Typed schemas, adaptive semantic decomposition + viewport footprint (R19), route registry, collapse/repack, Info report; API/QA. |

## 2.1. Раунд 24 — 116–121
- 116 альтернативные Size Mode defaults; 117 anchor и feasibility mapping; 118 Uniform Fillet торцы; 119 немешевые компоненты; 120 acceptance gates; 121 straight tails при частично занятой guide. Все A, явно утверждены в R21. Остались инженерные проверки, не повторять этот опрос.

## 3. Математические контракты и технические задачи
Это задачи спецификации, не автоматически новые вопросы автору. Новые варианты предварительно записывать в QUESTIONNAIRE перед отправкой.
| ID | Контракт / результат | Связанные вопросы |
|---|---|---|
| M01 | Рабочее пространство: обратимая матрица T/T^-1, origin, axis/invert/mirror, bounds, сохранение signed offsets, неподдерживаемые компоненты, round-trip. | 46, 50–53 |
| M02 | Bent Guide: координаты пяти точек, все Size Mode, signed Profile, Bevel/альтернатива, равная длина, углы, асимметрия, End Alignment/Optimize Cuts, zero-length и Angle=0. | 48–49, 76–78, 82 |
| M03 | Деформация: формула Offset Bend, Uniform Fillet, Curve Depth в обоих режимах, сечения/стыки, depth reference, коллапс и предупреждения, симметрия. | 43–47, 79–81, 84 |
| M04 | Mapping: reference lengths, piecewise correspondence, fit/custom/off, placement anchors и tails, Manual Bend Width/Bias, Freeze 1:1 и приоритеты, straight margins. | 52, 54–57 |
| M05 | Snap и финальный Cut Plan: совместный выбор, отсутствие цикла, фактическая деформация, дедупликация, точное соответствие source/target и координат разрезов. | 58 |
| M06 | Supports: точные позиции в source/target, нормали плоскостей по актуальным плечам, envelope, невозможные gaps. | 59–61 |
| M07 | Triangle Slicer: аналитическое покрытие, доказуемая принадлежность cutter faces, локальная merge selection, тесты реальных FLOAT Boolean. | 62–63 |
| M08 | Triangulate: алгоритмы Beauty/Symmetric/Symmetric Alternate, n-gons, сохранение данных. | 64–65 |
| M09 | Guards и выход: вырожденные интервалы, численные пределы, предупреждения, очистка и bypass invariants, Preview. | 47, 66–69 |
| M10 | Socket manifest: имена, типы, единицы/default/range/visibility, панели, debug, point size, preview coordinate space, Extra Cuts default и lifecycle. | 68–72 |
| M11 | GN architecture: group/Bundle schema, layout, generator structure, optional orchestrator interface, progress and build failures. | 71–73 |
| M12 | Приемка: независимые эталоны, fixtures, критерии точности/стыковки/UV/material/performance, тестирование Blender 5.3 и формат Python-скрипта. | 75 |

## 4. Предлагаемая последовательность
1. Форма и деформация: 76–85 согласованы по смыслу, визуальный эталон утвержден (R15/R16), M02/M03 в работе.
2. Bounds и Mapping: 86–95 согласованы по смыслу; 96/104 принят с поправкой. M01/M04/M05 в работе.
3. Топология: 97–103 согласованы по направлению, M06–M09 в работе; 105–106 согласованы, точный алгоритм еще M08. Provenance проверить Blender fixtures.
4. Интерфейс и генератор: 107–110 согласованы с поправками, проект GN_LAYOUT, UI проект M10 согласован по смыслу, M11 schema draft BUNDLE_CONTRACTS; API/реализация требуют проверки.
5. Закрыть математическую разрешимость M02/M03/M04/M05, затем M06–M09 и API/контракты M10/M11. M12 уровни и критерии приняты. Проверить целевую Blender 5.3 (локально обнаружена лишь 4.3.2). Только после явного разрешения — код, затем реальные Blender tests.
6. Отдельно перед публичным выпуском: 74 — номер версии и лицензия (срок решения утвержден, содержание нет).

Пул — рабочая очередь, не итоговое ТЗ и не новые утвержденные варианты. Не открывать повторно принятые принципы без конкретного противоречия/нового требования.

## 5. Приоритет после аудита №1
Согласование основных функций и интерфейса завершено по смыслу. Сначала M02/M03 (равные хорды и крайние сечения), M04/M05 (coupled placement / snap / cut), M07/M08 (provenance / symmetry). [MATH_AUDIT_01](MATH_AUDIT_01.md) содержит 9 частичных численных проверок и 15 примеров equal-chord oracle; не полные V01–V16. Далее M10/M11 capability review в целевой Blender 5.3; только после закрытия specification и явного разрешения — реализация. Номер версии и лицензия после приемки.

## 6. Раунд 25 — UX и алгоритмы
122–133 закрыты R22: [OPTIONALITY_AUDIT_01](OPTIONALITY_AUDIT_01.md), [QUESTIONNAIRE](QUESTIONNAIRE.md). R22 имеет приоритет, предложения предыдущего аудита исторические. M04/M05 — 5580-case тест строго локального Nearest + Anchor воспроизвел 681 несовместимое сочетание в упрощенной модели, 561 разрешимы при совместном ranking (еще 120 требуют unsnapped/guard). Exact one-side roots являются кандидатом oracle, не полным GN solver. M05 — критерий избыточности через производные P(x), m(x); M06 — доказанное различие Planar vs Follow даже на прямом плече из-за изменения секций. Контракт, manifest и dependency graph обновлены R22; затем закрыть реальные инженерные пробелы и проверить Blender 5.3.

## 7. После раунда 25
- M01: 12 orientation quadrants confirmed for J candidate; θ=0/legacy and actual winding in Blender still fixture.
- M02/M03: no forced edge tangent constraints; auto Align Faces at full setback, profile equal chunks and boundary section correction need proof/target Bevel test.
- M04/M05: analytic roots for both snapped and one snapped/fixed opposite in automatic allocation, 40k witness tests; Manual coupling, direction/rank and feasible clamp need remaining evaluation. Extra Cuts removed, Optimize Cuts retained, no snap feedback.
- M06/M07/M08: both Supports, three triangulation methods retained; actual cutter provenance, global planar cut scope, alternate strip parity remain.
- M10/M11: 41 sockets, canonical schemas; actual 5.3 API pending. M12 structure agreed, no actual GN tests. [MATH_AUDIT_02](MATH_AUDIT_02.md). No new product questions; version/license before release.

## 8. После инженерного аудита №3
M04/M05: exact finite piecewise polynomial candidate model for Manual, degree<=4, roots and interval solutions, 12k known feasible witnesses across 4 snapped/fixed assignments, 8k arbitrary fixed Freeze requests; 404 clamp candidates recover anchor at q_auto. Remaining global station-pair selection, closest admissible width/bias under joint Snap, class appearance/disappearance, floating-point precision, zero/near-zero intervals. [MATH_AUDIT_03](MATH_AUDIT_03.md); no change to R22, no generator. Next M02/M03 broad geometric validation then M06–M11.

## 9. После инженерного аудита №4
M02/M03 moved forward: [MATH_AUDIT_04](MATH_AUDIT_04.md), stable signed/asymmetric continuous oracle, 2205/2205 equal-chord grid solved, sampled endpoint/near-antiparallel tests. Mesh Bevel-first validation, final equal-chord endpoints, guard precision and global candidate quality/actual GN feasibility remain. 56/585 sampled arc/shoulder crossing cases need finite-poor diagnostics validation, not hidden correction. **Q134 О** only new product clarification: asym negative sharp mode equivalence versus continuous mode-specific formulas. R22 and all prior answers unchanged until response. Next M04/M05 joint ranking and clamp, M06–M11.

## 10. После раунда 26
134 A (П), R23. Особая ветка sharp mode не нужна; дальнейшие M02/M03 verification and target Mesh Bevel unchanged. No open product question from round 26; continue M04/M05 joint ranking/clamp, M06–M11.

## 11. После инженерного аудита №5
M04/M05: pair rejection range proved, 4400 cases matched exhaustive ranking, two-snapped interior anchor exact polygon/interval correction domain with 6000 cases /198000 independent samples agree. Proportional positive class floor candidate; not yet actual GN. Q135 O: unadjusted Manual vs closer requested Freeze ranking, both satisfy same snapped stations/anchor. Remaining general variable-q correction, complete tier ordering and all assignment tests, numerical guards and M06–M11. [MATH_AUDIT_05](MATH_AUDIT_05.md).

## 12. После раунда 27
135 A (П), R24. Сохранение Manual включено в порядок ranking без нового параметра. Проверить general variable-q feasible domain, mixed/zero branches, ranking across station assignments и actual precision. Далее Supports/Triangle Slicer/M08–M11.

## 13. После инженерного аудита №6
General variable-q preserved/corrected domain derived and tested, 9600 trials /470400 comparisons across four assignments, degree<=6. R24 confirmed in preserved-vs-corrected pair fixture. Full global interval tier ranking, correction metric, representable precision and final GN cost remain. M06 plane corner certifier proved and sampled, 2073/4524 conservative opposite-shoulder risks; exact overlap requires source-provenance scope, branch continuity and actual native rejoin validation pending. [MATH_AUDIT_06](MATH_AUDIT_06.md). Continue M06/M07, M08–M11; no new product question.

## 14. R25 — high-angle clarification
Angle limits ±180° (inclusive), above abs 120° not recommended, result responsibility user; no mandatory special overlap correction or source-scope algorithm solely for this range. General guards M09 remain; exact antiparallel mathematical cases need explicit handling, no hidden clamp. M06 high-angle overlap research nonblocking, recommended-range fixtures remain. Next prioritize M07 native provenance/weld and M08.

## 15. После инженерного аудита №7
[MATH_AUDIT_07](MATH_AUDIT_07.md): R25 exact ±180 endpoint/radius candidate (1344 scalar cases), existing guard for undefined reflection/miter; standard-range supports can still intersect opposite plane with long shoulders (110° example). M07 reference seam lineage + conflict-free batch candidate (2500 synthetic tests, 64083 certified pairs, 20339 unresolved deliberately not welded); actual native FACE/edge lineage, FLOAT and selected Merge behavior remain blocking. M08 self-symmetric planar center existence algorithm 1280 exhaustive comparisons, pair matching/quality/Alternate parity next. M04/M05 global all-tier interval ranking and float budget, M10/M11, actual Blender 5.3 still remain. No new product questions.

## 16. R26 — сокращение M07
Merge algorithm по смыслу закрыт: один локальный Merge by Distance на плоскости, per-island, EPS 1e-6; пользователю ответственность за отличные вершины в этом допуске. Не разрабатывать seam keys, reciprocal pairs, batching, conflict graph. Остаются native FLOAT + FACE cutter provenance, plane selection/Join/Merge behavior и attribute transfer. Следующий инженерный этап M08 (Alternate), M05 ranking, M09–M11; no generator.

## 17. После инженерного аудита №8
M08: совместный source/final boundary key (1000 trials, 16044 face records, 0 mismatches), connected strip parity + forced diagonal phases (3000 trials, 7061 components, 306840 exhaustive checks, 0 mismatches), regular-chain 600 cases. Точный conforming 9-quad counterexample: strict alternating parity невозможна. Q136 О, A рекомендован до ответа не применяется. [MATH_AUDIT_08](MATH_AUDIT_08.md). Остаются tolerance, correspondence через slicing/Planar, quality, arbitrary strips/n-gons, target GN feasibility. R26 без изменений. Следующее: ответ Q136 и независимый M05 global ranking/precision, M07 FACE provenance, M09–M11; генератор не начинать.

## 18. После раунда 28 — R27
136 A (П), семантика конфликтной чётности закрыта. M08: strict Alternate на согласуемых компонентах, обычный Symmetric + диагностическое сообщение на конфликтующем. Native verification/tolerance/quality/eligibility pending. Следующий независимый аудит M05 global ranking and float domain. Генератор не начинать.

## 19. После инженерного аудита №9
M05 exact finite event candidate selection on feasible domains (4000 tests incl. float32 q lattice, 163460 exhaustive vs 60162 candidate slots, 0 ranking mismatches) and sequential global tolerance-band filtering (1500 tests, 65274 exhaustive slots, 0 differences). No actual GN precision claim. Q137 О: necessary Manual correction Width vs Bias. A recommended lexicographic Width then Bias; not adopted. Need full combined anchor/domain/rank fixtures, tolerance/real reachable direction & zero tie cases, target API; M07/M08/M09–M11. [MATH_AUDIT_09](MATH_AUDIT_09.md).

## 20. После раунда 29 — R28
137 A (П), закрыта семантика дополнительной коррекции Manual. Следующая инженерная проверка: fixed-q projection and nearest Bias, ordinary saturation/inactive class/anchor degeneracy, combined real station ranking, float/native constraints. M07–M11 remain; generator not authorized.

## 21. После инженерного аудита №10
M04 R28 fixed-q scalar interval clipping/Width then Bias matched independent rational bounded polygon in 4000 cases +700 zero-free-Bend scale cases; 40500 exact round-trips; 217/240 constructed joint cases on finite q lattice, 2619 station/q checks, 434 winner comparisons, no mismatch. Not full continuum/native. Q138 О: partial direction fallback count vs binary, exact reachable fixture; A recommended not adopted. M04/M05 continuous domain/representability/actual GN, M07–M11. [MATH_AUDIT_10](MATH_AUDIT_10.md).

## 22. После раунда 30 — R29
138 A (П), direction tier semantics closed. M04/M05 fixed-q allocation exact model, finite lattice ranking and partial direction fixture verified; complete continuous-domain solver/target precision still open. Next M07 Triangle Slicer: FACE provenance and partition acceptance, target FLOAT behavior, no seam-key weld. M08–M11 continue.

## 23. После инженерного аудита №11
M07 advanced: independent exact convex partition oracle, FACE provenance and legacy FAST observations; 288 paired variants, 576 operations, no FACE tuple or material mismatch but 4 direct / 2 plane-local variants with missed cuts, and large-scale plane error >EPS. Target 5.3 native GN, Join/Merge and full topology verification still open. No generator authorization, no new product question, R26 unchanged. Continue M08/M09 and M10/M11; M04/M05 continuous domain/precision remain. [MATH_AUDIT_11](MATH_AUDIT_11.md).

## 24. После инженерного аудита №12
M04/M05 exact continuous compatibility oracle advanced: reduce fixed-q polygon feasibility to <=6 affine residual extrema; rational sign partitions with degree<=4 factors observed. 10000 exact fixed-q tests, 800 continuous cases incl 534 known feasible witnesses/14652 sampled comparisons; isolated algebraic roots retained. Independent scripts in docs/research; not generator. Floating q quantization demonstrates residual precision risk; full combined rank and native numeric solver open. Historical user-feedback fixtures H01–H07 recorded; screenshots/videos unavailable directly. Next concrete guide/section algorithm M02/M03, numerical root strategy, end-to-end rank, guard/target architecture. [Audit12](MATH_AUDIT_12.md), [Historical regressions](HISTORICAL_REGRESSIONS.md).

## 25. После инженерного аудита №13
M02/M03: 3888 old native BMesh paths (4.3.2), zero-edge/arc profile/mandatory sharp-corner evidence. Target Mesh Bevel (5.2+) Profile geometry documented; canonical forward profile candidate, native target unverified. PCR Newton 945 double +945 mixed-float32 shapes (one >1e-4 recomputed spread at 179°). Section/J affine depth-envelope certifier and 28080 cases, 12 exploratory endpoint singularities. No new product decision. Target Mesh Bevel wire/role/profile and GN field/Repeat feasibility, final precision/quality; M04/M05 actual numeric ranking, M09/M10/M11 and M12. [Audit13](MATH_AUDIT_13.md).

## 26. После инженерного аудита №14
R25 reconfirmed, no clamp to 179. Endpoint chord precision 2200 cases (110 exact); collinear profile 450 cases/10800 illustrative paths; repeated geometric coordinates ≠ same station. M09 consolidated per-artifact guard table; exact math branches separate from finite poor output. Continue preimplementation M04/M05 numeric rank, M08 implementation feasibility, M10/M11 API/schema and G1/G2 closure, actual target testing pending. No diagnostic GN script or generator authorized. [Audit14](MATH_AUDIT_14.md), [Guard contracts](GUARD_CONTRACTS.md).

## 27. После инженерного аудита №15
M04/M05 numerical root-cover candidate: 6605 polynomial/cell pairs from same 800 exact model problems, 1744 occurrences covered, 1468 certified simple/276 uncertified; stress 42 polynomials/42 roots incl. 21 repeated, 3 rootless retained boxes at depth20. Interval bounds from exact coefficients, not complete target numeric solver. [Audit15](MATH_AUDIT_15.md), [D06 preimplementation plan](MAPPING_SOLVER_PLAN.md). Next critical path actual combined multi-pair rank, target coefficient bounds/representability, M08 implementation feasibility, M10/M11 interface/layout/API closeout and M07 actual native target acceptance. No new product question or authorization.

## 28. После инженерного аудита №16
M04/M05 integrated exact-real reference on actual station sets completed for tested interior/exterior anchor inputs (360 cases, 334 exact winners, 81 irrational; 192/192 witnesses, 584 independent algebraic event checks). [Audit16](MATH_AUDIT_16.md) reproduces R29/R24/R28 plus separate no-snap path. Full target float32 coefficient/ordering/global tolerance/represented knots, Fit & actual q_auto, performance remain. To move toward first build focus on M08 native feasibility and M10/M11/G1/G2 contracts, target 5.3 native diagnostics/probes subject to separate authorization. No new product question, no generator.

## 29. После инженерного аудита №17
M08 paired lookup/projected triangulation candidate verified; 1000 collections/17002 faces, 1200 paired triangulation fixtures, 5000 abstract native quad-method mappings. R27 graph solution remains, native strip grouping/correspondence not solved. Need actual 5.3 corner parity + native arbitrary n-gon plan emission (not documented as Triangulate input), source lineage through Supports and native attributes; no implementation-convenience Beauty. [D11 plan](TRIANGULATION_PLAN.md) six diagnostic probes P01–P06; explicit author authorization required, target environment not verified. M10/M11 still need final API/schema, critical path to first build. [Audit17](MATH_AUDIT_17.md).

## 30. Native diagnostics 01 — stage change (isolated probes)
Author permission interpreted for diagnostic scripts only. Actual old GN baseline completed 30 scoped records, 25 pass/4 fail/1 unsupported. Key remaining practical actions: target 5.3 suite run, P01 actual custom profile/wire/roles, P02 native large-scale and island scope, P03 dynamic per-face corner extraction, P04 arbitrary n-gon emission, P05 multi-cut CORNER lineage, P06 real 41 sockets and Bundle/visibility roundtrip. M04/M05 represented solver still open. No generator permission; avoid substituting endless synthetic research for target verification. [Report](NATIVE_DIAGNOSTICS_01.md).

## 31. Target-only validation gate (26.11.2026)
Critical path: provision exact official Blender 5.3.x, execute schema 2 probes, fix actual target failures, extend all P01–P06/M04–M05 capability and regression records, secure explicit generator authorization, build and pass V01–V16 automated acceptance, only then manual QA. 12/12 host-only gate tests PASS; archive fetch 403, no native 5.3 evidence. Legacy baseline can't count. [Gate](BLENDER_53_TEST_GATE.md).

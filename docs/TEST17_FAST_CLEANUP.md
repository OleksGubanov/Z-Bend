# TEST 17 · G3-69 (29.11.2026)

Experimental performance branch from exact author-accepted pre.5. Stable reference remains pre.5 / `5c6661c41a329f75ebb74792336b7038ef912fd4`.

* Source commit: `905e1362b9f6a3ada61969303fb4bf53742b34b8`.
* Source SHA-256: `d47851b4b4652bdc153a5d8f7fec256c12faafb3935b03830b862da28a530442`.
* Reference SHA-256: `677f7baa44b0d35d3c94f504e3748c01c130a5d87ce3fd0e280b52dc334f4c2c`.
* Native Blender 5.3.0, 02f0899d78e3, two threads per process.

## Scope

1. Current/unknown point birth mask, same-cut degree-two fast necessary condition. No candidate means no full proof. Unknown always runs original path. Diagnostic class and birth still emitted.
2. Lazy scalar switches avoid costly certificates after a stopped iteration, absent candidate, unequal seam counts or mutually empty seams.
3. Accumulate already completed left pieces as identity instances, realize immediately before the existing end-weld within the same original island.
4. No changes to solver, cut plan/shape/order, weld tolerance, point protection, source lineage, data transfers, public sockets, or D11 triangulation.

## Measured timing

Native D08 with actual plan rows on the public window and its partial planar dissolve derivative. Median of six warm interleaved dirty evaluations; build and mesh extraction excluded. Other regression processes ran concurrently, so treat the timing as indicative rather than a dedicated hardware benchmark. All ten scenarios had equal canonical geometry/UV/normals/edge marks in repeated samples.

| Fixture | cuts | pre.5 ms | TEST 17 ms | time reduction |
|---|---:|---:|---:|---:|
| original | 1 | 20.7 | 18.6 | 10.2% |
| original | 4 | 53.8 | 48.7 | 9.6% |
| original | 8 | 122.9 | 108.6 | 11.6% |
| original | 12 | 172.3 | 150.8 | 12.5% |
| original | 24 | 263.3 | 238.2 | 9.5% |
| support_dissolve | 1 | 20.1 | 19.3 | 3.9% |
| support_dissolve | 4 | 63.4 | 63.8 | -0.5% |
| support_dissolve | 8 | 114.5 | 106.3 | 7.1% |
| support_dissolve | 12 | 153.2 | 145.7 | 4.9% |
| support_dissolve | 24 | 401.2 | 322.5 | 19.6% |

[Exact benchmark samples](diagnostics/results/test-17/benchmark.json). No extrapolation to the author's real mesh or entire modifier; multi-island performance scaling remains to be measured.

## Regression evidence

- [32/32 raw/clean A/B](diagnostics/results/test-17/peel-ab.json): identical to TEST 16, original artifacts removed (192 total), same diagnostic class counts.
- [24/24 cleanup/protection](diagnostics/results/test-17/cleanup-contract.json), [5/5 paired boundaries](diagnostics/results/test-17/peel-contract.json), [8/8 original island isolation](diagnostics/results/test-17/island-isolation.json), [10/10 cutter checks](diagnostics/results/test-17/slicing-cutters.json).
- [38/38 architecture fixtures](diagnostics/results/test-17/architecture.json), [115/115 editing](diagnostics/results/test-17/editing.json), [23/23 host tests](diagnostics/results/test-17/host-unit.txt).
- [57/57 distinct generator checks](diagnostics/results/test-17/generator-partitioned.json): full-process cases 1–28 and two original native shards 29–42, 43–57. Partitioned coverage, not a single-process completion certificate.

## Next candidate

Batch only independently provable redundant points in the same current half. Preserve the existing serial selection order for interacting candidates and the existing lowest-index endpoint choice. A batch is eligible only when closed vertex one-rings and affected faces/corners are disjoint, with no shared merge destination or retained edge correspondence. Use original integer source-identity maps, one connected merge, one exact data transfer, and a postcondition covering the whole batch. Reject the batch on any failed certificate and execute the existing unchanged single-point procedure. If order-sensitive behavior cannot be proven equivalent, reduce batch or stay serial. Never equate valence-2 with safe removal by itself. Benchmark near 1–12 cuts and 24; measure dense inputs and multiple original islands separately.

The exact author's production blend remains unavailable as mesh and must be tested manually before adopting the optimization. No stable promotion.

**Full public root A/B completed: [120/120 exact canonical matches](diagnostics/results/test-17/pre5-equivalence.json)** (raw/sliced, final triangulated, three source topology variants, five other fixtures). No differing domains, counts, or warnings. Root process exited normally. This is a regression certificate against pre.5 for these fixtures, not universal production acceptance.

## 30.11.2026 — ручное подтверждение автора

Автор прямо утвердил TEST 17 / G3-69 как рабочее решение после проверки Blender 5.3.0 на сложной текстурированной раме `SM_Buildings_B_Window_02.004` в производственной сцене `SM_Buildings_Small_33.blend` с предыдущими модификаторами. Offset Bend, Z, 90°, Length X 1.5 m, Setback X 0.5 m, Profile 0.5, Segments 8, Optimize Cuts, Auto Bounds, Fit Guide, Symmetric triangulation. Сравнение на четырёх скриншотах:
- Cleanup ON: 406 вершин, 1088 рёбер, 684 треугольника.
- Cleanup OFF: 411 вершин, 1103 рёбер, 694 треугольника.
- ON устраняет 5 лишних вершин и 10 треугольников; автор подтвердил отсутствие проблем в своём рабочем сценарии с различными предыдущими модификаторами.
- Симметричная триангуляция работает, но автор отметил значительное замедление.

Считать TEST17 принятой оптимизационной основой, сохранить её **неизменный** исходник с SHA-256 выше, а pre.5 — предыдущим опубликованным эталоном. Автор не просил публиковать новый релиз в этом сообщении; main не менять. Новые оптимизации — в отдельной ветке от TEST17. Не переносить более медленные TEST18/19 автоматически. Отделять проверки, определяющие результат/безопасность и предупреждения, от диагностических повторных проверок; последние переносить в native A/B тесты там, где эквивалентность доказана. Сохранять solver, EPS, geometry, UV/attributes, normals, sharp/seam, actual triangles, режимы, предупреждения. Приоритет D11, затем остальные потенциальные варианты из ALTERNATIVE_ALGORITHMS_RESEARCH.md. Новая версия не допускается к ручной проверке до полного native gate 5.3.0. 

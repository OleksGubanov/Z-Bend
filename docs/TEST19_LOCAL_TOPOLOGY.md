# TEST 19 / G3-71 — targeted optimization results

Candidate `impl/test19-local-topology`, source execution commit `0056752eed8abb8d26c2f20a344f06372c36c485`. Official Blender 5.3.0 `02f0899d78e3`. [Native workflow](https://github.com/OleksGubanov/Z-Bend/actions/runs/46320387888). No main/pre.5 changes.

Historical medians in ms. Comparison within each row only (separate runners for fixtures). Geometry result for TEST 17/18/19 matches pre.5 in all completed cases; pre.4/14/15 often do not, so time alone is not an equivalence criterion.

| Fixture | Cuts | pre.4 | TEST14 | TEST15 | pre.5 | TEST17 | TEST18 | TEST19 | vs pre.5 | vs TEST17 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 1 | 11.19 | 13.08 | 13.82 | 18.47 | 17.92 | 17.71 | 17.36 | 6.0% | 3.1% |
| original | 4 | 30.39 | 43.52 | 51.26 | 75.83 | 77.04 | 78.31 | 76.80 | -1.3% | 0.3% |
| original | 8 | 30.18 | 51.30 | 58.00 | 89.10 | 79.13 | 79.17 | 78.69 | 11.7% | 0.6% |
| original | 12 | 42.10 | 64.93 | 81.56 | 132.46 | 118.83 | 119.98 | 115.69 | 12.7% | 2.6% |
| original | 24 | 82.03 | 135.98 | 166.61 | 232.98 | 212.64 | 210.56 | 210.04 | 9.8% | 1.2% |
| support_dissolve | 1 | 13.07 | 17.03 | 18.52 | 23.21 | 21.34 | 22.63 | 21.97 | 5.4% | -3.0% |
| support_dissolve | 4 | 19.56 | 37.67 | 42.99 | 64.78 | 62.06 | 62.53 | 57.95 | 10.5% | 6.6% |
| support_dissolve | 8 | 27.70 | 61.34 | 78.60 | 101.59 | 94.09 | 94.76 | 97.07 | 4.5% | -3.2% |
| support_dissolve | 12 | 37.08 | 88.98 | 98.62 | 138.19 | 128.79 | 133.00 | 124.33 | 10.0% | 3.5% |
| support_dissolve | 24 | 66.87 | 176.16 | 209.75 | 255.73 | 234.90 | 247.14 | 227.66 | 11.0% | 3.1% |
| 8_islands | 1 | 84.43 | 117.43 | 106.96 | 161.66 | 169.61 | 179.85 | 172.76 | -6.9% | -1.9% |
| 8_islands | 8 | 205.50 | 319.51 | 387.60 | 640.24 | 578.09 | 594.47 | 574.40 | 10.3% | 0.6% |
| 8_islands | 24 | 577.03 | 953.90 | 1210.25 | 1871.68 | 1677.91 | 1703.62 | 1663.67 | 11.1% | 0.8% |

## Individual switch benchmark

All variants are canonical-equivalent to pre.5 on these fixtures. Standalone switches use TEST17 as the structural base. Positive reduction is better; no cross-run absolute comparison.

| Fixture | Cuts | pre.5 | TEST17 | TEST18 | TEST19 | batch | island | birth mask | topology mask | face scan |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 8 | 77.51 | 65.79 | 65.06 | 63.78 | 65.08 | 66.23 | 65.59 | 65.69 | 67.93 |
| support_dissolve | 8 | 144.72 | 141.72 | 138.50 | 133.74 | 138.55 | 138.88 | 142.54 | 131.15 | 138.05 |
| 8_islands | 8 | 907.22 | 897.55 | 844.89 | 815.63 | 816.38 | 837.18 | 820.75 | 894.36 | 819.88 |
| 16_islands | 8 | 1779.80 | 1581.13 | 1621.19 | 1776.46 | 1610.66 | 1602.40 | 1595.56 | 1597.53 | 1628.08 |

The combined candidate was quicker in all three smaller isolated-switch fixtures, but regressed on 16 islands vs TEST17 by 12.4%, matching pre.5 speed. Do not promote TEST19 before further validation and addressing workload sensitivity. Topology mask by itself is promising on dissolved support edges, but standalone benefits are not universal. No certificate, UV protection, original vertex protection, solver, tolerance or published sockets were removed.

Native smoke, focused regressions, generator shards, editing, architecture all passed. Full 132-case pre.5 public/root comparison and 16-island historical perf job remained active at this snapshot. The first workflow had a benchmark-only variable name collision, fixed without changing production graph. All currently completed cases and exact samples in [performance.json](diagnostics/results/test-19/performance.json).


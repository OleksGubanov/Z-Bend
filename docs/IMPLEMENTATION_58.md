# G3-58 / TEST 09 — endpoint-referenced Straight Margins (28.11.2026)

## Решение Q139 A (П)
Прямой ответ автора: «4.4 да используй спою рекомендацию и потом я проверю билд».
R33 (Q139 A, прямое утверждение автора 28.11.2026): Straight Margins / Distance X/Y — минимальная запрошенная итоговая прямая длина от внешнего конца соответствующей исходной reference guide, не расстояние от края дуги. Из фактической immutable guide: `h0=A`, `h1=L-B`, `d0=max(0,X-h0)`, `d1=max(0,Y-h1)`. Нулевой дефицит оставляет сторону неизменной, включая Snap Next. Далее прежний proportional clamp с резервом 0.02 BU и Snap по исходным станциям применяются к дефицитам; ограничения/Snap могут изменить запрошенный минимум. Сохраняются длина guide, retained profile, касательные внутреннего сегмента, перерасчёт Mapping. Не менять Freeze, Supports, R26, R30–R32 или D11 TEST 08.

## Реализация
- В D06, используя уже вычисленные A, B, L фактической исходной guide, преобразуем публичную пару Distance в дефициты до вычисления запроса, clamp, активных сторон Snap и границ U/V. Исходные значения по-прежнему валидируются (неотрицательные, конечные).
- Snap Straights не активируется для стороны с нулевым дефицитом, даже если введено ненулевое Distance и выбран Next. При двух дефицитах прежний selector, reserve и clamp неизменны. Не меняются алгоритмы касательных, сохранения станций, guide/Mapping/Freeze, Slicer, Supports либо D11.
- No new public sockets; 42, Distance defaults (0,0), sides independent. Tooltip explicitly describes minimum reference shoulder length, reserve and Snap.
- Legacy internal arc-distance stage fixtures use explicit arc_requests=True (not a modifier control); production builder uses default endpoint semantics. Existing coverage remains. Added 8 host scalar cases and 14 native endpoint cases to existing G06 Snap fixture (same actual represented asymmetric guide, arithmetic, no-op, one and both sides, three rules, overcapacity); public RNA and Bent Guide Preview regression checks below-threshold with Snap, extension to 1.25 BU, reset.
- Syntax compile PASS; all 19 host-only checks PASS. Native Blender/CI not run per author instruction. No product acceptance or published stable release.

## Manual check
Disable previous TEST modifiers, Run Script on the same wall, Blender 5.3.x.
1. With Length 1.5, Setback 0.5 on both sides, natural reference shoulders are 1 BU at the ordinary 90-degree configuration. Set Straight Margins Distance to (0,0), (.5,.5), (1,1): no shortening or shape change. With Snap Straights ON and Next, sub-shoulder requests still leave guide unchanged.
2. With Snap OFF use (1.25,0), (0,1.25), (1.25,1.25). Requested shoulder length increases to 1.25 BU where capacity permits; other side stays unchanged. Inspect Advanced > Bent Guide; compare Result. Try asymmetry and excessive requests: proportional clamp preserves 0.02 BU of profile, no loss of geometry. Snap may adjust the actual minimum.
3. TEST 08 acceptance: same wall, Triangulate OFF, Beauty, Symmetric, Symmetric Alternate; verify actual triangles, reflected directions, unchanged vertices and no D11 warning; use wireframe. Test Y-axis folded mesh and Planar Supports (visible complete geometry even on handled failure), Bend Width drag and typed values ±25%.
4. Return Preview Result, disable Show Bounds before Apply. Record precise warning/settings/mesh if a regression occurs. No Apply on production files for this internal draft.

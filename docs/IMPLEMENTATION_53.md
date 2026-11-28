# G3-53 / TEST 04 — Triangle Slicer remnants (28.11.2026)

28.11.2026: автор подтвердил корректность трёх осей TEST 03. На его modular wall в Sliced Mesh и Result видны длинные паразитные рёбра; при 66 faces наблюдались 2108 points и 1169 edges. Не считать другие функции принятыми. Оси R30 не изменять.

## Historical comparison
- User-approved 3.9.0/3.3.2 triangle topology; concrete historical code inspected: ZBend_4.0.5.py, ZBend_4_0_9_rev2.py (build_triangle_cutter/build_cell_clip), Modifier_ZBend_Release_v5.1.0.py (triangle_cutter/boolean_pair/source_slicer). 4.0.9 removes cutter faces and face-less points; legacy final weld and collinear collapse are not transplanted because current R26 explicitly requires one local per-iteration Merge. Native attributes continue to transfer through native Boolean, not custom re-projection.
- TEST 03 only deleted marked cutter faces; no subsequent face-incidence cleanup. Face-less edges/points can survive FLOAT and propagate to next iteration, inflate bounds, and deform as long spikes. Visible even in Sliced Mesh; precise causal reproduction in Blender pending.

## Exact change
D08: restored analytical bounding triangle (4.0.9 rev2 / 5.1.0) using Mesh Circle(3)/N-Gon and Set Position; after proven cutter FACE removal and Join, remove all face-less edges then face-less points from D02's guaranteed surface-only selected branch; perform R26 current-plane Merge (1e-6) within each Repeat, and repeat incidence cleanup after Merge. Existing original loose geometry is isolated in unchanged bypass. Shared Planar support cutter receives the same fix. No collinear dissolve, UV restoration, global weld, new solver or tolerance.
- A=(yc,zmax+m+H), B=(yc-W,zmin-m), C=(yc+W,zmin-m), W=spanY+2m, H=spanZ+2m, m=max(.01,.02*max(spanY,spanZ)). Actual rectangle strictly covered; ordered A/B/C normal +X. Planar uses same triangle in projected frame. No axis changes.
- Existing fixture assertions now check every selected vertex/edge has face incidence in repeat and root Sliced/Result. Former circle experiment remains private. No new native runs. Existing 18 host tests passed, syntax passed. Product acceptance not complete.

## Manual verification
Disable TEST 03, run TEST 04 on copy of the same asset in Blender 5.3.x Object Mode. First test Advanced → Preview → Sliced Mesh with Z/90°/Length 1.5/Setback .5/Segments 8/Curve Depth 0, then Result and other axes. Check no protruding loose edges or isolated cutter points; compare vertex/edge/face count and actual seams. Do not promise exact 82 vertices: authored topology and chosen cuts determine count. Original loose geometry/bypass must stay intact. Check UVs/materials, then supports; further FLOAT precision failures remain possible.

Source SHA-256: fdc557b2243097f68ce7c6cc3c9607935ca5fd087a450dc08d033c0c7c9fdc5d.

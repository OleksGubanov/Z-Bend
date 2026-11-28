# Imported architectural fixtures

Kenney authored both CC0 1.0 packs. Imports use the unmodified GLB files, default Blender glTF import settings, and each pack’s own palette. [Building Kit](https://kenney.nl/assets/building-kit) · [Modular Buildings](https://kenney.nl/assets/modular-buildings) · [pinned Modular Buildings mirror](https://github.com/petroulacl/fps-buildings-env-kit/tree/1dd8e932402deb82422920df2e7fd079391e55d3/buildings/kenney-modular-buildings).

| Scenario | Source and explicit setup |
| --- | --- |
| 3 × 3 m planar wall | The two authored upper triangles of Building Kit floor.glb, turned upright and uniformly scaled 1.5×. The isolated surface keeps its own corners and UVs. |
| Wall with an opening | Building Kit wall-window-wide-round-detailed.glb. Use the parent wall mesh, rotate into the local X span. The separate child accessory is omitted. |
| 3 × 3 m solid wall | The complete floor.glb slab, same rotation and scale. Its depth is 0.15 m. |
| Window frame | Modular Buildings window-white-detailed.glb. |
| Canopy | Modular Buildings roof-flat-awning-a.glb. |
| Cornice | Modular Buildings roof-flat-border-straight.glb roof molding. |

The test modifies a mesh copy for orientation and adds one reserved marker to distinguish an actual bend from the unchanged public recovery output. The two wall setups intentionally share one asset. The glTF importer’s native seams and vertex splits are part of the input. Input digests are attached to each native report.

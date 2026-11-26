# Z-Bend native GN diagnostics (P01–P06)

NOT Z-Bend installer, addon, modifier build or release. Isolated native capability/fixture probes authorized after Audit17. Target Blender 5.3+; local report is older Blender 4.3.2, explicitly not target acceptance.

## How to run
Download [z_bend_native_probes.py](z_bend_native_probes.py). In a new/spare Blender session use Scripting → Text Editor → Open → Run Script, then System Console (Windows: Window → Toggle System Console); copy final line beginning `ZB_PROBE_REPORT`. Alternatively run with the desired Blender executable:
```sh
blender -b -t 2 --factory-startup --python z_bend_native_probes.py
```
The script builds temporary objects and GN groups, evaluates and cleans up only its own generated datablocks; no saving/installing, no external Python packages, no output data reconstruction. Use a spare session for native crash risk. Individual FAIL is diagnostic evidence, not necessarily a script crash. PASS is scoped to assertions; UNSUPPORTED reports missing node/socket/mode. Check version/target first.

| Probe | Current coverage |
|---|---|
| P01 | native wire/bevel/linear Profile observations if supported |
| P02 | single cut FLOAT provenance, two branches, local Merge, scale cases + actual two-cut Repeat |
| P03 | known quad-diagonal plan, two native selections, topology/attributes |
| P04 | native Beauty/Clip behavior; arbitrary n-gon plan still unresolved |
| P05 | POINT vs CORNER source-reference native propagation |
| P06 | interface/RNA inventory; full Bundle/visibility schema not completed |
[Native diagnostics 01](../NATIVE_DIAGNOSTICS_01.md), [actual 4.3.2 JSON](results/blender_4_3_2.json).

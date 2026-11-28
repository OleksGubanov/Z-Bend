# G3-51 — Z-Bend TEST 02: UI/RNA initialization
28.11.2026. Feedback from author after TEST 01: multiple problems, empty menus and incorrect axes; screenshot shows empty Length Mode, Guide Alignment, Method and Custom Mesh Length 0 m (agreed default 4 BU).

## Root cause candidate and fix
TEST 01 assigned a still-empty root tree to the modifier before creating its interface, including enums. Interface defaults can differ from the actual per-modifier runtime properties; previous G01 inspected the interface only. No assertion is made that this explains every geometric issue.

- Build graph with modifier disabled and root unattached. Once links and groups are complete, interface_update, reapply all agreed interface defaults, check read-back and actual Menu Switch item names. Assign completed root once.
- Explicitly initialize actual new modifier inputs via `getattr(mod.properties.inputs, identifier).value`, the 5.2+ RNA API used in 5.3, not deprecated IDProperty syntax. Preserve the real menu values by name and actual 2D pairs; Selective starts in VALUE mode as True but remains a FACE field. Use stable IDs (two Distance sockets must not collide).
- Read back all 41 actual values before enable. BuildReport includes modifier_inputs_verified and modifier_inputs dictionary. On failure preserve partial graph and disabled modifier with exact failing parameter/traceback. Only the newly created modifier is initialized; no reset or mutation of earlier modifiers.
- R02 axis contract reviewed: X -> working (x,y,z); Y -> (y,-x,z); Z -> (z,y,-x). Inverse Y=(-d,l,h), Z=(-h,d,l). No change to math or signs, no new auto-axis/fallback. Empty/incorrect axis menu may explain the reported behavior; actual author geometry has not yet been supplied. Existing root fixture now drives the real RNA public menus instead of rewiring the graph and additionally compares default Result on strips in all 3 axes. Product gate remains false.

Official API reference: https://developer.blender.org/docs/release_notes/5.2/python_api/#geometry-nodes and https://docs.blender.org/api/5.3/bpy.types.NodesModifier.html.
No new Blender/CI runs. Existing 18 host tests and syntax compile PASS. Modified native root fixture not run; previous evidence unchanged. No release/merge.

## Next manual check
Disable TEST 01 (otherwise modifiers stack). On a copy rerun z_bend.py; look for Z-Bend [TEST 02], not the old modifier. Verify Bend Axis X, Offset Bend, 90°, 8 Segments, Profile 0.5, Fit Guide, Custom Mesh Length 4 BU, Guide Start, Triangulate OFF, Symmetric, Preview Result. Check each Bend Axis by a straight strip along its corresponding local axis; positive Angle goes X->+Y, Y->-X, Z->+Y. If axes still wrong, send a screenshot of input and result including local axes, Bend Axis, Angle and Invert Bend; do not change the contract on conjecture. If build fails, send ZB_BUILD_REPORT/traceback. Other TEST 01 known limitations remain.

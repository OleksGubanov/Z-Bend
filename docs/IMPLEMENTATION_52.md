# G3-52 / TEST 03 — Bend Axis (28.11.2026)

28.11.2026, прямая обратная связь TEST 02: Bend Axis — ось вращения в локальной системе объекта, не продольная ось. X должен давать прежний TEST 02 Z, Z — прежний X, Y восстановить из 3.3.1 Fix14.5/Fix14.6 и 4.0.9 rev2. Working (Length, Depth, Height): X=(+Z,+Y,-X), Y=(+X,+Z,-Y), Z=(+X,+Y,+Z); default Z. Положительный Angle по-прежнему от +Length к +Depth; T^T для возврата, J и Mirror независимы. Это заменяет таблицу 40Б в R02; не менять другие требования. Blender-приемка всех осей ожидает ручной тест автора.

| Menu | Forward T | Inverse T^T |
|---|---|---|
| X | (z,y,-x) | (-h,d,l) |
| Y | (x,z,-y) | (l,-h,d) |
| Z | (x,y,z) | (l,d,h) |

- Legacy sources: `Modifier_ZBend_Release_v3.3.1_Architecture_5.3_Fix14_5.py`, `Modifier_ZBend_Release_v3.3.1_Architecture_Fix14_6.py`, `ZBend_4_0_9_rev2.py`. Their Bend Axis default is Z and input transforms are Ry(+π/2) for X, Rx(-π/2) for Y, and identity for Z. Exact permutations avoid trig residuals.
- Shared `axis_coordinates` in D03, D12, D13 now implements R30. Menu still X=0/Y=1/Z=2. Bounds use working space as before; signed Angle, Invert J, Mirror parity, bypass, topology/mapping and UI initialization unchanged. Existing native fixtures updated to reflect the restored convention, not executed.
- CPython: 18/18 existing host checks, syntax checks passed. No Blender run, no native CI, no V01–V16 acceptance. Other functionality not verified by the author; keep all existing INCOMPLETE scopes.

## Manual check in Blender 5.3.x
Disable TEST 02 before running new `z_bend.py` on a copy of the same mesh. New modifier `Z-Bend [TEST 03]`, group `Z-Bend | TEST 03 G3-52`. With default Angle 90°, Offset Bend, 8 Segments, no Invert/Mirror, choose Z (expected former X shape on the screenshot), X (former Z shape), then Y (legacy XZ plane; local Y constant through deformation). Verify result and Bent Guide agree; Invert should reflect across local incoming axis, not change axis label. Do not stack previous test modifiers. UI default Z should be populated. Existing TEST 02 menus displayed correctly, but other functional modes remain untested.

Source SHA-256: `c3ca52263478be01f497d62dc02ceb6e682f42c4d2c3ba4f227e1fedd1be9633`.

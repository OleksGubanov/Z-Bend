# G3-45 — preserved Manual placement across three affine regimes

28.11.2026. No change to R01–R29, 41 public sockets, R26 FLOAT cutter, merge tolerance, or required native gates.

## Repair and verified predecessor

G3-44 native CI 52/57: a duplicate logical interface key q/r prevented the new group from being created. Give the selected outputs unique keys q_out/r_out and update both callers consuming selected placement. Checked the literal input/output key inventory before publishing. G11 native n-gon integrated positive (15 triangles) and negative (empty) cases passed with actual native UV/material/CORNER evidence; no n-gon stage change needed in this checkpoint. The longstanding G08 failure remains. See [actual earlier job evidence](https://github.com/OleksGubanov/Z-Bend/actions/runs/46123732725); artifact retained but download HTTP 503, not independently hash-verified.

## Actual unsnapped Mapping

Extend the G3-44 solver from neutral Width / full bend overlap to all three affine overlap regimes, under a certified domain: no effective Freeze; Original or Custom Length; interior source Origin and H strictly in (A,B); T > D=B-A; requested full bend source width Wb strictly between 0 and S; Bias strictly between -1 and 1. Let p=Width/100, k=(S/T)(1+p), Wb=kD and Wsh=S-Wb.

For an occupied interval q..r=q+T containing H:

- If q<A and r<=B: inverse(H)=b-k(r-H), hence q=H+b/k-T.
- If q<A and r>B: beta=(-a-Wb(H-A)/D)/Wsh, invert Bias as in G3-44 to alpha, q=A-alpha(T-D).
- If q>=A and r>B: inverse(H)=a+k(H-q), hence q=H+a/k.

T>D excludes a bend-only interval. Each branch has strictly negative inverse(H) slope in q. At r=B the newly active End shoulder may lower the source start share (positive Bias); at q=A the disappearing Start shoulder may remove a positive share (negative Bias). Both jumps are downward or zero. Therefore there is at most one preserved solution in real arithmetic over all q that contain H. Partial overlap has positive bend width smaller than the admissible full width, so every active shoulder has positive allocation in the open Bias range.

In GN, require each analytic candidate to satisfy its actual represented regime, finite q/r, H interior, exact requested T, and exactly one represented candidate. The existing paired allocator is the final authority on positive classes and actual exact forward Origin; no EPS relaxation, request modification, alternate mapping mode, or saturation. An already certified q_auto remains the nearest possible placement. If no exact represented solution is witnessed, the selected path remains invalid. Fit, active snapped Freeze and preexisting exact fixed placement retain their own handling. Nonzero effective Freeze, external-bend H, T<=D, physical saturation and correction policies remain open.

Existing G06 Manual category covers four additional exact analytic examples (both Width signs in full bend, and one example for each partial overlap); the current Manual pipeline calls the same group. No extra test category. Python syntax and existing 18/18 host checks passed. Native Blender 5.3.0 [CI 46125092412](https://github.com/OleksGubanov/Z-Bend/actions/runs/46125092412): 56/57 categories PASS; only G08_axis_repeat fails. G06_manual_fixed 20/20 (15 defined, five intentionally blocked, maximum oracle error 3.321e-7); all six analytic cases passed including exact Origin and placements. G06_G09_manual_pipeline 8/8, root candidate 10/10. Artifact 15255795339 retained; download HTTP 503, so ZIP not independently verified or archived. Results confirmed from job logs. V01–V16 and manual QA/release remain gated.

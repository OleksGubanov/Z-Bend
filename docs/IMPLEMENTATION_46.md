# G3-46 — unsnapped protected interior Manual placement

28.11.2026. R01–R29, 41 public interfaces, R26 cutter and EPS unchanged. Same required native test categories; no new diagnostic suite.

## Prior verified result

[G3-45 CI](https://github.com/OleksGubanov/Z-Bend/actions/runs/46125092412): 56/57 categories passed, only G08 large-coordinate repeated FLOAT cuts failed. All six new analytic placements passed. Manual fixed fixture 20/20, existing Manual pipeline 8/8, root 10/10. GitHub artifact 15255795339 retained but retrieval returned HTTP 503; logs confirmed, ZIP not independently verified.

## Active Freeze, preserved request

Take effective protected lengths f0,f1 from the established automatic proportional limit, not raw GUI requests. In free coordinates x0=a+f0, x1=b-f1, S=x1-x0, L=q+f0, R=r-f1 and T=occupied_length-f0-f1. Require Origin strictly inside (x0,x1), H strictly between immutable bend stations A,B, T>B-A, non-extreme Bias, positive k=(S/T)(1+p), and 0<Wb(full bend)<S, p=Width/100. Each represented solution must retain exact requested occupied span, T and both source/target Freeze spans.

If L<A and R>B, no protected bend overlap and use the existing both-shoulders affine solution on the free interval, then subtract f0 from L.

For Start+Bend set u=R-H, h=H-A, e=B-H, z=x1, F=f1. For Bend+End reflect it: u=H-L, h=B-H, e=H-A, z=-x0, F=f0. From R28 the free bend width includes protected bend length E=min(F,e-u), so the necessary preserved origin equation is:

    z = k*u + p*E*u/(h+u).

No relevant Freeze or p=0 gives the previous affine solution u=z/k. For E=F solve k*u²+(kh+pF-z)*u-zh=0. For clipped E=e-u solve (k-p)*u²+(kh+pe-z)*u-zh=0. Stable positive-radical branch and zero-quadratic-coefficient linear case; no grid, no tolerance or physical clamp. Select the candidate whose actual represented free interval and protected boundary belong to its respective regime (full owns exact E breakpoint).

For nonzero protected Width contribution require k-p>=0 as a sufficient *solver proof scope*, not a new product constraint. The partial free bend allocation k(h+u)+pE increases with u in both regimes; for p>=0 the derivative of allocated source distance is strictly positive (bounded below by k-p with strictness from h>0); for p<0 it is positive wherever the width is positive, since the negative term is bounded by pE/(h+u). Thus it increases on the positive-width domain; reflection gives strictly decreasing inverse anchor in q. The two-shoulder branch is affine, and at the shoulder disappearance events the signed Bias can only cause downward jumps in q. These give uniqueness of the preserved solution, without selecting a competing root or invoking a correction. Require finite coefficients/positive radical or linear root, the actual represented regime, exactly one candidate and the same fixed allocator's positive-class and exact forward-Origin witnesses. Already certified q_auto remains nearest. If these proofs do not hold, do not emit a substitute mapping.

Actual root uses this unsnapped group; active Snap remains on existing rank paths. Added four exact examples in the existing Manual fixture: both shoulders with neutral and nonzero Width, plus clipped Start+Bend and full-protected Bend+End. Previous no-Freeze examples retained. Construction preflight checked unique logical keys and assignments of the edited graph; syntax and existing host 18/18 passed. Native Blender 5.3.0 [CI 46125836919](https://github.com/OleksGubanov/Z-Bend/actions/runs/46125836919): 56/57 categories PASS, only G08_axis_repeat FAIL; Manual 24/24 (19 defined, 5 expected blocked; all four new Freeze examples PASS), Manual pipeline 8/8, root candidate 10/10. Retained artifact 15256110308; evidence from job logs, ZIP not independently verified. This does not complete general mapping (other anchors, T<=bend span, k-p<0 with active protected contribution, saturation/correction and coupled Snap remain open). V01–V16/manual QA/release stay gated.

# G3-44 — analytic preserved interior Manual placement

28.11.2026. R01–R29, public sockets and R26 cutter/merge are unchanged. No changes to the mandated native test categories.

## D06 — a real placement solver in the requested mapping path

Original Length and Custom Length, no effective Freeze, Width neutral, non-extreme nonzero Bias, interior source Origin, and requested anchor H strictly inside the bend [A,B]. For the strict two-shoulder regime take S=b-a, D=B-A, U=T-D, Wb=S D/T, Wsh=S-Wb. Inverting the origin equation gives

- beta = (-a - Wb (H-A)/D) / Wsh;
- alpha = beta / (1-d) for positive d; (beta+d)/(1+d) for negative d;
- q = A-alpha U, r=q+T.

Here d is requested Bias, T is the original requested occupied length (not the rounded preliminary endpoint difference). The two-shoulder inverse anchor is strictly decreasing in q for -1 < d < 1; when only one or zero shoulders exists the neutral Width makes the inverse affine with slope -S/T. At the boundaries bias can only produce downward jumps: as the End shoulder appears positive bias lowers the source start share, and as the Start shoulder vanishes negative bias loses its positive share. Hence any strict two-shoulder root is unique among preserved solutions. An exact q_auto remains nearest when it is already certified. Otherwise use the analytic root only inside the stated scope, with exact represented T, and check it using the **same** fixed-q actual paired allocator and its exact forward-Origin/positive-class witnesses. No epsilon change, correction, saturation, altered request or fallback to Automatic.

The root calls this unsnapped Manual stage; active Snap pathways still use the prior fixed allocator and ranking. The existing Manual fixture and Manual cut pipeline reference the same unsnapped stage; two exact dyadic examples exercise opposite Bias and Original/Custom modes in the existing G06 category. Other anchor classes, nonzero Width, Freeze, coupled Snap and corrections remain open.

## D11 and verification

Fix the G3-43 fixture group variable shadowing by a native face list; all of its existing topology, CORNER lineage, UV and material assertions remain. G3-43 job logs confirmed 55/57 including 10/10 root and 6/6 Alternate; the failed G11 fixture had not measured the new integrated stage at all. The G08 R26 large-coordinate repeat failure persists; no cutter changes or new diagnostic category. The downloadable evidence service returned HTTP 503 for the prior artifact, so only the linked CI logs are confirmed, not an archived ZIP.

Python syntax and 18/18 existing host checks passed. [Native Blender 5.3 CI 46123732725](https://github.com/OleksGubanov/Z-Bend/actions/runs/46123732725): 52/57 generator categories passed. The G3-44 wrapper had duplicate input/output logical keys q/r; construction failed in G01_public_build, G06_manual_fixed, G06_G09_manual_pipeline and G13_automatic_root_candidate. The new mapping path was therefore not validated. G08 still failed. The corrected G11_ngon_convex_native fixture passed, including the exact positive 15-triangle and negative blocked integration. Artifact 15255007235 is retained on GitHub, but download returned HTTP 503, so the local ZIP/hash was not verified. Results are from the actual job logs. All mandatory V01–V16 and manual QA gates remain closed; no release or main merge.

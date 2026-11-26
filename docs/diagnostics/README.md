# Z-Bend native GN diagnostics (P01–P06)
Not an installer, addon, modifier build or release. Isolated capability/fixture probes authorized after Audit17. Per direct author instruction on 26.11.2026, execute only in Blender 5.3.x; no fallback versions. See [mandatory gate](../BLENDER_53_TEST_GATE.md).

## Engineering/CI execution — not a request for user testing
From repository root, with the exact target executable provisioned:
```sh
python3 -m unittest discover -s tests -v
python3 tools/run_blender_checks.py --blender /absolute/path/to/blender-5.3.0-linux-x64/blender --out native-evidence
```
The runner first checks the executable's version without loading the script; the probe independently checks bpy.app.version before fixture creation. The runner uses a fresh background factory-startup session, no save/install, disposable objects and node groups. It holds the gate closed on error/missing report, bad version, schema/hash mismatch, duplicate/missing/extra cases, cleanup errors, timeout or any non-PASS. Evidence: blender.log, native_report.json, gate.json when available; retain this with the commit and binary provenance. A nonzero exit is expected while mandatory work remains. Do not send this probe to the author for manual testing.

| Probe | Scope, unresolved acceptance |
|---|---|
| P01 | wire/bevel/linear Profile observations, equal-chord and roles unresolved (INCOMPLETE if no error) |
| P02 | single cut FLOAT provenance, two branches, plane-local Merge, scales + actual two-cut Repeat; arbitrary planes/multi-island partition remain |
| P03 | known quad-diagonal plan, two native selections, topology/attributes; actual dynamic pair/parity remain |
| P04 | native Beauty/Clip behavior only, arbitrary n-gon plan emission unresolved (INCOMPLETE) |
| P05 | POINT vs CORNER source reference with stage assertions; repeated cuts and ambiguous/nonmanifold cases remain |
| P06 | interface/RNA inventory only; full public schema/Bundle/visibility unresolved (INCOMPLETE) |

The 30 current records are isolated checks, not the full acceptance suite. Product V01–V16 must be implemented and proven in target Blender before manual QA.

[Historical diagnostics 01](../NATIVE_DIAGNOSTICS_01.md), [archived 4.3.2 JSON](results/blender_4_3_2.json) — evidence of former experiments only. The old script is pinned at [historical commit](https://github.com/OleksGubanov/Z-Bend/blob/f08b04404c94c24e7abe59310d5d36a14d073996/docs/diagnostics/z_bend_native_probes.py); do not repeat those runs.

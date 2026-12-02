# D08 strict birth-snapshot guard — 2026-12-02

**Status:** host-only audit PASS; Blender 5.3.0 native gate NOT RUN. Research only; no product-source change.

## Why this gate exists

The frozen 0.1.0 birth bridge correctly evaluates the local cleanup predicate using snapshot-local POINT/EDGE keys. Its raw host contract still accepts some values through `int(...)` coercion. For example, an INT attribute payload containing `77.5` can be converted to `77` before comparison with a record value of `77`. The real Blender adapter emits integer values, but an offline report/snapshot auditor should reject malformed serialized evidence rather than normalize it silently.

This guard is a separate, stricter oracle. It checks:

- schema version, all four domain counts, and exact Python integer/Boolean types;
- dense POINT/EDGE record indices and consistency of per-record identity flags with snapshot metadata;
- snapshot-local fallback identities equal their array indices;
- unique local keys and valid EDGE endpoint references;
- exact INT/INT8 POINT and EDGE birth values without float/bool coercion;
- finite station values and the frozen Slice / Planar Support attribute names;
- the original snapshot's canonical SHA-256;
- exact equality between the guard's certificate/report and the frozen `d08_birth_profile_bridge` output.

The exact local candidate predicate is unchanged: positive POINT birth, exactly two incident EDGE records, and both EDGE birth values equal to that POINT birth. No global manifold, seam, or cross-snapshot identity rule is introduced.

## Use after the four-object probe runner

From the repository root, after a successful four-object pair run:

```bash
python research/d08_birth_snapshot_guard.py --out-dir evidence/d08-pair-run
```

The command is read-only. It requires `pair_summary.json` and the four fixed snapshot/report pairs:

- `slice__boolean`
- `slice__post_cleanup`
- `planar_support__boolean`
- `planar_support__post_cleanup`

It recomputes each snapshot digest, independently certifies each birth profile, and compares each result with the frozen bridge. The existing pair-artifact and input-snapshot auditors remain separate and still own the complete summary, source, blend, and original-input provenance checks.

## Host evidence

- CPython 3.13.5, Linux x86_64, glibc 2.41.
- 40/40 tests PASS under each `PYTHONHASHSEED` 0, 1, 42 and 12345: **160/160 executions**, zero failures/errors/skips.
- `py_compile`: 3/3 PASS (new guard, exact frozen bridge source, new tests).
- Synthetic fixture: 3 POINT, 2 EDGE, 0 FACE, 0 CORNER; one positive birth; four synthetic profile/stage pairs. The report-equivalence test used the exact `research/d08_birth_profile_bridge.py` source blob from the research branch (Git blob `7199982b3d4e3d2f0d0ceda62818ddd191d09ea8`).
- Exact file hashes are in `research/D08_BIRTH_SNAPSHOT_GUARD_SHA256SUMS.txt`; fixture and run details are in `research/d08_birth_snapshot_guard_manifest.json`, `evidence/d08_birth_snapshot_guard_results.json`, `evidence/host_test_runs.txt` and `evidence/py_compile.txt`.

## Limits and next step

`/workspace` is absent and the prescribed executable `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is unavailable. Blender 5.3.0 build `02f0899d78e3` was NOT RUN. No real evaluated mesh, Boolean partition, cleanup, UV/material/normal transfer, seam certificate, GUI layout or performance measurement is claimed. Frozen 0.1.0 has no persistent POINT/EDGE IDs for these stages; cross-snapshot rebind remains NOT_COMPARABLE. The seam/manifold policy remains an owner decision.

Next: restore the exact pinned binary, run the unchanged 40-case 0.1.0 geometry baseline, capture the four probes with the saved original input snapshot, then run the pair-artifact auditor, input-snapshot auditor and this strict birth-snapshot guard. Only after that should native FLOAT partition and 1/4/8/16-island measurements continue.

# D08 — incidence-delta updater source audit

**Date:** 2026-12-02  
**Status:** host-only source audit; two correctness-contract gaps reproduced; native Blender gate remains blocked. No product change.

## Frozen comparison identity

- Main / tag / research-branch baseline source blob: `1b972f313b8d2697274e28d194aad6d59c8f344c`.
- Frozen release commit: `367aacffa24b4267b82b87262c35d538a687687f`.
- Released source SHA-256: `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`; 545888 bytes as recorded by the release manifest.
- Research branch pre-write HEAD: `734d0b12dd0d1c3fe450cacc4296de9ca6e6d74d`; it was identical to the branch head immediately before this audit.
- `z_bend.py` blob on main, `v0.1.0`, and the research branch was re-fetched and matched exactly.

## Archive integrity finding

The archived updater was retrieved from:

`research/archives/D08_INCIDENCE_DELTA_2026-12-02.tar.xz`

| Check | Observed |
|---|---|
| Git blob SHA-1 | `051ba2e93d36b682e1793353cd8f5019adbd46fe` |
| Stored bytes | 14,747 |
| Actual SHA-256 | `a5b6ab7ebf931eb3cadc99b3f6529d62d135d69b4215a3ed18aea1297e2cd692` |
| Sidecar SHA-256 | `c26cc3cf36028ab2294e4b1bd3d5b920d1b96b121b964fe3ddc76e55da66e45f` |
| Sidecar match | **NO** |
| `xz -t` | **FAIL — Compressed data is corrupt** |

The XZ decoder failed at input offset 13,568 after yielding a 73,685-byte uncompressed prefix. Nine complete tar members were recovered; the next Markdown member was partial. The archive is not accepted as a complete package and must not be republished or used as a release artifact.

The recovered updater module is 15,597 bytes with SHA-256 `f28cc9fdced84b672c2a333cd5cf730f56b595be1011e4213a4dc51d3ba05fe2`, matching the module hash embedded in its recovered manifest. The runner, tests, fixture-hash list, benchmark JSON, unit log, and compile log also match their embedded manifest hashes. This validates those recovered members, not the truncated archive as a whole.

## Reproduced host checks

Recovered source and tests were run directly under CPython 3.13.5 / Linux x86_64:

- Unit tests: **14/14 PASS**, 0 failures, 0 errors.
- Python compilation: **3/3 PASS**.
- Benchmark runner: exit 0; all **16/16** 1/4/8/16-island × 1/4/8/16-batch fixtures completed with exact final-digest parity.
- Benchmark method: 2 warmups and 7 interleaved repetitions per strategy.
- Median of fixture medians: scan **4.7730005 ms**, full rebuild **3.7242185 ms**, delta **1.6703585 ms**.
- Delta won **12/16** fixtures against scan and **12/16** against rebuild.

These are host-model timings only. The fixture generator creates prescribed disjoint incidence patches; it is not a Blender Boolean, Geometry Nodes, attribute-transfer, or modifier benchmark.

Recovered source SHA-256 values:

- Module: `f28cc9fdced84b672c2a333cd5cf730f56b595be1011e4213a4dc51d3ba05fe2`
- Runner: `7d076b429ad99675340afaa50a6fa93cc575099837c98514a58c38116252409c`
- Tests: `f93ef128b143f148a6da9cf29394b5c77b662a034dffb07192b97f1571466178`
- Fixture hash list: `ae6ebfe9e23aca8a7300d67345c722521e0c35a0ffc12dc6b098d0865386db7b`
- Embedded 16-fixture manifest JSON (11,119 bytes): SHA-256 `4719c917ebb13240c737d1a4f70d7df0c79883f279fb2ebb2bfce7f7e482707b`.
- Embedded benchmark JSON: `b3e71bf9585f6930eb43dd6d861036838e869a632ee3ecebf2cf954b928ff261`

## Correctness-contract gaps reproduced

### 1. Mutable index state is not covered by the stored before-digest

`IncidenceIndex` exposes mutable `edge_ids`, `edge_to_faces`, and `face_to_edges` containers. `apply_delta` compares the saved `index.digest` scalar with `delta.before_digest`, but does not recompute or otherwise bind that digest to the current mutable containers.

Adversarial fixture: two disconnected components; mutate an untouched `edge_to_faces` entry without changing the saved digest, then apply a valid delta affecting only the other component.

- `apply_delta`: **ACCEPTED**.
- Independent scan parity after application: **FAILED**.

This is a reproduced reliability gap if callers can retain or mutate references to the index's public containers. Before native use, either encapsulate the mutable state so external mutation is impossible by contract, or use a representation/update API that preserves the integrity invariant without an unmeasured full rebuild.

### 2. The after-digest has no independently enforced provenance

`TopologyDelta` carries an `after_digest`, but `apply_delta` receives no independent `actual_after` snapshot. The consumer therefore cannot distinguish a digest derived from the real post-mutation topology from one derived from the same incomplete delta it is checking.

Adversarial fixture: omit an added FACE and set `after_digest` to the digest of the correspondingly incomplete predicted snapshot.

- `apply_delta`: **ACCEPTED**.
- Result versus intended actual-after snapshot: **NOT EQUAL**.
- Result versus forged predicted snapshot: **EQUAL**.

An honest producer that independently computes the digest from the actual mutated mesh may detect omissions. That provenance is not enforced by this module's API. Keep the independent `actual_after` reference oracle for tests; any production event-ledger alternative must separately prove that its witness is sourced from the actual mutation, not merely regenerated from the delta records.

### 3. POINT/EDGE birth correspondence is outside this model

The updater snapshot stores EDGE identifiers and FACE-to-EDGE loops only. It has no POINT domain, endpoint keys, coordinates, birth attributes, or ID-reuse mapping. It also rejects an EDGE identifier appearing in both removed and added sets in one delta.

Consequently this model cannot establish exact POINT/EDGE birth correspondence or same-ID endpoint rebind. Those cases must be covered by a separate V/E/F endpoint-aware oracle and then by native Boolean output. This is a scope limitation, not a new topology policy.

## Integration decision

**Do not integrate this updater into Z-Bend.** It remains an isolated incidence-only research model. The two reproduced gaps and missing POINT/EDGE identity are unresolved. No new manifold, seam, Freeze, R42, or other product semantics are proposed.

Before any further native integration:
1. Recover or regenerate the complete source package; verify `xz -t`, archive SHA-256, and every member hash.
2. Define the index ownership/mutability contract and add the untouched-entry mutation regression.
3. Require an independently sourced after-state witness in the reference oracle; add the self-consistent incomplete-delta regression.
4. Specify the EDGE ID lifecycle and endpoint/POINT birth mapping explicitly.
5. When the exact Blender 5.3.0 build is available, run the unchanged 40-case 0.1.0 geometry baseline first, then native POINT/EDGE correspondence and paired cleanup/seam probes.

## Runtime and safety

The required binary `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` with build `02f0899d78e3` is unavailable; `/workspace` is not mounted. Native tests, the corrected 40-case geometry rerun, GUI layout, FLOAT partition, real Boolean correspondence, seam certification, and native island benchmarks remain **NOT RUN**.

All three workflow files were re-fetched on main and target and their blob SHAs matched: native `4f13b96ed6227e347e80a6e243297bb8201df65c`, nightly `35617e3d9c406dc9aa77cf5155efbf0183bcef6e`, TEST20 `51f4969774fb5e0775411e9f5f6245fe1e0c1256`. Native push excludes `impl/**`; nightly is qa-only; TEST20 PR base is `impl/test17-fast-cleanup`. No PR targets this branch. Writes use `[skip ci]`; no Actions, CI, paid compute, release, merge, or promotion was run.

No product source, main/tag, release asset, pre.5, TEST17, historical TEST20/22/23/24, 46 public input IDs, R40–R43, or Z UV Pack was modified.

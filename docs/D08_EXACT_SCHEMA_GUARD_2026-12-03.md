# D08 exact schema/index guard — 2026-12-03

Frozen baseline: 367aacffa24b4267b82b87262c35d538a687687f. Product source and public interface untouched.

The isolated exact-index guard now rejects schema_version values unless type(value) is exactly int and value == 1. This closes Python's bool/int equality loophole (True == 1), as well as float 1.0 and string "1". Existing exact topology index/range checks remain unchanged.

Host verification on CPython 3.13.5:
- 22/22 unittest PASS under PYTHONHASHSEED 0, 1, 42, 12345 (88 executions).
- py_compile 2/2 PASS.
- Fixture: 3 POINT, 3 EDGE, 1 FACE, 3 CORNER; schema negative cases True, 1.0, "1".
- Guard SHA-256: 98b06ad5dfb3876dc6dfcffb1d204d26024b490b0a47450c4fdbbabdf798862d
- Test SHA-256: b2e3d01eb8f6f0b7b900dfc90c6d0bde78e030fffefd5a638d0908012f2206e2

Scope limitation: this commit updates the standalone research guard only. It does not yet integrate the guard into d08_input_snapshot_contract.validate_input_snapshot; the existing contract still has schema_version equality and permissive bool checks at some topology fields. No integrated contract PASS is claimed.

Blender 5.3.0 build 02f0899d78e3 is unavailable at the required path. No native geometry or performance tests were run. Next: integrate the guard into the snapshot contract, translate ExactIndexError to InputSnapshotError, add contract-level regression cases, and rerun the combined host suite. Then, only with the exact Blender runtime, run the unchanged 40-case 0.1.0 baseline before D08 native probes.

No main/tag/release asset, product source, pre.5, TEST17, historical TEST20/22/23/24, workflows, Z UV Pack, release, merge, promotion, Actions or CI changed/triggered. Commit uses [skip ci].

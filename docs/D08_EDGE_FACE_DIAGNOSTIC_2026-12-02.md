# D08 — diagnostic-only EDGE→FACE incidence

**Status:** host-only diagnostic PASS; Candidate acceptance unchanged; native Blender 5.3.0 NOT RUN.

## Baseline

- Exact 0.1.0 baseline: 367aacffa24b4267b82b87262c35d538a687687f.
- Released source SHA-256: 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.
- Runtime: CPython 3.13.5 / Linux x86_64.
- Fixture manifest: 120 cases; SHA-256 672cd9634f75d24ed361ee0e5059bf80628ff0a6bb2d48f2dac06be951df9ab7.

## Diagnostic implementation

Added an optional EDGE→FACE incidence map, separate from Candidate certification. It reports boundary (1 face), manifold (2), non-manifold (>2), loose (0), and missing-domain edges within a certified candidate's closed one-ring. It does not accept/reject candidates and does not repair topology.

Safety behavior:
- Exact map parity against a slower edge-by-edge scan on all 120 fixtures.
- Stale/foreign snapshots return stale; unsupported self-edge loops return unsupported with no partial map.
- Loose edges are retained with zero incident faces; face-derived edges missing from EDGE domain are reported, not repaired.
- The existing Candidate result is unchanged.

## Results

- New edge-face diagnostic tests: 11/11 PASS.
- Combined D08 host suites: **72/72 PASS**.
- Python compile: **14/14 PASS**.
- 100 randomized small-topology seeds; exact EDGE→FACE map parity.
- Companion high-valence study retains 500 randomized seeds and 540 adversarial fixtures.
- 120/120 diagnostic fixtures matched the scan map.
- Three deliberately constructed candidate rings were flagged with a non-manifold edge of face multiplicity 4; the existing Candidate oracle still certified them. This is a diagnostic observation only.

## Interpretation

The diagnostic makes an existing oracle boundary visible: the two-edge/one-face/provenance/collinearity certificate does not enforce manifoldness of every edge in the candidate's closed one-ring. The separate EDGE→FACE map can identify this condition without altering accepted Candidate records. A consecutive repeated face-loop vertex makes the diagnostic unsupported and returns no partial map; it does not change the oracle's own behavior.

No stricter policy is adopted. Any future change to Candidate eligibility for non-manifold edges or degenerate incident faces requires explicit owner approval. The open issue remains D08-ORACLE-MANIFOLD-SCOPE.

## Package and evidence

- Full package: ZBend_D08_TOPOLOGY_DIAGNOSTICS_2026-12-02.tar.xz.
- Archive SHA-256: 587f987cfd94ffc942eb03ceba2b76f830528b0fdccae0cf89b450c2add58035.
- Compact checkpoint: evidence/d08_topology_diagnostic_checkpoint.json.
- Fixture manifest and full test logs are included in the archive.

## Blocker and next step

The exact Blender 5.3.0 build 02f0899d78e3 is unavailable at /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender; /workspace is not mounted. This study is not a Boolean/GN test. The corrected 40-case geometry rerun, actual POINT/EDGE birth correspondence, paired cleanup/seam certification, FLOAT partition, native 1/4/8/16 island accumulator/performance and GUI layout remain NOT RUN.

When the pinned build is restored, verify version/build and run the unchanged 40-case 0.1.0 baseline first. Keep this EDGE→FACE map diagnostic-only unless the owner approves a new topology-validity contract.

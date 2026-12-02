# D08 — delta provenance contract harness (host-only, 2026-12-02)

## Scope and baseline

This is a new, independent reference-contract harness on impl/research-0.1.0-d08-batch-collapse, whose merge base remains the frozen 0.1.0 commit 367aacffa24b4267b82b87262c35d538a687687f. Pre-write branch HEAD was 6f388f802208af623cb2c2f8bdf08208cd4f54f7 (45 commits ahead, 0 behind).

This work does **not** claim to have source-audited the previously archived D08_INCIDENCE_DELTA_2026-12-02.tar.xz updater. That binary archive was not extracted in this pass. The new code is a separate correctness oracle for the producer/consumer contract to apply when that updater is locally available.

## Contract exercised

The reference snapshot contains the complete vertex domain, edge IDs and endpoint pairs, and face IDs with ordered vertex cycles. Its canonical SHA-256 witness is domain-tagged and includes revision, all records, and the independently scanned EDGE→FACE incidence map (including zero-incidence loose edges and per-face multiplicity).

A delta explicitly carries removed/added vertex IDs, full removed/added EDGE records, and full removed/added FACE records. An EDGE ID rebind is represented as removal plus addition, whether the endpoint key stays the same or changes. A changed FACE record under a reused FACE ID is also represented as removal plus addition.

The consumer is deliberately fail-closed:
1. It requires an independently supplied actual_after snapshot. A producer's self-reported after-witness alone is not sufficient.
2. It validates revision lease and the before-witness against the actual before snapshot.
3. It applies the delta to an immutable copy, checking exact removed records, duplicate IDs, endpoint validity, and ID collisions.
4. It requires exact equality between the reconstructed snapshot and the independent post-mutation snapshot.
5. It recomputes the after-witness from that actual snapshot before returning the new incidence index.

This catches an incomplete delta even when the producer forges an after-witness for its own incomplete predicted state. Rejected deltas do not mutate the input snapshot/index.

The oracle preserves non-manifold incidence multiplicity and loose edges; it introduces no manifold or degenerate-face eligibility policy. The open D08-ORACLE-MANIFOLD-SCOPE owner decision remains open.

## Host results

Runtime: CPython 3.13.5, Linux x86_64.

- Unit tests: **20/20 PASS**, 0 FAIL, 0 ERROR, 0 SKIP.
- Repeated under PYTHONHASHSEED=0,1,42,12345: **20/20 PASS per seed** (80 successful test executions).
- Python compilation: **3/3 PASS** (reference module, runner, tests).
- Deterministic property matrix: **256 sequences / 2,176 delta applications**.
- Matrix covers 1/4/8/16 disconnected islands and 1/4/8/16 mutation rounds.
- Every intermediate delta result exactly matched an independent full EDGE→FACE scan.
- Fixture output was byte-identical under all four hash seeds.

No performance result is claimed: this is a correctness/provenance harness. It deliberately compares the reconstructed complete snapshot with a separate actual-after snapshot; that full validation scan is not proposed as a hot-path implementation.

## Reproducibility and SHA-256

Files:
- research/d08_delta_provenance_audit.py
- tests/test_d08_delta_provenance.py
- research/run_d08_delta_provenance.py
- evidence/d08_delta_provenance_manifest.json.zlib.b64
- evidence/d08_delta_provenance_summary.json

SHA-256:
- Reference module: cbd035c5013a1312084921310bfc34c31c3855ee398d49adc7df27f1c66c61f7
- Tests: 542b542aa77b6416ecf7bcd6300c835e19c3c37dbcbd80bc8df84d0792b96624
- Runner: 3c5a8154f2a3f35eb24b16f3c55f073e5c8b67a33bae05603c97e10455965037
- Encoded manifest file (no trailing newline): e73f915822c6eb9eb3fc74d5f6e63808097450e1ee5d9e05a3627ca1b1cb7835
- Uncompressed canonical manifest: 0e43f61638ab75b046472d4fd970572c8f701a5e7b542a153adc40838da92d93
- Compressed manifest payload: f2d41559e8127d96423dd90c02308967b0dd738ba8f6138a87c55d77802859a8
- Summary JSON: 04c94b8f45b04c4218f5b863912be2f932d1eb93a7eb10d0fbe935f1eb9613f7

The manifest is canonical JSON (20672 bytes), compressed with zlib (10591 bytes), then base64-encoded (14124 bytes; committed file stores the 14124-byte base64 payload without a trailing newline). The base64 payload SHA-256 is e73f915822c6eb9eb3fc74d5f6e63808097450e1ee5d9e05a3627ca1b1cb7835. Decode the committed text file with base64 decoding followed by zlib decompression to recover the canonical JSON fixture manifest.

## Native blocker and explicit limitations

The required executable /workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender is absent; /workspace is not mounted. Blender 5.3.0 build 02f0899d78e3 was not launched, and no alternate Blender was used.

Still **NOT RUN**:
- unchanged 40-case 0.1.0 geometry baseline;
- native FLOAT partition and actual Boolean POINT/EDGE birth correspondence;
- paired cleanup/seam certification on real Boolean output;
- native 1/4/8/16-island accumulator and performance benchmarks;
- actual Blender GUI layout.

The reference model contains no coordinates, UVs, normals, materials, sharp/seam attributes, arbitrary user attributes, Geometry Nodes evaluation, or evaluated modifier. It does not establish product parity, V01–V16 certification, or a 16–32 ms runtime.

## Preservation and workflow preflight

Immediately before writing, main and v0.1.0 both compared identical to 367aacffa24b4267b82b87262c35d538a687687f. The released z_bend.py blob remains 1b972f313b8d2697274e28d194aad6d59c8f344c; the release document records 545888 bytes and SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5.

Workflow blobs were fetched from both main and the target branch and matched:
- .github/workflows/blender-5_3-native.yml: 4f13b96ed6227e347e80a6e243297bb8201df65c; push ignores impl/**, PR bases are main and qa/blender-5.3-modular-meshes.
- .github/workflows/nightly-local-runtime.yml: 35617e3d9c406dc9aa77cf5155efbf0183bcef6e; push is limited to qa/nightly-stabilization-5.3.
- .github/workflows/test20-symmetry.yml: 51f4969774fb5e0775411e9f5f6245fe1e0c1256; PR base is only impl/test17-fast-cleanup.

No open PR targets this research branch. New commits use [skip ci]. No Actions, CI, paid compute, release, PR, merge, or promotion was invoked.

No product source, 46 public Modifier Link input IDs, R40–R43, main, tag, release asset, pre.5, TEST17, historical TEST20/22/23/24, or Z UV Pack was changed.

## Next concrete step

When the pinned Blender 5.3.0 build and a local repository workspace are available:
1. Run the unchanged 40-case 0.1.0 geometry baseline first.
2. Extract and source-audit the archived delta updater against this independent contract, especially same-key EDGE ID rebinding, changed-key ID reuse, exact changed-domain completeness, and independent after-witness provenance.
3. Instrument the actual Boolean/collapse output to capture exact POINT/EDGE/FACE changes, then perform native A/B and complete attribute/topology checks.
4. Keep the seam/manifold policy open for the owner; do not infer a stricter candidate rule.

No merge, release, or promotion without new explicit owner authorization.

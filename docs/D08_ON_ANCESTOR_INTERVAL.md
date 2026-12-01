# D08: FLOAT error enclosure for `on_ancestor`

**Status:** host-only research; no Geometry Nodes candidate and no product edits.

## Baseline chain

Verified in frozen `z_bend.py`, lines 3211–3218; `EPS_MERGE = 1e-6` at line 34:

`span = old_b-old_a` → `span2=dot(span,span)` → `rel=point-old_a` → `projected=dot(rel,span)` → `t=projected/span2` → `clamp(t,0,1)` → `q=old_a+span*t` → `DISTANCE(point,q) <= EPS_MERGE`.

`build_cut_birth` chooses one predecessor EDGE by midpoint Sample Nearest and reuses that index for both endpoints and midpoint. A false `mid_in` can therefore affect the fresh-edge branch.

## Models

**1. Exact-rational interval enclosure.** Inputs are exact dyadic Fractions from binary32. Every scalar arithmetic node is widened by `u*abs(x)+2^-126`, `u=2^-24`. DOT_PRODUCT uses `gamma_5*sum(abs(products))+5*eta`, `gamma_5=5u/(1-5u)`, `eta=2^-149`. DIVIDE with a denominator interval containing zero, possible overflow, and invalid cases fail closed. Clamp is monotone; SQRT uses outward 192-bit dyadic bounds. Return `IN` only if `distance.hi <= EPS`, `OUT` only if `distance.lo > EPS`, otherwise `AMBIGUOUS`.

**2. A-posteriori scalar bound.** Propagates SUBTRACT and DOT errors into the projection quotient. With `Dhat > E_D`:

`E_t = E_div + (E_N*Dhat + abs(Nhat)*E_D)/(Dhat*(Dhat-E_D))`.

Clamp is 1-Lipschitz. SCALE/ADD propagate `E_q`; residual and distance propagation gives `E_d2`, then `E_r = sqrt(E_d2)+E_sqrt`. Only `rhat+E_r <= EPS` certifies IN and `rhat-E_r > EPS` certifies OUT. The host proof uses exact Fractions; GN outward arithmetic and node cost are not implemented or measured.

## Adversarial result

A binary32 fixture has exact rational point-to-segment distance **2.7280860619e-7 BU** (`IN`), but three plausible host DOT/SUM orders produce distances `1.1444091797e-5`, `1.0789593034e-5`, and `8.5299225248e-6` (`OUT`). Both conservative guards return `AMBIGUOUS` for all three. This is a host mathematical counterexample, **not** a Blender 5.3 observation.

A cheap residual-only heuristic `margin=u*max_coordinate+eta` falsely certifies OUT on the same fixture: margin `6.0022698563e-6` leaves the measured host trace above EPS despite the exact distance being below EPS. A one-ULP coordinate-scale margin is therefore insufficient; the projection/division chain matters.

## Results

CPython 3.13.5, Linux x86_64, standard library only:

- **11/11** unit tests; **3/3** py_compile.
- **3000** deterministic fixtures, seed `2026120104`, five categories ×600: mixed scale, near segment, EPS neighbours, large origin, short/degenerate.
- **2435** finite/nondegenerate fixtures: interval enclosed exact Fraction distance and all three host FLOAT trace distances, **0 enclosure failures**.
- Interval: 64 IN / 720 OUT / 2216 AMBIGUOUS (565 invalid/ill-conditioned); 784/2435 valid fixtures certified.
- Scalar: 128 IN / 2100 OUT / 6772 AMBIGUOUS over 9000 trace evaluations; zero wrong certificates.
- **38 unique** exact-IN fixtures had at least one host trace report OUT (34/30/28 evaluations across the three orders, 92 total); both guards left every such evaluation AMBIGUOUS.
- Runner: **5.8265 s host-only**, not a Blender or modifier benchmark.

## Blocker and next step

The exact `/workspace/scratch/121b05e79115/runtime/blender-5.3.0-linux-x64/blender` is unavailable because `/workspace` is not mounted. No substitute Blender was used. Native 40-case rerun, actual `on_ancestor` trace, Sample Nearest ties, paired cleanup/seam certification, 1/4/8/16 islands, GUI and performance remain NOT RUN.

When the exact build is available: run unchanged 40-case 0.1.0 baseline first; then capture actual `span/span2/rel/projected/t/clamped/q/residual/distance`, predecessor EDGE and EDGE_BIRTH on identical Boolean outputs. Verify actual values lie inside the host intervals. Any escape invalidates or widens the model. No D08 edit before native A/B topology, UV, normals, materials, attributes and seam equivalence.

## Artifacts

- `research/d08_on_ancestor_interval_bundle.tar.xz.b64` — tested source, 11 tests and runner; decode with `base64 -d research/d08_on_ancestor_interval_bundle.tar.xz.b64 | tar -xJf -`.
- `research/d08_on_ancestor_interval_manifest.json` — exact fixture/baseline manifest.
- `evidence/d08_on_ancestor_interval.json` — complete counts and false-out examples.
- `evidence/D08_ON_ANCESTOR_INTERVAL_SHA256SUMS.txt` — hashes for the source, tests, runner, bundle, manifest, evidence and report.

## Baseline protection

- `main`/`v0.1.0`: `367aacffa24b4267b82b87262c35d538a687687f`; `z_bend.py` blob `1b972f313b8d2697274e28d194aad6d59c8f344c`, SHA-256 `6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5`, 545888 bytes. Main and tag source blobs match.
- Research branch `impl/research-0.1.0-d08-f32-birth`; expected pre-write head `215bf3f73dfcbf43a9eceb365a79a4d215366aa8`, 45 ahead / 0 behind; no PR targets this branch.
- Three checked workflow blobs are identical on main/research. No Actions, runners, PR, merge, release or promotion. R40–R43/R42 semantics, 46 public inputs, warnings, release asset, pre.5, TEST17 and historical TEST20/22/23/24 untouched.

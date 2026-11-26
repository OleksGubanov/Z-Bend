# Research-only independent mathematical oracles
Not Z-Bend product code, generator, GN implementation, addon, dependency or public build. Mapping research has no bpy; the isolated legacy Bevel experiment below uses bpy/bmesh only to run the older native operation, not to build GN. These scripts reproduce a subset of [Audit 12](../MATH_AUDIT_12.md), for specification validation before implementation. They use a research proportional floor, not a product constant.
Run Python 3.12:
```sh
python docs/research/mapping_envelope_oracle.py
python docs/research/mapping_domain_oracle.py
```
Second script needs SymPy 1.14.0 for exact algebraic factorization/isolation, optional CLI count (default 800); precision summary from first 240 cases only. No dependency is required by future Z-Bend script. Counts are numerical case coverage, not Blender execution or passed V01–V16.

## Audit 13 — independent guide studies
```sh
blender -b -t 2 --python docs/research/legacy_bevel_oracle.py
python docs/research/guide_chord_oracle.py
python docs/research/guide_section_oracle.py
```
First script reproduces the legacy Blender 4.3.2 BMesh baseline; no graph or user mesh. Last two require NumPy, not a Z-Bend dependency. See [Audit 13](../MATH_AUDIT_13.md). No target Blender 5.3 test or product implementation.

## Audit 14 — endpoint research
```sh
python docs/research/angle_endpoint_oracle.py
```
NumPy 2.3.5, mpmath 1.3.0 used; no product dependency or Blender execution. Reference 65 decimal digits and represented binary32 scalar arithmetic; uniform-u path examples are not the final equal-chord discretization. [Audit14](../MATH_AUDIT_14.md).

## Audit 15 — numeric root enclosure research
```sh
python docs/research/mapping_root_oracle.py 800
```
Python 3.12.14, NumPy 2.3.5 and SymPy 1.14.0. Imports Audit12 mapping_domain_oracle (same seeds). Exact coefficient/reference construction, outward binary32 intervals with double intermediate; optional input count, default 800. Separate 42-case stress; not Blender/native GN. [Audit15](../MATH_AUDIT_15.md).

## Audit 16 — joint continuous Mapping/Snap research
```sh
python docs/research/mapping_joint_oracle.py 360
```
Python 3.12.14, SymPy 1.14.0. Imports Audit12 oracles; exact algebraic root evaluation, global rank and R28/independent knot checks. Default 360; count 0 runs targeted fixtures only. Executed 360-case stream and targeted fixture suite separately. Research floor and zero-ratio handling not adopted; no product dependency, no bpy. [Audit16](../MATH_AUDIT_16.md).

## Audit17 — paired polygon triangulation research
```sh
node docs/research/triangulation_pair_oracle.mjs
```
Standalone JS, no external dependency. Seeded synthetic tolerant face pairing, planar/projectable common DP vs exhaustive, abstract current quad corner method parity. No native Blender run, research eps/padding/metric not product decisions. [Audit17](../MATH_AUDIT_17.md).

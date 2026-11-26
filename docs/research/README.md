# Research-only independent mathematical oracles
Not Z-Bend product code, generator, GN implementation, addon, dependency or public build. No bpy. These scripts reproduce a subset of [Audit 12](../MATH_AUDIT_12.md), for specification validation before implementation. They use a research proportional floor, not a product constant.
Run Python 3.12:
```sh
python docs/research/mapping_envelope_oracle.py
python docs/research/mapping_domain_oracle.py
```
Second script needs SymPy 1.14.0 for exact algebraic factorization/isolation, optional CLI count (default 800); precision summary from first 240 cases only. No dependency is required by future Z-Bend script. Counts are numerical case coverage, not Blender execution or passed V01–V16.

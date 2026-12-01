# D08 — exact dyadic segment oracle and certified interval filter

Status: isolated host-only research. No product source or Geometry Nodes graph changes.

## Frozen reference

- Baseline commit: 367aacffa24b4267b82b87262c35d538a687687f
- Tag: v0.1.0
- z_bend.py blob: 1b972f313b8d2697274e28d194aad6d59c8f344c
- Released source SHA-256: 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5
- Released source size: 545888 bytes

## Exact fixed-segment predicate

Each coordinate and EPS=1e-6 is first quantized to IEEE-754 binary32. Every finite binary32 value is an exact dyadic rational n * 2^e. The oracle shifts all ten scalars to one common power-of-two denominator and performs integer arithmetic only.

For u=p-a, v=b-a, vv=v·v, and dot=u·v:

- vv=0 or dot<=0: compare |u|²<=EPS².
- dot>=vv: compare |p-b|²<=EPS².
- Interior projection: compare |u×v|²<=EPS²*vv.

Squared comparisons avoid floating projection, division and square root. This is exact for a fixed segment and binary32 inputs; it does not choose the predecessor edge.

## Certified interval filter

A binary64 interval pass starts from exact singleton representations of the binary32 inputs. Directed bounds use TwoSum residuals for add/subtract and FMA residuals for multiply/divide. If projection region or EPS comparison cannot be certified, the exact dyadic predicate is used. Ambiguous cases are never guessed.

The interval filter is a certificate layer, not a proposed Geometry Nodes implementation. The dyadic integer oracle is the preferred host test oracle.

## Host results

Runtime: CPython 3.13.5, Linux x86_64. Deterministic runner elapsed: 16.970 s.

- Unit tests: **16/16 PASS**.
- py_compile: **3/3 PASS**.
- Exact dyadic vs independent fractions.Fraction: **80,000 fixtures, 0 mismatches**.
- Directed-rounding enclosure self-check: **600,000 operations, 0 enclosure failures**, over 200,000 seeded operand pairs; zero observed zero-residual/inexact division cases.
- Interval filter: 23,054 inside and 55,239 outside decisions certified; 1,707 threshold-ambiguous cases fell back to exact integer arithmetic. **97.86625% certified**, 2.13375% exact fallback, 0 false certificates including the hybrid result.

| Fixture category | Count | Exact fallback |
|---|---:|---:|
| Generic 3D segments, broad exponents | 25,000 | 0 |
| Interior EPS threshold neighbors | 25,000 | 1,225 |
| Endpoint / degenerate segments | 15,000 | 482 |
| Large-origin, one-ULP spans | 15,000 | 0 |

The earlier broad interval implementation had 21,992 ambiguous cases on this fixture generator. Residual-aware directed bounds reduced that to 1,707. This is a host-only comparison and does not establish Blender arithmetic behavior.

## Host microbenchmark

12,000 fixed fixtures, seven warmed repetitions, same CPython process:

| Predicate/oracle | Median |
|---|---:|
| fractions.Fraction exact | 0.405064 s |
| Dyadic integer exact | 0.109754 s |
| Interval + dyadic fallback | 0.312425 s |

The integer oracle was 3.69× faster than Fraction in this run. The interval hybrid was 1.30× faster than Fraction but 2.85× slower than the integer oracle. The hybrid is therefore retained only as a certificate experiment, not as a performance candidate. These are not Blender, Geometry Nodes, Boolean or full-modifier timings.

## Limits and disposition

- GeometryNodeSampleNearest selection and tie behavior are not modeled; the predecessor segment is supplied explicitly.
- Blender's actual per-node FLOAT evaluation order is not modeled.
- The oracle can validate fixed binary32 segment fixtures, but cannot certify that Blender selected the same predecessor EDGE.
- No candidate is safe to promote into z_bend.py. No product geometry, topology, UV, materials, normals, arbitrary attributes, warnings, 46 public input identifiers, Selective behavior, R42 semantics or historical fixtures were changed.
- No Blender 5.3.0 native or GUI test was run; the required binary is absent from the current environment.

## Next

When Blender 5.3.0 build 02f0899d78e3 becomes available: first run the unchanged 40-case 0.1.0 geometry baseline. Then instrument D08 to capture actual output endpoints, predecessor EDGE indices, and intermediate span/dot/parameter/closest-point values. Feed those captured binary32 values to this oracle. Keep Sample Nearest identity/ties separate from the fixed-edge distance predicate. Only then evaluate full POINT/EDGE birth correspondence and paired cleanup/seam certification.

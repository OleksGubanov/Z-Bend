# G3-25 — native Beauty diagonal witness (experimental D11)

Internal diagnostic, not product quality policy or root routing.

On a separate diagnostic geometry branch, capture original FACE parent address and cyclic CORNER ordinal. Use native Beauty Triangulate only on actual four-corner faces. A quad is certified only if exactly two children exist and each is a triangle with three distinct valid corner ordinals. The two child ordinal bitsets must be 7+13 (original 0–2 diagonal) or 11+14 (1–3). Recover per-original-face choice by querying these child records. Return actual source geometry with diagnostic FACE witness; no final source edit or new vertices. Nonquads remain unclassified. Actual addresses only trace topology, never act as a choice criterion. This reference diagnostic scans all parents; scalability and float32 address representation bounds are not yet a product claim.

Fixtures: four independently shuffled vertex/face index and cyclic-order sets, 136 quad faces total, shared edges with UV seams, concave/convex/nonplanar examples, triangles and n-gons. Verify actual native diagonal edge set independently, original topology unchanged, source positions/parent/UV/material transfer. No adopted symmetry tolerance or metric; no substitute Beauty for unfinished Symmetric/Alternate cases.

## Target evidence — confirmed

CI [46063296501](https://github.com/OleksGubanov/Z-Bend/actions/runs/46063296501), tested commit 6abec5b54ecfb493477504fea59df1f4a8301d36, Blender 5.3.0 build 02f0899d78e3.
Source SHA-256 c22ed2389bc3201a2aefa9b6f4a788d7cd5d3736399261797f2fe3ee54b70579; fixture SHA-256 ab97e80bd06b99171fc9e78eb952f312814c8e3115c51954d4cc07f4b7a3ac63.
Artifact 15229532942; verified ZIP SHA-256 c51bcb3e10e02fd069b000a8e5c0ee6df03c84f24253b01cf4cdd4b3d37e5f6c.

- 38/39 generator categories PASS, 18/18 host PASS. Existing G08_axis_repeat failure unchanged.
- 4/4 native trials PASS; 136/136 actual quad diagonal witnesses agree with independent internal-edge oracle (52 code1, 84 code2); native CORNER ordinal preservation, parent, material, UV, actual vertices; unchanged source topology including untouched triangle and n-gon.
- [Report](diagnostics/results/generator_5_3_0_6abec5b.json), [generator gate](diagnostics/results/generator_gate_6abec5b.json), [probe gate](diagnostics/results/native_gate_6abec5b.json), [witnesses](diagnostics/results/beauty_witness_trials_6abec5b.json).

No root routing or proof of stable equal-quality tie; actual native choice merely witnessed.

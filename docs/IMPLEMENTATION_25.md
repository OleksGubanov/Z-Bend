# G3-25 — native Beauty diagonal witness (experimental D11)

Internal diagnostic, not product quality policy or root routing.

On a separate diagnostic geometry branch, capture original FACE parent address and cyclic CORNER ordinal. Use native Beauty Triangulate only on actual four-corner faces. A quad is certified only if exactly two children exist and each is a triangle with three distinct valid corner ordinals. The two child ordinal bitsets must be 7+13 (original 0–2 diagonal) or 11+14 (1–3). Recover per-original-face choice by querying these child records. Return actual source geometry with diagnostic FACE witness; no final source edit or new vertices. Nonquads remain unclassified. Actual addresses only trace topology, never act as a choice criterion. This reference diagnostic scans all parents; scalability and float32 address representation bounds are not yet a product claim.

Fixtures: four independently shuffled vertex/face index and cyclic-order sets, 136 quad faces total, shared edges with UV seams, concave/convex/nonplanar examples, triangles and n-gons. Verify actual native diagonal edge set independently, original topology unchanged, source positions/parent/UV/material transfer. No adopted symmetry tolerance or metric; no substitute Beauty for unfinished Symmetric/Alternate cases.

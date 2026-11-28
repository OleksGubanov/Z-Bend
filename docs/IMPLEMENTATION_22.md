# G3-22 — reciprocal quad cycle witness (experimental D11)

Internal, not ready for manual QA. No R01–R29 semantic/UI change.

Candidate exhaustively compares current FACE quads against all FACE quad candidates and all four reversal shifts using preserved source CORNER coordinates and actual final CORNER positions. Source reflection uses explicit a+b; final reflection uses an independently supplied plane origin and normal. The distance parameter is explicitly a diagnostic fixture input, not an adopted tolerance. Every matching face+shift is counted; only one hit with a reciprocal one-hit reverse cycle is a witness. No tie by face index; no topology change. Nonquad faces are outside this diagnostic domain, not declared unmatched.

Native fixtures use a source plane X=2 and distinctly different final plane Y=-3, arbitrary cyclic face offsets, broken source or final symmetry, incompatible joint cycle correspondence, duplicates, a self-symmetric face, jitter, same cycle direction instead of reversal, triangle. Independent exhaustive oracle over actual Blender loops and authored negative labels. The two diagnostic distances 0 and 1e-5 are not product constants.

Not yet integrated into a classification or root. Need derive authoritative final reflection from actual GuidePair + Mapping + supports, handle general faces, safe common diagonals, approved tie rules, and R27 Alternate parity. Exhaustive loop is a reference implementation, not a scalable production performance claim.

## Target evidence — confirmed

CI [46060773892](https://github.com/OleksGubanov/Z-Bend/actions/runs/46060773892), tested commit 3ce02b5d7875eee182e9e0f90f8b7ac103bf72e6. Blender 5.3.0 build 02f0899d78e3.
Source SHA-256 1733405df3d3f82459ba8b26238726d04385318f490a024fed2e048fc6107b8b; fixture SHA-256 534fb7b8d0667f34ad93c9f5fd856d428951e4d4adc76938b5d197216b7e7cfc.
Artifact 15227709881, verified ZIP SHA-256 083f2fa0d13a98a59c0b92ebe2ee949b7486a6a93cd23fdefb317cf0aba7f830.

- 35/36 generator categories PASS; 18/18 host tests PASS; the preexisting G08_axis_repeat scale100 regression is unchanged.
- 2/2 actual GN witness trials PASS, 34 FACE outcomes (17 faces per explicit diagnostic distance), actual match count, reciprocal uniqueness and sole candidate/shift agree with independent exhaustive actual-loop oracle. Positive exact pairs, self pair and small jitter at diagnostic tolerance 1e-5; negative controls reject source-only/final-only/wrong-cycle/duplicate/forward-order cases. Existing triangle remains unclassified.
- [Report](diagnostics/results/generator_5_3_0_3ce02b5.json), [generator gate](diagnostics/results/generator_gate_3ce02b5.json), [native gate](diagnostics/results/native_gate_3ce02b5.json), [all face witnesses](diagnostics/results/quad_witness_trials_3ce02b5.json).

No new product matching tolerance and no root integration; D11 planner and full product gate still incomplete.

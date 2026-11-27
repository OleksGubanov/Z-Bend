# G3-22 — reciprocal quad cycle witness (experimental D11)

Internal, not ready for manual QA. No R01–R29 semantic/UI change.

Candidate exhaustively compares current FACE quads against all FACE quad candidates and all four reversal shifts using preserved source CORNER coordinates and actual final CORNER positions. Source reflection uses explicit a+b; final reflection uses an independently supplied plane origin and normal. The distance parameter is explicitly a diagnostic fixture input, not an adopted tolerance. Every matching face+shift is counted; only one hit with a reciprocal one-hit reverse cycle is a witness. No tie by face index; no topology change. Nonquad faces are outside this diagnostic domain, not declared unmatched.

Native fixtures use a source plane X=2 and distinctly different final plane Y=-3, arbitrary cyclic face offsets, broken source or final symmetry, incompatible joint cycle correspondence, duplicates, a self-symmetric face, jitter, same cycle direction instead of reversal, triangle. Independent exhaustive oracle over actual Blender loops and authored negative labels. The two diagnostic distances 0 and 1e-5 are not product constants.

Not yet integrated into a classification or root. Need derive authoritative final reflection from actual GuidePair + Mapping + supports, handle general faces, safe common diagonals, approved tie rules, and R27 Alternate parity. Exhaustive loop is a reference implementation, not a scalable production performance claim.

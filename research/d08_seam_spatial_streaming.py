"""Memory-bounded preflight variant for the D08 seam spatial hash.

This is a host-only research candidate layered over the existing midpoint
spatial index. It changes only the numeric-safety preflight: coordinates are
validated incrementally instead of materializing full points/coordinates/
scaled-coordinate lists. The bucket and exact endpoint witness remain
unchanged. It is not a Blender Geometry Nodes implementation.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import chain
from math import floor, isfinite

from .d08_seam_spatial_index import (
    EPS,
    _OFFSETS,
    _edge_matches,
    seam_adjacency_linear,
)

_SCALED_COORDINATE_LIMIT = 2**50


def _scaled_coordinates_are_safe(left, right, inverse_cell: float) -> bool:
    """Check every endpoint with O(1) temporary memory.

    The same conservative bound as the original index is applied to every
    source coordinate before midpoint cell assignment. Iteration order is
    deterministic; no source sequences or endpoint tuples are copied.
    """
    for edge in chain(left, right):
        for endpoint in edge:
            for component in endpoint:
                scaled = float(component) * inverse_cell
                if not isfinite(scaled) or abs(scaled) > _SCALED_COORDINATE_LIMIT:
                    return False
    return True


def seam_adjacency_spatial_streaming(left, right, *, eps: float = EPS):
    """Build the same ordered exact adjacency as the original spatial index.

    Numeric validation is streamed. Right-edge buckets, 27-cell neighborhood,
    sorted candidate IDs, and exact direct/reversed endpoint predicate are
    otherwise identical to the original candidate. Unsafe inputs retain the
    linear reference behavior.
    """
    if len(left) != len(right):
        return None
    if not left:
        return []
    if not (isfinite(eps) and eps > 0.0):
        return seam_adjacency_linear(left, right, eps=eps)

    inverse_cell = 0.5 / eps
    if not isfinite(inverse_cell):
        return seam_adjacency_linear(left, right, eps=eps)
    if not _scaled_coordinates_are_safe(left, right, inverse_cell):
        return seam_adjacency_linear(left, right, eps=eps)

    def midpoint(edge):
        return tuple(
            float(edge[0][axis]) * 0.5 + float(edge[1][axis]) * 0.5
            for axis in range(3)
        )

    def cell(point):
        return tuple(
            floor(float(component) * inverse_cell)
            for component in point
        )

    buckets = defaultdict(list)
    for right_index, edge in enumerate(right):
        buckets[cell(midpoint(edge))].append(right_index)

    adjacency = []
    for edge in left:
        base = cell(midpoint(edge))
        candidates = set()
        for dx, dy, dz in _OFFSETS:
            candidates.update(
                buckets.get((base[0] + dx, base[1] + dy, base[2] + dz), ())
            )
        adjacency.append(
            [
                right_index
                for right_index in sorted(candidates)
                if _edge_matches(edge, right[right_index], eps)
            ]
        )
    return adjacency

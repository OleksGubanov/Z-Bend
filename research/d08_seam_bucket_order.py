"""D08 host-only candidate ordering for already-partitioned midpoint buckets.

The right-edge buckets are disjoint: every right edge is inserted once, into
exactly one midpoint cell, and each of the 27 neighbor offsets is unique.
Therefore candidate IDs cannot repeat across neighbor buckets. Each bucket is
already ascending by right-edge ID because it is populated by enumerate().
This module compares two order-preserving ways to enumerate those candidates:
flat-list sort and heap merge. Exact endpoint witnesses and numeric fallback
are unchanged. This is not Blender Geometry Nodes or product code.
"""
from __future__ import annotations

from collections import defaultdict
from heapq import merge
from math import floor, isfinite

from .d08_seam_spatial_index import EPS, _OFFSETS, _edge_matches, seam_adjacency_linear
from .d08_seam_spatial_streaming import _scaled_coordinates_are_safe


def _midpoint(edge):
    return tuple(
        float(edge[0][axis]) * 0.5 + float(edge[1][axis]) * 0.5
        for axis in range(3)
    )


def _cell(point, inverse_cell):
    return tuple(floor(float(component) * inverse_cell) for component in point)


def _build_buckets(right, inverse_cell):
    buckets = defaultdict(list)
    for right_index, edge in enumerate(right):
        buckets[_cell(_midpoint(edge), inverse_cell)].append(right_index)
    return buckets


def _neighbor_buckets(base, buckets):
    return tuple(
        buckets.get((base[0] + dx, base[1] + dy, base[2] + dz), ())
        for dx, dy, dz in _OFFSETS
    )


def _ordered_candidates_sort(base, buckets):
    candidates = []
    for bucket in _neighbor_buckets(base, buckets):
        candidates.extend(bucket)
    candidates.sort()
    return candidates


def _ordered_candidates_merge(base, buckets):
    # Every input list is sorted and no right index can occur in two buckets.
    return merge(*_neighbor_buckets(base, buckets))


def _prepare(left, right, eps):
    if len(left) != len(right):
        return None, None
    if not left:
        return [], None
    if not (isfinite(eps) and eps > 0.0):
        return seam_adjacency_linear(left, right, eps=eps), None
    inverse_cell = 0.5 / eps
    if not isfinite(inverse_cell):
        return seam_adjacency_linear(left, right, eps=eps), None
    if not _scaled_coordinates_are_safe(left, right, inverse_cell):
        return seam_adjacency_linear(left, right, eps=eps), None
    return None, (inverse_cell, _build_buckets(right, inverse_cell))


def seam_adjacency_bucket_sort(left, right, *, eps=EPS):
    """Candidate: concatenate disjoint bucket lists, then sort IDs once."""
    ready, prepared = _prepare(left, right, eps)
    if prepared is None:
        return ready
    inverse_cell, buckets = prepared
    adjacency = []
    for edge in left:
        base = _cell(_midpoint(edge), inverse_cell)
        candidates = _ordered_candidates_sort(base, buckets)
        adjacency.append([
            right_index for right_index in candidates
            if _edge_matches(edge, right[right_index], eps)
        ])
    return adjacency


def seam_adjacency_bucket_merge(left, right, *, eps=EPS):
    """Candidate: lazily merge the 27 already-sorted bucket ID streams."""
    ready, prepared = _prepare(left, right, eps)
    if prepared is None:
        return ready
    inverse_cell, buckets = prepared
    adjacency = []
    for edge in left:
        base = _cell(_midpoint(edge), inverse_cell)
        candidates = _ordered_candidates_merge(base, buckets)
        adjacency.append([
            right_index for right_index in candidates
            if _edge_matches(edge, right[right_index], eps)
        ])
    return adjacency

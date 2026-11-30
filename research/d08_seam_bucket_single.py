"""Single-bucket fast path for the D08 host-only seam prefilter.

The midpoint hash inserts each right-edge ID into exactly one cell. The 27
neighbor offsets are unique, and each bucket is populated in ascending ID
order. If a query sees zero or one non-empty bucket, candidate IDs are already
ordered and can be consumed without constructing/sorting a new list. Two or
more non-empty buckets retain the exact concatenate+sort path. Exact endpoint
witness, numeric preflight/fallback and island partitioning are unchanged.
This is not Blender Geometry Nodes or product code.
"""
from __future__ import annotations
from .d08_seam_spatial_index import EPS, _OFFSETS, _edge_matches
from .d08_seam_bucket_order import _midpoint, _cell, _neighbor_buckets, _prepare

def _ordered_candidates_single_fastpath(base, buckets):
    first = None
    merged = None
    for bucket in _neighbor_buckets(base, buckets):
        if not bucket:
            continue
        if first is None:
            first = bucket
        else:
            if merged is None:
                merged = list(first)
            merged.extend(bucket)
    if merged is None:
        return () if first is None else first
    merged.sort()
    return merged

def seam_adjacency_bucket_single_fastpath(left, right, *, eps=EPS):
    ready, prepared = _prepare(left, right, eps)
    if prepared is None:
        return ready
    inverse_cell, buckets = prepared
    adjacency = []
    for edge in left:
        base = _cell(_midpoint(edge), inverse_cell)
        candidates = _ordered_candidates_single_fastpath(base, buckets)
        adjacency.append([j for j in candidates if _edge_matches(edge, right[j], eps)])
    return adjacency


def _ordered_candidates_direct_fastpath(base, buckets):
    first = None
    merged = None
    for dx, dy, dz in _OFFSETS:
        bucket = buckets.get((base[0] + dx, base[1] + dy, base[2] + dz), ())
        if not bucket:
            continue
        if first is None:
            first = bucket
        else:
            if merged is None:
                merged = list(first)
            merged.extend(bucket)
    if merged is None:
        return () if first is None else first
    merged.sort()
    return merged


def seam_adjacency_bucket_direct_fastpath(left, right, *, eps=EPS):
    ready, prepared = _prepare(left, right, eps)
    if prepared is None:
        return ready
    inverse_cell, buckets = prepared
    adjacency = []
    for edge in left:
        base = _cell(_midpoint(edge), inverse_cell)
        candidates = _ordered_candidates_direct_fastpath(base, buckets)
        adjacency.append([j for j in candidates if _edge_matches(edge, right[j], eps)])
    return adjacency

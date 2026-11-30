"""Research-only occupancy guard for the exact D08 midpoint seam prefilter.

The sample only selects between two exact adjacency builders. It never changes
endpoint tolerance, candidate membership, island partitioning, or certificate
semantics. This is not Blender Geometry Nodes or product code.
"""
from __future__ import annotations

from math import isfinite
from collections.abc import Sequence

from .d08_seam_spatial_index import EPS, _OFFSETS, _edge_matches, seam_adjacency_linear
from .d08_seam_bucket_order import _build_buckets, _cell, _midpoint
from .d08_seam_bucket_single import _ordered_candidates_direct_fastpath
from .d08_seam_spatial_streaming import _scaled_coordinates_are_safe


def seam_adjacency_bucket_sample_guard(
    left: Sequence,
    right: Sequence,
    *,
    eps: float = EPS,
    occupancy_threshold: float = 0.75,
    sample_rows: int = 4,
) -> tuple[list[list[int]] | None, str, int]:
    """Return exact adjacency, selected path, and candidate-pair count.

    A small prefix of left edges estimates midpoint-bucket occupancy. If that
    prefix would examine more than ``occupancy_threshold`` of the full
    Cartesian pair count, use the exact linear reference. Otherwise use the
    exact midpoint prefilter and endpoint witness. A missed dense region can
    reduce the speed benefit but cannot alter adjacency.

    ``mode`` is one of: ``length_mismatch``, ``spatial``,
    ``linear_numeric_fallback``, or ``linear_dense_fallback``.
    """
    if not isfinite(occupancy_threshold) or not 0.0 <= occupancy_threshold <= 1.0:
        raise ValueError("occupancy_threshold must be finite and within [0, 1]")
    if isinstance(sample_rows, bool) or not isinstance(sample_rows, int) or sample_rows < 1:
        raise ValueError("sample_rows must be a positive integer")

    if len(left) != len(right):
        return None, "length_mismatch", 0
    if not left:
        return [], "spatial", 0
    if not (isfinite(eps) and eps > 0.0):
        return seam_adjacency_linear(left, right, eps=eps), "linear_numeric_fallback", len(left) * len(right)

    inverse_cell = 0.5 / eps
    if not isfinite(inverse_cell) or not _scaled_coordinates_are_safe(left, right, inverse_cell):
        return seam_adjacency_linear(left, right, eps=eps), "linear_numeric_fallback", len(left) * len(right)

    buckets = _build_buckets(right, inverse_cell)
    sample_count = min(sample_rows, len(left))
    sample_pairs = 0
    for edge in left[:sample_count]:
        base = _cell(_midpoint(edge), inverse_cell)
        for dx, dy, dz in _OFFSETS:
            sample_pairs += len(buckets.get((base[0] + dx, base[1] + dy, base[2] + dz), ()))
    if sample_pairs > occupancy_threshold * sample_count * len(right):
        return seam_adjacency_linear(left, right, eps=eps), "linear_dense_fallback", sample_pairs

    adjacency: list[list[int]] = []
    candidate_pairs = 0
    for edge in left:
        base = _cell(_midpoint(edge), inverse_cell)
        candidates = _ordered_candidates_direct_fastpath(base, buckets)
        candidate_pairs += len(candidates)
        adjacency.append(
            [
                right_index
                for right_index in candidates
                if _edge_matches(edge, right[right_index], eps)
            ]
        )
    return adjacency, "spatial", candidate_pairs

"""Host-only spatial prefilter for the research D08 seam bijection.

This accelerates candidate-pair construction for the stricter unique seam
oracle. It is not the frozen product seam test and does not model Blender GN.
Every spatial candidate is rechecked with the same exact endpoint predicate;
unsafe numeric ranges fall back to the linear reference.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Sequence
from itertools import product
from math import floor, isfinite, sqrt

from .d08_seam_certificate import has_unique_perfect_matching

EPS = 1e-6
_SCALED_COORDINATE_LIMIT = 2**50
_OFFSETS = tuple(product((-1, 0, 1), repeat=3))
Edge = tuple[tuple[float, float, float], tuple[float, float, float]]


def _distance(a, b) -> float:
    return sqrt(sum((float(a[k]) - float(b[k])) ** 2 for k in range(3)))


def _edge_matches(a: Edge, b: Edge, eps: float) -> bool:
    return (
        (_distance(a[0], b[0]) <= eps and _distance(a[1], b[1]) <= eps)
        or (_distance(a[0], b[1]) <= eps and _distance(a[1], b[0]) <= eps)
    )


def seam_adjacency_linear(
    left: Sequence[Edge], right: Sequence[Edge], *, eps: float = EPS
) -> list[list[int]] | None:
    """O(L*R) exact research reference; None means unequal edge counts."""
    if len(left) != len(right):
        return None
    return [
        [j for j, candidate in enumerate(right) if _edge_matches(edge, candidate, eps)]
        for edge in left
    ]


def seam_adjacency_spatial(
    left: Sequence[Edge], right: Sequence[Edge], *, eps: float = EPS
) -> list[list[int]] | None:
    """Build exact seam adjacency from a midpoint spatial hash.

    If two edges match by both endpoints (direct or reversed) within EPS,
    their midpoints are also within EPS. The hash is therefore only a
    necessary-condition prefilter; `_edge_matches` remains the final witness.

    Cells are 2*EPS wide. In the bounded scaled-coordinate range, rounding
    of the two midpoint coordinates stays below the remaining half-cell
    margin, so a one-cell neighborhood cannot omit a true EPS match.
    Non-finite/unsafe numeric inputs use the linear reference to preserve its
    behavior rather than risk a false negative.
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

    points = [point for edge in (*left, *right) for point in edge]
    coordinates = [float(component) for point in points for component in point]
    if any(not isfinite(value) for value in coordinates):
        return seam_adjacency_linear(left, right, eps=eps)
    scaled = [value * inverse_cell for value in coordinates]
    if any(
        not isfinite(value) or abs(value) > _SCALED_COORDINATE_LIMIT
        for value in scaled
    ):
        return seam_adjacency_linear(left, right, eps=eps)

    def midpoint(edge: Edge) -> tuple[float, float, float]:
        # Half-before-add avoids overflow for two large finite endpoints.
        return tuple(
            float(edge[0][axis]) * 0.5 + float(edge[1][axis]) * 0.5
            for axis in range(3)
        )

    def cell(point: tuple[float, float, float]) -> tuple[int, int, int]:
        return tuple(floor(float(component) * inverse_cell) for component in point)

    buckets: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for right_index, edge in enumerate(right):
        buckets[cell(midpoint(edge))].append(right_index)

    def nearby(point: tuple[float, float, float]) -> set[int]:
        base = cell(point)
        found: set[int] = set()
        for dx, dy, dz in _OFFSETS:
            found.update(
                buckets.get((base[0] + dx, base[1] + dy, base[2] + dz), ())
            )
        return found

    adjacency: list[list[int]] = []
    for edge in left:
        candidates = nearby(midpoint(edge))
        adjacency.append(
            [
                right_index
                for right_index in sorted(candidates)
                if _edge_matches(edge, right[right_index], eps)
            ]
        )
    return adjacency


def unique_seam_bijection_spatial(
    left: Sequence[Edge], right: Sequence[Edge], *, eps: float = EPS
) -> bool:
    adjacency = seam_adjacency_spatial(left, right, eps=eps)
    return adjacency is not None and has_unique_perfect_matching(adjacency)


def unique_island_seams_spatial(
    left_islands: Sequence[Sequence[Edge]],
    right_islands: Sequence[Sequence[Edge]],
    *,
    eps: float = EPS,
) -> bool:
    """Certify each original island separately; never pool edges across islands."""
    if len(left_islands) != len(right_islands):
        return False
    return all(
        unique_seam_bijection_spatial(left, right, eps=eps)
        for left, right in zip(left_islands, right_islands)
    )

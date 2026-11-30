"""Research-only unique bipartite seam certificate for Z-Bend D08.

This module does not change or emulate Blender Geometry Nodes. It tests a
faster graph-theoretic uniqueness check for the host seam oracle.
"""
from __future__ import annotations

from collections.abc import Sequence
from math import sqrt


def has_unique_perfect_matching(adjacency: Sequence[Sequence[int]]) -> bool:
    """Return whether a square bipartite graph has exactly one perfect match.

    First find one perfect matching with deterministic Kuhn augmentation.
    Contract every matched right vertex back to its matched left vertex.
    Each unmatched edge u->v then induces a directed edge u->matched_left(v).
    An alternative perfect matching exists iff this directed graph has a
    directed cycle (an alternating cycle). Kahn's algorithm checks acyclicity.

    Complexity: O(VE) for the initial matching, then O(V+E) for uniqueness.
    The older research oracle reran matching once per chosen edge.
    """
    n = len(adjacency)
    rows = [tuple(dict.fromkeys(row)) for row in adjacency]
    if any(not row for row in rows):
        return n == 0
    if any(right < 0 or right >= n for row in rows for right in row):
        raise ValueError("right vertex index is outside the square graph")

    right_to_left: dict[int, int] = {}

    def augment(left: int, seen: set[int]) -> bool:
        for right in rows[left]:
            if right in seen:
                continue
            seen.add(right)
            previous = right_to_left.get(right)
            if previous is None or augment(previous, seen):
                right_to_left[right] = left
                return True
        return False

    for left in range(n):
        if not augment(left, set()):
            return False

    left_to_right = {
        left: right for right, left in right_to_left.items()
    }
    if len(left_to_right) != n:
        return False

    graph = [[] for _ in range(n)]
    indegree = [0] * n
    for left, row in enumerate(rows):
        matched_right = left_to_right[left]
        for right in row:
            if right == matched_right:
                continue
            other_left = right_to_left[right]
            graph[left].append(other_left)
            indegree[other_left] += 1

    ready = [left for left, degree in enumerate(indegree) if degree == 0]
    visited = 0
    while ready:
        left = ready.pop()
        visited += 1
        for other_left in graph[left]:
            indegree[other_left] -= 1
            if indegree[other_left] == 0:
                ready.append(other_left)
    return visited == n


def _edge_matches(
    a: tuple[tuple[float, float, float], tuple[float, float, float]],
    b: tuple[tuple[float, float, float], tuple[float, float, float]],
    eps: float,
) -> bool:
    def close(p, q):
        return sqrt(sum((p[k] - q[k]) ** 2 for k in range(3))) <= eps

    return (
        (close(a[0], b[0]) and close(a[1], b[1]))
        or (close(a[0], b[1]) and close(a[1], b[0]))
    )


def unique_seam_bijection_linear(left, right, *, eps: float = 1e-6) -> bool:
    """Geometric seam adapter with unique one-to-one endpoint correspondence."""
    if len(left) != len(right):
        return False
    if not left:
        return True
    adjacency = [
        [j for j, candidate in enumerate(right) if _edge_matches(edge, candidate, eps)]
        for edge in left
    ]
    return has_unique_perfect_matching(adjacency)

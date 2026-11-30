"""Research-only O(V+E) unique matching certificate for Z-Bend D08.

This is a host graph oracle only. It does not implement or emulate Blender GN.
"""
from __future__ import annotations

from collections.abc import Sequence

from research.d08_seam_certificate import _edge_matches


def has_unique_perfect_matching_peel(
    adjacency: Sequence[Sequence[int]],
) -> bool:
    """Return True iff the square bipartite graph has exactly one perfect match.

    A unique perfect matching always has a degree-one vertex on at least one
    side. Its incident edge is forced; remove that left/right pair and repeat.
    If a nonempty residual graph has no degree-one vertex, it cannot have a
    unique perfect matching: relative to any perfect matching, every left
    vertex has an unmatched outgoing edge, so the contracted alternating
    digraph contains a directed cycle and therefore another perfect match.

    Duplicate adjacency IDs are ignored. Invalid right IDs raise ValueError.
    Complexity is O(V+E) time and O(V+E) memory after adjacency construction.
    """
    n = len(adjacency)
    if n == 0:
        return True

    rows: list[tuple[int, ...]] = []
    reverse: list[list[int]] = [[] for _ in range(n)]
    for left, source_row in enumerate(adjacency):
        row = tuple(dict.fromkeys(source_row))
        for right in row:
            if right < 0 or right >= n:
                raise ValueError("right vertex index is outside the square graph")
            reverse[right].append(left)
        rows.append(row)

    left_degree = [len(row) for row in rows]
    right_degree = [len(column) for column in reverse]
    if any(degree == 0 for degree in left_degree):
        return False
    if any(degree == 0 for degree in right_degree):
        return False

    alive_left = [True] * n
    alive_right = [True] * n
    queue = (
        [(0, left) for left, degree in enumerate(left_degree) if degree == 1]
        + [(1, right) for right, degree in enumerate(right_degree) if degree == 1]
    )
    head = 0
    forced_pairs = 0

    while head < len(queue):
        side, index = queue[head]
        head += 1

        if side == 0:
            if not alive_left[index] or left_degree[index] != 1:
                continue
            left = index
            right = next(
                (candidate for candidate in rows[left] if alive_right[candidate]),
                None,
            )
        else:
            if not alive_right[index] or right_degree[index] != 1:
                continue
            right = index
            left = next(
                (candidate for candidate in reverse[right] if alive_left[candidate]),
                None,
            )

        if left is None or right is None:
            return False

        alive_left[left] = False
        alive_right[right] = False
        forced_pairs += 1

        for other_right in rows[left]:
            if alive_right[other_right]:
                right_degree[other_right] -= 1
                if right_degree[other_right] == 0:
                    return False
                if right_degree[other_right] == 1:
                    queue.append((1, other_right))

        for other_left in reverse[right]:
            if alive_left[other_left]:
                left_degree[other_left] -= 1
                if left_degree[other_left] == 0:
                    return False
                if left_degree[other_left] == 1:
                    queue.append((0, other_left))

    return forced_pairs == n


def unique_seam_bijection_peel(left, right, *, eps: float = 1e-6) -> bool:
    """Apply the existing exact endpoint predicate, then the peel certificate."""
    if len(left) != len(right):
        return False
    if not left:
        return True
    adjacency = [
        [
            index
            for index, candidate in enumerate(right)
            if _edge_matches(edge, candidate, eps)
        ]
        for edge in left
    ]
    return has_unique_perfect_matching_peel(adjacency)

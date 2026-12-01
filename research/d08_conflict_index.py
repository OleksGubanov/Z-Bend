"""Exact host-only conflict-graph index for D08 batch-collapse research.

The spatial grid is a conservative broad phase only.  A shared persistent
POINT ID must land in the same cell; exact POINT/EDGE/FACE token bitsets then
remove false positives.  If coordinate bucketing is unsafe, the broad phase
falls back to all candidates.  This module does not emulate Blender/GN.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import floor, isfinite, sqrt
from typing import Iterable

from research.d08_batch_collapse import Candidate, CandidateError, Mesh, certify_candidate, candidates_conflict


@dataclass(frozen=True)
class ConflictGraphStats:
    candidate_count: int
    bucket_count: int
    max_bucket_occupancy: int
    broadphase_pair_checks: int
    exact_conflict_edges: int
    fallback_reason: str | None
    cell_size: float
    index_mode: str


def _candidate_list(mesh: Mesh, point_ids: Iterable[str]) -> list[Candidate]:
    return [certify_candidate(mesh, pid) for pid in sorted(set(point_ids))]


def pairwise_conflict_masks(candidates: list[Candidate]) -> list[int]:
    """Reference O(n^2) graph, encoded as symmetric integer bitsets."""
    masks = [0] * len(candidates)
    for i, a in enumerate(candidates):
        for j in range(i + 1, len(candidates)):
            if candidates_conflict(a, candidates[j]):
                masks[i] |= 1 << j
                masks[j] |= 1 << i
    return masks


def _default_cell_size(mesh: Mesh, candidates: list[Candidate]) -> float:
    point_ids = set().union(*(c.closed_points for c in candidates)) if candidates else set()
    try:
        coords = [mesh.points[p] for p in point_ids]
        if not coords or any(len(p) != 2 for p in coords):
            return 1.0
        xs = [float(p[0]) for p in coords]
        ys = [float(p[1]) for p in coords]
        if not all(isfinite(v) for v in xs + ys):
            return 1.0
        span = max(max(xs) - min(xs), max(ys) - min(ys))
        # Keep cells reasonably local while avoiding a zero/underflow-sized grid.
        scale = span / max(1.0, sqrt(float(len(point_ids))))
        if not isfinite(scale) or scale <= 0.0:
            return 1.0
        return scale
    except (TypeError, ValueError, OverflowError, KeyError):
        return 1.0


def _cell(point: tuple[float, float], cell_size: float) -> tuple[int, int]:
    x, y = point
    return floor(x / cell_size), floor(y / cell_size)


def build_conflict_graph(
    mesh: Mesh,
    candidates: list[Candidate],
    *,
    cell_size: float | None = None,
    use_spatial: bool = True,
) -> tuple[list[int], ConflictGraphStats]:
    """Build exact adjacency bitsets using a conservative spatial broad phase.

    Completeness argument: a conflict requires an intersection in POINT,
    EDGE, or FACE domains.  Shared EDGE endpoints and shared FACE loops imply
    at least one shared persistent POINT.  The same point ID has one stored
    coordinate, hence both candidates visit the same grid cell.  Exact token
    membership across all three domains decides the final conflict.

    Non-finite coordinates or unsafe cell arithmetic disable only the spatial
    broad phase; exact token bitsets still produce the reference graph.
    """
    n = len(candidates)
    if n == 0:
        size = 1.0 if cell_size is None else float(cell_size)
        if not isfinite(size) or size <= 0.0:
            raise ValueError("cell_size must be finite and > 0")
        return [], ConflictGraphStats(0, 0, 0, 0, 0, None, size, "empty")

    size = _default_cell_size(mesh, candidates) if cell_size is None else float(cell_size)
    if not isfinite(size) or size <= 0.0:
        raise ValueError("cell_size must be finite and > 0")

    full_mask = (1 << n) - 1
    cell_members: dict[tuple[int, int], int] = {}
    candidate_cells: list[set[tuple[int, int]]] = []
    fallback_reason: str | None = None
    if use_spatial:
        try:
            for i, candidate in enumerate(candidates):
                cells: set[tuple[int, int]] = set()
                for pid in candidate.closed_points:
                    xy = mesh.points[pid]
                    if len(xy) != 2 or not all(isfinite(float(v)) for v in xy):
                        raise ArithmeticError("non-finite or non-2D point coordinate")
                    cells.add(_cell(xy, size))
                candidate_cells.append(cells)
                bit = 1 << i
                for key in cells:
                    cell_members[key] = cell_members.get(key, 0) | bit
        except (ArithmeticError, OverflowError, ValueError, TypeError, KeyError) as exc:
            fallback_reason = f"unsafe spatial coordinate: {type(exc).__name__}: {exc}"
            candidate_cells = []
            cell_members = {}

    # Exact token membership bitsets. Domain prefixes prevent accidental
    # POINT/EDGE/FACE key aliasing even when user identifiers are strings.
    membership: dict[tuple[str, object], int] = {}
    for i, candidate in enumerate(candidates):
        bit = 1 << i
        for token in candidate.closed_points:
            key = ("P", token)
            membership[key] = membership.get(key, 0) | bit
        for token in candidate.closed_edges:
            key = ("E", token)
            membership[key] = membership.get(key, 0) | bit
        for token in candidate.closed_faces:
            key = ("F", token)
            membership[key] = membership.get(key, 0) | bit

    if not use_spatial:
        spatial_masks = [full_mask] * n
    elif fallback_reason is None:
        spatial_masks = []
        for cells in candidate_cells:
            mask = 0
            for key in cells:
                mask |= cell_members[key]
            spatial_masks.append(mask)
    else:
        spatial_masks = [full_mask] * n

    adjacency = [0] * n
    for i, candidate in enumerate(candidates):
        exact = 0
        for token in candidate.closed_points:
            exact |= membership[("P", token)]
        for token in candidate.closed_edges:
            exact |= membership[("E", token)]
        for token in candidate.closed_faces:
            exact |= membership[("F", token)]
        adjacency[i] = (exact & spatial_masks[i]) & ~(1 << i)

    # A conservative spatial broad phase must never make the exact graph
    # asymmetric. Treat any such event as an implementation error.
    for i, mask in enumerate(adjacency):
        bits = mask
        while bits:
            low = bits & -bits
            j = low.bit_length() - 1
            if not (adjacency[j] & (1 << i)):
                raise CandidateError(f"asymmetric conflict graph at {i},{j}")
            bits ^= low

    bucket_count = len(cell_members) if use_spatial and fallback_reason is None else 0
    max_occupancy = max((mask.bit_count() for mask in cell_members.values()), default=0)
    pair_checks = sum(mask.bit_count() - 1 for mask in spatial_masks) // 2
    edge_count = sum(mask.bit_count() for mask in adjacency) // 2
    mode = "spatial+bitset" if use_spatial else "bitset-only"
    return adjacency, ConflictGraphStats(n, bucket_count, max_occupancy, pair_checks, edge_count, fallback_reason, size, mode)


def color_candidate_batches_indexed(
    mesh: Mesh,
    point_ids: Iterable[str],
    *,
    cell_size: float | None = None,
    use_spatial: bool = True,
) -> tuple[list[list[str]], dict[str, str], ConflictGraphStats]:
    """Deterministic first-fit coloring using exact indexed adjacency masks."""
    candidates = _candidate_list(mesh, point_ids)
    adjacency, stats = build_conflict_graph(mesh, candidates, cell_size=cell_size, use_spatial=use_spatial)
    colors: list[list[int]] = []
    color_masks: list[int] = []
    for i, candidate in enumerate(candidates):
        for color_index, occupied in enumerate(color_masks):
            if not (adjacency[i] & occupied):
                colors[color_index].append(i)
                color_masks[color_index] = occupied | (1 << i)
                break
        else:
            colors.append([i])
            color_masks.append(1 << i)
    batches = [[candidates[i].point_id for i in color] for color in colors]
    assignment = {pid: f"batch-{i}" for i, batch in enumerate(batches) for pid in batch}
    return batches, assignment, stats


def color_candidate_batches_pairwise(
    mesh: Mesh,
    point_ids: Iterable[str],
) -> tuple[list[list[str]], dict[str, str]]:
    """Independent deterministic reference coloring for A/B comparisons."""
    candidates = _candidate_list(mesh, point_ids)
    colors: list[list[int]] = []
    for i, candidate in enumerate(candidates):
        for color in colors:
            if all(not candidates_conflict(candidate, candidates[j]) for j in color):
                color.append(i)
                break
        else:
            colors.append([i])
    batches = [[candidates[i].point_id for i in color] for color in colors]
    assignment = {pid: f"batch-{i}" for i, batch in enumerate(batches) for pid in batch}
    return batches, assignment

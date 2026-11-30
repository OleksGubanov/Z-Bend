"""Pure-Python research oracles for frozen Z-Bend 0.1.0 D08.

These models are deliberately host-only. They do not emulate Blender Geometry
Nodes, Mesh Boolean FLOAT, attribute propagation, or depsgraph evaluation.
They are conservative guards for candidate correspondence/batching research.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import Iterable, Sequence

EPS = 1e-6
Vec3 = tuple[float, float, float]


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _add_scaled(a: Vec3, b: Vec3, scale: float) -> Vec3:
    return (a[0] + b[0] * scale, a[1] + b[1] * scale, a[2] + b[2] * scale)


def distance(a: Vec3, b: Vec3) -> float:
    d = _sub(a, b)
    return sqrt(_dot(d, d))


def _segment_projection(p: Vec3, a: Vec3, b: Vec3) -> tuple[float, float] | None:
    ab = _sub(b, a)
    denom = _dot(ab, ab)
    if denom <= EPS * EPS:
        return None
    t_raw = _dot(_sub(p, a), ab) / denom
    t = min(1.0, max(0.0, t_raw))
    q = _add_scaled(a, ab, t)
    return distance(p, q), t


def point_birth(
    output_position: Vec3,
    prior_positions: Sequence[Vec3],
    prior_births: Sequence[int],
    prior_stations: Sequence[float],
    current_station: float,
    current_step: int,
    *,
    eps: float = EPS,
    nearest_index: int | None = None,
) -> tuple[int, float]:
    """Model the X-cut point lineage decision from build_cut_birth.

    An ambiguous nearest-point tie is conservatively unknown (-1) in this
    host oracle. Blender's actual Sample Nearest tie behavior still requires
    the pinned native runtime and is not claimed here.
    """
    if not (len(prior_positions) == len(prior_births) == len(prior_stations)):
        raise ValueError("prior point arrays must have equal lengths")
    if not prior_positions:
        return -1, 0.0
    if nearest_index is None:
        ds = [distance(output_position, p) for p in prior_positions]
        best = min(ds)
        winners = [i for i, d in enumerate(ds) if abs(d - best) <= 1e-15]
        if len(winners) != 1:
            return -1, 0.0
        nearest_index = winners[0]
    if nearest_index < 0 or nearest_index >= len(prior_positions):
        raise IndexError(nearest_index)
    if distance(output_position, prior_positions[nearest_index]) <= eps:
        return prior_births[nearest_index], prior_stations[nearest_index]
    if abs(output_position[0] - current_station) <= eps:
        return current_step, current_station
    return -1, 0.0


@dataclass(frozen=True)
class PriorEdge:
    a: Vec3
    b: Vec3
    birth: int


def edge_birth(
    output_a: Vec3,
    output_b: Vec3,
    prior_edges: Sequence[PriorEdge],
    current_station: float,
    current_step: int,
    *,
    eps: float = EPS,
    nearest_index: int | None = None,
) -> int:
    """Model conservative EDGE inheritance/new-cut/unknown classification."""
    if not prior_edges:
        return -1
    midpoint = ((output_a[0] + output_b[0]) * 0.5,
                (output_a[1] + output_b[1]) * 0.5,
                (output_a[2] + output_b[2]) * 0.5)
    projections = [_segment_projection(midpoint, e.a, e.b) for e in prior_edges]
    valid = [(i, p[0]) for i, p in enumerate(projections) if p is not None]
    if not valid:
        return -1
    if nearest_index is None:
        best = min(d for _, d in valid)
        winners = [i for i, d in valid if abs(d - best) <= 1e-15]
        if len(winners) != 1:
            return -1
        nearest_index = winners[0]
    if nearest_index < 0 or nearest_index >= len(prior_edges):
        raise IndexError(nearest_index)
    prior = prior_edges[nearest_index]
    on_a = _segment_projection(output_a, prior.a, prior.b)
    on_b = _segment_projection(output_b, prior.a, prior.b)
    on_mid = _segment_projection(midpoint, prior.a, prior.b)
    if on_a is None or on_b is None or on_mid is None:
        return -1
    inherited = on_a[0] <= eps and on_b[0] <= eps
    if inherited:
        return prior.birth
    midpoint_away = on_mid[0] > eps
    fresh_on_plane = (
        midpoint_away
        and abs(output_a[0] - current_station) <= eps
        and abs(output_b[0] - current_station) <= eps
    )
    return current_step if fresh_on_plane else -1


def cleanup_candidate(point_birth_id: int, incident_edge_birth_ids: Sequence[int]) -> bool:
    """Exact TEST16/17 necessary condition: degree two, same positive birth."""
    return (
        point_birth_id > 0
        and len(incident_edge_birth_ids) == 2
        and incident_edge_birth_ids[0] == point_birth_id
        and incident_edge_birth_ids[1] == point_birth_id
    )


def _edge_matches(a: tuple[Vec3, Vec3], b: tuple[Vec3, Vec3], eps: float) -> bool:
    direct = distance(a[0], b[0]) <= eps and distance(a[1], b[1]) <= eps
    reverse = distance(a[0], b[1]) <= eps and distance(a[1], b[0]) <= eps
    return direct or reverse


def _perfect_edge_matching(adjacency: Sequence[Sequence[int]], blocked: tuple[int, int] | None = None) -> dict[int, int] | None:
    """Return one left->right perfect matching, or None if none exists."""
    right_to_left: dict[int, int] = {}

    def augment(left_index: int, seen: set[int]) -> bool:
        for right_index in adjacency[left_index]:
            if blocked == (left_index, right_index) or right_index in seen:
                continue
            seen.add(right_index)
            previous = right_to_left.get(right_index)
            if previous is None or augment(previous, seen):
                right_to_left[right_index] = left_index
                return True
        return False

    for left_index in range(len(adjacency)):
        if not augment(left_index, set()):
            return None
    return {left_index: right_index for right_index, left_index in right_to_left.items()}


def unique_seam_bijection(
    left: Sequence[tuple[Vec3, Vec3]],
    right: Sequence[tuple[Vec3, Vec3]],
    *,
    eps: float = EPS,
) -> bool:
    """Research-only seam certificate requiring one unique edge bijection.

    The frozen source checks equal counts and nearest-edge endpoint agreement
    in both directions. This stricter oracle detects many-to-one ambiguity;
    it is a candidate diagnostic, not a change to the accepted algorithm.
    """
    if len(left) != len(right):
        return False
    n = len(left)
    if n == 0:
        return True
    adjacency = [
        [j for j, r in enumerate(right) if _edge_matches(l, r, eps)]
        for l in left
    ]
    if any(not row for row in adjacency):
        return False
    matching = _perfect_edge_matching(adjacency)
    if matching is None:
        return False
    # Every distinct perfect matching omits at least one edge from this one.
    # Removing each chosen edge in turn therefore proves uniqueness in O(n*VE).
    for left_index, right_index in matching.items():
        if _perfect_edge_matching(adjacency, (left_index, right_index)) is not None:
            return False
    return True


@dataclass(frozen=True)
class CollapseWitness:
    source_index: int
    point_id: int
    destination_point_id: int
    one_ring_points: frozenset[int]
    one_ring_edges: frozenset[int]
    one_ring_faces: frozenset[int]
    one_ring_corners: frozenset[int]
    retained_edge_targets: frozenset[int]
    closed_one_ring: bool = True


def eligible_disjoint_batch(witnesses: Sequence[CollapseWitness]) -> tuple[CollapseWitness, ...] | None:
    """Return deterministic source-index order iff all proof domains are disjoint."""
    if not witnesses:
        return tuple()
    if len({w.source_index for w in witnesses}) != len(witnesses):
        return None
    if len({w.point_id for w in witnesses}) != len(witnesses):
        return None
    if len({w.destination_point_id for w in witnesses}) != len(witnesses):
        return None
    points: set[int] = set()
    edges: set[int] = set()
    faces: set[int] = set()
    corners: set[int] = set()
    retained_targets: set[int] = set()
    candidate_points = {w.point_id for w in witnesses}
    for w in witnesses:
        if (not w.closed_one_ring or w.point_id in w.one_ring_points
                or candidate_points.intersection(w.one_ring_points)):
            return None
        if (w.destination_point_id == w.point_id
                or w.destination_point_id in candidate_points
                or w.destination_point_id not in w.one_ring_points):
            return None
        if points.intersection(w.one_ring_points):
            return None
        if edges.intersection(w.one_ring_edges):
            return None
        if faces.intersection(w.one_ring_faces):
            return None
        if corners.intersection(w.one_ring_corners):
            return None
        if retained_targets.intersection(w.retained_edge_targets):
            return None
        points.update(w.one_ring_points)
        edges.update(w.one_ring_edges)
        faces.update(w.one_ring_faces)
        corners.update(w.one_ring_corners)
        retained_targets.update(w.retained_edge_targets)
    return tuple(sorted(witnesses, key=lambda w: w.source_index))


@dataclass(frozen=True)
class IslandResult:
    island_index: int
    geometry_token: object
    valid: bool


def accumulate_islands(results: Iterable[IslandResult]) -> tuple[bool, tuple[IslandResult, ...]]:
    """Model the source's sticky all-island validity and no-cross-weld payload."""
    ordered = tuple(sorted(results, key=lambda r: r.island_index))
    if len({r.island_index for r in ordered}) != len(ordered):
        raise ValueError("duplicate original island index")
    valid = all(r.valid for r in ordered)
    return valid, ordered if valid else tuple()

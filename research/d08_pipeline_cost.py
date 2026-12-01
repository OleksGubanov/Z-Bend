"""Host-only end-to-end D08 candidate discovery/certification/partition study.

This is a deterministic provenance/topology reference model. It does not
emulate Blender Boolean, Geometry Nodes, BMesh, attribute transfer, or native
modifier evaluation. The pairwise path mirrors the existing sequential
first-fit conflict test; the indexed path uses exact POINT/EDGE/FACE bitsets.
"""
from __future__ import annotations

from typing import Iterable

from research.d08_batch_collapse import (
    Candidate,
    Mesh,
    certify_candidate,
    candidates_conflict,
    color_candidate_batches,
)
from research.d08_conflict_index import build_conflict_graph


def discover_positive_birth_points(mesh: Mesh) -> list[str]:
    """Discover all generated points from the model's persistent birth ledger."""
    return sorted(pid for pid, birth in mesh.point_birth.items() if birth > 0)


def certify_discovered(mesh: Mesh, point_ids: Iterable[str] | None = None) -> list[Candidate]:
    ids = discover_positive_birth_points(mesh) if point_ids is None else sorted(set(point_ids))
    return [certify_candidate(mesh, pid) for pid in ids]


def first_fit_pairwise(candidates: list[Candidate]) -> list[list[str]]:
    """Reference deterministic first-fit; tests exact closed-ring intersections on demand."""
    colors: list[list[int]] = []
    for i, candidate in enumerate(candidates):
        for color in colors:
            if all(not candidates_conflict(candidate, candidates[j]) for j in color):
                color.append(i)
                break
        else:
            colors.append([i])
    return [[candidates[i].point_id for i in color] for color in colors]


def first_fit_bitsets(candidates: list[Candidate], adjacency: list[int]) -> list[list[str]]:
    """Deterministic first-fit using a precomputed exact symmetric adjacency graph."""
    if len(candidates) != len(adjacency):
        raise ValueError("candidate/adjacency length mismatch")
    colors: list[list[int]] = []
    occupied_masks: list[int] = []
    for i, candidate in enumerate(candidates):
        for color_index, occupied in enumerate(occupied_masks):
            if not (adjacency[i] & occupied):
                colors[color_index].append(i)
                occupied_masks[color_index] = occupied | (1 << i)
                break
        else:
            colors.append([i])
            occupied_masks.append(1 << i)
    return [[candidates[i].point_id for i in color] for color in colors]


def assignment_from_batches(batches: list[list[str]]) -> dict[str, str]:
    return {pid: f"batch-{i}" for i, batch in enumerate(batches) for pid in batch}


def pairwise_pipeline(mesh: Mesh) -> tuple[list[list[str]], dict[str, str]]:
    """Full host pipeline using candidate discovery and legacy pairwise coloring."""
    point_ids = discover_positive_birth_points(mesh)
    batches, assignment = color_candidate_batches(mesh, point_ids)
    return batches, assignment


def indexed_pipeline(mesh: Mesh) -> tuple[list[list[str]], dict[str, str]]:
    """Full host pipeline using discovery, exact certification, bitset graph and coloring."""
    point_ids = discover_positive_birth_points(mesh)
    candidates = certify_discovered(mesh, point_ids)
    adjacency, _stats = build_conflict_graph(mesh, candidates, use_spatial=False)
    batches = first_fit_bitsets(candidates, adjacency)
    return batches, assignment_from_batches(batches)


def graph_pairwise(candidates: list[Candidate]) -> list[int]:
    """Materialized pairwise graph, used only for stage-by-stage timing."""
    masks = [0] * len(candidates)
    for i, a in enumerate(candidates):
        for j in range(i + 1, len(candidates)):
            if candidates_conflict(a, candidates[j]):
                masks[i] |= 1 << j
                masks[j] |= 1 << i
    return masks


def graph_indexed(mesh: Mesh, candidates: list[Candidate]) -> list[int]:
    return build_conflict_graph(mesh, candidates, use_spatial=False)[0]

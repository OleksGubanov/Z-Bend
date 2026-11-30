"""D08 binary32 birth-witness arithmetic audit.

Host-only model of the arithmetic around the frozen Geometry Nodes birth
classifier. It does NOT emulate Blender's Sample Nearest implementation,
depsgraph, or actual node-field evaluation. The predecessor index is supplied
explicitly so the arithmetic after predecessor selection can be isolated.

The research candidate replaces q = a + span*t; distance(p, q) with the
algebraically equivalent local residual (p-a) - span*t. EPS and the selected
predecessor are unchanged. No product source is modified.
"""
from __future__ import annotations

import math
import random
import struct
from collections import Counter
from typing import Iterable

EPS = 1e-6
STEP = 9
OLD_BIRTH = 5


def f32(value: float) -> float:
    """Round a Python scalar to IEEE-754 binary32."""
    try:
        return struct.unpack("<f", struct.pack("<f", float(value)))[0]
    except OverflowError:
        return math.copysign(math.inf, float(value))


def _add(a: float, b: float) -> float:
    return f32(f32(a) + f32(b))


def _sub(a: float, b: float) -> float:
    return f32(f32(a) - f32(b))


def _mul(a: float, b: float) -> float:
    return f32(f32(a) * f32(b))


def _div(a: float, b: float) -> float:
    a, b = f32(a), f32(b)
    if b == 0.0:
        if a == 0.0:
            return math.nan
        return math.copysign(math.inf, a)
    return f32(a / b)


def _sqrt(value: float) -> float:
    value = f32(value)
    if value < 0.0:
        return math.nan
    return f32(math.sqrt(value))


def _v32(value: Iterable[float]) -> tuple[float, float, float]:
    result = tuple(f32(x) for x in value)
    if len(result) != 3:
        raise ValueError("expected a 3D vector")
    return result  # type: ignore[return-value]


def _vadd(a, b):
    return tuple(_add(x, y) for x, y in zip(a, b))


def _vsub(a, b):
    return tuple(_sub(x, y) for x, y in zip(a, b))


def _vscale(a, scalar):
    return tuple(_mul(x, scalar) for x in a)


def _dot(a, b):
    products = tuple(_mul(x, y) for x, y in zip(a, b))
    return _add(_add(products[0], products[1]), products[2])


def _distance(a, b):
    delta = _vsub(a, b)
    return _sqrt(_dot(delta, delta))


def _midpoint(a, b):
    return _vscale(_vadd(a, b), 0.5)


def _projection_terms(point, edge_a, edge_b):
    """Return represented span, relative point and clamped parameter."""
    span = _vsub(edge_b, edge_a)
    span2 = _dot(span, span)
    if not math.isfinite(span2) or span2 == 0.0:
        return None
    relative = _vsub(point, edge_a)
    parameter = _div(_dot(relative, span), span2)
    if not math.isfinite(parameter):
        return None
    parameter = f32(min(1.0, max(0.0, parameter)))
    return span, relative, parameter


def project_reconstructed_f32(point, edge_a, edge_b):
    """Mirror the current graph's q=a+span*t then Distance(point,q) order."""
    terms = _projection_terms(point, edge_a, edge_b)
    if terms is None:
        return None
    span, _relative, parameter = terms
    closest = _vadd(edge_a, _vscale(span, parameter))
    distance = _distance(point, closest)
    return (distance, parameter) if math.isfinite(distance) else None


def project_relative_f32(point, edge_a, edge_b):
    """Research candidate: Distance((point-edge_a)-span*t, zero)."""
    terms = _projection_terms(point, edge_a, edge_b)
    if terms is None:
        return None
    span, relative, parameter = terms
    residual = _vsub(relative, _vscale(span, parameter))
    distance = _sqrt(_dot(residual, residual))
    return (distance, parameter) if math.isfinite(distance) else None


def project_exact64(point, edge_a, edge_b):
    """Independent double-precision segment-distance oracle on f32 inputs."""
    span = tuple(edge_b[i] - edge_a[i] for i in range(3))
    span2 = sum(x * x for x in span)
    if span2 == 0.0:
        return None
    relative = tuple(point[i] - edge_a[i] for i in range(3))
    parameter = sum(relative[i] * span[i] for i in range(3)) / span2
    parameter = min(1.0, max(0.0, parameter))
    closest = tuple(edge_a[i] + span[i] * parameter for i in range(3))
    return math.dist(point, closest), parameter


def point_same_f32(point, predecessor):
    return _distance(_v32(point), _v32(predecessor)) <= f32(EPS)


def point_same_exact64(point, predecessor):
    return math.dist(_v32(point), _v32(predecessor)) <= EPS


def edge_birth_f32(output_a, output_b, predecessor, station, step=STEP,
                   *, relative_residual=False):
    """Classify against an explicitly selected predecessor edge.

    This isolates the source's endpoint/midpoint tests. It does not model
    GeometryNodeSampleNearest EDGE tie-breaking or nearest-edge selection.
    """
    oa, ob = _v32(output_a), _v32(output_b)
    pa, pb, old_birth = predecessor
    pa, pb = _v32(pa), _v32(pb)
    midpoint = _midpoint(oa, ob)
    project = project_relative_f32 if relative_residual else project_reconstructed_f32
    on_a = project(oa, pa, pb)
    on_b = project(ob, pa, pb)
    on_mid = project(midpoint, pa, pb)
    inherited = (
        on_a is not None and on_b is not None
        and on_a[0] <= f32(EPS) and on_b[0] <= f32(EPS)
    )
    if inherited:
        return int(old_birth)
    station = f32(station)
    on_plane_a = abs(_sub(oa[0], station)) <= f32(EPS)
    on_plane_b = abs(_sub(ob[0], station)) <= f32(EPS)
    midpoint_away = on_mid is None or on_mid[0] > f32(EPS)
    return int(step) if midpoint_away and on_plane_a and on_plane_b else -1


def edge_birth_exact64(output_a, output_b, predecessor, station, step=STEP):
    """Mathematical reference with same explicit predecessor and represented inputs."""
    oa, ob = _v32(output_a), _v32(output_b)
    pa, pb, old_birth = predecessor
    pa, pb = _v32(pa), _v32(pb)
    midpoint = tuple((oa[i] + ob[i]) * 0.5 for i in range(3))
    on_a = project_exact64(oa, pa, pb)
    on_b = project_exact64(ob, pa, pb)
    on_mid = project_exact64(midpoint, pa, pb)
    inherited = (
        on_a is not None and on_b is not None
        and on_a[0] <= EPS and on_b[0] <= EPS
    )
    if inherited:
        return int(old_birth)
    station = f32(station)
    fresh = (
        (on_mid is None or on_mid[0] > EPS)
        and abs(oa[0] - station) <= EPS
        and abs(ob[0] - station) <= EPS
    )
    return int(step) if fresh else -1


def make_edge_fixtures(count=120_000, seed=20261201):
    rng = random.Random(seed)
    scales = (1e-3, 1.0, 1e2, 1e4, 1e6, 1e7, 1e8)
    offsets = (0.0, 0.25e-6, 0.75e-6, 1e-6, 1.25e-6, 2e-6)
    for _ in range(count):
        scale = rng.choice(scales)
        edge_a = _v32(tuple(rng.uniform(-2, 2) * scale for _ in range(3)))
        edge_b = _v32(tuple(edge_a[i] + rng.uniform(-2, 2) * scale for i in range(3)))
        if math.dist(edge_a, edge_b) < 1e-4 * scale:
            continue
        t0, t1 = rng.uniform(-0.1, 1.1), rng.uniform(-0.1, 1.1)
        jitter = rng.choice(offsets + (1e-4 * scale,))
        direction = tuple(rng.uniform(-1, 1) for _ in range(3))
        norm = math.sqrt(sum(x * x for x in direction)) or 1.0
        delta = tuple(x / norm * jitter for x in direction)
        def sample(t):
            return _v32(tuple(
                edge_a[i] + (edge_b[i] - edge_a[i]) * t + delta[i]
                for i in range(3)
            ))
        output_a, output_b = sample(t0), sample(t1)
        station = f32(rng.choice((
            0.0, output_a[0], output_b[0], (output_a[0] + output_b[0]) * 0.5
        )))
        yield output_a, output_b, (edge_a, edge_b, OLD_BIRTH), station


def make_point_fixtures(count=120_000, seed=20261202):
    rng = random.Random(seed)
    scales = (1e-3, 1.0, 1e2, 1e4, 1e6, 1e7, 1e8)
    offsets = (0.0, 0.25e-6, 0.5e-6, 0.75e-6, 1e-6, 1.25e-6, 2e-6)
    for _ in range(count):
        scale = rng.choice(scales)
        prior = _v32(tuple(rng.uniform(-2, 2) * scale for _ in range(3)))
        jitter = rng.choice(offsets + (abs(f32(scale) - f32(math.nextafter(scale, math.inf))),))
        direction = tuple(rng.uniform(-1, 1) for _ in range(3))
        norm = math.sqrt(sum(x * x for x in direction)) or 1.0
        output = _v32(tuple(prior[i] + direction[i] / norm * jitter for i in range(3)))
        yield output, prior


def run_audit():
    edge_counts = Counter()
    point_counts = Counter()
    edge_examples = []
    for output_a, output_b, predecessor, station in make_edge_fixtures():
        exact = edge_birth_exact64(output_a, output_b, predecessor, station)
        reconstructed = edge_birth_f32(output_a, output_b, predecessor, station)
        relative = edge_birth_f32(
            output_a, output_b, predecessor, station, relative_residual=True
        )
        edge_counts[("reconstructed", reconstructed, exact)] += 1
        edge_counts[("relative", relative, exact)] += 1
        if reconstructed != exact and relative == exact and len(edge_examples) < 5:
            edge_examples.append({
                "output_a": output_a, "output_b": output_b,
                "predecessor_a": predecessor[0], "predecessor_b": predecessor[1],
                "reconstructed": reconstructed, "relative": relative, "exact": exact,
            })
    for output, predecessor in make_point_fixtures():
        represented = point_same_f32(output, predecessor)
        exact = point_same_exact64(output, predecessor)
        point_counts[(represented, exact)] += 1
    edge_total = sum(v for k, v in edge_counts.items() if k[0] == "reconstructed")
    point_total = sum(point_counts.values())
    old_mismatch = sum(v for k, v in edge_counts.items()
                       if k[0] == "reconstructed" and k[1] != k[2])
    relative_mismatch = sum(v for k, v in edge_counts.items()
                            if k[0] == "relative" and k[1] != k[2])
    return {
        "edge_fixtures": edge_total,
        "edge_reconstructed_mismatches": old_mismatch,
        "edge_relative_mismatches": relative_mismatch,
        "edge_reconstructed_false_positive": sum(v for k, v in edge_counts.items()
            if k[0] == "reconstructed" and k[1] == OLD_BIRTH and k[2] == -1),
        "edge_relative_false_positive": sum(v for k, v in edge_counts.items()
            if k[0] == "relative" and k[1] == OLD_BIRTH and k[2] == -1),
        "edge_reconstructed_false_negative": sum(v for k, v in edge_counts.items()
            if k[0] == "reconstructed" and k[1] == -1 and k[2] == OLD_BIRTH),
        "edge_relative_false_negative": sum(v for k, v in edge_counts.items()
            if k[0] == "relative" and k[1] == -1 and k[2] == OLD_BIRTH),
        "point_fixtures": point_total,
        "point_mismatches": sum(v for k, v in point_counts.items() if k[0] != k[1]),
        "point_false_positive": point_counts[(True, False)],
        "point_false_negative": point_counts[(False, True)],
        "improved_examples": edge_examples,
        "edge_confusion": {str(k): v for k, v in edge_counts.items()},
        "point_confusion": {str(k): v for k, v in point_counts.items()},
    }

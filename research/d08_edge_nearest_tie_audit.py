"""Host-only exact audit of D08 nearest-predecessor EDGE tie ambiguity.

This models the lineage decision after a predecessor edge index has been chosen.
It does not emulate Blender's Sample Nearest implementation or FLOAT node order.
"""
from __future__ import annotations

import math
import struct
from fractions import Fraction
from typing import Sequence

EPS32 = struct.unpack("!f", struct.pack("!f", 1.0e-6))[0]


def f32(value: float) -> float:
    return struct.unpack("!f", struct.pack("!f", float(value)))[0]


def _dyadic(value: float) -> tuple[int, int]:
    numerator, denominator = float(value).as_integer_ratio()
    if denominator & (denominator - 1):
        raise AssertionError("binary float denominator must be a power of two")
    return numerator, -(denominator.bit_length() - 1)


def _scaled_vectors(*vectors: Sequence[float]):
    values = [f32(x) for vector in vectors for x in vector]
    if not all(math.isfinite(x) for x in values):
        raise ValueError("finite binary32 coordinates required")
    dyadics = [_dyadic(x) for x in values]
    exponent = min(e for _, e in dyadics)
    integers = [n << (e - exponent) for n, e in dyadics]
    result = []
    offset = 0
    for vector in vectors:
        result.append(integers[offset:offset + len(vector)])
        offset += len(vector)
    return result, exponent


def exact_point_segment_distance_sq(point, a, b) -> Fraction:
    """Exact squared Euclidean distance for the quantized binary32 inputs."""
    (P, A, B), exponent = _scaled_vectors(point, a, b)
    u = [P[i] - A[i] for i in range(3)]
    v = [B[i] - A[i] for i in range(3)]
    vv = sum(x * x for x in v)
    dot = sum(u[i] * v[i] for i in range(3))
    if vv == 0 or dot <= 0:
        numerator, denominator = sum(x * x for x in u), 1
    elif dot >= vv:
        w = [P[i] - B[i] for i in range(3)]
        numerator, denominator = sum(x * x for x in w), 1
    else:
        cross = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        numerator, denominator = sum(x * x for x in cross), vv
    scale = Fraction(1 << (2 * exponent), 1) if exponent >= 0 else Fraction(1, 1 << (-2 * exponent))
    return Fraction(numerator, denominator) * scale


def exact_nearest_indices(point, segments) -> tuple[Fraction, tuple[int, ...]]:
    distances = tuple(exact_point_segment_distance_sq(point, a, b) for a, b in segments)
    if not distances:
        raise ValueError("at least one predecessor edge is required")
    minimum = min(distances)
    return minimum, tuple(i for i, distance in enumerate(distances) if distance == minimum)


def midpoint_f32(a, b):
    # Mirrors the graph's ADD then MULTIPLY-by-0.5 staging, with a binary32
    # rounding after each operation. This is only a host arithmetic model.
    return tuple(f32(f32(f32(a[i]) + f32(b[i])) * f32(0.5)) for i in range(3))


def within_eps(point, a, b, eps=EPS32) -> bool:
    e = Fraction(f32(eps))
    return exact_point_segment_distance_sq(point, a, b) <= e * e


def lineage_outcome(output_a, output_b, segments, birth_ids, selected_index, *,
                    cut_axis=0, cut_value=None, step=17, eps=EPS32):
    """Return the source graph's branch result for a supplied nearest index.

    Endpoint and midpoint tests use the exact binary32-input oracle. The
    cut-plane test is deliberately separate and uses a quantized axis value.
    """
    midpoint = midpoint_f32(output_a, output_b)
    a_in = within_eps(output_a, *segments[selected_index], eps)
    b_in = within_eps(output_b, *segments[selected_index], eps)
    mid_in = within_eps(midpoint, *segments[selected_index], eps)
    on_plane = True
    if cut_value is not None:
        on_plane = all(abs(f32(p[cut_axis]) - f32(cut_value)) <= f32(eps)
                       for p in (output_a, output_b))
    inherited = a_in and b_in
    fresh = (not mid_in) and on_plane
    if inherited:
        result = int(birth_ids[selected_index])
    elif fresh:
        result = int(step)
    else:
        result = -1
    return {
        "selected_index": int(selected_index),
        "midpoint": midpoint,
        "endpoint_a_on_selected": a_in,
        "endpoint_b_on_selected": b_in,
        "midpoint_on_selected": mid_in,
        "inherited": inherited,
        "fresh": fresh,
        "birth": result,
    }


def audit_nearest_ties(output_a, output_b, segments, birth_ids, *,
                       cut_axis=0, cut_value=None, step=17, eps=EPS32):
    midpoint = midpoint_f32(output_a, output_b)
    minimum, nearest = exact_nearest_indices(midpoint, segments)
    outcomes = tuple(lineage_outcome(
        output_a, output_b, segments, birth_ids, index,
        cut_axis=cut_axis, cut_value=cut_value, step=step, eps=eps
    ) for index in nearest)
    births = tuple(sorted(set(item["birth"] for item in outcomes)))
    return {
        "minimum_distance_sq": str(minimum),
        "nearest_indices": nearest,
        "outcomes": outcomes,
        "births": births,
        "ambiguous_lineage": len(births) > 1,
    }


def symmetric_parallel_fixture(offset):
    offset = f32(offset)
    a = (f32(0.0), f32(0.0), f32(0.0))
    b = (f32(1.0), f32(0.0), f32(0.0))
    segments = (
        ((f32(0.0), offset, f32(0.0)), (f32(1.0), offset, f32(0.0))),
        ((f32(0.0), -offset, f32(0.0)), (f32(1.0), -offset, f32(0.0))),
    )
    return a, b, segments


def crossing_fixture():
    a = (f32(0.0), f32(0.0), f32(0.0))
    b = (f32(1.0), f32(0.0), f32(0.0))
    segments = (
        (a, b),
        ((f32(0.5), f32(-1.0), f32(0.0)), (f32(0.5), f32(1.0), f32(0.0))),
    )
    return a, b, segments

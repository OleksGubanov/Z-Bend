from __future__ import annotations

import json
import platform
import statistics
import sys
import time
import random
import math

from research.d08_seam_spatial_index import EPS, seam_adjacency_linear
from research.d08_seam_certificate import has_unique_perfect_matching as kuhn
from research.d08_seam_certificate_peel import has_unique_perfect_matching_peel as peel
from research.d08_seam_bucket_single import seam_adjacency_bucket_direct_fastpath
from research.d08_seam_bucket_sample_guard import seam_adjacency_bucket_sample_guard


def edge(a, b):
    return tuple(a), tuple(b)


def make_sparse_islands(islands, per_island, seed=0xD08B17):
    rng = random.Random(seed + islands * 101 + per_island * 1009)
    left_islands, right_islands = [], []
    for island in range(islands):
        left, right = [], []
        base_y = island * 8.0
        for index in range(per_island):
            y = base_y + index * 0.02
            z = (index % 7) * 0.003
            a = (0.0, y, z)
            b = (0.0, y + 0.006, 0.5 + (index % 5) * 0.004)
            left.append(edge(a, b))
            jitter = lambda: rng.uniform(-0.2 * EPS, 0.2 * EPS)
            aa = tuple(a[k] + jitter() for k in range(3))
            bb = tuple(b[k] + jitter() for k in range(3))
            right.append(edge(bb, aa) if index % 2 else edge(aa, bb))
        rng.shuffle(right)
        left_islands.append(left)
        right_islands.append(right)
    return left_islands, right_islands


def make_clustered_unique(total=128, occupancy=1, seed=0xAD08):
    if total % occupancy:
        raise ValueError("occupancy must divide total")
    rng = random.Random(seed + total * 31 + occupancy * 101)
    left, right = [], []
    for group in range(total // occupancy):
        cy = group * 0.001
        for index in range(occupancy):
            angle = (index + 0.37) * (2.0 * math.pi / occupancy)
            a = (0.5 * math.cos(angle), cy + 0.5 * math.sin(angle), 0.0)
            b = (-0.5 * math.cos(angle), cy - 0.5 * math.sin(angle), 0.01)
            left.append(edge(a, b))
            right.append(edge(b, a) if index % 2 else edge(a, b))
    rng.shuffle(right)
    return [left], [right]


def make_dense_duplicates(count=32):
    item = edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    return [[item] * count], [[item] * count]


def per_island(left_islands, right_islands, function):
    return [function(left, right) for left, right in zip(left_islands, right_islands)]


def _linear_kuhn(left, right):
    adjacency = seam_adjacency_linear(left, right)
    return adjacency is not None and kuhn(adjacency)


def _direct_bucket_kuhn(left, right):
    adjacency = seam_adjacency_bucket_direct_fastpath(left, right)
    return adjacency is not None and kuhn(adjacency)


def _sample_guard_kuhn(left, right):
    adjacency, _mode, _count = seam_adjacency_bucket_sample_guard(left, right)
    return adjacency is not None and kuhn(adjacency)


def _sample_guard_peel(left, right):
    adjacency, _mode, _count = seam_adjacency_bucket_sample_guard(left, right)
    return adjacency is not None and peel(adjacency)


def mode_summary(left_islands, right_islands):
    rows = []
    for left, right in zip(left_islands, right_islands):
        _adjacency, mode, candidate_pairs = seam_adjacency_bucket_sample_guard(left, right)
        rows.append({"mode": mode, "candidate_pairs_or_sample": candidate_pairs})
    return rows


def benchmark_case(left_islands, right_islands, *, warmups=2, repetitions=9):
    functions = {
        "linear_kuhn": lambda: per_island(left_islands, right_islands, _linear_kuhn),
        "direct_bucket_kuhn": lambda: per_island(left_islands, right_islands, _direct_bucket_kuhn),
        "sample_guard_kuhn": lambda: per_island(left_islands, right_islands, _sample_guard_kuhn),
        "sample_guard_peel": lambda: per_island(left_islands, right_islands, _sample_guard_peel),
    }
    expected = functions["linear_kuhn"]()
    for name, function in functions.items():
        if function() != expected:
            raise AssertionError(f"candidate mismatch: {name}")
    names = list(functions)
    for shift in range(warmups):
        order = names[shift % len(names):] + names[:shift % len(names)]
        for name in order:
            functions[name]()
    samples = {name: [] for name in names}
    ratios = {name: [] for name in names if name != "linear_kuhn"}
    for repetition in range(repetitions):
        shift = repetition % len(names)
        order = names[shift:] + names[:shift]
        measured = {}
        for name in order:
            started = time.perf_counter_ns()
            result = functions[name]()
            elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
            if result != expected:
                raise AssertionError(f"timed output mismatch: {name}")
            measured[name] = elapsed_ms
        for name in names:
            samples[name].append(measured[name])
        for name in ratios:
            ratios[name].append(measured["linear_kuhn"] / measured[name])
    return {
        "expected_per_island": expected,
        "median_ms": {name: round(statistics.median(values), 4) for name, values in samples.items()},
        "paired_speedup_vs_linear_kuhn": {
            name: round(statistics.median(values), 3) for name, values in ratios.items()
        },
        "faster_pairs": {name: sum(value > 1.0 for value in values) for name, values in ratios.items()},
        "paired_repetitions": repetitions,
        "warmup_rounds": warmups,
    }


def main():
    cases = []
    for islands in (1, 4, 8, 16):
        left, right = make_sparse_islands(islands, 32)
        cases.append({
            "fixture": "sparse_unique",
            "islands": islands,
            "edges_per_island": 32,
            "total_edges": islands * 32,
            "sample_modes": mode_summary(left, right),
            **benchmark_case(left, right),
        })
    for occupancy in (1, 4, 16, 32, 64, 128):
        left, right = make_clustered_unique(128, occupancy)
        cases.append({
            "fixture": "clustered_unique_midpoints",
            "islands": 1,
            "total_edges": 128,
            "occupancy_per_midpoint_cell": occupancy,
            "sample_modes": mode_summary(left, right),
            **benchmark_case(left, right),
        })
    left, right = make_dense_duplicates(32)
    cases.append({
        "fixture": "dense_duplicate_ambiguous",
        "islands": 1,
        "total_edges": 32,
        "occupancy_per_midpoint_cell": 32,
        "sample_modes": mode_summary(left, right),
        **benchmark_case(left, right),
    })
    speedups = {
        name: [case["paired_speedup_vs_linear_kuhn"][name] for case in cases]
        for name in ("direct_bucket_kuhn", "sample_guard_kuhn", "sample_guard_peel")
    }
    summary = {
        name: {
            "median_of_case_medians": round(statistics.median(values), 3),
            "minimum_case_median": min(values),
            "maximum_case_median": max(values),
            "cases_faster": sum(value > 1.0 for value in values),
            "cases_total": len(values),
        }
        for name, values in speedups.items()
    }
    return {
        "status": "HOST_ONLY_EXACT_PIPELINE_RESEARCH_PASS_NATIVE_BLOCKED",
        "baseline": {
            "release_commit": "367aacffa24b4267b82b87262c35d538a687687f",
            "release_source_sha256": "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
            "release_source_bytes": 545888,
            "comparison": "linear endpoint adjacency + Kuhn uniqueness certificate",
        },
        "runtime": {
            "python": sys.version.split()[0],
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "protocol": {
            "warmup_rounds": 2,
            "paired_repetitions": 9,
            "order": "rotating interleaved linear/Kuhn, direct-bucket/Kuhn, sample-guard/Kuhn, sample-guard/peel",
            "timer": "time.perf_counter_ns",
        },
        "sample_guard": {
            "occupancy_threshold": 0.75,
            "sample_rows": 4,
            "decision_only": True,
            "exactness": "both branches use the same exact endpoint predicate; sample only selects linear or spatial candidate construction",
        },
        "cases": cases,
        "summary": summary,
        "limitations": [
            "CPython host microbenchmark only; no Blender, Geometry Nodes, FLOAT Boolean, depsgraph or full modifier timing.",
            "Synthetic midpoint/edge fixtures are not actual Boolean output.",
            "No geometry, UV, normals, materials, attributes, topology, warnings, 46 public inputs, Selective, R42 or GUI result is claimed.",
            "Unique seam correspondence remains a research oracle policy and is not introduced into the frozen product.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))

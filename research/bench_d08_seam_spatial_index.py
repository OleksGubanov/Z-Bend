from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.d08_seam_spatial_index import EPS, unique_island_seams_spatial, unique_seam_bijection_spatial
from research.d08_seam_spatial_index import seam_adjacency_linear
from research.d08_seam_certificate import has_unique_perfect_matching


def edge(a, b):
    return (tuple(a), tuple(b))


def make_case(island_count: int, cuts: int, seed: int = 9001):
    rng = random.Random(seed + island_count * 101 + cuts * 1009)
    left_islands = []
    right_islands = []
    edge_count = max(8, cuts * 4)
    for island in range(island_count):
        base_y = island * 4.0
        left = []
        right = []
        for index in range(edge_count):
            y = base_y + index * 0.02
            z = (index % 7) * 0.003
            a = (0.0, y, z)
            b = (0.0, y + 0.006, 0.5 + (index % 5) * 0.004)
            left.append(edge(a, b))
            jitter = lambda: rng.uniform(-0.2 * EPS, 0.2 * EPS)
            aa = (a[0] + jitter(), a[1] + jitter(), a[2] + jitter())
            bb = (b[0] + jitter(), b[1] + jitter(), b[2] + jitter())
            right.append(edge(bb, aa) if index % 2 else edge(aa, bb))
        rng.shuffle(right)
        left_islands.append(left)
        right_islands.append(right)
    return left_islands, right_islands


def linear_islands(left_islands, right_islands):
    if len(left_islands) != len(right_islands):
        return False
    for left, right in zip(left_islands, right_islands):
        adjacency = seam_adjacency_linear(left, right)
        if adjacency is None or not has_unique_perfect_matching(adjacency):
            return False
    return True


def paired_benchmark(left, right, warmups=2, pairs=6):
    baseline = lambda: linear_islands(left, right)
    candidate = lambda: unique_island_seams_spatial(left, right)
    if not baseline() or not candidate():
        raise RuntimeError("fixture self-control failed")
    for _ in range(warmups):
        baseline(); candidate()
    b_values = []
    c_values = []
    ratios = []
    for pair in range(pairs):
        calls = (baseline, candidate) if pair % 2 == 0 else (candidate, baseline)
        values = []
        for call in calls:
            start = time.perf_counter_ns()
            if not call():
                raise RuntimeError("seam certificate unexpectedly failed")
            values.append((time.perf_counter_ns() - start) / 1e6)
        base_ms, candidate_ms = values if pair % 2 == 0 else values[::-1]
        b_values.append(base_ms)
        c_values.append(candidate_ms)
        ratios.append(base_ms / candidate_ms if candidate_ms else None)
    return {
        "baseline_median_ms": statistics.median(b_values),
        "candidate_median_ms": statistics.median(c_values),
        "median_paired_speedup": statistics.median(ratios),
        "warmup_pairs": warmups,
        "measured_interleaved_pairs": pairs,
    }


def main():
    rows = []
    for islands in (1, 4, 8, 16):
        for cuts in (1, 4, 8, 12, 24):
            left, right = make_case(islands, cuts)
            timing = paired_benchmark(left, right)
            rows.append({
                "islands": islands,
                "cuts": cuts,
                "edges_per_island": max(8, cuts * 4),
                "total_seam_edges": islands * max(8, cuts * 4),
                **timing,
            })
    ratios = [row["median_paired_speedup"] for row in rows]
    manifest_path = ROOT / "research" / "d08_seam_spatial_index_manifest.json"
    module_path = ROOT / "research" / "d08_seam_spatial_index.py"
    test_path = ROOT / "tests" / "test_d08_seam_spatial_index.py"
    benchmark_path = Path(__file__)
    sha256 = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    result = {
        "status": "HOST_ONLY_RESEARCH_PASS_NATIVE_BLOCKED",
        "artifacts": {
            "fixture_manifest_sha256": sha256(manifest_path),
            "module_sha256": sha256(module_path),
            "test_source_sha256": sha256(test_path),
            "benchmark_source_sha256": sha256(benchmark_path),
        },
        "baseline": {
            "commit": "367aacffa24b4267b82b87262c35d538a687687f",
            "source_blob": "1b972f313b8d2697274e28d194aad6d59c8f344c",
            "source_sha256": "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
        },
        "runtime": {
            "python": sys.version.split()[0],
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "logical_cpus": os.cpu_count(),
        },
        "protocol": {"warmup_pairs": 2, "measured_interleaved_pairs": 6, "timer": "time.perf_counter_ns"},
        "cases": rows,
        "summary": {
            "case_count": len(rows),
            "median_of_case_paired_speedups": statistics.median(ratios),
            "minimum_case_paired_speedup": min(ratios),
            "maximum_case_paired_speedup": max(ratios),
            "faster_cases": sum(value > 1.0 for value in ratios),
            "slower_cases": sum(value < 1.0 for value in ratios),
        },
        "limitations": [
            "The linear baseline is the existing strict host unique-seam oracle, not the frozen product seam algorithm.",
            "Synthetic independent seam edges, not Blender Boolean output.",
            "Python kernel only; no GN, depsgraph, modifier or GUI timing.",
        ],
    }
    out_json = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evidence" / "d08_seam_spatial_index.json"
    out_log = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "evidence" / "d08_seam_spatial_index.log"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_log.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2) + "\n")
    lines = [
        "Z-Bend D08 seam midpoint spatial index — host-only research",
        f"Baseline: {result['baseline']['commit']} / {result['baseline']['source_sha256']}",
        f"Fixture manifest SHA-256: {result['artifacts']['fixture_manifest_sha256']}",
        f"Module SHA-256: {result['artifacts']['module_sha256']}",
        f"Test source SHA-256: {result['artifacts']['test_source_sha256']}",
        f"Benchmark source SHA-256: {result['artifacts']['benchmark_source_sha256']}",
        f"Runtime: {result['runtime']['implementation']} {result['runtime']['python']} / {result['runtime']['platform']}",
        "Protocol: 2 warmup pairs; 6 interleaved measured pairs; perf_counter_ns",
        "Scope: strict host seam-adjacency + unique-matching kernel; each island certified separately",
        "islands cuts edges baseline_ms candidate_ms paired_speedup",
    ]
    for row in rows:
        lines.append(
            f"{row['islands']:2d} {row['cuts']:2d} {row['total_seam_edges']:4d} "
            f"{row['baseline_median_ms']:.6f} {row['candidate_median_ms']:.6f} "
            f"{row['median_paired_speedup']:.6f}x"
        )
    lines += [
        f"Median of case paired speedups: {result['summary']['median_of_case_paired_speedups']:.6f}x",
        f"Range: {result['summary']['minimum_case_paired_speedup']:.6f}x .. {result['summary']['maximum_case_paired_speedup']:.6f}x",
        f"Faster/slower cases: {result['summary']['faster_cases']}/{result['summary']['slower_cases']}",
        "Native Blender 5.3.0 / FLOAT / geometry / GUI: NOT RUN (runtime unavailable)",
    ]
    out_log.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

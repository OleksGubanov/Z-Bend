from __future__ import annotations

import hashlib
import json
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_seam_spatial_index import seam_adjacency_spatial as baseline
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming as candidate

EPS = 1e-6
BASELINE_COMMIT = "367aacffa24b4267b82b87262c35d538a687687f"
BASELINE_SOURCE_SHA256 = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"
BASELINE_RESEARCH_MODULE_BLOB = "dbaf82f842fbe0e768a6e1926d13e91d6cee5c3d"


def make_islands(island_count: int, edges_per_island: int, seed: int = 6610):
    rng = random.Random(seed + island_count * 101 + edges_per_island * 1009)
    left_islands, right_islands = [], []
    for island in range(island_count):
        base_y = island * 10.0
        left, right = [], []
        for index in range(edges_per_island):
            y = base_y + index * 0.02
            z = (index % 17) * 0.003
            a = (0.0, y, z)
            b = (0.0, y + 0.006, 0.5 + (index % 11) * 0.004)
            left.append((a, b))
            jitter = lambda: rng.uniform(-0.2 * EPS, 0.2 * EPS)
            aa = tuple(a[k] + jitter() for k in range(3))
            bb = tuple(b[k] + jitter() for k in range(3))
            right.append((bb, aa) if index % 2 else (aa, bb))
        rng.shuffle(right)
        left_islands.append(left)
        right_islands.append(right)
    return left_islands, right_islands


def run_islands(fn, left_islands, right_islands):
    if len(left_islands) != len(right_islands):
        return None
    return [fn(left, right) for left, right in zip(left_islands, right_islands)]


def paired_benchmark(left_islands, right_islands, warmups=2, pairs=11):
    if run_islands(baseline, left_islands, right_islands) != run_islands(
        candidate, left_islands, right_islands
    ):
        raise RuntimeError("exact adjacency self-control failed")
    for _ in range(warmups):
        run_islands(baseline, left_islands, right_islands)
        run_islands(candidate, left_islands, right_islands)
    base_values, candidate_values, ratios = [], [], []
    for pair in range(pairs):
        calls = (baseline, candidate) if pair % 2 == 0 else (candidate, baseline)
        values = []
        for call in calls:
            start = time.perf_counter_ns()
            run_islands(call, left_islands, right_islands)
            values.append((time.perf_counter_ns() - start) / 1e6)
        base_ms, candidate_ms = values if pair % 2 == 0 else values[::-1]
        base_values.append(base_ms)
        candidate_values.append(candidate_ms)
        ratios.append(base_ms / candidate_ms if candidate_ms else None)
    return {
        "baseline_median_ms": statistics.median(base_values),
        "candidate_median_ms": statistics.median(candidate_values),
        "median_paired_ratio": statistics.median(ratios),
        "baseline_range_ms": [min(base_values), max(base_values)],
        "candidate_range_ms": [min(candidate_values), max(candidate_values)],
        "warmup_pairs": warmups,
        "measured_interleaved_pairs": pairs,
    }


def peak_memory(fn, left_islands, right_islands):
    tracemalloc.start()
    result = run_islands(fn, left_islands, right_islands)
    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del result
    return {
        "retained_output_mib": current_bytes / (1024 * 1024),
        "peak_mib": peak_bytes / (1024 * 1024),
        "temporary_peak_estimate_mib": max(0.0, peak_bytes - current_bytes) / (1024 * 1024),
    }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    rows = []
    for islands in (1, 4, 8, 16):
        for edges_per_island in (128, 512, 2048):
            left, right = make_islands(islands, edges_per_island)
            rows.append({
                "islands": islands,
                "edges_per_island": edges_per_island,
                "total_edges": islands * edges_per_island,
                **paired_benchmark(left, right),
            })

    memory_rows = []
    for islands in (1, 4, 8, 16):
        left, right = make_islands(islands, 2048)
        base = peak_memory(baseline, left, right)
        streamed = peak_memory(candidate, left, right)
        memory_rows.append({
            "islands": islands,
            "edges_per_island": 2048,
            "baseline": base,
            "candidate": streamed,
            "temporary_peak_reduction_percent": (
                100.0 * (1.0 - streamed["temporary_peak_estimate_mib"] /
                        base["temporary_peak_estimate_mib"])
            ),
        })

    ratios = [row["median_paired_ratio"] for row in rows]
    manifest = ROOT / "research" / "d08_seam_spatial_streaming_manifest.json"
    module = ROOT / "research" / "d08_seam_spatial_streaming.py"
    test = ROOT / "tests" / "test_d08_seam_spatial_streaming.py"
    report = {
        "status": "HOST_ONLY_RESEARCH_PASS_NATIVE_BLOCKED",
        "baseline": {
            "release_commit": BASELINE_COMMIT,
            "release_source_sha256": BASELINE_SOURCE_SHA256,
            "research_spatial_index_blob": BASELINE_RESEARCH_MODULE_BLOB,
        },
        "runtime": {
            "python": sys.version.split()[0],
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "artifacts": {
            "fixture_manifest_sha256": sha256(manifest),
            "candidate_module_sha256": sha256(module),
            "test_source_sha256": sha256(test),
            "benchmark_source_sha256": sha256(Path(__file__)),
        },
        "protocol": {
            "warmup_pairs": 2,
            "measured_interleaved_pairs": 11,
            "timer": "time.perf_counter_ns",
            "memory": "tracemalloc; fixture allocated before tracing",
        },
        "timing_cases": rows,
        "memory_cases": memory_rows,
        "summary": {
            "case_count": len(rows),
            "median_of_case_paired_ratios": statistics.median(ratios),
            "minimum_case_ratio": min(ratios),
            "maximum_case_ratio": max(ratios),
            "faster_cases": sum(value > 1.0 for value in ratios),
            "slower_cases": sum(value < 1.0 for value in ratios),
            "median_temporary_peak_reduction_percent": statistics.median(
                row["temporary_peak_reduction_percent"] for row in memory_rows
            ),
        },
        "limitations": [
            "The comparison baseline is the prior host-only midpoint spatial index, not the frozen product seam algorithm.",
            "Synthetic independent edge fixtures, not Blender FLOAT Boolean output.",
            "Python adjacency construction only; no Geometry Nodes, depsgraph, modifier, attribute transfer or GUI timing.",
            "tracemalloc peak includes retained adjacency output; temporary_peak_estimate is peak minus retained bytes and is an approximate Python-allocation measure.",
            "No Blender 5.3.0 native tests were run because the pinned executable was absent.",
        ],
    }
    out_json = ROOT / "evidence" / "d08_seam_spatial_streaming.json"
    out_log = ROOT / "evidence" / "d08_seam_spatial_streaming.log"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_log.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "Z-Bend D08 streaming spatial preflight — host-only research",
        f"Release baseline: {BASELINE_COMMIT} / {BASELINE_SOURCE_SHA256}",
        f"Prior research module blob: {BASELINE_RESEARCH_MODULE_BLOB}",
        f"Runtime: {report['runtime']['implementation']} {report['runtime']['python']} / {report['runtime']['platform']}",
        "Protocol: 2 warmup pairs + 11 interleaved measured pairs",
        "islands edges/island total baseline_ms candidate_ms paired_ratio",
    ]
    for row in rows:
        lines.append(
            f"{row['islands']:2d} {row['edges_per_island']:5d} {row['total_edges']:6d} "
            f"{row['baseline_median_ms']:.3f} {row['candidate_median_ms']:.3f} "
            f"{row['median_paired_ratio']:.4f}x"
        )
    lines += ["", "Memory at 2048 edges per island:"]
    for row in memory_rows:
        lines.append(
            f"{row['islands']:2d} islands: baseline peak {row['baseline']['peak_mib']:.3f} MiB, "
            f"candidate peak {row['candidate']['peak_mib']:.3f} MiB; temporary reduction "
            f"{row['temporary_peak_reduction_percent']:.1f}%"
        )
    lines += [
        "",
        f"Median case speedup: {report['summary']['median_of_case_paired_ratios']:.4f}x",
        f"Faster/slower: {report['summary']['faster_cases']}/{report['summary']['slower_cases']}",
        f"Median temporary peak reduction: {report['summary']['median_temporary_peak_reduction_percent']:.1f}%",
        "Native Blender 5.3.0 / FLOAT / geometry / GUI: NOT RUN (runtime unavailable)",
    ]
    out_log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

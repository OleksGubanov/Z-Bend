#!/usr/bin/env python3
"""Reproducible CPython-only D08 conflict-index experiment runner."""
from __future__ import annotations

import hashlib
import json
import platform
import statistics
import sys
import time
from pathlib import Path

from research.d08_batch_collapse import build_grid, canonical_signature
from research.d08_conflict_index import (
    _candidate_list,
    build_conflict_graph,
    color_candidate_batches_indexed,
    color_candidate_batches_pairwise,
    pairwise_conflict_masks,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "d08_conflict_index_host.json"
MANIFEST = ROOT / "research" / "d08_conflict_index_manifest.json"
SEED = 2026120117
COUNTS = (1, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128)


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def stable_digest(value) -> str:
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), default=repr).encode())


def median_ms(fn, repeats=17, warmups=3):
    for _ in range(warmups):
        fn()
    samples = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        fn()
        samples.append((time.perf_counter_ns() - start) / 1_000_000.0)
    return {
        "median_ms": statistics.median(samples),
        "min_ms": min(samples),
        "max_ms": max(samples),
        "repeats": repeats,
        "warmups": warmups,
    }


def make_case(count: int, mode: str):
    if mode == "sparse":
        mesh, ids = build_grid(count, seed=SEED + count)
        cell_size = None
    elif mode == "dense_chain":
        mesh, ids = build_grid(count, seed=SEED + 1000 + count, positions=list(range(1, count + 1)))
        cell_size = 0.75
    elif mode == "single_bucket":
        mesh, ids = build_grid(count, seed=SEED + 2000 + count)
        mesh.points = {pid: (xy[0] * 1e-9, xy[1] * 1e-9) for pid, xy in mesh.points.items()}
        cell_size = 1.0
    else:
        raise ValueError(mode)
    return mesh, ids, cell_size


def main():
    manifest = {
        "schema_version": 1,
        "study": "D08_SPATIAL_BUCKET_AND_EXACT_BITSET_CONFLICT_GRAPH",
        "scope": "HOST_ONLY_PRESCRIBED_TOPOLOGY_MODEL",
        "baseline": {
            "commit": "367aacffa24b4267b82b87262c35d538a687687f",
            "tag": "v0.1.0",
            "source_bytes": 545888,
            "source_git_blob": "1b972f313b8d2697274e28d194aad6d59c8f344c",
            "source_sha256": "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
        },
        "algorithm": {
            "broad_phase": "2D uniform spatial buckets over each candidate closed one-ring POINT coordinates",
            "exact_phase": "persistent-ID inverted indexes for POINT, EDGE, FACE; Python integer bitsets",
            "coloring": "deterministic first-fit in sorted persistent point ID order",
            "fallback": "all-candidate broad phase if coordinates are non-finite/non-2D or cell arithmetic is unsafe",
            "eps": 1e-6,
            "semantic_change": False,
        },
        "fixtures": [],
        "randomized_seeds": {"position_patterns": 300, "dense_sparse_adversarial": 500, "input_order": 100},
        "prohibitions": {
            "product_source_change": True,
            "Actions_or_CI": True,
            "paid_compute": True,
            "release_merge_promotion": True,
        },
    }
    fixture_rows = []
    bench_rows = []
    for mode in ("sparse", "dense_chain", "single_bucket"):
        for count in COUNTS:
            mesh, ids, cell_size = make_case(count, mode)
            candidates = _candidate_list(mesh, ids)
            reference_masks = pairwise_conflict_masks(candidates)
            indexed_masks, stats = build_conflict_graph(mesh, candidates, cell_size=cell_size)
            bitset_masks, bitset_stats = build_conflict_graph(mesh, candidates, cell_size=cell_size, use_spatial=False)
            assert indexed_masks == reference_masks, (mode, count)
            assert bitset_masks == reference_masks, (mode, count, "bitset-only")
            naive_batches, naive_assignment = color_candidate_batches_pairwise(mesh, ids)
            fast_batches, fast_assignment, _ = color_candidate_batches_indexed(mesh, ids, cell_size=cell_size)
            bitset_batches, bitset_assignment, _ = color_candidate_batches_indexed(mesh, ids, cell_size=cell_size, use_spatial=False)
            assert fast_batches == naive_batches, (mode, count, fast_batches, naive_batches)
            assert bitset_batches == naive_batches, (mode, count, "bitset-only")
            assert fast_assignment == naive_assignment == bitset_assignment
            fixture_digest = stable_digest({
                "mode": mode,
                "count": count,
                "mesh": repr(canonical_signature(mesh)),
                "candidate_ids": ids,
                "cell_size": cell_size,
            })
            fixture_rows.append({
                "mode": mode,
                "candidate_count": count,
                "fixture_sha256": fixture_digest,
                "cell_size": stats.cell_size,
                "bucket_count": stats.bucket_count,
                "max_bucket_occupancy": stats.max_bucket_occupancy,
                "broadphase_pair_checks": stats.broadphase_pair_checks,
                "exact_conflict_edges": stats.exact_conflict_edges,
                "batch_count": len(fast_batches),
                "batch_sizes": [len(x) for x in fast_batches],
                "graph_equals_pairwise": True,
                "bitset_only_graph_equals_pairwise": True,
                "coloring_equals_pairwise": True,
                "fallback_reason": stats.fallback_reason,
            })
            # Include candidate certification in both paths, but keep mesh
            # construction outside timed regions. Both paths see the same mesh.
            naive_t = median_ms(lambda: color_candidate_batches_pairwise(mesh, ids), repeats=13, warmups=2)
            indexed_t = median_ms(lambda: color_candidate_batches_indexed(mesh, ids, cell_size=cell_size), repeats=13, warmups=2)
            graph_naive_t = median_ms(lambda: pairwise_conflict_masks(candidates), repeats=25, warmups=5)
            graph_indexed_t = median_ms(lambda: build_conflict_graph(mesh, candidates, cell_size=cell_size), repeats=25, warmups=5)
            graph_bitset_t = median_ms(lambda: build_conflict_graph(mesh, candidates, cell_size=cell_size, use_spatial=False), repeats=25, warmups=5)
            color_bitset_t = median_ms(lambda: color_candidate_batches_indexed(mesh, ids, cell_size=cell_size, use_spatial=False), repeats=13, warmups=2)
            bench_rows.append({
                "mode": mode,
                "candidate_count": count,
                "pairwise_color": naive_t,
                "indexed_color": indexed_t,
                "bitset_only_color": color_bitset_t,
                "color_speedup_indexed_vs_pairwise": naive_t["median_ms"] / indexed_t["median_ms"],
                "color_speedup_bitset_only_vs_pairwise": naive_t["median_ms"] / color_bitset_t["median_ms"],
                "pairwise_graph_only": graph_naive_t,
                "indexed_graph_only": graph_indexed_t,
                "bitset_only_graph": graph_bitset_t,
                "graph_speedup_indexed_vs_pairwise": graph_naive_t["median_ms"] / graph_indexed_t["median_ms"],
                "graph_speedup_bitset_only_vs_pairwise": graph_naive_t["median_ms"] / graph_bitset_t["median_ms"],
                "scope": "CPython reference model only",
            })

    manifest["fixtures"] = fixture_rows
    artifact_paths = [
        ROOT / "research" / "d08_conflict_index.py",
        ROOT / "research" / "run_d08_conflict_index.py",
        ROOT / "tests" / "test_d08_conflict_index.py",
        ROOT / "research" / "d08_batch_collapse.py",
    ]
    manifest["artifact_sha256"] = {
        str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in artifact_paths
    }
    manifest_raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    MANIFEST.write_bytes(manifest_raw)

    evidence = {
        "schema_version": 1,
        "run_date": "2026-12-01",
        "scope": "HOST_ONLY_SPATIAL_BUCKET_BITSET_CONFLICT_GRAPH",
        "baseline_commit": manifest["baseline"]["commit"],
        "baseline_source_sha256": manifest["baseline"]["source_sha256"],
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "seed": SEED,
        "fixture_count": len(fixture_rows),
        "fixtures": fixture_rows,
        "benchmarks": bench_rows,
        "tests": {
            "suite": "tests.test_d08_conflict_index",
            "tests_expected": 17,
            "randomized_position_fixtures": 300,
            "dense_sparse_adversarial_fixtures": 500,
            "nonfinite_and_non_numeric_fallback_cases": 2,
            "input_order_shuffles": 100,
            "all_graphs_equal_pairwise": True,
            "all_colorings_equal_pairwise": True,
        },
        "limitations": [
            "Host-only topology model; no Blender Boolean or Geometry Nodes evaluation.",
            "Spatial buckets are a conservative broad phase; exact persistent-ID bitsets decide conflicts.",
            "The model does not certify Blender UV, normals, materials, seam/sharp, arbitrary attribute transfer or final triangulation.",
            "CPython timings are not product, GN or dirty-modifier performance.",
        ],
        "native_status": "BLOCKED_NOT_RUN",
        "product_change": False,
        "manifest_sha256": sha(manifest_raw),
    }
    evidence_raw = (json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode()
    EVIDENCE.write_bytes(evidence_raw)
    print(json.dumps({
        "manifest": str(MANIFEST),
        "manifest_sha256": sha(manifest_raw),
        "evidence": str(EVIDENCE),
        "evidence_sha256": sha(evidence_raw),
        "fixtures": len(fixture_rows),
        "benchmark_rows": len(bench_rows),
        "all_exact_equivalence": True,
        "summary": [
            {"mode": x["mode"], "n": x["candidate_count"],
             "pairwise_ms": round(x["pairwise_graph_only"]["median_ms"], 4),
             "bitset_ms": round(x["bitset_only_graph"]["median_ms"], 4),
             "spatial_bitset_ms": round(x["indexed_graph_only"]["median_ms"], 4),
             "bitset_speedup": round(x["graph_speedup_bitset_only_vs_pairwise"], 3),
             "spatial_speedup": round(x["graph_speedup_indexed_vs_pairwise"], 3)}
            for x in bench_rows
        ],
    }, indent=2))


if __name__ == "__main__":
    main()

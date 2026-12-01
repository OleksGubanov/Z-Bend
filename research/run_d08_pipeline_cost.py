#!/usr/bin/env python3
"""Paired CPython benchmark for the complete host-only D08 coloring pipeline."""
from __future__ import annotations

import hashlib
import json
import platform
import statistics
import sys
import time
from pathlib import Path

from research.d08_pipeline_cost import (
    certify_discovered,
    discover_positive_birth_points,
    first_fit_bitsets,
    first_fit_pairwise,
    graph_indexed,
    graph_pairwise,
    indexed_pipeline,
    pairwise_pipeline,
)
from research.d08_valence_cost import build_valence_fixture, canonical_fixture_digest

ROOT = Path(__file__).resolve().parents[1]
BASELINE = {
    "commit": "367aacffa24b4267b82b87262c35d538a687687f",
    "tag": "v0.1.0",
    "source_bytes": 545888,
    "source_git_blob": "1b972f313b8d2697274e28d194aad6d59c8f344c",
    "source_sha256": "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
}
BRANCH_BASE = "367aacffa24b4267b82b87262c35d538a687687f"
BRANCH_PREWRITE_HEAD = "643ead9de6b8b298e2132b81131b86c1ce29bc5d"
SEED = 2026120125
COUNTS = (1, 4, 8, 12, 16, 24, 32, 64, 128)
RINGS = (4, 8, 16, 32, 64, 128)
PATTERNS = ("disjoint", "chain", "clique4")


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * q))))]


def timed_interleaved(methods, repeats: int, warmups: int = 1, phase: int = 0):
    names = tuple(methods)
    samples = {name: [] for name in names}
    for warmup in range(warmups):
        shift = (phase + warmup) % len(names)
        order = names[shift:] + names[:shift]
        for name in order:
            methods[name]()
    for repeat in range(repeats):
        shift = (phase + warmups + repeat) % len(names)
        order = names[shift:] + names[:shift]
        for name in order:
            start = time.perf_counter_ns()
            methods[name]()
            samples[name].append((time.perf_counter_ns() - start) / 1_000_000.0)
    return {
        name: {
            "median_ms": statistics.median(values),
            "p10_ms": percentile(values, 0.10),
            "p90_ms": percentile(values, 0.90),
            "min_ms": min(values),
            "max_ms": max(values),
            "repeats": len(values),
            "warmups_per_method": warmups,
            "interleaved": True,
        }
        for name, values in samples.items()
    }


def timed_single(fn, repeats: int, warmups: int = 1):
    for _ in range(warmups):
        fn()
    values = []
    for _ in range(repeats):
        start = time.perf_counter_ns()
        fn()
        values.append((time.perf_counter_ns() - start) / 1_000_000.0)
    return {
        "median_ms": statistics.median(values),
        "p10_ms": percentile(values, 0.10),
        "p90_ms": percentile(values, 0.90),
        "min_ms": min(values),
        "max_ms": max(values),
        "repeats": len(values),
        "warmups": warmups,
    }


def main():
    fixture_rows = []
    benchmark_rows = []
    hash_lines = ["# D08 full-pipeline fixture hashes; canonical topology/provenance digest"]

    fixture_index = 0
    for pattern_index, pattern in enumerate(PATTERNS):
        for ring in RINGS:
            for n in COUNTS:
                seed = SEED + n * 17 + ring * 3 + pattern_index * 101
                mesh, returned_ids, _fixture_candidates, info = build_valence_fixture(
                    n, ring, pattern, seed=seed
                )
                discovered = discover_positive_birth_points(mesh)
                assert discovered == sorted(returned_ids), (pattern, ring, n, "discovery")
                candidates = certify_discovered(mesh, discovered)
                pairwise_masks = graph_pairwise(candidates)
                indexed_masks = graph_indexed(mesh, candidates)
                assert pairwise_masks == indexed_masks, (pattern, ring, n, "graph")
                pairwise_result = pairwise_pipeline(mesh)
                indexed_result = indexed_pipeline(mesh)
                assert pairwise_result == indexed_result, (pattern, ring, n, "pipeline")
                pairwise_colors = first_fit_pairwise(candidates)
                indexed_colors = first_fit_bitsets(candidates, indexed_masks)
                assert pairwise_colors == indexed_colors, (pattern, ring, n, "coloring")

                fixture_sha = info.fixture_sha256
                fixture_summary_sha = canonical_fixture_digest(mesh, discovered, info)
                hash_lines.append(
                    f"{pattern},{ring},{n},{len(mesh.points)},{len(mesh.faces)},{info.expected_conflict_edges},{fixture_sha}"
                )
                fixture_rows.append({
                    "pattern": pattern,
                    "ring_size": ring,
                    "candidate_count": n,
                    "mesh_points": len(mesh.points),
                    "mesh_faces": len(mesh.faces),
                    "expected_conflict_edges": info.expected_conflict_edges,
                    "fixture_sha256": fixture_sha,
                    "fixture_summary_sha256": fixture_summary_sha,
                    "discovery_exact": True,
                    "graph_exact": True,
                    "coloring_exact": True,
                    "full_pipeline_exact": True,
                    "batch_count": len(indexed_colors),
                })

                repeats = 3 if n <= 16 else (2 if n <= 32 else 1)
                phase = (n + ring + pattern_index) % 2
                stage_discovery = timed_single(lambda: discover_positive_birth_points(mesh), repeats)
                stage_certification = timed_single(lambda: certify_discovered(mesh, discovered), repeats)
                stage_graph = timed_interleaved({
                    "pairwise_graph": lambda: graph_pairwise(candidates),
                    "bitset_graph": lambda: graph_indexed(mesh, candidates),
                }, repeats, phase=phase)
                stage_coloring = timed_interleaved({
                    "pairwise_coloring": lambda: first_fit_pairwise(candidates),
                    "bitset_coloring": lambda: first_fit_bitsets(candidates, indexed_masks),
                }, repeats, phase=1 - phase)
                full = timed_interleaved({
                    "pairwise_full_pipeline": lambda: pairwise_pipeline(mesh),
                    "bitset_full_pipeline": lambda: indexed_pipeline(mesh),
                }, repeats, phase=phase)
                pair_full = full["pairwise_full_pipeline"]
                bit_full = full["bitset_full_pipeline"]
                benchmark_rows.append({
                    "pattern": pattern,
                    "ring_size": ring,
                    "candidate_count": n,
                    "fixture_sha256": fixture_sha,
                    "fixture_summary_sha256": fixture_summary_sha,
                    "repeats": repeats,
                    "discovery_only": stage_discovery,
                    "certification_only": stage_certification,
                    "graph_only": stage_graph,
                    "coloring_only": stage_coloring,
                    "full_pipeline": full,
                    "full_pipeline_speedup_bitset_vs_pairwise": pair_full["median_ms"] / bit_full["median_ms"],
                    "full_pipeline_winner": "pairwise" if pair_full["median_ms"] <= bit_full["median_ms"] else "bitset",
                    "timed_scope": "discovery + certification + graph strategy + deterministic first-fit coloring",
                    "scope": "CPython prescribed-topology model only",
                })
                fixture_index += 1
                print(f"fixture {fixture_index}/162: {pattern} ring={ring} candidates={n}", flush=True)

    fixture_hash_text = "\n".join(hash_lines) + "\n"
    fixture_hash_path = ROOT / "research" / "d08_pipeline_cost_fixture_hashes.txt"
    fixture_hash_path.write_text(fixture_hash_text)

    by_count = {}
    for n in COUNTS:
        rows = [r for r in benchmark_rows if r["candidate_count"] == n]
        ratios = [r["full_pipeline_speedup_bitset_vs_pairwise"] for r in rows]
        wins = sum(r["full_pipeline_winner"] == "bitset" for r in rows)
        by_count[str(n)] = {
            "fixture_count": len(rows),
            "bitset_wins": wins,
            "pairwise_wins": len(rows) - wins,
            "median_pairwise_over_bitset_speedup": statistics.median(ratios),
            "min_pairwise_over_bitset_speedup": min(ratios),
            "max_pairwise_over_bitset_speedup": max(ratios),
        }

    artifacts = [
        ROOT / "research" / "d08_batch_collapse.py",
        ROOT / "research" / "d08_conflict_index.py",
        ROOT / "research" / "d08_valence_cost.py",
        ROOT / "research" / "d08_pipeline_cost.py",
        ROOT / "research" / "run_d08_pipeline_cost.py",
        ROOT / "tests" / "test_d08_pipeline_cost.py",
        fixture_hash_path,
    ]
    manifest = {
        "schema_version": 1,
        "study": "D08_FULL_PIPELINE_PAIRWISE_VS_BITSET",
        "scope": "HOST_ONLY_PRESCRIBED_TOPOLOGY_MODEL",
        "baseline": BASELINE,
        "branch_base": BRANCH_BASE,
        "branch_prewrite_head": BRANCH_PREWRITE_HEAD,
        "runtime": {"python": sys.version, "platform": platform.platform()},
        "seed": SEED,
        "matrix": {"candidate_counts": COUNTS, "ring_sizes": RINGS, "patterns": PATTERNS},
        "fixture_count": len(fixture_rows),
        "fixtures": fixture_rows,
        "fixture_hash_file_sha256": digest(fixture_hash_text.encode()),
        "artifact_sha256": {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in artifacts},
        "native_status": "BLOCKED_NOT_RUN",
        "product_change": False,
    }
    manifest_raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    manifest_path = ROOT / "research" / "d08_pipeline_cost_manifest.json"
    manifest_path.write_bytes(manifest_raw)

    evidence = {
        "schema_version": 1,
        "study": manifest["study"],
        "scope": manifest["scope"],
        "baseline": BASELINE,
        "runtime": manifest["runtime"],
        "seed": SEED,
        "fixture_count": len(fixture_rows),
        "benchmark_count": len(benchmark_rows),
        "fixture_hash_file_sha256": manifest["fixture_hash_file_sha256"],
        "manifest_sha256": digest(manifest_raw),
        "aggregate_by_candidate_count": by_count,
        "fixtures": fixture_rows,
        "benchmarks": benchmark_rows,
        "limitations": [
            "Host-only prescribed-topology model; no Blender Boolean or Geometry Nodes evaluation.",
            "Candidate discovery scans the model's point_birth ledger, not native Boolean output attributes.",
            "Certification uses the research reference's exact persistent-ID and EPS rules, not BMesh/GN provenance.",
            "No mesh mutation, attribute transfer, UV, normals, materials, sharp/seam, triangulation or modifier dirty evaluation is timed.",
            "CPython timings are environment-specific and do not imply a product threshold or 16–32 ms runtime.",
        ],
        "native_status": "BLOCKED_NOT_RUN",
        "product_change": False,
    }
    evidence_raw = (json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode()
    evidence_path = ROOT / "evidence" / "d08_pipeline_cost_host.json"
    evidence_path.write_bytes(evidence_raw)

    summary = {
        "study": manifest["study"],
        "runtime": manifest["runtime"],
        "fixture_count": len(fixture_rows),
        "benchmark_count": len(benchmark_rows),
        "fixture_hash_file_sha256": manifest["fixture_hash_file_sha256"],
        "manifest_sha256": digest(manifest_raw),
        "evidence_sha256": digest(evidence_raw),
        "aggregate_by_candidate_count": by_count,
        "all_graphs_equal": True,
        "all_colorings_equal": True,
        "all_full_pipelines_equal": True,
        "native_status": "BLOCKED_NOT_RUN",
        "product_change": False,
    }
    summary_path = ROOT / "evidence" / "d08_pipeline_cost_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

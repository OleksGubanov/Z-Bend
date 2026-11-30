from __future__ import annotations

import json
import platform
import statistics
import sys
import time

from research.d08_seam_certificate import has_unique_perfect_matching as kuhn
from research.d08_seam_certificate_peel import has_unique_perfect_matching_peel as peel


def build_graph(kind: str, islands: int, per_island: int):
    rows = [[] for _ in range(islands * per_island)]
    for island in range(islands):
        base = island * per_island
        for local in range(per_island):
            if kind == "unique_chain":
                rows[base + local] = (
                    [base + local]
                    if local == 0
                    else [base + local - 1, base + local]
                )
            elif kind == "ambiguous_cycle":
                rows[base + local] = [
                    base + local,
                    base + ((local + 1) % per_island),
                ]
            elif kind == "dense_ambiguous":
                rows[base + local] = list(range(base, base + per_island))
            else:
                raise ValueError(kind)
    return rows


def paired_case(kind: str, islands: int, per_island: int, *, loops: int, reps: int):
    graph = build_graph(kind, islands, per_island)
    kuhn_samples = []
    peel_samples = []
    ratios = []
    kuhn_result = peel_result = None

    kuhn(graph)
    peel(graph)
    for repetition in range(reps):
        functions = (kuhn, peel) if repetition % 2 == 0 else (peel, kuhn)
        measured = {}
        for function in functions:
            start = time.perf_counter_ns()
            result = None
            for _ in range(loops):
                result = function(graph)
            elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000 / loops
            measured[function.__name__] = (elapsed_ms, result)
        kuhn_ms, kuhn_result = measured["has_unique_perfect_matching"]
        peel_ms, peel_result = measured["has_unique_perfect_matching_peel"]
        if kuhn_result != peel_result:
            raise AssertionError((kind, islands, kuhn_result, peel_result))
        kuhn_samples.append(kuhn_ms)
        peel_samples.append(peel_ms)
        ratios.append(kuhn_ms / peel_ms)

    return {
        "graph": kind,
        "islands": islands,
        "vertices_per_side": islands * per_island,
        "edges": sum(len(row) for row in graph),
        "loops_per_sample": loops,
        "paired_repetitions": reps,
        "result": kuhn_result,
        "kuhn_median_ms_per_call": round(statistics.median(kuhn_samples), 6),
        "peel_median_ms_per_call": round(statistics.median(peel_samples), 6),
        "paired_speedup_median": round(statistics.median(ratios), 3),
        "paired_speedup_min": round(min(ratios), 3),
        "paired_speedup_max": round(max(ratios), 3),
    }


def main():
    results = []
    for kind in ("unique_chain", "ambiguous_cycle", "dense_ambiguous"):
        loops = 20 if kind == "dense_ambiguous" else 50
        for islands in (1, 4, 8, 16):
            results.append(
                paired_case(kind, islands, 16, loops=loops, reps=9)
            )
    print(json.dumps({
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cases": results,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

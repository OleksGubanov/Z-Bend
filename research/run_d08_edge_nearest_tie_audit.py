"""Deterministic host-only D08 nearest-edge tie audit."""
import json
import random
import time
from pathlib import Path

from research.d08_edge_nearest_tie_audit import (
    EPS32, f32, audit_nearest_ties, symmetric_parallel_fixture,
    crossing_fixture,
)

SEED = 2026120112


def run():
    start = time.perf_counter()
    rng = random.Random(SEED)
    totals = {
        "symmetric_parallel_exact_ties": 0,
        "symmetric_parallel_ambiguous_lineage": 0,
        "same_id_ties_stable": 0,
        "crossing_exact_ties": 0,
        "crossing_inherited_vs_unknown": 0,
        "crossing_same_id_still_ambiguous": 0,
        "unique_nearest_controls": 0,
        "unique_controls_ambiguous": 0,
    }
    examples = []
    offsets = [f32(EPS32 * (i + 1) / 2048.0) for i in range(1024)]
    for offset in offsets:
        a, b, segs = symmetric_parallel_fixture(offset)
        r = audit_nearest_ties(a, b, segs, (3, 11), cut_value=0.)
        totals["symmetric_parallel_exact_ties"] += len(r["nearest_indices"]) == 2
        totals["symmetric_parallel_ambiguous_lineage"] += r["ambiguous_lineage"]
        same = audit_nearest_ties(a, b, segs, (3, 3), cut_value=0.)
        totals["same_id_ties_stable"] += not same["ambiguous_lineage"]
        if len(examples) < 3:
            examples.append({"kind":"parallel","offset":offset,"nearest":r["nearest_indices"],"births":r["births"]})
    a, b, segs = crossing_fixture()
    for _ in range(1024):
        # Translate both segments by the same exact powers-of-two offset and
        # quantize each coordinate to binary32; preserve a shared crossing.
        x = f32(rng.uniform(-8, 8))
        y = f32(rng.uniform(-8, 8))
        shift = (x, y, f32(0.0))
        aa = tuple(f32(a[i] + shift[i]) for i in range(3))
        bb = tuple(f32(b[i] + shift[i]) for i in range(3))
        ss = tuple((tuple(f32(p[i] + shift[i]) for i in range(3)),
                    tuple(f32(q[i] + shift[i]) for i in range(3))) for p,q in segs)
        r = audit_nearest_ties(aa, bb, ss, (7, 13), cut_axis=2, cut_value=0.)
        totals["crossing_exact_ties"] += len(r["nearest_indices"]) == 2
        totals["crossing_inherited_vs_unknown"] += r["births"] == (-1, 7)
        same_id = audit_nearest_ties(aa, bb, ss, (7, 7), cut_axis=2, cut_value=0.)
        totals["crossing_same_id_still_ambiguous"] += same_id["ambiguous_lineage"] and same_id["births"] == (-1, 7)
        if len(examples) < 6:
            examples.append({"kind":"crossing","shift":shift,"nearest":r["nearest_indices"],"births":r["births"]})
    for _ in range(2048):
        # Unique-nearest controls: second predecessor is displaced well away.
        y = f32(rng.uniform(EPS32 * 8, EPS32 * 32))
        a = (0., 0., 0.); b = (1., 0., 0.)
        segs = (((0., 0., 0.), (1., 0., 0.)),
                ((0., y, 0.), (1., y, 0.)))
        r = audit_nearest_ties(a, b, segs, (4, 8), cut_value=0.)
        totals["unique_nearest_controls"] += len(r["nearest_indices"]) == 1
        totals["unique_controls_ambiguous"] += r["ambiguous_lineage"]
    elapsed = time.perf_counter() - start
    result = {
        "schema":"z-bend-d08-edge-nearest-tie-audit-v1",
        "baseline":{
            "commit":"367aacffa24b4267b82b87262c35d538a687687f",
            "source_blob":"1b972f313b8d2697274e28d194aad6d59c8f344c",
            "source_sha256":"6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
            "source_bytes":545888,
            "tag":"v0.1.0"
        },
        "runtime":{"python":"3.13.5","scope":"host-only exact binary32-input model","elapsed_seconds":elapsed},
        "fixtures":{"seed":SEED,"parallel_tie_cases":len(offsets),"crossing_tie_cases":1024,"unique_controls":2048,"total":4096},
        "results":totals,
        "examples":examples,
        "interpretation":[
            "The production graph samples one nearest predecessor EDGE index at the output-edge midpoint.",
            "Exact equal-distance predecessor edges can yield different inherited EDGE birth IDs when their IDs differ.",
            "A crossing tie can change the outcome from inherited ID to unknown (-1), even when both tied edges carry the same ID, because endpoint containment differs.",
            "This is a host mathematical counterexample to uniqueness, not evidence of Blender Sample Nearest tie ordering.",
            "The model does not reproduce Blender node-by-node FLOAT arithmetic, Boolean topology, or actual Sample Nearest tie resolution."
        ],
        "product_change":False,
        "native_gate":"NOT_RUN",
        "promotion":"PROHIBITED"
    }
    return result


if __name__ == "__main__":
    result = run()
    out = Path(__file__).resolve().parents[1] / "evidence" / "d08_edge_nearest_tie_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))

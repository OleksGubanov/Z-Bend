"""Run the host-only D08 binary32 birth arithmetic audit."""
from __future__ import annotations

import json
import platform
import sys
import time
from pathlib import Path

from research.d08_float32_birth_audit import run_audit

BASELINE = {
    "commit": "367aacffa24b4267b82b87262c35d538a687687f",
    "tag": "v0.1.0",
    "source_blob": "1b972f313b8d2697274e28d194aad6d59c8f344c",
    "source_sha256": "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
    "source_bytes": 545888,
}

if __name__ == "__main__":
    started = time.perf_counter()
    results = run_audit()
    elapsed = time.perf_counter() - started
    report = {
        "baseline": BASELINE,
        "runtime": {
            "python": sys.version,
            "platform": sys.platform,
            "machine": platform.machine(),
            "elapsed_seconds": round(elapsed, 6),
        },
        "scope": {
            "edge_fixtures": results["edge_fixtures"],
            "point_fixtures": results["point_fixtures"],
            "eps": 1e-6,
            "edge_seed": 20261201,
            "point_seed": 20261202,
            "scales": [1e-3, 1.0, 1e2, 1e4, 1e6, 1e7, 1e8],
            "predecessor_selection": "explicit fixed predecessor index; Sample Nearest is not modeled",
        },
        "results": {
            key: value for key, value in results.items()
            if key not in {"edge_confusion", "point_confusion", "improved_examples"}
        },
        "confusion": {
            "edge": results["edge_confusion"],
            "point": results["point_confusion"],
        },
        "examples": results["improved_examples"],
        "limitations": [
            "Host-only binary32 arithmetic model, not Blender 5.3 Geometry Nodes execution.",
            "The source node graph's exact floating-point evaluation order and Sample Nearest tie behavior are not independently confirmed.",
            "The exact64 oracle operates on coordinates after binary32 input representation; it is not the Blender runtime oracle.",
            "No product code, geometry, topology, UV, materials, normals, attributes, warnings or public sockets were changed or certified.",
            "Relative-residual arithmetic is an isolated hypothesis; its remaining false positives prohibit promotion."
        ],
    }
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("evidence/d08_float32_birth_audit.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["results"], indent=2, sort_keys=True))
    print(f"wrote {target}")

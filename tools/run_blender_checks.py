"""Fail-closed gate for Z-Bend's isolated diagnostics. stdlib only.
Does not claim product/visual acceptance; production generator/tests V01-V16
are not implemented. A non-5.3 executable never receives the probe script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "docs/diagnostics/z_bend_native_probes.py"
MARKER = "ZB_PROBE_REPORT "
SUITE = "ZB_NATIVE_PROBES_V2"
REQUIRED = frozenset(
    ["P03_quad_native_two_pass", "P04_ngon_native_modes",
     "P02_two_actual_repeat_cuts", "P05_source_lineage",
     "P01_bevel_capability", "P06_interface_capability"]
    + [f"P02_{kind}_{scale}_{placement}"
       for kind in ("cube", "open", "coplanar", "nonmanifold")
       for scale in ("0.001", "1", "100")
       for placement in ("rotation", "axis")]
)
# Mandatory diagnostic capabilities not yet implemented. No report (even all
# PASS on the limited checks) can authorize a product build or manual QA.
OPEN_CAPABILITIES = (
    "P01 full guide/equal-chord and semantic station acceptance",
    "P02 native arbitrary planes, multi-island scope/full partition",
    "P03 dynamic mirror correspondence and actual Alternate parity",
    "P04 arbitrary valid n-gon plan emission",
    "P05 repeated cuts and ambiguous/nonmanifold CORNER lineage",
    "P06 actual 41 public logical sockets, menu/visibility and Bundle roundtrip",
    "M04/M05 represented Mapping rank and final knots",
    "Complete generator beyond G3-01 and automated V01-V16 acceptance",
)


def version_from_output(text: str) -> tuple[int, int, int]:
    match = re.search(r"(?m)^Blender (\d+)\.(\d+)\.(\d+)(?:\b|$)", text)
    if not match:
        raise ValueError("cannot establish Blender version")
    result = tuple(map(int, match.groups()))
    if result[:2] != (5, 3):
        raise ValueError(f"Blender 5.3.x required; found {'.'.join(map(str, result))}")
    return result


def parse_report(text: str) -> dict:
    records = [line[len(MARKER):] for line in text.splitlines() if line.startswith(MARKER)]
    if len(records) != 1:
        raise ValueError(f"expected exactly one complete native report, found {len(records)}")
    report = json.loads(records[0], parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"nonfinite JSON: {x}")))
    if not isinstance(report, dict):
        raise ValueError("report is not an object")
    return report


def validate(report: dict, version: tuple[int, int, int], digest: str, returncode: int) -> list[str]:
    errors = []
    if version[:2] != (5, 3) or report.get("target") is not True or report.get("version") != list(version):
        errors.append("report version is not the same verified Blender 5.3.x")
    if report.get("schema") != 2 or report.get("suite") != SUITE:
        errors.append("wrong report schema/suite")
    if not isinstance(report.get("build_hash"), str) or report["build_hash"].strip().lower() in ("", "unknown", "none"):
        errors.append("missing build hash")
    if report.get("script_sha256") != digest:
        errors.append("report is not for this exact probe script")
    if returncode != 0:
        errors.append(f"Blender returned {returncode}")
    if report.get("cleanup_errors"):
        errors.append("cleanup errors")
    cases = report.get("cases")
    if not isinstance(cases, list) or any(not isinstance(c, dict) or not isinstance(c.get("case"), str) for c in cases):
        return errors + ["malformed case list"]
    counts = Counter(c["case"] for c in cases)
    if set(counts) != REQUIRED:
        errors.append(f"case set mismatch: missing={sorted(REQUIRED-set(counts))}, unexpected={sorted(set(counts)-REQUIRED)}")
    if any(n != 1 for n in counts.values()):
        errors.append("duplicate case IDs")
    for c in cases:
        if c.get("status") != "PASS":
            errors.append(f"{c['case']}: {c.get('status', 'MISSING_STATUS')}")
    return errors


def execute(blender: Path, out: Path, timeout: int = 600) -> int:
    out.mkdir(parents=True, exist_ok=True)
    # Prevent a stale successful result surviving a later failed invocation.
    for name in ("native_report.json", "gate.json", "blender.log"):
        (out / name).unlink(missing_ok=True)
    gate = {"scope": "isolated diagnostics; not product acceptance",
            "diagnostics_passed": False, "manual_qa_ready": False,
            "open_capabilities": list(OPEN_CAPABILITIES)}
    try:
        version_process = subprocess.run([str(blender), "--version"],
                                         capture_output=True, text=True, timeout=30, check=True)
        version = version_from_output(version_process.stdout)
        gate["version"] = list(version)
        digest = hashlib.sha256(PROBE.read_bytes()).hexdigest()
        gate["script_sha256"] = digest
        result = subprocess.run([str(blender), "--background", "--factory-startup",
                                 "--disable-autoexec", "--threads", "2",
                                 "--python-exit-code", "17", "--python", str(PROBE)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace", timeout=timeout)
        (out / "blender.log").write_text(result.stdout, encoding="utf-8")
        report = parse_report(result.stdout)
        (out / "native_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        gate["errors"] = validate(report, version, digest, result.returncode)
        gate["diagnostics_passed"] = not gate["errors"]
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        gate["errors"] = [f"{type(exc).__name__}: {exc}"]
        if isinstance(exc, subprocess.TimeoutExpired):
            data = exc.output or ""
            (out / "blender.log").write_text(data.decode("utf-8","replace") if isinstance(data,bytes) else data, encoding="utf-8")
    (out / "gate.json").write_text(json.dumps(gate, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps(gate, indent=2, ensure_ascii=False))
    # This is intentionally blocked until mandatory capabilities and product
    # automatic acceptance have actual executable tests. Never imply manual QA
    # readiness from isolated diagnostics, even if all their cases pass.
    return 0 if gate["manual_qa_ready"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True, type=Path, help="explicit path to Blender 5.3.x executable")
    parser.add_argument("--out", required=True, type=Path, help="dedicated evidence directory")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    if not args.blender.is_file():
        parser.error("--blender must name an existing file; no PATH fallback")
    return execute(args.blender.resolve(), args.out.resolve(), args.timeout)


if __name__ == "__main__":
    sys.exit(main())

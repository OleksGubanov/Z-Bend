#!/usr/bin/env python3
"""Validate evidence bookkeeping only; this is not a Blender/native gate."""
import json
from pathlib import Path

BASE = "367aacffa24b4267b82b87262c35d538a687687f"
SOURCE_SHA = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"
SOURCE_BLOB = "1b972f313b8d2697274e28d194aad6d59c8f344c"

def validate(data):
    errors = []
    b = data.get("baseline", {})
    if b.get("commit") != BASE or b.get("main_expected_commit") != BASE: errors.append("baseline/main drift")
    if b.get("tag") != "v0.1.0": errors.append("tag drift")
    if b.get("source_sha256") != SOURCE_SHA or b.get("source_git_blob") != SOURCE_BLOB or b.get("source_bytes") != 545888: errors.append("source identity drift")
    for k,v in data.get("product_immutability", {}).items():
        if v is not False: errors.append("immutability flag not false: "+k)
    h = data.get("historical_geometry", {})
    if h.get("planned_scopes") != 26: errors.append("geometry scope count drift")
    if h.get("initial") != "25 PASS / 1 FAIL from obsolete R42 editing oracle only": errors.append("initial geometry provenance drift")
    if h.get("test13_non_strict") != "11 OBSERVED_DEFECT; not PASS": errors.append("TEST13 observations incorrectly promoted")
    for branch in data.get("research_branches", []):
        if branch.get("behind") != 0 or len(branch.get("head", "")) != 40: errors.append("branch not anchored to baseline: "+branch.get("branch", "?"))
    for item in data.get("host_only_evidence", []):
        if "HOST:" not in item.get("result", ""): errors.append("missing HOST scope: "+item.get("id", "?"))
        scope = item.get("benchmark_scope", "")
        if any(x in scope.lower() for x in ("full modifier timing", "dirty modifier timing", "blender evaluation timing", "product timing")):
            errors.append("host benchmark overclaims native timing: "+item.get("id", "?"))
    n = data.get("native_gates", {})
    if n.get("binary_available_in_this_run") is not False: errors.append("pinned Blender availability mismatch")
    for k,v in n.items():
        if k not in ("required_binary","required_build","binary_available_in_this_run") and v not in ("NOT_RUN","NOT_CLAIMED"):
            errors.append("native gate must remain NOT_RUN/NOT_CLAIMED: "+k)
    if n.get("required_build") != "Blender 5.3.0 build 02f0899d78e3": errors.append("native build pin drift")
    owner = data.get("open_owner_decision", {})
    if owner.get("status") != "OPEN" or owner.get("product_behavior_changed") is not False: errors.append("unresolved seam policy was closed/implemented")
    for k,v in data.get("prohibitions", {}).items():
        if v is not True: errors.append("prohibition not active: "+k)
    return errors

def main():
    p = Path(__file__).resolve().parents[1] / "research" / "d08_gate_matrix.json"
    errors = validate(json.loads(p.read_text(encoding="utf-8")))
    if errors:
        for e in errors: print("FAIL:", e)
        return 1
    print("PASS: evidence bookkeeping consistent; native/product gates remain open")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

"""Bind the saved D08 source-object snapshot to all four paired probe reports."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from research.d08_input_snapshot_contract import InputSnapshotError, validate_input_snapshot_file

PROFILES = ("slice", "planar_support")
STAGES = ("boolean", "post_cleanup")
INPUT_SNAPSHOT_FILE = "input_object.snapshot.json"

class PairInputAuditError(ValueError):
    """The four reports do not bind to one saved original input snapshot."""

def _read_json(path: Path) -> dict:
    if path.is_symlink() or not path.is_file():
        raise PairInputAuditError(f"missing or unsafe JSON artifact: {path.name}")
    def reject(value):
        raise PairInputAuditError(f"non-standard JSON constant: {value}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"), parse_constant=reject)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PairInputAuditError(f"invalid JSON artifact: {path.name}") from exc
    if not isinstance(value, dict):
        raise PairInputAuditError(f"JSON object required: {path.name}")
    return value

def _sha(value, label):
    if not isinstance(value, str) or len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
        raise PairInputAuditError(f"invalid SHA-256: {label}")
    return value

def verify_input_snapshot_binding(out_dir: Path) -> dict:
    root = Path(out_dir)
    if root.is_symlink() or not root.is_dir():
        raise PairInputAuditError("evidence directory missing or unsafe")
    summary = _read_json(root / "pair_summary.json")
    if summary.get("input_object_snapshot_file") != INPUT_SNAPSHOT_FILE:
        raise PairInputAuditError("pair summary does not name the fixed input snapshot")
    expected_file_sha = _sha(summary.get("input_object_snapshot_file_sha256"), "input snapshot file")
    expected_snapshot_sha = _sha(summary.get("input_object_snapshot_sha256"), "input snapshot content")
    snapshot_path = root / INPUT_SNAPSHOT_FILE
    try:
        snapshot = validate_input_snapshot_file(
            snapshot_path,
            expected_file_sha256=expected_file_sha,
            expected_snapshot_sha256=expected_snapshot_sha,
        )
    except InputSnapshotError as exc:
        raise PairInputAuditError(str(exc)) from exc
    checked = 0
    for profile in PROFILES:
        for stage in STAGES:
            report_path = root / f"{profile}__{stage}.report.json"
            report = _read_json(report_path)
            expected = {
                "input_object_snapshot_file": INPUT_SNAPSHOT_FILE,
                "input_object_snapshot_file_sha256": expected_file_sha,
                "input_object_snapshot_sha256": expected_snapshot_sha,
                "profile": profile,
                "stage": stage,
            }
            for key, value in expected.items():
                if report.get(key) != value:
                    raise PairInputAuditError(f"{report_path.name} mismatch: {key}")
            checked += 1
    if checked != 4:
        raise PairInputAuditError("exactly four paired reports must bind to the input snapshot")
    return {
        "input_object_snapshot_file": INPUT_SNAPSHOT_FILE,
        "input_object_snapshot_file_sha256": expected_file_sha,
        "input_object_snapshot_sha256": expected_snapshot_sha,
        "input_hash_scope": "recomputed_from_saved_input_snapshot_file",
        "input_snapshot_counts": snapshot["counts"],
        "input_snapshot_attribute_count": snapshot["attribute_count"],
        "input_snapshot_uv_layer_count": snapshot["uv_layer_count"],
        "input_snapshot_material_slot_count": snapshot["material_slot_count"],
        "input_snapshot_matrix_world_captured": snapshot["has_matrix_world"],
        "reports_bound": checked,
    }

def verify(manifest_path, out_dir, source_path, blend_path):
    binding = verify_input_snapshot_binding(out_dir)
    from research import d08_pair_artifact_audit as pair_audit
    result = pair_audit.verify(manifest_path, out_dir, source_path, blend_path)
    if result.get("input_object_snapshot_sha256") != binding["input_object_snapshot_sha256"]:
        raise PairInputAuditError("legacy pair audit and saved input snapshot disagree")
    result.update(binding)
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify D08 paired artifacts including the saved original input mesh")
    for name in ("manifest", "out-dir", "source", "blend"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    result = verify(args.manifest, args.out_dir, args.source, args.blend)
    output = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.report:
        args.report.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (PairInputAuditError, InputSnapshotError, OSError, ValueError) as exc:
        print(f"D08_PAIR_INPUT_AUDIT_FAIL: {exc}")
        raise SystemExit(17)

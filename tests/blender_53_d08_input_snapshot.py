"""Read-only capture of the original input mesh shared by four D08 probes."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from research.d08_blender53_native_witness import WitnessConfig, WitnessError, snapshot_mesh
from research.d08_birth_pair_contract import BASELINE_COMMIT, BASELINE_SOURCE_SHA256, BLENDER_BUILD, PairContractError, validate_manifest

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def main(argv=None):
    try: import bpy
    except Exception as e: raise WitnessError("run inside Blender Python") from e
    p = argparse.ArgumentParser(); p.add_argument("--manifest", required=True, type=Path); p.add_argument("--source", required=True, type=Path); p.add_argument("--out", required=True, type=Path)
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else argv)
    raw = getattr(bpy.app, "build_hash", b""); build = raw.decode("ascii", "replace") if isinstance(raw, bytes) else str(raw)
    if tuple(bpy.app.version[:3]) != (5, 3, 0) or BLENDER_BUILD not in build: raise WitnessError(f"wrong Blender runtime: {bpy.app.version_string}, {build}")
    if args.source.is_symlink() or not args.source.is_file() or sha(args.source) != BASELINE_SOURCE_SHA256: raise WitnessError("source is not exact frozen 0.1.0 z_bend.py")
    if args.manifest.is_symlink() or not args.manifest.is_file(): raise PairContractError("fixture manifest missing/unsafe")
    mb = args.manifest.read_bytes(); norm = validate_manifest(json.loads(mb.decode("utf-8")))
    blend = Path(bpy.data.filepath)
    if blend.is_symlink() or not blend.is_file(): raise WitnessError("save the probe .blend before capture")
    args.out.mkdir(parents=True, exist_ok=True); sp = args.out / "input_object.snapshot.json"; rp = args.out / "input_object.report.json"
    if sp.exists() or sp.is_symlink() or rp.exists() or rp.is_symlink(): raise WitnessError("refuse to overwrite input snapshot evidence")
    seen, records, snapshot, digest = set(), [], None, None
    for probe in norm["probes"]:
        obj = bpy.data.objects.get(probe["object"])
        if obj is None or obj.type != "MESH" or obj.as_pointer() in seen: raise WitnessError(f"missing/non-unique mesh object: {probe['object']}")
        seen.add(obj.as_pointer())
        if len(obj.modifiers) != 1 or obj.modifiers[0].type != "NODES" or obj.modifiers[0].name != probe["modifier"]: raise WitnessError("modifier type/name mismatch")
        current = snapshot_mesh(obj.data, config=WitnessConfig(), matrix_world=obj.matrix_world); current_sha = current["snapshot_sha256"]
        if digest is None: snapshot, digest = current, current_sha
        elif current_sha != digest: raise WitnessError("four probe objects do not share identical original mesh + transform snapshots")
        records.append({"object": probe["object"], "modifier": probe["modifier"], "snapshot_sha256": current_sha, "counts": current["counts"]})
    if snapshot is None or len(records) != 4: raise WitnessError("exactly four input snapshots required")
    sp.write_text(json.dumps(snapshot, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    report = {"schema_version": 1, "baseline_commit": BASELINE_COMMIT, "baseline_source_sha256": BASELINE_SOURCE_SHA256, "fixture_id": norm["fixture_id"], "fixture_manifest_sha256": hashlib.sha256(mb).hexdigest(), "blend_sha256": sha(blend), "runtime": {"version": bpy.app.version_string, "build_hash": build}, "snapshot_file": sp.name, "input_object_snapshot_sha256": digest, "input_snapshot_file_sha256": sha(sp), "object_count": 4, "objects": records, "status": "INPUT_SNAPSHOT_CAPTURED", "scope": "ORIGINAL_MESH_AND_OBJECT_TRANSFORM_BEFORE_PROBE_MODIFIER"}
    rp.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return 0
if __name__ == "__main__":
    try: raise SystemExit(main())
    except (WitnessError, PairContractError, OSError, ValueError) as e: print(f"D08_INPUT_SNAPSHOT_FAIL: {e}", file=sys.stderr); raise SystemExit(17)

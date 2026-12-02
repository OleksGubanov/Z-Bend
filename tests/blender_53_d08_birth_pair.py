"""Four-object D08 Boolean/post-cleanup probe runner for exact Blender 5.3.0.

The .blend must contain four separate mesh objects with the same original
mesh datablock/content. Each object's final Geometry Nodes modifier must
expose exactly the named stage. This runner only evaluates and serializes;
it does not edit node trees, modifiers, meshes, or source objects.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.d08_blender53_native_witness import (
    WitnessConfig, WitnessError, capture_evaluated_object, snapshot_mesh,
)
from research.d08_birth_profile_bridge import (
    BirthProfileError, build_birth_probe_report, resolve_profile, witness_config_kwargs,
)
from research.d08_birth_pair_contract import (
    BASELINE_COMMIT, BASELINE_SOURCE_SHA256, BLENDER_BUILD, BLENDER_VERSION,
    PairContractError, build_pair_summary, validate_manifest,
)
from research.d08_input_snapshot_contract import snapshot_file_bytes


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_args(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else (argv or ()))


def main(argv=None):
    try:
        import bpy  # type: ignore
    except Exception as exc:
        raise WitnessError("this runner must execute inside Blender Python") from exc
    args = parse_args(argv)
    raw_hash = getattr(bpy.app, "build_hash", b"")
    build_hash = raw_hash.decode("ascii", "replace") if isinstance(raw_hash, bytes) else str(raw_hash)
    if tuple(bpy.app.version[:3]) != (5, 3, 0) or BLENDER_BUILD not in build_hash:
        raise WitnessError(f"wrong Blender runtime: {bpy.app.version_string}, build={build_hash!r}")
    if not args.source.is_file() or file_sha256(args.source) != BASELINE_SOURCE_SHA256:
        raise WitnessError("source file is not the exact frozen 0.1.0 z_bend.py")
    if not args.manifest.is_file():
        raise PairContractError("fixture manifest does not exist")
    manifest_bytes = args.manifest.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    normalized = validate_manifest(manifest)
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    blend_path = Path(bpy.data.filepath)
    if not blend_path.is_file():
        raise WitnessError("probe .blend must be saved before evidence capture")
    blend_sha = file_sha256(blend_path)
    runtime = {"version": bpy.app.version_string, "build_hash": build_hash}
    depsgraph = bpy.context.evaluated_depsgraph_get()
    seen_objects = set()
    reports = []
    input_object_snapshot_sha256 = None
    input_snapshot_bytes = None
    input_snapshot_file_sha256 = None
    args.out.mkdir(parents=True, exist_ok=True)
    if any(args.out.iterdir()):
        raise WitnessError("output directory must be empty; use a fresh evidence directory")

    for probe in normalized["probes"]:
        obj = bpy.data.objects.get(probe["object"])
        if obj is None or getattr(obj, "type", None) != "MESH":
            raise WitnessError(f"probe mesh object {probe['object']!r} is missing")
        pointer = obj.as_pointer()
        if pointer in seen_objects:
            raise WitnessError("all four probes must use separate Blender objects")
        seen_objects.add(pointer)
        if len(obj.modifiers) != 1:
            raise WitnessError("each probe object must contain exactly one Geometry Nodes modifier")
        source_snapshot = snapshot_mesh(obj.data, config=WitnessConfig(), matrix_world=obj.matrix_world)
        this_input_sha = source_snapshot["snapshot_sha256"]
        if input_object_snapshot_sha256 is None:
            input_object_snapshot_sha256 = this_input_sha
            input_snapshot_bytes = snapshot_file_bytes(source_snapshot)
            input_snapshot_file_sha256 = hashlib.sha256(input_snapshot_bytes).hexdigest()
        elif this_input_sha != input_object_snapshot_sha256:
            raise WitnessError("probe objects do not share identical original mesh data and object transform")
        profile = resolve_profile(probe["profile"])
        config = WitnessConfig(**witness_config_kwargs(profile))
        snapshot = capture_evaluated_object(obj, depsgraph, config, probe["modifier"])
        report = {
            "schema_version": 1,
            "baseline_commit": BASELINE_COMMIT,
            "baseline_source_sha256": BASELINE_SOURCE_SHA256,
            "fixture_id": normalized["fixture_id"],
            "fixture_manifest_sha256": manifest_sha,
            "blend_sha256": blend_sha,
            "input_object_snapshot_sha256": input_object_snapshot_sha256,
            "input_object_snapshot_file": "input_object.snapshot.json",
            "input_object_snapshot_file_sha256": input_snapshot_file_sha256,
            "runtime": runtime,
            "object": probe["object"],
            "modifier": probe["modifier"],
            **build_birth_probe_report(snapshot, profile, probe["stage"]),
        }
        snapshot_path = args.out / f"{probe['profile']}__{probe['stage']}.snapshot.json"
        report_path = args.out / f"{probe['profile']}__{probe['stage']}.report.json"
        report["snapshot_file"] = snapshot_path.name
        snapshot_path.write_text(json.dumps(snapshot, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        report_path.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        reports.append(report)

    if input_snapshot_bytes is None or input_snapshot_file_sha256 is None:
        raise WitnessError("no original input snapshot was captured")
    input_snapshot_path = args.out / "input_object.snapshot.json"
    input_snapshot_path.write_bytes(input_snapshot_bytes)

    summary = build_pair_summary(
        normalized, reports, manifest_sha256=manifest_sha,
        blend_sha256=blend_sha, input_object_snapshot_sha256=input_object_snapshot_sha256,
    )
    summary["input_object_snapshot_file"] = "input_object.snapshot.json"
    summary["input_object_snapshot_file_sha256"] = input_snapshot_file_sha256
    summary["runtime"] = runtime
    summary["probe_blend_path"] = str(blend_path)
    summary["source_path"] = str(args.source)
    (args.out / "pair_summary.json").write_text(
        json.dumps(summary, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (WitnessError, BirthProfileError, PairContractError, OSError, ValueError) as exc:
        print(f"D08_BIRTH_PAIR_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(17)

"""Strict Blender 5.3.0 runner for one isolated D08 birth-stage probe.

Run twice per profile: once with --stage boolean and once with --stage
post_cleanup, using separate probe objects that expose the requested stage as
the final Geometry Nodes modifier output. This runner never rewires nodes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.d08_blender53_native_witness import WitnessConfig, capture_evaluated_object, WitnessError
from research.d08_birth_profile_bridge import BirthProfileError, build_birth_probe_report, resolve_profile, witness_config_kwargs


def main(argv=None):
    try:
        import bpy  # type: ignore
    except Exception as exc:
        raise WitnessError("this runner must execute inside Blender Python") from exc
    parser = argparse.ArgumentParser()
    parser.add_argument("--object", required=True)
    parser.add_argument("--modifier", required=True)
    parser.add_argument("--profile", choices=("slice", "planar_support"), required=True)
    parser.add_argument("--stage", choices=("boolean", "post_cleanup"), required=True)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else (argv or ()))

    raw_hash = getattr(bpy.app, "build_hash", b"")
    build_hash = raw_hash.decode("ascii", "replace") if isinstance(raw_hash, bytes) else str(raw_hash)
    if tuple(bpy.app.version[:3]) != (5, 3, 0) or "02f0899d78e3" not in build_hash:
        raise WitnessError(f"wrong Blender runtime: {bpy.app.version_string}, build={build_hash!r}")
    obj = bpy.data.objects.get(args.object)
    if obj is None:
        raise WitnessError(f"probe object {args.object!r} not found")
    profile = resolve_profile(args.profile)
    config = WitnessConfig(**witness_config_kwargs(profile))
    snapshot = capture_evaluated_object(
        obj, bpy.context.evaluated_depsgraph_get(), config, args.modifier
    )
    report = {
        "runtime": {"version": bpy.app.version_string, "build_hash": build_hash},
        "object": args.object,
        "modifier": args.modifier,
        **build_birth_probe_report(snapshot, profile, args.stage),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (WitnessError, BirthProfileError) as exc:
        print(f"D08_BIRTH_PROBE_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(17)

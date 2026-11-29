"""Check public anchors and actual circular stations near a half-turn in Blender 5.3.0."""
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import sys
import traceback

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend


def local_point(x, y, axis, invert):
    if invert:
        x = -x
    return {"X": (0., y, x), "Y": (x, 0., y), "Z": (x, y, 0.)}[axis]


def circular_guide(angle, axis, invert, segments):
    """Sample the analytic circle from its tangent at A, independent of GN."""
    if angle == 0:
        return [local_point(x, 0., axis, invert) for x in (0., 1.5, 3.75)]
    sweep = abs(angle)
    radius = .5 / math.tan(sweep / 2)
    points = [(0., 0.)]
    for k in range(segments + 1):
        at = sweep * k / segments
        points.append((1. + radius * math.sin(at),
                       math.copysign(radius * 2 * math.sin(at / 2) ** 2, angle)))
    points.append((1.5 + 2.25 * math.cos(angle), 2.25 * math.sin(angle)))
    return [local_point(x, y, axis, invert) for x, y in points]


def main(path):
    assert tuple(bpy.app.version) == (5, 3, 0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source, setup = qa.MODELS["wall_3m"]
    mesh = qa.source_mesh(qa.ASSETS / source, setup)
    obj = bpy.data.objects.new("Angle limits", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mod, build = z_bend.generate(obj)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])

    def settings(**values):
        for key, value in values.items():
            getattr(mod.properties.inputs, ids[key]).value = value

    def output(name):
        settings(preview=name)
        return qa.evaluated(obj)

    src = qa.snapshot(mesh)
    rows = []
    segments = 5
    settings(length=(1.5, 2.25), setback=(.5, .5), segments=segments, profile=.5)
    for axis, invert, degrees in product(("X", "Y", "Z"), (False, True),
                                          (-180, -179.9, -179, 0, 179, 179.9, 180)):
        angle = math.radians(degrees)
        settings(axis=axis, invert=invert, angle=angle, origin_anchor="Start")
        result = output("Result")
        warnings = sorted(w.message for w in mod.node_warnings)
        guide = output("Bent Guide")
        row = dict(axis=axis, invert=invert, degrees=degrees, warnings=warnings,
                   result_faces=len(result["faces"]), guide_points=len(guide["vertices"]))
        try:
            if abs(degrees) == 180:
                assert result["marker"] and any(w.startswith("Bend sections could not be calculated.") for w in warnings), warnings
                for mode in ("Start", "Middle", "End", "Corner"):
                    settings(origin_anchor=mode)
                    assert output("Result") == src, "A singular section changed the source"
                row["outcome"] = "visible_source"
            else:
                qa.payload_valid(src, result)
                points = guide["vertices"]
                expected = circular_guide(angle, axis, invert, segments)
                assert not guide["marker"] and len(points) == len(expected), (len(points), len(expected))
                row["max_station_error"] = max(math.dist(p, q) for p, q in zip(points, expected))
                assert row["max_station_error"] < 2e-6, row["max_station_error"]
                if angle:
                    chords = [math.dist(a, b) for a, b in zip(points[1:-2], points[2:-1])]
                    row["world_chord_range"] = [min(chords), max(chords)]
                mid = Vector(expected[1]) if angle == 0 else qa.polyline_middle(expected)
                anchors = {"Start": (0., 0., 0.), "Middle": mid, "End": expected[-1],
                           "Corner": local_point(1.5, 0., axis, invert)}
                errors = []
                for mode, delta in anchors.items():
                    settings(origin_anchor=mode)
                    errors.append(qa.translated(result, output("Result"), Vector(delta)))
                    errors.append(qa.translated(guide, output("Bent Guide"), Vector(delta)))
                row["max_anchor_error"] = max(errors)
                assert max(errors) < 3e-5, errors
                row["outcome"] = "evaluated_bend"
            assert qa.snapshot(mesh) == src, "Authored source changed"
            row["status"] = "PASS"
        except Exception:
            row.update(status="FAIL", error=traceback.format_exc(limit=3))
        rows.append(row)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(generator_sha256=sha256((ROOT / "z_bend.py").read_bytes()).hexdigest(),
                                    asset=source, asset_sha256=sha256((qa.ASSETS/source).read_bytes()).hexdigest(),
                                    version=list(bpy.app.version), build=bpy.app.build_hash.decode(),
                                    cases=rows), indent=2) + "\n")
    if any(row["status"] == "FAIL" for row in rows):
        raise RuntimeError("Unexpected angle-limit result, see JSON")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]))

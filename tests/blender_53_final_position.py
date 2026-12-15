"""Test final placement independently of Straight Margins on Blender 5.3.0."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend

ZERO = (0., 0., 0.)
OFFSET = (.125, -.375, .625)
EPS = 3e-5


def main(path):
    assert tuple(bpy.app.version) == (5, 3, 0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    file, setup = qa.MODELS["wall_3m"]
    mesh = qa.source_mesh(qa.ASSETS / file, setup)
    obj = bpy.data.objects.new("Final placement on a wall", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (4., -2., 1.)
    obj.rotation_euler.z = .4
    bpy.context.view_layer.update()
    matrix = obj.matrix_world.copy()
    mod, build = z_bend.generate(obj)
    assert not build["errors"], build["errors"]
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    rows = []
    source = qa.snapshot(mesh)

    def settings(**values):
        for key, value in values.items():
            getattr(mod.properties.inputs, ids[key]).value = value

    def result(kind):
        settings(preview=kind)
        return qa.evaluated(obj)

    def record(case, **observations):
        rows.append(dict(case=case, **observations))

    settings(segments=8, length=(1.5, 0.), setback=(.5, 0.))
    for axis in ("X", "Y", "Z"):
        for invert in (False, True):
            direction = -1 if invert else 1
            settings(axis=axis, invert=invert, angle=direction * math.pi/2,
                     origin_anchor="Start", anchor_offset=ZERO, margins=(0., 0.))
            base = result("Bent Guide")["vertices"]
            assert len(base) == 11
            corner = Vector((0., 0., 1.) if axis == "X" else (1., 0., 0.)) * (direction * 1.5)
            anchors = dict(Start=Vector(base[0]), Middle=qa.polyline_middle(base),
                           End=Vector(base[-1]), Corner=corner)
            for side, margins, fixed in (("start", (1.21, 0.), -1), ("end", (0., 1.21), 0)):
                settings(margins=margins, origin_anchor="Start", anchor_offset=ZERO)
                guide = result("Bent Guide")
                surface = result("Result")
                qa.payload_valid(source, surface)
                assert not mod.node_warnings, [w.message for w in mod.node_warnings]
                fixed_error = math.dist(guide["vertices"][fixed], base[fixed])
                assert fixed_error < EPS and len(guide["vertices"]) < len(base)
                for mode, point in anchors.items():
                    settings(origin_anchor=mode, anchor_offset=OFFSET)
                    expected = point - Vector(OFFSET)
                    guide_error = qa.translated(guide, result("Bent Guide"), expected)
                    mesh_error = qa.translated(surface, result("Result"), expected)
                    assert max(guide_error, mesh_error) < EPS, (axis, side, mode, guide_error, mesh_error)
                    assert obj.matrix_world == matrix
                    record(f"{axis}/{direction}/{side}/{mode}", guide_error=guide_error,
                           mesh_error=mesh_error, fixed_endpoint_error=fixed_error)

    # Screenshot settings on a derivative of Kenney's slab, including custom bounds and Freeze.
    settings(axis="Z", invert=False, angle=math.pi/2, curve_depth=.1, freeze=(1., 1.),
             bounds_mode="Custom", bounds_min=(-1.5,-1.,-1.2), bounds_max=(1.5,.1,0.),
             origin_anchor="Start", anchor_offset=ZERO, margins=(0.,0.))
    base = result("Bent Guide")["vertices"]
    for amount, count in ((0.,11), (1.18,10), (1.21,9), (1.5,6)):
        settings(margins=(amount, 0.))
        wire = result("Bent Guide")["vertices"]
        error = math.dist(wire[-1], base[-1])
        assert len(wire) == count and error < EPS, (amount, wire)
        record(f"screenshot/{amount}", stations=count, start=wire[0], end=wire[-1], fixed_endpoint_error=error)

    # Read the marker instance centers independently of the wire mesh.
    settings(origin_anchor="Middle", anchor_offset=OFFSET)
    wire = result("Bent Guide")["vertices"]
    probe = bpy.data.node_groups.new("Read preview markers", "GeometryNodeTree")
    for direction in ("INPUT", "OUTPUT"):
        probe.interface.new_socket(name="Geometry", in_out=direction, socket_type="NodeSocketGeometry")
    source_node = probe.nodes.new("NodeGroupInput")
    sink = probe.nodes.new("NodeGroupOutput")
    parts = probe.nodes.new("GeometryNodeSeparateComponents")
    convert = probe.nodes.new("GeometryNodePointsToVertices")
    probe.links.new(source_node.outputs["Geometry"], parts.inputs["Geometry"])
    centers = probe.nodes.new("GeometryNodeInstancesToPoints")
    probe.links.new(parts.outputs["Instances"], centers.inputs["Instances"])
    probe.links.new(centers.outputs["Points"], convert.inputs["Points"])
    probe.links.new(convert.outputs["Mesh"], sink.inputs["Geometry"])
    read_points = obj.modifiers.new("Read markers", "NODES")
    read_points.node_group = probe
    markers = qa.evaluated(obj)["vertices"]
    obj.modifiers.remove(read_points)
    bpy.data.node_groups.remove(probe)
    assert markers == wire, (markers, wire)
    record("placed_preview_markers", points=len(markers))

    # Deliberately separate a selected wall from an excluded quad.
    fixture = bpy.data.meshes.new("Two marked faces")
    fixture.from_pydata([(-1.5,0,0),(1.5,0,0),(1.5,0,1),(-1.5,0,1),
                         (5,1,0),(6,1,0),(6,1,1),(5,1,1)], [], [(0,1,2,3),(4,5,6,7)])
    flag = fixture.attributes.new("Bend face", "BOOLEAN", "FACE")
    flag.data.foreach_set("value", [True, False])
    fixture.update()
    obj.data = fixture
    mask = getattr(mod.properties.inputs, ids["selective"])
    mask.type = "ATTRIBUTE"
    mask.attribute_name = flag.name
    settings(margins=(0.,0.), bounds_mode="Auto", freeze=(0.,0.), curve_depth=0.,
             triangulate=True, tri_method="Symmetric Alternate", origin_anchor="Start", anchor_offset=ZERO)
    unplaced = result("Result")
    assert (6.,1.,1.) in unplaced["vertices"]
    assert len(unplaced["faces"]) > 2 and not mod.node_warnings
    assert sum(len(face) == 4 for face in unplaced["faces"]) == 1
    settings(origin_anchor="Corner", anchor_offset=OFFSET)
    placed = result("Result")
    assert placed["faces"] == unplaced["faces"] and placed["edges"] == unplaced["edges"]
    assert placed["uv"] == unplaced["uv"] and placed["materials"] == unplaced["materials"]
    excluded = [k for k, v in enumerate(unplaced["vertices"]) if v[0] >= 5.]
    selected = [k for k in range(len(unplaced["vertices"])) if k not in excluded]
    assert len(excluded) == 4 and selected
    assert all(placed["vertices"][k] == unplaced["vertices"][k] for k in excluded)
    delta = Vector((1.5,0.,0.)) - Vector(OFFSET)
    mixed_error = max((Vector(unplaced["vertices"][k]) - Vector(placed["vertices"][k]) - delta).length for k in selected)
    assert mixed_error < EPS
    record("mixed_selective/selected_only", mesh_error=mixed_error, bypass_error=0., faces=len(unplaced["faces"]))
    mask.type = "VALUE"
    settings(selective=False)
    raw = qa.snapshot(fixture)
    assert result("Result") == raw
    record("all_false/raw", vertices=len(raw["vertices"]))
    settings(selective=True, angle=math.pi)
    assert result("Result") == raw and mod.node_warnings
    record("invalid_halfturn/Result", warnings=[w.message for w in mod.node_warnings])
    # The section table fails at 180 degrees, but its guide is still defined.
    # Zero arm lengths explicitly invalidate the guide itself.
    settings(angle=math.pi/2, length=(0.,0.))
    assert result("Bent Guide") == raw and mod.node_warnings
    record("invalid_guide/Bent Guide", warnings=[w.message for w in mod.node_warnings])
    assert qa.snapshot(mesh) == source and obj.matrix_world == matrix
    report = dict(version=list(bpy.app.version), build=bpy.app.build_hash.decode(), origin_asset=file,
                  generator_sha256=sha256((ROOT / "z_bend.py").read_bytes()).hexdigest(), cases=rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(f"ZB_FINAL_POSITION {len(rows)} PASS", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

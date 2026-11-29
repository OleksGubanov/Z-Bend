"""Check the public support/triangulation controls and Blender's saved modifier error panel."""
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend as z


def settings(mod, **values):
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    for key, value in values.items():
        getattr(mod.properties.inputs, ids[key]).value = value


def disconnect(tree, node_label, socket_name):
    node = next(node for node in tree.nodes if node.label == node_label)
    socket = node.inputs[socket_name]
    link, = socket.links
    original = link.from_socket
    tree.links.remove(link)
    socket.default_value = False
    return lambda: tree.links.new(original, socket)


def check(obj, report, name, expected):
    out = qa.evaluated(obj)
    mod = obj.modifiers[0]
    warnings = sorted((w.type, w.message) for w in mod.node_warnings)
    assert len(warnings) == len(expected), (name, warnings)
    for kind, text in expected:
        assert any(w == kind and msg.startswith(text) for w, msg in warnings), (name, warnings)
    assert out["vertices"] and mod.open_warnings_panel
    assert not mod.show_manage_panel and not mod.node_group.show_modifier_manage_panel
    report[name] = dict(warnings=warnings, mesh=qa.summary(out))
    return out


def folded_polygon():
    # A folded Y-wall face in working coordinates, given a sloped height so a
    # wrong interpolation cannot pass by returning a constant Z.
    corners = [(.9263, 1.5), (.9792, .4225), (1.0354, .3219), (.8035, 1.4879)]
    height = lambda x, y: .15 + .07*x - .11*y
    points = [(x, y, height(x, y)) for x, y in corners]
    mesh = bpy.data.meshes.new("Folded quad")
    mesh.from_pydata(points, [], [(0, 1, 2, 3)])
    mesh.update()
    reference = mesh.attributes.new(z.TRI_SOURCE, "FLOAT_VECTOR", "CORNER")
    for loop, sx in zip(mesh.loops, (-.422, -.422, -.317, -.317)):
        x, y, h = points[loop.vertex_index]
        reference.data[loop.index].vector = (sx, y, h)
    uv = mesh.uv_layers.new(name="Fold UV")
    for loop in mesh.loops:
        uv.data[loop.index].uv = corners[loop.vertex_index]
    mesh.materials.append(bpy.data.materials.new("Fold material"))
    obj = bpy.data.objects.new("Fold probe", mesh)
    bpy.context.scene.collection.objects.link(obj)
    g, inputs, output = z.stage(bpy, "Fold probe", (("geo", "Mesh", "GEO"),), (("res", "Result", "GEO"),))
    row = g.node("One plane", "GeometryNodeMeshLine")
    g.wire(row, Count=1)
    plane = (.98, .0, .0)
    normal = (1., 0., 0.)
    rows = z.store_point(g, "Plane point", g.output(row, "Mesh"), z.SUPPORT_P, "FLOAT_VECTOR", plane)
    rows = z.store_point(g, "Plane normal", rows, z.SUPPORT_N, "FLOAT_VECTOR", normal)
    cutter = z.build_axis_cut(bpy, planar=True)
    repeat = z.build_planar_support_repeat(bpy, cutter)
    result = g.call("Support", repeat, geo=inputs["geo"], planes=rows, valid_in=True)
    g.put(g.ins(output, "res"), result["mesh"])
    for group in (cutter, repeat, g):
        group.finish()
    obj.modifiers.new("Physical cut", "NODES").node_group = g.tree
    out = qa.evaluated(obj)
    expected = points[:]
    for a, b in zip(points, points[1:]+points[:1]):
        if (a[0]-plane[0])*(b[0]-plane[0]) < 0:
            t = (plane[0]-a[0])/(b[0]-a[0])
            expected.append(tuple(u + t*(v-u) for u, v in zip(a, b)))
    assert len(out["vertices"]) == len(expected) == 6
    assert sorted(map(len, out["faces"])) == [3, 5], out["faces"]
    err = max(min(math.dist(p, q) for q in out["vertices"]) for p in expected)
    assert err < 2e-5, (err, expected, out["vertices"])
    indices = [i for f in out["faces"] for i in f]
    uv_error = max(math.dist(out["vertices"][i][:2], uv) for i, uv in zip(indices, out["uv"]["Fold UV"]))
    assert uv_error < 2e-5, uv_error
    assert set(out["materials"]) == {"Fold material"}
    return dict(max_position_error=err, max_uv_error=uv_error, mesh=qa.summary(out))


def collapsed_face(obj, mod, report):
    # This polygon lies entirely on a straight shoulder. Native triangulation
    # emits n-2 faces, all with zero area. No internal link is overridden.
    old = obj.data
    settings(mod, support_start=False, support_end=False, triangulate=False)
    shoulder = [(-1.49, 0., 0.), (-1.4, 0., 0.), (-1.3, 0., 0.), (-1.2, 0., 0.), (-1.1, 0., 0.)]
    wall = [(-1.5, 0., 1.), (1.5, 0., 1.), (1.5, .3, 1.), (-1.5, .3, 1.)]
    for count in (5, 3):
        mesh = bpy.data.meshes.new("Collinear shoulder")
        mesh.from_pydata(shoulder[:count] + wall, [], [tuple(range(count)), tuple(range(count, count+4))])
        mesh.update()
        obj.data = mesh
        settings(mod, triangulate=False)
        before = qa.evaluated(obj)
        assert any(len(f) == count for f in before["faces"])
        for method in ("Beauty", "Symmetric", "Symmetric Alternate"):
            settings(mod, triangulate=True, tri_method=method)
            expected = [("ERROR", "Requested triangulation skipped.")] if count == 5 else []
            out = check(obj, report, f"real/collinear_{count}/{method}", expected)
            if count == 5:
                assert out == before
            else:
                assert len(out["faces"]) == sum(len(face)-2 for face in before["faces"])
                assert all(len(face) == 3 for face in out["faces"])
    obj.data = old


def main(destination, screenshot):
    assert bpy.app.version == (5, 3, 0)
    if not screenshot:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    data = qa.source_mesh(qa.ASSETS / qa.MODELS["window_frame"][0], "as_authored")
    obj = bpy.data.objects.new("Z-Bend QA window frame", data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mod, build = z.generate(obj)
    assert not build["errors"], build["errors"]
    report = {} if screenshot else {"synthetic/folded_sloped_quad": folded_polygon()}
    if not screenshot:
        collapsed_face(obj, mod, report)
    settings(mod, axis="Z", profile=1., segments=2, angle=math.pi/2, support_start=True,
             support_end=True, support_gap=(.02, 0.), tri_method="Symmetric")
    for mode in ("Planar", "Follow Profile"):
        settings(mod, support_placement=mode, triangulate=False)
        off = check(obj, report, mode + "/off", [])
        qa.payload_valid(qa.snapshot(data), off)
        assert any(len(face) > 3 for face in off["faces"])
        settings(mod, triangulate=True)
        on = check(obj, report, mode + "/on", [])
        assert len(on["faces"]) == sum(len(face)-2 for face in off["faces"])
        assert all(len(face) == 3 for face in on["faces"])
    settings(mod, support_placement="Planar", triangulate=False)
    before_tri = qa.evaluated(obj)
    groups = {t.get("Z_Bend_stage"): t for t in bpy.data.node_groups}
    fix_tri = disconnect(groups["Final triangulation"], "Build triangles", "Upstream valid")
    tri_error = ("ERROR", "Requested triangulation skipped.")
    plane_error = ("ERROR", "Planar supports skipped.")
    settings(mod, triangulate=True)
    assert check(obj, report, "injected/tri", [tri_error]) == before_tri
    settings(mod, support_start=False, support_end=False, triangulate=False)
    before_support = qa.evaluated(obj)
    settings(mod, support_start=True, support_end=True)
    fix_plane = disconnect(groups["D08 D10 Original island pipeline"], "Post-deform cut original island", "Valid input")
    assert check(obj, report, "injected/planar", [plane_error]) == before_support
    settings(mod, triangulate=True)
    assert check(obj, report, "injected/both", [tri_error, plane_error]) == before_support
    if screenshot:
        # Render the real Properties editor with the test object active. RNA
        # openness belongs to this disposable fixture, not to the generator.
        for panel in mod.node_group.interface.items_tree:
            if panel.item_type == "PANEL":
                setattr(mod.properties.panels, f"open_{panel.identifier}", False)
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.type = "PROPERTIES"
                area.spaces.active.context = "MODIFIER"
                area.tag_redraw()
        def capture():
            try:
                # Read the displayed X11 window. Blender's headless OpenGL
                # back buffer can be blank even when UI panels are visible.
                subprocess.run(["import", "-window", "root", str(destination.resolve())], check=True, timeout=12)
                colors = subprocess.check_output(["identify", "-format", "%k", str(destination)], timeout=12)
                if int(colors) < 64:
                    destination.unlink()
                    raise RuntimeError("Blank Properties editor capture")
            finally:
                bpy.ops.wm.quit_blender()
        bpy.app.timers.register(capture, first_interval=2.)
        return
    # Save the genuine modifier with two failures. Perform the recovery using
    # these same links on the live version, then reopen the failed file.
    with tempfile.TemporaryDirectory() as tmp:
        filename = str(Path(tmp) / "errors.blend")
        bpy.ops.wm.save_as_mainfile(filepath=filename)
        fix_plane()
        fix_tri()
        restored = check(obj, report, "recovered", [])
        assert all(len(face) == 3 for face in restored["faces"])
        settings(mod, angle=math.pi, support_start=False, support_end=False)
        raw = check(obj, report, "real/halfturn",
                    [("ERROR", "Bend sections"), ("WARNING", "Bend angles beyond")])
        assert raw == qa.snapshot(data)
        settings(mod, angle=math.pi/2, length=(0., 0.), preview="Bent Guide")
        assert check(obj, report, "real/invalid_preview",
                     [("ERROR", "Requested preview unavailable.")]) == qa.snapshot(data)
        bpy.ops.wm.open_mainfile(filepath=filename)
        reopened = bpy.data.objects["Z-Bend QA window frame"]
        assert check(reopened, report, "reopened/both", [tri_error, plane_error]) == before_support
        settings(reopened.modifiers[0], triangulate=False, preview="Bent Guide")
        check(reopened, report, "reopened/valid_preview", [])
    destination.write_text(json.dumps(dict(version=bpy.app.version_string,
        build=bpy.app.build_hash.decode(), generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
        model=qa.MODELS["window_frame"][0], cases=report), indent=2) + "\n")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    destination = Path(args[0])
    destination.parent.mkdir(parents=True, exist_ok=True)
    main(destination, "--ui" in args)

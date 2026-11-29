"""Compare FLOAT on the complete bent island and on each crossing face in isolation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend as z

EPS = 1e-6


def cross_faces(mesh, point, normal):
    distances = [(v.co - point).dot(normal) for v in mesh.vertices]
    return [f.index for f in mesh.polygons
            if min(distances[i] for i in f.vertices) < -EPS and max(distances[i] for i in f.vertices) > EPS]


def face_shape(mesh, face):
    points = [mesh.vertices[i].co.copy() for i in face.vertices]
    origin = points[0]
    normal = max(((a-origin).cross(b-origin) for a, b in zip(points[1:],points[2:])),
                 key=lambda v: v.length_squared)
    if normal.length_squared < 1e-20:
        return "degenerate"
    normal.normalize()
    if any(abs((v-origin).dot(normal)) > EPS for v in points):
        return "nonplanar"
    drop = max(range(3), key=lambda i: abs(normal[i]))
    points = [tuple(v[i] for i in range(3) if i != drop) for v in points]

    def orient(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

    edges = list(zip(points, points[1:]+points[:1]))
    for j, (a, b) in enumerate(edges):
        for k in range(j+2, len(edges)):
            if j == 0 and k == len(edges)-1:
                continue
            c, d = edges[k]
            if orient(a,b,c)*orient(a,b,d) < 0 and orient(c,d,a)*orient(c,d,b) < 0:
                return "self_crossing"
    return "simple"


def isolated_face(mesh, face):
    piece = bpy.data.meshes.new("One bent polygon")
    piece.from_pydata([mesh.vertices[i].co for i in face.vertices], [], [list(range(len(face.vertices)))])
    piece.update()
    for layer in mesh.uv_layers:
        dst = piece.uv_layers.new(name=layer.name)
        for new, old in zip(dst.data, face.loop_indices):
            new.uv = layer.data[old].uv
    for slot in mesh.materials:
        piece.materials.append(slot)
    piece.polygons[0].material_index = face.material_index
    return piece


def evaluated_copy(obj):
    obj.update_tag()
    graph = bpy.context.evaluated_depsgraph_get()
    graph.update()
    evaluated = obj.evaluated_get(graph)
    tmp = evaluated.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
    try:
        return tmp.copy()
    finally:
        evaluated.to_mesh_clear()


def main(path):
    assert tuple(bpy.app.version) == (5,3,0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scenes = ("wall_3m", "wall_opening", "wall_thick")
    meshes = {key: qa.source_mesh(qa.ASSETS/qa.MODELS[key][0], qa.MODELS[key][1]) for key in scenes}
    source = bpy.data.objects.new("Original module",meshes[scenes[0]])
    bpy.context.scene.collection.objects.link(source)
    mod, build = z.generate(source)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    def settings(**values):
        for key,value in values.items():
            getattr(mod.properties.inputs,ids[key]).value = value
    settings(axis="Y", support_start=False, support_end=False)
    cut = z.build_axis_cut(bpy,planar=True)
    cut.finish()
    empty = bpy.data.meshes.new("Empty operand")
    obj = bpy.data.objects.new("FLOAT probe",empty)
    bpy.context.scene.collection.objects.link(obj)
    probe = obj.modifiers.new("Physical plane", "NODES")
    rows = []
    for scene, asset in meshes.items():
        source.data = asset
        settings(preview="Result")
        operand = evaluated_copy(source)
        for v in operand.vertices:
            x,y,w = v.co
            v.co = (x,w,-y)
        operand.update()
        settings(preview="Bent Guide")
        points = [Vector((x,w,-y)) for x,y,w in qa.evaluated(source)["vertices"]]
        for side, base, direction, offset in (("Start",points[1],points[1]-points[0],-.02),
                                              ("End",points[-2],points[-1]-points[-2],.02)):
            normal = direction.normalized()
            point = base + normal*offset
            wrapper, ins, out = z.stage(bpy,"Diagnostic face plane",(("geo","Input","GEO"),),(("result","Output","GEO"),))
            result = wrapper.call("Same Planar FLOAT",cut,geo=ins["geo"],p=point,n=normal)
            status = wrapper.node("Native partition status","GeometryNodeStoreNamedAttribute",data_type="BOOLEAN",domain="FACE")
            wrapper.wire(status,Geometry=result["cut"],Name="QA partition",Value=result["valid"])
            wrapper.put(wrapper.ins(out,"result"),wrapper.output(status))
            wrapper.finish()
            probe.node_group = wrapper.tree
            def apply(mesh):
                obj.data = mesh
                after = evaluated_copy(obj)
                try:
                    attr = after.attributes.get("QA partition")
                    return dict(faces=len(after.polygons), native_valid=bool(attr and len(attr.data) and attr.data[0].value),
                                crossings=len(cross_faces(after, point, normal)))
                finally:
                    bpy.data.meshes.remove(after)
            crosses = cross_faces(operand, point, normal)
            row = dict(scene=scene, side=side, origin=list(point), normal=list(normal),
                       before_crossings=len(crosses), whole=apply(operand), isolated=[])
            for idx in crosses:
                f = operand.polygons[idx]
                piece = isolated_face(operand,f)
                try:
                    row["isolated"].append(dict(source_face=idx, shape=face_shape(operand,f), sides=len(f.vertices),
                                                **apply(piece)))
                finally:
                    obj.data = empty
                    bpy.data.meshes.remove(piece)
            row["isolated_success_by_shape"] = dict(Counter(r["shape"] for r in row["isolated"] if r["native_valid"] and not r["crossings"]))
            row["isolated_failure_by_shape"] = dict(Counter(r["shape"] for r in row["isolated"] if not r["native_valid"] or r["crossings"]))
            unexpected = [r for r in row["isolated"]
                          if r["shape"] == "simple" and (not r["native_valid"] or r["crossings"])]
            assert not unexpected, (scene, side, unexpected)
            row["status"] = "PASS"
            rows.append(row)
            probe.node_group = None
            bpy.data.node_groups.remove(wrapper.tree)
        obj.data = empty
        bpy.data.meshes.remove(operand)
    assert len(rows) == 2*len(scenes)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(version=list(bpy.app.version),build=bpy.app.build_hash.decode(),
                                   generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
                                   fixtures={k:qa.MODELS[k] for k in scenes},cases=rows),indent=2)+"\n")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

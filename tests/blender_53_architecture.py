"""Evaluate the public modifier on authored building meshes in official Blender 5.3.0."""
import argparse
import importlib.util
import bmesh
import bpy
from collections import Counter
from hashlib import sha256
import json
from itertools import product
import math
from mathutils import Matrix, Vector
from pathlib import Path
from statistics import median
import sys
from time import perf_counter
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import z_bend

ASSETS = ROOT / "tests/assets"
MODELS = {
    "wall_3m": ("building-kit/floor.glb", "face"),
    "wall_opening": ("building-kit/wall-window-wide-round-detailed.glb", "window"),
    "wall_thick": ("building-kit/floor.glb", "slab"),
    "window_frame": ("modular-buildings/window-white-detailed.glb", "as_authored"),
    "awning": ("modular-buildings/roof-flat-awning-a.glb", "as_authored"),
    "cornice": ("modular-buildings/roof-flat-border-straight.glb", "as_authored"),
}
RAW_MARKER = "Z_Bend_RawFixture"
EDGE_MARKER = "QA authored edge"


def source_mesh(path, use):
    existing = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    imported = set(bpy.data.objects) - existing
    try:
        source, = [obj for obj in imported if obj.type == "MESH" and obj.parent not in imported]
        data = source.data.copy()
        data.transform(source.matrix_world)
        if use == "face":
            # Keep the slab's authored top triangles and their original UV corners.
            bm = bmesh.new()
            try:
                bm.from_mesh(data)
                top = max(v.co.z for v in bm.verts)
                remove = [v for v in bm.verts if abs(v.co.z - top) > 1e-6]
                bmesh.ops.delete(bm, geom=remove, context="VERTS")
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
                bm.to_mesh(data)
            finally:
                bm.free()
        if use in {"face", "slab"}:
            data.transform(Matrix.Scale(1.5, 4) @ Matrix.Rotation(math.pi/2, 4, "X"))
        if use == "window":
            data.transform(Matrix.Rotation(math.pi/2, 4, "Z"))
        data.update()
        marker = data.attributes.new(RAW_MARKER, "INT", "FACE")
        marker.data.foreach_set("value", [173] * len(marker.data))
        edge_marker = data.attributes.new(EDGE_MARKER, "INT", "EDGE")
        edge_marker.data.foreach_set("value", range(1,len(data.edges)+1))
        return data
    finally:
        for obj in imported:
            bpy.data.objects.remove(obj, do_unlink=True)


def snapshot(mesh):
    vertices = [tuple(v.co) for v in mesh.vertices]
    # FLOAT can reorder the edge array on identical reevaluations. Compare
    # actual undirected edges and their associated values with multiplicity.
    edge_attr=mesh.attributes.get(EDGE_MARKER)
    edges=sorted((min(e.vertices),max(e.vertices),
                  edge_attr.data[e.index].value if edge_attr else None) for e in mesh.edges)
    faces = [tuple(p.vertices) for p in mesh.polygons]
    uv = {layer.name: [tuple(item.uv) for item in layer.data] for layer in mesh.uv_layers}
    materials = [mesh.materials[p.material_index].name if mesh.materials and mesh.materials[p.material_index] else None
                 for p in mesh.polygons]
    return dict(vertices=vertices, edges=edges, faces=faces, uv=uv, materials=materials, marker=RAW_MARKER in mesh.attributes)


def summary(mesh):
    return dict(points=len(mesh["vertices"]), faces=len(mesh["faces"]),
                sides=dict(Counter(map(len, mesh["faces"]))), raw=mesh["marker"],
                marked_edges=sum(value is not None and value>0 for _,_,value in mesh["edges"]),
                uv=list(mesh["uv"]), materials=dict(Counter(mesh["materials"])))


def evaluated(obj):
    obj.update_tag()
    graph = bpy.context.evaluated_depsgraph_get()
    graph.update()
    evaluated_obj = obj.evaluated_get(graph)
    mesh = evaluated_obj.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
    try:
        return snapshot(mesh)
    finally:
        evaluated_obj.to_mesh_clear()


def payload_valid(src, out):
    assert out["faces"] and out["vertices"], "Empty surface"
    assert all(math.isfinite(x) for p in out["vertices"] for x in p), "Invalid coordinates"
    assert not out["marker"], "Raw source returned instead of the requested bend"
    assert any(value is not None and value>0 for _,_,value in out["edges"]), "Authored EDGE data lost"
    assert set(out["uv"]) == set(src["uv"]), "UV layer names changed"
    corners = sum(map(len, out["faces"]))
    for name, uv in out["uv"].items():
        assert len(uv) == corners and all(math.isfinite(x) for p in uv for x in p), (name, "invalid UV corners")
    assert set(out["materials"]) == set(src["materials"]), "Face material set changed"


def translated(reference, result, anchor):
    assert result["faces"] == reference["faces"] and result["edges"] == reference["edges"], "Anchor changed connectivity"
    assert result["uv"] == reference["uv"] and result["materials"] == reference["materials"], "Anchor changed corner or face data"
    assert len(result["vertices"]) == len(reference["vertices"]) and reference["vertices"], "Anchor changed vertex count"
    return max((Vector(p) - Vector(q) - anchor).length for p, q in zip(reference["vertices"], result["vertices"]))


def polyline_middle(points):
    inner = [Vector(p) for p in points[1:-1]]
    assert len(inner) >= 2
    remaining = sum((b-a).length for a, b in zip(inner, inner[1:])) / 2
    for a, b in zip(inner, inner[1:]):
        length = (b-a).length
        if remaining <= length:
            return a.lerp(b, remaining/length)
        remaining -= length
    return inner[-1]


def crossed_faces(mesh, point, normal):
    signed=[(Vector(p)-point).dot(normal) for p in mesh["vertices"]]
    return sum(min(signed[i] for i in face)<-1e-6 and max(signed[i] for i in face)>1e-6 for face in mesh["faces"])


def run(output_dir, suite, generator):
    source=Path(generator.__file__)
    assert bpy.app.version == (5, 3, 0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cases = []
    report = dict(version=list(bpy.app.version), build=bpy.app.build_hash.decode(),
                  generator_sha256=sha256(source.read_bytes()).hexdigest(), cases=cases)
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir/(suite+".json")

    def record(row):
        cases.append(row)
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        print("ZB_ARCH " + json.dumps(row, ensure_ascii=False), flush=True)

    model_names = tuple(MODELS) if suite != "anchors" else ("wall_3m",)
    models = {name: source_mesh(ASSETS/MODELS[name][0], MODELS[name][1]) for name in model_names}
    report["inputs"] = {name: sha256((ASSETS/MODELS[name][0]).read_bytes()).hexdigest() for name in model_names}
    obj = bpy.data.objects.new("Architecture QA", models["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    original_matrix = obj.matrix_world.copy()
    mod, build = generator.generate(obj)
    if build["errors"]:
        record(dict(case="build", status="FAIL", errors=build["errors"], traceback=build.get("traceback")))
        raise RuntimeError("Generator failed")
    report.update(build_seconds=build["elapsed_seconds"], groups=len(build["stages"]),
                  nodes=sum(s["nodes"] for s in build["stages"]), links=sum(s["links"] for s in build["stages"]))
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])

    def set_values(**values):
        for key, value in values.items():
            getattr(mod.properties.inputs, ids[key]).value = value

    def test(name, fn, **metadata):
        row = dict(case=name, **metadata)
        start = perf_counter()
        try:
            fn(row)
            row["status"] = "PASS"
        except Exception:
            row.update(status="FAIL", error=traceback.format_exc(limit=4))
        row["seconds"] = perf_counter()-start
        record(row)

    for label, data in (models.items() if suite != "anchors" else ()):
        obj.data = data
        src = snapshot(data)
        baseline = {}
        profiles=[("bend", {}), ("supports_y", dict(axis="Y", support_start=True, support_end=True)),
                  ("supports_y_wide", dict(axis="Y", support_start=True, support_end=True,
                                           length=(3.5, 3.5), setback=(2.5, 2.5))),
                  ("beauty", dict(triangulate=True, tri_method="Beauty")),
                  ("symmetric", dict(triangulate=True, tri_method="Symmetric")),
                  ("alternate", dict(triangulate=True, tri_method="Symmetric Alternate"))]
        if label == "wall_3m":
            profiles.extend((
                ("supports_y_symmetric", dict(axis="Y", support_start=True, support_end=True,
                                               triangulate=True, tri_method="Symmetric")),
                ("supports_y_alternate", dict(axis="Y", support_start=True, support_end=True,
                                               triangulate=True, tri_method="Symmetric Alternate")),
            ))
        for profile, options in profiles:
            if suite == "baseline" and profile != "bend":
                continue
            def check(row):
                set_values(axis="Z", triangulate=False, support_start=False, support_end=False,
                           angle=math.pi/2, length=(1.5, 0.), setback=(.5, 0.))
                set_values(**options)
                out = evaluated(obj)
                warnings=[w.message for w in mod.node_warnings]
                row.update(source=summary(src), result=summary(out), warnings=warnings)
                payload_valid(src, out)
                if profile == "bend":
                    baseline.update(out)
                    times = []
                    for degrees in (89, 91, 90):
                        set_values(angle=math.radians(degrees))
                        start = perf_counter()
                        evaluated(obj)
                        times.append(perf_counter()-start)
                    row.update(update_seconds=times, median_update_seconds=median(times))
                elif profile.startswith("supports_y"):
                    set_values(support_start=False, support_end=False)
                    off = evaluated(obj)
                    row["without_supports"] = summary(off)
                    payload_valid(src, off)
                    set_values(preview="Bent Guide")
                    try:
                        guide=[Vector(p) for p in evaluated(obj)["vertices"]]
                    finally:
                        set_values(preview="Result")
                    start=(guide[1]-guide[0]).normalized()
                    end=(guide[-1]-guide[-2]).normalized()
                    planes=((guide[1]-start*.02,start),(guide[-2]+end*.02,end))
                    crossings=[crossed_faces(off,p,n) for p,n in planes]
                    residual=[crossed_faces(out,p,n) for p,n in planes]
                    row.update(planes=[{"point": list(p), "normal": list(n)} for p,n in planes],
                               crossed_faces_before=crossings,crossed_faces_after=residual)
                    if profile == "supports_y_wide" and label == "wall_3m":
                        assert all(crossings), "Control wall must cross both requested support planes"
                    assert not any(residual), ("Planar supports left crossed faces",crossings,residual)
                    if any(crossings):
                        assert len(out["faces"])>len(off["faces"]), "No cuts on crossing planes"
                    if profile in {"supports_y_symmetric", "supports_y_alternate"}:
                        assert all(len(face) == 3 for face in out["faces"]), "Final triangulation missing after Planar"
                else:
                    assert baseline and all(len(f)==3 for f in out["faces"]), "Requested triangles missing"
                    assert len(out["faces"]) == sum(len(f)-2 for f in baseline["faces"]), "Unexpected triangle count"
                    assert Counter(out["vertices"]) == Counter(baseline["vertices"]), "Triangulation changed vertices"
            test(label+"/"+profile, check, asset=MODELS[label][0], settings=options)
        assert snapshot(data) == src, "Source mesh mutated"

    if suite != "anchors":
        return all(row["status"]=="PASS" for row in cases)

    # Independent guide oracle: unequal arms and five segments separate the
    # bend midpoint from whole-guide midpoint, vertex median and virtual corner.
    obj.data = models["wall_3m"]
    set_values(triangulate=False, support_start=False, support_end=False, segments=5, length=(1.5, 2.25))
    for axis in ("Z", "Y", "X"):
        for invert, degrees in product((False, True), (-120, -90, 90, 120)):
            set_values(axis=axis, invert=invert, angle=math.radians(degrees), origin_anchor="Start", preview="Bent Guide")
            guide=evaluated(obj)
            set_values(preview="Result")
            reference=evaluated(obj)
            for mode in ("Start", "Middle", "End", "Corner"):
                def check_anchor(row):
                    payload_valid(snapshot(obj.data), reference)
                    assert len(guide["vertices"]) >= 4, "Guide unavailable"
                    length_axis={"X":(0,0,1), "Y":(1,0,0), "Z":(1,0,0)}[axis]
                    offset={"Start":Vector((0,0,0)), "End":Vector(guide["vertices"][-1]),
                            "Middle":polyline_middle(guide["vertices"]),
                            "Corner":Vector(length_axis)*(-1.5 if invert else 1.5)}[mode]
                    set_values(origin_anchor=mode,preview="Result")
                    error=translated(reference,evaluated(obj),offset)
                    set_values(preview="Bent Guide")
                    guide_error=translated(guide,evaluated(obj),offset)
                    row.update(anchor=list(offset), mesh_error=error, guide_error=guide_error)
                    assert max(error,guide_error)<3e-5, row
                    assert obj.matrix_world==original_matrix, "Object transform changed"
                test("anchor/"+axis+"/"+str(degrees)+("/inverted/" if invert else "/forward/")+mode, check_anchor)
    return all(row["status"]=="PASS" for row in cases)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--suite",choices=("architecture","anchors","baseline"),required=True)
    parser.add_argument("--source",type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    generator=z_bend
    if args.source:
        spec=importlib.util.spec_from_file_location("z_bend_baseline", args.source)
        generator=importlib.util.module_from_spec(spec)
        sys.modules[spec.name]=generator
        spec.loader.exec_module(generator)
    if not run(args.out,args.suite,generator):
        raise RuntimeError("Architectural regressions: see architecture.json")

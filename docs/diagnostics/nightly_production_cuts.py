"""Check the production X-plane stage on open, closed and nonmanifold source meshes."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
import traceback

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]
import z_bend
import z_bend_native_probes as probe

FIXTURES = {
    "cube": (
        [(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1),(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)],
        [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),
    "open": ([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], [(0,1,2,3)]),
    "coplanar": ([(0,-1,-1),(0,1,-1),(0,1,1),(0,-1,1)], [(0,1,2,3)]),
    "nonmanifold": ([(-1,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1)], [(0,1,2),(1,0,3),(0,1,4)]),
}


def check(shape, scale, fraction, with_uv, cut):
    coords, faces = FIXTURES[shape]
    obj = probe.mesh(shape,[tuple(scale*c for c in p) for p in coords],faces)
    probe.attr(obj.data,"Z_Bend_Probe_Parent","INT","FACE",range(len(faces)))
    if with_uv:
        probe.mat_uv_fixture(obj.data)
    original = {tuple(v.co) for v in obj.data.vertices}
    plane = scale*fraction
    graph, inputs, output = z_bend.stage(bpy,"Nightly cut check",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
    result = graph.call("Production cut",cut,geo=inputs["geo"],x=plane)
    graph.put(graph.ins(output,"mesh"),result["cut"])
    graph.finish()
    def verify(mesh):
        vertices = [tuple(v.co) for v in mesh.vertices]
        added = [p for p in vertices if p not in original]
        assert original.issubset(vertices), "An authored point moved or disappeared"
        assert len(vertices)==len(set(vertices)), "Duplicate seam points"
        assert all(abs(p[0]-plane)<=z_bend.EPS_MERGE for p in added), "New point off plane"
        areas=defaultdict(float)
        parent=mesh.attributes.get("Z_Bend_Probe_Parent")
        assert parent is not None, "Missing face provenance"
        for face in mesh.polygons:
            xs=[vertices[i][0]-plane for i in face.vertices]
            assert not (min(xs)<-z_bend.EPS_MERGE and max(xs)>z_bend.EPS_MERGE), "Face crosses the cut"
            areas[parent.data[face.index].value]+=face.area
        assert set(areas)==set(range(len(faces))), "Source face coverage changed"
        area_error=max(abs(areas[p.index]/p.area-1) for p in obj.data.polygons)
        assert area_error<1e-4, "Cut changed source face area"
        if with_uv:
            uv_error=probe.verify_data(obj,mesh,set(range(len(faces))),max(2e-5,scale*1e-6))
        else:
            assert len(mesh.uv_layers)==0, "Unexpected output UV layer"
            assert not any(mesh.materials), "Unexpected assigned material"
            uv_error=None
        return dict(points=len(vertices),faces=len(mesh.polygons),new_points=len(added),
                    max_area_error=area_error,max_uv_error=uv_error,
                    empty_material_slots=sum(m is None for m in mesh.materials),uv_layers=len(mesh.uv_layers))
    return probe.evaluate(obj,graph.tree,verify)


def main(destination):
    assert tuple(bpy.app.version)==(5,3,0), bpy.app.version
    z_bend.require_target(bpy)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    probe.COL=probe.own(bpy.data.collections,"Production cut fixtures")
    bpy.context.scene.collection.children.link(probe.COL)
    cut=z_bend.build_axis_cut(bpy)
    cut.finish()
    rows=[]
    for shape in FIXTURES:
        for scale in (.001,1.,100.):
            for fraction in ((0.,) if shape=="coplanar" else (0.,.375)):
                for with_uv in (False,True):
                    row=dict(shape=shape,scale=scale,fraction=fraction,authored_uv=with_uv)
                    try:
                        row.update(check(shape,scale,fraction,with_uv,cut),status="PASS")
                    except Exception:
                        row.update(status="FAIL",error=traceback.format_exc(limit=3))
                    rows.append(row)
    report=dict(build=bpy.app.build_hash.decode(),version=list(bpy.app.version),
                generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2)+"\n")
    failed=[r for r in rows if r["status"]!="PASS"]
    print("ZB_PRODUCTION_CUTS",len(rows)-len(failed),"/",len(rows),flush=True)
    if failed:
        raise RuntimeError(f"{len(failed)} production cut fixtures failed; see JSON")


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

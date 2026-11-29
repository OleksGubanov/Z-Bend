"""TEST 13 center-out end weld. Native fixture geometry, attributes, stress observations.
Run only Blender 5.3.x: blender -b --python-exit-code 1 --python
tests/blender_53_end_weld_regression.py -- RESULT_JSON [TEST12_SOURCE_PY]
The two window station arrays were measured from the public Flat Guide preview.
Optional TEST12 source provides a direct A/B on every identical input.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import math
import sys
import traceback
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import barycentric_transform
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)
args=sys.argv[sys.argv.index("--")+1:]
destination=Path(args[0])
AUTO=[-.15625,-.04400695860385895,-.03300522267818451,-.02200348675251007,-.011001735925674438,0.,.011001735925674438,.02200348675251007,.033005207777023315,.04400697350502014,.15625]
CUSTOM=[-.125,-.03520556539297104,-.026404179632663727,-.017602786421775818,-.008801385760307312,0.,.008801385760307312,.017602786421775818,.02640417218208313,.035205572843551636,.125]

def make_asset(name):
    return qa.source_mesh(qa.ASSETS/qa.MODELS[name][0],qa.MODELS[name][1])
def attach_marks(m):
    a=m.attributes.new("End weld original face","INT","FACE")
    a.data.foreach_set("value",list(range(1,len(m.polygons)+1)))
    for e in m.edges:
        e.use_seam=e.index%3==1
        e.use_edge_sharp=e.index%3==2
    m.update()
    return m
def segment_distance(p,a,b):
    d=b-a
    if not d.length_squared:return (p-a).length
    t=max(0.,min(1.,(p-a).dot(d)/d.length_squared))
    return (p-(a+d*t)).length
def measure(source,m,stations):
    original=[v.co.copy() for v in source.vertices]
    actual=[v.co.copy() for v in m.vertices]
    spans=[max(v[k] for v in original)-min(v[k] for v in original) for k in range(3)]
    tol=max(1e-5,max(spans)*3e-7)
    oracle=list(original)
    for e in source.edges:
        a,b=[original[i] for i in e.vertices]
        for x in stations:
            if min(a.x,b.x)<x<max(a.x,b.x):
                t=(x-a.x)/(b.x-a.x)
                oracle.append(a.lerp(b,t))
    extra=[p for p in actual if all((p-q).length>tol for q in oracle)]
    missing=[p for p in oracle if all((p-q).length>tol for q in actual)]
    crossing=sum(1 for f in m.polygons for x in stations
        if min(actual[j].x for j in f.vertices)<x-z.EPS_MERGE and max(actual[j].x for j in f.vertices)>x+z.EPS_MERGE)
    used={i for p in m.polygons for i in p.vertices}
    used_edges={m.loops[j].edge_index for f in m.polygons for j in f.loop_indices}
    areas=defaultdict(float);lineage=m.attributes.get("End weld original face")
    markers=m.attributes.get(qa.EDGE_MARKER)
    bad_material=0;bad_uv=0;max_uv_error=0.;bad_edge_metadata=0;bad_parent=0
    source.calc_loop_triangles()
    triangles=defaultdict(list)
    for tri in source.loop_triangles:triangles[tri.polygon_index].append(tri)
    for f in m.polygons:
        parent=lineage.data[f.index].value-1 if lineage else -1
        if not 0<=parent<len(source.polygons):
            bad_parent+=1;continue
        orig=source.polygons[parent];areas[parent]+=f.area
        def mat(mesh,ind):
            return mesh.materials[ind].name if ind<len(mesh.materials) and mesh.materials[ind] else None
        bad_material+=mat(m,f.material_index)!=mat(source,orig.material_index)
        for k in f.loop_indices:
            p=actual[m.loops[k].vertex_index]
            for layer in source.uv_layers:
                if layer.name not in m.uv_layers:bad_uv+=1;continue
                observed=m.uv_layers[layer.name].data[k].uv
                errors=[]
                for tri in triangles[parent]:
                    v=[original[j] for j in tri.vertices]
                    u=[Vector((*layer.data[j].uv,0.)) for j in tri.loops]
                    # The glTF source faces are planar native triangles.
                    mapped=barycentric_transform(p,*v,*u)
                    errors.append(math.dist(observed,mapped.xy))
                err=min(errors,default=0.)
                max_uv_error=max(max_uv_error,err)
                # At normal coordinate scale this is the existing 2e-5 UV threshold.
                # Translation/scale stress cases are observational below.
                bad_uv+=err>2e-5
    for e in m.edges:
        label=markers.data[e.index].value if markers else 0
        if label<=0:continue
        if label>len(source.edges):
            bad_edge_metadata+=1;continue
        src=source.edges[label-1]
        a,b=[original[j] for j in src.vertices]
        if any(segment_distance(actual[j],a,b)>tol for j in e.vertices) or src.use_seam!=e.use_seam or src.use_edge_sharp!=e.use_edge_sharp:
            bad_edge_metadata+=1
    area_error=max((abs(areas[f.index]/f.area-1) for f in source.polygons if f.area>0),default=0.)
    return dict(vertices=len(actual),faces=len(m.polygons),extra=len(extra),missing=len(missing),
        crossed_faces=crossing,loose_points=len(actual)-len(used),loose_edges=len(m.edges)-len(used_edges),
        max_source_face_area_error=area_error,bad_parent=bad_parent,bad_material=bad_material,
        bad_uv=bad_uv,max_uv_error=max_uv_error,bad_edge_metadata=bad_edge_metadata,
        observed_coordinate_tolerance=tol)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modules=[("TEST13",z)]
    if len(args)>1:
        spec=importlib.util.spec_from_file_location("previous_test12",args[1])
        old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
        old.require_target(bpy);modules.insert(0,("TEST12",old))
    data=make_asset("window_frame")
    cases=[]
    # Include the two exact public guide plans, then normalized sensitivity
    # trials and other authored fixtures (not used to choose the cut order).
    def fixture(name,src,xs,scale=1.,offset=0.,strict=False):
        m=src.copy();m.transform(Matrix.Translation((offset,offset,offset)) @ Matrix.Scale(scale,4));attach_marks(m)
        xs=[float(Vector((x*scale+offset,0,0)).x) for x in xs]
        cases.append((name,m,xs,strict))
    fixture("window auto",data,AUTO,strict=True)
    fixture("window custom",data,CUSTOM,strict=True)
    for scale,offset in ((.1,0.),(10.,0.),(100.,0.),(1.,10.),(1.,100.)):
        for lab,xs in (("auto",AUTO),("custom",CUSTOM)):
            fixture(f"window {lab} scale={scale} offset={offset}",data,xs,scale,offset)
    for count in (2,4,6,8,10,12):
        fixture(f"window {count} evenly spaced stations",data,
                [-.125+.25*(j+1)/(count+1) for j in range(count)])
    for name in ("wall_3m","wall_opening","wall_thick","awning","cornice"):
        m=make_asset(name);low=min(x.co.x for x in m.vertices);high=max(x.co.x for x in m.vertices)
        assert high>low
        fixture(name,m,[low+(high-low)*j/10 for j in range(1,10)])
    obj=bpy.data.objects.new("Native end-weld fixture",data);bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    reports=[]
    for version,mod in modules:
        cut=mod.build_axis_cut(bpy);cut.finish()
        rep=mod.build_axis_repeat(bpy,cut,guard=True);rep.finish()
        filt=mod.build_finalized_plan_filter(bpy);filt.finish()
        dispatch=mod.build_island_slicing(bpy,filt,rep,canonical=True);dispatch.finish()
        for name,src,xs,strict in cases:
            plan=bpy.data.meshes.new("Immutable station rows");plan.from_pydata([(x,0,0) for x in xs],[],[])
            a=plan.attributes.new(mod.MAP_X,"FLOAT","POINT");a.data.foreach_set("value",xs)
            po=bpy.data.objects.new("Exact source stations",plan);bpy.context.scene.collection.objects.link(po)
            h,i,o=mod.stage(bpy,"Actual canonical island slicing",(("geo","Geometry","GEO"),),(("out","Mesh","GEO"),))
            info=h.node("Exact test plan","GeometryNodeObjectInfo");h.wire(info,Object=po,As_Instance=False)
            result=h.call("Actual production dispatch",dispatch,geo=i["geo"],rows=h.output(info,"Geometry"),valid_in=True)
            h.put(h.ins(o,"out"),result["cut"]);h.finish()
            obj.data=src;modifier=obj.modifiers.new("Test case","NODES");modifier.node_group=h.tree
            row=dict(version=version,case=name,strict=strict,stations=xs)
            try:
                obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
                actual=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
                row.update(measure(src,actual,xs))
                failures=[key for key in ("extra","missing","crossed_faces","loose_points","loose_edges","bad_parent","bad_material","bad_uv","bad_edge_metadata") if row[key]]
                if row["max_source_face_area_error"]>=1e-4:failures.append("source_face_area")
                row["violations"]=failures
                row["status"]="PASS" if not failures else "OBSERVED_DEFECT"
                bpy.data.meshes.remove(actual)
            except Exception:
                row.update(status="ERROR",error=traceback.format_exc(limit=5))
            finally:
                obj.modifiers.remove(modifier);bpy.data.objects.remove(po,do_unlink=True)
            reports.append(row);print("END_WELD_CASE",json.dumps(row),flush=True)
    report=dict(blender=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
               baseline_sha256=sha256(Path(args[1]).read_bytes()).hexdigest() if len(args)>1 else None,cases=reports)
    destination.write_text(json.dumps(report,indent=2))
    # No silent success: the two exact reproduced root plans are required
    # clean with complete attribute preservation on the regression witness.
    assert not any(r["status"]=="ERROR" for r in reports), "test execution failed"
    assert all(r["status"]=="PASS" for r in reports if r["version"]=="TEST13" and r["strict"]), "required exact-window regression"
if __name__=="__main__":main()

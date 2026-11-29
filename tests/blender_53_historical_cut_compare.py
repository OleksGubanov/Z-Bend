"""A/B historical native cutter groups and isolated current cut scheduling.

Blender 5.3.x only. Diagnostic, NOT a candidate release or acceptance test.
Usage: blender -b -t 4 --python-exit-code 1 --python
  tests/blender_53_historical_cut_compare.py -- LEGACY_DIR TRACE_JSON OUT_JSON [--sweep]
LEGACY_DIR must contain the three unmodified sources listed in the report.
TRACE_JSON is docs/diagnostics/cutter_step_trace_test12.json.
"""
import sys, json, math, traceback, importlib.util
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy
ROOT=Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--")+1:]
legacy, trace_path, report_path = map(Path, args[:3])
sweep = "--sweep" in args[3:]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,legacy/path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
old39=load("zb39","ZBend_3.9.0_Triangle_Cutter.py")
old409=load("zb409","ZBend_4_0_9_rev2.py")
old51=load("zb51","ZBend_5_1_REUPLOAD_Generator.py")
data=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
obj=bpy.data.objects.new("Historical A/B",data)
bpy.context.scene.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
def evaluated():
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
def wrap(name,build):
    g,i,o=z.stage(bpy,name,(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
    g.put(g.ins(o,"out"),build(g,i));g.finish()
    mod=obj.modifiers.new(name,"NODES");mod.node_group=g.tree
    try:return evaluated()
    finally:obj.modifiers.remove(mod)
def extract(g,i):
    isln=g.node("Island","GeometryNodeInputMeshIsland");sep=g.node("Separate","GeometryNodeSeparateGeometry",domain="POINT")
    g.wire(sep,Geometry=i["geo"],Selection=g.compare("Find island 10","EQUAL",g.output(isln,"Island Index"),10,"INT"))
    return g.output(sep,"Selection")
source=wrap("Source physical island",extract);obj.data=source
# Same real stations as public TEST12 trace; exclude endpoints.
sx=[v.co.x for v in source.vertices];rec=json.loads(trace_path.read_text())
xs=[x for x in rec["stations"] if min(sx)<x<max(sx)]
assert len(source.vertices)==8 and len(source.polygons)==8 and len(xs)==9
plan_mesh=bpy.data.meshes.new("Actual plan");plan_mesh.from_pydata([(x,0,0) for x in xs],[],[])
plan_obj=bpy.data.objects.new("Actual planned rows",plan_mesh);bpy.context.scene.collection.objects.link(plan_obj)
plan_obj.hide_render=True
V=[tuple(v.co) for v in source.vertices]
expected=list(V)
for e in source.edges:
    a,b=[V[j] for j in e.vertices]
    for x in xs:
        if min(a[0],b[0])<x<max(a[0],b[0]):
            t=(x-a[0])/(b[0]-a[0]);expected.append(tuple(a[k]+t*(b[k]-a[k]) for k in range(3)))
def canonical_points(coords):
    # Unique for reporting; geometry itself is not edited by this.
    out=[]
    for p in coords:
        if all(math.dist(p,q)>1e-5 for q in out):out.append(p)
    return out
expected=canonical_points(expected)
def metrics(m):
    V=[tuple(v.co) for v in m.vertices];used={j for f in m.polygons for j in f.vertices};used_edges={m.loops[j].edge_index for f in m.polygons for j in f.loop_indices}
    actual=canonical_points(V[j] for j in used)
    extra=[p for p in actual if all(math.dist(p,q)>1e-5 for q in expected)]
    missing=[p for p in expected if all(math.dist(p,q)>1e-5 for q in actual)]
    adjacency=[set() for p in V]
    for e in m.edges:
        a,b=e.vertices;adjacency[a].add(b);adjacency[b].add(a)
    degrees=Counter(len(adjacency[j]) for j in used if all(math.dist(V[j],q)>1e-5 for q in expected))
    crossing=sum(1 for f in m.polygons for x in xs if min(V[j][0] for j in f.vertices)<x-1e-6 and max(V[j][0] for j in f.vertices)>x+1e-6)
    area=sum(f.area for f in m.polygons);orig_area=sum(f.area for f in source.polygons)
    return dict(vertices=len(V),faces=len(m.polygons),surface_vertices=len(used),unique_surface_vertices=len(actual),
      extra_unique=len(extra),extra_on_cut=sum(any(abs(p[0]-x)<=1e-5 for x in xs) for p in extra),
      missing_unique=len(missing),loose_points=len(V)-len(used),loose_edges=len(m.edges)-len(used_edges),
      duplicate_surface_vertices=len(used)-len(actual),crossed_faces=crossing,area_ratio=area/orig_area,
      extra_degree=dict(degrees),extra_samples=extra[:12])
reports=[]
def record(label,build):
    try:
        obj.data=source
        m=wrap(label,build)
        row=dict(case=label,status="EVALUATED",expected_unique=len(expected),stations=list(xs),**metrics(m))
    except Exception:
        row=dict(case=label,status="ERROR",error=traceback.format_exc(limit=6))
    reports.append(row);print("HISTORY_CASE",json.dumps(row),flush=True)
def plan(g):
    o=g.node("Actual immutable stations","GeometryNodeObjectInfo");g.wire(o,Object=plan_obj,As_Instance=False)
    return g.output(o,"Geometry")
# Current D08, raw internal tap and interventions after identical Booleans.
cut=z.build_axis_cut(bpy)
o=cut.nodes["Group Output"]
raw=cut.join("Unmodified native raw partitions",cut.output(cut.nodes["FLOAT DIFFERENCE"],"Mesh"),cut.output(cut.nodes["FLOAT INTERSECT"],"Mesh"))
nodes=[("raw",raw),("filtered",cut.output(cut.nodes["Join both FLOAT partitions"])),("cleaned",cut.output(cut.nodes["After Boolean pair remove face-less points"])),("projected",cut.output(cut.nodes["Place cut on X"]))]
for name,geometry in nodes:
    cut.interface(name,name,"GEO","OUTPUT");cut.put(cut.ins(o,name),geometry)
# Current same merge selection, no projection
x,_,_=cut.xyz("Before projection coordinate",cut.output(cut.node("Before projection pos","GeometryNodeInputPosition"),"Position"))
xcut=cut.outs(cut.nodes["Group Input"],"x")
on=cut.compare("No projection merge selection","LESS_EQUAL",cut.math("No projection current distance","ABSOLUTE",cut.math("No projection signed","SUBTRACT",x,xcut)),z.EPS_MERGE)
merge=cut.node("Weld without projection","GeometryNodeMergeByDistance")
cut.wire(merge,Geometry=nodes[2][1],Selection=on,Distance=z.EPS_MERGE);z.set_menu(merge,"Mode","ALL","All")
no_projection=z.strip_boolean_remnants(cut,"Weld no projection",cut.output(merge))
cut.interface("no_projection","no_projection","GEO","OUTPUT");cut.put(cut.ins(o,"no_projection"),no_projection)
cut.finish()
def run_current(mode, weld_at_end=False, eps=1e-6, prune_end=True):
    def fn(g,i):
        pl=plan(g)
        ri,ro,prior=z.repeat_geo(g,"Sequential exact actual stations",len(xs),i["geo"])
        p=g.output(g.node("Station pos","GeometryNodeInputPosition"),"Position")
        station=z.sample_point(g,"Next planned cut",pl,p,g.output(ri,"Iteration"),"FLOAT_VECTOR")
        x,_,_=g.xyz("Cut X",station)
        r=g.call("Identical current native Boolean",cut,geo=prior,x=x)
        g.wire(ro,Geometry=r[mode])
        out=g.output(ro,"Geometry")
        if weld_at_end:
            px,_,_=g.xyz("Output point X",p)
            nearest=g.node("Nearest station","GeometryNodeSampleNearest",domain="POINT")
            g.wire(nearest,Geometry=pl,Sample_Position=g.combine("Point on axis",px,0.,0.))
            q=z.sample_point(g,"Read closest real station",pl,p,g.output(nearest,"Index"),"FLOAT_VECTOR")
            qx,_,_=g.xyz("Closest station X",q)
            selected=g.compare("Only actual cut planes","LESS_EQUAL",g.math("Plane distance absolute","ABSOLUTE",g.math("Station difference","SUBTRACT",px,qx)),eps)
            merge=g.node("End weld on cuts","GeometryNodeMergeByDistance");g.wire(merge,Geometry=out,Distance=eps,Selection=selected);z.set_menu(merge,"Mode","ALL","All")
            out=g.output(merge)
        return z.strip_boolean_remnants(g,"Final diagnostic cleanup",out) if prune_end else out
    return fn
for mode in ("cut","no_projection","raw","filtered","cleaned","projected"):
    record("Current "+mode+(" weld each cut" if mode in ("cut","no_projection") else " weld only end 1e-6"),
           run_current(mode,mode not in ("cut","no_projection")))
# Unaltered historical slicer groups. Only input harness sets source island/plan.
def call_old(g,i,tree,label,source_input,plan_input,output,extra=(),mark=False):
    geo=i["geo"]
    if mark:geo=z.store_face(g,"Legacy one physical island",geo,"zb3_island",0)
    n=g.node("Historical "+label,"GeometryNodeGroup");n.node_tree=tree
    for k,v in ((source_input,geo),(plan_input,plan(g)),*extra):g.put(z.socket(n.inputs,k),v)
    return g.output(n,output)
def old39fn(g,i,eps=1e-6,padding=.02):
    tree=old39.build_cell_clip(old39.Builder());return call_old(g,i,tree,"3.9","Mesh","Cuts","Mesh",(("Epsilon",eps),("Padding",padding)),True)
record("Actual legacy 3.9.0 END_WELD default",old39fn)
def old409fn(g,i):
    tree=old409.build_cell_clip(old409.Builder());return call_old(g,i,tree,"4.0.9","Mesh","Cuts","Mesh",(("Epsilon",1e-6),("Padding",.02)),True)
record("Actual legacy 4.0.9 rev2 collapse",old409fn)
def old51fn(g,i):
    tree=old51.source_slicer();return call_old(g,i,tree,"5.1","Geometry","Cut Plan","Geometry")
record("Actual legacy 5.1 unmodified raw result",old51fn)
original_stations=list(xs)
original_expected=len(expected)
if sweep:
    # Sensitivity test: preserve topology and map all positions and plan stations together.
    original=source
    original_xs=list(xs)
    from mathutils import Matrix
    for scale,shift in ((.1,0.),(10.,0.),(100.,0.),(1.,10.),(1.,100.)):
        source=original.copy()
        source.transform(Matrix.Translation((shift,shift,shift)) @ Matrix.Scale(scale,4))
        source.update()
        xs=[float(__import__('struct').unpack('f',__import__('struct').pack('f',x*scale+shift))[0]) for x in original_xs]
        for v,x in zip(plan_obj.data.vertices,xs):v.co=(x,0.,0.)
        plan_obj.data.update();plan_obj.update_tag()
        V=[tuple(v.co) for v in source.vertices]
        expected=list(V)
        for e in source.edges:
            a,b=[V[j] for j in e.vertices]
            for x in xs:
                if min(a[0],b[0])<x<max(a[0],b[0]):
                    t=(x-a[0])/(b[0]-a[0]);expected.append(tuple(a[k]+t*(b[k]-a[k]) for k in range(3)))
        expected=canonical_points(expected)
        for mode in ("cut","cleaned","projected"):
            label=f"Scale {scale}, offset {shift}, {mode}"
            record(label,run_current(mode,mode!="cut"))
        record(f"Scale {scale}, offset {shift}, actual legacy 3.9.0",old39fn)
report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
            historical_sha256={n:sha256((legacy/n).read_bytes()).hexdigest() for n in ["ZBend_3.9.0_Triangle_Cutter.py","ZBend_4_0_9_rev2.py","ZBend_5_1_REUPLOAD_Generator.py"]},
            expected_unique=original_expected,stations=original_stations,results=reports)
report_path.write_text(json.dumps(report,indent=2))
print("HISTORY_REPORT",json.dumps(report),flush=True)
assert all(r["status"]=="EVALUATED" for r in reports), "Historical groups did not evaluate"

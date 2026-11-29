"""Controlled native D08 dispatcher benchmark, identical source/plan/cleanup.
Usage: blender ... --python this.py -- baseline.py report.json
Timing excludes building trees, updating inputs, extracting result mesh and checking.
"""
from pathlib import Path
import bpy, importlib.util, sys, json, time, statistics, math
from hashlib import sha256
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
baseline,out=map(Path,sys.argv[-2:])
spec=importlib.util.spec_from_file_location("z_bend_baseline",baseline)
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
z.require_target(bpy);bpy.ops.wm.read_factory_settings(use_empty=True)
# Read shared fixture helpers without running the A/B event loop.
source=(ROOT/"tests/blender_53_peel_ab.py").read_text()
exec(source[source.index("def evaluate(o):"):source.index("uv_check=z.build_cleanup_uv_witness")])
def tree(module,is_peel):
    def finish(g):g.finish();return g
    uv=finish(module.build_cleanup_uv_witness(bpy))
    one=finish(module.build_cleanup_one(bpy,uv))
    birth=finish(module.build_cut_birth(bpy))
    clean=finish(module.build_cleanup_slice_vertices(bpy,one))
    cut=finish(module.build_axis_cut(bpy))
    args=dict(guard=True,birth=birth,cleanup=clean)
    if is_peel:
        agreement=finish(module.build_cut_boundary_agreement(bpy))
        args["pair"]=finish(module.build_peel_pair(bpy,clean,agreement))
    repeat=finish(module.build_axis_repeat(bpy,cut,**args))
    plan=finish(module.build_finalized_plan_filter(bpy))
    return finish(module.build_island_slicing(bpy,plan,repeat,canonical=True))
groups=[tree(old,False),tree(z,True)]
window=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
adj=defaultdict(list)
for face in window.polygons:
    for loop in face.loop_indices:adj[window.loops[loop].edge_index].append(face.index)
eligible=[e.index for e in window.edges if len(adj[e.index])==2 and window.polygons[adj[e.index][0]].normal.angle(window.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)]
mesh=dissolve(window,{i for i in eligible if i%3==1})
plain=dissolve(window,set(eligible))
auto=[-.15625,-.04400695860385895,-.03300522267818451,-.02200348675251007,-.011001735925674438,0.,.011001735925674438,.02200348675251007,.033005207777023315,.04400697350502014,.15625]
cases=[]
def setup(label,src,stations):
    objects=[]
    for tag,g in zip(("test15","test16"),groups):
        po=bpy.data.objects.new(tag+" plan",bpy.data.meshes.new(tag+" plan"));bpy.context.scene.collection.objects.link(po)
        po.data.from_pydata([(x,0,0) for x in stations],[],[])
        a=po.data.attributes.new(z.MAP_X,"FLOAT","POINT");a.data.foreach_set("value",stations)
        h,i,o=z.stage(bpy,tag+" timing",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
        info=h.node("Actual rows","GeometryNodeObjectInfo");h.wire(info,Object=po,As_Instance=False)
        r=h.call("Native island dispatcher",g,geo=i["geo"],rows=h.output(info,"Geometry"),valid_in=True,cleanup=True)
        h.put(h.ins(o,"out"),r["cut"]);h.finish()
        ob=bpy.data.objects.new(tag+" timing mesh",src.copy());bpy.context.scene.collection.objects.link(ob)
        mod=ob.modifiers.new("Actual D08","NODES");mod.node_group=h.tree
        objects.append((ob,po))
    return objects
def signature(m):
    tol=1e-6
    def xyz(p):return tuple(p)
    vs=[v.co.copy() for v in m.vertices]
    return vs,len(m.edges),len(m.polygons),sum(f.area for f in m.polygons)
def same(a,b):
    return (len(a[0])==len(b[0]) and a[1:3]==b[1:3] and abs(a[3]-b[3])<1e-6
        and all(any((p-q).length<=1e-6 for q in b[0]) for p in a[0]))
base_cases=(("Original window / 11 cuts",window,auto),("Support dissolve / 11 cuts",mesh,auto),("Support dissolve / 33 cuts",mesh,[-.16+.32*i/32 for i in range(33)]),("All near-planar edges / 11 cuts",plain,auto))
large_cases=tuple((f"Support dissolve / {n} cuts",mesh,[-.16+.32*i/(n-1) for i in range(n)]) for n in (65,129))
for label,src,stations in (large_cases if "--large" in sys.argv else base_cases):
    objects=setup(label,src,stations)
    # Warm separately. Interleave versions. Move the entire plan by
    # between two well-separated valid station sets to force dirty evaluation.
    samples=[[],[]];matches=[];counts=None
    for trial in range(6):
        sig=[None,None]
        scale=1.0 if trial%2==0 else 0.8
        xs=[x*scale for x in stations]
        for j in ([0,1] if trial%2==0 else [1,0]):
            ob,po=objects[j]
            po.data.vertices.foreach_set("co",[c for x in xs for c in (x,0.,0.)])
            po.data.attributes[z.MAP_X].data.foreach_set("value",xs)
            po.data.update();ob.update_tag()
            t=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();ob.evaluated_get(dg);elapsed=time.perf_counter()-t
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            sig[j]=signature(m)
            bpy.data.meshes.remove(m)
            if trial:samples[j].append(elapsed)
        if trial:matches.append(same(*sig))
        print("PEEL_SAMPLE",label,trial,[len(v[0]) for v in sig],same(*sig),flush=True)
        counts=[len(sig[j][0]) for j in (0,1)]
    row=dict(case=label,points=len(src.vertices),faces=len(src.polygons),cuts=len(stations),matching=all(matches),output_points=counts,
        test15_ms=[s*1000 for s in samples[0]],test16_ms=[s*1000 for s in samples[1]])
    row["median15_ms"]=statistics.median(row["test15_ms"]);row["median16_ms"]=statistics.median(row["test16_ms"])
    row["ratio"]=row["median16_ms"]/max(row["median15_ms"],1e-12)
    cases.append(row);print("PEEL_BENCHMARK",json.dumps(row),flush=True)
    for ob,po in objects:
        for o in (ob,po):bpy.data.objects.remove(o,do_unlink=True)
report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
    baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),cases=cases)
out.write_text(json.dumps(report,indent=2))

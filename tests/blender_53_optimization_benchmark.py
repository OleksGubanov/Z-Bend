"""Native A/B timings of exact pre.5 reference and current D08. Args: -- reference.py report.json"""
from pathlib import Path
import bpy,sys,json,time,statistics,math,importlib.util
from mathutils import Vector
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
from hashlib import sha256
baseline,output=map(Path,sys.argv[-2:])
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy);bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path,key):
    s=importlib.util.spec_from_file_location(key,path);m=importlib.util.module_from_spec(s);sys.modules[key]=m;s.loader.exec_module(m);return m
mods=[load(baseline,"z_bend_reference"),z]
source=(ROOT/"tests/blender_53_peel_ab.py").read_text()
exec(source[source.index("def evaluate(o):"):source.index("uv_check=z.build_cleanup_uv_witness")])
def tree(module):
    def finish(g):g.finish();return g
    uv=finish(module.build_cleanup_uv_witness(bpy));one=finish(module.build_cleanup_one(bpy,uv))
    birth=finish(module.build_cut_birth(bpy));clean=finish(module.build_cleanup_slice_vertices(bpy,one));cut=finish(module.build_axis_cut(bpy))
    agree=finish(module.build_cut_boundary_agreement(bpy));pair=finish(module.build_peel_pair(bpy,clean,agree))
    repeat=finish(module.build_axis_repeat(bpy,cut,guard=True,birth=birth,cleanup=clean,pair=pair))
    plan=finish(module.build_finalized_plan_filter(bpy))
    return finish(module.build_island_slicing(bpy,plan,repeat,canonical=True))
groups=[tree(m) for m in mods]
window=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
adj=defaultdict(list)
for f in window.polygons:
    for li in f.loop_indices:adj[window.loops[li].edge_index].append(f.index)
eligible=[e.index for e in window.edges if len(adj[e.index])==2 and window.polygons[adj[e.index][0]].normal.angle(window.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)]
mesh=dissolve(window,{i for i in eligible if i%3==1})
def setup(label,src,xs):
    objects=[]
    for j,group in enumerate(groups):
        po=bpy.data.objects.new(str(j)+" plan",bpy.data.meshes.new(str(j)+" plan"));bpy.context.scene.collection.objects.link(po)
        po.data.from_pydata([(x,0,0) for x in xs],[],[])
        a=po.data.attributes.new(z.MAP_X,"FLOAT","POINT");a.data.foreach_set("value",xs)
        h,i,o=z.stage(bpy,str(j)+" timing",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
        info=h.node("Actual rows","GeometryNodeObjectInfo");h.wire(info,Object=po,As_Instance=False)
        r=h.call("Native island dispatcher",group,geo=i["geo"],rows=h.output(info,"Geometry"),valid_in=True,cleanup=True)
        h.put(h.ins(o,"out"),r["cut"]);h.finish()
        ob=bpy.data.objects.new(str(j)+" timing mesh",src.copy());bpy.context.scene.collection.objects.link(ob)
        mod=ob.modifiers.new("Actual D08","NODES");mod.node_group=h.tree;objects.append((ob,po))
    return objects
# Canonical indexed output; test compares exact mesh data, no internal temporary diagnostic attrs.
def signature(m):
    def fmt(v):return tuple(round(float(x),7) for x in v)
    ps=[fmt(v.co) for v in m.vertices]
    face_data=[];edges=[]
    for p in m.polygons:
        loop_data=tuple((ps[m.loops[k].vertex_index],tuple(fmt(u.data[k].uv) for u in m.uv_layers),fmt(m.corner_normals[k].vector)) for k in p.loop_indices)
        face_data.append((min(loop_data[i:]+loop_data[:i] for i in range(len(loop_data))),p.material_index,p.use_smooth))
    for e in m.edges:edges.append((tuple(sorted(ps[j] for j in e.vertices)),e.use_edge_sharp,e.use_seam))
    return sorted(ps),sorted(edges),sorted(face_data)
def copies(src,n):
    # All copies retain full authored data, no weld, translated instance
    # sources are applied only for construction of this test mesh.
    objects=[]
    for j in range(n):
        ob=bpy.data.objects.new("Benchmark source "+str(j),src.copy())
        bpy.context.scene.collection.objects.link(ob);ob.location.y=j*.75
        objects.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:ob.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    result=objects[0].data.copy()
    bpy.data.objects.remove(objects[0],do_unlink=True)
    return result
rows=[]
for label,src in (("original",window),("support_dissolve",mesh),("8_islands",copies(window,8)),("16_islands",copies(mesh,16))):
  for n in ((1,4,8,12,24) if "islands" not in label else (1,8,24)):
    xs=[-.16+.32*(j+1)/(n+1) for j in range(n)]
    obs=setup(label,src,xs);samples=[[],[]];same=[]
    for t in range(7):
        vals=[x*(1. if t%2==0 else .8) for x in xs]
        sig=[None]*2
        for j in [(t+k)%2 for k in range(2)]:
            ob,po=obs[j]
            po.data.vertices.foreach_set("co",[c for x in vals for c in (x,0.,0.)]);po.data.attributes[z.MAP_X].data.foreach_set("value",vals);po.data.update();ob.update_tag()
            ts=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();ob.evaluated_get(dg);elapsed=time.perf_counter()-ts
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            sig[j]=signature(m);bpy.data.meshes.remove(m)
            if t:samples[j].append(elapsed*1000)
        same.append(sig[0]==sig[1])
    row=dict(case=label,cuts=n,vertices=len(sig[0][0]),same=all(same),ms=[statistics.median(x) for x in samples],samples=samples)
    rows.append(row);print("OPT_PROBE",json.dumps(row),flush=True)
    for ob,po in obs:
      for o in (ob,po):bpy.data.objects.remove(o,do_unlink=True)
    output.write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")
if not all(r["same"] for r in rows):raise RuntimeError("D08 benchmark signature mismatch")

"""Pinned native D08 history and ablation benchmark. No timings across runners compared.
Args: -- <directory of exact refs> <mode/history|ablation> <fixture> <report>.
Historical pre.4/TEST14/15 can differ in topology from pre.5 (record, not reject).
Each newer candidate must preserve pre.5 mesh, UV, normals and edge attributes.
"""
import sys,json,time,statistics,math,importlib.util,inspect,types
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
refs,mode,fixture_name,out=sys.argv[sys.argv.index("--")+1:]
refs=Path(refs);out=Path(out)
z.require_target(bpy)
assert bpy.app.build_hash.decode()=="02f0899d78e3"
bpy.ops.wm.read_factory_settings(use_empty=True)
source=(ROOT/"tests/blender_53_peel_ab.py").read_text()
exec(source[source.index("def evaluate(o):"):source.index("uv_check=z.build_cleanup_uv_witness")])
base=(ROOT/"tests/blender_53_optimization_benchmark.py").read_text()
exec(base[base.index("def signature(m):"):base.index("rows=[]")])
def load(path,key,flags=None):
    if flags:
        s=path.read_text()
        for flag,val in flags.items():
            old=next(line for line in s.splitlines() if line.startswith(flag+" = "))
            s=s.replace(old,flag+" = "+str(val),1)
        m=types.ModuleType(key);m.__file__=str(path);sys.modules[key]=m
        exec(compile(s,str(path),"exec"),m.__dict__)
        return m,sha256(s.encode()).hexdigest()
    spec=importlib.util.spec_from_file_location(key,path)
    m=importlib.util.module_from_spec(spec);sys.modules[key]=m;spec.loader.exec_module(m)
    return m,sha256(path.read_bytes()).hexdigest()
if mode=="history":
    specs=[(name,refs/(name+".py"),None) for name in ("pre4","test14","test15","pre5","test17","test18")]+[("test19",ROOT/"z_bend.py",None)]
else:
    # Factorized toggles: current TEST 19 defaults plus each standalone change.
    settings=dict(OPT_BATCH=False,OPT_ISLANDS=False,OPT_MASK_ORIGIN=False,OPT_MASK_ELIGIBILITY=False,OPT_FACE_SCAN=False)
    specs=[("pre5",refs/"pre5.py",None),("test17",refs/"test17.py",None),("test18",refs/"test18.py",None),("test19",ROOT/"z_bend.py",None)]
    for label,flag in (("batch","OPT_BATCH"),("island","OPT_ISLANDS"),("birth_mask","OPT_MASK_ORIGIN"),("topology_mask","OPT_MASK_ELIGIBILITY"),("face_scan","OPT_FACE_SCAN")):
        specs.append((label,ROOT/"z_bend.py",dict(settings,**{flag:True})))
modules=[];digests={}
for j,(name,path,flags) in enumerate(specs):
    mod,digest=load(path,"zb_perf_"+str(j),flags);modules.append((name,mod));digests[name]=digest
names=[name for name,_ in modules]
def tree(module):
    def finish(g):g.finish();return g
    cut=finish(module.build_axis_cut(bpy))
    kwargs={"guard":True}
    if hasattr(module,"build_cleanup_one"):
        uv=finish(module.build_cleanup_uv_witness(bpy))
        one=finish(module.build_cleanup_one(bpy,uv))
        birth=finish(module.build_cut_birth(bpy))
        clean=finish(module.build_cleanup_slice_vertices(bpy,one))
        kwargs.update(birth=birth,cleanup=clean)
        if hasattr(module,"build_peel_pair"):
            agree=finish(module.build_cut_boundary_agreement(bpy));kwargs["pair"]=finish(module.build_peel_pair(bpy,clean,agree))
    repeat=finish(module.build_axis_repeat(bpy,cut,**kwargs))
    plan=finish(module.build_finalized_plan_filter(bpy))
    return finish(module.build_island_slicing(bpy,plan,repeat,canonical=True))
groups=[tree(m) for _,m in modules]
window=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
adj=defaultdict(list)
for f in window.polygons:
    for li in f.loop_indices:adj[window.loops[li].edge_index].append(f.index)
eligible=[e.index for e in window.edges if len(adj[e.index])==2 and window.polygons[adj[e.index][0]].normal.angle(window.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)]
mesh=dissolve(window,{i for i in eligible if i%3==1})
src={"original":window,"support_dissolve":mesh}.get(fixture_name)
if src is None:src=copies(window if fixture_name=="8_islands" else mesh,8 if fixture_name=="8_islands" else 16)
def setup(xs):
    objects=[]
    for j,(name,group) in enumerate(zip(names,groups)):
        po=bpy.data.objects.new(name+" plan",bpy.data.meshes.new(name+" plan"));bpy.context.scene.collection.objects.link(po)
        po.data.from_pydata([(x,0,0) for x in xs],[],[])
        po.data.attributes.new(z.MAP_X,"FLOAT","POINT").data.foreach_set("value",xs)
        h,i,o=z.stage(bpy,name+" timing",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
        info=h.node("Actual rows","GeometryNodeObjectInfo");h.wire(info,Object=po,As_Instance=False)
        arg=dict(geo=i["geo"],rows=h.output(info,"Geometry"),valid_in=True)
        if "cleanup" in group.io:arg["cleanup"]=True
        r=h.call("Actual dispatcher",group,**arg)
        h.put(h.ins(o,"out"),r["cut"]);h.finish()
        ob=bpy.data.objects.new(name+" timing mesh",src.copy());bpy.context.scene.collection.objects.link(ob)
        ob.modifiers.new("Actual D08","NODES").node_group=h.tree
        objects.append((ob,po))
    return objects
counts=(1,4,8,12,24) if mode=="history" and "islands" not in fixture_name else ((1,8,24) if mode=="history" else (8,))
rows=[]
for n in counts:
    xs=[-.16+.32*(j+1)/(n+1) for j in range(n)]
    obs=setup(xs);samples=[[] for _ in names];same=[True]*len(names);nonempty=[True]*len(names)
    rep=7 if "islands" not in fixture_name else 5
    sizes=None
    for t in range(rep):
        vals=[x*(1. if t%2==0 else .8) for x in xs]
        sig=[None]*len(names)
        sizes=[None]*len(names)
        for j in [(t+k)%len(names) for k in range(len(names))]:
            ob,po=obs[j]
            po.data.vertices.foreach_set("co",[c for x in vals for c in (x,0.,0.)])
            po.data.attributes[z.MAP_X].data.foreach_set("value",vals);po.data.update();ob.update_tag()
            ts=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();ob.evaluated_get(dg);elapsed=time.perf_counter()-ts
            m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            sig[j]=signature(m);sizes[j]=[len(m.vertices),len(m.edges),len(m.polygons)];nonempty[j]&=bool(m.polygons)
            bpy.data.meshes.remove(m)
            if t:samples[j].append(elapsed*1000)
        ref=sig[names.index("pre5")]
        same=[a and b==ref for a,b in zip(same,sig)]
    row=dict(fixture=fixture_name,cuts=n,versions=names,ms=[statistics.median(v) for v in samples],samples=samples,counts=sizes,same_pre5=same,nonempty=nonempty)
    print("HISTORY_PERF",json.dumps(row),flush=True);rows.append(row)
    for ob,po in obs:
        for o in (ob,po):bpy.data.objects.remove(o,do_unlink=True)
    out.write_text(json.dumps(dict(mode=mode,version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=digests,cases=rows),indent=2)+"\n")
    for j,name in enumerate(names):
        if name not in {"pre4","test14","test15"}:
            assert nonempty[j] and same[j],(fixture_name,n,name,"changed output vs pre.5")

"""Direct public root pre.5 vs performance candidate, exact canonical indexed faces and user data.
Arguments: -- /path/to/pre5/z_bend.py /path/to/report.json
Uses native Blender 5.3.0 plus the same public authored fixtures.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import sys,json,math,importlib.util,time
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
baseline,output=map(Path,sys.argv[-2:])
spec=importlib.util.spec_from_file_location("z_bend_reference",baseline)
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
z.require_target(bpy);bpy.ops.wm.read_factory_settings(use_empty=True)
source=(ROOT/"tests/blender_53_peel_ab.py").read_text()
exec(source[source.index("def evaluate(o):"):source.index("uv_check=z.build_cleanup_uv_witness")])
def fmt(v):
    if isinstance(v,(float,int,bool)):return round(v,7) if isinstance(v,float) else v
    return tuple(fmt(x) for x in v)
def getval(x):
    if hasattr(x,"value"):return fmt(x.value)
    if hasattr(x,"vector"):return fmt(x.vector)
    if hasattr(x,"color"):return fmt(x.color)
    return None
def signature(m):
    # Explicit arbitrary authored attribute payload, plus all UV layers,
    # intrinsic attributes and actual final triangulation with multiplicity.
    attrs={}
    for a in m.attributes:
        if a.name.startswith("QA "):attrs.setdefault(a.domain,[]).append((a.name,a))
    for group in attrs.values():group.sort(key=lambda v:v[0])
    def user(domain,k):return tuple((n,getval(a.data[k])) for n,a in attrs.get(domain,[]))
    ps=[(fmt(v.co),user("POINT",v.index)) for v in m.vertices]
    faces=[];edges=[]
    for p in m.polygons:
        loops=tuple((ps[m.loops[k].vertex_index],tuple((u.name,fmt(u.data[k].uv)) for u in m.uv_layers),fmt(m.corner_normals[k].vector),user("CORNER",k)) for k in p.loop_indices)
        faces.append((min(loops[i:]+loops[:i] for i in range(len(loops))),m.materials[p.material_index].name if m.materials and m.materials[p.material_index] else "",p.use_smooth,user("FACE",p.index)))
    for e in m.edges:edges.append((tuple(sorted(ps[j] for j in e.vertices)),e.use_edge_sharp,e.use_seam,user("EDGE",e.index)))
    return dict(points=Counter(ps),edges=Counter(edges),faces=Counter(faces),attrs=sorted((a.name,a.domain,a.data_type) for a in m.attributes if a.name.startswith("QA ")),uvs=[a.name for a in m.uv_layers],custom_normals=m.has_custom_normals)
def mark(src):
    for domain,name in (("POINT","QA Point"),("EDGE","QA Edge"),("FACE","QA Face"),("CORNER","QA Corner")):
        a=src.attributes.new(name,"FLOAT",domain)
        a.data.foreach_set("value",[float(k%13)/16. for k in range(len(a.data))])
    uv=src.uv_layers.new(name="QA second UV")
    for l in src.loops:
        p=src.vertices[l.vertex_index].co
        uv.data[l.index].uv=(p.x*.2+.3,p.z*.25+.4)
    return src
# Source attributes are copied from the exact same prepared mesh to both roots.
window=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
adj=defaultdict(list)
for f in window.polygons:
    for li in f.loop_indices:adj[window.loops[li].edge_index].append(f.index)
eligible=[e.index for e in window.edges if len(adj[e.index])==2 and window.polygons[adj[e.index][0]].normal.angle(window.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)]
dissolved=dissolve(window,{k for k in eligible if k%3==1})
whole=dissolve(window,set(eligible))
models={"window":mark(window),"support_dissolve":mark(dissolved),"all_planar":mark(whole)}
for name in ("wall_3m","wall_opening","wall_thick","awning","cornice"):
    models[name]=mark(qa.source_mesh(qa.ASSETS/qa.MODELS[name][0],qa.MODELS[name][1]))
# Explicit original island dispatch regression: preserve separate components
# and arbitrary user-domain data across joined instance accumulation.
def multi_fixture(src,n):
    vals=[]
    for j in range(n):
        ob=bpy.data.objects.new("Original island "+str(j),src.copy())
        bpy.context.scene.collection.objects.link(ob);ob.location.y=j*.75
        vals.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in vals:ob.select_set(True)
    bpy.context.view_layer.objects.active=vals[0];bpy.ops.object.join()
    result=vals[0].data.copy();bpy.data.objects.remove(vals[0],do_unlink=True)
    return result
multi_source=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
models["window_4_islands"]=mark(multi_fixture(multi_source,4))
models["window_8_islands"]=mark(multi_fixture(multi_source,8))

# One independent generated copy of each root. Public defaults/sockets must match.
objects=[]
for module in (old,z):
    obj=bpy.data.objects.new(module.TEST_BUILD,models["window"].copy());bpy.context.scene.collection.objects.link(obj)
    mod,report=module.generate(obj)
    assert not report["errors"],report["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    objects.append((obj,mod,ids))
reference_ids=objects[0][2].copy()
if "bend_mode" in reference_ids and "thickness_compensation" in objects[1][2]:
    # Historical Offset Bend and the new Main=100% occupy the same ID.
    # These fixtures leave both zones inactive. Never skip an ID check.
    assert old.BY_KEY["bend_mode"].default=="Offset Bend"
    assert z.BY_KEY["thickness_compensation"].default==100.
    assert z.BY_KEY["thickness_zones"].default==(0.,0.)
    reference_ids["thickness_compensation"]=reference_ids.pop("bend_mode")
assert reference_ids=={k:objects[1][2][k] for k in reference_ids},"Existing public socket IDs changed"
rows=[]
def record(label,settings,src):
    results=[];warnings=[];stats=[]
    for ob,mod,ids in objects:
        ob.data=src
        for p,v in settings.items():getattr(mod.properties.inputs,ids[p]).value=v
        m=evaluate(ob)
        results.append(signature(m));warnings.append([x.message for x in mod.node_warnings])
        stats.append([len(m.vertices),len(m.edges),len(m.polygons)])
        bpy.data.meshes.remove(m)
    a,b=results
    diff=[k for k in a if a[k]!=b[k]]
    row=dict(case=label,status="PASS" if not diff and warnings[0]==warnings[1] else "FAIL",settings=settings,counts=stats,different=diff,warnings=warnings)
    if diff:
        for k in diff:
            if isinstance(a[k],Counter):row[k+"_unmatched"]=[sum((a[k]-b[k]).values()),sum((b[k]-a[k]).values())]
    rows.append(row);print("PRE5_EQ",json.dumps(row),flush=True)
    output.write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")
def defaults():
    return dict(axis="Z",angle=math.pi/2,length=(1.5,0.),setback=(.5,0.),segments=8,cleanup_cuts=True,triangulate=False,tri_method="Beauty",support_start=False,support_end=False,bounds_mode="Auto",preview="Result",support_placement="Planar",support_gap=(.02,0.),profile=.5,mirror_x=False,mirror_y=False,mirror_z=False)
for name,data in models.items():
    opts=[]
    if name in ("window","support_dissolve","all_planar"):
        for n in (1,6,7,8,12,24):
            opts.append((f"sliced/{n}",dict(segments=n,preview="Sliced Mesh")))
        for n in (6,7,8,12,24):
            for method in ("Beauty","Symmetric","Symmetric Alternate"):
                opts.append((f"{method}/{n}",dict(segments=n,triangulate=True,tri_method=method)))
        for placement in ("Planar","Follow Profile"):
            for method in ("Beauty","Symmetric","Symmetric Alternate"):
                opts.append((f"{placement}/{method}",dict(triangulate=True,tri_method=method,support_start=True,support_end=True,support_placement=placement)))
        lo=[min(v.co[k] for v in data.vertices) for k in range(3)];hi=[max(v.co[k] for v in data.vertices) for k in range(3)]
        extent=[b-a for a,b in zip(lo,hi)]
        opts.extend((("custom/sliced",dict(bounds_mode="Custom",bounds_min=tuple(lo[k]+extent[k]*.1 for k in range(3)),bounds_max=tuple(hi[k]-extent[k]*.1 for k in range(3)),preview="Sliced Mesh")),
                     ("custom/symmetric",dict(bounds_mode="Custom",bounds_min=tuple(lo[k]+extent[k]*.1 for k in range(3)),bounds_max=tuple(hi[k]-extent[k]*.1 for k in range(3)),triangulate=True,tri_method="Symmetric")),
                     ("legacy_off",dict(cleanup_cuts=False,triangulate=True,tri_method="Symmetric"))))
    else:
        opts.extend((("untriangulated",{}),("sliced",dict(preview="Sliced Mesh")),("symmetric",dict(triangulate=True,tri_method="Symmetric")),("alternate",dict(triangulate=True,tri_method="Symmetric Alternate")),("beauty",dict(triangulate=True,tri_method="Beauty")),("supports_y",dict(axis="Y",support_start=True,support_end=True,triangulate=True,tri_method="Symmetric"))))
    for label,patch in opts:
        settings=defaults();settings.update(patch)
        if settings["bounds_mode"]=="Auto":
            # Reset hidden custom values, which must not affect Auto.
            settings.update(bounds_min=(-1.,-1.,-1.),bounds_max=(1.,1.,1.))
        record(name+"/"+label,settings,data)
if any(x["status"]!="PASS" for x in rows):raise RuntimeError("Root pre.5 equivalence failed; see per-domain mismatch counts")

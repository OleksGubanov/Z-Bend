"""Actual Blender 5.3 two-modifier stack, immutable FALSE domain and per-part data.

One public node tree is shared by two modifiers, each with independent
Selectivity, Anchor, Bend settings. Verify both stack orders against the
same independently evaluated geometry. No source mesh or user attribute
is rewritten. -- <report.json> [-- optional: old source via --source PATH]
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys, json, math, importlib.util
import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
if "--source" in sys.argv:
    source=Path(sys.argv[sys.argv.index("--source")+1])
    spec=importlib.util.spec_from_file_location("zb_reference",source)
    z=importlib.util.module_from_spec(spec);sys.modules[spec.name]=z;spec.loader.exec_module(z)
else: source=ROOT/"z_bend.py"
dest=Path(sys.argv[-1])
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
bpy.ops.wm.read_factory_settings(use_empty=True)

# Two independently bendable frame islands, a third excluded face, and
# original loose wire/point data. Distinct materials and two UV layers.
verts=[];faces=[];parts=[]
for part,(dx,dy,dz) in ((1,(0.,0.,0.)),(2,(5.,.375,3.))):
    start=len(verts)
    coords=[(-1.5,0,0),(1.5,0,0),(1.5,0,2),(-1.5,0,2),
            (-1.15,0,.3),(1.15,0,.3),(1.15,0,1.7),(-1.15,0,1.7)]
    verts.extend([(x+dx,y+dy,h+dz) for x,y,h in coords])
    faces.extend([tuple(start+j for j in f) for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    parts.extend([part]*4)
start=len(verts);verts.extend([(12,1,0),(13,1,0),(13,1,1),(12,1,1)])
faces.append(tuple(range(start,start+4)));parts.append(3)
start=len(verts);verts.extend([(17.,2.,.1),(18.,2.,.2),(19.,3.,.3)])
mesh=bpy.data.meshes.new("Selective stack fixture")
mesh.from_pydata(verts,[(start,start+1)],faces);mesh.update()
for label,typ,domain,vals in (
    ("QA Part","INT","FACE",parts),
    ("Bend_1","BOOLEAN","FACE",[p==1 for p in parts]),
    ("Bend_2","BOOLEAN","FACE",[p==2 for p in parts]),
    ("QA Point","FLOAT","POINT",[k/32 for k in range(len(mesh.vertices))]),
    ("QA Edge","FLOAT","EDGE",[k/32 for k in range(len(mesh.edges))]),
    ("QA Face","FLOAT","FACE",[k/16 for k in range(len(mesh.polygons))]),
    ("QA Corner","FLOAT","CORNER",[k/64 for k in range(len(mesh.loops))]),
):
    a=mesh.attributes.new(label,typ,domain);a.data.foreach_set("value",vals)
for name in ("UV Main","UV Secondary"):
    uv=mesh.uv_layers.new(name=name)
    for l in mesh.loops:
        v=mesh.vertices[l.vertex_index].co
        uv.data[l.index].uv=(v.x*.13+(.1 if name=="UV Main" else .2),v.z*.21)
for p in range(3):mesh.materials.append(bpy.data.materials.new("Part %d"%(p+1)))
for f in mesh.polygons:f.material_index=parts[f.index]-1;f.use_smooth=f.index%2==0
for e in mesh.edges:e.use_edge_sharp=e.index%3==0;e.use_seam=e.index%4==0
mesh.update()

def partition(m):
    # Canonical records by authored face ID. All untouched coordinates and
    # user data compare exactly, not just tolerance or counts.
    attrs=defaultdict(list)
    for a in m.attributes:
        if a.name.startswith("QA ") or a.name in ("Bend_1","Bend_2"):
            attrs[a.domain].append(a)
    for vals in attrs.values():vals.sort(key=lambda a:a.name)
    def values(domain,k):return tuple((a.name,a.data[k].value) for a in attrs[domain])
    pp=[(tuple(v.co),values("POINT",v.index)) for v in m.vertices]
    result={p:{d:Counter() for d in ("p","e","f")} for p in range(4)}
    ep=defaultdict(set);vp=defaultdict(set)
    for poly in m.polygons:
        p=m.attributes["QA Part"].data[poly.index].value
        assert p in (1,2,3),("lost face identity",p)
        assert m.attributes["Bend_1"].data[poly.index].value==(p==1),("Bend_1 changed",p)
        assert m.attributes["Bend_2"].data[poly.index].value==(p==2),("Bend_2 changed",p)
        loopdata=[]
        for k in poly.loop_indices:
            l=m.loops[k];ep[l.edge_index].add(p);vp[l.vertex_index].add(p)
            loopdata.append((pp[l.vertex_index],tuple((uv.name,tuple(uv.data[k].uv)) for uv in m.uv_layers),
                tuple(round(x,7) for x in m.corner_normals[k].vector),values("CORNER",k)))
        loops=tuple(loopdata)
        record=(min(loops[j:]+loops[:j] for j in range(len(loops))),
                m.materials[poly.material_index].name,poly.use_smooth,values("FACE",poly.index))
        result[p]["f"][record]+=1
    for e in m.edges:
        ids=ep[e.index] or {0}
        assert len(ids)==1,("cross-island edge",ids)
        p=next(iter(ids))
        data=(tuple(sorted(pp[j] for j in e.vertices)),e.use_seam,e.use_edge_sharp,values("EDGE",e.index))
        result[p]["e"][data]+=1
    for v in m.vertices:
        ids=vp[v.index] or {0}
        assert len(ids)==1,("cross-island point",ids)
        result[next(iter(ids))]["p"][pp[v.index]]+=1
    return result

def equal(a,b,label,parts=(0,1,2,3)):
    for p in parts:
        if a[p]!=b[p]:
            for d in a[p]:
                if a[p][d]!=b[p][d]:
                    print("DIFF",label,p,d,list((a[p][d]-b[p][d]).items())[:1],list((b[p][d]-a[p][d]).items())[:1],flush=True)
        assert a[p]==b[p],(label,p,{d:(sum((a[p][d]-b[p][d]).values()),sum((b[p][d]-a[p][d]).values())) for d in a[p] if a[p][d]!=b[p][d]})

obj=bpy.data.objects.new("Shared-tree stack",mesh)
bpy.context.scene.collection.objects.link(obj)
obj.location=(3.,2.,1.);obj.rotation_euler.z=.3
bpy.context.view_layer.update();matrix=obj.matrix_world.copy()
mod,report=z.generate(obj);assert not report["errors"],report["errors"]
tree=mod.node_group
ids=json.loads(tree["Z_Bend_public_socket_ids"])
desc=next(s.description for s in tree.interface.items_tree if s.item_type=="SOCKET" and s.identifier==ids["cleanup_cuts"])
assert "experimental" not in desc.lower(),("approved cleanup still called experimental",desc)
baseline=partition(mesh)
rows=[]
def configure(mod,part,**kw):
    data=dict(axis="Z",invert=False,angle=math.pi/2,length=(1.5,0.),setback=(.5,0.),segments=8,
              triangulate=True,tri_method="Symmetric",cleanup_cuts=True,
              origin_anchor="Start",anchor_offset=(0.,0.,0.),preview="Result")
    data.update(kw)
    for k,v in data.items():getattr(mod.properties.inputs,ids[k]).value=v
    mask=getattr(mod.properties.inputs,ids["selective"])
    if part:
        mask.type="ATTRIBUTE";mask.attribute_name=f"Bend_{part}"
    else:
        mask.type="VALUE";mask.value=False

def evaluated(allow_warnings=False):
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    eo=obj.evaluated_get(dg);m=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try: result=partition(m)
    finally:eo.to_mesh_clear()
    if not allow_warnings:
        for mod in obj.modifiers: assert not mod.node_warnings,[w.message for w in mod.node_warnings]
    assert obj.matrix_world==matrix
    equal(partition(mesh),baseline,"input data mutation")
    return result

def record(label,**details):
    rows.append(dict(case=label,**details))
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(dict(version=bpy.app.version,hash=bpy.app.build_hash.decode(),source_sha256=sha256(source.read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")
    print("ZB_SELECTIVE_STACK",label,"PASS",flush=True)

# All four anchors; selected result changes while the exact untouched
# quad, other future bend island, loose edge and loose point remain intact.
for anchor in ("Start","Middle","End","Corner"):
    configure(mod,1,origin_anchor=anchor,anchor_offset=(.25,-.5,.125))
    out=evaluated()
    equal(out,baseline,anchor,(0,2,3))
    assert out[1]!=baseline[1] and len(out[1]["f"])>len(baseline[1]["f"])
    record("single/"+anchor,bypass_exact=True)

# Both selected groups must be equivalent to individually evaluated Result.
A=dict(angle=math.pi/2,origin_anchor="Corner",anchor_offset=(.125,-.375,.625),tri_method="Symmetric")
B=dict(angle=-math.pi/3,origin_anchor="End",anchor_offset=(4.5,2.,3.5),segments=6,
       invert=True,tri_method="Beauty")
configure(mod,1,**A);first=evaluated()
configure(mod,2,**B);second=evaluated()
equal(first,baseline,"A independent bypass",(0,2,3))
equal(second,baseline,"B independent bypass",(0,1,3))
expected={0:baseline[0],1:first[1],2:second[2],3:baseline[3]}
for a,b,sa,sb in ((1,2,A,B),(2,1,B,A)):
    configure(mod,a,**sa)
    before=evaluated()
    equal(before,first if a==1 else second,"Repeated independent result")
    other=obj.modifiers.new("Independent Z-Bend","NODES");other.node_group=tree
    configure(other,b,**sb)
    out=evaluated()
    equal(out,before,"First result unchanged by second",(0,a,3))
    equal(out,expected,"Independent results combined")
    record(f"stack/{a}-{b}",first_unchanged=True,independent_geometry_equal=True,loose_unchanged=True)
    # The second modifier's FALSE branch passes exactly.
    configure(other,0,**sb);equal(evaluated(),before,"all-False second")
    record(f"stack/{a}-{b}/all_false",exact=True)
    # A real invalid deformation must leave the previous stack untouched.
    configure(other,b,**dict(sb,angle=math.pi))
    equal(evaluated(allow_warnings=True),before,"invalid second raw pass")
    assert other.node_warnings
    record(f"stack/{a}-{b}/invalid_second",exact=True,warnings=[w.message for w in other.node_warnings])
    obj.modifiers.remove(other)
print("ZB_SELECTIVE_STACK",len(rows),"PASS",flush=True)

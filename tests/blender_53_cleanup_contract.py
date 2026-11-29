"""Native TEST 15 cleanup contract: provenance, topology, arbitrary data transfer, UV guard.
Run only exact target Blender 5.3.x. No imported user geometry required.
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json, math, sys, time
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
uv_check=z.build_cleanup_uv_witness(bpy);uv_check.finish()
one=z.build_cleanup_one(bpy,uv_check);one.finish()
classify=z.build_cleanup_slice_vertices(bpy,one);classify.finish()
birth=z.build_cut_birth(bpy);birth.finish()
support_birth=z.build_cut_birth(bpy,planar=True);support_birth.finish()
support_clean=z.build_cleanup_slice_vertices(bpy,one,planar=True);support_clean.finish()
rows=[]
def record(name,fn):
    try:
        data=fn();rows.append(dict(case=name,status="PASS",**data))
    except Exception as e:
        import traceback
        rows.append(dict(case=name,status="FAIL",error=str(e),traceback=traceback.format_exc()))
    print("CLEANUP_CONTRACT",json.dumps(rows[-1]),flush=True)

def obj_mesh(name,verts,faces):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces);m.update()
    return m

def evaluate(obj):
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    q=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    return q

def eval_group(mesh,sub,*,input_key="geo",**args):
    h,i,o=z.stage(bpy,"Test cleanup root",(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    sub_args={input_key:i["geo"],**args};temps=[]
    for k,v in list(sub_args.items()):
        if isinstance(v,bpy.types.Mesh):
            ob=bpy.data.objects.new("Reference "+k,v);bpy.context.scene.collection.objects.link(ob);temps.append(ob)
            info=h.node("Reference "+k,"GeometryNodeObjectInfo");h.wire(info,Object=ob,As_Instance=False);sub_args[k]=h.output(info,"Geometry")
    r=h.call("Native helper",sub,**sub_args)
    h.put(h.ins(o,"mesh"),r["mesh"] if "mesh" in r else r["mesh_out"])
    h.finish()
    ob=bpy.data.objects.new("Cleanup contract",mesh);bpy.context.scene.collection.objects.link(ob)
    mod=ob.modifiers.new("Native cleanup","NODES");mod.node_group=h.tree
    out=evaluate(ob)
    bpy.data.objects.remove(ob,do_unlink=True)
    for other in temps:bpy.data.objects.remove(other,do_unlink=True)
    return out

def fixture(*,kind="linear",mark=2,point_birth=1,edge_births=(1,1),nonlinear=False,seam=False,sharp=False,extra_attr=True):
    verts=[(-1.,-1.,0.),(0.,-1.,0.),(1.,-1.,0.),(1.,1.,0.),(0.,1.,0.),(-1.,1.,0.),(0.,0.,0.)]
    if kind=="corner":verts[6]=(0.,0.,.01)
    elif kind=="small":verts[6]=(0.,-1.+1.5e-6,0.)
    faces=[(0,1,6,4,5),(1,2,3,4,6)]
    if kind=="branch":
        verts.append((.3,.1,0.));faces=[(0,1,6,4,5),(1,2,7,6),(7,2,3,4,6)]
    if kind=="triangle":
        faces=[(0,1,6,4,5),(1,2,6),(2,3,4,6)]
    if kind=="nonplanar":verts[0]=(-1.,-1.,.01)
    m=obj_mesh(kind,verts,faces)
    a=m.attributes.new(z.CLEAN_CLASS,"INT","POINT");a.data.foreach_set("value",[0,1,0,0,1,0,mark]+[0]*(len(verts)-7))
    a=m.attributes.new(z.CLEAN_BIRTH,"INT","POINT");a.data.foreach_set("value",[0,1,0,0,1,0,point_birth]+[0]*(len(verts)-7))
    a=m.attributes.new(z.EDGE_BIRTH,"INT","EDGE")
    for e in m.edges:
        pair=set(e.vertices)
        a.data[e.index].value=edge_births[0] if pair=={1,6} else edge_births[1] if pair=={4,6} else 0
    for name in ("Primary UV","Secondary UV"):
        uv=m.uv_layers.new(name=name)
        uv.data.foreach_set("uv",[u for l in m.loops for u in ((.3,.4) if nonlinear and name=="Secondary UV" and l.vertex_index==6 else (verts[l.vertex_index][0]*.25+.5,verts[l.vertex_index][1]*.25+.5))])
    for domain,name in (("POINT","user_point"),("EDGE","user_edge"),("FACE","user_face"),("CORNER","user_corner")):
        a=m.attributes.new(name,"INT",""+domain);a.data.foreach_set("value",[100+i for i in range(len(a.data))])
    for name in ("front","back"):m.materials.append(bpy.data.materials.new(name))
    for p in m.polygons:p.material_index=p.index%2;p.use_smooth=True
    for e in m.edges:
        if 6 in e.vertices:
            e.use_seam=seam;e.use_edge_sharp=sharp
        elif tuple(sorted(e.vertices))==(0,1):
            e.use_seam=True;e.use_edge_sharp=True
    # Custom normals and UV layers on native payload. These are read from
    # actual surviving corners rather than comparing loop order.
    m.normals_split_custom_set([(0.,0.,1.) for _ in m.loops])
    m.update()
    return m

def identity_payload(m):
    pt=m.attributes["user_point"];fa=m.attributes["user_face"];co=m.attributes["user_corner"];ed=m.attributes["user_edge"]
    points={pt.data[v.index].value:tuple(v.co) for v in m.vertices}
    faces={fa.data[f.index].value:(f.material_index,f.use_smooth) for f in m.polygons}
    corners={co.data[l.index].value:(pt.data[l.vertex_index].value,
             tuple(tuple(uv.data[l.index].uv) for uv in m.uv_layers),tuple(m.corner_normals[l.index].vector)) for l in m.loops}
    edges={ed.data[e.index].value:(e.use_seam,e.use_edge_sharp) for e in m.edges}
    return points,faces,corners,edges

def single(name,removed,**opts):
    m=fixture(**opts);q=eval_group(m,one,normal=(1.,0.,0.))
    a,b=identity_payload(m),identity_payload(q)
    assert len(q.vertices)==len(m.vertices)-removed,(len(m.vertices),len(q.vertices))
    assert len(q.polygons)==len(m.polygons)
    assert b[1]==a[1]
    assert set(b[0])==set(a[0])-({106} if removed else set()),(a[0],b[0])
    assert all(b[0][k]==a[0][k] for k in b[0])
    for k,(point,uv,normal) in b[2].items():
        A=a[2][k]
        assert point==A[0] and uv==A[1],(k,A,b[2][k])
        assert math.dist(normal,A[2])<1e-5,(k,"custom normal",normal,A[2])
    assert all(a[3][k]==v for k,v in b[3].items())
    assert not any(attr.name.startswith("Z_Bend_Collapse") for attr in q.attributes)
    assert set(x.name for x in m.uv_layers)==set(x.name for x in q.uv_layers)
    return dict(before=len(m.vertices),after=len(q.vertices),faces=len(q.polygons),uv_layers=len(q.uv_layers),custom_normals=q.has_custom_normals)

for name,n,opts in [
    ("linear internal two faces",1,{}),("original point protected",0,{"mark":0}),
    ("authored edge intersection protected",0,{"mark":1}),("uncertain point protected",0,{"mark":3}),
    ("same positive cut ID required",0,{"edge_births":(1,2)}),
    ("one inherited original edge",0,{"edge_births":(0,1)}),
    ("two inherited original edges",0,{"edge_births":(0,0)}),
    ("unknown edge origin",0,{"edge_births":(-1,1)}),
    ("point from different cut",0,{"point_birth":2}),
    ("original point even with two newly created edges",0,{"point_birth":0}),
    ("unknown point with two newly created edges",0,{"point_birth":-1}),
    ("secondary UV nonlinearity protected",0,{"nonlinear":True}),("UV seam protected",0,{"seam":True}),
    ("sharp edge protected",0,{"sharp":True}),("noncollinear point protected",0,{"kind":"corner"}),
    ("very small existing edge protected",0,{"kind":"small"}),("branch junction protected",0,{"kind":"branch"}),
    ("nonplanar incident face protected",0,{"kind":"nonplanar"}),("triangular incidence protected",0,{"kind":"triangle"})
]:
    record(name,lambda name=name,n=n,opts=opts:single(name,n,**opts))

def actual_classification(planar):
    # Original surface and current cut plane at X=0. New mid vertex has
    # no source edge; true endpoints intersect authored horizontal edges.
    original=obj_mesh("Original immutable quad",[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)])
    m=fixture()
    attr=z.SUPPORT_BIRTH if planar else z.SLICE_BIRTH
    stamp=z.SUPPORT_BIRTH_X if planar else z.SLICE_BIRTH_X
    original.attributes.new(attr,"INT","POINT")
    original.attributes.new(stamp,"FLOAT","POINT")
    original.attributes.new(z.EDGE_BIRTH,"INT","EDGE")
    # Execute real birth node against actual before/after positions.
    if planar:
        m=eval_group(m,support_birth,input_key="mesh",prior=original,step=1,station=0.,p=(0.,0.,0.),n=(1.,0.,0.))
    else:
        m=eval_group(m,birth,input_key="mesh",prior=original,step=1,station=0.)
    values=Counter(v.value for v in m.attributes[attr].data);assert values=={0:4,1:3},values
    edge_values={(tuple(sorted(e.vertices))):m.attributes[z.EDGE_BIRTH].data[e.index].value for e in m.edges}
    assert {k for k,v in edge_values.items() if v==1}=={(1,6),(4,6)},edge_values
    assert all(v in (0,1) for v in edge_values.values()),edge_values
    if planar:q=eval_group(m,support_clean,reference=original,p=(0.,0.,0.),n=(1.,0.,0.))
    else:q=eval_group(m,classify,reference=original,plan=obj_mesh("station",[(0,0,0)],[]))
    assert len(q.vertices)==6
    values=Counter(v.value for v in q.attributes[z.CLEAN_CLASS].data)
    assert values=={0:4,1:2},values
    return dict(classes=dict(values),removed=1)
record("Source X provenance classification",lambda:actual_classification(False))
record("Planar support provenance classification",lambda:actual_classification(True))

def lineage_crossing():
    # First X cut exists before a second Y cut. Both sections of the
    # earlier cut edge must inherit ID 1, not the new cut's ID 2.
    verts=[(-1,-1,0),(0,-1,0),(1,-1,0),(1,1,0),(0,1,0),(-1,1,0)]
    prior=obj_mesh("First cut",verts,[(0,1,4,5),(1,2,3,4)])
    a=prior.attributes.new(z.SUPPORT_BIRTH,"INT","POINT")
    a.data.foreach_set("value",[0,1,0,0,1,0])
    prior.attributes.new(z.SUPPORT_BIRTH_X,"FLOAT","POINT")
    a=prior.attributes.new(z.EDGE_BIRTH,"INT","EDGE")
    for e in prior.edges:a.data[e.index].value=1 if set(e.vertices)=={1,4} else 0
    m=obj_mesh("Crossing cut",verts+[(-1,0,0),(0,0,0),(1,0,0)],[(0,1,7,6),(6,7,4,5),(1,2,8,7),(7,8,3,4)])
    out=eval_group(m,support_birth,input_key="mesh",prior=prior,step=2,station=1.,p=(0.,0.,0.),n=(0.,1.,0.))
    vals={tuple(sorted(e.vertices)):out.attributes[z.EDGE_BIRTH].data[e.index].value for e in out.edges}
    assert {k for k,v in vals.items() if v==1}=={(1,7),(4,7)},vals
    assert {k for k,v in vals.items() if v==2}=={(6,7),(7,8)},vals
    assert all(v>=0 for v in vals.values()),vals
    assert [v.value for v in out.attributes[z.SUPPORT_BIRTH].data]==[0,1,0,0,1,0,2,2,2]
    clean=eval_group(out,support_clean,reference=prior,p=(0.,0.,0.),n=(0.,1.,0.))
    assert len(clean.vertices)==len(out.vertices) and len(clean.polygons)==4
    return dict(edge_birth_counts=dict(Counter(vals.values())),junction_preserved=True)
record("Old cut edge split by different cut retains original ID",lineage_crossing)

def coplanar_existing_edge():
    # Existing edges coincident with the cut plane must be 0, not ID 1.
    prior=obj_mesh("Existing coplanar edge",[(0,-1,0),(1,-1,0),(1,1,0),(0,1,0)],[(0,1,2,3)])
    prior.attributes.new(z.SLICE_BIRTH,"INT","POINT")
    prior.attributes.new(z.SLICE_BIRTH_X,"FLOAT","POINT")
    prior.attributes.new(z.EDGE_BIRTH,"INT","EDGE")
    out=eval_group(prior.copy(),birth,input_key="mesh",prior=prior,step=1,station=0.)
    assert all(a.value==0 for a in out.attributes[z.EDGE_BIRTH].data)
    assert all(a.value==0 for a in out.attributes[z.SLICE_BIRTH].data)
    return dict(edge_count=len(out.edges),point_count=len(out.vertices))
record("Original edges on cut plane remain original",coplanar_existing_edge)


def public_root():
    original=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
    # Recreate historical selective dissolve on the real source fixture.
    from collections import defaultdict
    adj=defaultdict(list)
    for f in original.polygons:
        for l in f.loop_indices:adj[original.loops[l].edge_index].append(f.index)
    eligible={e.index for e in original.edges if len(adj[e.index])==2 and original.polygons[adj[e.index][0]].normal.angle(original.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)}
    for e in original.edges:e.use_edge_sharp=e.index not in eligible
    obj=bpy.data.objects.new("Root historical dissolve",original);bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    dec=obj.modifiers.new("Historical planar","DECIMATE");dec.decimate_type="DISSOLVE";dec.angle_limit=math.radians(.1);dec.delimit={"SHARP"}
    dec.use_dissolve_boundaries=False
    # Pre-4 input equivalent to the restored sharp flags (all false here).
    restored=evaluate(obj)
    obj.modifiers.remove(dec)
    for e in restored.edges:e.use_edge_sharp=False
    obj.data=restored
    mod,report=z.generate(obj)
    assert not report["errors"],report["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    assert getattr(mod.properties.inputs,ids["cleanup_cuts"]).value is True
    assert ids["origin_anchor"]=="Socket_53" and ids["placement"]=="Socket_29"
    def setval(**values):
        for k,v in values.items():getattr(mod.properties.inputs,ids[k]).value=v
    def snap(mode,**kw):
        setval(preview=mode,**kw)
        result=evaluate(obj)
        assert not mod.node_warnings,[(w.message,w.type) for w in mod.node_warnings]
        return result
    result=[]
    for custom in (False,True):
        mins=[min(v.co[k] for v in restored.vertices) for k in range(3)]
        maxs=[max(v.co[k] for v in restored.vertices) for k in range(3)]
        delta=[b-a for a,b in zip(mins,maxs)]
        setval(bounds_mode="Custom" if custom else "Auto",bounds_min=tuple(mins[k]+delta[k]*(.1 if k==0 else .2) for k in range(3)),
                bounds_max=tuple(maxs[k]-delta[k]*(.1 if k==0 else .2) for k in range(3)))
        off=snap("Sliced Mesh",cleanup_cuts=False);on=snap("Sliced Mesh",cleanup_cuts=True)
        assert len(on.vertices)<len(off.vertices),(custom,len(off.vertices),len(on.vertices))
        assert len(on.polygons)==len(off.polygons)
        assert all(any((v.co-w.co).length<=1e-6 for w in off.vertices) for v in on.vertices)
        assert all(not at.name.startswith("Z_Bend_") for at in on.attributes)
        cutters_off=snap("Slicing Cutters",cleanup_cuts=False);cutters_on=snap("Slicing Cutters",cleanup_cuts=True)
        assert Counter(tuple(v.co) for v in cutters_off.vertices)==Counter(tuple(v.co) for v in cutters_on.vertices)
        out=snap("Result",cleanup_cuts=True,triangulate=False)
        for method in ("Beauty","Symmetric","Symmetric Alternate"):
            tri=snap("Result",triangulate=True,tri_method=method)
            assert all(len(p.vertices)==3 for p in tri.polygons),(method,len(tri.vertices))
            assert len(tri.vertices)==len(out.vertices)
        result.append(dict(custom=custom,raw=len(off.vertices),clean=len(on.vertices),faces=len(on.polygons),tri=len(tri.polygons)))
    # Actual support paths, Follow Profile and Planar, run before D11.
    support=[]
    for placement in ("Follow Profile","Planar"):
        for enabled in (False,True):
            out=snap("Result",cleanup_cuts=enabled,triangulate=False,support_start=True,support_end=True,support_gap=(.02,0.),support_placement=placement)
            support.append(dict(placement=placement,cleanup=enabled,vertices=len(out.vertices),faces=len(out.polygons)))
    setval(cleanup_cuts=True,preview="Result",triangulate=True,tri_method="Symmetric",support_start=False,support_end=False)
    expected=evaluate(obj);bpy.ops.object.modifier_apply(modifier=mod.name)
    assert len(obj.data.vertices)==len(expected.vertices)
    assert len(obj.data.polygons)==len(expected.polygons)
    assert not any(a.name.startswith("Z_Bend_") for a in obj.data.attributes)
    return dict(bounds=result,support=support,actual_apply=True)
record("Public root Auto Custom preview result supports and Apply",public_root)
report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
Path(sys.argv[-1]).write_text(json.dumps(report,indent=2))
if any(r["status"]=="FAIL" for r in rows):raise RuntimeError("Cleanup contract failures")

"""Actual Blender 5.3-only tests of assembled initial stage groups.
Run through tools/run_generator_checks.py. Not complete V01–V16."""
import bpy
import json
import math
import sys
import traceback
from collections import Counter
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy)

CASES=[]
def run(case,fn):
    try:
        result=fn()
        CASES.append(dict(case=case,status="PASS",details=result))
    except Exception as exc:
        CASES.append(dict(case=case,status="FAIL",reason=str(exc),trace=traceback.format_exc(limit=8)))
    print("ZB_GENERATOR_CASE "+json.dumps(CASES[-1],allow_nan=False),flush=True)

def mesh(name,verts,faces=(),edges=()):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,edges,faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    return o

def evaluate(obj,child,output,**values):
    h,inputs,o=z.stage(bpy,"Test "+child.tree["Z_Bend_stage"],(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
    if "geo" in child.io:values["geo"]=inputs["geo"]
    # A callable value builds a real field in the wrapper, not a Python mesh edit.
    for key,v in list(values.items()):
        if callable(v):values[key]=v(h)
    x=h.call("Stage under test",child,**values)[output]
    h.put(h.ins(o,"out"),x);child.finish();h.finish()
    mod=obj.modifiers.new("Stage under test","NODES");mod.node_group=h.tree
    try:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
        out=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        if out is None:raise AssertionError("no evaluated mesh")
        try:
            return dict(verts=[tuple(v.co) for v in out.vertices],
                        faces=[tuple(f.vertices) for f in out.polygons],
                        edges=[tuple(e.vertices) for e in out.edges],
                        area=sum(f.area for f in out.polygons))
        finally:ev.to_mesh_clear()
    finally:obj.modifiers.remove(mod)

def key(v):return tuple(round(x,5) for x in v)

def public_build():
    o=mesh("Interface fixture",[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)])
    mod,report=z.generate(o)
    assert report["status"]=="INCOMPLETE",report
    assert report["build_graph"]=="ASSEMBLED_UNVERIFIED",report
    assert not report["manual_qa_ready"] and not mod.show_viewport and not mod.show_render
    tree=mod.node_group
    ids=json.loads(tree["Z_Bend_public_socket_ids"])
    sockets=[s for s in tree.interface.items_tree if s.item_type=="SOCKET" and s.in_out=="INPUT"]
    assert len(sockets)==42,[(s.name,s.identifier) for s in sockets]
    assert [s.identifier for s in sockets[1:]]==[ids[p.key] for p in z.PARAMS]
    for p in z.PARAMS:
        s=next(s for s in sockets if s.identifier==ids[p.key])
        assert s.name==p.label
        assert s.bl_socket_idname==z.TYPES[p.kind],(p.key,s.bl_socket_idname)
        if p.kind=="MENU":assert s.default_value==p.default,(p.key,s.default_value)
        elif p.kind=="PAIR":assert len(s.default_value)==2,(p.key,s.default_value)
    assert not o.modifiers[-1].show_viewport
    return {"inputs":len(sockets)-1,"groups":report["stages"],"manual_qa_ready":False}

def selective():
    # Wall panel with separated face, an attached loose edge, isolated edge and vertex.
    V=[(0,0,0),(1,0,0),(1,1,0),(0,1,0),(3,0,0),(4,0,0),(4,1,0),(3,1,0),
       (0,-1,0),(6,0,0),(7,0,0),(8,0,0)]
    F=[(0,1,2,3),(4,5,6,7)];E=[(0,8),(9,10)]
    o=mesh("Selective modular panel",V,F,E)
    attr=o.data.attributes.new("ZB_Test_Selection","BOOLEAN","FACE")
    attr.data[0].value=True;attr.data[1].value=False
    def mask(h):
        n=h.node("Fixture FACE mask","GeometryNodeInputNamedAttribute",data_type="BOOLEAN")
        h.wire(n,Name=attr.name);return h.output(n,"Attribute")
    g=z.build_selective(bpy)
    a=evaluate(o,g,"selected",mask=mask,realize=False);b=evaluate(o,g,"bypass",mask=mask,realize=False)
    assert len(a["faces"])==1 and {key(v) for v in a["verts"]}=={key(v) for v in V[:4]},a
    assert len(b["faces"])==1 and {key(v) for v in b["verts"]}=={key(V[j]) for j in (0,4,5,6,7,8,9,10,11)},b
    assert len(b["edges"])==6,b
    off=evaluate(o,g,"bypass",mask=False,realize=False)
    assert off["verts"]==[tuple(v.co) for v in o.data.vertices],off
    assert off["faces"]==[tuple(p.vertices) for p in o.data.polygons],off
    return {"selected_faces":len(a["faces"]),"bypass_faces":len(b["faces"]),"bypass_edges":len(b["edges"])}

def prepare():
    V=[(.2,-.5,.7),(3.,-.4,.7),(3.,.8,.7),(.2,.8,.7)]
    o=mesh("Asymmetric trim",V,[(0,1,2,3)])
    g=z.build_prepare(bpy);cases=0
    for axis in range(3):
        for bits in range(8):
            m=tuple(-1 if bits>>k&1 else 1 for k in range(3))
            def expected(v):
                x,y,zz=(a*b for a,b in zip(v,m))
                return ((x,y,zz),(y,-x,zz),(zz,y,-x))[axis]
            out=evaluate(o,g,"geo_out",axis=axis,mx=m[0]<0,my=m[1]<0,mz=m[2]<0,custom=False,min=(0.,0.,0.),max=(0.,0.,0.))
            assert sorted(map(key,out["verts"]))==sorted(key(expected(v)) for v in V),(axis,bits,out)
            actual=[key(out["verts"][j]) for j in out["faces"][0]]
            want=[key(expected(v)) for v in V]
            if bits.bit_count()%2:want.reverse()
            assert any(actual==want[j:]+want[:j] for j in range(4)),(axis,bits,actual,want)
            cases+=1
    return {"axis_mirror_cases":cases}

def five_point_seed():
    o=mesh("Guide fixture",[(0,0,0)])
    g=z.build_seed(bpy)
    for a in (math.pi/2,-math.pi/2,math.pi):
        out=evaluate(o,g,"seed",l0=1.5,l1=2.,s0=.5,s1=.7,angle=a)
        expected=[(0,0,0),(1,0,0),(1.5,0,0),(1.5+.7*math.cos(a),.7*math.sin(a),0),(1.5+2*math.cos(a),2*math.sin(a),0)]
        assert len(out["verts"])==5 and len(out["edges"])==4,out
        assert list(map(key,out["verts"]))==list(map(key,expected)),out
    return {"angles_degrees":[90,-90,180],"not_beveled":True}

def single_plane_cut():
    g=z.build_axis_cut(bpy)
    for scale in (.001,1.,100.):
        V=[(-scale,-scale,0),(scale,-scale,0),(scale,scale,0),(-scale,scale,0)]
        o=mesh("Open facade "+str(scale),V,[(0,1,2,3)])
        out=evaluate(o,g,"cut",x=0.)
        assert len(out["faces"])==2,out
        assert len(out["verts"])==6,out
        assert math.isclose(out["area"],4*scale*scale,rel_tol=1e-4,abs_tol=1e-12),out
        seam=[v for v in out["verts"] if abs(v[0])<=1e-6]
        assert len(seam)==2,out
        for f in out["faces"]:
            xs=[out["verts"][j][0] for j in f]
            assert not(min(xs)<-1e-6 and max(xs)>1e-6),out
    return {"scale_cases":3,"scope":"one island, X plane, open quad"}

for case,fn in [("G01_public_build",public_build),("G02_selective",selective),("G03_axis_mirror",prepare),
                ("G04_five_point_seed",five_point_seed),("G08_single_plane_cut",single_plane_cut)]:
    run(case,fn)
report=dict(schema=1,suite="ZB_GENERATOR_CHECKPOINT_01",version=list(bpy.app.version),
            build_hash=bpy.app.build_hash.decode() if isinstance(bpy.app.build_hash,bytes) else bpy.app.build_hash,
            source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
            cases=CASES,manual_qa_ready=False)
print("ZB_GENERATOR_REPORT "+json.dumps(report,allow_nan=False),flush=True)
if any(c["status"]!="PASS" for c in CASES):raise RuntimeError("Generator checkpoint tests failed")

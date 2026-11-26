"""Z-Bend isolated native GN diagnostics, NOT the product generator.
Run Blender background factory-startup, or Run Script in a spare scene.
Creates disposable objects/groups only; prints JSON; no blend save, no install.
"""
import bpy
import hashlib
from pathlib import Path
import json
import math
import traceback
import random
from collections import Counter, defaultdict
from itertools import combinations
# Reject every non-5.3 build before creating a collection, mesh or node.
# This applies to CLI and Text Editor execution.
if tuple(bpy.app.version[:2]) != (5,3):
    raise RuntimeError("Z-Bend diagnostics require Blender 5.3.x exactly; no tests executed")
from mathutils import Vector

PREFIX="ZB_Probe_"
def script_digest():
    try:return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    except (OSError,NameError):return None
def as_text(value):
    return value.decode("ascii","replace") if isinstance(value,bytes) else str(value)
REPORT={"schema":2,"suite":"ZB_NATIVE_PROBES_V2","blender":bpy.app.version_string,
        "version":list(bpy.app.version),"build_hash":as_text(bpy.app.build_hash),
        "target":True,"script_sha256":script_digest(),"cases":[]}
COL=None
CREATED=[]
class Unsupported(Exception):pass

def own(db,name,*args):
    value=db.new(PREFIX+name,*args);CREATED.append((db,value));return value
def record(case,status,**data):
    REPORT["cases"].append(dict(case=case,status=status,**data))
    print("ZB_PROBE",json.dumps(REPORT["cases"][-1],ensure_ascii=True),flush=True)
def run(name,func,complete=True):
    # An observation is not a pass of the required engineering contract.
    try:record(name,"PASS" if complete else "INCOMPLETE",**func())
    except Unsupported as e:record(name,"UNSUPPORTED",reason=str(e))
    except Exception as e:record(name,"FAIL",reason=str(e),trace=traceback.format_exc(limit=5))
def sock(items,name,typ=None):
    x=[s for s in items if s.name==name and s.enabled and (typ is None or s.bl_idname==typ)]
    if len(x)!=1:raise Unsupported(f"socket {name}/{typ}: {[s.name for s in items if s.enabled]}")
    return x[0]
def node(g,t):
    try:return g.nodes.new(t)
    except RuntimeError as e:raise Unsupported(f"{t}: {e}") from e
def link(g,a,b):g.links.new(a,b)
def set_mode(n,prop,socket,value):
    # API changed enum properties to menus in recent releases. No fallback solver:
    # only alternate API encodings of the SAME requested setting.
    if hasattr(n,prop):
        try:
            setattr(n,prop,value)
            if getattr(n,prop)==value:return
        except (TypeError,ValueError,AttributeError):pass
    try:s=sock(n.inputs,socket)
    except Unsupported:raise Unsupported(f"{n.bl_idname}: cannot set {prop}={value}")
    labels=[value,value.replace("_"," ").title(),value.replace("_"," ").capitalize()]
    for label in labels:
        try:
            s.default_value=label
            if s.default_value==label:return
        except (TypeError,ValueError,AttributeError):continue
    raise Unsupported(f"{n.bl_idname}: requested {prop}={value}, unsupported API encoding")
def group(name):
    g=own(bpy.data.node_groups,name,"GeometryNodeTree")
    g.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    i=node(g,"NodeGroupInput");o=node(g,"NodeGroupOutput")
    return g,i.outputs["Geometry"],o.inputs["Geometry"]
def mesh(name,verts,faces,edges=()):
    m=own(bpy.data.meshes,name);m.from_pydata(verts,edges,faces);m.update()
    o=own(bpy.data.objects,name,m);COL.objects.link(o);return o
def attr(m,name,typ,domain,values):
    a=m.attributes.new(name,typ,domain)
    prop="vector" if typ=="FLOAT_VECTOR" else "value"
    for d,v in zip(a.data,values):setattr(d,prop,v)
def named(g,name,typ):
    n=node(g,"GeometryNodeInputNamedAttribute");n.data_type=typ;n.inputs["Name"].default_value=name
    return sock(n.outputs,"Attribute")
def store(g,geo,name,typ,domain,value):
    n=node(g,"GeometryNodeStoreNamedAttribute");n.data_type=typ;n.domain=domain
    link(g,geo,n.inputs["Geometry"]);n.inputs["Name"].default_value=name
    if isinstance(value,bpy.types.NodeSocket):link(g,value,sock(n.inputs,"Value"))
    else:sock(n.inputs,"Value").default_value=value
    return n.outputs["Geometry"]
def cmp(g,a,b,operation="EQUAL"):
    n=node(g,"FunctionNodeCompare");n.data_type="INT";n.operation=operation
    link(g,a,sock(n.inputs,"A","NodeSocketInt"));sock(n.inputs,"B","NodeSocketInt").default_value=b
    return n.outputs["Result"]
def boolop(g,a,b,op="AND"):
    n=node(g,"FunctionNodeBooleanMath");n.operation=op
    link(g,a,n.inputs[0]);link(g,b,n.inputs[1]);return n.outputs[0]
def evaluate(o,g,verify):
    mod=o.modifiers.new(PREFIX+"GN","NODES");mod.node_group=g
    try:
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(deps)
        out=ev.to_mesh(preserve_all_data_layers=True,depsgraph=deps)
        try:return verify(out)
        finally:ev.to_mesh_clear()
    finally:o.modifiers.remove(mod)
def triangle(g,geo,mode,ngon="BEAUTY",selection=None):
    n=node(g,"GeometryNodeTriangulate")
    set_mode(n,"quad_method","Quad Method",mode);set_mode(n,"ngon_method","N-gon Method",ngon)
    link(g,geo,sock(n.inputs,"Mesh"))
    if selection is not None:link(g,selection,sock(n.inputs,"Selection"))
    if n.inputs.get("Minimum Vertices"):n.inputs["Minimum Vertices"].default_value=4
    return sock(n.outputs,"Mesh")
def vkey(p):return tuple(round(float(v),7) for v in p)
def edgekey(a,b):return tuple(sorted((a,b)))
def facekey(v):return tuple(sorted(v))
def mat_uv_fixture(m):
    for i in range(2):m.materials.append(own(bpy.data.materials,"mat"))
    for p in m.polygons:p.material_index=p.index%2
    # Authored UV seams on fixtures only. No UV/material output assignment.
    uv=m.uv_layers.new(name="ProbeUV")
    for p in m.polygons:
        for k in p.loop_indices:
            co=m.vertices[m.loops[k].vertex_index].co
            uv.data[k].uv=(3*p.index+.13*co.x+.23*co.y+.37*co.z,5*p.index-.31*co.x+.17*co.y+.11*co.z)
def verify_data(o,out,parents,uv_tol=2e-5):
    ids=out.attributes.get("Z_Bend_Probe_Parent")
    assert ids and ids.domain=="FACE","parent attribute missing"
    uv=out.uv_layers.get("ProbeUV");assert uv,"UV missing"
    err=0.
    for f in out.polygons:
        p=ids.data[f.index].value
        assert p in parents,("unknown parent",p)
        original=o.data.polygons[p]
        assert out.materials[f.material_index].name==o.data.materials[original.material_index].name,("material mismatch",p)
        for k in f.loop_indices:
            co=out.vertices[out.loops[k].vertex_index].co
            u,v=uv.data[k].uv
            err=max(err,abs(u-(3*p+.13*co.x+.23*co.y+.37*co.z)),abs(v-(5*p-.31*co.x+.17*co.y+.11*co.z)))
    assert err<=uv_tol,("UV mismatch",err)
    return err
def P03():
    rng=random.Random(20261129)
    V=[];F=[];modes=[];expected={};source_edges=set()
    # A pair of adjacent quads shares an edge. Both mirrored geometry and cyclic
    # rotations are generated; known diagonal plan encoded as fixture FACE class.
    for j in range(32):
        x=3*j+2
        base=[(x,0,0),(x+1,0,0),(x+2,0,0),(x,1,0),(x+1,1,0),(x+2,1,0)]
        for flip in (False,True):
            off=len(V);V.extend([(-a,b,c) if flip else (a,b,c) for a,b,c in base])
            for face in [(0,1,4,3),(1,2,5,4)]:
                dia=(face[0],face[2])
                cyc=list(reversed(face)) if flip else list(face)
                k=rng.randrange(4);cyc=cyc[k:]+cyc[:k]
                modes.append(cyc.index(dia[0])%2+1)
                expected[len(F)]=edgekey(vkey(V[off+dia[0]]),vkey(V[off+dia[1]]))
                F.append(tuple(off+i for i in cyc))
    # Concave quad (only first diagonal valid), existing triangle, unselected quad.
    for pts,face,mode in [
        ([(0,3,0),(2,3,0),(.5,3.5,0),(0,5,0)],(0,1,2,3),1),
        ([(4,3,0),(5,3,0),(4,4,0)],(0,1,2),0),
        ([(7,3,0),(8,3,0),(8,4,0),(7,4,0)],(0,1,2,3),0)]:
        off=len(V);V.extend(pts)
        if mode:expected[len(F)]=edgekey(vkey(pts[0]),vkey(pts[2]))
        F.append(tuple(off+i for i in face));modes.append(mode)
    # Reorder vertex and face indices as an independent deterministic permutation.
    order=list(range(len(V)));rng.shuffle(order);rev={old:i for i,old in enumerate(order)}
    face_order=list(range(len(F)));rng.shuffle(face_order)
    V=[V[i] for i in order];F=[tuple(rev[v] for v in F[j]) for j in face_order]
    modes=[modes[j] for j in face_order]
    expected={i:expected[j] for i,j in enumerate(face_order) if j in expected}
    o=mesh("quad",V,F)
    for f in o.data.polygons:
        if f.index in expected:
            cs=[vkey(o.data.vertices[i].co) for i in f.vertices]
            modes[f.index]=1 if edgekey(cs[0],cs[2])==expected[f.index] else 2
            assert edgekey(cs[modes[f.index]-1],cs[modes[f.index]+1])==expected[f.index]
        for a,b in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]]):
            source_edges.add(edgekey(vkey(o.data.vertices[a].co),vkey(o.data.vertices[b].co)))
    attr(o.data,"Z_Bend_Probe_Parent","INT","FACE",range(len(F)))
    attr(o.data,"Z_Bend_Probe_Mode","INT","FACE",modes)
    mat_uv_fixture(o.data)
    g,x,y=group("P03")
    for value,mode in [(1,"FIXED"),(2,"FIXED_ALTERNATE")]:
        # Named FACE marker passes through native topology operation.
        sel=cmp(g,named(g,"Z_Bend_Probe_Mode","INT"),value)
        count=node(g,"GeometryNodeInputMeshFaceNeighbors").outputs["Vertex Count"]
        sel=boolop(g,sel,cmp(g,count,4))
        x=triangle(g,x,mode,selection=sel)
    link(g,x,y)
    def verify(out):
        assert len(out.vertices)==len(o.data.vertices),"vertex count changed"
        assert Counter(vkey(v.co) for v in out.vertices)==Counter(vkey(v.co) for v in o.data.vertices),"vertex positions changed"
        es={edgekey(*(vkey(out.vertices[i].co) for i in e.vertices)) for e in out.edges}
        assert source_edges<=es,"boundary/shared edge lost"
        assert es-source_edges==set(expected.values()),("unexpected diagonal set",len(es-source_edges),len(expected))
        ids=out.attributes["Z_Bend_Probe_Parent"];by=defaultdict(list)
        for f in out.polygons:by[ids.data[f.index].value].append(f)
        assert set(by)==set(range(len(F)))
        for p,fs in by.items():
            assert len(fs)==(2 if p in expected else 1),("face count",p)
            if p in expected:
                assert all(len(f.vertices)==3 for f in fs)
                assert abs(sum(f.area for f in fs)-o.data.polygons[p].area)<1e-6
            else:
                assert facekey([vkey(out.vertices[i].co) for i in fs[0].vertices])==facekey([vkey(o.data.vertices[i].co) for i in o.data.polygons[p].vertices])
        return dict(input_faces=len(F),output_faces=len(out.polygons),selected_quads=len(expected),fixed=modes.count(1),alternate=modes.count(2),new_vertices=0,uv_max_error=verify_data(o,out,set(range(len(F))),1e-4))
    return evaluate(o,g,verify)
def P04():
    o=mesh("ngon",[(math.cos(k*2*math.pi/6),math.sin(k*2*math.pi/6),0) for k in range(6)],[(0,1,2,3,4,5)])
    attr(o.data,"Z_Bend_Probe_Parent","INT","FACE",[0]);mat_uv_fixture(o.data)
    outcomes={}
    for mode in ("BEAUTY","CLIP"):
        g,x,y=group("P04_"+mode);link(g,triangle(g,x,"FIXED",mode),y)
        def verify(out):
            assert len(out.vertices)==6 and len(out.polygons)==4 and all(len(f.vertices)==3 for f in out.polygons)
            e={edgekey(*(vkey(out.vertices[i].co) for i in ed.vertices)) for ed in out.edges}
            old={edgekey(*(vkey(o.data.vertices[i].co) for i in ed.vertices)) for ed in o.data.edges}
            diag=sorted(e-old);assert len(diag)==3
            return dict(diagonals=diag,uv_max_error=verify_data(o,out,{0}))
        outcomes[mode]=evaluate(o,g,verify)
    # Demonstrates actual modes only. No asserted impossibility of alternate native route.
    return dict(native_modes=outcomes,arbitrary_plan_status="NOT_IMPLEMENTED_OR_PROVEN")
def scalar(g,op,a,b=None):
    n=node(g,"ShaderNodeMath");n.operation=op
    for j,v in enumerate([a,b]):
        if v is None:continue
        if isinstance(v,bpy.types.NodeSocket):link(g,v,n.inputs[j])
        else:n.inputs[j].default_value=v
    return n.outputs[0]
def boole(g,source,cutter,operation):
    n=node(g,"GeometryNodeMeshBoolean")
    set_mode(n,"operation","Operation",operation);set_mode(n,"solver","Solver","FLOAT")
    # Intersection exposes one multi-input Mesh on some versions.
    multi=[s for s in n.inputs if s.enabled and s.bl_idname=="NodeSocketGeometry" and s.is_multi_input]
    first=[s for s in n.inputs if s.enabled and s.name=="Mesh 1"]
    if operation=="INTERSECT" and len(multi)==1 and not first:
        link(g,source,multi[0]);link(g,cutter,multi[0])
    else:
        link(g,source,sock(n.inputs,"Mesh 1"));link(g,cutter,sock(n.inputs,"Mesh 2"))
    return sock(n.outputs,"Mesh")
def cutter(g,radius,cut,exact_plane=False):
    n=node(g,"GeometryNodeMeshCircle");set_mode(n,"fill_type","Fill Type","NGON")
    n.inputs["Vertices"].default_value=3;n.inputs["Radius"].default_value=radius
    if exact_plane:
        # Same triangle, axis-aligned native coordinate permutation avoids
        # sin/cos rotation error at x=cut in this specific probe frame.
        se=node(g,"ShaderNodeSeparateXYZ");link(g,node(g,"GeometryNodeInputPosition").outputs["Position"],se.inputs[0])
        co=node(g,"ShaderNodeCombineXYZ")
        if isinstance(cut,bpy.types.NodeSocket):link(g,cut,co.inputs["X"])
        else:co.inputs["X"].default_value=cut
        link(g,se.outputs["X"],co.inputs["Y"]);link(g,se.outputs["Y"],co.inputs["Z"])
        t=node(g,"GeometryNodeSetPosition");link(g,n.outputs["Mesh"],t.inputs["Geometry"]);link(g,co.outputs[0],t.inputs["Position"])
    else:
        t=node(g,"GeometryNodeTransform");link(g,n.outputs["Mesh"],t.inputs["Geometry"])
        t.inputs["Translation"].default_value=(cut,0,0);t.inputs["Rotation"].default_value=(0,math.pi/2,0)
    x=store(g,t.outputs["Geometry"],"Z_Bend_Probe_Origin","INT","FACE",2)
    return store(g,x,"Z_Bend_Probe_Parent","INT","FACE",-1)
def slicer(g,x,scale,cut,merge=True,branch=None,exact_plane=False):
    x=store(g,x,"Z_Bend_Probe_Origin","INT","FACE",1)
    c=cutter(g,10*scale,cut,exact_plane)
    if branch:return boole(g,x,c,branch)
    out=[]
    for op in ("DIFFERENCE","INTERSECT"):
        b=boole(g,x,c,op)
        d=node(g,"GeometryNodeDeleteGeometry");d.domain="FACE";d.mode="ALL"
        link(g,b,d.inputs["Geometry"]);link(g,cmp(g,named(g,"Z_Bend_Probe_Origin","INT"),2),d.inputs["Selection"])
        out.append(d.outputs["Geometry"])
    j=node(g,"GeometryNodeJoinGeometry")
    for b in out:link(g,b,j.inputs["Geometry"])
    if not merge:return j.outputs["Geometry"]
    se=node(g,"ShaderNodeSeparateXYZ");link(g,node(g,"GeometryNodeInputPosition").outputs["Position"],se.inputs[0])
    dist=scalar(g,"ABSOLUTE",scalar(g,"SUBTRACT",se.outputs["X"],cut))
    cmpn=node(g,"FunctionNodeCompare");cmpn.data_type="FLOAT";cmpn.operation="LESS_EQUAL"
    link(g,dist,sock(cmpn.inputs,"A","NodeSocketFloat"));sock(cmpn.inputs,"B","NodeSocketFloat").default_value=1e-6
    m=node(g,"GeometryNodeMergeByDistance")
    set_mode(m,"mode","Mode","ALL")
    link(g,j.outputs["Geometry"],m.inputs["Geometry"])
    link(g,cmpn.outputs["Result"],m.inputs["Selection"]);m.inputs["Distance"].default_value=1e-6
    return m.outputs["Geometry"]
def P02_case(kind,scale,exact_plane):
    if kind=="cube":
        V=[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1),(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)]
        F=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    elif kind=="open":V=[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)];F=[(0,1,2,3)]
    elif kind=="coplanar":V=[(0,-1,-1),(0,1,-1),(0,1,1),(0,-1,1)];F=[(0,1,2,3)]
    else:V=[(-1,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1)];F=[(0,1,2),(1,0,3),(0,1,4)]
    o=mesh(kind,[tuple(scale*x for x in v) for v in V],F)
    attr(o.data,"Z_Bend_Probe_Parent","INT","FACE",range(len(F)));mat_uv_fixture(o.data)
    branch_stats={}
    for op in ("DIFFERENCE","INTERSECT"):
        g,x,y=group("P02_"+kind+"_"+op);link(g,slicer(g,x,scale,0,branch=op,exact_plane=exact_plane),y)
        def verify_branch(out):
            ids=out.attributes.get("Z_Bend_Probe_Parent");orig=out.attributes.get("Z_Bend_Probe_Origin")
            # Empty branch can have zero polygons and no face attribute.
            if len(out.polygons)==0:return dict(source=0,cutter=0)
            assert ids and orig,"branch provenance missing"
            counts=Counter()
            for p in out.polygons:
                i=ids.data[p.index].value;m=orig.data[p.index].value
                assert (m==1 and 0<=i<len(F)) or (m==2 and i==-1),("unknown/inconsistent marker",m,i)
                if m==2:
                    assert max(abs(out.vertices[j].co.x) for j in p.vertices)<max(1e-6,scale*1e-5),"cutter not on plane"
                counts[m]+=1
            return dict(source=counts[1],cutter=counts[2])
        branch_stats[op]=evaluate(o,g,verify_branch)
    g,x,y=group("P02_"+kind);link(g,slicer(g,x,scale,0,exact_plane=exact_plane),y)
    def verify(out):
        ids=out.attributes.get("Z_Bend_Probe_Parent");orig=out.attributes.get("Z_Bend_Probe_Origin")
        assert ids and orig,"FACE provenance missing"
        assert all(a.value==1 for a in orig.data),"unknown/cutter face survived"
        area=defaultdict(float);cross=0;large_cross=0;seam=[];offplane=[]
        for f in out.polygons:
            p=ids.data[f.index].value;assert 0<=p<len(F)
            area[p]+=f.area
            xs=[out.vertices[i].co.x for i in f.vertices]
            cross+=min(xs)<-1e-6 and max(xs)>1e-6
            large_cross+=min(xs)<-1e-5*scale and max(xs)>1e-5*scale
        err=max(abs(area[p]-f.area)/f.area for p,f in enumerate(o.data.polygons))
        seam=[vkey(v.co) for v in out.vertices if abs(v.co.x)<=1e-6]
        uv=verify_data(o,out,set(range(len(F))),max(2e-5,scale*1e-6))
        # Test does not certify overlap/containment generally.
        assert err<1e-4,("area error",err)
        assert not cross,("crossing beyond EPS",cross,"crossing beyond relative 1e-5",large_cross)
        assert len(seam)==len(set(seam)),("duplicate seam vertices",len(seam)-len(set(seam)),[k for k,v in Counter(seam).items() if v>1])
        return dict(vertices=len(out.vertices),faces=len(out.polygons),seam_vertices=len(seam),relative_area_error=err,uv_max_error=uv,branches=branch_stats)
    return evaluate(o,g,verify)
def P02_repeat():
    # Same source island, two iterations, previous output feeds next cut.
    # Actual repeat zone; static fixture cut sequence -0.5,+0.5.
    o=mesh("repeat_quad",[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)])
    attr(o.data,"Z_Bend_Probe_Parent","INT","FACE",[0]);mat_uv_fixture(o.data)
    g,x,y=group("P02_repeat")
    ri=node(g,"GeometryNodeRepeatInput");ro=node(g,"GeometryNodeRepeatOutput")
    ri.pair_with_output(ro);ri.inputs["Iterations"].default_value=2
    link(g,x,sock(ri.inputs,"Geometry"))
    cut=scalar(g,"SUBTRACT",ri.outputs["Iteration"],.5)
    nxt=slicer(g,sock(ri.outputs,"Geometry"),1,cut,exact_plane=True)
    link(g,nxt,sock(ro.inputs,"Geometry"));link(g,sock(ro.outputs,"Geometry"),y)
    def verify(out):
        assert len(out.vertices)==8 and len(out.polygons)==3,("expected 3 linked fragments",len(out.vertices),len(out.polygons))
        assert all(len(f.vertices)==4 for f in out.polygons)
        assert all(a.value==1 for a in out.attributes["Z_Bend_Probe_Origin"].data)
        assert abs(sum(f.area for f in out.polygons)-4)<1e-6
        counts=[]
        for cut in (-.5,.5):
            assert not any(min(out.vertices[i].co.x for i in f.vertices)<cut-1e-6 and max(out.vertices[i].co.x for i in f.vertices)>cut+1e-6 for f in out.polygons)
            verts=[v for v in out.vertices if abs(v.co.x-cut)<=1e-6]
            assert len(verts)==2
            counts.append(len(verts))
        # Each internal cut edge must be shared by its two adjacent faces.
        E=Counter(edgekey(a,b) for f in out.polygons for a,b in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]]))
        assert sorted(E.values()).count(2)==2
        return dict(iterations=2,vertices=8,faces=3,shared_cut_edges=2,uv_max_error=verify_data(o,out,{0}))
    return evaluate(o,g,verify)
def P05():
    # Authored source coordinate reference from before a hypothetical nonlinear
    # deformation; new supported edge cut should interpolate existing data.
    src=[(0,0,0),(1,1,0),(1,2,0),(0,1,0)]
    final=[(s+s*d,d,0) for s,d,_ in src]
    o=mesh("provenance",final,[(0,1,2,3)])
    attr(o.data,"Z_Bend_Probe_Parent","INT","FACE",[0]);attr(o.data,"Z_Bend_Probe_Source","FLOAT_VECTOR","POINT",src)
    mat_uv_fixture(o.data)
    # Compare POINT and CORNER native field propagation on individual Boolean
    # branches, before Merge, and after Merge. No reconstruction.
    attr(o.data,"Z_Bend_Probe_SourceCorner","FLOAT_VECTOR","CORNER",[src[i] for i in o.data.polygons[0].vertices])
    stages={}
    for stage,merge,branch in [("difference",False,"DIFFERENCE"),("intersect",False,"INTERSECT"),("join",False,None),("merge",True,None)]:
        g,x,y=group("P05_"+stage);link(g,slicer(g,x,1,1,merge=merge,branch=branch,exact_plane=True),y)
        def verify(out):
            a=out.attributes.get("Z_Bend_Probe_Source");c=out.attributes.get("Z_Bend_Probe_SourceCorner")
            marker=out.attributes.get("Z_Bend_Probe_Origin")
            vals=[(tuple(v.co),tuple(a.data[v.index].vector) if a else None) for v in out.vertices if abs(v.co.x-1)<=1e-6]
            corners=[(tuple(out.vertices[out.loops[k].vertex_index].co),tuple(c.data[k].vector) if c else None)
                     for f in out.polygons if marker and marker.data[f.index].value==1 for k in f.loop_indices
                     if abs(out.vertices[out.loops[k].vertex_index].co.x-1)<=1e-6]
            target=[((1,.5,0),(.5,.5,0)),((1,4/3,0),(1/3,4/3,0))]
            def ok(rows):
                return bool(rows) and all(any(ss is not None and (Vector(p)-Vector(pp)).length<2e-5 and (Vector(s)-Vector(ss)).length<2e-5 for pp,ss in rows) for p,s in target)
            corner_all=bool(corners) and all(ss is not None and any((Vector(p)-Vector(pp)).length<2e-5 and (Vector(s)-Vector(ss)).length<2e-5 for p,s in target) for pp,ss in corners)
            return dict(point_ok=ok(vals),corner_ok=ok(corners) and corner_all,seam_points=vals,seam_source_corners=corners)
        stages[stage]=evaluate(o,g,verify)
    # Separate observed POINT and CORNER behavior, not a selected production schema.
    print("ZB_PROBE_LINEAGE "+json.dumps(stages),flush=True)
    final=stages["merge"]
    assert all(stage["corner_ok"] for stage in stages.values()),("required CORNER source reference not preserved",stages)
    return dict(stages=stages,analytic_inverse_not_used=True)
def inventory():
    g,_,_=group("inventory");items={}
    for key in ["GeometryNodeMeshBevel","GeometryNodeTriangulate","GeometryNodeMeshBoolean","GeometryNodeMeshCircle","GeometryNodeMergeByDistance","GeometryNodeCornersOfFace","GeometryNodeVertexOfCorner","GeometryNodeRepeatInput","GeometryNodeRepeatOutput","GeometryNodeMenuSwitch","GeometryNodeBundle","GeometryNodeCombineBundle","GeometryNodeSeparateBundle"]:
        try:
            n=g.nodes.new(key);items[key]={"inputs":[(s.name,s.identifier,s.bl_idname,s.enabled) for s in n.inputs],"outputs":[(s.name,s.identifier,s.bl_idname,s.enabled) for s in n.outputs],"enums":{p.identifier:[i.identifier for i in p.enum_items] for p in n.bl_rna.properties if p.type=="ENUM" and p.identifier in ("quad_method","ngon_method","solver","operation","mode","affect","fill_type")}}
        except RuntimeError:items[key]="unavailable"
    items["bundle_related_RNA_types"]=[name for name in dir(bpy.types) if "Bundle" in name]
    return items
def P01():
    # Run only if the native Mesh Bevel node and required sockets exist.
    # The Shape default here is a probe, not the public Profile mapping.
    results=[]
    for angle,segments,custom in [(90,4,False),(90,4,True),(-90,4,True),(120,8,True),(179,8,True),(180,8,True),(-180,8,True)]:
        h=math.radians(angle)
        direction=(0.,1. if angle>0 else -1.,0.) if abs(angle)==90 else (-1.,0.,0.) if abs(angle)==180 else (math.cos(h),math.sin(h),0.)
        o=mesh("bevel_wire",[(-2,0,0),(-1,0,0),(0,0,0),direction,tuple(2*v for v in direction)],[],[(0,1),(1,2),(2,3),(3,4)])
        attr(o.data,"Z_Bend_Probe_Corner","BOOLEAN","POINT",[False,False,True,False,False])
        g,x,y=group("P01");n=node(g,"GeometryNodeMeshBevel")
        # Record the available sockets in the global inventory. Require VERTICES mode.
        if hasattr(n,"affect"):
            n.affect="VERTICES"
        elif hasattr(n,"mode"):
            n.mode="VERTICES"
        else:
            set_mode(n,"affect","Affect Kind","VERTICES")
        link(g,x,sock(n.inputs,"Mesh"))
        link(g,named(g,"Z_Bend_Probe_Corner","BOOLEAN"),sock(n.inputs,"Selection"))
        sock(n.inputs,"Offset").default_value=1.
        sock(n.inputs,"Segments").default_value=segments
        if custom:
            line=node(g,"GeometryNodeCurvePrimitiveLine");line.mode="POINTS"
            sock(line.inputs,"Start").default_value=(0,1,0);sock(line.inputs,"End").default_value=(1,0,0)
            link(g,sock(line.outputs,"Curve"),sock(n.inputs,"Profile"))
        link(g,sock(n.outputs,"Mesh"),y)
        def verify(out):
            adj=defaultdict(list)
            for e in out.edges:
                i,j=e.vertices;adj[i].append(j);adj[j].append(i)
            ends=[i for i in range(len(out.vertices)) if len(adj[i])==1]
            connected=set()
            if ends:
                todo=[ends[0]]
                while todo:
                    i=todo.pop()
                    if i not in connected:connected.add(i);todo+=adj[i]
            return dict(angle=angle,segments=segments,custom_line_profile=custom,vertices=len(out.vertices),edges=len(out.edges),
                        single_wire=len(ends)==2 and len(connected)==len(out.vertices) and all(len(adj[i])<=2 for i in adj),
                        zero_edges=sum((out.vertices[e.vertices[0]].co-out.vertices[e.vertices[1]].co).length==0 for e in out.edges),
                        positions=[tuple(v.co) for v in out.vertices])
        results.append(evaluate(o,g,verify))
    return dict(status_detail="WIRE_AND_LINEAR_PROFILE_OBSERVATION_ONLY_NO_EQUAL_CHORD_PROOF",samples=results)
def P06():
    g,_,_=group("P06")
    panel=g.interface.new_panel(name="Probe Panel")
    details={}
    for t in ("NodeSocketBool","NodeSocketMenu","NodeSocketVector","NodeSocketFloat","NodeSocketInt","NodeSocketBundle"):
        try:
            s=g.interface.new_socket(name=t,in_out="INPUT",socket_type=t,parent=panel)
            details[t]={"type":s.bl_socket_idname,"identifier":s.identifier,"properties":[p.identifier for p in s.bl_rna.properties if p.identifier in ("default_value","force_non_field","hide_value","is_panel_toggle","subtype","min_value","max_value","structure_type","hide_in_modifier","menu_expanded")]}
        except (RuntimeError,TypeError) as e:details[t]=str(e)
    return dict(status_detail="INTERFACE_CAPABILITY_ONLY",sockets=details,panel_properties=[p.identifier for p in panel.bl_rna.properties])
def main():
    global COL
    COL=own(bpy.data.collections,"Diagnostics");bpy.context.scene.collection.children.link(COL)
    try:
        REPORT["inventory"]=inventory()
        run("P03_quad_native_two_pass",P03)
        run("P04_ngon_native_modes",P04,complete=False)
        for kind in ("cube","open","coplanar","nonmanifold"):
            for s in (.001,1.,100.):
                for ex in (False,True):run(f"P02_{kind}_{s:g}_{'axis' if ex else 'rotation'}",lambda k=kind,s=s,ex=ex:P02_case(k,s,ex))
        run("P02_two_actual_repeat_cuts",P02_repeat)
        run("P05_source_lineage",P05)
        run("P01_bevel_capability",P01,complete=False)
        run("P06_interface_capability",P06,complete=False)
    finally:
        # Remove only datablocks created by this probe, not existing user meshes.
        for db,value in reversed(CREATED):
            try:db.remove(value,do_unlink=True)
            except (ReferenceError,RuntimeError,TypeError) as e:REPORT.setdefault("cleanup_errors",[]).append(str(e))
    print("ZB_PROBE_REPORT "+json.dumps(REPORT,ensure_ascii=True,allow_nan=False),flush=True)
    if REPORT.get("cleanup_errors") or any(c["status"]!="PASS" for c in REPORT["cases"]):
        raise RuntimeError("Z-Bend native diagnostics NOT passed; see ZB_PROBE_REPORT")
if __name__=="__main__":main()

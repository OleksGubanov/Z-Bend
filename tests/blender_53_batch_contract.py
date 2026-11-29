"""Exact native batch receiver versus repeated TEST 17 serial operation.

Independent islands/fragments should collapse in one invocation. Conflicting
points (same affected polygon, shared neighbour) must retain serial order.
No Blender version substitution; compare all user domains, UV and topology.
"""
import json, sys, math
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
z.require_target(bpy)
# Load the actual preceding contract's fixture/evaluation helpers, without
# executing its cases or assuming any custom sample implementation.
source=(ROOT/"tests/blender_53_cleanup_contract.py").read_text()
exec(compile(source[:source.index("for name,n,opts in [")],str(ROOT/"tests/blender_53_cleanup_contract.py"),"exec"))
one=z.build_cleanup_one(bpy,uv_check,batch=True);one.finish()
serial=z.build_cleanup_one(bpy,uv_check,batch=False);serial.finish()
output=Path(sys.argv[-1])
def make(name,verts,faces,candidates,generated_edges,*,unsafe=()):
    m=obj_mesh(name,verts,faces)
    for key,values in [(z.CLEAN_CLASS,[2 if j in candidates else 0 for j in range(len(verts))]),(z.CLEAN_BIRTH,[1 if j in candidates else 0 for j in range(len(verts))])]:
        a=m.attributes.new(key,"INT","POINT");a.data.foreach_set("value",values)
    a=m.attributes.new(z.EDGE_BIRTH,"INT","EDGE")
    for e in m.edges:a.data[e.index].value=int(frozenset(e.vertices) in generated_edges)
    for domain,attr in (("POINT","user_point"),("EDGE","user_edge"),("FACE","user_face"),("CORNER","user_corner")):
        a=m.attributes.new(attr,"INT",domain);a.data.foreach_set("value",[i+100 for i in range(len(a.data))])
    for name in ("Batch UV A","Batch UV B"):
        uv=m.uv_layers.new(name=name)
        uv.data.foreach_set("uv",[c for l in m.loops for c in ((.77,.33) if l.vertex_index in unsafe and name=="Batch UV B" else (verts[l.vertex_index][1]/16+.5, (verts[l.vertex_index][0]+verts[l.vertex_index][2])/16+.5))])
    mat=bpy.data.materials.get("Batch Material") or bpy.data.materials.new("Batch Material")
    m.materials.append(mat)
    for f in m.polygons:f.use_smooth=True
    m.normals_split_custom_set([(0.,0.,1.) for _ in m.loops]);m.update()
    return m

def canonical(m):
    p=m.attributes["user_point"];e=m.attributes["user_edge"];f=m.attributes["user_face"];c=m.attributes["user_corner"]
    fmt=lambda v:tuple(round(float(x),7) for x in v)
    ps=[(p.data[v.index].value,fmt(v.co)) for v in m.vertices]
    edges=[]
    for edge in m.edges:edges.append((tuple(sorted(ps[j] for j in edge.vertices)),e.data[edge.index].value,edge.use_seam,edge.use_edge_sharp))
    polys=[]
    for face in m.polygons:
        a=tuple((ps[m.loops[k].vertex_index],c.data[k].value,tuple(fmt(u.data[k].uv) for u in m.uv_layers),fmt(m.corner_normals[k].vector)) for k in face.loop_indices)
        polys.append((min(a[j:]+a[:j] for j in range(len(a))),f.data[face.index].value,face.material_index,face.use_smooth))
    return sorted(ps),sorted(edges),sorted(polys)

def separated(n,unsafe=False,bridge=False):
    verts=[];faces=[];candidates=[];edges=set()
    for j in range(n):
        off=j*4.;k=len(verts)
        verts.extend([(-1.,off-1,0.),(0.,off-1,0.),(1.,off-1,0.),(1.,off+1,0.),(0.,off+1,0.),(-1.,off+1,0.),(0.,off,0.)])
        faces.extend([(k,k+1,k+6,k+4,k+5),(k+1,k+2,k+3,k+4,k+6)])
        candidates.append(k+6)
        edges.update((frozenset((k+1,k+6)),frozenset((k+4,k+6))))
    if bridge:
        # Connect only far outer edges; candidate closed neighbourhoods are
        # still disjoint and share neither face nor destination edge.
        for j in range(n-1):faces.append((j*7+5,j*7+3,(j+1)*7+2,(j+1)*7))
    return make("Independent",verts,faces,candidates,edges,unsafe=(candidates[-1],) if unsafe else ())

def strip(name,stations,candidates):
    # Two real planar faces meet along the cut X=0.  Candidates have two
    # incident faces and two generated edges; the rest of the boundary
    # is authored.  The common face is the cause of the batch conflict.
    n=len(stations)
    v=[(0.,y,0.) for y in stations]+[(-1.,stations[0],0.),(-1.,stations[-1],0.),(1.,stations[0],0.),(1.,stations[-1],0.)]
    faces=[(n,*range(n),n+1),(*reversed(range(n)),n+2,n+3)]
    generated={frozenset((k,k+1)) for k in range(n-1) if k in candidates or k+1 in candidates}
    return make(name,v,faces,candidates,generated)

def conflict():
    # Distinct one-rings, but both candidate points touch the same faces.
    return strip("Shared face conflict",[-3.,-2.,-1.,1.,2.,3.],(1,4))

def chain():
    # Consecutive generated points share an edge and the same two faces.
    return strip("Adjacent conflict",[-2.,-.5,.5,2.],(1,2))

def check(name,m,first,all_removed):
    # The identical serial helper is our precise local reference.
    b=m.copy()
    for j in range(all_removed):
        q=eval_group(b,serial,normal=(1.,0.,0.))
        assert len(q.vertices)==len(b.vertices)-1,(name,"serial expected one",len(b.vertices),len(q.vertices))
        b=q
    a=eval_group(m.copy(),one,normal=(1.,0.,0.))
    assert len(m.vertices)-len(a.vertices)==first,(name,"batch first removal count",len(m.vertices),len(a.vertices),first)
    q=a
    for j in range(all_removed-first):
        q=eval_group(q,one,normal=(1.,0.,0.))
    assert len(m.vertices)-len(q.vertices)==all_removed
    assert canonical(q)==canonical(b),(name,"canonical serial comparison")
    assert not any(attr.name.startswith("Z_Bend_Collapse") for attr in q.attributes)
    return dict(first_removed=first,total_removed=all_removed,retained_vertices=len(q.vertices),canonical_equal=True)
cases=[("two independent fragments",lambda:separated(2),2,2),
       ("eight independent fragments",lambda:separated(8),8,8),
       ("connected independent candidates",lambda:separated(3,bridge=True),3,3),
       ("unsafe UV protected",lambda:separated(3,unsafe=True),2,2),
       ("same face serial",conflict,1,2),
       ("adjacent points serial",chain,1,2)]
result=[]
for name,mesh,first,total in cases:
    try:
        data=check(name,mesh(),first,total)
        row=dict(case=name,status="PASS",**data)
    except Exception as exc:
        import traceback
        row=dict(case=name,status="FAIL",error=str(exc),traceback=traceback.format_exc())
    print("BATCH_CONTRACT",json.dumps(row),flush=True);result.append(row)
    output.write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=result),indent=2))
if any(x["status"]!="PASS" for x in result):raise RuntimeError("batch equivalence failed")

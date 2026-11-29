"""Observe the production D08 Boolean partitions at each exact planned cut; no production repair."""
import sys,json,math
from hashlib import sha256
from pathlib import Path
from collections import Counter
import bpy
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
data=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
obj=bpy.data.objects.new("Window trace",data);bpy.context.scene.collection.objects.link(obj);obj.select_set(True);bpy.context.view_layer.objects.active=obj
mod,report=z.generate(obj);assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
def setparam(mod,key,value,ids):
    getattr(mod.properties.inputs,ids[key]).value=value
def evaluated_mesh(obj):
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
def root_preview(mode):
    setparam(mod,"preview",mode,ids);out=evaluated_mesh(obj)
    assert not mod.node_warnings,[(w.type,w.message) for w in mod.node_warnings]
    return out
def pos(m):return [tuple(v.co) for v in m.vertices]
def adjacency(m):
    n=[[] for _ in m.vertices]
    for e in m.edges:
        a,b=e.vertices;n[a].append(b);n[b].append(a)
    return n
def crossings(m,x,edges):
    V=pos(m)
    result=[]
    for a,b in edges:
        P,Q=V[a],V[b]
        if min(P[0],Q[0])<x<max(P[0],Q[0]):
            t=(x-P[0])/(Q[0]-P[0]);result.append((x,P[1]+t*(Q[1]-P[1]),P[2]+t*(Q[2]-P[2])))
    return result
def edge_keys(m):return {tuple(sorted(e.vertices)) for e in m.edges}
def inner_edges(m):
    m.calc_loop_triangles()
    tri_edges={tuple(sorted((a,b))) for t in m.loop_triangles for a,b in zip(t.vertices,t.vertices[1:]+t.vertices[:1])}
    return tri_edges-edge_keys(m)
def expected(m,x):return pos(m)+crossings(m,x,edge_keys(m))
def candidates(m,x,exp):
    V=pos(m);neighbors=adjacency(m)
    return [(q,len(neighbors[j])) for j,q in enumerate(V) if abs(q[0]-x)<=1e-5 and all(math.dist(q,p)>1e-5 for p in exp)]
# Exact original prepared mesh, flat guide, output.
prepared=root_preview("Prepared Mesh");flat=root_preview("Flat Guide");actual=root_preview("Sliced Mesh")
xs=sorted(set(v.co.x for v in flat.vertices))
mod.show_viewport=False
def make_stage(stage_name,fields,build):
    h,i,o=z.stage(bpy,stage_name,(("geo","Geometry","GEO"),)+fields,(("out","Geometry","GEO"),))
    h.put(h.ins(o,"out"),build(h,i));h.finish()
    m=obj.modifiers.new(stage_name,"NODES");m.node_group=h.tree
    return m,{k:h.io[k].identifier for k,_,_ in fields}
def extract(h,i):
    isl=h.node("Island","GeometryNodeInputMeshIsland")
    s=h.node("Extract island","GeometryNodeSeparateGeometry",domain="POINT")
    h.wire(s,Geometry=i["geo"],Selection=h.compare("Island index","EQUAL",h.output(isl,"Island Index"),i["island"],"INT"))
    return h.output(s,"Selection")
# Number of connected components by independent adjacency; native island index is used for extraction.
seen=set();count=0
adj=adjacency(prepared)
for j in range(len(adj)):
    if j in seen:continue
    count+=1;stack=[j];seen.add(j)
    while stack:
        for k in adj[stack.pop()]:
            if k not in seen:seen.add(k);stack.append(k)
sep,sids=make_stage("Extract physical island",(("island","Island","INT"),),extract)
islands=[]
for j in range(count):
    obj.data=prepared;setparam(sep,"island",j,sids);islands.append(evaluated_mesh(obj))
obj.modifiers.remove(sep)
# Add test-only output taps to the unaltered production cutter group.
cut=z.build_axis_cut(bpy)
o=cut.nodes["Group Output"]
for k,node in (("difference","DIFFERENCE Remove cutter faces"),("intersect","INTERSECT Remove cutter faces")):
    cut.interface(k,k,"GEO","OUTPUT");cut.put(cut.ins(o,k),cut.output(cut.nodes[node]))
cut.finish()
def route(h,i):
    r=h.call("Production cut",cut,geo=i["geo"],x=i["x"])
    g=r["cut"]
    for j,k in ((1,"difference"),(2,"intersect"),(3,"cutter")):
        g=h.switch("Select "+k,"GEOMETRY",h.compare("Choice "+k,"EQUAL",i["output"],j,"INT"),g,r[k])
    return g
trace,tids=make_stage("Raw partition trace",(("x","Cut X","FLOAT"),("output","Trace output","INT")),route)
def get(m,x,output=0):
    obj.data=m;setparam(trace,"x",x,tids);setparam(trace,"output",output,tids);return evaluated_mesh(obj)
results=[];final=[]
for isl,source in enumerate(islands):
    if not source.vertices:continue
    X=[v.co.x for v in source.vertices]
    steps=[x for x in xs if min(X)<x<max(X)]
    m=source
    for x in steps:
        exp=expected(m,x);diag=crossings(m,x,inner_edges(m))
        out=get(m,x)
        extras=candidates(out,x,exp)
        if extras:
            D=get(m,x,1);I=get(m,x,2)
            for q,degree in extras:
                row=dict(island=isl,x=x,point=q,degree=degree,
                         matches_prior_loop_diagonal=any(math.dist(q,d)<1e-5 for d in diag),
                         raw_D=any(math.dist(q,p)<1e-5 for p in pos(D)),raw_I=any(math.dist(q,p)<1e-5 for p in pos(I)),
                         source_sides=dict(Counter(len(f.vertices) for f in m.polygons)))
                results.append(row);print("TRACE_EXTRA",json.dumps(row),flush=True)
        m=out
    final+=pos(m)
# compare final points, not index. Diagnostic intermediate serialization may change attributes;
# check exact geometry multiset before claiming production step trace.
def rounded(mesh):return Counter(tuple(round(c,6) for c in p) for p in mesh)
r=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),islands=count,stations=xs,actual_vertices=len(actual.vertices),
       traced_vertices=len(final),agrees_at_1e_6=rounded(final)==rounded(pos(actual)),extras=results)
print("TRACE_REPORT",json.dumps(r),flush=True)
Path(sys.argv[-1]).write_text(json.dumps(r,indent=2))

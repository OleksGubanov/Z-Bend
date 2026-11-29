"""Isolated cutter shape comparison; uses the actual stations from the step trace. Not a production variant."""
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
def setparam(mod,key,value,ids):
    getattr(mod.properties.inputs,ids[key]).value=value
def evaluated_mesh(obj):
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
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

xs=json.loads(Path(sys.argv[-2]).read_text())["stations"]
sep,sids=make_stage("Extract physical island",(("island","Island","INT"),),extract)
setparam(sep,"island",10,sids)
source=evaluated_mesh(obj)
obj.modifiers.remove(sep)
print("ISLAND",len(source.vertices),len(source.polygons),flush=True)

def new_cut(variant):
    g=z.build_axis_cut(bpy)
    if variant!="baseline":
        # Only vary the actual filled triangle coordinates. Keep production
        # edge capture, partition checks and merge untouched.
        y0,z0=None,None
        _,y0,z0=g.xyz("Compare bbox min",g.output(g.nodes["Island bounds"],"Min"))
        _,y1,z1=g.xyz("Compare bbox max",g.output(g.nodes["Island bounds"],"Max"))
        W=g.output(g.nodes["Padded transverse width"],"Value")
        H=g.output(g.nodes["Padded transverse height"],"Value")
        p=g.output(g.nodes["Padding min 0.01"],"Value")
        ymin=g.math("Compare ymin","SUBTRACT",y0,p);ymax=g.math("Compare ymax","ADD",y1,p)
        zmin=g.math("Compare zmin","SUBTRACT",z0,p);zmax=g.math("Compare zmax","ADD",z1,p)
        cy=g.output(g.nodes["Y center"],"Value")
        cz=g.math("Compare Z center","ADD",z0,g.math("Compare Z halfspan","MULTIPLY",g.math("Compare span Z","SUBTRACT",z1,z0),.5))
        iw=g.output(g.node("Compare corner index","GeometryNodeInputIndex"),"Index")
        first=g.compare("Compare corner 0","EQUAL",iw,0,"INT")
        second=g.compare("Compare corner 1","EQUAL",iw,1,"INT")
        if variant=="right":
            # (+Y,+Z) winding: (bottom-left, bottom-right, top-left).
            a=(ymin,zmin)
            b=(g.math("Compare right","ADD",ymax,W),zmin)
            c=(ymin,g.math("Compare top","ADD",zmax,H))
        elif variant=="right_flipped":
            a=(ymax,zmax)
            b=(g.math("Compare left","SUBTRACT",ymin,W),zmax)
            c=(ymax,g.math("Compare bottom","SUBTRACT",zmin,H))
        elif variant=="side_apex":
            a=(g.math("Compare side apex","ADD",ymax,W),cz)
            b=(ymin,g.math("Compare top","ADD",cz,H))
            c=(ymin,g.math("Compare bottom","SUBTRACT",cz,H))
        elif variant=="squat":
            # Pad-preserving 25% extra height; wider triangle if tall/slim.
            # At padded top cross-section W, so height/width tradeoff 5:1.
            a=(cy,g.math("Compare top","ADD",zmax,g.math("Compare quarter height","MULTIPLY",H,.25)))
            halfwidth=g.math("Compare half base","MULTIPLY",W,2.5)
            b=(g.math("Compare left","SUBTRACT",cy,halfwidth),zmin)
            c=(g.math("Compare right","ADD",cy,halfwidth),zmin)
        else:raise ValueError(variant)
        U=g.switch("Compare U","FLOAT",first,g.switch("Compare U second","FLOAT",second,c[0],b[0]),a[0])
        Z=g.switch("Compare Z","FLOAT",first,g.switch("Compare Z second","FLOAT",second,c[1],b[1]),a[1])
        n=g.nodes["Place triangle"]
        g.put(z.socket(n.inputs,"Position"),g.combine("Compare exact X plane",g.outs(g.nodes["Group Input"],"x"),U,Z))
        # Graph.finish validates every recorded route; remove obsolete link route.
        target=z.socket(n.inputs,"Position").identifier
        g.routes=[r for r in g.routes if r[2]!=n.name or r[3]!=target or r[0]=="Compare exact X plane"]
    o=g.nodes["Group Output"]
    for key,node in (("difference","DIFFERENCE Remove cutter faces"),("intersect","INTERSECT Remove cutter faces")):
        g.interface(key,key,"GEO","OUTPUT");g.put(g.ins(o,key),g.output(g.nodes[node]))
    g.finish()
    return g
def route(h,i):
    r=h.call("Production cut",cut,geo=i["geo"],x=i["x"])
    g=r["cut"]
    for j,k in ((1,"difference"),(2,"intersect"),(3,"cutter")):
        g=h.switch("Select "+k,"GEOMETRY",h.compare("Choice "+k,"EQUAL",i["output"],j,"INT"),g,r[k])
    return g
def get(m,x,output=0):
    obj.data=m;setparam(trace,"x",x,tids);setparam(trace,"output",output,tids);return evaluated_mesh(obj)

rows=[]
for variant in ["baseline","right","right_flipped","side_apex","squat"]:
    cut=new_cut(variant)
    trace,tids=make_stage("Compare "+variant,(("x","Cut X","FLOAT"),("output","Trace output","INT")),route)
    m=source
    X=[v.co.x for v in source.vertices]
    steps=[x for x in xs if min(X)<x<max(X)]
    extras=[]
    crossover=0
    for x in steps:
        e=expected(m,x)
        out=get(m,x)
        extras+=candidates(out,x,e)
        crossover+=sum(min(out.vertices[j].co.x for j in f.vertices)<x-1e-6 and max(out.vertices[j].co.x for j in f.vertices)>x+1e-6 for f in out.polygons)
        m=out
    row=dict(variant=variant,steps=len(steps),vertices=len(m.vertices),faces=len(m.polygons),extras=len(extras),crossed_faces=crossover)
    rows.append(row);print("SHAPE",json.dumps(row),flush=True)
    obj.modifiers.remove(trace)
print("SHAPE_REPORT",json.dumps(rows),flush=True)
Path(sys.argv[-1]).write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2))

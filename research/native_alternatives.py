"""Research-only native A/B: actual TEST19 D11 strip labels and roots.
No changes to z_bend.py, production behavior, or eligibility criteria.
"""
import bpy,sys,json,statistics,time,collections,math
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy)
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path(sys.argv[-1]);out.parent.mkdir(parents=True,exist_ok=True)
def field_min(g,key,domain,kind,field,group):
    n=g.node(key,"GeometryNodeFieldMinAndMax",data_type=kind,domain=domain)
    g.wire(n,Value=field,Group_ID=group)
    return g.output(n,"Min")
def native_components():
    g,i,o=z.stage(bpy,"Research D11 native face groups",(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    idx=g.output(g.node("Face address","GeometryNodeInputIndex"),"Index")
    eligible=z.read_point(g,"Eligible FACE",z.ALT_ELIGIBLE,"INT")
    kind=z.read_point(g,"Actual certified edge class",z.ALT_ADJ_TYPE,"INT")
    groups=g.node("One native face partition","GeometryNodeEdgesToFaceGroups")
    g.wire(groups,Boundary_Edges=g.compare("Only certified longitudinal edges pass","NOT_EQUAL",kind,1,"INT"))
    low=field_min(g,"Canonical smallest FACE address","FACE","INT",idx,g.output(groups,"Face Group ID"))
    label=g.switch("Mask noneligible faces","INT",eligible,-1,low)
    g.put(g.ins(o,"mesh"),z.store_face(g,"Store exact strip representative",i["geo"],z.ALT_STRIP_ID,label))
    return g
def native_roots():
    g,i,o=z.stage(bpy,"Research D11 grouped root min",(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    cid=g.output(g.node("Native island ID","GeometryNodeInputMeshIsland"),"Island Index")
    lo=z.read_point(g,"Actual lower station",z.ALT_GRAPH_LO,"FLOAT")
    hi=z.read_point(g,"Actual upper station",z.ALT_GRAPH_HI,"FLOAT")
    lowest=field_min(g,"Grouped lower station","POINT","FLOAT",lo,cid)
    tied=g.compare("All minimum lower stations","EQUAL",lo,lowest)
    mask=g.switch("Ignore nonminimum station","FLOAT",tied,3.4028234663852886e38,hi)
    upper=field_min(g,"Grouped upper station","POINT","FLOAT",mask,cid)
    root=g.boolean("Actual root including exact ties","AND",tied,g.compare("Equals minimum upper among lower ties","EQUAL",hi,upper))
    g.put(g.ins(o,"mesh"),z.store_point(g,"Store root",i["geo"],z.ALT_ROOT,"BOOLEAN",root))
    return g
def wrap(stage,key):
    stage.finish()
    g,i,o=z.stage(bpy,key,(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    r=g.call("Actual stage",stage,geo=i["geo"])
    g.put(g.ins(o,"mesh"),r["mesh"]);g.finish()
    return g.tree
base_components=wrap(z.build_strip_components_witness(bpy),"Test19 strip label baseline")
new_components=wrap(native_components(),"Native strip label candidate")
base_roots=wrap(z.build_strip_root_witness(bpy,runtime=True),"Test19 root baseline")
new_roots=wrap(native_roots(),"Grouped root candidate")
def store(m,name,domain,kind,values):
    a=m.attributes.get(name) or m.attributes.new(name,kind,domain)
    a.data.foreach_set("value",values)
def mesh(name,vertices,edges,faces):
    m=bpy.data.meshes.new(name);m.from_pydata(vertices,edges,faces);m.update();return m
def grid(nx,ny):
    verts=[(x,y,0.) for y in range(ny+1) for x in range(nx+1)]
    f=[]
    for y in range(ny):
        for x in range(nx):
            a=y*(nx+1)+x;f.append((a,a+1,a+nx+2,a+nx+1))
    m=mesh("grid",verts,[],f)
    incidence=collections.defaultdict(list)
    for p in m.polygons:
        for li in p.loop_indices:incidence[m.loops[li].edge_index].append(p.index)
    def edit(m,t):
        eligible=[int((j+3*t)%17!=0) for j in range(len(f))]
        kinds=[];aa=[];bb=[];adj=[[] for _ in f]
        for e in m.edges:
            q=incidence[e.index]
            a,b=q if len(q)==2 else (-1,-1)
            good=a>=0 and eligible[a] and eligible[b] and (e.index+t)%7!=0
            k=1 if good and a//nx==b//nx else 2 if good else 0
            kinds.append(k);aa.append(a);bb.append(b)
            if k==1:adj[a].append(b);adj[b].append(a)
        for name,domain,vals in ((z.ALT_ELIGIBLE,"FACE",eligible),(z.ALT_ADJ_TYPE,"EDGE",kinds),
                                 (z.ALT_ADJ_A,"EDGE",aa),(z.ALT_ADJ_B,"EDGE",bb)):
            store(m,name,domain,"INT",vals)
        labels=[-1]*len(f)
        for a in range(len(f)):
            if eligible[a] and labels[a]<0:
                stack=[a];labels[a]=a
                while stack:
                    k=stack.pop()
                    for j in adj[k]:
                        if labels[j]<0:labels[j]=a;stack.append(j)
        return labels
    return m,edit
def roots(n):
    verts=[];edges=[]
    for j in range(n):
        k=len(verts);verts.extend((j*4+x,0.,0.) for x in range(3));edges.extend(((k,k+1),(k+1,k+2)))
    m=mesh("private graph",verts,edges,[])
    def edit(m,t):
        lo=[];hi=[];expected=[]
        for j in range(n):
            lower=[float((j+t)%3),float((j+t)%3),float((j+1+t)%3)]
            upper=[float((j+t)%4),float((j+t+(j%2))%4),float((j+t)%5)]
            lo+=lower;hi+=upper
            key=list(zip(lower,upper));mn=min(key);expected.extend(x==mn for x in key)
        store(m,z.ALT_GRAPH_LO,"POINT","FLOAT",lo);store(m,z.ALT_GRAPH_HI,"POINT","FLOAT",hi)
        return expected
    return m,edit
def signature(m,attr):
    a=m.attributes[attr]
    return ([x.value for x in a.data], [tuple(x.co) for x in m.vertices],
            [tuple(e.vertices) for e in m.edges],[tuple(p.vertices) for p in m.polygons])
def test(name,fixture,groups,attr):
    src,edit=fixture;objs=[]
    # Both branches get identical immutable source topology; only native evaluation is timed.
    for j,tree in enumerate(groups):
        o=bpy.data.objects.new(name+str(j),src.copy());bpy.context.scene.collection.objects.link(o)
        mod=o.modifiers.new("research","NODES");mod.node_group=tree;objs.append(o)
    samples=[[],[]]
    for t in range(7):
        sig=[None,None]
        for j in ((0,1) if t%2==0 else (1,0)):
            ob=objs[j];expect=edit(ob.data,t);ob.data.update();ob.update_tag()
            ts=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();eo=ob.evaluated_get(dg);em=eo.data;dt=(time.perf_counter()-ts)*1000
            sig[j]=signature(em,attr)
            assert sig[j][0]==expect,(name,j,t,"independent oracle mismatch")
            if t:samples[j].append(dt)
        assert sig[0]==sig[1],(name,t,"native output mismatch")
    row=dict(case=name,points=len(src.vertices),edges=len(src.edges),faces=len(src.polygons),equal=True,ms=[statistics.median(s) for s in samples],samples=samples)
    print("NATIVE_ALTERNATIVE",json.dumps(row),flush=True)
    for ob in objs:bpy.data.objects.remove(ob,do_unlink=True)
    return row
rows=[]
def save():out.write_text(json.dumps(dict(version=bpy.app.version,hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2))
for nx,ny in [(8,8),(16,16),(24,24)]:
    rows.append(test(f"strips_{nx}x{ny}",grid(nx,ny),(base_components,new_components),z.ALT_STRIP_ID));save()
for n in [8,32,128]:
    rows.append(test(f"roots_{n}_components",roots(n),(base_roots,new_roots),z.ALT_ROOT));save()
print("NATIVE_ALTERNATIVES_PASS",flush=True)

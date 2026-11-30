"""Native TEST17/TEST20 A/B for actual D11 strip labels, roots and quad correspondence.
Checks canonical evidence, independent strip/root oracles and dirty-evaluation timing.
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
def wrap(stage,key):
    stage.finish()
    g,i,o=z.stage(bpy,key,(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    r=g.call("Actual stage",stage,geo=i["geo"])
    g.put(g.ins(o,"mesh"),r["mesh"]);g.finish()
    return g.tree
base_components=wrap(z.build_strip_components_witness(bpy),"Test17 strip label baseline")
new_components=wrap(z.build_strip_components_grouped(bpy),"Native strip label candidate")
base_roots=wrap(z.build_strip_root_witness(bpy,runtime=True),"Test17 root baseline")
new_roots=wrap(z.build_strip_roots_grouped(bpy),"Grouped root candidate")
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


def wrap_cycle(stage,key,tol):
    stage.finish()
    g,i,o=z.stage(bpy,key,(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
    r=g.call("Actual matcher",stage,geo=i["geo"],source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),tol=tol)
    g.put(g.ins(o,"mesh"),r["mesh"]);g.finish();return g.tree
def quad_fixture(n,kind):
    # Independent faces, mirrored reverse cycles with varied cyclic shift.
    # For same-X stress, many candidates share the same key; duplicates and
    # unmatched finals must not be lost by narrowing.
    faces=[];vertices=[]
    def add(points):
        a=len(vertices);vertices.extend(points);faces.append(tuple(range(a,a+len(points))))
    for j in range(n):
        x=.2 if kind=="same_x" else 1.+j*.13
        y=j*.22
        f=[(x,y,0.),(x+.04,y,0.),(x+.04,y,.12),(x,y,.12)]
        add(f);add([(-f[(j-k)%4][0],f[(j-k)%4][1],f[(j-k)%4][2]) for k in range(4)])
        if j%5==0:add([(x,y,2.),(x,y+.1,2.),(x,y,2.1)])
    if kind=="duplicate":
        add([vertices[k] for k in faces[0]]);add([vertices[k] for k in faces[1]])
    if kind=="central":add([(-.1,0.,0.),(.1,0.,0.),(.1,0.,.1),(-.1,0.,.1)])
    m=mesh("Quad fixture "+kind,vertices,[],faces)
    return m
def put_source(m,t,kind):
    source=m.attributes.get(z.TRI_SOURCE) or m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
    a=[]
    for l in m.loops:
        p=m.vertices[l.vertex_index].co
        # Small asymmetric changes of SOURCE only, including near-tolerance.
        xx=p.x
        if kind=="near" and l.index%4==1:xx+=((-1)**t)*7e-6
        a.extend((xx,p.y,p.z))
    source.data.foreach_set("vector",a);m.update()
def quad_sig(m):
    return ([tuple(v.co) for v in m.vertices],[tuple(e.vertices) for e in m.edges],[tuple(p.vertices) for p in m.polygons],
        tuple(tuple(x.value for x in m.attributes[a].data) for a in (z.TRI_MATCH_COUNT,z.TRI_MATCH_FACE,z.TRI_MATCH_SHIFT,z.TRI_MATCH_RECIPROCAL)))
for n,kind in [(8,"central"),(24,"duplicate"),(24,"near"),(32,"same_x"),(128,"normal")]:
    g0=wrap_cycle(z.build_quad_cycle_witness(bpy),"TEST17 exhaustive "+kind,z.TRI_MATCH_EPS)
    g1=wrap_cycle(z.build_quad_cycle_indexed(bpy),"TEST20 indexed "+kind,z.TRI_MATCH_EPS)
    src=quad_fixture(n,kind);obs=[]
    for k,tree in enumerate((g0,g1)):
        o=bpy.data.objects.new(kind+str(k),src.copy());bpy.context.scene.collection.objects.link(o)
        mod=o.modifiers.new("Matcher","NODES");mod.node_group=tree;obs.append(o)
    samples=[[],[]]
    for t in range(7):
        results=[None,None]
        for k in ((0,1) if t%2==0 else (1,0)):
            ob=obs[k];put_source(ob.data,t,kind);ob.update_tag()
            ts=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();em=ob.evaluated_get(dg).data;dt=(time.perf_counter()-ts)*1000
            results[k]=quad_sig(em)
            if t:samples[k].append(dt)
        assert results[0]==results[1],(kind,t,"exact match evidence differs")
    row=dict(case="quad_"+kind,faces=len(src.polygons),equal=True,ms=[statistics.median(x) for x in samples],samples=samples)
    rows.append(row);save();print("NATIVE_ALTERNATIVE",json.dumps(row),flush=True)
    for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
# An unresolved upstream n-gon certificate can legitimately leave an empty
# mesh. Exact-name scratch removal must not add user-visible warnings in
# that case, even when the public emitter is Beauty and bypasses planning.
for kind,vertices,edges in (("empty",[],[]),("loose",[(0.,0.,0.),(1.,0.,0.)],[(0,1)])):
    src=mesh("Faceless "+kind,vertices,edges,[])
    obs=[]
    for k,builder in enumerate((z.build_quad_cycle_witness,z.build_quad_cycle_indexed)):
        tree=wrap_cycle(builder(bpy),"Faceless "+kind+" "+str(k),z.TRI_MATCH_EPS)
        ob=bpy.data.objects.new(kind+str(k),src.copy());bpy.context.scene.collection.objects.link(ob)
        mod=ob.modifiers.new("Matcher","NODES");mod.node_group=tree
        obs.append((ob,mod))
    sig=[];warnings=[]
    for ob,mod in obs:
        ob.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
        em=ob.evaluated_get(dg).data
        sig.append(([tuple(v.co) for v in em.vertices],[tuple(e.vertices) for e in em.edges],len(em.polygons)))
        warnings.append([w.message for w in mod.node_warnings])
        assert not any(a.name.startswith("Z_Bend_QuadSearch") for a in em.attributes)
    assert sig[0]==sig[1] and warnings[0]==warnings[1],(kind,sig,warnings)
    rows.append(dict(case="quad_no_faces_"+kind,equal=True,warnings=warnings));save()
    for ob,mod in obs:bpy.data.objects.remove(ob,do_unlink=True)
print("NATIVE_ALTERNATIVES_PASS",flush=True)

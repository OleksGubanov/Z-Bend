"""R42: actual D06 groups on a binary-exact piecewise planar guide."""
import bpy,sys,json,math
from hashlib import sha256
from pathlib import Path
p=Path(__file__).resolve().with_name("blender_53_generator.py")
env={"__file__":str(p),"__name__":"__main__"}
exec(compile(p.read_text().split("for case,fn in [(")[0],str(p),"exec"),env)
z=env["z"];evaluate=env["evaluate"];mesh=env["mesh"]
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
bpy.ops.wm.read_factory_settings(use_empty=True)
# Shape deliberately has stations only .01 apart in a second test. Inputs
# must be normalized on full guide length, not residual profile length.
def fixture(S,P,tags):
    obj=mesh("Reference guide",P,edges=[(i,i+1) for i in range(len(S)-1)])
    for k,name,type_,vals in ((0,z.MAP_S,"FLOAT",S),(1,z.GUIDE_TAG,"INT",tags),(2,"Z_Bend_Station","INT",list(range(len(S))))):
        a=obj.data.attributes.new(name,type_,"POINT");a.data.foreach_set("value",vals)
    return obj
obj=fixture([0.,1.,1.25,1.75,2.75],[(0.,0.,0.),(1.,0.,0.),(1.25,0.,0.),(1.25,.5,0.),(1.25,1.5,0.)],[1,2,0,4,8])
fields=(("geo","Guide","GEO"),("L","Guide length","FLOAT"),("a","Source start","FLOAT"),("b","Source end","FLOAT"),("m0","Straight X","FLOAT"),("m1","Straight Y","FLOAT"),("f0","Freeze X","FLOAT"),("f1","Freeze Y","FLOAT"),("sm","Snap Straights","BOOL"),("sf","Snap Freeze","BOOL"),("rule","Rule","INT"),("manual","Manual","BOOL"),("mode","Length mode","INT"),("custom","Custom length","FLOAT"))
h,i,o=z.stage(bpy,"Input reserve fixture",fields,(("guide","Guide","GEO"),("margin","Margin states","GEO"),("knots","Knots","GEO"),("freeze","Freeze states","GEO"),("sections","Sections","GEO")))
rank=z.build_snap_straights(bpy);mg=z.build_straight_margins(bpy,rank)
a=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,a);f=z.build_paired_map_field(bpy);manual=z.build_manual_fixed(bpy,f)
fr=z.build_snap_straights(bpy,freeze_fit=True);joint=z.build_fit_snap_manual(bpy,auto,fr,manual)
er=z.build_snap_straights(bpy,freeze_fit=True,exterior=True);ej=z.build_exterior_snap_manual(bpy,auto,er,manual,f,extended=True,witness=True)
se=z.build_section_table(bpy)
for g in (rank,mg,a,auto,f,manual,fr,joint,er,ej,se):g.finish()
M=h.call("Straight",mg,before_bent=i["geo"],before_flat=i["geo"],before_valid=True,before_length=i["L"],m0=i["m0"],m1=i["m1"],snap=i["sm"],rule=i["rule"])
common=dict(guide=M["bent"],guide_valid=M["valid"],length=i["L"],selected=True,a=i["a"],b=i["b"],mode=i["mode"],f0=i["f0"],f1=i["f1"])
A=h.call("Automatic",auto,**common,custom=i["custom"],alignment=0,offset=0.,manual=False,snap=False,m0=0.,m1=0.)
fit=h.compare("Fit","EQUAL",i["mode"],0,"INT")
F=h.call("Fit snap",joint,**common,snap=True,rule=i["rule"],manual=i["manual"],width=0.,bias=0.)
E=h.call("Exterior snap",ej,**common,snap=True,rule=i["rule"],manual=i["manual"],width=0.,bias=0.,custom=i["custom"],alignment=0,offset=0.)
N=h.call("Unsnapped Manual",manual,guide=M["bent"],auto_valid=A["valid"],a=i["a"],b=i["b"],q=A["q"],r=A["r"],f0=A["f0_out"],f1=A["f1_out"],fit=fit,anchor=A["anchor"],width=0.,bias=0.)
def choose(k,kind):return h.switch(k+" snapped mode",kind,fit,E[k],F[k])
def unsnap(k,kind):return h.switch(k+" automatic or Manual",kind,i["manual"],A[k],N[k])
def state(out,rows):
    line=h.node(out+" rows","GeometryNodeMeshLine");h.wire(line,Count=len(rows));idx=h.output(h.node(out+" index","GeometryNodeInputIndex"),"Index")
    pos=rows[0]
    for j,p in enumerate(rows[1:],1):pos=h.switch(out+str(j),"VECTOR",h.compare(out+str(j)+" row","EQUAL",idx,j,"INT"),pos,p)
    h.put(h.ins(o,out),h.set_position(out+" values",h.output(line,"Mesh"),pos))
h.put(h.ins(o,"guide"),M["bent"])
section=h.call("Actual deformation section table",se,guide=M["bent"],guide_valid=M["valid"],mode=0)
h.put(h.ins(o,"sections"),section["table"])
state("margin",[h.combine("Margins",M["valid"],M["m0_out"],M["m1_out"])])
def dist(k):return h.switch(k+" resolved","FLOAT",i["sf"],A[k],choose(k,"FLOAT"))
valid=h.switch("Resolved valid","BOOLEAN",i["sf"],unsnap("valid","BOOLEAN"),choose("valid","BOOLEAN"))
state("freeze",[h.combine("Freeze",valid,dist("f0_out"),dist("f1_out")),h.combine("Snap",choose("u","FLOAT"),choose("v","FLOAT"),choose("found","BOOLEAN"))])
h.put(h.ins(o,"knots"),h.switch("Output knot table","GEOMETRY",i["sf"],unsnap("knots","GEOMETRY"),choose("knots","GEOMETRY")))
h.finish()
base=dict(L=2.75,a=0.,b=2.75,mode=0,custom=2.75,m0=0.,m1=0.,f0=0.,f1=0.,sm=False,sf=False,rule=1,manual=False)
rows=[]
out=Path(sys.argv[-1])
def case(name,patch,*,o=obj,margin=None,freeze=None,straight=False,joined=None,shared_freeze=False):
    v=dict(base,**patch);G=evaluate(o,h,"guide",**v);m=evaluate(o,h,"margin",**v)["verts"][0];fr=evaluate(o,h,"freeze",**v)["verts"];K=evaluate(o,h,"knots",**v)
    assert m[0] and fr[0][0],(name,m,fr)
    S=G["attrs"][z.MAP_S];T=G["attrs"][z.GUIDE_TAG]
    A=next(s for s,t in zip(S,T) if t&2);B=next(s for s,t in zip(S,T) if t&4)
    if margin:assert max(abs(x-y) for x,y in zip(m[1:],margin))<2e-6,(name,m,margin)
    if freeze:assert max(abs(x-y) for x,y in zip(fr[0][1:],freeze))<2e-6,(name,fr,freeze)
    if straight:
        assert A==B,(name,S,T)
        assert len(evaluate(o,h,"sections",**v)["verts"])==len(S),(name,S)
        start,end=G["verts"][0],G["verts"][-1];d=tuple(y-x for x,y in zip(start,end))
        for vtx in G["verts"]:
            u=tuple(y-x for x,y in zip(start,vtx));assert abs(d[0]*u[1]-d[1]*u[0])<2e-6,(name,G)
    X,Y=K["attrs"][z.MAP_X],K["attrs"][z.MAP_S]
    assert all(x<y for x,y in zip(X,X[1:])) and all(x<y for x,y in zip(Y,Y[1:])),(name,K)
    if shared_freeze:
        assert len(X)==3 and X==Y and K["attrs"][z.MAP_ROLE]==[1,6,8],(name,K)
    if joined is not None:
        assert fr[0][1]==A and Y[1]==A and abs(X[1]-X[0]-A)<2e-6,(name,A,fr,K)
    rows.append(dict(case=name,status="PASS",margin=list(m),freeze=fr,guide_stations=S,A=A,B=B,source_knots=X,target_knots=Y))
    print("RESERVE",name,rows[-1],flush=True)
    out.write_text(json.dumps(dict(version=list(bpy.app.version),source_sha256=sha256((p.parent.parent/"z_bend.py").read_bytes()).hexdigest(),build_hash=bpy.app.build_hash.decode(),cases=rows),indent=2))
for side in (0,1):
    for sm in (False,True):
        for rule in (0,1,2):
            case(f"full_margin/{side}/{sm}/{rule}",dict(m0=3. if side==0 else 0.,m1=3. if side else 0.,sm=sm,rule=rule),margin=(0.,.75) if side else (.75,0.),straight=True)
for snap in (False,True):
    for manual in (False,True):
        for side in (0,1):
            case(f"full_freeze/{side}/{snap}/{manual}",dict(f0=2.75 if side==0 else 0.,f1=2.75 if side else 0.,sf=snap,manual=manual),freeze=(0.,2.75) if side else (2.75,0.))
case("proportional_margin_pair",dict(m0=3.,m1=3.),margin=(.365,.365))
case("proportional_freeze_pair",dict(f0=3.,f1=1.),freeze=(2.0475,.6825))
# Real post-margin station at 1.25; unsnapped requests remain exact,
# while Freeze snap uses the *same* finalized boundary (not original grid).
for sm in (False,True):
    for sf in (False,True):
        case(f"combined/{sm}/{sf}",dict(m0=1.24,f0=1.24,sm=sm,sf=sf,manual=True),freeze=(1.25 if sm and sf else 1.24,0.),joined=True if sf else None)
# No reserve may exclude a valid original station only .01 from the end.
near=fixture([0.,1.,1.25,1.75,1.76],[(0.,0.,0.),(1.,0.,0.),(1.25,0.,0.),(1.25,.5,0.),(1.25,.51,0.)],[1,2,0,4,8])
case("snap_with_less_than_002_free",dict(L=1.76,b=2.,f0=1.75,sf=True),o=near,freeze=(1.75,0.))
case("shared_full_freeze",dict(f0=1.7,f1=1.,sf=True),freeze=(1.75,1.),shared_freeze=True)
case("exterior_full_freeze",dict(mode=1,f0=2.75,sf=True),freeze=(2.75,0.))
# Original end shoulder has zero length. Exact full conversion must now
# produce a valid two-point section table, not an artificial third point.
terminal=fixture([0.,1.,1.25,1.75],[(0.,0.,0.),(1.,0.,0.),(1.25,0.,0.),(1.25,.5,0.)],[1,2,0,12])
case("terminal_straight",dict(L=1.75,b=1.75,m0=3.),o=terminal,straight=True)
print("PASSED",len(rows),flush=True)

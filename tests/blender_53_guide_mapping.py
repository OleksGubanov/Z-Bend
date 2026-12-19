"""Reopen the saved Guide Mapping example. Check evaluated geometry in Blender 5.3.x."""
from itertools import product
from math import pi, sin, cos, tan
import bpy, json
import numpy as np

assert bpy.app.version[:2]==(5,3)
scene=bpy.data.scenes["Guide • Wall + Window"]
bpy.context.window.scene=scene
frame=scene.objects["Window | Segments 3 + 7"]
wall=scene.objects["Wall | Fit Guide"]
tree=frame.modifiers[0].node_group
ids=json.loads(tree["Z_Bend_public_socket_ids"])
assert len(ids)==61 and "custom_length" not in ids and "Socket_27" not in ids.values()
assert ids["radius"]=="Socket_14" and ids["cut_length"]=="Socket_75"
sockets={s.identifier:s for s in tree.interface.items_tree if s.item_type=="SOCKET"}
assert "Final Length" not in {s.name for s in sockets.values()}
assert sockets[ids["radius"]].socket_type=="NodeSocketFloat" and sockets[ids["radius"]].subtype=="DISTANCE"
assert all(sockets[ids[k]].dimensions==2 for k in ("setback","straight_length","length"))
assert [sockets[ids[k]].position for k in ("length_mode","cut_length","alignment")]==[0,1,2]
for ob in (wall,frame):
    inputs=ob.modifiers[0].properties.inputs
    assert getattr(inputs,ids["size_mode"]).value=="Radius"
    assert abs(getattr(inputs,ids["radius"]).value-4.2)<1e-6
assert not bpy.data.libraries and bpy.data.images["UV • 50 mm"].packed_file
assert not [n for t in bpy.data.node_groups for n in t.nodes if n.type=="UNDEFINED"]
def setv(obj,**params):
    m=obj.modifiers[0]
    for k,v in params.items():getattr(m.properties.inputs,ids[k]).value=v
    obj.update_tag()

def get(obj,preview="Result",warning=None,**params):
    setv(obj,preview=preview,**params)
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    mesh=obj.evaluated_get(dg).data
    warnings=[w.message for w in obj.modifiers[0].node_warnings]
    if warning is not None:assert any(warning in w for w in warnings),warnings
    else:assert not warnings,(params,warnings)
    xyz=np.array([tuple(v.co) for v in mesh.vertices])
    assert np.isfinite(xyz).all() and len(mesh.polygons)>0
    return xyz

def close(x,y,tol=2e-5):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0)

step=2.*4.2*sin(pi/36)
size=4*step+.58
# Independent prediction in the unbent source. Subtract 580 mm from
# each edge, then map four chord boundaries into the free interval.
def new_planes(obj):
    original=np.array([v.co.x for v in obj.data.vertices])
    xx=get(obj,"Sliced Mesh")[:,0]
    return np.unique(xx[~np.isin(xx,original)].round(5))
x=new_planes(frame)
close(x,[-.92,-1.5*step*1.84/(size-1.16),-.5*step*1.84/(size-1.16),
          .5*step*1.84/(size-1.16),1.5*step*1.84/(size-1.16),.92])
wall_x=new_planes(wall)
close(wall_x,step*np.arange(-4.5,5.,1.))
close(x[1:-1]*(size-1.16)/1.84,wall_x[3:7])
# Test clearance against the measured wall cuts, without adding any inputs.
half_width=size/2
posts=((-half_width,-half_width+.58),(half_width-.58,half_width))
for j,(left,right) in zip((3,7),posts):
    margins=[left-wall_x[j-1],wall_x[j]-right]
    close(margins,[(step-.58)/2]*2)
    print("POST",j,"clearance mm",np.round(np.array(margins)*1000,3))
assert len(get(frame))==2096 and len(get(wall))==112
print("PASS saved frame, wall, shared guide and segments 3/7")

# A denser guide intentionally crosses each frozen post. At 36 segments
# the old float32 difference of adjacent parameters rejected this circle.
original=np.array([tuple(v.co) for v in frame.data.vertices])
setv(frame,segments=36)
setv(wall,segments=36)
xx=new_planes(frame)
dense_step=2.*4.2*sin(pi/144.)
for k in (7,8,9):
    dist=size/2-k*dense_step
    assert 0.<dist<.58
    for side in (-1,1):
        assert np.min(abs(xx-side*(1.5-dist)))<2e-5,(xx,dist,side)
assert len(get(frame))>2096 and len(get(wall))>112
assert np.array_equal(original,[tuple(v.co) for v in frame.data.vertices])
print("PASS 36 segments, three cuts inside each frozen post, unchanged source")

# Test the user's manual editing workflow up to Apply on a disposable copy.
copy=frame.copy()
copy.data=frame.data.copy()
scene.collection.objects.link(copy)
frame.select_set(False)
copy.select_set(True)
bpy.context.view_layer.objects.active=copy
try:
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    def snapshot(mesh):
        return ([v.co[:] for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons],
                [l.uv[:] for l in mesh.uv_layers.active.data])
    expected=snapshot(copy.evaluated_get(dg).data)
    assert len(expected[0])>len(original)
    assert bpy.ops.object.modifier_apply(modifier=copy.modifiers[0].name)=={"FINISHED"}
    assert not copy.modifiers and snapshot(copy.data)==expected
    assert np.array_equal(original,[tuple(v.co) for v in frame.data.vertices])
    print("PASS Apply on a copy with matching vertices, faces and UVs")
finally:
    mesh=copy.data
    bpy.data.objects.remove(copy,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.context.view_layer.objects.active=frame
    frame.select_set(True)

obj=bpy.data.objects.new("Length test",bpy.data.meshes.new("Strip"))
scene.collection.objects.link(obj)
obj.modifiers.new("Test","NODES").node_group=tree
def strip(span):
    mesh=bpy.data.meshes.new("Flat strip")
    mesh.from_pydata([(x,0.,z) for x in (-span/2,span/2) for z in (0.,1.)],[],[(0,2,3,1)])
    mesh.update()
    obj.data=mesh
strip(1.)
setv(obj,origin_anchor="Middle",alignment="Bend Middle",length_mode="Custom Length",
     cut_length=1.2,freeze=(.1,.1),segments=9,setback=(.5,0.),length=(1.5,0.))
def ordered(warning=None,**settings):
    a=get(obj,"Sliced Mesh",warning,**settings)
    b=get(obj,warning=warning)
    assert len(a)==len(b)>4
    close(a[:,2],b[:,2])
    ii=np.flatnonzero(a[:,2]==0.)
    ii=ii[np.argsort(a[ii,0])]
    dx=np.diff(a[ii,0])
    assert np.all(dx>1e-5)
    return a[ii,0],b[ii,:2]
def path(**settings):
    x,p=ordered(**settings)
    moves=np.diff(p,axis=0)
    return x,np.linalg.norm(moves,axis=1),np.degrees(np.arctan2(moves[:,1],moves[:,0]))
x,d,_=path()
close(d.sum(),1.2)
close(d[[0,-1]],[.1,.1])
y,d,_=path(cut_length=1.4)
assert not np.array_equal(x,y)
close(d.sum(),1.4)
close(d[[0,-1]],[.1,.1])
y,d,_=path(length_mode="Custom on Guide",cut_length=1.2)
assert np.array_equal(x,y)
close(d.sum(),1.2)
y,d,_=path(cut_length=1.3)
assert not np.array_equal(x,y)
close(d.sum(),1.3)
assert np.array_equal(get(obj,"Prepared Mesh"),np.array([v.co[:] for v in obj.data.vertices]))
close(path(cut_length=0.)[1].sum(),1.)
print("PASS Cut Length in both Custom modes, zero default, protected lengths and prepared mesh")

# Independent circle oracle in Corner coordinates. Read actual evaluated
# vertices paired by index with Sliced Mesh, without using private guide data.
arms=(2.6,3.25)
setv(obj,length_mode="Fit Guide",freeze=(0.,0.),manual=False,origin_anchor="Corner",
     profile=.5,length=arms)
for degrees,radius,n in ((90,.5,9),(-90,.5,9),(60,.73,9),(-60,.65,12),(120,.5,9),
                         (30,.5,9),(90,.5,36),(90,.5,72),(90,.5,96)):
    theta=pi*degrees/180.
    s=radius*tan(abs(theta)/2.)
    sign=np.sign(theta)
    _,p=ordered(size_mode="Radius",angle=theta,radius=radius,segments=n)
    assert len(p)==n+3
    center=np.array([-s,sign*radius])
    close(np.linalg.norm(p[1:-1]-center,axis=1),radius)
    close(p[1],[-s,0.])
    close(p[-2],[s*cos(theta),s*sin(theta)])
    if abs(degrees)==90:close(np.linalg.norm(center),radius*2.**.5)
    close(np.linalg.norm(np.diff(p[1:-1],axis=0),axis=1),2*radius*sin(abs(theta)/(2*n)))
    close(ordered(size_mode="Setback",setback=(s,0.))[1],p)
    close(ordered(size_mode="Straight Length",straight_length=(arms[0]-s,arms[1]-s))[1],p)
_,p=ordered(size_mode="Setback",angle=pi/2,segments=9,setback=(.4,.7))
close(p[[1,-2]],[[-.4,0.],[0.,.7]])
close(ordered(size_mode="Straight Length",straight_length=(2.2,2.55))[1],p)
for lengths in ((.3,1.5),(1.5,.3),(.3,.3)):
    _,p=ordered(size_mode="Radius",radius=.5,length=lengths,warning="Radius limited")
    close(ordered(radius=.3)[1],p)
    assert len(p)==10+sum(v>.3 for v in lengths)
    start=int(lengths[0]>.3)
    close(np.linalg.norm(p[start:start+10]-[-.3,.3],axis=1),.3)
# Full radius, no straight edges. Test actual end faces at a nonzero depth.
for v in obj.data.vertices:v.co.y=.04
obj.data.update()
for comp in (0.,50.,100.):
    for sign in (-1.,1.):
        _,p=ordered(angle=sign*pi/2,thickness_compensation=comp)
        close(p[[0,-1]],[[-.3,.04],[-sign*.04,sign*.3]])
strip(1.)
print("PASS scalar radius, tangent points, square diagonal, chord lengths, arm limit and paired modes")
setv(obj,angle=pi/2,length=(1.5,0.),size_mode="Setback",setback=(.5,0.),origin_anchor="Middle")
for side in (0,1):
    def pair(value):return (0.,value) if side else (value,0.)
    def elbow(**kw):
        x,d,heading=path(**kw)
        if side:heading=heading[::-1]
        return x,d,abs(heading[1]-heading[0])
    contact=1.+sin(pi/36)
    x,d,turn=elbow(margins=pair(contact),snap_margins=True)
    close(turn,10.,.002)
    assert len(x)==11
    # Freeze and Straight select the same row, including Optimize Cuts.
    for rule in ("Previous","Nearest","Next"):
        request=contact+(.002 if rule=="Previous" else -.002 if rule=="Next" else 0.)
        y,d,turn=elbow(snap_freeze=True,freeze=pair(request),snap_rule=rule,margins=pair(request))
        assert len(y)==11
        close(turn,10.,.002)
        close(d[-1 if side else 0],contact)
    setv(obj,snap_freeze=False,freeze=(0.,0.),snap_rule="Nearest")
    for passed in (.000001,.00015):
        y,_,turn=elbow(margins=pair(contact+passed),snap_margins=False)
        close(turn,0.,.002)
        assert len(y)==11
    before,_,_=elbow(margins=pair(contact-.00015))
    assert len(before)==12
    for at in (contact,contact-.000001,contact-.000016,contact-.000031):
        y,_,turn=elbow(margins=pair(at))
        close(turn,10.,.002)
        assert len(y)==11
print("PASS elbow before / contact / after, common Freeze contacts, both sides and three snap rules")
strip(3.)
setv(obj,length=(1.5,1.75),setback=(.5,.5),angle=pi/2,
     alignment="Bend Middle",width=15.,bias=.2,segments=8,
     margins=(1.1,1.35),snap_margins=True,snap_rule="Nearest",origin_anchor="Corner",
     anchor_offset=(.125,-.25,.5),triangulate=False)
modes=(("Fit Guide",0.),("Original Length",0.),("Custom Length",2.7),("Custom on Guide",2.7))
for snap in (True,False):
    count=0
    for (mode,cut),man,freeze,shift in product(modes,(True,False),((.15,.2),(.15,0.),(0.,.2)),(.0,.105)):
        a=get(obj,length_mode=mode,cut_length=cut,manual=man,freeze=freeze,placement=shift,snap_freeze=snap)
        assert len(a)>=6 and np.ptp(a[:,1])>.1
        count+=1
    assert count==48
    print("PASS",count,"combinations, Snap Freeze =",snap)
strip(1.)
setv(obj,length=(1.5,0.),segments=9,placement=0.,manual=True,width=20.,bias=0.,
     margins=(0.,0.),freeze=(.1,.1),length_mode="Original Length",snap_freeze=False)
close(get(obj,warning="Reduce Bend Width"),[v.co[:] for v in obj.data.vertices])
get(obj,manual=False,snap_freeze=True,placement=8.,warning="unsnapped Freeze")
print("PASS conflicts and explicit recovery")

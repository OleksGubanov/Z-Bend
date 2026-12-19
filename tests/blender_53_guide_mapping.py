"""Reopen the saved Guide Mapping example. Check evaluated geometry in Blender 5.3.x."""
from itertools import product
from math import pi, sin
import bpy, json
import numpy as np

assert bpy.app.version[:2]==(5,3)
scene=bpy.data.scenes["Guide • Wall + Window"]
bpy.context.window.scene=scene
frame=scene.objects["Window | Segments 3 + 7"]
wall=scene.objects["Wall | Fit Guide"]
tree=frame.modifiers[0].node_group
ids=json.loads(tree["Z_Bend_public_socket_ids"])
assert len(ids)==62 and ids["custom_length"]=="Socket_27"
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

# In explicit cut mode even an automatic angled transit is independent of
# Final Length. Zero Cut Length still fits by actual final skin spans (1.4).
obj=bpy.data.objects["Window | Z-Bend"]
bpy.context.window.scene=bpy.data.scenes["Z-Bend 1.4 • Local Transit"]
locked=get(obj,"Sliced Mesh",cut_length=3.,custom_length=3.2)
assert np.array_equal(locked,get(obj,"Sliced Mesh",custom_length=4.))
assert not np.array_equal(locked,get(obj,"Sliced Mesh",cut_length=0.))
bpy.context.window.scene=scene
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
     custom_length=0.,cut_length=1.2,freeze=(.1,.1),segments=9,setback=(.5,0.),length=(1.5,0.))
def path(**settings):
    a=get(obj,"Sliced Mesh",**settings)
    b=get(obj)
    assert len(a)==len(b)>4
    close(a[:,2],b[:,2])
    ii=np.flatnonzero(a[:,2]==0.)
    ii=ii[np.argsort(a[ii,0])]
    dx=np.diff(a[ii,0])
    assert np.all(dx>1e-5)
    moves=np.diff(b[ii,:2],axis=0)
    return a[ii,0],np.linalg.norm(moves,axis=1),np.degrees(np.arctan2(moves[:,1],moves[:,0]))
x,d,_=path()
close(d.sum(),1.2)
close(d[[0,-1]],[.1,.1])
y,d,_=path(custom_length=1.4)
assert np.array_equal(x,y)
close(d.sum(),1.4)
close(d[[0,-1]],[.1,.1])
y,d,_=path(length_mode="Custom on Guide")
assert np.array_equal(x,y)
close(d.sum(),1.2)
y,d,_=path(cut_length=1.3)
assert not np.array_equal(x,y)
close(d.sum(),1.3)
assert np.array_equal(get(obj,"Prepared Mesh"),np.array([v.co[:] for v in obj.data.vertices]))
print("PASS independent planning, final resize, protected lengths, prepared mesh and automatic transition")
setv(obj,length_mode="Fit Guide",freeze=(0.,0.),manual=False)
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
     custom_length=2.8,alignment="Bend Middle",width=15.,bias=.2,segments=8,
     margins=(1.1,1.35),snap_margins=True,snap_rule="Nearest",origin_anchor="Corner",
     anchor_offset=(.125,-.25,.5),triangulate=False)
modes=(("Fit Guide",0.),("Original Length",0.),("Custom Length",0.),("Custom Length",2.7))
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

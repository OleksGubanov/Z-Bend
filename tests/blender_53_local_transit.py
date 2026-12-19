"""Run on a saved 1.4 example or generate the latest graph on the 1.3 frame with --build."""
from pathlib import Path
import json, math, sys
import bpy
import numpy as np

assert bpy.app.version[:2]==(5,3)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
if bpy.context.scene.name=="Guide • Wall + Window":
    bpy.context.window.scene=bpy.data.scenes["Z-Bend 1.4 • Local Transit"]
obj=bpy.context.object
assert obj.name=="Window | Z-Bend"
if "--build" in sys.argv:
    import z_bend
    obj.modifiers.remove(obj.modifiers[0])
    bpy.data.orphans_purge(do_recursive=True)
    mod,report=z_bend.generate(obj)
    assert not report['errors'],report['errors']
else:
    mod=obj.modifiers[0]
ids=json.loads(mod.node_group['Z_Bend_public_socket_ids'])
def setv(**kw):
    for k,v in kw.items():
        if "cut_length" not in ids and k=="radius":v=(v,0.)
        getattr(mod.properties.inputs,ids[k]).value=v
# Keep regression coverage of the archived 1.4 file as well.
def length_options(cut,legacy):
    return dict(cut_length=cut) if "cut_length" in ids else dict(custom_length=legacy)
def value(k):return getattr(mod.properties.inputs,ids[k]).value
def evaluate(preview):
    setv(preview=preview)
    obj.update_tag()
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    m=obj.evaluated_get(dg).data
    assert not mod.node_warnings[:],[w.message for w in mod.node_warnings]
    coords=np.array([tuple(v.co) for v in m.vertices])
    uvs=sorted((l.vertex_index,*uv.uv) for l,uv in zip(m.loops,m.uv_layers.active.data,strict=True))
    assert np.isfinite(coords).all() and len(m.polygons)>1
    return coords,uvs,len(m.loop_triangles)
def pair(**kw):
    setv(**kw)
    a,uv,n=evaluate('Sliced Mesh')
    b,other,count=evaluate('Result')
    assert uv==other and n==count and len(a)==len(b)
    return a,b,n
def original(sample):
    a,b,_=sample
    by_point={tuple(x):i for i,x in enumerate(a)}
    return np.array([b[by_point[tuple(v.co)]] for v in obj.data.vertices])
def close(a,b,eps=2e-5):
    err=np.abs(a-b).max()
    assert err<eps,err
zero=(0.,0.)
if "--build" not in sys.argv and "transit_mode" in ids:
    assert len(ids)==61 and mod.show_render and mod.show_viewport
    if "cut_length" in ids:assert value("cut_length")==0.
    assert not bpy.data.libraries and bpy.data.images["UV • 50 mm"].packed_file
    assert value('preview')=='Result' and value('transit_symmetric')
    assert not value('invert_selective') and not value('invert')
    assert value("length_mode")=="Custom Length"
    if "cut_length" not in ids:assert abs(value("custom_length")-3.2)<1e-6
    assert abs(value('transit_position')-100.*(.52/(1.5-.02/math.sqrt(2.)-.58)))<1.e-4
    assert tuple(value(k) for k in ('thickness_compensation','thickness_start','thickness_end'))==(0.,100.,100.)
    close(np.array(value('freeze')),np.array([.58,.58]))
    panels={p.name:p for p in mod.node_group.interface.items_tree if p.item_type=='PANEL'}
    detail=panels['Manual Transit']
    assert detail.parent==panels['Thickness Compensation'],detail.parent.name
    items={s.identifier:s for s in detail.interface_items}
    for key in ('thickness_start_scale','thickness_end_scale'):
        scale=items[ids[key]]
        prop=getattr(mod.properties.inputs,ids[key]).bl_rna.properties['value']
        assert (scale.min_value,scale.default_value,scale.max_value)==(50.,100.,150.)
        assert (prop.soft_min,prop.soft_max)==(50.,150.) and prop.hard_min<50. and prop.hard_max>150.
    for key,show in (('Thickness Compensation',True),('Manual Transit',False)):
        assert getattr(mod.properties.panels,'open_'+str(panels[key].identifier))==show
    saved=pair()
    # Compare to a square transition with the same number of requested planes.
    square=pair(transit_mode='Manual',thickness_start_angles=zero,thickness_end_angles=zero)
    assert saved[2]==square[2]==4160,(saved[2],square[2])
    setv(transit_mode='Automatic')
    print("Saved demo: vertices, triangles / straight cuts",len(saved[0]),saved[2],square[2],flush=True)
if 'transit_mode' in ids:
    assert value('transit_mode')=='Automatic'
    setv(transit_mode='Manual')
setv(origin_anchor='Corner',axis='Z',invert=False,angle=math.pi/2,length=(1.5,0.),size_mode='Radius',
     radius=.02,segments=1,thickness_compensation=0.,thickness_start=100.,thickness_end=100.,
     thickness_start_cuts=(1.235,1.486),thickness_end_cuts=(1.235,1.486),
     thickness_start_angles=zero,thickness_end_angles=zero,thickness_start_scale=100.,thickness_end_scale=100.,
     bounds_mode='Custom',bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),freeze=zero,
     length_mode='Custom Length',**length_options(0.,3.2),alignment='Bend Middle',cleanup_cuts=True)
ref=pair()
assert len(ref[0])==1936
fixed=original(ref)
for scale,angle in ((80.,0.),(150.,0.),(97.,-math.atan(.909375))):
    out=pair(thickness_start_scale=scale,thickness_start_angles=(angle,0.))
    assert not np.array_equal(ref[0],out[0])
    close(fixed,original(out))
    assert out[2]==ref[2]
print("PASS: far frame details and all fasteners unchanged without Freeze",flush=True)
assert 'transit_mode' in ids
setv(freeze=(.58,.58),thickness_start_scale=100.,thickness_end_scale=100.,
     thickness_start_cuts=(1.1,.58),thickness_end_cuts=(1.1,.58),
     thickness_start_angles=(math.pi/8,0.),thickness_end_angles=(-math.pi/8,0.))
manual=pair()
assert np.array_equal(pair(**length_options(3.,4.))[0],manual[0])
setv(**length_options(0.,3.2))
# Exact relative position of the 1100 mm manual cut on this 90 degree guide.
fraction=100.*(.52/(1.5-.02/math.sqrt(2.)-.58))
automatic=pair(transit_mode='Automatic',transit_symmetric=True,transit_position=fraction,
               thickness_start_cuts=(0.,0.),thickness_end_cuts=(0.,0.),
               thickness_start_angles=zero,thickness_end_angles=zero,thickness_start_scale=80.,thickness_end_scale=150.)
def layer(sample,side,depth):
    a,b,_=sample
    ii=np.flatnonzero((a[:,0]*side>0)&(a[:,0]*side<1.01)&(abs(a[:,1]-depth)<1e-5)&(abs(a[:,2]-2.905)<1e-5))
    ii=ii[np.argsort(-a[ii,0]*side)]
    return 1.5-a[ii,0]*side,b[ii]
def check_fit(sample,reference,position):
    # Independent oracle: compare two real edge lengths on *each* wall
    # after deformation, never the private section controls of the graph.
    for side in (-1,1):
        cuts=[]
        for depth in (.183,-.183):
            flat,world=layer(sample,side,depth)
            other,goal=layer(reference,side,depth)
            assert len(flat)==len(other)==3,(flat,other)
            close(world,goal)
            close(flat[[0,2]],other[[0,2]])
            step=50.*np.linalg.norm(np.diff(world,axis=0),axis=1)/np.diff(flat)
            print("Cell mm",side,depth,step.round(4),flush=True)
            assert min(step)>0 and abs(step[0]-step[1])<.002,step
            cuts.append(flat[1])
        angle=math.degrees(math.atan((cuts[1]-cuts[0])/.366))
        scale=100.*(np.mean(cuts)-flat[0])/((flat[2]-flat[0])*position/100.)
        print("Effective fit",side,round(scale,5),round(-side*angle,5),flush=True)
        assert 0.<angle<22.5 and 0.<scale<100.
check_fit(automatic,manual,fraction)
if "--build" not in sys.argv:
    for side in (-1,1):
        for depth in (.183,-.183):
            close(layer(saved,side,depth)[0],layer(automatic,side,depth)[0])
            close(layer(saved,side,depth)[1],layer(automatic,side,depth)[1])
longer=pair(**length_options(4.,4.))
assert not np.array_equal(longer[0],automatic[0])
for side in (-1,1):
    for depth in (.183,-.183):
        flat,world=layer(longer,side,depth)
        if "cut_length" in ids:
            # The guide endpoint now cuts the frozen interval at its real
            # station. Its protected sub-edge keeps the original UV scale.
            assert len(flat)==4
            close(flat[:2],np.array([2.-(1.5-.02+.02/math.sqrt(2)),.58]))
            close(np.linalg.norm(world[1]-world[0]),flat[1]-flat[0])
            flat,world=flat[1:],world[1:]
        step=50.*np.linalg.norm(np.diff(world,axis=0),axis=1)/np.diff(flat)
        original_limits=layer(automatic,side,depth)[0][[0,2]]
        if "cut_length" in ids:
            original_limits[1]=1.5-(1.5-original_limits[1])*(3.-1.16)/(4.-1.16)
        close(flat[[0,2]],original_limits)
        assert abs(step[0]-step[1])<.002,step
independent=pair(**length_options(0.,3.2),transit_symmetric=False,transit_end_position=35.)
close(layer(independent,-1,.183)[0],layer(automatic,-1,.183)[0])
assert abs(layer(independent,1,.183)[0][1]-layer(automatic,1,.183)[0][1])>.1
for pos in (0.,100.):
    auto_end=pair(transit_symmetric=True,transit_position=pos)
    for side in (-1,1):
        for depth in (-.183,.183):
            close(layer(auto_end,side,depth)[0],np.array([.58,1.5-.02/math.sqrt(2)]))
# End Pivot must be independent when its scale is edited and both cuts are free.
free=pair(transit_mode="Manual",thickness_start_cuts=(1.1,.58),thickness_end_cuts=(1.1,.7),
          thickness_start_scale=100.,thickness_end_scale=80.,thickness_end_pivot=0.)
moved=pair(thickness_end_pivot=1.)
close(layer(free,1,.183)[0][1:3],np.array([.7,1.02]))
close(layer(moved,1,.183)[0][1:3],np.array([.78,1.1]))
close(layer(free,-1,.183)[0],layer(moved,-1,.183)[0])
neg=pair(transit_mode="Automatic",transit_position=fraction,angle=-math.pi/2.)
for side in (-1,1):
    for depth in (-.183,.183):
        close(layer(neg,side,depth)[0],layer(automatic,side,-depth)[0])
setv(angle=math.pi/2.,thickness_end_pivot=.5)
print("PASS: End Pivot, Auto balance, 0/100 contacts, negative bend, split positions, Custom Length",flush=True)

# Short shoulders from the 1.4 investigation. At the cut the real profile
# reaches +/-183 mm, while the remote hardware reaches +/-189 mm.
setv(radius=.05,segments=2,freeze=(1.,1.),bounds_mode="Auto",length_mode="Fit Guide",
     alignment="Guide Start",transit_mode="Manual",thickness_start_cuts=(1.2583,1.),
     thickness_end_cuts=(1.2583,1.),thickness_start_scale=100.,thickness_end_scale=100.,
     thickness_start_angles=zero,thickness_end_angles=zero)
neutral=pair()
short=pair(transit_mode="Automatic",transit_position=57.4)
check_fit(short,neutral,57.4)
assert np.array_equal(pair(**length_options(6.,6.))[0],short[0])
# Same guide, thinner profile and a depth offset. A remote increase
# in the size of hardware must not substitute for a wall measurement.
frame=obj.data
obj.data=frame.copy()
for v in obj.data.vertices:v.co.y*=.5
obj.data.update()
thin=pair(curve_depth=.025,thickness_end=65.)
for side in (-1,1):
    for depth in (.0915,-.0915):
        flat,world=layer(thin,side,depth)
        assert len(flat)==3
        step=50.*np.linalg.norm(np.diff(world,axis=0),axis=1)/np.diff(flat)
        assert abs(step[0]-step[1])<.002,step
        assert abs(layer(short,side,depth*2.)[0][1]-flat[1])>.001
assert abs(layer(thin,1,.0915)[0][1]-layer(thin,-1,.0915)[0][1])>.001
obj.data=frame
setv(curve_depth=0.,thickness_end=100.)
print("PASS: Fit Guide, changed profile, Curve Depth and independent compensation",flush=True)
setv(radius=.02,segments=1,freeze=(.58,.58),bounds_mode="Custom",length_mode="Custom Length",
     alignment="Bend Middle",**length_options(0.,3.2),transit_position=fraction)
# A vertex at 1050 mm lies in the sweep of the End cut (1024 -> 1100).
# Its neighbours at 700 and 1260 mm and a disconnected tag must not move.
coords=[];faces=[]
def add_strip(stations,y):
    start=len(coords)
    for x in stations:coords.extend([(1.5-x,y,0.),(1.5-x,y,.25)])
    for j in range(start,len(coords)-2,2):faces.append((j,j+1,j+3,j+2))
add_strip([0.,.7,1.05,1.26,1.34,3.],.183)
add_strip([1.04,1.06],.18)
mesh=bpy.data.meshes.new("Swept vertex")
mesh.from_pydata(coords,[],faces)
mesh.update()
layer_uv=mesh.uv_layers.new(name='UVMap')
for l in mesh.loops:
    x,y,z=coords[l.vertex_index]
    layer_uv.data[l.index].uv=(x,z)
obj.data=mesh
for cleanup in (True,False):
    setv(transit_mode='Manual',thickness_start_cuts=zero,thickness_start_scale=100.,
         thickness_end_cuts=(1.1,.58),thickness_end_angles=zero,thickness_end_scale=100.,cleanup_cuts=cleanup)
    old=original(pair())
    result=pair(thickness_end_angles=(-math.pi/8,0.))
    adjusted=original(result)
    others=np.delete(np.arange(len(coords)),[4,5])
    close(old[others],adjusted[others])
    assert min(np.linalg.norm(adjusted[4:6]-old[4:6],axis=1))>.01
    a,b,_=result
    ii=np.flatnonzero((abs(a[:,1]-.183)<1e-5)&(abs(a[:,2])<1e-5)&(a[:,0]>.1))
    ii=ii[np.argsort(-a[ii,0])]
    assert np.min(-np.diff(b[ii,1]))>1e-4,(a[ii],b[ii])
    print('PASS: crossed vertex moves locally, ordered neighbours, untouched separate island',cleanup,flush=True)

# A skinny triangle on a planar strip can reverse even with strictly
# increasing X along every row. Match the winding of the neutral bend.
coords=[(1.5-s,0.,z) for s,z in ((.9,0.),(.953,.1),(.993,.2),(1.3,.1),(.7,.1))]
faces=[(0,1,2),(2,1,3),(1,0,3),(0,2,4)]
mesh=bpy.data.meshes.new("Oblique triangle")
mesh.from_pydata(coords,[],faces)
mesh.update()
uv=mesh.uv_layers.new(name="UVMap")
for l in mesh.loops:
    x,y,z=coords[l.vertex_index]
    uv.data[l.index].uv=(x,z)
obj.data=mesh
def winding(pts):
    p,q,r=pts[:3,1:]
    l=q-p;h=r-p
    return l[0]*h[1]-l[1]*h[0]
setv(thickness_end_angles=zero,thickness_end_scale=100.,cleanup_cuts=True,
     thickness_compensation=100.,transit_mode="Manual")
base=original(pair())
out=pair(thickness_end_scale=80.)
updated=original(out)
close(base[4],updated[4])
ratio=winding(updated)/winding(base)
assert ratio>0.01,(base,updated,ratio)
print("PASS: oblique input triangle maintains winding",ratio,flush=True)

# No vertices inside either working span. Each half has its own depth
# envelope. A single planar skin still needs a scale but has no tilt.
setv(transit_mode="Automatic",thickness_compensation=0.,thickness_start=100.,thickness_end=100.,
     transit_symmetric=True,transit_position=fraction)
for profiles in (((-.145,.12),(-.055,.08)),((.125,),(-.1,))):
    coords=[];faces=[]
    for side,depths in zip((-1,1),profiles):
        for depth in depths:add_strip([3.,1.5] if side<0 else [0.,1.5],depth)
    mesh=bpy.data.meshes.new("Local profiles")
    mesh.from_pydata(coords,[],faces)
    mesh.update()
    uv=mesh.uv_layers.new(name="UVMap")
    for l in mesh.loops:
        x,y,z=coords[l.vertex_index]
        uv.data[l.index].uv=(x,z)
    obj.data=mesh
    a,b,_=pair()
    for side,depths in zip((-1,1),profiles):
        for depth in depths:
            ii=np.flatnonzero((a[:,0]*side>.001)&(a[:,0]*side<1.)&
                              (abs(a[:,1]-depth)<1e-5)&(abs(a[:,2])<1e-5))
            ii=ii[np.argsort(-a[ii,0]*side)]
            assert len(ii)==3,(profiles,a[ii])
            step=50.*np.linalg.norm(np.diff(b[ii],axis=0),axis=1)/np.abs(np.diff(a[ii,0]))
            assert abs(step[0]-step[1])<.002,(profiles,step)
    print("PASS: local layers on sparse arms",profiles,flush=True)

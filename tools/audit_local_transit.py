"""Run with Blender 5.3.x in background on the 1.4 window. Pass -- output.json.

Record measurements even when an interval reverses. This is an audit of
specific fixtures, not a promise that arbitrary meshes preserve winding.
"""
import bpy,json,math,sys,hashlib
from pathlib import Path
import numpy as np
assert bpy.app.background and bpy.app.version[:2]==(5,3)
out=Path(sys.argv[sys.argv.index('--')+1])
assert out.suffix=='.json'

obj=bpy.context.object
mod=obj.modifiers[0]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
assert obj.name=="Window | Z-Bend" and len(ids)==61
def setv(**kwargs):
    for k,v in kwargs.items():getattr(mod.properties.inputs,ids[k]).value=v
def curr():
    obj.update_tag()
    d=bpy.context.evaluated_depsgraph_get()
    d.update()
    m=obj.evaluated_get(d).data
    def arr(seq,prop,size,dtype='f'):
        a=np.empty((len(seq),size),dtype)
        seq.foreach_get(prop,a.reshape(-1))
        return a
    coords=arr(m.vertices,'co',3)
    loops=arr(m.loops,"vertex_index",1,'i')
    uv=arr(m.uv_layers.active.data,'uv',2)
    tri=arr(m.loop_triangles,'vertices',3,'i')
    mat=arr(m.polygons,'material_index',1,'i')
    assert np.all(np.isfinite(coords)) and np.all(np.isfinite(uv)) and len(mat)>1
    h=hashlib.sha256()
    for data in (coords,loops,tri,uv,mat):h.update(data.tobytes())
    return coords.astype('d'),tri,loops,uv,h.hexdigest(),[w.message for w in mod.node_warnings]
def evaluate(**kwargs):
    setv(**kwargs,preview='Sliced Mesh')
    a,_,l,u,ha,wa=curr()
    setv(preview='Result')
    b,t,j,v,hb,wb=curr()
    assert len(a)==len(b) and np.array_equal(l,j) and np.array_equal(u,v)
    return a,b,t,dict(flat=ha,result=hb,vertices=len(b),triangles=len(t),warnings=sorted(set(wa+wb)))
base_settings=dict(transit_mode="Manual",angle=math.pi/2.,axis="Z",origin_anchor="Corner",invert=False,
    size_mode="Radius",length=(1.5,0.),segments=2,radius=(.05,0.),profile=.5,optimize=True,
    thickness_compensation=0.,thickness_start=100.,thickness_end=100.,thickness_start_cuts=(0.,0.),
    thickness_end_cuts=(0.,0.),thickness_start_angles=(0.,0.),thickness_end_angles=(0.,0.),
    thickness_start_scale=100.,thickness_end_scale=100.,thickness_start_pivot=.5,thickness_end_pivot=.5,
    bounds_mode='Auto',length_mode='Fit Guide',alignment='Guide Start',custom_length=4.,manual=False,
    freeze=(1.,1.),snap_freeze=False,cleanup_cuts=True,triangulate=False)
def regular():
    setv(**base_settings)
    setv(radius=(.02,0.),segments=1,freeze=(.58,.58),alignment="Bend Middle",length_mode="Custom Length",custom_length=3.2,
        bounds_mode="Custom",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),thickness_start_cuts=(1.1,.58),thickness_end_cuts=(1.1,.58))
def measure(label,**kw):
    a,b,t,d=evaluate(**kw)
    # The guide on the Start side advances in +X. Freeze and the free
    # station of interest lie on that straight, so the sign matters.
    m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    edges={tuple(sorted(e.vertices)) for e in m.edges}
    d["samples"]=[]
    for y in (.183,-.183):
        ii=np.flatnonzero((a[:,0]<-.001)&(a[:,0]>-.98)&(abs(a[:,1]-y)<1e-5)&(abs(a[:,2]-2.905)<1e-5))
        ii=ii[np.argsort(a[ii,0])]
        assert len(ii)>=2
        for x0,x1 in zip(ii[:-1],ii[1:]):
            assert tuple(sorted((x0,x1))) in edges,(label,x0,x1)
        dx=np.diff(a[ii,0])
        dy=np.diff(b[ii,0])
        d["samples"].append(dict(depth=y,source_mm=(dx*1000.).tolist(),along_mm=(dy*1000.).tolist(),
                                 signed_ratio=(dy/dx).tolist()))
    # An actual wall of the frame stays in XZ before and after bending
    # on this straight. Compare the same final triangles on the sliced mesh.
    src=a[t];dst=b[t]
    region=(np.max(abs(src[:,:,1]-.183),axis=1)<1.e-5)&(np.max(src[:,:,0],axis=1)<-.001)
    region&=(np.min(src[:,:,0],axis=1)>-.98)&(np.ptp(dst[:,:,1],axis=1)<1.e-5)
    def area(p):
        u=p[:,1]-p[:,0];v=p[:,2]-p[:,0]
        return u[:,0]*v[:,2]-v[:,0]*u[:,2]
    original=area(src);final=area(dst)
    good=region&(abs(original)>1e-10)
    assert np.count_nonzero(good)
    d["wall_flipped"]=int(np.count_nonzero(good&(original*final<0)))
    d["wall_total"]=int(np.count_nonzero(good))
    # Report skew independently of length. Compare the two principal
    # stretches of the same top triangles before and after bending.
    top=(np.max(abs(src[:,:,2]-3.),axis=1)<1.e-5)&(np.max(src[:,:,0],axis=1)<-.001)
    top&=np.min(src[:,:,0],axis=1)>-.98
    def sides(points):
        return points[top,1:,:2]-points[top,0:1,:2]
    before=sides(src);after=sides(dst)
    ok=abs(np.linalg.det(before))>1.e-9
    assert np.any(ok)
    singular=np.linalg.svd(np.linalg.solve(before[ok],after[ok]),compute_uv=False)
    d["worst_top_anisotropy"]=float(np.max(singular[:,0]/singular[:,1])) if np.min(singular[:,1])>0. else None
    print(label,d['flat'][:6],d['result'][:6],d['triangles'],'wall',d['wall_flipped'],d['wall_total'],
          *[(np.round(p['source_mm'],3).tolist(),np.round(p['along_mm'],3).tolist()) for p in d['samples']],d['warnings'],flush=True)
    report[label]=d
report={}
measure("manual_zero",**base_settings)
measure("fit_custom6",custom_length=6.)
setv(**base_settings)
measure("zero_scale",thickness_start_scale=150.,thickness_end_scale=50.)
setv(**base_settings)
measure("zero_side",thickness_start=0.,thickness_end=0.)
setv(**base_settings)
measure("inside_freeze",thickness_start_cuts=(.5,.95),thickness_end_cuts=(.5,.95))
for p in (0.,5.,12.,20.,25.,28.,30.,32.,33.,34.,35.,40.,50.,57.4,60.,70.,80.,85.,90.,95.,99.,100.):
    measure("auto"+str(p),transit_mode="Automatic",transit_symmetric=True,transit_position=p)
setv(**base_settings)
for p in (25.,57.4,100.):
    span=(1.,1.+.45*p/100.)
    measure('manual'+str(p),thickness_start_cuts=span,thickness_end_cuts=span)
for s,p in ((100.,22.5),(90.,19.5)):
    measure("fit_"+str(s),thickness_start_cuts=(1.2583,1.),thickness_end_cuts=(1.2583,1.),
            thickness_start_scale=s,thickness_end_scale=s,thickness_start_angles=(math.radians(p),0.),
            thickness_end_angles=(-math.radians(p),0.))
regular()
for s in (100.,125.,133.2,133.21,133.22,140.,150.):
    measure("scale"+str(s),thickness_start_cuts=(1.26,.58),thickness_start_scale=s)
regular()
for s in (25.,50.,100.,150.,200.):
    measure("typed"+str(s),thickness_start_cuts=(.85,1.05),thickness_start_scale=s)
regular()
for p in (0.,12.,15.,22.5,45.,65.):
    measure("angle"+str(p),thickness_start_angles=(math.radians(p),0.),thickness_end_angles=(-math.radians(p),0.))
out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")

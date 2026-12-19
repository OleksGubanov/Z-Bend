"""Blender 5.3. Load the public group and test evaluated meshes, including UVs."""
from pathlib import Path
import sys, json, math
import bpy
assert bpy.app.version[:2]==(5,3)
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend
from blender_53_architecture import evaluated

bpy.ops.wm.read_factory_settings(use_empty=True)

def strip(name,coords):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(coords,[],[(0,1,2,3)])
    mesh.update()
    for layer_name in ("UVMap","Lightmap"):
        uv=mesh.uv_layers.new(name=layer_name)
        for l in mesh.loops:
            x,y,z=mesh.vertices[l.vertex_index].co
            uv.data[l.index].uv=((x+1.5)/3.,y+z)
    return mesh

flat=strip("Length",[(-1.5,0,0),(1.5,0,0),(1.5,0,1),(-1.5,0,1)])
wide=strip("Depth",[(-1.5,-.25,0),(1.5,-.25,0),(1.5,.25,0),(-1.5,.25,0)])
obj=bpy.data.objects.new("Three metres",flat)
bpy.context.collection.objects.link(obj)
mod,report=z_bend.generate(obj)
assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])

def set_inputs(**kw):
    for k,v in kw.items():getattr(mod.properties.inputs,ids[k]).value=v

def run(mode="Result",warn=False):
    set_inputs(preview=mode)
    out=evaluated(obj)
    warnings=[w.message for w in mod.node_warnings]
    assert warn or not warnings,warnings
    assert out["vertices"] and all(math.isfinite(x) for p in out["vertices"] for x in p)
    return out

def close(a,b,eps=2e-5):
    assert abs(a-b)<eps,(a,b)

def length():
    out=run()
    # Source U gives the exact order of the horizontal bottom boundary.
    pts={}
    for index,uv in zip((j for f in out["faces"] for j in f),out["uv"]["UVMap"],strict=True):
        p=out["vertices"][index]
        if p[2]==0:pts[uv[0]]=p
    points=[pts[u] for u in sorted(pts)]
    distances=[math.dist(a,b) for a,b in zip(points,points[1:])]
    return sum(distances),distances

set_inputs(transit_mode="Manual",origin_anchor="Corner",axis="Z",angle=math.pi/2,size_mode="Radius",radius=.2,
           segments=3,length_mode="Original Length",alignment="Bend Middle",invert=True,
           bounds_mode="Custom",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),
           thickness_compensation=0.,thickness_start=100.,thickness_end=100.,
           thickness_start_cuts=(.7,1.2),thickness_end_cuts=(.7,1.2),freeze=(.5,.5))
base=run("Sliced Mesh")
l,d=length()
reference=run()
close(l,3.)
# A length change reprojects the same bend onto new source cuts. Both
# protected intervals and the chord lengths on the guide remain fixed.
for mode in ("Custom Length","Custom on Guide"):
    set_inputs(length_mode=mode,cut_length=0.)
    assert run("Sliced Mesh")==base and run()==reference
    for target in (4.,2.,4.5):
        set_inputs(cut_length=target)
        assert run("Sliced Mesh")!=base
        total,edges=length()
        close(total,target)
        close(edges[0],.5)
        close(edges[-1],.5)
        chord=2.*.2*math.sin(math.pi/12.)
        assert sum(abs(edge-chord)<2e-5 for edge in edges)==3,edges
set_inputs(freeze=(0.,0.),length_mode="Original Length")
orig=run()
set_inputs(length_mode="Custom Length",cut_length=3.)
assert orig==run()
# Snap Freeze with the origin at the source endpoint. The actual contacts
# at the arc and the guide end differ from both requested freeze distances.
for v in flat.vertices:v.co.x+=1.5
flat.update()
set_inputs(length_mode="Original Length",alignment="Guide Start",
           bounds_min=(0.,-.5,0.),bounds_max=(3.,.5,3.),snap_freeze=True,freeze=(1.24,.01))
snapped=run("Sliced Mesh")
before=length()[1]
close(before[0],1.3)
close(before[-1],3.-2.6-3*.4*math.sin(math.pi/12))
set_inputs(length_mode="Custom Length",cut_length=3.)
assert run("Sliced Mesh")==snapped
total,after=length()
close(total,3.)
close(before[0],after[0])
close(before[-1],after[-1])
set_inputs(alignment="Bend Middle",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),snap_freeze=False)
print("PASS: fixed guide chords, freeze exclusion, snapped length and Cut Length",flush=True)

# Independent source mapping on a sheet spanning the depth of the profile.
obj.data=wide
set_inputs(length_mode="Original Length",freeze=(.5,.5),segments=3)
def slices(warn=False):
    out=run("Sliced Mesh",warn)
    assert set(out["uv"])=={"UVMap","Lightmap"}
    for layer in out["uv"].values():
        for j,uv in zip((j for face in out["faces"] for j in face),layer,strict=True):
            x,y,z=out["vertices"][j]
            close(uv[0],(x+1.5)/3.)
            close(uv[1],y+z)
    return out

def edge_rows(out,y):
    return sorted(x for x,depth,z in out["vertices"] if abs(depth-y)<2e-5)

def contains(values,targets):
    for x in targets:
        assert min(abs(x-u) for u in values)<2e-5,(values,targets)

def same_shape(a,b):
    assert len(a["vertices"])==len(b["vertices"]) and len(a["faces"])==len(b["faces"])
    for xyz in a["vertices"]:
        assert min(math.dist(xyz,r) for r in b["vertices"])<2e-5,(xyz,b["vertices"])

for cleanup in (True,False):
    set_inputs(cleanup_cuts=cleanup,thickness_start_cuts=(.7,1.2),thickness_end_cuts=(.7,1.2),
          thickness_start_scale=100.,thickness_end_scale=100.,thickness_start_pivot=.5,thickness_end_pivot=.5,
          thickness_start_angles=(0.,0.),thickness_end_angles=(0.,0.))
    orig=slices()
    rows=edge_rows(orig,.25)
    contains(rows,[-1.,-.8,-.3,.3,.8,1.])
    bent=run()
    # Opposing steep rotations would intersect each other and the protected cuts.
    set_inputs(thickness_start_angles=(-1.35,1.35),thickness_end_angles=(1.35,-1.35))
    saturated=slices(True)
    assert any("angle limited" in w.message for w in mod.node_warnings)
    for y in (-.25,.25):
        edge=edge_rows(saturated,y)
        assert len(edge)==len(rows) and min(b-a for a,b in zip(edge,edge[1:]))>5e-5,edge
        contains(edge,[-1.,1.])
    same_shape(bent,run("Result",True))
    set_inputs(thickness_start_angles=(0.,0.),thickness_end_angles=(0.,0.))
    for t in (0.,.3,.5,1.):
        set_inputs(thickness_start_pivot=t,thickness_end_pivot=t,thickness_start_scale=80.,thickness_end_scale=80.)
        test=slices()
        for y in (-.25,.25):
            contains(edge_rows(test,y),[-1.,-.8+.1*t,-.4+.1*t,.4-.1*t,.8-.1*t,1.])
        same_shape(bent,run())
        set_inputs(thickness_start_cuts=(1.2,.7),thickness_end_cuts=(1.2,.7))
        assert test==slices()
        set_inputs(thickness_start_cuts=(.7,1.2),thickness_end_cuts=(.7,1.2))
    set_inputs(thickness_start_pivot=.5,thickness_end_pivot=.5,thickness_start_scale=150.,thickness_end_scale=80.)
    contains(edge_rows(slices(),.25),[-.925,-.175,.35,.75])
    same_shape(bent,run())
    set_inputs(thickness_start_scale=80.,thickness_start_angles=(math.atan(.2),math.atan(-.1)),
               thickness_end_angles=(math.atan(-.3),math.atan(.15)))
    test=slices()
    for y in (-.25,.25):
        contains(edge_rows(test,y),[-1.,-.75-.2*y,-.35+.1*y,.35-.15*y,.75+.3*y,1.])
    same_shape(bent,run())
    set_inputs(length_mode="Custom Length",cut_length=3.)
    assert slices()==test
    set_inputs(length_mode="Original Length")
    print("PASS: scale, pivot, independent angles, UV, geometry",cleanup,flush=True)
    # Just one pinned side per arm. At the freeze, Y scales towards X.
    # At the arc, X scales towards Y. Ignore the pinned angles only.
    set_inputs(thickness_start_cuts=(0.,1.1),thickness_end_cuts=(.7,2.),
               thickness_start_scale=80.,thickness_end_scale=80.,
               thickness_start_angles=(.4,0.),thickness_end_angles=(0.,-.4))
    anchored=slices(True)
    for y in (-.25,.25):
        edge=edge_rows(anchored,y)
        arc=min(x for x in rows if x>.1)
        contains(edge,[-1.,-.52,arc,arc+.8*(.8-arc),1.])
    # Both edges hit existing planes. No independent row survives.
    set_inputs(thickness_start_angles=(0.,0.),thickness_end_angles=(0.,0.),thickness_start_scale=100.,thickness_end_scale=100.,
               thickness_start_cuts=(0.,0.),thickness_end_cuts=(0.,0.))
    no_transit=slices()
    set_inputs(thickness_start_cuts=(.2,2.),thickness_end_cuts=(2.,.2))
    assert slices()==no_transit
    set_inputs(thickness_start_angles=(.4,-.4),thickness_end_angles=(.5,-.5),
               thickness_start_scale=150.,thickness_end_scale=80.)
    assert slices(True)==no_transit
    print("PASS: Freeze / arc contacts reuse the same planes",cleanup,flush=True)

set_inputs(cleanup_cuts=True,freeze=(0.,0.),curve_depth=.07,
           thickness_start_cuts=(.65,1.1),thickness_end_cuts=(.65,1.1),
           thickness_start_scale=95.,thickness_end_scale=105.,
           thickness_start_angles=(.12,-.13),thickness_end_angles=(-.08,.19),
           length_mode="Custom Length",cut_length=3.2)
assert len(slices()["vertices"])>4
set_inputs(curve_depth=0.,angle=-math.pi/2)
negative=slices()
assert len(negative["vertices"])>4 and len(run()["faces"])==len(negative["faces"])
set_inputs(angle=math.pi/2,triangulate=True)
for method in ("Beauty","Symmetric","Symmetric Alternate"):
    set_inputs(tri_method=method)
    result=run()
    assert all(len(f)==3 for f in result["faces"]),method
set_inputs(triangulate=False,support_start=True,support_end=True,support_gap=(.35,0.))
for method in ("Follow Profile","Planar"):
    set_inputs(support_placement=method)
    assert len(run()["faces"])>len(negative["faces"])
print("PASS: offset guide, negative bend, triangulation and supports",flush=True)

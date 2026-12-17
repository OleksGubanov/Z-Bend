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

set_inputs(origin_anchor="Corner",axis="Z",angle=math.pi/2,size_mode="Radius",radius=(.2,0.),
           segments=3,length_mode="Original Length",alignment="Bend Middle",invert=True,
           bounds_mode="Custom",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),
           thickness_compensation=0.,thickness_start=100.,thickness_end=100.,
           thickness_start_cuts=(.7,1.2),thickness_end_cuts=(.7,1.2),freeze=(.5,.5))
base=run("Sliced Mesh")
l,d=length()
close(l,3.)
set_inputs(length_mode="Custom Length",custom_length=4.)
assert run("Sliced Mesh")==base,"Custom Length moved source cuts or UVs"
l2,d2=length()
close(l2,4.)
for j,(a,b) in enumerate(zip(d,d2,strict=True)):
    mid=sum(d[:j])+a/2
    close(b,a if mid<.5 or mid>2.5 else a*1.5)
set_inputs(custom_length=2.)
close(length()[0],2.)
set_inputs(freeze=(0.,0.),length_mode="Original Length")
orig=run()
set_inputs(length_mode="Custom Length",custom_length=4.5)
scaled=run()
for p,q in zip(orig["vertices"],scaled["vertices"],strict=True):
    assert math.dist((1.5*p[0],1.5*p[1],p[2]),q)<2e-5,(p,q)
print("PASS: fixed source cuts, freeze exclusion and custom path length",flush=True)

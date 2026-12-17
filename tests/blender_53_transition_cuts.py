"""Measure cut locations on evaluated Geometry Nodes output, in Blender 5.3."""
import bpy
import json
import sys
from pathlib import Path
from math import sqrt
assert bpy.app.version[:2] == (5, 3)
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"tests")]
import z_bend
from blender_53_architecture import evaluated

bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new("3 m strip")
mesh.from_pydata([(-1.5,.1,0.), (1.5,.1,0.), (1.5,.1,1.), (-1.5,.1,1.)], [], [(0,1,2,3)])
mesh.update()
for name in ("UVMap", "Lightmap"):
    layer = mesh.uv_layers.new(name=name)
    for loop in mesh.loops:
        x,y,z = mesh.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = ((x+1.5)/3.,z)
mesh.materials.append(bpy.data.materials.new("Surface"))
obj = bpy.data.objects.new("Cut position test",mesh)
bpy.context.collection.objects.link(obj)
mod,report = z_bend.generate(obj)
assert not report["errors"],report["errors"]
ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
panel = [s for s in mod.node_group.interface.items_tree if s.item_type=="SOCKET" and s.parent
         and s.parent.name=="Thickness Compensation"]
assert [s.name for s in panel]==["Main","Start","End","Start Cuts","End Cuts","Snap Zones"], [s.name for s in panel]
assert [s.identifier for s in panel]==["Socket_9","Socket_59","Socket_60","Socket_61","Socket_63","Socket_62"]
assert all(s.dimensions==2 and s.subtype=="TRANSLATION" for s in panel[3:5])
def set_inputs(**values):
    for key,value in values.items():
        getattr(mod.properties.inputs,ids[key]).value=value
set_inputs(size_mode="Radius",radius=(.02,0.),segments=1,thickness_start=100.,thickness_end=100.,
           thickness_compensation=0.,length_mode="Original Length",alignment="Bend Middle",
           origin_anchor="Corner",bounds_mode="Custom",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),invert=True)

def check(start,end,extra,*,snap=False):
    set_inputs(thickness_start_cuts=start,thickness_end_cuts=end,preview="Sliced Mesh",thickness_snap=snap)
    out=evaluated(obj)
    xs=sorted(set(round(x,6) for x,y,z in out["vertices"]))
    h=.02/sqrt(2.)
    # The 3 m strip overhangs both ends of the guide by .02 - h.
    g=1.48+h
    target=sorted([-1.5,-g,-h,h,g,1.5,*extra])
    assert len(xs)==len(target) and all(abs(a-b)<2e-5 for a,b in zip(xs,target)),(start,end,xs,target,[w.message for w in mod.node_warnings])
    assert set(out["uv"])=={"UVMap","Lightmap"} and set(out["materials"])=={"Surface"}
    for uv in out["uv"].values():
        for index,(u,v) in zip((j for f in out["faces"] for j in f),uv,strict=True):
            x,y,z=out["vertices"][index]
            assert abs(u-(x+1.5)/3.)<2e-5 and abs(v-z)<2e-5
    set_inputs(preview="Result")
    result=evaluated(obj)
    assert max(y for x,y,z in result["vertices"])>1.25
    return result

for optimize in (False,True):
    set_inputs(optimize=optimize)
    a=(1.235,1.485)
    expected=check(a,a,[-.265,-.015,.015,.265])
    for s,e in ((a[::-1],a),(a,a[::-1]),(a[::-1],a[::-1])):
        assert check(s,e,[-.265,-.015,.015,.265])==expected
    check((.6,1.2),(.8,1.1),[-.9,-.3,.4,.7])
    check((.6,.25),(.8,1.1),[-1.25,-.9,.4,.7])
    check((.6,.25),(.8,.2),[-1.25,-.9,.7,1.3])
    check((0.,.75),(0.,0.),[-.75])
    check((0.,0.),(.75,0.),[.75])
    check((.5,.5),(.25,1.),[.5,1.25])
    assert any("coincident" in w.message for w in mod.node_warnings)
    check((0.,0.),(0.,0.),[])
    assert not list(mod.node_warnings)
    # Equal overflowing footprints each get 1.49 m, keeping the 20 mm Main reserve.
    check((.5,2.),(2.,.5),[-1.1275,-.01,.01,1.1275])
    assert any("limited" in w.message for w in mod.node_warnings)
    # One-segment guide has no distinct snap targets for this pair.
    assert check(a,a,[-.265,-.015,.015,.265],snap=True)==expected
    assert any("incompatible" in w.message for w in mod.node_warnings)
    # Distinct snapped cuts coincide exactly with already existing guide rows.
    snapped=check((.002,.9),(.9,.002),[],snap=True)
    assert not list(mod.node_warnings),[w.message for w in mod.node_warnings]
    assert snapped==check((.9,.002),(.002,.9),[],snap=True)
    for rule,pair in (("Previous",(.75,1.49)),("Next",(.002,.75))):
        set_inputs(snap_rule=rule)
        assert snapped==check(pair,pair[::-1],[],snap=True)
        assert not list(mod.node_warnings)
    set_inputs(snap_rule="Nearest")
    set_inputs(thickness_start=0.)
    check(a,(0.,0.),[])
    set_inputs(thickness_start=100.)
print("PASS: evaluated cut boundaries, reversals, zero, same-as-Main, UV and Optimize on/off.")

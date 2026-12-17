"""Open examples/Z-Bend-1.3-Transit.blend and verify the saved, script-free modifier.

Measure source metres over bent metres along the front and rear layers of
both arms. These ratios track longitudinal texel density on this UV grid.
This is a geometry check, independent of any renderer's texture filtering.
"""
import bpy,sys,json,math
from pathlib import Path
assert bpy.app.version[:2]==(5,3)
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from blender_53_architecture import evaluated
obj=bpy.context.object
mod=obj.modifiers[0]
ids=json.loads(mod.node_group['Z_Bend_public_socket_ids'])
assert getattr(mod.properties.inputs,ids["preview"]).value=="Result"
assert not bpy.data.libraries and bpy.data.images["UV • 50 mm"].packed_file
panel=next(p for p in mod.node_group.interface.items_tree
           if p.item_type=="PANEL" and p.name=="Thickness Compensation")
assert mod.show_viewport and mod.show_render
assert getattr(mod.properties.panels,"open_"+str(panel.identifier))
assert len(ids)==56
def set_inputs(**kw):
    for k,v in kw.items():getattr(mod.properties.inputs,ids[k]).value=v
def run(preview="Result"):
    set_inputs(preview=preview)
    out=evaluated(obj)
    warnings=[w.message for w in mod.node_warnings]
    assert not warnings,warnings
    assert all(math.isfinite(v) for p in out["vertices"] for v in p)
    return out
def measure(label):
    flat=run("Sliced Mesh")
    out=run()
    print(label,"counts",len(out["vertices"]),len(out["faces"]),sum(len(f)-2 for f in out["faces"]))
    def data(m):
        return sorted((j,uv) for j,uv in zip((j for f in m["faces"] for j in f),m["uv"]["UVMap"],strict=True))
    # Invert Bend may reverse a face's winding. Compare actual vertex/UV pairs.
    assert data(flat)==data(out)
    assert sum(len(face)-2 for face in out["faces"])==3840
    assert len(out["vertices"])>len(obj.data.vertices) and len(set(out["materials"]))==8
    for sign in (-1,1):
        for d in (.183,-.183):
            match=sorted([(sign*x,i) for i,(x,y,z) in enumerate(flat['vertices']) if abs(y-d)<1.e-5 and abs(z-(3.-.095))<1.e-5 and sign*x>0 and abs(x)<.8])
            print("sample",sign,d,[round(a,6) for a,j in match])
            assert len(match)==2
            (a,j),(b,k)=match
            span=math.dist(out['vertices'][j],out['vertices'][k])
            ratio=(b-a)/span
            print("widths & source density",round(b-a,6),round(span,6),round(ratio,6))
            expected=.909375 if label=="transit" else (2.96587 if d>0. else .556742)
            assert abs(ratio-expected)<.002,(sign,d,ratio,expected)
    return flat,out
flat,A=measure("transit")
set_inputs(thickness_start_angles=(0.,0.),thickness_end_angles=(0.,0.),thickness_start_scale=100.,thickness_end_scale=100.)
flat0,B=measure("neutral")
assert len(A["vertices"])==len(B["vertices"]) and len(A["faces"])==len(B["faces"])
print("PASS: packed example",bpy.app.version,bpy.app.build_hash)

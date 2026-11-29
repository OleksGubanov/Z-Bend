"""Headless evaluated-mesh witness, not certification of interactive edit-cage display."""
import bpy,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
# Triangulated 8x4 rectangle: Decimate changes the graph seen by Prepared.
V=[(x*.25,y*.25,0.) for y in range(5) for x in range(9)]
F=[]
for y in range(4):
    for x in range(8):
        i=y*9+x
        F += [(i,i+1,i+10),(i,i+10,i+9)]
m=bpy.data.meshes.new("Triangulated input");m.from_pydata(V,[],F);m.update()
obj=bpy.data.objects.new("EditMode input check",m)
bpy.context.scene.collection.objects.link(obj);obj.select_set(True);bpy.context.view_layer.objects.active=obj
dec=obj.modifiers.new("Decimate", "DECIMATE");dec.ratio=.5
stage=z.build_selective(bpy)
g,i,o=z.stage(bpy,"Actual D02 input witness",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
g.put(g.ins(o,"out"),g.call("Actual selected",stage,geo=i["geo"],mask=True,realize=False)["selected"])
stage.finish();g.finish()
mod=obj.modifiers.new("Prepared input witness","NODES");mod.node_group=g.tree;mod.show_in_editmode=True
out=[]
def evaluate(label):
    obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
    ev=obj.evaluated_get(dg);data=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try:result=dict(case=label,vertices=len(data.vertices),faces=len(data.polygons),
                    source_vertices=len(obj.data.vertices),source_faces=len(obj.data.polygons),
                    decimate_edit=dec.show_in_editmode,mode=obj.mode)
    finally:ev.to_mesh_clear()
    out.append(result);print("EDITMODE_WITNESS",json.dumps(result),flush=True)
evaluate("Object Mode upstream decimate ON")
bpy.ops.object.mode_set(mode="EDIT")
evaluate("Edit Mode upstream decimate default")
bpy.ops.object.mode_set(mode="OBJECT")
dec.show_viewport=False
evaluate("Object Mode upstream decimate OFF")
dec.show_viewport=True;dec.show_in_editmode=True
bpy.ops.object.mode_set(mode="EDIT")
evaluate("Edit Mode upstream decimate flag ON")
bpy.ops.object.mode_set(mode="OBJECT")
Path(sys.argv[-1]).write_text(json.dumps(out,indent=2))

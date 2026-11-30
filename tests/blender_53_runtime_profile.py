"""Root dependency diagnostic, not a candidate with warnings removed.
-- report.json. Test each public preview against the same object and
use temporary disconnected warning/anchor/bundle variants only to measure.
"""
from pathlib import Path
import json,sys,math,statistics,time
import bpy
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy);bpy.ops.wm.read_factory_settings(use_empty=True)
src=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
obj=bpy.data.objects.new("Profile only",src);bpy.context.scene.collection.objects.link(obj)
mod,report=z.generate(obj);assert not report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
tree=mod.node_group
def setv(k,v):getattr(mod.properties.inputs,ids[k]).value=v
setv("triangulate",True);setv("tri_method","Symmetric")
def timer(label,preview):
    setv("preview",preview);samples=[]
    for i in range(7):
        # Only the angle changes (a realistic interactive slider).
        setv("angle",math.radians(89 if i%2 else 90));obj.update_tag()
        t=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();m=obj.evaluated_get(dg).data
        elapsed=(time.perf_counter()-t)*1000.
        if i:samples.append(elapsed)
    row=dict(variant=label,preview=preview,median_ms=statistics.median(samples),samples_ms=samples,vertices=len(m.vertices),faces=len(m.polygons))
    print("ROOT_PROFILE",json.dumps(row),flush=True)
    rows.append(row);Path(sys.argv[-1]).write_text(json.dumps(rows,indent=2)+"\n")
rows=[]
modes=("Prepared Mesh","Bent Guide","Flat Guide","Sliced Mesh","Result")
for preview in (("Prepared Mesh",) if "--direct-only" in sys.argv else modes):timer("unchanged",preview)
# For profiling ONLY: remove warning consumers, see whether computation
# of unused outputs is the expensive dependency; never deliver this tree.
for n in list(tree.nodes):
    if n.bl_idname=="GeometryNodeWarning":tree.nodes.remove(n)
for preview in (("Prepared Mesh",) if "--direct-only" in sys.argv else modes):timer("without_warning_consumers",preview)
# Isolate stage geometry from all downstream consumers.
out=next(n for n in tree.nodes if n.bl_idname=="NodeGroupOutput" and n.is_active_output)
print("ROOT_NODE_NAMES",[(n.name,n.label) for n in tree.nodes if n.bl_idname=="GeometryNodeGroup"],flush=True)
for name,output in (("D03 Prepare","Prepared Source"),):
    n=tree.nodes.get(name)
    if n and n.outputs.get(output):
        tree.links.new(n.outputs[output],out.inputs["Geometry"])
        timer("direct stage only", "Prepared Mesh")

"""Native paired boundary transaction: compatible dissolve or keep both raw halves."""
import sys,json,bpy
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy);bpy.ops.wm.read_factory_settings(use_empty=True)
def finish(g):g.finish();return g
uv=finish(z.build_cleanup_uv_witness(bpy));one=finish(z.build_cleanup_one(bpy,uv))
clean=finish(z.build_cleanup_slice_vertices(bpy,one));birth=finish(z.build_cut_birth(bpy))
agreement=finish(z.build_cut_boundary_agreement(bpy));pair=finish(z.build_peel_pair(bpy,clean,agreement))
def mesh(name,v,f):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();return m
def ref_object(name,v,f):
    ob=bpy.data.objects.new(name,mesh(name,v,f));bpy.context.scene.collection.objects.link(ob);return ob
reference=ref_object("Authored quad",[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)])
plan=ref_object("One station",[(0,0,0)],[])
h,i,o=z.stage(bpy,"Pair transaction witness",(("geo","Geometry","GEO"),),(("mesh","Geometry","GEO"),))
def get(name,ob):
    n=h.node(name,"GeometryNodeObjectInfo");h.wire(n,Object=ob,As_Instance=False);return h.output(n,"Geometry")
src=get("Authored source",reference)
marked=h.call("Mark actual new edges/points",birth,mesh=i["geo"],prior=src,step=1,station=0.)["mesh_out"]
r=h.call("Actual pair cleanup",pair,geo=marked,reference=src,plan=get("Actual plan",plan),x=0.,step=1)
both=h.join("Retain independent raw or clean sides",r["left"],r["right"])
both=z.store_point(h,"Record agreement",both,"pair_valid","BOOLEAN",r["valid"])
both=z.store_point(h,"Record removed count",both,"pair_removed","INT",r["removed"])
h.put(h.ins(o,"mesh"),both);h.finish()
rows=[]
# One interior point on each independently generated seam, optional
# non-linear UV on one face, or asymmetric raw segmentation.
for name,lmid,rmid,bad,expected_removed,valid in [
    ("compatible_both",True,True,None,2,True),
    ("nonlinear_UV_rollback_both",True,True,"right",0,True),
    ("asymmetric_raw_but_compatible_clean",True,False,None,1,True),
    ("incompatible_raw_and_clean",True,False,"left",0,False),
    ("already_clean",False,False,None,0,True)]:
    left=[(-1,-1,0),(0,-1,0),(0,1,0),(-1,1,0)]
    right=[(0,-1,0),(1,-1,0),(1,1,0),(0,1,0)]
    if lmid:left.insert(2,(0,0,0))
    if rmid:right.append((0,0,0))
    src=mesh(name,left+right,[tuple(range(len(left))),tuple(range(len(left),len(left)+len(right)))])
    for uvname in ("UV0","UV1"):
        layer=src.uv_layers.new(name=uvname)
        for p in src.polygons:
            side=("left","right")[p.index]
            for k in p.loop_indices:
                v=src.vertices[src.loops[k].vertex_index].co
                layer.data[k].uv=(.2,.3) if uvname=="UV1" and bad==side and tuple(v)==(0.,0.,0.) else (v.x*.25+.5,v.y*.25+.5)
    ob=bpy.data.objects.new(name,src);bpy.context.scene.collection.objects.link(ob)
    mod=ob.modifiers.new("Actual transaction","NODES");mod.node_group=h.tree
    dg=bpy.context.evaluated_depsgraph_get()
    m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    attrs=m.attributes
    actual_valid=attrs["pair_valid"].data[0].value if len(m.vertices) else False
    removed=attrs["pair_removed"].data[0].value if len(m.vertices) else -1
    original_uv={(p.index,tuple(src.vertices[src.loops[k].vertex_index].co),u.name):tuple(u.data[k].uv) for p in src.polygons for k in p.loop_indices for u in src.uv_layers}
    uv_ok=True
    # Mesh join retains faces L then R in this fixture; check using face side.
    for p in m.polygons:
        side=0 if p.center.x<0 else 1
        for k in p.loop_indices:
            coord=tuple(m.vertices[m.loops[k].vertex_index].co)
            for u in m.uv_layers:
                a=original_uv[side,coord,u.name];b=tuple(u.data[k].uv)
                uv_ok &= max(abs(x-y) for x,y in zip(a,b))<=1e-6
    row=dict(case=name,valid=actual_valid,removed=removed,points=len(m.vertices),faces=len(m.polygons),uv_preserved=uv_ok)
    row["status"]="PASS" if actual_valid==valid and removed==expected_removed and len(m.vertices)==len(src.vertices)-removed and len(m.polygons)==2 and uv_ok else "FAIL"
    rows.append(row);print("PAIR_CONTRACT",json.dumps(row),flush=True)
    bpy.data.objects.remove(ob,do_unlink=True)
report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
Path(sys.argv[-1]).write_text(json.dumps(report,indent=2))
if any(r["status"]!="PASS" for r in rows):raise RuntimeError("Paired seam contract failed")

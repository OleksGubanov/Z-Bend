"""TEST23 native output-only regression against the frozen exact TEST22.
Usage: blender --background ... --python this.py -- TEST22.py report.json
"""
from collections import Counter
from hashlib import sha256
import importlib.util
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
old_path,out=map(Path,sys.argv[-2:])
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
assert sha256(old_path.read_bytes()).hexdigest()=="479351f68056ce342859d0fb43eb3102185c766a8158deb3ae8fda3e068d633f"
spec=importlib.util.spec_from_file_location("reference22",old_path)
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
bpy.ops.wm.read_factory_settings(use_empty=True)
# Selected panel, excluded panel, loose edge and isolated vertex.
V=[(-1.5,0,0),(1.5,0,0),(1.5,0,1),(-1.5,0,1),
   (100,2,0),(101,2,0),(101,2,1),(100,2,1),
   (102,2,0),(103,2,0),(104,2,1)]
F=[(0,1,2,3),(4,5,6,7)]
mesh=bpy.data.meshes.new("QA mesh");mesh.from_pydata(V,[(8,9)],F);mesh.update()
flag=mesh.attributes.new("Bend_1","BOOLEAN","FACE");flag.data.foreach_set("value",[True,False])
for domain in ("POINT","EDGE","FACE","CORNER"):
    a=mesh.attributes.new("QA "+domain,"FLOAT",domain);a.data.foreach_set("value",[(k+1)/32. for k in range(len(a.data))])
for name in ("UV A","UV B"):
    uv=mesh.uv_layers.new(name=name)
    for l in mesh.loops:uv.data[l.index].uv=(l.index/16.,l.vertex_index/32.)
for k in range(2):mesh.materials.append(bpy.data.materials.new("QA material "+str(k)))
for f in mesh.polygons:f.material_index=f.index;f.use_smooth=f.index==1
for e in mesh.edges:e.use_edge_sharp=e.index%2==0;e.use_seam=e.index%3==0
mesh.update()
objects=[]
for module in (old,z):
    obj=bpy.data.objects.new(module.TEST_BUILD,mesh);bpy.context.scene.collection.objects.link(obj)
    mod,report=module.generate(obj);assert not report["errors"],report["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    objects.append((obj,mod,ids))
a,b=objects
# TEST22 Offset Bend and dev.4 Main=100% occupy the same socket.
assert old.BY_KEY["bend_mode"].default=="Offset Bend" and z.BY_KEY["thickness_compensation"].default==100.
assert a[2]=={k:b[2]["thickness_compensation" if k=="bend_mode" else k] for k in a[2]}
sockets=[s for s in b[1].node_group.interface.items_tree if s.item_type=="SOCKET" and s.in_out=="INPUT"]
panels=['']+[name for name,_ in z.PANELS]
assert [s.identifier for s in sockets[1:]]==[b[2][p.key] for panel in panels for p in z.PARAMS if p.panel==panel],[(s.name,s.identifier) for s in sockets]
assert b[1].properties.inputs.__getattribute__(b[2]["only_selective"]).value is False
rows=[]
def rec(case,**data):
    rows.append(dict(case=case,status="PASS",**data))
    out.write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),
        source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),baseline_sha256=sha256(old_path.read_bytes()).hexdigest(),
        cases=rows),indent=2)+"\n")
    print("PREVIEW_SELECTIVE",case,"PASS",data,flush=True)
def settings(item,mode="Result",mask="mixed",**kw):
    obj,mod,ids=item
    data=dict(preview=mode,angle=math.pi/2,axis="Z",invert=False,mirror_x=False,mirror_y=False,
              segments=8,triangulate=False,origin_anchor="Corner",anchor_offset=(.125,.25,.375),
              margins=(0.,0.),snap_margins=False,manual=False,width=0.,show_bounds=False)
    if "only_selective" in ids:data["only_selective"]=False
    data.update(kw)
    for k,v in data.items():getattr(mod.properties.inputs,ids[k]).value=v
    p=getattr(mod.properties.inputs,ids["selective"])
    if mask=="mixed":p.type="ATTRIBUTE";p.attribute_name="Bend_1"
    else:p.type="VALUE";p.value=mask=="all"
def evaluate(item,markers=False):
    obj,mod,ids=item
    probe=None
    if markers:
        tree=bpy.data.node_groups.new("Read point cloud","GeometryNodeTree")
        for d in ("INPUT","OUTPUT"):tree.interface.new_socket(name="Geometry",in_out=d,socket_type="NodeSocketGeometry")
        i=tree.nodes.new("NodeGroupInput");o=tree.nodes.new("NodeGroupOutput")
        sep=tree.nodes.new("GeometryNodeSeparateComponents");c=tree.nodes.new("GeometryNodePointsToVertices")
        tree.links.new(i.outputs["Geometry"],sep.inputs["Geometry"])
        points=sep.outputs["Point Cloud"]
        if "thickness_zones" in ids:
            # The author-approved wire marker instances replace TEST22 points.
            centers=tree.nodes.new("GeometryNodeInstancesToPoints")
            tree.links.new(sep.outputs["Instances"],centers.inputs["Instances"])
            points=centers.outputs["Points"]
        tree.links.new(points,c.inputs["Points"]);tree.links.new(c.outputs["Mesh"],o.inputs["Geometry"])
        probe=obj.modifiers.new("Read point cloud","NODES");probe.node_group=tree
    try:
        obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
        e=obj.evaluated_get(dg);m=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            if markers:return Counter(tuple(v.co) for v in m.vertices)
            return signature(m),[w.message for w in mod.node_warnings]
        finally:e.to_mesh_clear()
    finally:
        if probe:obj.modifiers.remove(probe);bpy.data.node_groups.remove(tree)
def signature(m):
    result={k:{d:Counter() for d in ("points","edges","faces")} for k in ("active","bypass")}
    pos=[tuple(v.co) for v in m.vertices]
    def region(coords):
        assert all(p[0]>=90 for p in coords) or all(p[0]<90 for p in coords),("unexpected cross-boundary topology",coords)
        return "bypass" if coords[0][0]>=90 else "active"
    # Bypass payload compared exactly. Active geometry separately uses oracle
    # topology, coordinates; guide and cutter attrs can be default-filled by Join.
    def attrs(domain,k):
        return tuple((a.name,a.data[k].value) for a in sorted(m.attributes,key=lambda a:a.name)
                     if a.domain==domain and (a.name.startswith("QA ") or a.name=="Bend_1"))
    for v,p in zip(m.vertices,pos):
        r=region([p]);result[r]["points"][(p,attrs("POINT",v.index) if r=="bypass" else ())]+=1
    for e in m.edges:
        p=tuple(sorted(pos[k] for k in e.vertices));r=region(p)
        result[r]["edges"][(p,e.use_edge_sharp,e.use_seam,attrs("EDGE",e.index) if r=="bypass" else ())]+=1
    for f in m.polygons:
        p=[pos[k] for k in f.vertices];r=region(p)
        # Validate winding and user payload on bypass.
        loops=tuple((pos[m.loops[k].vertex_index],tuple((u.name,tuple(u.data[k].uv)) for u in m.uv_layers),attrs("CORNER",k)) if r=="bypass" else (pos[m.loops[k].vertex_index],) for k in f.loop_indices)
        loops=min(loops[j:]+loops[:j] for j in range(len(loops)))
        payload=(m.materials[f.material_index].name if m.materials and m.materials[f.material_index] else None,f.use_smooth,attrs("FACE",f.index)) if r=="bypass" else ()
        result[r]["faces"][(loops,payload)]+=1
    return result
raw=signature(mesh);empty={d:Counter() for d in ("points","edges","faces")}
for mode in z.BY_KEY["preview"].entries:
    for case,kw in (("default",{}),("oriented",dict(invert=True,mirror_x=True,anchor_offset=(.5,-.25,.625)))):
        settings(a,mode,**kw);ref,rw=evaluate(a);assert not rw,(mode,rw)
        settings(b,mode,**kw);both,bw=evaluate(b);assert not bw,(mode,bw)
        assert both["active"]==ref["active"],(mode,case,"active changed")
        assert both["bypass"]==raw["bypass"],(mode,case,"bypass changed")
        getattr(b[1].properties.inputs,b[2]["only_selective"]).value=True
        alone,aw=evaluate(b);assert not aw,(mode,aw)
        assert alone["active"]==ref["active"] and alone["bypass"]==empty,(mode,case,"only selective changed active or retained bypass")
        if mode in ("Bent Guide","Flat Guide"):
            assert evaluate(a,True)==evaluate(b,True) and evaluate(a,True)
            getattr(b[1].properties.inputs,b[2]["only_selective"]).value=False
            assert evaluate(a,True)==evaluate(b,True)
        rec(mode+"/"+case,active_points=sum(both["active"]["points"].values()),bypass_points=sum(both["bypass"]["points"].values()))
# All-false Result must pass raw exactly (or deliberately hide everything).
settings(b,mask="none");assert evaluate(b)==(raw,[])
settings(b,mask="none",only_selective=True);assert evaluate(b)==({"active":empty,"bypass":empty},[])
rec("all_false_result")
# Existing visible error recovery is not hidden by the view toggle.
for only in (False,True):
    settings(b,mode="Sliced Mesh",manual=True,width=-100.,only_selective=only);data,w=evaluate(b);assert data==raw and w
    rec("invalid_raw/"+str(only),warnings=w)
# Show Bounds is a separate setup overlay; the raw source remains visible.
settings(b,show_bounds=True,only_selective=True)
data,w=evaluate(b);assert data["bypass"]==raw["bypass"]
rec("show_bounds_raw")
# R42: maximum one-sided input must yield an entirely straight guide.
# Both-positive input still uses normalized endpoint distances.
for label,margin,angle in (("one_side",(100.,0.),math.pi/2),("both_equal",(100.,100.),math.pi/2),
                           ("both_asymmetric",(100.,60.),math.pi/2),("zero_angle",(0.,0.),0.)):
    settings(b,"Bent Guide",only_selective=True,margins=margin,angle=angle)
    obj,mod,_=b;obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update();ev=obj.evaluated_get(dg)
    m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    try:
        ps=[v.co.copy() for v in m.vertices]
        turns=[]
        for p,q,r in zip(ps,ps[1:],ps[2:]):
            u=q-p;v=r-q
            if u.length>1e-7 and v.length>1e-7:turns.append(math.degrees(u.angle(v)))
        assert turns and not mod.node_warnings
        if label in ("one_side","both_asymmetric","zero_angle"):assert max(turns)<.01,(label,turns)
        rec("margin/"+label,points=[tuple(p) for p in ps],max_turn_degrees=max(turns),turns_degrees=turns)
    finally:ev.to_mesh_clear()

# R42: public modifier checks for both sides, with and without Snap, then the
# screenshot settings on a controlled mesh (not the unavailable window asset).
for side in (0,1):
    for snap in (False,True):
        vals=dict(margins=(100.,0.) if side==0 else (0.,100.),snap_margins=snap,manual=True,only_selective=True)
        settings(b,"Bent Guide",**vals)
        g,w=evaluate(b);assert not w and g["active"]["points"],(side,snap,w)
        ps=[key[0] for key in g["active"]["points"]]
        u=max((tuple(q[j]-p[j] for j in range(3)) for p in ps for q in ps),key=lambda x:sum(n*n for n in x))
        origin=ps[0];norm=math.sqrt(sum(x*x for x in u))
        assert norm>0
        for point in ps:
            d=tuple(p-q for p,q in zip(point,origin))
            cross=(u[1]*d[2]-u[2]*d[1],u[2]*d[0]-u[0]*d[2],u[0]*d[1]-u[1]*d[0])
            assert math.sqrt(sum(x*x for x in cross))/norm<2e-5,(side,snap,ps)
        settings(b,"Result",**vals);data,w=evaluate(b);assert not w and data["active"]["faces"],(side,snap,w)
        rec("margin_full_result/"+str(side)+"/"+str(snap),guide_points=len(ps),faces=sum(data["active"]["faces"].values()))
for sm in (False,True):
    for sf in (False,True):
        vals=dict(margins=(1.16,0.),freeze=(1.02,0.),snap_margins=sm,snap_freeze=sf,manual=True,width=0.,bias=0.,triangulate=True,only_selective=False)
        settings(b,"Bent Guide",**vals);guide,w=evaluate(b);assert not w and guide["active"]["edges"] and guide["bypass"]==raw["bypass"],(sm,sf,w)
        settings(b,"Result",**vals);data,w=evaluate(b);assert not w and data["active"]["faces"] and data["bypass"]==raw["bypass"],(sm,sf,w)
        rec("window_inputs/"+str(sm)+"/"+str(sf),guide_points=sum(guide["active"]["points"].values()),faces=sum(data["active"]["faces"].values()))

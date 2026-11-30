"""Native regression: FACE Selective with shared edges, vertices and attached loose wire.

The untouched faces must keep their topology, point/edge/corner payload and
local coordinates even where the selected region separates at the boundary.
A detached copy of the shared boundary is necessary if the selected side moves.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys, json, math, importlib.util
import bpy

source, dest = map(Path, sys.argv[sys.argv.index("--")+1:])
spec = importlib.util.spec_from_file_location("candidate", source)
z = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = z
spec.loader.exec_module(z)
assert bpy.app.version == (5,3,0) and bpy.app.build_hash.decode() == "02f0899d78e3"
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new("Connected Selective boundary")
vertices = [(-1.5,0,0), (1.5,0,0), (1.5,0,1), (-1.5,0,1),
            (2.5,0,0), (2.5,0,1), (-2.0,0,0), (-2.0,0,1),
            (1.5,0,2), (4.,0,0)]
# Excluded quads share the left and right edges of the selected quad.
# An untouched loose wire also touches a shared vertex.
mesh.from_pydata(vertices, [(2,8)], [(0,1,2,3),(1,4,5,2),(6,0,3,7)])
mesh.update()
for name,typ,domain,vals in (
    ("Mask","BOOLEAN","FACE",[True,False,False]),
    ("QA face","INT","FACE",[0,1,2]),
    ("QA point","INT","POINT",list(range(len(mesh.vertices)))),
    ("QA edge","INT","EDGE",list(range(len(mesh.edges)))),
    ("QA corner","INT","CORNER",list(range(len(mesh.loops)))),
):
    mesh.attributes.new(name,typ,domain).data.foreach_set("value", vals)
for name in ("UV 1","UV 2"):
    uv=mesh.uv_layers.new(name=name)
    for l in mesh.loops:
        v=mesh.vertices[l.vertex_index].co
        uv.data[l.index].uv=(v.x*.125,v.z*.25+(.25 if name=="UV 2" else 0))
for i in range(3): mesh.materials.append(bpy.data.materials.new("Material "+str(i)))
for f in mesh.polygons: f.material_index=f.index; f.use_smooth=False
for e in mesh.edges: e.use_edge_sharp=e.index%2==0; e.use_seam=e.index%3==0
mesh.update()
obj=bpy.data.objects.new("Connected boundary", mesh)
bpy.context.scene.collection.objects.link(obj)
mod, report=z.generate(obj)
assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
def settings(**args):
    for k,v in args.items(): getattr(mod.properties.inputs, ids[k]).value=v
mask=getattr(mod.properties.inputs,ids["selective"])
mask.type="ATTRIBUTE"; mask.attribute_name="Mask"
def snapshot(m):
    def val(name,i):return m.attributes[name].data[i].value
    def point(i):return (tuple(m.vertices[i].co),val("QA point",i))
    def edge(i):
        e=m.edges[i]
        return (tuple(sorted(point(j) for j in e.vertices)),e.use_seam,e.use_edge_sharp,val("QA edge",i))
    faces=Counter();used_edges=set();used_points=set()
    for f in m.polygons:
        loops=[]
        for i in f.loop_indices:
            l=m.loops[i]
            used_edges.add(l.edge_index);used_points.add(l.vertex_index)
            loops.append((point(l.vertex_index),edge(l.edge_index),val("QA corner",i),
                tuple((uv.name,tuple(uv.data[i].uv)) for uv in m.uv_layers),
                tuple(round(x,7) for x in m.corner_normals[i].vector)))
        if val("Mask",f.index):continue
        rw=tuple(loops)
        faces[(val("QA face",f.index),m.materials[f.material_index].name,f.use_smooth,
            min(rw[j:]+rw[:j] for j in range(len(rw))))]+=1
    loose_edges=Counter(edge(e.index) for e in m.edges if e.index not in used_edges)
    attached_points=used_points|{j for e in m.edges for j in e.vertices}
    loose_points=Counter(point(i) for i in range(len(m.vertices)) if i not in attached_points)
    return faces,loose_edges,loose_points
baseline=snapshot(mesh)
assert len(baseline[0])==2 and len(baseline[1])==1 and len(baseline[2])==1
rows=[]
for axis in ("Z","Y"):
    for anchor in ("Start","Middle","End","Corner"):
        settings(axis=axis,angle=math.pi/2,length=(1.5,0.),setback=(.5,0.),
                 segments=6,triangulate=True,tri_method="Beauty",cleanup_cuts=True,
                 origin_anchor=anchor,anchor_offset=(.25,-.5,.125),preview="Result")
        obj.update_tag();dg=bpy.context.evaluated_depsgraph_get();dg.update()
        eo=obj.evaluated_get(dg);m=eo.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            assert not mod.node_warnings,[w.message for w in mod.node_warnings]
            after=snapshot(m)
            assert after==baseline,(axis,anchor,[(list((a-b).items())[:1],list((b-a).items())[:1]) for a,b in zip(after,baseline)])
            selected=sum(x.value for x in m.attributes["Mask"].data)
            assert selected>1,(axis,anchor,selected)
            assert snapshot(mesh)==baseline
            rows.append(dict(case=f"{axis}/{anchor}",status="PASS",excluded_faces=2,loose_edges=1,loose_points=1,selected_faces=selected))
            print("ZB_SELECTIVE_BOUNDARY",rows[-1],flush=True)
        finally:eo.to_mesh_clear()
dest.write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),
    source_sha256=sha256(source.read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")


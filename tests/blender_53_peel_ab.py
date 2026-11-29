"""TEST 16: native A/B local peel cleanup with historical Support Edge dissolve.
Uses synthetic authored-support strips, not the unavailable production window.
Measures changes of topology/triangulation and actual Z-Bend X Repeat.
"""
from pathlib import Path
import math,json,sys,traceback
from hashlib import sha256
from collections import Counter
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
def evaluate(o):
    o.update_tag(); dg=bpy.context.evaluated_depsgraph_get();dg.update()
    return bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
def fixture(name,height,pattern,cyclic=False):
    # Identical symmetric xy boundary; each authored face is planar.
    # The normals of adjacent strips can differ by < .1 deg yet the
    # union of the strips can be non-planar.
    xs=[-1,-.62,-.28,0,.28,.62,1]
    widths=[.26,.31,.30,.35,.30,.31,.26] if pattern=="sculpted" else [.3]*7
    verts=[(x,sign*w,height*abs(x)) for x,w in zip(xs,widths) for sign in (-1,1)]
    faces=[(2*j,2*j+2,2*j+3,2*j+1) for j in range(6)]
    if cyclic:faces=[f[2:]+f[:2] for f in reversed(faces)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    uv=mesh.uv_layers.new(name="Source UV")
    for loop in mesh.loops:
        p=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((p.x+1)*.5,(p.y+.35)/.7)
    for edge in mesh.edges:
        a,b=[mesh.vertices[j].co for j in edge.vertices]
        edge.use_edge_sharp=False
        edge.use_seam=abs(a.x)<1e-6 and abs(b.x)<1e-6
    return mesh
def support(mesh,e):
    a,b=[mesh.vertices[j].co for j in e.vertices]
    return a.x==b.x and -1<a.x<1
def dissolve(pre,mask=None):
    # Equivalent native EDGE data writes to historical Prepare.
    mesh=pre.copy()
    sharp=mesh.attributes.new("z_orig_sharp","BOOLEAN","EDGE")
    seam=mesh.attributes.new("z_orig_seam","BOOLEAN","EDGE")
    for e in mesh.edges:
        sharp.data[e.index].value=e.use_edge_sharp
        seam.data[e.index].value=e.use_seam
        e.use_edge_sharp=not (support(mesh,e) if mask is None else e.index in mask)
    ob=bpy.data.objects.new("Historical support method",mesh);bpy.context.scene.collection.objects.link(ob)
    d=ob.modifiers.new("Historical Decimate","DECIMATE");d.decimate_type="DISSOLVE";d.angle_limit=math.radians(.1);d.delimit={"SHARP"};d.use_dissolve_boundaries=False
    m=evaluate(ob)
    # Equivalent native EDGE data restoration, not a topology restoration.
    a=m.attributes.get("z_orig_sharp");b=m.attributes.get("z_orig_seam")
    for e in m.edges:
        e.use_edge_sharp=bool(a.data[e.index].value) if a else False
        e.use_seam=bool(b.data[e.index].value) if b else False
    for a in ("z_orig_sharp","z_orig_seam"):
        if m.attributes.get(a):m.attributes.remove(m.attributes[a])
    bpy.data.objects.remove(ob,do_unlink=True)
    return m
uv_check=z.build_cleanup_uv_witness(bpy);uv_check.finish()
dissolve_one=z.build_cleanup_one(bpy,uv_check);dissolve_one.finish()
birth=z.build_cut_birth(bpy);birth.finish()
cleanup=z.build_cleanup_slice_vertices(bpy,dissolve_one);cleanup.finish()
cut=z.build_axis_cut(bpy);cut.finish()
boundary=z.build_cut_boundary_agreement(bpy);boundary.finish()
pair=z.build_peel_pair(bpy,cleanup,boundary);pair.finish()
legacy=z.build_axis_repeat(bpy,cut,guard=True);legacy.finish()
peel=z.build_axis_repeat(bpy,cut,guard=True,birth=birth,cleanup=cleanup,pair=pair);peel.finish()
repeat=z.build_repeat_choice(bpy,legacy,peel);repeat.finish()
def sliced(mesh,xs,dispatch=False,enabled=False):
    po=bpy.data.objects.new("Actual plan",bpy.data.meshes.new("Actual plan"));bpy.context.scene.collection.objects.link(po)
    po.data.from_pydata([(x,0,0) for x in xs],[],[])
    if dispatch:
        a=po.data.attributes.new(z.MAP_X,"FLOAT","POINT");a.data.foreach_set("value",xs)
    h,i,o=z.stage(bpy,"Direct repeat witness",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
    info=h.node("Actual rows","GeometryNodeObjectInfo");h.wire(info,Object=po,As_Instance=False)
    if dispatch:
        r=h.call("Native island dispatcher",islands,geo=i["geo"],rows=h.output(info,"Geometry"),valid_in=True,cleanup=enabled)
    else:
        r=h.call("Native X repeat",repeat,geo=i["geo"],plan=h.output(info,"Geometry"),plan_valid=True,cleanup=enabled)
    h.put(h.ins(o,"out"),r["cut"]);h.finish()
    ob=bpy.data.objects.new("Slicing witness",mesh);bpy.context.scene.collection.objects.link(ob)
    mod=ob.modifiers.new("Actual cutter","NODES");mod.node_group=h.tree
    out=evaluate(ob)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.objects.remove(po,do_unlink=True)
    return out
def unique(coords,tol):
    out=[]
    for p in coords:
        if not any((p-q).length<tol for q in out):out.append(p.copy())
    return out
def face_info(mesh):
    mesh.calc_loop_triangles()
    V=[v.co.copy() for v in mesh.vertices]
    edges={tuple(sorted(e.vertices)) for e in mesh.edges}
    tess={tuple(sorted((a,b))) for t in mesh.loop_triangles for a,b in zip(t.vertices,t.vertices[1:]+t.vertices[:1])}
    def reflect(p):return Vector((-p.x,p.y,p.z))
    def key(p):return tuple(round(c,7) for c in p)
    polys=[[V[j] for j in f.vertices] for f in mesh.polygons]
    def plane_error(poly):
        if len(poly)<4:return 0.
        a,b,c=poly[0:3];n=(b-a).cross(c-a)
        return max(abs((p-a).dot(n.normalized())) for p in poly) if n.length else 0.
    diag=[(V[a],V[b]) for a,b in tess-edges]
    geom={tuple(sorted((key(a),key(b)))) for a,b in diag}
    ref={tuple(sorted((key(reflect(a)),key(reflect(b))))) for a,b in diag}
    return dict(vertices=len(V),faces=len(polys),face_sizes=sorted(map(len,polys)),
        nonplanarity=max(map(plane_error,polys),default=0.),internal_diagonals=len(diag),unmatched_reflected_diagonals=len(geom-ref),
        geometric_reflection_missing=sum(not any((reflect(p)-q).length<1e-7 for q in V) for p in V),
        central_edges=sum(abs(V[a].x)<1e-7 and abs(V[b].x)<1e-7 for a,b in edges))
def cut_metrics(src,m,xs):
    V=[v.co.copy() for v in src.vertices];actual=[v.co.copy() for v in m.vertices]
    edges={tuple(sorted(e.vertices)) for e in src.edges};src.calc_loop_triangles()
    diag={tuple(sorted((a,b))) for t in src.loop_triangles for a,b in zip(t.vertices,t.vertices[1:]+t.vertices[:1])}-edges
    def crossings(edges):
        out=[]
        for a,b in edges:
            p,q=V[a],V[b]
            for x in xs:
                if min(p.x,q.x)<x<max(p.x,q.x):out.append(p.lerp(q,(x-p.x)/(q.x-p.x)))
        return out
    tol=1e-5
    expected=unique(V+crossings(edges),tol)
    extra=[p for p in actual if all((p-q).length>tol for q in expected)]
    diags=crossings(diag)
    return dict(vertices=len(actual),faces=len(m.polygons),expected=len(expected),
        extras=len(extra),extras_on_input_loop_diagonal=sum(any((p-q).length<tol for q in diags) for p in extra),
        missing=sum(not any((p-q).length<tol for q in actual) for p in expected),
        mirror_missing=sum(not any((Vector((-p.x,p.y,p.z))-q).length<tol for q in actual) for p in actual),
        extra_samples=[list(p) for p in extra[:8]])
from collections import defaultdict
sys.path.insert(0,str(ROOT/"tests"))
import blender_53_architecture as qa
plan_filter=z.build_finalized_plan_filter(bpy);plan_filter.finish()
islands=z.build_island_slicing(bpy,plan_filter,repeat,canonical=True);islands.finish()
window=qa.source_mesh(qa.ASSETS/qa.MODELS["window_frame"][0],qa.MODELS["window_frame"][1])
auto=[-.15625,-.04400695860385895,-.03300522267818451,-.02200348675251007,-.011001735925674438,0.,.011001735925674438,.02200348675251007,.033005207777023315,.04400697350502014,.15625]
custom=[-.125,-.03520556539297104,-.026404179632663727,-.017602786421775818,-.008801385760307312,0.,.008801385760307312,.017602786421775818,.02640417218208313,.035205572843551636,.125]
adj=defaultdict(list)
for face in window.polygons:
    for loop in face.loop_indices:adj[window.loops[loop].edge_index].append(face.index)
eligible=[e.index for e in window.edges if len(adj[e.index])==2 and
          window.polygons[adj[e.index][0]].normal.angle(window.polygons[adj[e.index][1]].normal,math.pi)<=math.radians(.1)]
masks=[("all_shared_near_planar",set(eligible))]
for modulus in (2,3,4,5):
    for remainder in range(modulus):
        masks.append((f"shared_{modulus}_{remainder}",{i for i in eligible if i%modulus==remainder}))
rows=[]
for n,mask in [("original",None),*masks]:
    mesh=window if mask is None else dissolve(window,mask)
    for label,xs in (("auto",auto),("custom",custom)):
        pre=sliced(mesh,xs,dispatch=True,enabled=False)
        out=sliced(mesh,xs,dispatch=True,enabled=True)
        a=cut_metrics(mesh,pre,xs);b=cut_metrics(mesh,out,xs)
        before=[v.co.copy() for v in pre.vertices];after=[v.co.copy() for v in out.vertices]
        # Cleaned geometry must be a subset of exact original-cut geometry.
        novel=sum(not any((p-q).length<=1e-6 for q in before) for p in after)
        marked=Counter(x.value for x in out.attributes[z.CLEAN_CLASS].data) if z.CLEAN_CLASS in out.attributes else {}
        births=Counter(x.value for x in out.attributes[z.SLICE_BIRTH].data) if z.SLICE_BIRTH in out.attributes else {}
        row=dict(mask=n,plan=label,prepared=face_info(mesh),off=a,on=b,removed=a["vertices"]-b["vertices"],novel=novel,
            class_counts=dict(marked),birth_counts=dict(births),area_before=sum(f.area for f in pre.polygons),area_after=sum(f.area for f in out.polygons))
        row["status"]="PASS" if novel==0 and b["missing"]<=a["missing"] and b["extras"]==0 and b["faces"]==a["faces"] else "FAIL"
        rows.append(row);print("CLEANUP_AB",json.dumps(row),flush=True)
report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
Path(sys.argv[-1]).write_text(json.dumps(report,indent=2))

if any(r["status"]!="PASS" for r in rows):raise RuntimeError("Peel regression witness failed; see report")

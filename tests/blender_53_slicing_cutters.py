"""Public Slicing Cutters: exact Boolean triangles, per-island bounds and stage parity."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import sys
import traceback
import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)

def box(x0,x1,y0,y1,z0,z1):
    return [(x,y,z) for x,y,z in product((x0,x1),(y0,y1),(z0,z1))],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]

def inverse(v,axis):
    x,y,z=v
    return ((-z,y,x),(x,-z,y),(x,y,z))[axis]

def working(v,axis):
    x,y,z=v
    return ((z,y,-x),(x,z,-y),(x,y,z))[axis]

def mesh(name,vertices,faces):
    m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
    return m

def face_key(coords):
    return tuple(sorted(tuple(round(c,6) for c in v) for v in coords))

def face_counter(snap):
    return Counter(face_key([snap["vertices"][j] for j in f]) for f in snap["faces"])

def covers(tri,bounds):
    """Independently check padded triangle encloses all transverse corners."""
    ymin,ymax,zmin,zmax=bounds
    a,b,c=[(v[1],v[2]) for v in tri]
    def cross(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    sign=1 if cross(a,b,c)>0 else -1
    return all(sign*cross(p,q,r)>0 for p,q in ((a,b),(b,c),(c,a))
               for r in product((ymin,ymax),(zmin,zmax)))

def main(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V,F=box(-2.,2.,-1.,1.,-1.,1.)
    v,f=box(-.8,1.6,4.,5.,2.,3.)
    F=F+[tuple(j+len(V) for j in poly) for poly in f];V+=v
    obj=bpy.data.objects.new("Cutter test",mesh("Initial",V,F))
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    mod,report=z.generate(obj)
    assert not report["errors"],report["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    def settings(**params):
        for k,v in params.items():getattr(mod.properties.inputs,ids[k]).value=v
    rows=[]
    def record(name,fn):
        try:r=dict(case=name,status="PASS",**fn())
        except Exception:r=dict(case=name,status="FAIL",error=traceback.format_exc(limit=5))
        rows.append(r);print("ZB_CUTTERS_CASE",json.dumps(r),flush=True)
    def check(axis,custom,opt,support,mirror):
        source=[inverse(v,axis) for v in V]
        obj.data=mesh("Two transverse islands",source,F)
        defaults={p.key:p.default for p in z.PARAMS}
        defaults.update(axis=("X","Y","Z")[axis],invert=True,mirror_x=mirror,
            bounds_mode="Custom" if custom else "Auto",bounds_min=(-1.6,-.2,-.2),bounds_max=(1.8,.2,.2),
            optimize=opt,support_start=support,support_end=support,support_placement="Follow Profile",
            support_gap=(.035,.045),triangulate=True,tri_method="Symmetric Alternate")
        settings(**defaults)
        def evaluate(mode):
            settings(preview=mode);out=qa.evaluated(obj)
            assert not mod.node_warnings,[(w.type,w.message) for w in mod.node_warnings]
            return out
        prepared=evaluate("Prepared Mesh");flat=evaluate("Flat Guide");sliced=evaluate("Sliced Mesh")
        joined=evaluate("Slicing Cutters")
        # Compare actual source face geometry (independent of ordering).
        prep_faces=face_counter(prepared);combined=face_counter(joined)
        assert not prep_faces-combined,"Missing prepared faces"
        additions=combined-prep_faces
        actual=[tuple(working(p,axis) for p in coords) for coords,n in additions.items() for _ in range(n)]
        prepared_work=[working(v,axis) for v in prepared["vertices"]]
        extents=[]
        for block in (prepared_work[:8],prepared_work[8:]):
            extents.append(tuple(c for k in range(3) for c in (min(v[k] for v in block),max(v[k] for v in block))))
        flat_x=sorted(set(round(working(v,axis)[0],6) for v in flat["vertices"]))
        expected=[(x,i) for i,(lo,hi,*_) in enumerate(extents) for x in flat_x if lo+1e-6<x<hi-1e-6]
        matched=[]
        for tri in actual:
            assert len(tri)==3,tri
            xs=[v[0] for v in tri];assert max(xs)-min(xs)<=1e-6,tri
            candidates=[(x,i) for x,i in expected if abs(x-xs[0])<=2e-6 and covers(tri,extents[i][2:])]
            assert len(candidates)==1,(tri,candidates,extents)
            matched+=candidates
        assert Counter(matched)==Counter(expected),(matched,expected)
        assert len(joined["vertices"])==len(prepared["vertices"])+3*len(actual)
        assert len(joined["edges"])==len(prepared["edges"])+3*len(actual)
        assert len(sliced["faces"])>len(prepared["faces"])
        assert qa.evaluated(obj)==joined,"Unstable preview"
        # Toggle away and back; same physical slice. Compare undirected faces
        # and points, not FLOAT's possible edge index order.
        reevaluated=evaluate("Sliced Mesh")
        assert Counter(reevaluated["vertices"])==Counter(sliced["vertices"])
        assert face_counter(reevaluated)==face_counter(sliced)
        return dict(cutters=len(actual),prepared=len(prepared["vertices"]),sliced=len(sliced["vertices"]),flat_rows=len(flat_x))
    for axis,custom,opt,support,mirror in [(2,False,True,False,False),(2,True,True,False,False),
            (2,True,False,False,False),(2,True,True,True,False),(0,True,True,False,False),
            (1,True,True,False,False),(2,True,True,False,True)]:
        record(f"axis={axis} custom={custom} optimize={opt} follow={support} mirror={mirror}",
               lambda:check(axis,custom,opt,support,mirror))
    # Single planar n-gon witness: any intersection vertex off the original
    # boundary, away from original vertices, is additional cut topology.
    cut=z.build_axis_cut(bpy);cut.finish()
    def one_cut(name,xy,faces,x):
        verts=[(a,b,.125*a+.25*b) for a,b in xy]
        source=mesh(name,verts,faces)
        obj.data=source
        h,i,o=z.stage(bpy,"Single cut witness",(("geo","Mesh","GEO"),),(("out","Mesh","GEO"),))
        result=h.call("Native cut",cut,geo=i["geo"],x=x)
        h.put(h.ins(o,"out"),result["cut"]);h.finish()
        old=mod.show_viewport;mod.show_viewport=False
        test=obj.modifiers.new("Single cut witness","NODES");test.node_group=h.tree
        try:output=qa.evaluated(obj)
        finally:obj.modifiers.remove(test);mod.show_viewport=old
        edges={(min(a,b),max(a,b)) for f in faces for a,b in zip(f,f[1:]+f[:1])}
        expected=[]
        for a,b in edges:
            p,q=verts[a],verts[b]
            if min(p[0],q[0])<x<max(p[0],q[0]):
                t=(x-p[0])/(q[0]-p[0]);expected.append(tuple(p[j]+t*(q[j]-p[j]) for j in range(3)))
        actual=[p for p in output["vertices"] if abs(p[0]-x)<=1e-6]
        extras=[p for p in actual if all(math.dist(p,q)>1e-5 for q in expected+verts)]
        assert all(any(math.dist(p,q)<1e-5 for q in actual) for p in expected),(expected,actual)
        # Report rather than hide the native extra-vertex observation.
        return dict(expected_crossings=len(expected),actual_on_plane=len(actual),extra_vertices=extras,
                    source_faces=len(faces),cut_faces=len(output["faces"]))
    record("convex_ngon",lambda:one_cut("convex",[(-2,-1),(-.3,-1.7),(1.7,-1.3),(2,1),(.2,1.5),(-1.5,1.2)],[(0,1,2,3,4,5)],.6))
    record("concave_ngon",lambda:one_cut("concave",[(-2,-2),(2,-2),(2,-.4),(-.3,-.4),(-.3,.5),(2,.5),(2,2),(-2,2)],[(0,1,2,3,4,5,6,7)],.6))
    record("convex_quad",lambda:one_cut("quad",[(-2,-1),(2,-.8),(2,1.1),(-2,1.2)],[(0,1,2,3)],.6))
    result=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
    Path(path).write_text(json.dumps(result,indent=2))
    if any(r["status"]=="FAIL" for r in rows):raise RuntimeError("Slicing cutter cases failed")
if __name__=="__main__":main(sys.argv[-1])

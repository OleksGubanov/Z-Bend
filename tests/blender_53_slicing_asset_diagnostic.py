"""Reproduce possible extra cut vertices on authored production-like fixtures. Observational, not an acceptance gate."""
import sys,json,math
from hashlib import sha256
from pathlib import Path
from collections import Counter
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
import blender_53_architecture as qa
z.require_target(bpy)
bpy.ops.wm.read_factory_settings(use_empty=True)
models={name:qa.source_mesh(qa.ASSETS/qa.MODELS[name][0],qa.MODELS[name][1]) for name in ("wall_3m","window_frame")}
obj=bpy.data.objects.new("Asset slices",models["wall_3m"])
bpy.context.scene.collection.objects.link(obj);obj.select_set(True);bpy.context.view_layer.objects.active=obj
mod,report=z.generate(obj);assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
def setting(**values):
    for k,v in values.items():getattr(mod.properties.inputs,ids[k]).value=v
def snap(mode):
    setting(preview=mode);out=qa.evaluated(obj)
    assert not mod.node_warnings,[(w.type,w.message) for w in mod.node_warnings]
    return out
rows=[]
for asset,data in models.items():
    obj.data=data
    setting(**{p.key:p.default for p in z.PARAMS})
    for custom in (False,True):
        coords=[tuple(v.co) for v in data.vertices]
        mins=[min(v[k] for v in coords) for k in range(3)];maxs=[max(v[k] for v in coords) for k in range(3)]
        d=[b-a for a,b in zip(mins,maxs)]
        setting(bounds_mode="Custom" if custom else "Auto",bounds_min=(mins[0]+d[0]*.1,mins[1]+d[1]*.2,mins[2]+d[2]*.2),bounds_max=(maxs[0]-d[0]*.1,maxs[1]-d[1]*.2,maxs[2]-d[2]*.2))
        p=snap("Prepared Mesh");s=snap("Sliced Mesh");r=snap("Slicing Cutters")
        def faces(out):return Counter(tuple(sorted(tuple(out["vertices"][i]) for i in f)) for f in out["faces"])
        delta=faces(r)-faces(p);triangles=[t for t,n in delta.items() for _ in range(n)]
        assert len(r["vertices"])==len(p["vertices"])+3*len(triangles)
        xs=set(t[0][0] for t in triangles)
        expected=list(p["vertices"])
        for i,j,_ in p["edges"]:
            a,b=p["vertices"][i],p["vertices"][j]
            for x in xs:
                if min(a[0],b[0])<x<max(a[0],b[0]):
                    t=(x-a[0])/(b[0]-a[0]);expected.append(tuple(a[k]+t*(b[k]-a[k]) for k in range(3)))
        extra=[q for q in s["vertices"] if min((math.dist(q,e) for e in expected),default=math.inf)>1e-5]
        details=[]
        for q in extra:
            i=s["vertices"].index(q)
            adjacent=[b if a==i else a for a,b,_ in s["edges"] if i in (a,b)]
            around=[s["vertices"][j] for j in adjacent]
            on_cut=any(abs(q[0]-x)<1e-6 for x in xs)
            # New vertices along a straight cut edge are a symptom, not
            # yet a proof that dissolving preserves CORNER attributes.
            collinear_pairs=[]
            for j,a in enumerate(around):
                for b in around[j+1:]:
                    da=math.dist(a,q);db=math.dist(b,q)
                    if da and db and abs(math.dist(a,b)-da-db)<1e-6:
                        collinear_pairs.append((a,b))
            details.append(dict(co=q,degree=len(adjacent),on_cut=on_cut,collinear=bool(collinear_pairs),
                                planar_cut_neighbors=sum(abs(a[0]-q[0])<1e-6 for a in around)))
        row=dict(asset=asset,custom=custom,prepared=len(p["vertices"]),sliced=len(s["vertices"]),cutters=len(triangles),
                 off_source_edge_count=len(extra),details=details)
        rows.append(row);print("ASSET_CUT",json.dumps(row),flush=True)
print("ASSET_CUT_REPORT",json.dumps(rows),flush=True)
Path(sys.argv[-1]).write_text(json.dumps(dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),
    source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2))

"""Public full-graph timing and equivalence; compare against exact TEST20.
Arguments: -- TEST20.py fixture output.json [full script reads final three args].
Run in matching Blender with fixed thread count, idle runner.
"""
from pathlib import Path
import json,sys,math,statistics,time
from hashlib import sha256
import bpy

fixture=sys.argv[-2]
sys.argv[-2:]=[sys.argv[-3],sys.argv[-1]]
p=Path(__file__).resolve().parent/"blender_53_pre5_equivalence.py"
s=p.read_text()
ns={"__file__":str(p),"__name__":"__main__"}
exec(compile(s[:s.index("rows=[]")],str(p),"exec"),ns)
exec(compile(s[s.index("def defaults():"):s.index("for name,data in models.items():")],str(p),"exec"),ns)
baseline,output,ROOT,objects,models,signature,defaults=(ns[k] for k in ("baseline","output","ROOT","objects","models","signature","defaults"))
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
assert sha256(baseline.read_bytes()).hexdigest()=="b2b187700cd044cfed8bee4abb6b38256c077be2e0217c31ef773c22c2d42c91"
src=models[fixture]
for ob,mod,ids in objects:ob.data=src.copy()
output.parent.mkdir(parents=True,exist_ok=True)
rows=[]
cases=[
  ("result/6/off",dict(segments=6)),
  ("result/8/beauty",dict(triangulate=True)),
  ("result/8/symmetric",dict(triangulate=True,tri_method="Symmetric")),
  ("result/12/alternate",dict(segments=12,triangulate=True,tri_method="Symmetric Alternate")),
  ("sliced/1",dict(segments=1,preview="Sliced Mesh")),
  ("sliced/8",dict(preview="Sliced Mesh")),
  ("sliced/24",dict(segments=24,preview="Sliced Mesh")),
  ("cleanup_off",dict(cleanup_cuts=False,triangulate=True,tri_method="Symmetric")),
  ("planar_support",dict(support_start=True,support_end=True,triangulate=True,tri_method="Symmetric")),
  ("follow_support",dict(support_start=True,support_end=True,support_placement="Follow Profile")),
]
for preview in ("Prepared Mesh","Bent Guide","Flat Guide","Slicing Cutters"):
    cases.append(("preview/"+preview,dict(preview=preview)))
for label,patch in cases:
    if not (label.startswith("preview/") or label in ("result/8/symmetric","sliced/8")):continue
    settings=defaults();settings.update(patch)
    samples=[[],[]]; equal=True
    for rep in range(4):
        results=[None,None];warnings=[None,None]
        settings["angle"]=math.radians(89. if rep%2 else 90.)
        for j in ((0,1) if rep%2==0 else (1,0)):
            ob,mod,ids=objects[j]
            for k,v in settings.items():getattr(mod.properties.inputs,ids[k]).value=v
            ob.update_tag()
            ts=time.perf_counter()
            dg=bpy.context.evaluated_depsgraph_get();dg.update();eo=ob.evaluated_get(dg);em=eo.data
            elapsed=(time.perf_counter()-ts)*1000.
            m=bpy.data.meshes.new_from_object(eo,preserve_all_data_layers=True,depsgraph=dg)
            results[j]=signature(m);warnings[j]=[x.message for x in mod.node_warnings]
            bpy.data.meshes.remove(m)
            if rep:samples[j].append(elapsed)
        assert results[0]==results[1] and warnings[0]==warnings[1],(fixture,label,rep,"equivalence failed",[k for k in results[0] if results[0][k]!=results[1][k]],warnings)
    ms=[statistics.median(v) for v in samples]
    row=dict(fixture=fixture,case=label,median_ms=ms,speedup=ms[0]/ms[1],samples_ms=samples,equal=True)
    rows.append(row);print("TEST21_AB",json.dumps(row),flush=True)
    output.write_text(json.dumps(dict(version=bpy.app.version,hash=bpy.app.build_hash.decode(),baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")

"""Time full public modifier evaluation, interleaved on the same runner.
-- <TEST17.py> <fixture> <report.json>
Uses the same canonical signature and prepared meshes as public root A/B.
"""
from pathlib import Path
import json, math, sys, statistics, time
from hashlib import sha256
import bpy

fixture=sys.argv[-2]
# Execute fixture definitions in a private namespace. The equivalence
# script itself executes another fixture module; it defines both "source"
# and "fixture", so sharing globals with the benchmark corrupts its inputs.
sys.argv[-2:]=[sys.argv[-3],sys.argv[-1]]
equivalence_path=Path(__file__).resolve().parent/"blender_53_pre5_equivalence.py"
equivalence_source=equivalence_path.read_text()
qa_ns={"__file__":str(equivalence_path),"__name__":"__main__"}
exec(compile(equivalence_source[:equivalence_source.index("rows=[]")],str(equivalence_path),"exec"),qa_ns)
exec(compile(equivalence_source[equivalence_source.index("def defaults():"):equivalence_source.index("for name,data in models.items():")],str(equivalence_path),"exec"),qa_ns)
baseline,output,ROOT,objects,models,signature,defaults=(qa_ns[k] for k in ("baseline","output","ROOT","objects","models","signature","defaults"))
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=="02f0899d78e3"
assert sha256(baseline.read_bytes()).hexdigest()=="d47851b4b4652bdc153a5d8f7fec256c12faafb3935b03830b862da28a530442"
src=models[fixture]
rows=[]
for ob,mod,ids in objects:ob.data=src.copy()
output.parent.mkdir(parents=True,exist_ok=True)
for n in (6,8,12):
    for method in ("OFF","Beauty","Symmetric","Symmetric Alternate"):
        settings=defaults();settings.update(segments=n,triangulate=method!="OFF",tri_method="Beauty" if method=="OFF" else method)
        samples=[[],[]]
        for rep in range(7):
            results=[None,None];warnings=[None,None]
            settings["angle"]=math.radians(89. if rep%2 else 90.)
            for j in ((0,1) if rep%2==0 else (1,0)):
                ob,mod,ids=objects[j]
                for p,v in settings.items():getattr(mod.properties.inputs,ids[p]).value=v
                ob.update_tag()
                ts=time.perf_counter()
                dg=bpy.context.evaluated_depsgraph_get();dg.update();eo=ob.evaluated_get(dg);em=eo.data
                elapsed=(time.perf_counter()-ts)*1000.
                m=bpy.data.meshes.new_from_object(eo,preserve_all_data_layers=True,depsgraph=dg)
                results[j]=signature(m);warnings[j]=[x.message for x in mod.node_warnings]
                bpy.data.meshes.remove(m)
                if rep:samples[j].append(elapsed)
            assert results[0]==results[1] and warnings[0]==warnings[1],(fixture,n,method,rep,"equality gate failed")
        ms=[statistics.median(v) for v in samples]
        row=dict(fixture=fixture,segments=n,method=method,median_ms=ms,speedup=ms[0]/ms[1],samples_ms=samples,equal=True)
        rows.append(row);print("FULL_ROOT_TIMING",json.dumps(row),flush=True)
        output.write_text(json.dumps(dict(version=bpy.app.version,hash=bpy.app.build_hash.decode(),baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")

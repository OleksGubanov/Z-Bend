"""Public Follow Profile cuts on six imported modules, with a guide-distance oracle."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import traceback

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import blender_53_architecture as qa
import z_bend


def main(destination):
    assert tuple(bpy.app.version)==(5,3,0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    models={key:qa.source_mesh(qa.ASSETS/file,setup) for key,(file,setup) in qa.MODELS.items()}
    obj=bpy.data.objects.new("Follow Profile",models["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    mod,build=z_bend.generate(obj)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    def settings(**values):
        for k,v in values.items():
            getattr(mod.properties.inputs,ids[k]).value=v
    def preview(name):
        settings(preview=name)
        return qa.evaluated(obj)
    rows=[]
    for name,mesh in models.items():
        obj.data=mesh
        row=dict(asset=name)
        try:
            settings(axis="Y",angle=math.pi/2,support_placement="Follow Profile",support_start=False,support_end=False)
            before=preview("Result")
            src=qa.snapshot(mesh)
            qa.payload_valid(src,before)
            prepared=preview("Prepared Mesh")
            source_x=[p[0] for p in prepared["vertices"]]
            lo,hi=min(source_x),max(source_x)
            guide=[Vector(p) for p in preview("Bent Guide")["vertices"]]
            lengths=[(b-a).length for a,b in zip(guide,guide[1:])]
            total=sum(lengths)
            stations=[lengths[0]-.02,total-lengths[-1]+.02]
            planes=[lo+(hi-lo)*s/total for s in stations]
            unsliced=preview("Sliced Mesh")
            settings(support_start=True,support_end=True)
            sliced=preview("Sliced Mesh")
            result=preview("Result")
            qa.payload_valid(src,result)
            normal=Vector((1,0,0))
            def crossings(m):
                return [qa.crossed_faces(m,Vector((x,0,0)),normal) for x in planes]
            row.update(source_x=planes,crossings_without=crossings(unsliced),crossings_with=crossings(sliced),
                       faces_without=len(before["faces"]),faces_with=len(result["faces"]),
                       warnings=[w.message for w in mod.node_warnings])
            assert all(row["crossings_without"]) and not any(row["crossings_with"]), "Source support cut missing"
            assert row["faces_with"]>row["faces_without"], "Final surface did not gain both cuts"
            assert not row["warnings"], "Public modifier reports a stage failure"
            row["status"]="PASS"
        except Exception:
            row.update(status="FAIL",error=traceback.format_exc(limit=3))
        rows.append(row)
    report=dict(build=bpy.app.build_hash.decode(),version=list(bpy.app.version),
                generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=rows)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2)+"\n")
    if any(r["status"]!="PASS" for r in rows):
        raise RuntimeError("Follow Profile checks failed; see JSON")


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

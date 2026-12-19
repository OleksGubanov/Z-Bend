"""Reproduce non-Fit interior Manual + active Snap Freeze limits with public controls."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from itertools import product

import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import blender_53_architecture as qa
import z_bend as z


def main(path):
    assert bpy.app.version==(5,3,0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data=qa.source_mesh(qa.ASSETS/qa.MODELS["wall_3m"][0],qa.MODELS["wall_3m"][1])
    obj=bpy.data.objects.new("Interior mapping scope", data)
    bpy.context.scene.collection.objects.link(obj)
    mod, report=z.generate(obj)
    assert not report["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    rows=[]
    source=qa.snapshot(data)
    for length, snap, manual, freeze in product(("Fit Guide","Original Length","Custom Length","Custom on Guide"), (False,True), (False,True), ((0.,0.),(.15,.2))):
        settings=dict(length=(1.5,1.75),setback=(.5,.5),angle=math.pi/2,
                      length_mode=length,cut_length=2.8,alignment="Bend Middle",
                      manual=manual,width=15.,bias=.2,freeze=freeze,snap_freeze=snap,
                      margins=(1.1,1.35),snap_margins=True,snap_rule="Nearest",
                      support_start=True,support_end=True,support_gap=(.02,.035),
                      support_placement="Planar",origin_anchor="Corner",
                      anchor_offset=(.125,-.25,.5),triangulate=False)
        for k,v in settings.items():getattr(mod.properties.inputs,ids[k]).value=v
        result=qa.evaluated(obj)
        warnings=[{"type": w.type,"message": w.message} for w in mod.node_warnings]
        raw=result==source
        row=dict(length=length, snap=snap, manual=manual, freeze=freeze, raw=raw, warnings=warnings, mesh=qa.summary(result))
        if raw:
            assert any(w["type"]=="ERROR" and ("Mapping" in w["message"] or "slicing" in w["message"]) for w in warnings), row
            row["status"]="BLOCKED"
        else:
            qa.payload_valid(source,result)
            row["status"]="PASS" if not warnings else "WARNING"
        rows.append(row)
        print("ZB_MAPPING_SCOPE",json.dumps(row),flush=True)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(version=list(bpy.app.version),build=bpy.app.build_hash.decode(),
        generator_sha256=sha256(Path(z.__file__).read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

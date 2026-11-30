"""Public editing workflow on imported building modules in Blender 5.3.0."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import tempfile
import traceback

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import blender_53_architecture as qa
import z_bend

DISTANCE_ERROR=3e-5


def stations(guide):
    distances=[0.]
    for a,b in zip(guide,guide[1:]):
        distances.append(distances[-1]+math.dist(a,b))
    return distances


def main(path):
    assert tuple(bpy.app.version)==(5,3,0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    models={name:qa.source_mesh(qa.ASSETS/file,setup) for name,(file,setup) in qa.MODELS.items()}
    obj=bpy.data.objects.new("Editing fixture",models["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    obj.location=(3.,-2.,1.)
    obj.rotation_euler.z=.34
    mod,build=z_bend.generate(obj)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    rows=[]
    def record(name,fn,**metadata):
        row=dict(case=name,**metadata)
        try:
            row.update(fn(),status="PASS")
        except Exception:
            row.update(status="FAIL",error=traceback.format_exc(limit=5))
        rows.append(row)
        print("ZB_EDIT",json.dumps(row),flush=True)
    def settings(**values):
        for k,v in values.items():
            getattr(mod.properties.inputs,ids[k]).value=v
    def preview(kind):
        settings(preview=kind)
        return qa.evaluated(obj)
    def reset():
        settings(angle=math.pi/2,length=(1.5,2.25),setback=(.5,.5),axis="Z",invert=False,
                 margins=(0.,0.),snap_margins=False,snap_freeze=False,freeze=(0.,0.),
                 manual=False,width=0.,bias=0.,origin_anchor="Start",anchor_offset=(0.,0.,0.),triangulate=False,
                 show_bounds=False,support_start=False,support_end=False,segments=8)
    for asset,mesh in models.items():
        obj.data=mesh
        src=qa.snapshot(mesh)
        for degrees in (-90,90):
            reset()
            settings(angle=math.radians(degrees),origin_anchor="Corner")
            base=preview("Bent Guide")["vertices"]
            base_s=stations(base)
            h0,h1=base_s[1],base_s[-1]-base_s[-2]
            for case,req,snap,rule in (
                    ("under_both",(.8,1.4),True,"Next"),("start",(1.2,0.),False,"Nearest"),
                    ("end",(0.,1.9),False,"Nearest"),("reserve",(8.,11.),False,"Nearest"),
                    ("previous",(1.16,0.),True,"Previous"),("nearest",(1.16,0.),True,"Nearest"),
                    ("next",(1.16,0.),True,"Next")):
                def margin():
                    settings(margins=req,snap_margins=snap,snap_rule=rule)
                    guide=preview("Bent Guide")["vertices"]
                    s=stations(guide)
                    # R42: cap conflicting positive *public endpoint inputs*
                    # before R33's conversion to profile distances. There is
                    # no geometric reserve after conversion or station Snap.
                    effective=list(req)
                    if all(v>0. for v in effective):
                        capacity=max(0.,base_s[-1]-.02)
                        if sum(effective)>capacity:
                            factor=capacity/sum(effective)
                            effective=[v*factor for v in effective]
                    bend=base_s[-2]-h0
                    a=min(bend,max(0.,effective[0]-h0))
                    b=min(bend,max(0.,effective[1]-h1))
                    want=[h0+a,h1+b]
                    if snap and a:
                        # These existing witnesses snap only the start side.
                        # Stored Before stations include the terminal bend.
                        choices=base_s[1:-1]
                        if rule=="Previous":want[0]=max(v for v in choices if v<=effective[0])
                        elif rule=="Next":want[0]=min(v for v in choices if v>=effective[0])
                        else:want[0]=min(choices,key=lambda v:abs(v-effective[0]))
                    actual=[s[1],s[-1]-s[-2]]
                    assert max(abs(x-y) for x,y in zip(actual,want))<DISTANCE_ERROR,(actual,want)
                    assert abs(s[-1]-base_s[-1])<DISTANCE_ERROR,(s[-1],base_s[-1])
                    if not a and not b:assert guide==base,"A sub-shoulder edit moved the guide"
                    if not b:assert math.dist(base[-1],guide[-1])<DISTANCE_ERROR
                    if not a:assert math.dist(base[0],guide[0])<DISTANCE_ERROR
                    qa.payload_valid(src,preview("Result"))
                    assert not mod.node_warnings,[w.message for w in mod.node_warnings]
                    return dict(shoulders=actual,expected=want,guide_length=s[-1])
                record(asset+"/margins/"+str(degrees)+"/"+case,margin)
        reset()
        settings(margins=(1.15,0.),manual=True)
        guide=stations(preview("Bent Guide")["vertices"])
        x=[p[0] for p in preview("Prepared Mesh")["vertices"]]
        low,high=min(x),max(x)
        for percent,bias in ((-25.,-.4),(25.,0.),(40.,.35)):
            def width():
                settings(width=percent,bias=bias)
                # Independent Fit Guide allocation with no frozen source interval.
                a,b,total=guide[1],guide[-2],guide[-1]
                span=high-low
                bend=span*(b-a)/total*(1+percent/100)
                neutral=a/(a+total-b)
                share=neutral*(1-bias) if bias>=0 else neutral-bias*(1-neutral)
                x0=low+(span-bend)*share
                x1=x0+bend
                def mapped(s):
                    if s<=a:return low+(x0-low)*s/a
                    if s<=b:return x0+bend*(s-a)/(b-a)
                    return x1+(high-x1)*(s-b)/(total-b)
                expected=[mapped(s) for s in guide]
                flat=preview("Flat Guide")["vertices"]
                actual=[p[0] for p in flat]
                assert len(actual)==len(expected),(actual,expected)
                error=max(abs(u-v) for u,v in zip(actual,expected))
                assert error<DISTANCE_ERROR,(error,actual,expected)
                sliced=preview("Sliced Mesh")
                # At each required source plane, no retained polygon crosses it.
                residual=[qa.crossed_faces(sliced,Vector((v,0,0)),Vector((1,0,0))) for v in expected[1:-1]]
                # Independent theoretical stations and actual FLOAT plane coordinates
                # may differ below DISTANCE_ERROR; use the observed validated planes.
                residual_actual=[qa.crossed_faces(sliced,Vector((v,0,0)),Vector((1,0,0))) for v in actual[1:-1]]
                assert not any(residual_actual),residual_actual
                qa.payload_valid(src,preview("Result"))
                assert not mod.node_warnings,[w.message for w in mod.node_warnings]
                return dict(width=percent,bias=bias,source_bend_span=bend,flat_error=error,
                            crossings_theoretical=residual,crossings_measured=residual_actual)
            record(asset+"/width/"+str(percent),width)
        assert qa.snapshot(mesh)==src

    obj.data=models["wall_3m"]
    for axis in ("X","Y","Z"):
        reset()
        settings(axis=axis,margins=(1.15,0.),angle=math.radians(-90),invert=True)
        for name in ("Flat Guide","Prepared Mesh","Sliced Mesh","Bounds"):
            def persistent_preview():
                settings(origin_anchor="Start",anchor_offset=(0.,0.,0.),show_bounds=name=="Bounds")
                ref=preview("Result" if name=="Bounds" else name)
                assert ref["vertices"],"Empty preview"
                for anchor in ("Middle","End","Corner"):
                    settings(origin_anchor=anchor,anchor_offset=(.5,-.25,.125))
                    assert qa.evaluated(obj)==ref,(axis,name,anchor)
                return dict(points=len(ref["vertices"]),faces=len(ref["faces"]))
            record("preview/"+axis+"/"+name,persistent_preview)
    reset()
    settings(origin_anchor="Middle",anchor_offset=(.5,-.25,.125),width=25.,manual=True,preview="Result")
    def reopen():
        baseline=qa.evaluated(obj)
        original=obj.name
        first=mod.name
        other,second=z_bend.generate(obj)
        assert not second["errors"] and len(obj.modifiers)==2 and mod.node_group!=other.node_group
        other.show_viewport=False
        assert qa.evaluated(obj)==baseline,"Creating the second modifier changed the first output"
        with tempfile.TemporaryDirectory() as tmp:
            blend=str(Path(tmp)/"editing.blend")
            bpy.ops.wm.save_as_mainfile(filepath=blend,check_existing=False)
            bpy.ops.wm.open_mainfile(filepath=blend,load_ui=False)
            restored=bpy.data.objects[original]
            old=restored.modifiers[first]
            assert len(restored.modifiers)==2
            assert getattr(old.properties.inputs,ids["origin_anchor"]).value=="Middle"
            assert tuple(getattr(old.properties.inputs,ids["anchor_offset"]).value)==(.5,-.25,.125)
            assert getattr(old.properties.inputs,ids["width"]).value==25.
            assert qa.evaluated(restored)==baseline,"Geometry changed after reopening the scene"
        return dict(modifiers=2,restored_vertices=len(baseline["vertices"]),restored_faces=len(baseline["faces"]))
    record("save_reopen_two_modifiers",reopen)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(build=bpy.app.build_hash.decode(),generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
                                    version=list(bpy.app.version),cases=rows),indent=2)+"\n")
    if any(row["status"]!="PASS" for row in rows):
        raise RuntimeError("Public editing regressions: see JSON")


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))

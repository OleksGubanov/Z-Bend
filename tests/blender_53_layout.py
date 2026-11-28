"""Draw each generated group in the Blender 5.3.0 node editor and measure actual bounds."""
import bpy
from array import array
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import z_bend

OUT = Path(sys.argv[sys.argv.index("--")+1])
OUT.mkdir(parents=True, exist_ok=True)
REPORT = {"version": list(bpy.app.version), "build": bpy.app.build_hash.decode(),
          "generator_sha256": sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(), "groups": []}
state = {}


def save():
    (OUT/"layout.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2)+"\n")


def inside_edge(x, y, box):
    return box[0] < x < box[2] and box[1] < y < box[3]


def inspect(tree):
    boxes={}
    for n in tree.nodes:
        if n.type=="FRAME":
            continue
        if min(n.dimensions)<=0 or n.width<=0:
            raise ValueError("Undrawn node "+n.name)
        scale=n.dimensions.x/n.width
        x,y=n.location_absolute
        boxes[n.name]=(x, y-n.dimensions.y/scale, x+n.width, y)
    overlaps=[]
    columns=defaultdict(list)
    for name,box in boxes.items():
        columns[round(box[0],1)].append((name,box))
    sorted_boxes=sorted(boxes.items(),key=lambda item:item[1][0])
    for i,(name,a) in enumerate(sorted_boxes):
        for other,b in sorted_boxes[i+1:]:
            if b[0]>=a[2]:
                break
            if a[1]<b[3] and b[1]<a[3]:
                overlaps.append([name,other])
    reversed_links=[]
    obstructions=0
    # Blender does not expose per-socket draw locations. This centerline
    # estimate flags long routes for inspection; actual node bounds are measured.
    centers={x: [(name,box) for name,box in column] for x,column in columns.items()}
    for link in tree.links:
        a=boxes[link.from_node.name]; b=boxes[link.to_node.name]
        left,right=a[2],b[0]
        if right<=left:
            reversed_links.append([link.from_node.name,link.to_node.name])
            continue
        y0=(a[1]+a[3])/2; y1=(b[1]+b[3])/2
        for x,others in centers.items():
            if not left<x<right:
                continue
            probe=min(x+80,(x+right)/2)
            t=(probe-left)/(right-left)
            y=y0+(y1-y0)*t*t*(3-2*t)
            if any(inside_edge(probe,y,box) for _,box in others):
                obstructions+=1
                break
    return dict(stage=tree["Z_Bend_stage"],nodes=len(boxes),links=len(tree.links),
                overlaps=len(overlaps),overlap_examples=overlaps[:12],
                backwards=len(reversed_links),backwards_examples=reversed_links[:12],
                estimated_obstructed_links=obstructions)


def capture_editor(path):
    # Read the X display after drawing. The GL back buffer may be blank after a swap.
    capture=shutil.which("import")
    if capture:
        subprocess.run([capture,"-window","root",str(path)],check=True,timeout=10)
    else:
        bpy.ops.screen.screenshot(filepath=str(path))
    image=bpy.data.images.load(str(path),check_existing=False)
    try:
        pixels=array("f",[0.])*len(image.pixels)
        image.pixels.foreach_get(pixels)
        sample=pixels[::4*127]
        if not sample or max(sample)-min(sample)<.04:
            raise ValueError("Blank editor capture: "+path.name)
    finally:
        bpy.data.images.remove(image)


def tick():
    try:
        if not state:
            assert bpy.app.version==(5,3,0)
            obj=bpy.context.view_layer.objects.active
            mod,report=z_bend.generate(obj)
            if report["errors"]:
                raise RuntimeError(report["errors"])
            area=max((a for a in bpy.context.screen.areas if a.type=="VIEW_3D"),key=lambda a:a.width*a.height)
            area.type="NODE_EDITOR";area.ui_type="GeometryNodeTree"
            space=area.spaces.active
            space.pin=True
            region=next(r for r in area.regions if r.type=="WINDOW")
            groups=[mod.node_group]+[g for g in bpy.data.node_groups if g!=mod.node_group and "Z_Bend_stage" in g]
            state.update(area=area,space=space,region=region,groups=groups,index=0,phase="select",retries=0)
            return .25
        i=state["index"]; groups=state["groups"]
        if i==len(groups):
            REPORT["complete"]=True
            save()
            print("ZB_LAYOUT "+json.dumps({k:sum(g[k] for g in REPORT["groups"]) for k in ("nodes","overlaps","backwards","estimated_obstructed_links")}),flush=True)
            bpy.ops.wm.quit_blender()
            return None
        tree=groups[i]; area=state["area"]; space=state["space"]
        with bpy.context.temp_override(area=area,region=state["region"]):
            if state["phase"]=="select":
                space.path.clear();space.path.start(tree)
                area.tag_redraw();state["phase"]="fit"
            elif state["phase"]=="fit":
                bpy.ops.node.view_all()
                area.tag_redraw();state["phase"]="inspect"
            else:
                if space.edit_tree!=tree or any(min(n.dimensions)<=0 for n in tree.nodes):
                    if state["retries"]<6:
                        state["retries"]+=1;area.tag_redraw();return .25
                    raise RuntimeError("Editor could not measure "+tree.name)
                REPORT["groups"].append(inspect(tree));save()
                if tree["Z_Bend_stage"] in {"ROOT","Origin Anchor"}:
                    capture_editor((OUT/(tree["Z_Bend_stage"].replace(" ","-")+".png")).resolve())
                state.update(index=i+1,phase="select",retries=0)
        return .12
    except Exception:
        REPORT["error"]=traceback.format_exc()
        print(REPORT["error"],flush=True)
        save()
        bpy.ops.wm.quit_blender()
        return None


bpy.app.timers.register(tick, first_interval=.5)

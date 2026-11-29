"""Draw each generated group in the Blender 5.3.0 node editor and measure actual bounds."""
import bpy
from collections import defaultdict
from hashlib import sha256
import gpu
import json
import numpy as np
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import z_bend

OUT = Path(sys.argv[sys.argv.index("--")+1])
OUT.mkdir(parents=True, exist_ok=True)
REPORT = {"version": list(bpy.app.version), "build": bpy.app.build_hash.decode(),
          "generator_version":z_bend.TEST_BUILD,
          "generator_sha256": sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(), "groups": []}
state = {}


def save():
    (OUT/"layout.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2)+"\n")


def inside_edge(x, y, box):
    return box[0] < x < box[2] and box[1] < y < box[3]


def inspect(tree):
    boxes={}
    frames={}
    parents={}
    for n in tree.nodes:
        if min(n.dimensions)<=0 or n.width<=0:
            raise ValueError("Undrawn node "+n.name)
        scale=n.dimensions.x/n.width
        x,y=n.location_absolute
        box=(x, y-n.dimensions.y/scale, x+n.width, y)
        if n.type=="FRAME":
            frames[n.name]=box
        else:
            boxes[n.name]=box
            parents[n.name]=n.parent.name if n.parent else None
    def intersects(a,b):
        return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
    frame_collisions=[]
    for title,frame in frames.items():
        for name,box in boxes.items():
            if parents[name]!=title and intersects(frame,box):
                frame_collisions.append([title,name])
        for other,box in frames.items():
            if other>title and intersects(frame,box):
                frame_collisions.append([title,other])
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
    column_pairs=defaultdict(list)
    # Blender does not expose per-socket draw locations. This centerline
    # estimate flags long routes for inspection; actual node bounds are measured.
    centers={x: [(name,box) for name,box in column] for x,column in columns.items()}
    for link in tree.links:
        a=boxes[link.from_node.name]; b=boxes[link.to_node.name]
        left,right=a[2],b[0]
        if right<=left:
            reversed_links.append([link.from_node.name,link.to_node.name])
            continue
        column_pairs[left,right].append((a[1],a[3],b[1],b[3]))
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
    # Different source and target bodies, identical endpoint columns. With
    # monotone forward links, opposite vertical order forces a crossing.
    opposite_order=0
    for pairs in column_pairs.values():
        for j,a in enumerate(pairs):
            for b in pairs[j+1:]:
                if (a[1]<b[0] and b[3]<a[2]) or (b[1]<a[0] and a[3]<b[2]):
                    opposite_order+=1
    return dict(stage=tree["Z_Bend_stage"],nodes=len(boxes),links=len(tree.links),
                opposite_order_link_pairs=opposite_order,
                overlaps=len(overlaps),overlap_examples=overlaps[:12],
                frames=len(frames),frame_collisions=len(frame_collisions),frame_examples=frame_collisions[:12],
                backwards=len(reversed_links),backwards_examples=reversed_links[:12],
                estimated_obstructed_links=obstructions)


def capture_frame():
    # POST_PIXEL runs while the editor's drawing framebuffer is still bound.
    if not state.get("capture") or bpy.context.area != state["area"]:
        return
    if bpy.context.space_data.edit_tree != state["groups"][state["index"]]:
        return
    path=state["capture"]
    try:
        x,y,width,height=gpu.state.viewport_get()
        buffer=gpu.state.active_framebuffer_get().read_color(x,y,width,height,4,0,"FLOAT")
        pixels=np.asarray(buffer).reshape(height,width,4).copy()
        if np.ptp(pixels[::4,::4,:3]) < .04:
            raise ValueError("Blank Node Editor framebuffer")
        pixels[:,:,3]=1.
        image=bpy.data.images.new("Editor frame",width,height,alpha=False)
        try:
            image.pixels.foreach_set(pixels.ravel())
            image.filepath_raw=str(path)
            image.file_format="PNG"
            image.save()
        finally:
            bpy.data.images.remove(image)
        state["capture"]=None
    except Exception as exc:
        state["capture_error"]=str(exc)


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
            REPORT["expected_stages"]=sorted(s["stage"] for s in report["stages"])
            # Both editor sizes draw the entire modifier. Keep the narrow evidence
            # smaller by saving images of representative groups there.
            narrow_images={"ROOT","D01 Effective Setbacks","Map length","D06 D10 Support candidate",
                           "D06 Unsnapped preserved Manual placement","D06 Straight Margins candidate",
                           "D11 Regular source strip edge witness"}
            state["images"]=narrow_images if "--narrow" in sys.argv else set(REPORT["expected_stages"])
            REPORT["editor_region_pixels"]=[region.width,region.height]
            state.update(area=area,space=space,region=region,groups=groups,index=0,phase="select",retries=0)
            state["draw_handle"]=bpy.types.SpaceNodeEditor.draw_handler_add(capture_frame,(),"WINDOW","POST_PIXEL")
            return .25
        i=state["index"]; groups=state["groups"]
        if i==len(groups):
            bpy.types.SpaceNodeEditor.draw_handler_remove(state["draw_handle"],"WINDOW")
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
                if tree["Z_Bend_stage"] in state["images"]:
                    state["capture"]=(OUT/(tree["Z_Bend_stage"].replace(" ","-")+".png")).resolve()
                    state["capture_error"]=None
                area.tag_redraw();state["phase"]="inspect"
            else:
                if space.edit_tree!=tree or any(min(n.dimensions)<=0 for n in tree.nodes):
                    if state["retries"]<6:
                        state["retries"]+=1;area.tag_redraw();return .25
                    raise RuntimeError("Editor could not measure "+tree.name)
                if state.get("capture"):
                    if state["retries"]<6:
                        state["retries"]+=1;area.tag_redraw();return .25
                    REPORT.setdefault("capture_errors",{})[tree["Z_Bend_stage"]]=state.get("capture_error") or "No editor draw callback"
                    state["capture"]=None
                REPORT["groups"].append(inspect(tree));save()
                state.update(index=i+1,phase="select",retries=0)
        return .12
    except Exception:
        REPORT["error"]=traceback.format_exc()
        print(REPORT["error"],flush=True)
        save()
        bpy.ops.wm.quit_blender()
        return None


bpy.app.timers.register(tick, first_interval=.5)

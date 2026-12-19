"""Z-Bend / Guide Mapping (experimental, based on 1.4) — Blender 5.3.x ONLY.

Run Script on an active mesh in Object Mode. Builds a NEW independent GN
modifier; enables it only after graph assembly and link checks succeed.
Python constructs nodes; all geometry computation is in Geometry Nodes.
Guide stations and protected cuts precede final length. Source mesh stays intact.
Graph helpers, D02–D12 geometry, public controls and assembly. See ZBR-01/06/13/14.
Preview replaces the output for viewport, Render and Apply.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict, deque
from dataclasses import dataclass
from math import pi, isclose
from hashlib import sha256
from itertools import product
import json
import time
import traceback

CHECKPOINT = "GUIDE-MAPPING"
VERSION = "Guide Mapping | Draft"
# Historical test harnesses read TEST_BUILD; keep this metadata alias only.
TEST_BUILD = VERSION
# Independent compile-time trials; not public sockets.
OPT21_SHARED_BIRTH = True
OPT21_FACE_WITNESS = True
OPT21_DEFORM_CAPTURE = True
OPT21_LAZY_MESSAGES = True
OPT21_RUNTIME_CLASS = True
OPT21_LAZY_ROOT = True
OPT21_ISOLATED_PREVIEW = True
OPT21_DIRECT_PREVIEW_CHECKS = True
EPS_MERGE = 1e-6
EPS_GUIDE = 1e-5
# Private correspondence only; no weld or geometric drift.
TRI_MATCH_EPS = 1e-5
MIN_ZERO_SPAN = 1e-4
RESERVE = .02
INCOMPLETE = ( "D04 full profile/asymmetric/equal-chord, D05 full dedup/roles, "
              "D06 joint mapping, D07 full cut plan, D08 full native plane/topology/precision, "
              "D09 full deformation, D10 full support acceptance, D11 curved symmetry candidate, n-gons/Alternate unresolved cases, D12 full integration/cleanup, "
              "D13 Bounds visual certification and complete preview acceptance, M10/M11 and V01-V16 acceptance")


@dataclass(frozen=True)
class Param:
    key: str
    panel: str
    label: str
    kind: str
    default: object
    limits: tuple = (None, None)
    entries: tuple = ()
    description: str = ""


def P(key, panel, label, kind, default, limits=(None,None), entries=(), description=""):
    return Param(key,panel,label,kind,default,limits,entries,description)


PANELS = (
    ("Final Position",False), ("Orientation",False), ("Guide Shape",False), ("Thickness Compensation",False), ("Bounds",False),
    ("Mapping",False), ("Freeze",True), ("Straight Margins",True),
    ("Supports",True), ("Topology",False), ("Advanced",True),
)
# Stable IDs, not labels (the two Distance sockets deliberately share a label).
PARAMS = (
    P("selective","","Selective","BOOL",True,description="FACE field: only selected faces are processed."),
    P("invert_selective","","Invert Selective","BOOL",False,description="Process the complement of Selective on faces. The source attribute is not modified."),
    P("origin_anchor","Final Position","Origin Anchor","MENU","Start",entries=("Start","Middle","End","Corner"),
      description="Reference on the original bend guide, before Straight Margins. Middle is halfway along its bend. Corner is the virtual meeting point of the original arms."),
    P("anchor_offset","Final Position","Anchor Offset","VECTOR",(0.,0.,0.),
      description="Final translation along the object's local X, Y and Z. Places the reference anchor at these coordinates."),
    P("axis","Orientation","Bend Axis","MENU","Z",entries=("X","Y","Z"),description="Rotation axis in object-local coordinates. Z bends the X/Y plane."),
    P("invert","Orientation","Invert Bend","BOOL",False,description="Independent reflection along incoming working Length."),
    P("mirror_x","Orientation","Mirror X","BOOL",False),
    P("mirror_y","Orientation","Mirror Y","BOOL",False),
    P("mirror_z","Orientation","Mirror Z","BOOL",False),
    P("thickness_compensation","Thickness Compensation","Main","PERCENT",100.,(0.,100.),
      description="0%: identical translated fillets (Uniform Fillet). 100%: constant offset of each guide segment (Offset Bend). Intermediate values blend both section bases; not an exact thickness guarantee for arbitrary profiles."),
    P("angle","Guide Shape","Angle","ANGLE",pi/2,(-pi,pi),description="Signed angle, ±180° inclusive; |Angle| > 120° not recommended."),
    P("length","Guide Shape","Length Before/After","PAIR",(1.5,0.),(0.,None),description="Second value 0 inherits first; measured from virtual Corner."),
    P("size_mode","Guide Shape","Size Mode","MENU","Setback",entries=("Setback","Radius","Straight Length")),
    P("setback","Guide Shape","Setback","PAIR",(.5,0.),(0.,None)),
    P("radius","Guide Shape","Radius","PAIR",(.5,0.),(0.,None)),
    P("straight_length","Guide Shape","Straight Length","PAIR",(1.,0.),(0.,None)),
    P("profile","Guide Shape","Profile","FLOAT",.5,(-1.,1.)),
    P("segments","Guide Shape","Segments","INT",8,(1,None)),
    P("optimize","Guide Shape","Optimize Cuts","BOOL",True),
    P("curve_depth","Guide Shape","Curve Depth","DIST",0.),
    P("bounds_mode","Bounds","Bounds Mode","MENU","Auto",entries=("Auto","Custom")),
    P("bounds_min","Bounds","Min","VECTOR",(0.,-.5,0.),description="Lower corner in working coordinates after Mirror and Bend Axis."),
    P("bounds_max","Bounds","Max","VECTOR",(4.,.5,1.),description="Upper corner in working coordinates after Mirror and Bend Axis."),
    P("show_bounds","Bounds","Show Bounds","BOOL",False,description="Viewport setup: original incoming mesh and the active bounds wire. Turn off before Apply."),
    P("length_mode","Mapping","Length Mode","MENU","Fit Guide",entries=("Fit Guide","Original Length","Custom Length","Custom on Guide"),
      description="Custom on Guide uses Cut Length on the unchanged guide. Custom Length also allows a separate final resize."),
    P("cut_length","Mapping","Cut Length","DIST",0.,(0.,None),description="Occupied guide length for cutting. Zero uses source length and keeps the 1.4 automatic transit fit."),
    P("custom_length","Mapping","Final Length","DIST",4.,(0.,None),description="Custom Length only. Total path length after cutting, including Freeze. Zero follows Cut Length. With Cut Length > 0 all cuts stay fixed."),
    P("alignment","Mapping","Guide Alignment","MENU","Guide Start",entries=("Guide Start","Bend Start","Bend Middle","Bend End","Guide End")),
    P("placement","Mapping","Placement Offset","DIST",0.),
    P("manual","Mapping","Manual Mapping","BOOL",False),
    P("width","Mapping","Bend Width","PERCENT",0.,(-100.,100.),description="Relative correction of automatic bend width. UI drag range -100% to +100%; larger values are not clamped in the graph."),
    P("bias","Mapping","Allocation Bias","FLOAT",0.,(-1.,1.)),
    P("freeze","Freeze","Distance","PAIR",(0.,0.),(0.,None),description="Independent sides; second 0 is inactive."),
    P("snap_freeze","Freeze","Snap Freeze","BOOL",False),
    P("margins","Straight Margins","Distance","PAIR",(0.,0.),(0.,None),description="Minimum straight reference shoulder length from its outer endpoint. Zero disables that side. The 0.02 input allowance applies only to conflicting positive pairs; Snap may change the effective boundary. Within 0.0001 units before a corner, share that cut until passing it."),
    P("snap_margins","Straight Margins","Snap Straights","BOOL",False),
    P("support_start","Supports","Start","BOOL",False),
    P("support_end","Supports","End","BOOL",False),
    P("support_gap","Supports","Gap","PAIR",(.02,0.),(0.,None),description="Second value 0 inherits first; toggles independent."),
    P("support_placement","Supports","Placement","MENU","Planar",entries=("Planar","Follow Profile")),
    P("cleanup_cuts","Topology","Cleanup Cut Vertices","BOOL",True,description="Remove redundant collinear vertices created by Z-Bend cuts before triangulation. Preserve input vertices, input-edge intersections and protected topology. Disable to retain the uncleaned cut topology."),
    P("triangulate","Topology","Triangulate","BOOL",False),
    P("tri_method","Topology","Method","MENU","Symmetric",entries=("Beauty","Symmetric","Symmetric Alternate")),
    P("snap_rule","Advanced","Snap Rule","MENU","Nearest",entries=("Previous","Nearest","Next")),
    P("preview","Advanced","Preview","MENU","Result",entries=("Result","Bent Guide","Flat Guide","Prepared Mesh","Sliced Mesh","Slicing Cutters"),description="Preview replaces Result, including Render/Apply."),
    P("only_selective","Advanced","Only Selective","BOOL",False,description="Hide the unchanged bypass in the selected Preview, including Result. Affects Render/Apply; invalid-stage recovery and Show Bounds are unchanged."),
    P("point_size","Advanced","Point Size","DIST",.025,(0.,None)),
    P("realize","Advanced","Realize Instances","BOOL",False),
    P("thickness_start","Thickness Compensation","Start","PERCENT",100.,(0.,100.),description="Compensation from the mapped start up to the nearer Start Cut."),
    P("thickness_end","Thickness Compensation","End","PERCENT",100.,(0.,100.),description="Compensation from the mapped end up to the nearer End Cut."),
    P("thickness_start_cuts","Thickness Compensation","Start Transit","PAIR",(0.,0.),(0.,None),description="Two distances from the start, in either order. Constrained between Freeze and the arc. Equal values disable this transit."),
    P("thickness_start_scale","Thickness Compensation","Start Scale","PERCENT",100.,(50.,150.),description="Source span before bending, measured from the start. Drag from 50% to 150% or type another positive percentage. 100% keeps the original width."),
    P("thickness_end_cuts","Thickness Compensation","End Transit","PAIR",(0.,0.),(0.,None),description="Two distances from the end, in either order. Constrained between Freeze and the arc. Equal values disable this transit."),
    P("thickness_start_pivot","Thickness Compensation","Start Pivot","FLOAT",.5,(0.,1.),description="0 holds the outer cut, 1 holds the cut towards the bend. Boundary contacts stay fixed."),
    P("thickness_start_angles","Thickness Compensation","Start Cut Angle","ANGLES",(0.,0.),(-pi/2+.001,pi/2-.001),description="X and Y rotate their corresponding cuts around the guide. Boundary contacts stay square."),
    P("thickness_end_scale","Thickness Compensation","End Scale","PERCENT",100.,(50.,150.),description="Source span before bending, measured from the end. Drag from 50% to 150% or type another positive percentage. 100% keeps the original width."),
    P("thickness_end_pivot","Thickness Compensation","End Pivot","FLOAT",.5,(0.,1.),description="0 holds the outer cut, 1 holds the cut towards the bend. Boundary contacts stay fixed."),
    P("thickness_end_angles","Thickness Compensation","End Cut Angle","ANGLES",(0.,0.),(-pi/2+.001,pi/2-.001),description="X and Y rotate their corresponding cuts around the guide. Boundary contacts stay square."),
    P("transit_mode","Thickness Compensation","Transit Mode","MENU","Automatic",entries=("Automatic","Manual"),description="Automatic fits the free cut angle and scale to the local profile and bent lengths. Manual uses independent distances and angles in Thickness Compensation > Manual Transit."),
    P("transit_symmetric","Thickness Compensation","Symmetric","BOOL",True,description="Use the same Position for both arms. Angle and scale are fitted independently to each arm."),
    P("transit_position","Thickness Compensation","Position","PERCENT",57.4,(0.,100.),description="Free cut on the start arm or both arms. 0 disables this transition. 100 reaches the arc."),
    P("transit_end_position","Thickness Compensation","End Position","PERCENT",57.4,(0.,100.),description="Independent end cut when Symmetric is off. Measured from the end Freeze to the arc."),
)
AUTO_TRANSIT_KEYS=("transit_mode","transit_symmetric","transit_position","transit_end_position")
THICKNESS_ZONE_KEYS=tuple(p.key for p in PARAMS if p.panel=="Thickness Compensation" and p.key!="thickness_compensation")
INHERITED = frozenset(("length","setback","radius","straight_length","support_gap"))
INDEPENDENT = frozenset(("freeze","margins","thickness_start_cuts","thickness_end_cuts"))
TYPES = dict(BOOL="NodeSocketBool", MENU="NodeSocketMenu", ANGLE="NodeSocketFloatAngle",
             ANGLES="NodeSocketVectorEuler", PAIR="NodeSocketVectorTranslation2D", VECTOR="NodeSocketVectorTranslation",
             FLOAT="NodeSocketFloat", INT="NodeSocketInt", DIST="NodeSocketFloatDistance",
             PERCENT="NodeSocketFloatPercentage", GEO="NodeSocketGeometry", BUNDLE="NodeSocketBundle")
# Blender 5.3 interface.new_socket accepts only base socket types. The
# effective subtype/dimensions must be set on the new interface item.
BASE_TYPES = {**TYPES, "ANGLES":"NodeSocketVector", "STRING":"NodeSocketString", "ANGLE":"NodeSocketFloat","DIST":"NodeSocketFloat",
              "PERCENT":"NodeSocketFloat","PAIR":"NodeSocketVector","VECTOR":"NodeSocketVector"}
SUBTYPES = {"ANGLES":"EULER","ANGLE":"ANGLE","DIST":"DISTANCE","PERCENT":"PERCENTAGE","PAIR":"TRANSLATION","VECTOR":"TRANSLATION"}
BY_KEY = {p.key:p for p in PARAMS}

# These named items travel together between stages. The native bundle keeps
# geometry and its validity from different mapping choices from being mixed.
MAP_ITEMS=(("knots","Knots","GEOMETRY"),("stations","Stations","GEOMETRY"),("valid","Valid","BOOLEAN"))
CUT_CHECKS=tuple((key,label,"BOOLEAN") for key,label in (
    ("sections","Sections"),("stations","Support stations"),("flat","Flat guide"),
    ("slicing","Slices"),("bend","Bend"),("planar","Planar supports")))


class BuildError(RuntimeError):
    pass


def require_target(bpy):
    if tuple(bpy.app.version[:2]) != (5,3):
        raise BuildError("Z-Bend requires Blender 5.3.x; no generation performed")


def socket(sockets, name, identifier=False, kind=None):
    items = [s for s in sockets if s.enabled and
             (s.identifier if identifier else s.name)==name and
             (kind is None or s.bl_idname==kind)]
    if len(items)!=1:
        raise BuildError(f"socket {name!r}/{kind} not unique: "
                         f"{[(s.name,s.identifier,s.bl_idname) for s in sockets if s.enabled]}")
    return items[0]


ROOT_LABELS = {
    "D02 Selective": "Select faces", "D03 Prepare": "Prepare mesh",
    "D01 Effective Setbacks": "Bend size", "D04 D05 Unified guide candidate": "Build guide",
    "D06 Straight Margins": "Straight margins", "D06 Preliminary automatic mapping": "Auto mapping",
    "D06 unsnapped preserved Manual": "Manual mapping", "D06 Fit Snap Freeze Manual": "Snap to guide",
    "D06 Exterior joint Snap": "Snap fixed length", "D06 D10 Requested selected pipeline": "Cut and bend",
    "D11 Actual mapping reflection context": "Reflection plane", "D11 Requested topology": "Triangulate",
    "D12 Restore selected and preserve bypass": "Restore and join",
    "Bounds setup or normal output": "Result and messages",
    "D13 Bounds setup on incoming source": "Show bounds", "D13 Requested preview": "Preview",
}


def display_stage(name):
    words = name.split()
    while words and len(words[0]) == 3 and words[0][0] == "D" and words[0][1:].isdigit():
        words.pop(0)
    if words and words[-1].lower() in {"candidate", "witness"}:
        words.pop()
    return " ".join(words) or name


def layout_columns(names, edges):
    """Layer the completed dependency graph, then order neighbors in both directions."""
    incoming = {name: {} for name in names}
    outgoing = {name: {} for name in names}
    for source, target in edges:
        incoming[target][source] = None
        outgoing[source][target] = None
    pending = {name: len(parents) for name, parents in incoming.items()}
    ready = deque(name for name in names if not pending[name])
    depth = dict.fromkeys(names, 0)
    ordered = []
    while ready:
        source = ready.popleft()
        ordered.append(source)
        for target in outgoing[source]:
            depth[target] = max(depth[target], depth[source] + 1)
            pending[target] -= 1
            if pending[target] == 0:
                ready.append(target)
    if len(ordered) != len(names):
        raise BuildError("A dependency cycle prevents node layout")
    # Move slack toward the side with fewer wires. A chain that starts with
    # one parameter can now stay close to the stage that consumes it.
    for sweep in (reversed(ordered), ordered, reversed(ordered)):
        for name in sweep:
            parents, children = incoming[name], outgoing[name]
            if children:
                if len(children) >= len(parents):
                    depth[name] = min(depth[child] for child in children) - 1
                else:
                    depth[name] = max(depth[parent] for parent in parents) + 1
    columns = [[] for _ in range(max(depth.values(), default=0) + 1)]
    for name in names:
        columns[depth[name]].append(name)
    ranks = {}
    def rank(column):
        for index, name in enumerate(column):
            ranks[name] = (index + .5) / len(column)
    for column in columns:
        rank(column)
    for layers, neighbors in ((columns, incoming), (reversed(columns), outgoing), (columns, incoming)):
        for column in layers:
            def position(name):
                others = neighbors[name]
                return sum(ranks[n] for n in others) / len(others) if others else ranks[name]
            column.sort(key=position)
            rank(column)
    return columns, depth


def layout_centers(columns, depth, heights, edges):
    """Align linked node centers while preserving order and space for every socket."""
    centers = {}
    upstream = {name: {} for name in depth}
    downstream = {name: {} for name in depth}
    for a, b in edges:
        upstream[b][a] = None
        downstream[a][b] = None
    for column in columns:
        start = -sum(heights[name] + 64 for name in column) / 2
        for name in column:
            centers[name] = start + heights[name] / 2
            start += heights[name] + 64
    for _ in range(3):
        for layers, first, second in ((columns, upstream, downstream), (reversed(columns), downstream, upstream)):
            for column in layers:
                offsets = []
                blocks = []
                start = 0
                for name in column:
                    offset = start + heights[name] / 2
                    start += heights[name] + 64
                    offsets.append(offset)
                    total = centers[name] * .6
                    weights = .6
                    for neighbors, priority in ((first[name], 2), (second[name], 1)):
                        for other in neighbors:
                            weight = priority / abs(depth[name] - depth[other])
                            total += centers[other] * weight
                            weights += weight
                    # Pool adjacent nodes whose preferred positions overlap.
                    blocks.append((1, total / weights - offset))
                    while len(blocks) > 1 and blocks[-2][1] > blocks[-1][1]:
                        right, y1 = blocks.pop()
                        left, y0 = blocks.pop()
                        blocks.append((left + right, (left * y0 + right * y1) / (left + right)))
                baselines = (y for count, y in blocks for _ in range(count))
                for name, offset, baseline in zip(column, offsets, baselines):
                    centers[name] = baseline + offset
    return centers


def order_frame_lanes(lanes, depth, edges):
    """Reduce crossed links by swapping adjacent nodes inside a frame and column."""
    rank = {name: (lane, row) for lane, bands in enumerate(lanes.values())
            for band in bands for row, name in enumerate(band)}
    peers = {name: {} for name in rank}
    for source, target in edges:
        peers[source].setdefault(("to", depth[target]), []).append(target)
        peers[target].setdefault(("from", depth[source]), []).append(source)

    def crossings_removed(upper, lower):
        gain = 0
        for layer, first in peers[upper].items():
            for a, b in product(first, peers[lower].get(layer, ())):
                gain += (rank[a] > rank[b]) - (rank[a] < rank[b])
        return gain

    for sweep in range(6):
        moved = False
        for bands in lanes.values():
            for band in bands:
                pairs = range(len(band) - 1)
                for j in (reversed(pairs) if sweep % 2 else pairs):
                    upper, lower = band[j:j+2]
                    if crossings_removed(upper, lower) > 0:
                        band[j], band[j+1] = lower, upper
                        rank[upper], rank[lower] = rank[lower], rank[upper]
                        moved = True
        if not moved:
            break


def fit_wire_column(names, wires, initial, sizes, bodies, limits):
    """Fit an ordered column around passing wires, keeping room for every node."""
    # Try small shifts on both sides of the original position. Dynamic programming
    # lets adjacent nodes slide together without moving them through one another.
    history = []
    previous = []
    for index, name in enumerate(names):
        original = initial[name]
        low, high = limits
        options = [original + step * 48 for step in range(-5, 6)
                   if low - .01 <= original + step * 48 <= high - sizes[name] + .01]
        row = []
        cursor = 0
        best = None
        for top in options:
            if index:
                while cursor < len(previous) and previous[cursor][0] + sizes[names[index-1]] + 48 <= top + .01:
                    if best is None or previous[cursor][1] < previous[best][1]:
                        best = cursor
                    cursor += 1
                if best is None:
                    continue
            hits = bisect_right(wires, top + bodies[name] + 10) - bisect_left(wires, top - 10)
            cost = hits + abs(top - original) / 640
            row.append((top, cost + (previous[best][1] if index else 0), best))
        history.append(row)
        previous = row
    choice = min(range(len(previous)), key=lambda j: previous[j][1])
    fitted = {}
    for name, row in zip(reversed(names), reversed(history)):
        fitted[name], _, choice = row[choice]
    return fitted


def clear_wire_lanes(columns, depth, sizes, widths, parents, edges, initial):
    """Slide bodies around long Blender links. All coordinates here run top to bottom."""
    # Final drawn dimensions depend on Blender's UI. Full socket estimates reserve
    # space; the smaller rectangles approximate the visible bodies for wire routing.
    bodies = {name: size * .68 for name, size in sizes.items()}
    lanes = []
    extents = {}
    for column in columns:
        bands = defaultdict(list)
        for name in sorted(column, key=initial.__getitem__):
            owner = parents.get(name)
            bands[owner].append(name)
            top, bottom = initial[name], initial[name] + sizes[name]
            lo, hi = extents.get(owner, (top, bottom))
            extents[owner] = min(lo, top), max(hi, bottom)
        lanes.append(bands)
    if len(extents) == 1 and None in extents:
        lo, hi = extents[None]
        extra = min(144., (hi-lo)*.05)
        if all(len(column) <= 1 for column in columns):
            # A straight row has no second lane. Allow a long wire to pass
            # above or below its intermediate node even in a four-node group.
            extra = max(extra, min(192., max(sizes.values())/2))
        extents[None] = lo-extra, hi+extra

    passing = [[] for _ in columns]
    for number, (source, target) in enumerate(edges):
        left = 345*depth[source] + widths[source]
        right = 345*depth[target]
        for col in range(depth[source]+1, depth[target]):
            x = 345*col
            t = (min(x+80, (x+right)/2)-left)/(right-left)
            passing[col].append((number, source, target, t*t*(3-2*t)))

    def intersections(col, tops):
        for number, source, target, factor in passing[col]:
            a = tops[source] + bodies[source]/2
            b = tops[target] + bodies[target]/2
            yield number, a + (b-a)*factor

    def blocked(tops):
        hits = set()
        for col, column in enumerate(columns):
            ordered = sorted(column, key=tops.__getitem__)
            starts = [tops[n] for n in ordered]
            ends = [tops[n]+bodies[n] for n in ordered]
            for number, y in intersections(col, tops):
                i = bisect_left(starts, y)-1
                if i >= 0 and y < ends[i]:
                    hits.add(number)
        return len(hits)

    best = initial
    before = score = blocked(initial)
    if before:
        current = dict(initial)
        for sweep in range(4):
            for col in (reversed(range(len(columns))) if sweep % 2 else range(len(columns))):
                if passing[col]:
                    wires = sorted(y for _, y in intersections(col, current))
                    for owner, names in lanes[col].items():
                        current.update(fit_wire_column(names, wires, initial, sizes, bodies, extents[owner]))
            trial = blocked(current)
            if trial < score:
                best, score = dict(current), trial
    return best, before, score


class Graph:
    """Strict node builder with stable logical endpoints and editor-only layout."""
    def __init__(self, bpy, name, stage):
        self.bpy=bpy
        self.tree=bpy.data.node_groups.new("Z-Bend | "+display_stage(stage) if name.startswith("Z-Bend | ") and stage!="ROOT" else name,"GeometryNodeTree")
        self.tree["Z_Bend_stage"]=stage
        self.nodes={}
        self.routes=[]
        self.io={}
        self.io_kind={}
        self.depth={}
        self.localized_inputs=False
        self.frame_members={}
        self.frames={}

    def interface(self,key,label,kind,direction="INPUT",default=None,panel=None,limits=(None,None),description="",field=False):
        if key in self.io:raise BuildError(f"{self.tree.name}: duplicate logical interface key {key}")
        params=dict(name=label,in_out=direction,socket_type=BASE_TYPES[kind],description=description)
        if panel is not None:params["parent"]=panel
        s=self.tree.interface.new_socket(**params)
        uid=s.identifier
        def current():
            return next(item for item in self.tree.interface.items_tree
                        if item.item_type=="SOCKET" and item.identifier==uid)
        if kind in ("PAIR","ANGLES"):
            s.dimensions=2
            s=current()
            if s.dimensions!=2:raise BuildError("native 2D vector dimensions unavailable")
        if kind in SUBTYPES:
            s.subtype=SUBTYPES[kind]
            s=current()
            if s.subtype!=SUBTYPES[kind]:raise BuildError(f"{key}: incorrect socket subtype")
        if direction=="INPUT" and kind not in ("MENU","GEO","BUNDLE"):
            lo,hi=limits
            if lo is not None:s.min_value=lo
            if hi is not None:s.max_value=hi
            if default is not None:s.default_value=default
            # Selective remains a field; other UI inputs are uniform values.
            if not field:s.force_non_field=True
        self.io[key]=s
        self.io_kind[key]=kind
        return s

    def node(self,key,typ,**properties):
        if key in self.nodes:raise BuildError(f"duplicate node ID {key}")
        n=self.tree.nodes.new(typ)
        # Blender stores node names in a bounded UTF-8 buffer. Preserve the
        # full logical key, but give long names a stable distinct physical
        # ID, rather than letting Blender silently truncate it. Layout depth
        # and routes use the actual read-back physical name.
        raw=key.encode("utf-8")
        physical=key if len(raw)<=63 else raw[:46].decode("utf-8",errors="ignore")+"_"+sha256(raw).hexdigest()[:16]
        n.name=physical
        n.label=ROOT_LABELS.get(key,key.replace("_"," ")) if self.tree["Z_Bend_stage"]=="ROOT" else key.replace("_"," ")
        for k,v in properties.items():
            setattr(n,k,v)
            if getattr(n,k)!=v:raise BuildError(f"{key}: {k} not set")
        self.nodes[key]=n;self.depth[n.name]=0
        return n

    def ins(self,n,key):return socket(n.inputs,self.io[key].identifier,True)
    def outs(self,n,key):return socket(n.outputs,self.io[key].identifier,True)

    def put(self,target,value):
        if isinstance(value,self.bpy.types.NodeSocket):
            if not value.is_output or target.is_output:raise BuildError("incorrect link directions")
            self.tree.links.new(value,target)
            self.routes.append((value.node.name,value.identifier,target.node.name,target.identifier))
        else:target.default_value=value

    def wire(self,n,**fields):
        for k,v in fields.items():self.put(socket(n.inputs,k.replace("_"," ")),v)
        return n

    def output(self,n,name="Geometry"):return socket(n.outputs,name)
    def inputs(self):return self.node("Group Input","NodeGroupInput")
    def outputs(self):return self.node("Group Output","NodeGroupOutput")

    def math(self,key,op,a,b=None):
        n=self.node(key,"ShaderNodeMath",operation=op)
        self.put(n.inputs[0],a)
        if b is not None:self.put(n.inputs[1],b)
        return n.outputs[0]

    def boolean(self,key,op,a,b=None):
        n=self.node(key,"FunctionNodeBooleanMath",operation=op)
        self.put(n.inputs[0],a)
        if b is not None:self.put(n.inputs[1],b)
        return n.outputs[0]

    def compare(self,key,op,a,b,kind="FLOAT"):
        n=self.node(key,"FunctionNodeCompare",data_type=kind,operation=op)
        socktype="NodeSocketInt" if kind=="INT" else "NodeSocketFloat"
        self.put(socket(n.inputs,"A",kind=socktype),a);self.put(socket(n.inputs,"B",kind=socktype),b)
        if op in ("EQUAL","NOT_EQUAL") and kind=="FLOAT":socket(n.inputs,"Epsilon").default_value=0.
        return self.output(n,"Result")

    def switch(self,key,kind,condition,no,yes):
        n=self.node(key,"GeometryNodeSwitch",input_type=kind)
        self.wire(n,**{"Switch":condition,"True":yes})
        if no is not None:
            self.put(socket(n.inputs,"False"),no)
        return self.output(n,"Output")

    def pack(self,key,items,values):
        node=self.node(key,"NodeCombineBundle")
        for name,label,kind in items:
            node.bundle_items.new(kind,label)
            self.put(socket(node.inputs,label),values[name])
        return self.output(node,"Bundle")

    def unpack(self,key,items,bundle):
        node=self.node(key,"NodeSeparateBundle")
        for name,label,kind in items:
            node.bundle_items.new(kind,label)
        self.wire(node,Bundle=bundle)
        return {name:self.output(node,label) for name,label,_ in items}

    def select_menu(self,key,menu,param):
        n=self.node("Decode "+key,"GeometryNodeMenuSwitch",data_type="INT")
        n.label=param.label
        n.enum_items.clear()
        for label in param.entries:n.enum_items.new(label)
        self.put(socket(n.inputs,"Menu"),menu)
        for idx,label in enumerate(param.entries):socket(n.inputs,label).default_value=idx
        # The connected node defines the menu items. Never silently substitute an integer UI.
        self.io[key].default_value=param.default
        return self.output(n,"Output")

    def xyz(self,key,v):
        n=self.node(key,"ShaderNodeSeparateXYZ");self.put(n.inputs[0],v)
        return tuple(socket(n.outputs,k) for k in ("X","Y","Z"))

    def combine(self,key,x,y,z=0.):
        n=self.node(key,"ShaderNodeCombineXYZ");self.wire(n,X=x,Y=y,Z=z)
        return n.outputs[0]

    def vector_math(self,key,op,a,b):
        n=self.node(key,"ShaderNodeVectorMath",operation=op)
        self.put(n.inputs[0],a);self.put(n.inputs[1],b)
        return self.output(n,"Vector")

    def set_position(self,key,mesh,pos):
        n=self.node(key,"GeometryNodeSetPosition")
        return self.output(self.wire(n,Geometry=mesh,Position=pos))

    def join(self,key,*geometries):
        n=self.node(key,"GeometryNodeJoinGeometry")
        for v in geometries:self.put(socket(n.inputs,"Geometry"),v)
        return self.output(n)

    def delete(self,key,geo,domain,mode,selection):
        n=self.node(key,"GeometryNodeDeleteGeometry",domain=domain,mode=mode)
        return self.output(self.wire(n,Geometry=geo,Selection=selection))

    def call(self,key,child,**values):
        n=self.node(key,"GeometryNodeGroup");n.node_tree=child.tree
        for k,v in values.items():self.put(socket(n.inputs,child.io[k].identifier,True),v)
        return {k:socket(n.outputs,s.identifier,True) for k,s in child.io.items() if s.in_out=="OUTPUT"}

    def localize_inputs(self, depth):
        """Repeat parameter sockets near distant consumers without changing multi-input order."""
        if self.localized_inputs:
            return False
        self.localized_inputs=True
        copies={}
        routes={}
        for link in list(self.tree.links):
            source, target=link.from_node, link.to_node
            if source.bl_idname!="NodeGroupInput" or link.to_socket.is_multi_input:
                continue
            band=(depth[target.name]-depth[source.name]-1)//8
            if band<1:
                continue
            key=(source.name,band)
            if key not in copies:
                copy=self.node(source.name+" · "+str(band+1),"NodeGroupInput")
                copy.label="Inputs" if source.name=="Group Input" else source.label
                copies[key]=copy
            old=(source.name,link.from_socket.identifier,target.name,link.to_socket.identifier)
            output=socket(copies[key].outputs,old[1],True)
            destination=link.to_socket
            self.tree.links.remove(link)
            self.tree.links.new(output,destination)
            routes[old]=(copies[key].name,old[1],old[2],old[3])
        if routes:
            self.routes=[routes.get(route,route) for route in self.routes]
        return bool(routes)

    def frame_since(self,title,first):
        """Mark a coherent block as it is built, including its helper operations."""
        self.frame_members[title]=[node.name for node in list(self.nodes.values())[first:]]

    def place_frames(self, columns, sizes, centers, edges):
        """Give each named computation a horizontal lane, keeping dependency columns."""
        owner={n:title for title,names in self.frame_members.items() for n in names}
        by_name={n.name:n for n in self.nodes.values()}
        neighbors={}
        for source,target in edges:
            if by_name[source].bl_idname=="NodeGroupInput":
                neighbors.setdefault(source,set()).add(owner.get(target))
        for source,titles in neighbors.items():
            if len(titles)==1:
                owner[source]=next(iter(titles))
        # Size the lane for its densest column. Parent and independent nodes
        # are positioned in the same units before Blender fits its frames.
        lanes={title:[sorted((name for name in col if owner.get(name)==title),key=centers.__getitem__)
                      for col in columns] for title in (None,*self.frame_members)}
        order_frame_lanes(lanes,self.depth,edges)
        top=0.
        tops={}
        for title,bands in lanes.items():
            if not any(bands):
                continue
            heights=[sum(sizes[n]+64 for n in band) for band in bands]
            middle=top-max(heights)/2
            frame=None
            if title is not None:
                frame=self.frames.get(title)
                if frame is None:
                    frame=self.frames[title]=self.tree.nodes.new("NodeFrame")
                    frame.name=frame.label=title
                    frame.label_size=24
                    frame.shrink=True
                    frame.select=False
                frame.location=(0.,0.)
            for band,height in zip(bands,heights):
                y=middle+height/2
                for name in band:
                    node=by_name[name]
                    node.parent=frame
                    tops[name]=-y
                    y-=sizes[name]+64
            top-=max(heights)+200
        return tops,owner

    def finish(self):
        by_name={node.name:node for node in self.nodes.values()}
        zones=[(n.name,n.paired_output.name) for n in by_name.values()
               if n.bl_idname=="GeometryNodeRepeatInput" and n.paired_output]
        edges=[(source,target) for source,_,target,_ in self.routes]+zones
        columns,self.depth=layout_columns(list(by_name),edges)
        if self.localize_inputs(self.depth):
            by_name={node.name:node for node in self.nodes.values()}
            edges=[(source,target) for source,_,target,_ in self.routes]+zones
            columns,self.depth=layout_columns(list(by_name),edges)
        sizes={}
        widths={}
        for node in by_name.values():
            if node.bl_idname in {"NodeGroupInput","GeometryNodeGroup","NodeSeparateBundle"}:
                for out in node.outputs:
                    if out.bl_idname!="NodeSocketVirtual":
                        out.hide=not out.is_linked
            inputs=[s for s in node.inputs if s.enabled and not s.hide and s.bl_idname!="NodeSocketVirtual"]
            outputs=[s for s in node.outputs if s.enabled and not s.hide and s.bl_idname!="NodeSocketVirtual"]
            controls=sum(1 for s in inputs if s.type in {"VECTOR","ROTATION"} and not s.is_linked and not s.hide_value)
            # RNA dimensions are filled by drawing. Reserve space before the first draw.
            sizes[node.name]=116+25*(len(inputs)+len(outputs))+66*controls
            widths[node.name]=245 if node.bl_idname in {"GeometryNodeGroup","NodeGroupInput"} else 200
            node.width=widths[node.name]
        if not self.frame_members:
            order_frame_lanes({None:columns},self.depth,edges)
        centers=layout_centers(columns,self.depth,sizes,edges)
        if self.frame_members:
            tops,parents=self.place_frames(columns,sizes,centers,edges)
        else:
            tops={name:centers[name]-size/2 for name,size in sizes.items()}
            parents={}
        wire_edges=[(source,target) for source,_,target,_ in self.routes]
        placed,before,after=clear_wire_lanes(columns,self.depth,sizes,widths,parents,wire_edges,tops)
        for name,top in placed.items():
            node=by_name[name]
            node.location=(345*self.depth[name],-top)
            node.select=False
        invalid=[(l.from_node.name,l.to_node.name) for l in self.tree.links if not l.is_valid]
        if invalid:raise BuildError(f"{self.tree.name}: invalid logical links {invalid}")
        if len(self.routes)!=len(self.tree.links):raise BuildError(f"{self.tree.name}: logical/physical mismatch")
        return dict(stage=self.tree["Z_Bend_stage"],nodes=len(self.nodes),
                    links=len(self.routes),frames=len(self.frames),columns=len(columns),layout="ordered columns and wire clearance",
                    estimated_blocked_before=before,estimated_blocked_after=after)


def stage(bpy,name,inputs,outputs):
    g=Graph(bpy,"Z-Bend | "+name,name)
    for key,label,kind in inputs:g.interface(key,label,kind,field=(key=="mask"))
    for key,label,kind in outputs:g.interface(key,label,kind,"OUTPUT")
    i=g.inputs();o=g.outputs()
    return g,{key:g.outs(i,key) for key,_,_ in inputs},o


def build_selective(bpy):
    """D02 candidate. Explicit separation of mesh from all other components."""
    g,i,o=stage(bpy,"D02 Selective",(("geo","Geometry","GEO"),("mask","Selective","BOOL"),("realize","Realize Instances","BOOL")),
                (("selected","Selected","GEO"),("bypass","Bypass","GEO"),("has_faces","Has selected faces","BOOL")))
    real=g.node("Realize when requested","GeometryNodeRealizeInstances")
    g.wire(real,Geometry=i["geo"])
    src=g.switch("Optional Realize","GEOMETRY",i["realize"],i["geo"],g.output(real))
    comp=g.node("Separate Components","GeometryNodeSeparateComponents");g.wire(comp,Geometry=src)
    mesh=g.output(comp,"Mesh")
    # Mesh with faces only: drop loose edges first (keep points), then loose points.
    edge=g.node("Edge Face Count","GeometryNodeInputMeshEdgeNeighbors")
    loose_edges=g.compare("Loose edges","EQUAL",g.output(edge,"Face Count"),0,"INT")
    surface=g.delete("Remove loose edges from surface",mesh,"EDGE","EDGE_FACE",loose_edges)
    vertex=g.node("Vertex Face Count","GeometryNodeInputMeshVertexNeighbors")
    loose_points=g.compare("No adjacent faces","EQUAL",g.output(vertex,"Face Count"),0,"INT")
    surface=g.delete("Remove loose vertices from surface",surface,"POINT","ALL",loose_points)
    # Preserve bypass as one mesh, including loose edges attached to FALSE
    # faces. Native FACE/ALL deletion erased the loose complement in 5.3 CI.
    # Capture source incidence anonymously BEFORE deleting any faces/edges.
    def capture(key,geo,domain,field):
        n=g.node(key,"GeometryNodeCaptureAttribute",domain=domain)
        n.capture_items.clear()
        n.capture_items.new("INT","Source incidence")
        g.wire(n,Geometry=geo)
        g.put(socket(n.inputs,"Source incidence"),field)
        return g.output(n),g.output(n,"Source incidence")
    captured,original_face_count=capture("Capture original edge incidence",mesh,"EDGE",g.output(edge,"Face Count"))
    captured,original_degree=capture("Capture original vertex incidence",captured,"POINT",g.output(vertex,"Vertex Count"))
    keep_false=g.delete("Remove selected faces only",captured,"FACE","ONLY_FACE",i["mask"])
    dead_edge=g.boolean("Former face edges now unused","AND",
        g.compare("Originally attached to a face","GREATER_THAN",original_face_count,0,"INT"),
        g.compare("No remaining adjacent faces","EQUAL",g.output(edge,"Face Count"),0,"INT"))
    keep_false=g.delete("Remove selected-only surface edges",keep_false,"EDGE","EDGE_FACE",dead_edge)
    dead_point=g.boolean("Former surface points now unused","AND",
        g.compare("Originally attached to an edge","GREATER_THAN",original_degree,0,"INT"),
        g.compare("No remaining adjacent vertices","EQUAL",g.output(vertex,"Vertex Count"),0,"INT"))
    keep_false=g.delete("Remove selected-only surface points",keep_false,"POINT","ALL",dead_point)
    split=g.node("Selective FACE","GeometryNodeSeparateGeometry",domain="FACE")
    g.wire(split,Geometry=surface,Selection=i["mask"])
    selected=g.output(split,"Selection")
    size=g.node("Selected Face Count","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=selected)
    has=g.compare("Has selected faces","GREATER_THAN",g.output(size,"Face Count"),0,"INT")
    others=[s for s in comp.outputs if s.enabled and s.bl_idname=="NodeSocketGeometry" and s.name!="Mesh"]
    joined=g.join("Join only bypass",keep_false,*others)
    # Exact all-False pass-through, including non-mesh and loose, without rejoining.
    bypass=g.switch("Empty selection exact bypass","GEOMETRY",has,src,joined)
    for key,value in (("selected",selected),("bypass",bypass),("has_faces",has)):g.put(g.ins(o,key),value)
    return g


def axis_coordinates(g,p,axis,inverse=False):
    """R30: object-local rotation axis, not the incoming length axis.
    T maps into the working XY plane: X=(+Z,+Y,-X), Y=(+X,+Z,-Y),
    Z=(+X,+Y,+Z). These are the exact signed permutations of legacy
    rotations Ry(+pi/2), Rx(-pi/2), identity. Restore with T^T.
    Public menu indices stay X=0, Y=1, Z=2; both Mirror and Invert
    remain independent of the basis.
    """
    x,y,z=g.xyz("Read Position",p)
    nx=g.math("Negative X","MULTIPLY",x,-1.)
    ny=g.math("Negative Y","MULTIPLY",y,-1.)
    nz=g.math("Negative Z","MULTIPLY",z,-1.)
    v_x=g.combine("X rotation axis basis",nz if inverse else z,y,x if inverse else nx)
    v_y=g.combine("Y rotation axis basis",x,nz if inverse else z,y if inverse else ny)
    is_x=g.compare("Axis X","EQUAL",axis,0,"INT");is_y=g.compare("Axis Y","EQUAL",axis,1,"INT")
    return g.switch("Axis X choice","VECTOR",is_x,g.switch("Axis Y choice","VECTOR",is_y,p,v_y),v_x)


def build_prepare(bpy):
    """D03 canonical coordinate permutation, winding, actual/design/effective bounds."""
    fields=(("geo","Selected","GEO"),("axis","Axis","INT"),("mx","Mirror X","BOOL"),("my","Mirror Y","BOOL"),("mz","Mirror Z","BOOL"),
            ("custom","Custom Bounds","BOOL"),("min","Custom Min","VECTOR"),("max","Custom Max","VECTOR"))
    g,i,o=stage(bpy,"D03 Prepare",fields,(("geo_out","Prepared Source","GEO"),("actual_min","Actual Min","VECTOR"),("actual_max","Actual Max","VECTOR"),
                   ("design_min","Design Min","VECTOR"),("design_max","Design Max","VECTOR"),("eff_min","Effective Min","VECTOR"),("eff_max","Effective Max","VECTOR")))
    p=g.output(g.node("Position","GeometryNodeInputPosition"),"Position")
    m=[g.switch("Mirror "+k,"FLOAT",i[k],1.,-1.) for k in ("mx","my","mz")]
    mirrored=g.vector_math("Mirror local coordinates","MULTIPLY",p,g.combine("Mirror factors",*m))
    parity=g.boolean("Mirror parity XYZ","XOR",g.boolean("Mirror parity XY","XOR",i["mx"],i["my"]),i["mz"])
    pos=axis_coordinates(g,mirrored,i["axis"])
    oriented=g.set_position("To working coordinates",i["geo"],pos)
    flip=g.node("Correct mirrored winding","GeometryNodeFlipFaces");g.wire(flip,Mesh=oriented,Selection=parity)
    prepared=g.output(flip,"Mesh")
    b=g.node("Actual selected bounds","GeometryNodeBoundBox");g.wire(b,Geometry=prepared)
    amin,amax=g.output(b,"Min"),g.output(b,"Max")
    mn=g.xyz("Custom lower input",i["min"]);mx=g.xyz("Custom upper input",i["max"])
    ordered_min=g.combine("Order lower",*[g.math(f"Order lower {k}","MINIMUM",a,c) for k,a,c in zip("XYZ",mn,mx)])
    ordered_max=g.combine("Order upper",*[g.math(f"Order upper {k}","MAXIMUM",a,c) for k,a,c in zip("XYZ",mn,mx)])
    dmin=g.switch("Design lower","VECTOR",i["custom"],amin,ordered_min)
    dmax=g.switch("Design upper","VECTOR",i["custom"],amax,ordered_max)
    d0=g.xyz("Design lower components",dmin);d1=g.xyz("Design upper components",dmax)
    lo=[];hi=[]
    for k,a,c in zip("XYZ",d0,d1):
        zero=g.compare("Zero span "+k,"EQUAL",a,c)
        lo.append(g.switch("Effective lower "+k,"FLOAT",zero,a,g.math("Pad lower "+k,"SUBTRACT",a,MIN_ZERO_SPAN/2)))
        hi.append(g.switch("Effective upper "+k,"FLOAT",zero,c,g.math("Pad upper "+k,"ADD",c,MIN_ZERO_SPAN/2)))
    for k,v in dict(geo_out=prepared,actual_min=amin,actual_max=amax,design_min=dmin,design_max=dmax,
                    eff_min=g.combine("Effective Min",*lo),eff_max=g.combine("Effective Max",*hi)).items():g.put(g.ins(o,k),v)
    return g


def build_bounds_preview(bpy):
    """R31: exactly one design box on the untouched incoming mesh.
    Inputs remain in D03 working coordinates; for overlay on the original
    source, transform ONLY the wire by M*T^T, undoing axis and input Mirror.
    Auto uses actual selected extrema, Custom uses ordered entered extrema.
    Never show the effective zero-span padding or cutter envelope.
    """
    fields=(("geo","Original incoming geometry","GEO"),("min","Design Min","VECTOR"),
            ("max","Design Max","VECTOR"),("defined","Design bounds defined","BOOL"),
            ("axis","Rotation axis","INT"),("mx","Mirror X","BOOL"),("my","Mirror Y","BOOL"),("mz","Mirror Z","BOOL"))
    g,i,o=stage(bpy,"D13 Bounds setup",fields,(("setup","Original mesh and one bounds wire","GEO"),("valid","Bounds defined","BOOL")))
    lower=g.xyz("Design lower",i["min"]);upper=g.xyz("Design upper",i["max"])
    cube=g.node("One unit cube","GeometryNodeMeshCube")
    g.wire(cube,Size=(2.,2.,2.),Vertices_X=2,Vertices_Y=2,Vertices_Z=2)
    pos=g.output(g.node("Cube corner position","GeometryNodeInputPosition"),"Position")
    signs=g.xyz("Cube corner signs",pos)
    coords=[g.switch("Design endpoint "+k,"FLOAT",g.compare("Positive corner "+k,"GREATER_THAN",v,0.),lo,hi)
            for k,v,lo,hi in zip("XYZ",signs,lower,upper)]
    wire=g.delete("Keep twelve wire edges only",g.output(cube,"Mesh"),"FACE","ONLY_FACE",True)
    working=g.combine("Exact design corner",*coords)
    local=axis_coordinates(g,working,i["axis"],inverse=True)
    m=[g.switch("Undo Mirror "+k,"FLOAT",i[k],1.,-1.) for k in ("mx","my","mz")]
    local=g.vector_math("Return bounds to original source coordinates","MULTIPLY",local,g.combine("Inverse mirror factors",*m))
    placed=g.set_position("Place bounds wire on source",wire,local)
    valid=[i["defined"]]
    for k,a,b in zip("XYZ",lower,upper):
        valid.extend((g.compare("Ordered "+k,"LESS_EQUAL",a,b),
            g.compare("Finite lower "+k,"LESS_EQUAL",g.math("Absolute lower "+k,"ABSOLUTE",a),3.402823e38),
            g.compare("Finite upper "+k,"LESS_EQUAL",g.math("Absolute upper "+k,"ABSOLUTE",b),3.402823e38)))
    ok=and_all(g,"Defined design bounds",*valid)
    # No selected faces in Auto: display the raw source, without a fictitious
    # cube. Custom remains available for setup even if Selective is all False.
    setup=g.join("Original input and one wire box",i["geo"],empty_when(g,"Only defined box",ok,placed))
    g.put(g.ins(o,"setup"),g.switch("No valid box means unchanged source","GEOMETRY",ok,i["geo"],setup))
    g.put(g.ins(o,"valid"),ok)
    return g


def decode_pair(g,key,value,inherit):
    a,b,_=g.xyz("Read "+key,value)
    a=g.math(key+" nonnegative first","MAXIMUM",a,0.)
    b=g.math(key+" nonnegative second","MAXIMUM",b,0.)
    if inherit:b=g.switch(key+" second inherits","FLOAT",g.compare(key+" second zero","EQUAL",b,0.),b,a)
    return a,b


def build_distance_pair(bpy,inherit):
    name="Linked distances" if inherit else "Independent distances"
    g,i,o=stage(bpy,name,(("pair","Distances","PAIR"),),(("first","Start","DIST"),("second","End","DIST")))
    first,second=decode_pair(g,"Distance",i["pair"],inherit)
    g.put(g.ins(o,"first"),first)
    g.put(g.ins(o,"second"),second)
    return g


def build_seed(bpy):
    """D04 initial five-point guide, not the Bent Guide/bevel result."""
    g,i,o=stage(bpy,"D04 Five Point Seed",(("l0","Length Before","DIST"),("l1","Length After","DIST"),
            ("s0","Setback Before","DIST"),("s1","Setback After","DIST"),("angle","Angle","ANGLE")),(("seed","Seed","GEO"),))
    c=i["l0"]
    ct=g.math("Cos Angle","COSINE",i["angle"]);st=g.math("Sin Angle","SINE",i["angle"])
    halfturn=g.compare("Exact halfturn","EQUAL",g.math("Absolute seed angle","ABSOLUTE",i["angle"]),pi)
    ct=g.switch("Exact antiparallel X","FLOAT",halfturn,ct,-1.)
    st=g.switch("Exact antiparallel Y","FLOAT",halfturn,st,0.)
    positions=[(0.,0.,0.),g.combine("Bend Start",g.math("Corner minus setback","SUBTRACT",c,i["s0"]),0.),
               g.combine("Virtual Corner",c,0.)]
    for suffix,d in (("Bend End",i["s1"]),("Guide End",i["l1"])):
        positions.append(g.combine(suffix,g.math(suffix+" X","ADD",c,g.math(suffix+" dx","MULTIPLY",ct,d)),
                                    g.math(suffix+" Y","MULTIPLY",st,d)))
    line=g.node("Five ordered vertices","GeometryNodeMeshLine")
    g.wire(line,Count=5)
    index=g.output(g.node("Seed Index","GeometryNodeInputIndex"),"Index")
    pos=positions[0]
    for j,v in enumerate(positions[1:],1):
        pos=g.switch("Seed position "+str(j),"VECTOR",g.compare("Index "+str(j),"EQUAL",index,j,"INT"),pos,v)
    g.put(g.ins(o,"seed"),g.set_position("Set five guide positions",g.output(line,"Mesh"),pos))
    return g


def set_menu(n,name,*allowed):
    """Same enum value with native identifier or display spelling, no solver fallback."""
    s=socket(n.inputs,name)
    for value in allowed:
        try:
            s.default_value=value
            if s.default_value==value:return
        except (TypeError,ValueError):continue
    raise BuildError(f"{n.name}: menu {name} cannot set {allowed}")


def and_all(g,key,*conditions):
    result=conditions[0]
    for j,c in enumerate(conditions[1:],1):
        result=g.boolean(key+" "+str(j),"AND",result,c)
    return result


def vlength(g,key,a):
    n=g.node(key,"ShaderNodeVectorMath",operation="LENGTH")
    g.put(n.inputs[0],a)
    return g.output(n,"Value")


def vdist(g,key,a,b):
    n=g.node(key,"ShaderNodeVectorMath",operation="DISTANCE")
    g.put(n.inputs[0],a);g.put(n.inputs[1],b)
    return g.output(n,"Value")


def vdot(g,key,a,b):
    n=g.node(key,"ShaderNodeVectorMath",operation="DOT_PRODUCT")
    g.put(n.inputs[0],a);g.put(n.inputs[1],b)
    return g.output(n,"Value")


def vscale(g,key,a,k):
    n=g.node(key,"ShaderNodeVectorMath",operation="SCALE")
    g.put(n.inputs[0],a);g.put(socket(n.inputs,"Scale"),k)
    return g.output(n,"Vector")


def empty_when(g,key,valid,geometry):
    # The false geometry input is deliberately unlinked/empty. No substitute.
    n=g.node(key,"GeometryNodeSwitch",input_type="GEOMETRY")
    g.put(socket(n.inputs,"Switch"),valid)
    g.put(socket(n.inputs,"True"),geometry)
    return g.output(n,"Output")


def build_size(bpy):
    """D01/04 size decode with stable precompare at the radius limit (M02/Audit07)."""
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),
            ("a0","Requested Setback Before","DIST"),("a1","Requested Setback After","DIST"),
            ("r0","Radius Before","DIST"),("r1","Radius After","DIST"),
            ("h0","Straight Length Before","DIST"),("h1","Straight Length After","DIST"),
            ("mode","Size Mode","INT"),("angle","Angle","ANGLE"))
    g,i,o=stage(bpy,"D01 Effective Setbacks",fields,(("s0","Effective Before","DIST"),("s1","Effective After","DIST")))
    absangle=g.math("Abs Angle","ABSOLUTE",i["angle"])
    half=g.math("Half Angle","MULTIPLY",absangle,.5)
    sin=g.math("Half Sine","SINE",half)
    cos=g.math("Half Cosine","COSINE",half)
    halfturn=g.compare("Exact half turn","EQUAL",absangle,pi)
    cos=g.switch("Canonical half turn cosine","FLOAT",halfturn,g.math("Nonnegative cosine","MAXIMUM",cos,0.),0.)
    denominator=g.switch("Safe radius denominator","FLOAT",g.compare("Positive cosine","GREATER_THAN",cos,0.),1.,cos)
    min_length=g.math("Shorter Length","MINIMUM",i["l0"],i["l1"])
    same_radius=g.compare("Equal radii","EQUAL",i["r0"],i["r1"])
    same_setback=g.compare("Equal setback requests","EQUAL",i["a0"],i["a1"])
    sharp=[g.math("Requested straight conversion "+str(j),"SUBTRACT",i["l"+str(j)],i["h"+str(j)]) for j in range(2)]
    same_straight=g.compare("Equal converted straight requests","EQUAL",*sharp)
    is_radius=g.compare("Radius Mode","EQUAL",i["mode"],1,"INT")
    is_straight=g.compare("Straight Length Mode","EQUAL",i["mode"],2,"INT")
    for j in range(2):
        suffix=str(j)
        L=i["l"+suffix];R=i["r"+suffix]
        cap_a=g.switch("Setback symmetric cap "+suffix,"FLOAT",same_setback,L,min_length)
        cap_h=g.switch("Straight symmetric cap "+suffix,"FLOAT",same_straight,L,min_length)
        cap_r=g.switch("Radius symmetric cap "+suffix,"FLOAT",same_radius,L,min_length)
        # Compare numerator against cap*cos before any division. At ±pi,
        # positive radius saturates to cap; zero radius still gives zero.
        num=g.math("Radius numerator "+suffix,"MULTIPLY",R,sin)
        limit=g.math("Radius cap times cosine "+suffix,"MULTIPLY",cap_r,cos)
        at_cap=g.compare("Radius exceeds cap "+suffix,"GREATER_EQUAL",num,limit)
        s_radius=g.switch("Radius before divide clamp "+suffix,"FLOAT",at_cap,
                          g.math("Bounded radius quotient "+suffix,"DIVIDE",num,denominator),cap_r)
        s_radius=g.switch("Zero radius exactly zero "+suffix,"FLOAT",g.compare("Zero radius "+suffix,"EQUAL",R,0.),s_radius,0.)
        s_setback=g.math("Setback clamp "+suffix,"MINIMUM",i["a"+suffix],cap_a)
        s_straight=g.math("Straight clamp "+suffix,"MINIMUM",g.math("Straight nonnegative "+suffix,"MAXIMUM",sharp[j],0.),cap_h)
        s=g.switch("Select Straight Length "+suffix,"FLOAT",is_straight,
                   g.switch("Select Radius "+suffix,"FLOAT",is_radius,s_setback,s_radius),s_straight)
        g.put(g.ins(o,"s"+suffix),s)
    return g


def build_bent_guide(bpy,diagnostic=False):
    """D04 native Bevel candidate: symmetric setbacks; round ±.5 or flat 0.
    One segment uses a chord. Positive shoulders and distinct stations required.
    Not the general D04 solver. Unsupported requests return an empty diagnostic
    artifact, never an approximate substitute or a product Result.
    """
    fields=(("seed","Five Point Seed","GEO"),("l0","Length Before","DIST"),("l1","Length After","DIST"),
            ("s0","Effective Setback Before","DIST"),("s1","Effective Setback After","DIST"),
            ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    outputs=(("curve","Ordered Poly Curve","GEO"),("valid","Topology Valid","BOOL"),("supported","Candidate Scope","BOOL"))
    if diagnostic:outputs+=(("raw","Raw native Bevel","GEO"),("stitched","Stitched native mesh","GEO"))
    g,i,o=stage(bpy,"D04 Native Bent Guide Candidate",fields,outputs)
    a=g.combine("Reference A",g.math("A X","SUBTRACT",i["l0"],i["s0"]),0.)
    c=g.combine("Reference Corner",i["l0"],0.)
    tx=g.math("Cos Angle","COSINE",i["angle"]);ty=g.math("Sin Angle","SINE",i["angle"])
    tangent=g.combine("End direction",tx,ty)
    b=g.vector_math("Reference B","ADD",c,vscale(g,"End setback vector",tangent,i["s1"]))
    end=g.vector_math("Reference End","ADD",c,vscale(g,"End length vector",tangent,i["l1"]))
    absangle=g.math("Absolute Angle","ABSOLUTE",i["angle"])
    absprofile=g.math("Absolute Profile","ABSOLUTE",i["profile"])
    line=g.boolean("Chord requested","OR",g.compare("Flat Profile","EQUAL",absprofile,0.),
                   g.compare("One Segment","EQUAL",i["segments"],1,"INT"))
    profile_ok=g.boolean("Supported profile","OR",line,g.compare("Round Profile","EQUAL",absprofile,.5))
    shoulder0=g.math("Before shoulder","SUBTRACT",i["l0"],i["s0"])
    shoulder1=g.math("After shoulder","SUBTRACT",i["l1"],i["s1"])
    supported=and_all(g,"Scope",
        g.compare("Symmetric setbacks","EQUAL",i["s0"],i["s1"]),
        g.compare("Setback above station tolerance","GREATER_THAN",i["s0"],EPS_GUIDE),
        g.compare("Positive distinct start shoulder","GREATER_THAN",shoulder0,EPS_GUIDE),
        g.compare("Positive distinct end shoulder","GREATER_THAN",shoulder1,EPS_GUIDE),
        g.compare("Nonzero angle","GREATER_THAN",absangle,0.),
        g.compare("Distinct direction not exact halfturn","LESS_THAN",absangle,pi),
        g.compare("Distinct bend boundaries","GREATER_THAN",vdist(g,"A B distance",a,b),2*EPS_GUIDE),
        g.compare("Distinct guide terminals","GREATER_THAN",vlength(g,"End distance",end),2*EPS_GUIDE),
        g.compare("Positive segment count","GREATER_EQUAL",i["segments"],1,"INT"),profile_ok)
    safe_seed=empty_when(g,"Only supported seed",supported,i["seed"])

    bevel=g.node("Native vertex Mesh Bevel","GeometryNodeMeshBevel")
    set_menu(bevel,"Affect Kind","VERTICES","Vertices")
    idx=g.output(g.node("Source index","GeometryNodeInputIndex"),"Index")
    g.wire(bevel,Mesh=safe_seed,Selection=g.compare("Central corner only","EQUAL",idx,2,"INT"),
           Offset=i["s0"],Segments=i["segments"],Shape=.5)
    profile_line=g.node("Native linear profile","GeometryNodeCurvePrimitiveLine",mode="POINTS")
    g.wire(profile_line,Start=(0.,1.,0.),End=(1.,0.,0.))
    g.put(socket(bevel.inputs,"Profile"),empty_when(g,"Line profile only for chord",line,g.output(profile_line,"Curve")))

    raw=g.output(bevel,"Mesh")
    pos=g.output(g.node("Raw bevel position","GeometryNodeInputPosition"),"Position")
    # Actual 5.3 Bevel output at 30 and 150 degrees moves one arc endpoint
    # about 5e-5 BU away from the exact boundary. Do NOT enlarge EPS_GUIDE.
    # Only the isolated five-point temporary guide is processed here.
    # Verify the raw expected six degree-one endpoints: two outer terminals,
    # two in each disjoint nearest-boundary class (strict comparison).
    # Require at least one exact reference-boundary anchor in each class.
    neighbors=g.node("Raw guide vertex degree","GeometryNodeInputMeshVertexNeighbors")
    tip=g.compare("Degree one chain endpoint","EQUAL",g.output(neighbors,"Vertex Count"),1,"INT")
    d0=vlength(g,"Raw distance to Guide Start",pos);d1=vdist(g,"Raw distance to Guide End",pos,end)
    da=vdist(g,"Distance to A",pos,a);db=vdist(g,"Distance to B",pos,b)
    outer0=and_all(g,"Start tip",tip,g.compare("At outer start","LESS_EQUAL",d0,EPS_GUIDE))
    outer1=and_all(g,"End tip",tip,g.compare("At outer end","LESS_EQUAL",d1,EPS_GUIDE))
    boundary=and_all(g,"Nonterminal chain tip",tip,
        g.boolean("Not either terminal","NOT",g.boolean("Either terminal","OR",outer0,outer1)))
    at_a=and_all(g,"A endpoint pair",boundary,g.compare("Strictly nearer A","LESS_THAN",da,db))
    at_b=and_all(g,"B endpoint pair",boundary,g.compare("Strictly nearer B","LESS_THAN",db,da))
    anchor_a=and_all(g,"A exact reference anchor",at_a,g.compare("At A","LESS_EQUAL",da,EPS_GUIDE))
    anchor_b=and_all(g,"B exact reference anchor",at_b,g.compare("At B","LESS_EQUAL",db,EPS_GUIDE))
    def selected_count(key,selection):
        separate=g.node(key+" selection","GeometryNodeSeparateGeometry",domain="POINT")
        g.wire(separate,Geometry=raw,Selection=selection)
        size=g.node(key+" count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(size,Geometry=g.output(separate,"Selection"))
        return g.output(size,"Point Count")
    raw_size=g.node("Raw guide mesh size","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(raw_size,Geometry=raw)
    raw_expected=g.math("Raw N plus 5 points","ADD",i["segments"],5.)
    raw_edges=g.math("Raw N plus 2 edges","ADD",i["segments"],2.)
    raw_curve=g.node("Inspect raw chain components","GeometryNodeMeshToCurve")
    g.wire(raw_curve,Mesh=raw)
    raw_splines=g.node("Raw spline count","GeometryNodeAttributeDomainSize",component="CURVE")
    g.wire(raw_splines,Geometry=g.output(raw_curve,"Curve"))
    pair_valid=and_all(g,"Verified raw seam provenance",
        g.compare("Raw expected points","EQUAL",g.output(raw_size,"Point Count"),raw_expected,"INT"),
        g.compare("Raw expected edges","EQUAL",g.output(raw_size,"Edge Count"),raw_edges,"INT"),
        g.compare("Raw no faces","EQUAL",g.output(raw_size,"Face Count"),0,"INT"),
        g.compare("Three separate edge strings","EQUAL",g.output(raw_splines,"Spline Count"),3,"INT"),
        g.compare("Exactly six degree one points","EQUAL",selected_count("All tips",tip),6,"INT"),
        g.compare("Unique Start terminal","EQUAL",selected_count("Start",outer0),1,"INT"),
        g.compare("Unique End terminal","EQUAL",selected_count("End",outer1),1,"INT"),
        g.compare("Exactly two A endpoints","EQUAL",selected_count("A tips",at_a),2,"INT"),
        g.compare("Exactly two B endpoints","EQUAL",selected_count("B tips",at_b),2,"INT"),
        g.compare("A reference anchor exists","GREATER_EQUAL",selected_count("A anchor",anchor_a),1,"INT"),
        g.compare("B reference anchor exists","GREATER_EQUAL",selected_count("B anchor",anchor_b),1,"INT"))
    select=g.boolean("Only proven boundary endpoint pairs","OR",at_a,at_b)
    snap=g.node("Put validated native seam endpoints on references","GeometryNodeSetPosition")
    g.wire(snap,Geometry=empty_when(g,"Reject ambiguous seam provenance",pair_valid,raw),
           Selection=select,Position=g.switch("Choose corresponding reference","VECTOR",at_b,a,b))
    merge=g.node("Stitch the two native bevel seams","GeometryNodeMergeByDistance")
    # Guide topology seam only; product mesh merge remains R26 EPS_MERGE.
    g.wire(merge,Geometry=g.output(snap),Selection=select,Distance=EPS_GUIDE)
    set_menu(merge,"Mode","ALL","All")
    stitched=g.output(merge)
    if diagnostic:
        g.put(g.ins(o,"raw"),raw)
        g.put(g.ins(o,"stitched"),stitched)
    convert=g.node("Follow connected edges","GeometryNodeMeshToCurve")
    g.wire(convert,Mesh=stitched)
    poly=g.output(convert,"Curve")
    size=g.node("Check one poly chain","GeometryNodeAttributeDomainSize",component="CURVE")
    g.wire(size,Geometry=poly)
    expected=g.math("Expected N plus 3 stations","ADD",i["segments"],3.)
    topology=and_all(g,"Chain topology",
        g.compare("Exactly one spline","EQUAL",g.output(size,"Spline Count"),1,"INT"),
        g.compare("Exact point count","EQUAL",g.output(size,"Point Count"),expected,"INT"))

    # Mesh to Curve orders by connectivity, not by pre-Bevel point IDs.
    def sample(key,factor):
        n=g.node(key,"GeometryNodeSampleCurve",data_type="FLOAT",mode="FACTOR")
        g.wire(n,Curves=poly,Factor=factor)
        return g.output(n,"Position")
    first=sample("Read first endpoint",0.);last=sample("Read last endpoint",1.)
    first0=g.compare("First is Guide Start","LESS_EQUAL",vlength(g,"First distance from origin",first),EPS_GUIDE)
    last0=g.compare("Last is Guide Start","LESS_EQUAL",vlength(g,"Last distance from origin",last),EPS_GUIDE)
    first1=g.compare("First is Guide End","LESS_EQUAL",vdist(g,"First distance to end",first,end),EPS_GUIDE)
    last1=g.compare("Last is Guide End","LESS_EQUAL",vdist(g,"Last distance to end",last,end),EPS_GUIDE)
    forward=g.boolean("Forward endpoints","AND",first0,last1)
    reverse=g.boolean("Reverse endpoints","AND",last0,first1)
    topology=and_all(g,"Valid supported endpoints",supported,topology,g.boolean("Matched terminals","XOR",forward,reverse))
    flip=g.node("Orient Guide Start to End","GeometryNodeReverseCurve")
    g.wire(flip,Curve=poly,Selection=reverse)
    ordered=g.output(flip,"Curve")

    # R15/76 explicitly allows correcting native bevel discretization.
    # In 5.3 at 120 degrees the native round Bevel did not sample equal
    # circular chords. Preserve its verified connected topology, but compute
    # the scoped symmetric round/chord station positions in GN by index.
    # Exact A/B and shoulders are kept; no replacement topology or resampling.
    index=g.output(g.node("Ordered station index","GeometryNodeInputIndex"),"Index")
    k_end=g.math("Bend End index","ADD",i["segments"],1.)
    k=g.math("Bend station number","SUBTRACT",index,1.)
    n_safe=g.math("Safe positive segment divisor","MAXIMUM",i["segments"],1.)
    t=g.math("Equal chord parameter","DIVIDE",k,n_safe)
    phi=g.math("Station unsigned sweep","MULTIPLY",absangle,t)
    half=g.math("Unsigned half angle","MULTIPLY",absangle,.5)
    sh=g.math("Half angle sine","SINE",half)
    ch=g.math("Half angle cosine","COSINE",half)
    sin_ok=g.compare("Representable half angle sine","GREATER_THAN",sh,0.)
    topology=g.boolean("Nonzero representable half angle","AND",topology,sin_ok)
    sh_safe=g.switch("Safe half angle sine","FLOAT",sin_ok,1.,sh)
    sc=g.math("Setback times half angle cosine","MULTIPLY",i["s0"],ch)
    # R*sin(phi) expressed as bounded trigonometric ratios; y uses
    # 1-cos(phi)=2*sin(phi/2)^2, avoiding cancellation for small angles.
    dx=g.math("Circular station delta X","MULTIPLY",sc,
        g.math("Sine ratio X","DIVIDE",g.math("Station sine","SINE",phi),sh_safe))
    sph=g.math("Station half sine","SINE",g.math("Station half sweep","MULTIPLY",phi,.5))
    dy=g.math("Circular station unsigned delta Y","MULTIPLY",
        g.math("Twice setback projected","MULTIPLY",sc,2.),
        g.math("Stable one minus cosine ratio","MULTIPLY",sph,
            g.math("Half sine ratio","DIVIDE",sph,sh_safe)))
    signed_y=g.math("Signed circle delta Y","MULTIPLY",dy,g.math("Angle sign","SIGN",i["angle"]))
    circular=g.vector_math("Circular station","ADD",a,g.combine("Circle delta",dx,signed_y))
    ab=g.vector_math("Chord vector","SUBTRACT",b,a)
    chord=g.vector_math("Chord station","ADD",a,vscale(g,"Chord station delta",ab,t))
    corrected=g.switch("Choose exact scoped station","VECTOR",line,circular,chord)
    corrected=g.switch("Exact A at boundary","VECTOR",g.compare("At Bend Start index","EQUAL",index,1,"INT"),corrected,a)
    corrected=g.switch("Exact B at boundary","VECTOR",g.compare("At Bend End index","EQUAL",index,k_end,"INT"),corrected,b)
    bend_only=and_all(g,"Bend station selection",
        g.compare("At or after A","GREATER_EQUAL",index,1,"INT"),
        g.compare("At or before B","LESS_EQUAL",index,k_end,"INT"))
    correct=g.node("Correct native bevel discretization","GeometryNodeSetPosition")
    g.wire(correct,Geometry=ordered,Selection=bend_only,Position=corrected)
    ordered=g.output(correct)

    # Negative profile is a geometric reflection across A-B, not a sign of Angle.
    # Only curvature stations are reflected; exact seam points are unchanged.
    # The chord branch is also invariant under reflection.
    interior=and_all(g,"Negative interior",
        g.compare("Behind A","GREATER_THAN",index,1,"INT"),
        g.compare("Before B","LESS_THAN",index,k_end,"INT"),
        g.compare("Negative profile","LESS_THAN",i["profile"],0.),
        g.boolean("Not chord","NOT",line))
    point=g.output(g.node("Ordered point position","GeometryNodeInputPosition"),"Position")
    ap=g.vector_math("Point from A","SUBTRACT",point,a)
    denom=vdot(g,"Chord squared",ab,ab)
    safe=g.switch("Safe chord denominator","FLOAT",supported,1.,denom)
    t=g.math("Chord projection factor","DIVIDE",vdot(g,"Chord projection numerator",ap,ab),safe)
    proj=g.vector_math("Chord projection","ADD",a,vscale(g,"Projection vector",ab,t))
    reflected=g.vector_math("Reflect over chord","SUBTRACT",vscale(g,"Twice projection",proj,2.),point)
    out=g.node("Reflect only negative-profile interior","GeometryNodeSetPosition")
    g.wire(out,Geometry=ordered,Selection=interior,Position=reflected)
    curve=empty_when(g,"Reject invalid candidate topology",topology,g.output(out))
    g.put(g.ins(o,"curve"),curve)
    g.put(g.ins(o,"valid"),topology)
    g.put(g.ins(o,"supported"),supported)
    return g


def store_point(g,key,geo,name,kind,value):
    n=g.node(key,"GeometryNodeStoreNamedAttribute",data_type=kind,domain="POINT")
    g.wire(n,Geometry=geo,Name=name,Value=value)
    return g.output(n)


# G3-03 mathematical field and point-table solver. All data is evaluated
# in GN on temporary guide geometry, never on the user's mesh.
def build_profile_field(bpy):
    """Audit04/Audit13 forward skew weights in a corner-relative basis.

    Positive magnitude only. Negative reflection is applied AFTER solving.
    s0,s1 are normalized by the caller to improve float32 conditioning.
    """
    g=Graph(bpy,"Z-Bend | D04 Profile field","D04 Profile field")
    for k,label,kind,field in (("u","Parameter","FLOAT",True),("s0","Before","FLOAT",False),
            ("s1","After","FLOAT",False),("angle","Angle","ANGLE",False),("p","Magnitude","FLOAT",False)):
        g.interface(k,label,kind,field=field)
    for k,label in (("point","Position"),("derivative","Derivative")):g.interface(k,label,"VECTOR","OUTPUT")
    i0=g.inputs();o=g.outputs();i={k:g.outs(i0,k) for k in ("u","s0","s1","angle","p")}
    u=i["u"];v=g.math("One minus u","SUBTRACT",1.,u)
    h=g.math("Half angle","MULTIPLY",g.math("Unsigned angle","ABSOLUTE",i["angle"]),.5)
    sh=g.math("Sine half angle","SINE",h)
    safe=g.switch("Defined nonzero sine","FLOAT",g.compare("Sine nonzero","NOT_EQUAL",sh,0.),1.,sh)
    h_over_sin=g.math("Half angle over sine","DIVIDE",h,safe)
    lo=g.compare("Chord to arc","LESS_EQUAL",i["p"],.5)
    double_p=g.math("Double profile","MULTIPLY",i["p"],2.)
    t=g.switch("Subrange blend","FLOAT",lo,g.math("Upper blend","SUBTRACT",double_p,1.),double_p)
    first=g.compare("Before sharp corner","LESS_THAN",u,.5)
    after=g.compare("After sharp corner","GREATER_EQUAL",u,.5)
    def mix(key,a,b):
        return g.math(key+" sum","ADD",a,g.math(key+" fraction","MULTIPLY",
                      g.math(key+" difference","SUBTRACT",b,a),t))
    def weight(key,q,chord_d,sharp_active):
        angle=g.math(key+" half sweep","MULTIPLY",q,h)
        ratio=g.math(key+" sine ratio","DIVIDE",g.math(key+" sine","SINE",angle),safe)
        arc=g.math(key+" square","MULTIPLY",ratio,ratio)
        # d( sin(q h)^2 / sin(h)^2 )/du = +/- 2 (h/sin h)
        # * sin(q h)/sin h * cos(q h).
        factor=g.math(key+" signed derivative","MULTIPLY",h_over_sin,2.*chord_d)
        arc_d=g.math(key+" derivative","MULTIPLY",factor,g.math(key+" ratio cosine","MULTIPLY",ratio,g.math(key+" cosine","COSINE",angle)))
        sharp=g.math(key+" sharp weight","MAXIMUM",g.math(key+" sharp scale","SUBTRACT",g.math(key+" twice q","MULTIPLY",q,2.),1.),0.)
        # At u=.5 right derivative is used; exact sharp is handled separately.
        sharp_d=g.switch(key+" sharp derivative","FLOAT",sharp_active,0.,2.*chord_d)
        return (g.switch(key+" blended weight","FLOAT",lo,mix(key+" upper",arc,sharp),mix(key+" lower",q,arc)),
                g.switch(key+" blended derivative","FLOAT",lo,mix(key+" upper derivative",arc_d,sharp_d),mix(key+" lower derivative",chord_d,arc_d)))
    a,da=weight("A",v,-1.,first)
    b,db=weight("B",u,1.,after)
    t1=g.combine("Outgoing tangent",g.math("Cos theta","COSINE",i["angle"]),g.math("Sin theta","SINE",i["angle"]))
    def position(key,x,y):
        v0=g.math(key+" incoming","MULTIPLY",g.math(key+" negative before","MULTIPLY",i["s0"],-1.),x)
        v1=vscale(g,key+" outgoing",t1,g.math(key+" after scale","MULTIPLY",i["s1"],y))
        return g.vector_math(key,"ADD",g.combine(key+" incoming vector",v0,0.),v1)
    g.put(g.ins(o,"point"),position("Profile position",a,b))
    g.put(g.ins(o,"derivative"),position("Profile derivative",da,db))
    return g


def build_profile_delta(bpy):
    """Stable analytic P(v)-P(u), not subtraction of nearby rounded positions.

    sin²(x)-sin²(y)=sin(x+y)*sin(x-y).
    Retains Audit04 profile and derivatives; improves small chord residuals.
    """
    g=Graph(bpy,"Z-Bend | D04 Profile chord field","D04 Profile chord field")
    for k,label,kind,field in (("u","Start parameter","FLOAT",True),("v","End parameter","FLOAT",True),
        ("s0","Before","FLOAT",False),("s1","After","FLOAT",False),("angle","Angle","ANGLE",False),("p","Magnitude","FLOAT",False)):
        g.interface(k,label,kind,field=field)
    g.interface("delta","Exact analytic chord","VECTOR","OUTPUT")
    inp=g.inputs();o=g.outputs();i={k:g.outs(inp,k) for k in ("u","v","s0","s1","angle","p")}
    h=g.math("Unsigned half angle","MULTIPLY",g.math("Unsigned angle","ABSOLUTE",i["angle"]),.5)
    sh=g.math("Sine half angle","SINE",h)
    safe=g.switch("Safe nonzero sine","FLOAT",g.compare("Nonzero sine","NOT_EQUAL",sh,0.),1.,sh)
    diff=g.math("Parameter difference","SUBTRACT",i["v"],i["u"])
    sumuv=g.math("Parameter sum","ADD",i["u"],i["v"])
    delta_sin=g.math("Sine diff ratio","DIVIDE",g.math("Sine of half sweep difference","SINE",g.math("Half sweep difference","MULTIPLY",diff,h)),safe)
    def arc_weight(key,qq,sign):
        ratio=g.math(key+" sum sine ratio","DIVIDE",g.math(key+" sum sine","SINE",g.math(key+" sum sweep","MULTIPLY",qq,h)),safe)
        return g.math(key+" arc weight difference","MULTIPLY",g.math(key+" ratio product","MULTIPLY",ratio,delta_sin),sign)
    a_arc=arc_weight("A",g.math("A parameter sum","SUBTRACT",2.,sumuv),-1.)
    b_arc=arc_weight("B",sumuv,1.)
    a_chord=g.math("A chord difference","MULTIPLY",diff,-1.)
    b_chord=diff
    # Difference of piecewise linear sharp weights, no subtraction of
    # near-unit transformed weights; exact even across the midpoint.
    a_sharp=g.math("A sharp difference","MULTIPLY",
        g.math("First half overlap","SUBTRACT",g.math("V first half","MINIMUM",i["v"],.5),g.math("U first half","MINIMUM",i["u"],.5)),-2.)
    b_sharp=g.math("B sharp difference","MULTIPLY",
        g.math("Second half overlap","SUBTRACT",g.math("V second half","MAXIMUM",i["v"],.5),g.math("U second half","MAXIMUM",i["u"],.5)),2.)
    low=g.compare("Chord to arc","LESS_EQUAL",i["p"],.5)
    twice=g.math("Twice profile","MULTIPLY",i["p"],2.)
    t=g.switch("Blend factor","FLOAT",low,g.math("Upper blend","SUBTRACT",twice,1.),twice)
    def mix(key,a,b):
        return g.math(key+" mix","ADD",a,g.math(key+" blend","MULTIPLY",t,g.math(key+" delta","SUBTRACT",b,a)))
    a=g.switch("A blended chord weight","FLOAT",low,mix("A upper",a_arc,a_sharp),mix("A lower",a_chord,a_arc))
    b=g.switch("B blended chord weight","FLOAT",low,mix("B upper",b_arc,b_sharp),mix("B lower",b_chord,b_arc))
    before=g.combine("Incoming delta",g.math("Before signed delta","MULTIPLY",g.math("Negative Before","MULTIPLY",i["s0"],-1.),a),0.)
    tangent=g.combine("Outgoing tangent",g.math("Cos theta","COSINE",i["angle"]),g.math("Sin theta","SINE",i["angle"]))
    after=vscale(g,"Outgoing delta",tangent,g.math("After scale","MULTIPLY",i["s1"],b))
    general=g.vector_math("Weighted chord","ADD",before,after)
    # A circular chord has the direction of its midpoint tangent. Near a
    # half-turn, summing nearly opposite arm vectors erases its small length.
    circle=and_all(g,"Circular profile",g.compare("Equal setbacks","EQUAL",i["s0"],i["s1"]),
                   g.compare("Round profile","EQUAL",i["p"],.5))
    diameter=g.math("Twice setback","MULTIPLY",i["s0"],2.)
    length=g.math("Circular chord length","MULTIPLY",delta_sin,
                  g.math("Scaled diameter","MULTIPLY",diameter,g.math("Cos half turn","COSINE",h)))
    heading=g.math("Midpoint heading","MULTIPLY",sumuv,g.math("Signed half angle","MULTIPLY",i["angle"],.5))
    direction=g.combine("Midpoint tangent",g.math("Chord X","COSINE",heading),g.math("Chord Y","SINE",heading))
    circular=vscale(g,"Circular chord",direction,length)
    g.put(g.ins(o,"delta"),g.switch("Profile chord","VECTOR",circle,general,circular))
    return g



def read_point(g,key,name,kind):
    n=g.node(key,"GeometryNodeInputNamedAttribute",data_type=kind)
    g.wire(n,Name=name)
    return g.output(n,"Attribute")


def sample_point(g,key,geo,value,index,kind):
    n=g.node(key,"GeometryNodeSampleIndex",data_type=kind,domain="POINT",clamp=True)
    g.wire(n,Geometry=geo,Value=value,Index=index)
    return g.output(n,"Value")


def point_stat(g,key,geo,value,selection=True,output="Max"):
    n=g.node(key,"GeometryNodeAttributeStatistic",data_type="FLOAT",domain="POINT")
    g.wire(n,Geometry=geo,Selection=selection,Attribute=value)
    return g.output(n,output)


def repeat_geo(g,key,iterations,geo):
    ri=g.node(key+" input","GeometryNodeRepeatInput")
    ro=g.node(key+" output","GeometryNodeRepeatOutput")
    ri.pair_with_output(ro)
    g.wire(ri,Iterations=iterations,Geometry=geo)
    return ri,ro,g.output(ri,"Geometry")


SOLVER_U="Z_Bend_Internal_u"
SOLVER_ROW="Z_Bend_Internal_row"
SOLVER_RHS="Z_Bend_Internal_rhs"
SOLVER_STEP="Z_Bend_Internal_step"
SOLVER_VALID="Z_Bend_Internal_pivot_valid"


def build_pcr(bpy):
    """Parallel cyclic reduction; one previous/current geometry state per level."""
    g,i,o=stage(bpy,"D04 PCR tridiagonal",(("geo","Point table","GEO"),("count","Point count","INT")),
                (("geo_out","Solved table","GEO"),("valid","Pivot valid","BOOL")))
    # Include identity rows at fixed endpoints and shoulders; ceil(log2(M)).
    count=g.math("Safe point count","MAXIMUM",i["count"],1.)
    levels=g.math("PCR levels","CEIL",g.math("Log2 point count","LOGARITHM",count,2.))
    initial=store_point(g,"Initialize pivot flag",i["geo"],SOLVER_VALID,"BOOLEAN",True)
    ri,ro,geo=repeat_geo(g,"PCR reduction",levels,initial)
    stride=g.math("Double stride each level","POWER",2.,g.output(ri,"Iteration"))
    idx=g.output(g.node("Row index","GeometryNodeInputIndex"),"Index")
    left=g.math("Left row index","SUBTRACT",idx,stride)
    right=g.math("Right row index","ADD",idx,stride)
    has_l=g.compare("Left row exists","GREATER_EQUAL",left,0,"INT")
    has_r=g.compare("Right row exists","LESS_THAN",right,i["count"],"INT")
    row=read_point(g,"Previous coefficient row",SOLVER_ROW,"FLOAT_VECTOR")
    rhs=read_point(g,"Previous rhs",SOLVER_RHS,"FLOAT")
    prev_valid=read_point(g,"Previous valid flag",SOLVER_VALID,"BOOLEAN")
    a,b,c=g.xyz("Current abc",row)
    la,lb,lc=g.xyz("Left abc",sample_point(g,"Read left row",geo,row,left,"FLOAT_VECTOR"))
    ra,rb,rc=g.xyz("Right abc",sample_point(g,"Read right row",geo,row,right,"FLOAT_VECTOR"))
    ly=sample_point(g,"Read left rhs",geo,rhs,left,"FLOAT");ry=sample_point(g,"Read right rhs",geo,rhs,right,"FLOAT")
    def factor(key,coeff,pivot,exists):
        needed=g.boolean(key+" coefficient needed","AND",exists,g.compare(key+" nonzero coeff","NOT_EQUAL",coeff,0.))
        ok=g.compare(key+" pivot nonzero","NOT_EQUAL",pivot,0.)
        ok=g.boolean(key+" relevant valid","OR",g.boolean(key+" not needed","NOT",needed),ok)
        safe=g.switch(key+" safe pivot","FLOAT",g.compare(key+" safe nonzero","NOT_EQUAL",pivot,0.),1.,pivot)
        value=g.math(key+" negate quotient","MULTIPLY",g.math(key+" quotient","DIVIDE",coeff,safe),-1.)
        return g.switch(key+" omit absent row","FLOAT",needed,0.,value),ok
    alpha,alok=factor("Alpha",a,lb,has_l);gamma,gok=factor("Gamma",c,rb,has_r)
    def mul(key,x,y):return g.math(key,"MULTIPLY",x,y)
    def add3(key,x,y,z):return g.math(key,"ADD",g.math(key+" first sum","ADD",x,y),z)
    na=mul("New a",alpha,la);nc=mul("New c",gamma,rc)
    nb=add3("New b",b,mul("Alpha left c",alpha,lc),mul("Gamma right a",gamma,ra))
    ny=add3("New y",rhs,mul("Alpha left y",alpha,ly),mul("Gamma right y",gamma,ry))
    # Separate current-state fields from stores. Sample explicitly from previous
    # table at Index, including the row's own input. Store coefficients and rhs
    # together in one immutable Capture evaluation via temporary outputs.
    validity=and_all(g,"Valid row",prev_valid,alok,gok)
    # Store rhs first; coefficients only depend on old coefficient and validity.
    # All previous rhs/row accesses above are evaluated on the pre-update table.
    # Freeze self row and inputs with Sample Index to avoid attribute shadowing.
    # (The self values read at each use must refer to the repeat input geometry.)
    # Use Capture Attribute to compute all outputs on the same old geometry.
    cap=g.node("Capture next PCR state","GeometryNodeCaptureAttribute",domain="POINT")
    cap.capture_items.clear()
    for kind,label in (("VECTOR","Coefficients"),("FLOAT","RHS"),("BOOLEAN","Valid")):cap.capture_items.new(kind,label)
    g.wire(cap,Geometry=geo,Coefficients=g.combine("New abc",na,nb,nc),RHS=ny,Valid=validity)
    update=store_point(g,"Write rhs",g.output(cap),SOLVER_RHS,"FLOAT",g.output(cap,"RHS"))
    update=store_point(g,"Write coefficients",update,SOLVER_ROW,"FLOAT_VECTOR",g.output(cap,"Coefficients"))
    update=store_point(g,"Write pivot flag",update,SOLVER_VALID,"BOOLEAN",g.output(cap,"Valid"))
    g.wire(ro,Geometry=update)
    solved=g.output(ro,"Geometry")
    _,diag,_=g.xyz("Reduced diagonal",read_point(g,"Reduced row",SOLVER_ROW,"FLOAT_VECTOR"))
    y=read_point(g,"Reduced rhs",SOLVER_RHS,"FLOAT")
    nz=g.compare("Reduced diagonal nonzero","NOT_EQUAL",diag,0.)
    divisor=g.switch("Safe reduced diagonal","FLOAT",nz,1.,diag)
    dx=g.math("Solve diagonal system","DIVIDE",y,divisor)
    finite=g.compare("Representable step","LESS_EQUAL",g.math("Absolute step","ABSOLUTE",dx),3.402823e38)
    good=and_all(g,"Final pivot valid",read_point(g,"Reduced pivot flag",SOLVER_VALID,"BOOLEAN"),nz,finite)
    flag=g.switch("Invalid pivot indicator","FLOAT",good,1.,0.)
    valid=g.compare("All pivots valid","EQUAL",point_stat(g,"Any invalid row",solved,flag),0.)
    solved=store_point(g,"Store Newton step",solved,SOLVER_STEP,"FLOAT",dx)
    g.put(g.ins(o,"geo_out"),solved);g.put(g.ins(o,"valid"),valid)
    return g


CHORD_FIELDS=(("geo","Ordered mesh table","GEO"),("s0","Normalized before","FLOAT"),("s1","Normalized after","FLOAT"),
            ("angle","Angle","ANGLE"),("p","Magnitude","FLOAT"),("segments","Segments","INT"))


def build_chord_measure(bpy,profile,delta):
    """Evaluate one immutable parameter table, including its equal-spacing proof."""
    outputs=(("d","Derivative","VECTOR"),("left","Incoming chord","VECTOR"),("right","Outgoing chord","VECTOR"),
             ("r","Squared length difference","FLOAT"),("cost","Residual cost","FLOAT"),
             ("spread","Relative spread","FLOAT"),("valid","Ordered finite table","BOOL"),
             ("converged","Equal chords","BOOL"))
    g,i,o=stage(bpy,"Check chord spacing",CHORD_FIELDS,outputs)
    geo=i["geo"]
    N=i["segments"]
    idx=g.output(g.node("Table index","GeometryNodeInputIndex"),"Index")
    at_end=g.math("B index","ADD",N,1.)
    internal=and_all(g,"Unknown row",g.compare("After A","GREATER_THAN",idx,1,"INT"),
                     g.compare("Before B","LESS_THAN",idx,at_end,"INT"))
    chord_row=and_all(g,"Measured bend edge",g.compare("After or at A","GREATER_EQUAL",idx,1,"INT"),
                      g.compare("Before B edge","LESS_THAN",idx,at_end,"INT"))
    left_idx=g.math("Previous point","SUBTRACT",idx,1.);right_idx=g.math("Next point","ADD",idx,1.)
    u=read_point(g,"Read u",SOLVER_U,"FLOAT")
    result=g.call("Analytic profile",profile,u=u,s0=i["s0"],s1=i["s1"],angle=i["angle"],p=i["p"])
    d=result["derivative"]
    ul=sample_point(g,"Left u",geo,u,left_idx,"FLOAT")
    ur=sample_point(g,"Right u",geo,u,right_idx,"FLOAT")
    e0=g.call("Stable incoming chord",delta,u=ul,v=u,s0=i["s0"],s1=i["s1"],angle=i["angle"],p=i["p"])["delta"]
    e1=g.call("Stable outgoing chord",delta,u=u,v=ur,s0=i["s0"],s1=i["s1"],angle=i["angle"],p=i["p"])["delta"]
    r=g.math("Squared chord residual","SUBTRACT",vdot(g,"Left squared",e0,e0),vdot(g,"Right squared",e1,e1))
    cost=point_stat(g,"Residual cost",geo,g.math("Residual square","MULTIPLY",r,r),internal,"Sum")
    length=vlength(g,"Outgoing length",e1)
    stats=g.node("Chord lengths","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="POINT")
    g.wire(stats,Geometry=geo,Selection=chord_row,Attribute=length)
    maximum,minimum,mean=(g.output(stats,k) for k in ("Max","Min","Mean"))
    gap=g.math("Parameter gap","SUBTRACT",ur,u)
    order=g.compare("Strict order","GREATER_THAN",point_stat(g,"Smallest gap",geo,gap,chord_row,"Min"),0.)
    positive=g.compare("Positive mean","GREATER_THAN",mean,0.)
    denom=g.switch("Safe mean","FLOAT",positive,1.,mean)
    spread=g.math("Spread","DIVIDE",g.math("Max minus min","SUBTRACT",maximum,minimum),denom)
    valid=and_all(g,"Finite ordered",order,positive,
        g.compare("Positive chords","GREATER_THAN",minimum,0.),
        g.compare("Representable cost","LESS_EQUAL",cost,3.402823e38))
    converged=and_all(g,"Converged",valid,g.compare("Research spread threshold","LESS_EQUAL",spread,2e-6))
    for k,value in (("d",d),("left",e0),("right",e1),("r",r),("cost",cost),
                    ("spread",spread),("valid",valid),("converged",converged)):
        g.put(g.ins(o,k),value)
    return g


def build_equal_chord(bpy,profile,pcr,delta,*,check=None):
    """Candidate single-seed damped Newton/PCR numerical kernel.
    Explicit residual/order acceptance, no implied proof of global feasibility.
    """
    if check is None:
        check=build_chord_measure(bpy,profile,delta)
        check.finish()
    g,i,o=stage(bpy,"D04 Equal chord candidate",CHORD_FIELDS,(("geo_out","Last numerical table","GEO"),
             ("valid","Converged and ordered","BOOL"),("spread","Relative chord spread","FLOAT")))
    N=i["segments"];M=g.math("Total table points","ADD",N,3.)
    idx=g.output(g.node("Table index","GeometryNodeInputIndex"),"Index")
    at_end=g.math("B index","ADD",N,1.)
    internal=and_all(g,"Unknown row",g.compare("After A","GREATER_THAN",idx,1,"INT"),
                     g.compare("Before B","LESS_THAN",idx,at_end,"INT"))
    left_idx=g.math("Previous point","SUBTRACT",idx,1.);right_idx=g.math("Next point","ADD",idx,1.)
    u0=g.math("Initial normalized parameter","DIVIDE",g.math("Index minus A","SUBTRACT",idx,1.),g.math("Safe N","MAXIMUM",N,1.))
    u0=g.math("Clamp upper one","MINIMUM",g.math("Clamp lower zero","MAXIMUM",u0,0.),1.)
    table=store_point(g,"Initial ordered parameter",i["geo"],SOLVER_U,"FLOAT",u0)
    sym=g.compare("Symmetric setbacks","EQUAL",i["s0"],i["s1"])
    def measure(key,geo):
        return g.call(key,check,geo=geo,**{k:i[k] for k in ("s0","s1","angle","p","segments")})
    # Uniform parameters give equal chords on a line or on a true circle.
    # Only those classes pay for the initial check. Floating-point order and
    # residuals must still pass the same test used after the numerical solve.
    circular=and_all(g,"Circle",sym,g.compare("Round profile","EQUAL",i["p"],.5))
    uniform=g.boolean("Uniform parameters","OR",circular,g.compare("Line","EQUAL",i["p"],0.))
    initial=measure("Check starting table",table)
    ready=g.switch("Validate uniform seed","BOOLEAN",uniform,False,initial["converged"])
    steps=g.switch("Converged seed needs no iteration","INT",ready,24,0)
    # Research budget, not established product resource limit. A nonconvergent
    # single seed supplies an explicitly named diagnostic table only.
    ri,ro,geo=repeat_geo(g,"Newton iteration",steps,table)
    current=measure("Check current table",geo)
    d,e0,e1,r=(current[k] for k in ("d","left","right","r"))
    valid,converged=current["valid"],current["converged"]
    dl=sample_point(g,"Previous derivative",geo,d,left_idx,"FLOAT_VECTOR")
    dr=sample_point(g,"Next derivative",geo,d,right_idx,"FLOAT_VECTOR")
    a=g.math("Jacobian lower","MULTIPLY",vdot(g,"Lower dot",e0,dl),-2.)
    b=g.math("Jacobian diagonal","MULTIPLY",vdot(g,"Diagonal dot",g.vector_math("Adjacent edge sum","ADD",e0,e1),d),2.)
    c=g.math("Jacobian upper","MULTIPLY",vdot(g,"Upper dot",e1,dr),-2.)
    # Fixed rows are identity; fixed parameter steps = 0.
    row=g.switch("Identity fixed rows","VECTOR",internal,(0.,1.,0.),g.combine("Jacobian row",a,b,c))
    rhs=g.switch("Zero fixed rhs","FLOAT",internal,0.,g.math("Negative residual","MULTIPLY",r,-1.))
    coeff=store_point(g,"Record row",geo,SOLVER_ROW,"FLOAT_VECTOR",row)
    coeff=store_point(g,"Record rhs",coeff,SOLVER_RHS,"FLOAT",rhs)
    reduced=g.call("Linear PCR solve",pcr,geo=coeff,count=M)
    solved=reduced["geo_out"]
    # Backtracking always compares to this iteration's immutable table.
    li,lo,accepted=repeat_geo(g,"Backtracking search",12,geo)
    step=sample_point(g,"Read immutable Newton step",solved,read_point(g,"Step attribute",SOLVER_STEP,"FLOAT"),idx,"FLOAT")
    orig=sample_point(g,"Read immutable original u",geo,read_point(g,"Original parameter attribute",SOLVER_U,"FLOAT"),idx,"FLOAT")
    factor=g.math("Backtracking factor","POWER",.5,g.output(li,"Iteration"))
    trial_u=g.math("Proposed u","ADD",orig,g.math("Scaled Newton step","MULTIPLY",factor,step))
    # Enforce reflection symmetry on parameters for symmetric setbacks.
    mirror_idx=g.math("Reflected station index","SUBTRACT",g.math("Last station index","ADD",N,2.),idx)
    mirror_u=sample_point(g,"Reflected original u",geo,read_point(g,"Mirror original attribute",SOLVER_U,"FLOAT"),mirror_idx,"FLOAT")
    mirror_step=sample_point(g,"Reflected Newton step",solved,read_point(g,"Mirror step attribute",SOLVER_STEP,"FLOAT"),mirror_idx,"FLOAT")
    mirror_trial=g.math("Reflected proposed u","ADD",mirror_u,g.math("Reflected scaled step","MULTIPLY",factor,mirror_step))
    symmetric_u=g.math("Symmetric projection","MULTIPLY",g.math("Symmetric numerator","ADD",trial_u,g.math("One minus reflected","SUBTRACT",1.,mirror_trial)),.5)
    trial_u=g.switch("Preserve symmetry where applicable","FLOAT",sym,trial_u,symmetric_u)
    trial_u=g.switch("Only free parameters","FLOAT",internal,orig,trial_u)
    candidate=store_point(g,"Trial parameter table",geo,SOLVER_U,"FLOAT",trial_u)
    trial=measure("Check trial table",candidate)
    new_cost,new_valid,new_converged=trial["cost"],trial["valid"],trial["converged"]
    # Only strictly better valid candidates can replace accepted. Because
    # factors decrease, choose the best residual, not an unchecked update.
    best=measure("Check accepted table",accepted)
    best_cost,best_converged=best["cost"],best["converged"]
    improve=and_all(g,"Accept valid improvement",reduced["valid"],new_valid,
                g.boolean("Not already converged","NOT",best_converged),
                g.boolean("Improvement or target","OR",new_converged,g.compare("Lower cost","LESS_THAN",new_cost,best_cost)))
    chosen=g.switch("Accept or retain best valid table","GEOMETRY",improve,accepted,candidate)
    g.wire(lo,Geometry=chosen)
    active=and_all(g,"Continue solving",valid,g.boolean("Not yet converged","NOT",converged))
    g.wire(ro,Geometry=g.switch("Retain converged or invalid state","GEOMETRY",active,geo,g.output(lo,"Geometry")))
    final=g.output(ro,"Geometry")
    result=measure("Check final table",final)
    g.put(g.ins(o,"geo_out"),final);g.put(g.ins(o,"valid"),result["converged"]);g.put(g.ins(o,"spread"),result["spread"])
    return g


def build_general_guide(bpy,seed,bent,profile,solver):
    """Regular nondegenerate D04 candidate, canonical native Bevel topology.
    No sharp/zero/full-setback/half-turn claim. Failed solver output is diagnostic,
    never a hidden alternate curve. Existing scoped solver remains a regression.
    """
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),("s0","Effective Setback Before","DIST"),
            ("s1","Effective Setback After","DIST"),("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    g,i,o=stage(bpy,"D04 General profile candidate",fields,(("curve","Converged guide","GEO"),("candidate","Last numerical guide","GEO"),
             ("supported","Candidate scope","BOOL"),("valid","Numerical valid","BOOL"),("spread","Relative chord spread","FLOAT")))
    N=i["segments"];p=g.math("Profile magnitude","ABSOLUTE",i["profile"]);theta=g.math("Unsigned angle","ABSOLUTE",i["angle"])
    # Regular sharp and degenerate contracts will be separate representations,
    # not forced through a topology containing zero-length edges.
    supported=and_all(g,"Regular scope",
        g.compare("Positive angle","GREATER_THAN",theta,0.),g.compare("Before exact halfturn","LESS_THAN",theta,pi),
        g.compare("Non-sharp profile","LESS_THAN",p,1.),g.compare("At least one segment","GREATER_EQUAL",N,1,"INT"),
        g.compare("Positive before setback","GREATER_THAN",i["s0"],EPS_GUIDE),
        g.compare("Positive after setback","GREATER_THAN",i["s1"],EPS_GUIDE),
        g.compare("Nonnegative before shoulder","GREATER_EQUAL",g.math("Before shoulder","SUBTRACT",i["l0"],i["s0"]),0.),
        g.compare("Nonnegative after shoulder","GREATER_EQUAL",g.math("After shoulder","SUBTRACT",i["l1"],i["s1"]),0.))
    # One canonical Bevel input for all regular profiles; geometry retains
    # the proven five-point central vertex Bevel, connectivity and station IDs.
    s=g.call("Canonical five-point seed",seed,l0=2.,l1=2.,s0=1.,s1=1.,angle=pi/2)
    canon=g.call("Canonical native Bevel topology",bent,seed=s["seed"],l0=2.,l1=2.,s0=1.,s1=1.,angle=pi/2,profile=.5,segments=N)
    base=empty_when(g,"Supported canonical topology",supported,canon["curve"])
    to_mesh=g.node("Canonical point table","GeometryNodeCurveToMesh");g.wire(to_mesh,Curve=base)
    table=g.output(to_mesh,"Mesh")
    scale=g.math("Setback normalization scale","MAXIMUM",i["s0"],i["s1"])
    safe=g.switch("Safe normalized scale","FLOAT",g.compare("Scale positive","GREATER_THAN",scale,0.),1.,scale)
    a=g.math("Normalized before setback","DIVIDE",i["s0"],safe);b=g.math("Normalized after setback","DIVIDE",i["s1"],safe)
    n1=g.compare("One segment flat","EQUAL",N,1,"INT")
    magnitude=g.switch("One segment uses chord","FLOAT",n1,p,0.)
    result=g.call("Solve actual world chord lengths",solver,geo=table,s0=a,s1=b,angle=i["angle"],p=magnitude,segments=N)
    idx=g.output(g.node("Ordered station ID","GeometryNodeInputIndex"),"Index")
    u=sample_point(g,"Read solved u by station",result["geo_out"],read_point(g,"Read parameter",SOLVER_U,"FLOAT"),idx,"FLOAT")
    q=g.call("Evaluate converged profile",profile,u=u,s0=a,s1=b,angle=i["angle"],p=magnitude)["point"]
    # Reflect in normalized space, then reapply absolute scale/Corner.
    A=g.combine("Normalized A",g.math("Negative A","MULTIPLY",a,-1.),0.)
    tangent=g.combine("End direction",g.math("Cos Angle","COSINE",i["angle"]),g.math("Sin Angle","SINE",i["angle"]))
    B=vscale(g,"Normalized B",tangent,b)
    AB=g.vector_math("Normalized chord","SUBTRACT",B,A)
    dd=vdot(g,"Chord squared",AB,AB)
    chord_ok=g.compare("Distinct normalized bend endpoints","GREATER_THAN",dd,0.)
    div=g.switch("Safe chord squared","FLOAT",chord_ok,1.,dd)
    f=g.math("Projection factor","DIVIDE",vdot(g,"Projection numerator",g.vector_math("Point from A","SUBTRACT",q,A),AB),div)
    pro=g.vector_math("Projection onto chord","ADD",A,vscale(g,"Projection delta",AB,f))
    neg=g.vector_math("Reflect profile","SUBTRACT",vscale(g,"Twice projection",pro,2.),q)
    q=g.switch("Signed profile","VECTOR",g.compare("Negative profile","LESS_THAN",i["profile"],0.),q,neg)
    corner=g.combine("Actual virtual corner",i["l0"],0.)
    q=g.vector_math("Restore actual guide position","ADD",corner,vscale(g,"Denormalize profile",q,scale))
    # Fix exact endpoints and shoulders; these are not optimization variables.
    eidx=g.math("B index","ADD",N,1.);last=g.math("Guide End index","ADD",N,2.)
    for k,test,value in (
        ("Start",g.compare("Guide Start index","EQUAL",idx,0,"INT"),(0.,0.,0.)),
        ("A",g.compare("Bend Start index","EQUAL",idx,1,"INT"),g.combine("Actual A",g.math("Actual A X","SUBTRACT",i["l0"],i["s0"]),0.)),
        ("B",g.compare("Bend End index","EQUAL",idx,eidx,"INT"),g.vector_math("Actual B","ADD",corner,vscale(g,"Actual after setback",tangent,i["s1"]))),
        ("End",g.compare("Guide End index exact","EQUAL",idx,last,"INT"),g.vector_math("Actual End","ADD",corner,vscale(g,"Actual after length",tangent,i["l1"])))):
        q=g.switch("Exact "+k,"VECTOR",test,q,value)
    candidate=g.set_position("Restore ordered Bevel station positions",base,q)
    valid=and_all(g,"Candidate accepted",supported,canon["valid"],chord_ok,result["valid"])
    g.put(g.ins(o,"candidate"),candidate)
    g.put(g.ins(o,"curve"),empty_when(g,"Only converged regular guide",valid,candidate))
    g.put(g.ins(o,"supported"),supported);g.put(g.ins(o,"valid"),valid);g.put(g.ins(o,"spread"),result["spread"])
    return g


# G3-04 isolated guide representation. Tags are independent bit flags, not
# mutually exclusive roles; two boundaries may occupy the same station.
TAG_START=1
TAG_A=2
TAG_B=4
TAG_END=8
TAG_CORNER=16
GUIDE_TAG="Z_Bend_Tags"


def exact_tangent(g,key,angle):
    halfturn=g.compare(key+" exact halfturn","EQUAL",g.math(key+" abs","ABSOLUTE",angle),pi)
    x=g.switch(key+" canonical X","FLOAT",halfturn,g.math(key+" cosine","COSINE",angle),-1.)
    y=g.switch(key+" canonical Y","FLOAT",halfturn,g.math(key+" sine","SINE",angle),0.)
    return g.combine(key+" tangent",x,y),halfturn


def build_special_guide(bpy,seed,bent):
    """Exact sharp, straight, zero setback and defined collinear halfturn.
    Canonical native Bevel supplies the ordered topology. No solver fallback.
    """
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),("s0","Effective Before","DIST"),
            ("s1","Effective After","DIST"),("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    g,i,o=stage(bpy,"D04 Exact profile cases",fields,
        (("curve","Ordered raw guide","GEO"),("supported","Exact case","BOOL"),("valid","Defined case","BOOL"),
         ("collapse","Collapsed bend","BOOL"),("corner_idx","Sharp corner index","INT")))
    s0,s1,N=i["s0"],i["s1"],i["segments"]
    theta=i["angle"];p=g.math("Magnitude","ABSOLUTE",i["profile"])
    tangent,halfturn=exact_tangent(g,"End",theta)
    zero=g.compare("Zero angle","EQUAL",theta,0.)
    z0=g.compare("Zero before setback","EQUAL",s0,0.)
    z1=g.compare("Zero after setback","EQUAL",s1,0.)
    either_zero=g.boolean("Degenerate setback","OR",z0,z1)
    both_zero=g.boolean("Both setbacks zero","AND",z0,z1)
    n1=g.compare("One segment","EQUAL",N,1,"INT")
    sharp=g.compare("Exact sharp profile","EQUAL",p,1.)
    low=g.compare("Halfturn monotone profile","LESS_EQUAL",p,.5)
    equal=g.compare("Same setbacks","EQUAL",s0,s1)
    negative=g.compare("Negative requested","LESS_THAN",i["profile"],0.)
    nonflat=g.compare("Nonflat requested","GREATER_THAN",p,0.)
    angle_ok=g.compare("Angle inside inclusive range","LESS_EQUAL",g.math("Abs angle","ABSOLUTE",theta),pi)
    request_valid=and_all(g,"Input domain",angle_ok,g.compare("Profile inside range","LESS_EQUAL",p,1.),
        g.compare("Positive resolution","GREATER_EQUAL",N,1,"INT"),
        g.compare("Before nonnegative","GREATER_EQUAL",s0,0.),g.compare("After nonnegative","GREATER_EQUAL",s1,0.),
        g.compare("Before fits length","LESS_EQUAL",s0,i["l0"]),g.compare("After fits length","LESS_EQUAL",s1,i["l1"]))
    special=g.boolean("Straight or zero setback","OR",zero,either_zero)
    special=g.boolean("Or sharp","OR",special,sharp)
    special=g.boolean("Or one chord","OR",special,n1)
    special=g.boolean("Or exact halfturn","OR",special,halfturn)
    supported=and_all(g,"Exact supported",request_valid,special)
    # Only exact halfturn intermediate >.5 and <1 has unresolved retracing
    # equal-chord discretization. Do not substitute chord or uniform u.
    unresolved=and_all(g,"Unresolved halfturn intermediate",halfturn,
        g.boolean("Not monotone or sharp","NOT",g.boolean("Monotone or sharp","OR",low,sharp)),
        g.boolean("Not single chord","NOT",n1),g.boolean("Both setbacks positive","NOT",either_zero))
    undefined=and_all(g,"Undefined negative reflection",halfturn,equal,negative,nonflat,
        g.boolean("More than one segment","NOT",n1),g.boolean("Nondegenerate setbacks","NOT",either_zero))
    defined=and_all(g,"Defined exact branch",supported,g.boolean("No unresolved case","NOT",unresolved),
        g.boolean("No undefined reflection","NOT",undefined))
    # Positive collinear monotone halfturn uses evenly spaced X between A/B
    # because the continuous curve is monotone on that segment. A==B collapses.
    use_sharp=and_all(g,"Use two-leg sharp",sharp,g.boolean("Not one chord","NOT",n1),
        g.boolean("Nonzero angle","NOT",zero),g.boolean("Both setbacks positive for two-leg","NOT",either_zero))
    collapse=g.boolean("Straight or both zero","OR",zero,both_zero)
    half_collapse=and_all(g,"Exact collapsed halfturn chord",halfturn,equal,g.boolean("Not two-leg sharp","NOT",use_sharp))
    collapse=g.boolean("Collapsed bend","OR",collapse,half_collapse)
    # Candidate subdivision counts for ±1: minimize |s0/k - s1/(N-k)|.
    # Test only adjacent integers around continuous minimizer. Exact ties
    # choose lower k. This does not claim discrete mirror symmetry for odd N.
    scale=g.math("Normalize sharp allocation","MAXIMUM",s0,s1)
    safe_scale=g.switch("Safe scale","FLOAT",g.compare("Positive scale","GREATER_THAN",scale,0.),1.,scale)
    a=g.math("Normalized before","DIVIDE",s0,safe_scale);b=g.math("Normalized after","DIVIDE",s1,safe_scale)
    ab=g.math("Sum normalized spans","ADD",a,b)
    safe_ab=g.switch("Safe span sum","FLOAT",g.compare("Nonzero spans","GREATER_THAN",ab,0.),1.,ab)
    kstar=g.math("Continuous best split","MULTIPLY",N,g.math("Before share","DIVIDE",a,safe_ab))
    maxk=g.math("Maximum positive before count","MAXIMUM",g.math("N minus one","SUBTRACT",N,1.),1.)
    def clamp_k(key,k):return g.math(key+" high","MINIMUM",g.math(key+" low","MAXIMUM",k,1.),maxk)
    k0=clamp_k("Floor",g.math("Floor split","FLOOR",kstar))
    k1=clamp_k("Ceil",g.math("Ceil split","CEIL",kstar))
    def cost(key,k):
        m=g.math(key+" after positive divisor","MAXIMUM",g.math(key+" after segment count","SUBTRACT",N,k),1.)
        return g.math(key+" absolute imbalance","ABSOLUTE",g.math(key+" imbalance","SUBTRACT",
            g.math(key+" mean before","DIVIDE",a,k),g.math(key+" mean after","DIVIDE",b,m)))
    k=g.switch("Minimum sharp chord imbalance","FLOAT",g.compare("Upper strictly better","LESS_THAN",cost("Upper",k1),cost("Lower",k0)),k0,k1)
    # For a zero setback the unique virtual corner is A or B. For both
    # zero / straight it coincides with the collapsed bend station.
    corner_idx=g.switch("No interior sharp corner","INT",use_sharp,-1,g.math("Sharp corner index","ADD",k,1.))
    corner_idx=g.switch("Before zero corner","INT",z0,corner_idx,1)
    corner_idx=g.switch("After zero corner","INT",z1,corner_idx,g.math("B corner index","ADD",N,1.))
    corner_idx=g.switch("Collapsed virtual corner at A","INT",g.boolean("Straight or both zero corner","OR",zero,both_zero),corner_idx,1)
    # θ=0 has no sharp joint even if the virtual corner is a retained tag.
    # Preserve virtual Corner for later semantic alignment; no bend length.
    s=g.call("Canonical five point seed",seed,l0=2.,l1=2.,s0=1.,s1=1.,angle=pi/2)
    canon=g.call("Canonical native Bevel topology",bent,seed=s["seed"],l0=2.,l1=2.,s0=1.,s1=1.,angle=pi/2,profile=.5,segments=N)
    base=empty_when(g,"Only defined exact topology",defined,canon["curve"])
    idx=g.output(g.node("Station index","GeometryNodeInputIndex"),"Index")
    j=g.math("Bend station number","SUBTRACT",idx,1.)
    eidx=g.math("B index","ADD",N,1.);last=g.math("End index","ADD",N,2.)
    C=g.combine("Virtual corner",i["l0"],0.)
    A=g.combine("Before relative A",g.math("Negative before","MULTIPLY",s0,-1.),0.)
    B=vscale(g,"After relative B",tangent,s1)
    chord=g.vector_math("AB delta","SUBTRACT",B,A)
    t=g.math("Uniform chord parameter","DIVIDE",j,g.math("Safe N","MAXIMUM",N,1.))
    line=g.vector_math("Chord point","ADD",A,vscale(g,"Chord displacement",chord,t))
    tk=g.math("Before leg parameter","DIVIDE",j,k)
    before=vscale(g,"Before leg position",A,g.math("Remainder before","SUBTRACT",1.,tk))
    after=vscale(g,"After leg position",B,g.math("After leg parameter","DIVIDE",
        g.math("After corner station","SUBTRACT",j,k),g.math("Safe after count","MAXIMUM",g.math("After count","SUBTRACT",N,k),1.)))
    qsharp=g.switch("Piecewise sharp position","VECTOR",g.compare("Station before or at corner","LESS_EQUAL",j,k),after,before)
    # Reflection after asymmetric geometry. At exact antiparallel unequal
    # setbacks the line is the X axis, hence reflection leaves qsharp intact.
    dd=vdot(g,"Chord length squared",chord,chord)
    denom=g.switch("Safe reflection denominator","FLOAT",g.compare("Nonzero chord squared","GREATER_THAN",dd,0.),1.,dd)
    proj=g.vector_math("Projection on chord","ADD",A,vscale(g,"Projection displacement",chord,
          g.math("Projection factor","DIVIDE",vdot(g,"Projection dot",g.vector_math("From A","SUBTRACT",qsharp,A),chord),denom)))
    reflected=g.vector_math("Reflected sharp","SUBTRACT",vscale(g,"Twice projection",proj,2.),qsharp)
    qsharp=g.switch("Signed sharp profile","VECTOR",negative,qsharp,reflected)
    q=g.switch("Chord or mandatory sharp","VECTOR",use_sharp,line,qsharp)
    q=g.switch("True collapse","VECTOR",collapse,q,A)
    q=g.switch("Zero angle virtual corner","VECTOR",zero,q,(0.,0.,0.))
    q=g.vector_math("Actual position","ADD",C,q)
    actual_a=g.vector_math("A with corner","ADD",C,A);actual_b=g.vector_math("B with corner","ADD",C,B)
    actual_a=g.switch("Straight A at corner","VECTOR",zero,actual_a,C)
    actual_b=g.switch("Straight B at corner","VECTOR",zero,actual_b,C)
    # Explicit endpoint assignment prevents represented rounding drift.
    for key,condition,value in (
        ("Start",g.compare("Start index","EQUAL",idx,0,"INT"),(0.,0.,0.)),
        ("A",g.compare("A index","EQUAL",idx,1,"INT"),actual_a),
        ("B",g.compare("B index exact","EQUAL",idx,eidx,"INT"),actual_b),
        ("End",g.compare("End index exact","EQUAL",idx,last,"INT"),g.vector_math("Actual guide end","ADD",C,vscale(g,"End displacement",tangent,i["l1"])))):
        q=g.switch("Exact "+key,"VECTOR",condition,q,value)
    raw=g.set_position("Replace canonical stations with exact profile",base,q)
    reflection_needed=and_all(g,"Reflection required",use_sharp,negative)
    reflection_ok=g.boolean("Reflection axis available","OR",g.boolean("Reflection not required","NOT",reflection_needed),
        g.compare("Required reflection chord positive","GREATER_THAN",dd,0.))
    valid=and_all(g,"Exact topology valid",defined,canon["valid"],reflection_ok)
    for key,value in (("curve",empty_when(g,"Valid exact raw guide",valid,raw)),("supported",supported),
                     ("valid",valid),("collapse",collapse),("corner_idx",corner_idx)):
        g.put(g.ins(o,key),value)
    return g


def build_station_pair(bpy):
    """D05 variable guide stations: remove declared adjacent zero spans only.
    Preserve all distinct traversal stations, even at identical spatial XYZ.
    Future-cut epsilon dedup (Q85) is a later plan operation, not a weld here.
    """
    fields=(("curve","Raw ordered guide","GEO"),("segments","Segments","INT"),("collapse","Collapsed bend","BOOL"),
            ("corner_idx","Corner index","INT"),("drop_start","Zero start shoulder","BOOL"),("drop_end","Zero end shoulder","BOOL"))
    g,i,o=stage(bpy,"D05 Ordered semantic guide pair",fields,
        (("curve_out","Reduced curve","GEO"),("bent","Bent Guide","GEO"),("flat","Flat Guide","GEO"),
         ("length","Guide length","DIST"),("valid","Station validity","BOOL")))
    idx=g.output(g.node("Original station index","GeometryNodeInputIndex"),"Index")
    N=i["segments"];B=g.math("B index","ADD",N,1.);last=g.math("End index","ADD",N,2.)
    start=g.compare("Original Start","EQUAL",idx,0,"INT")
    a=g.compare("Original A","EQUAL",idx,1,"INT")
    b=g.compare("Original B","EQUAL",idx,B,"INT")
    end=g.compare("Original End","EQUAL",idx,last,"INT")
    b_rep=g.switch("B representative","BOOLEAN",i["collapse"],b,a)
    tag_start=g.switch("Start representative","BOOLEAN",i["drop_start"],start,a)
    tag_end=g.switch("End representative","BOOLEAN",i["drop_end"],end,b_rep)
    tag_corner=g.compare("Corner station","EQUAL",idx,i["corner_idx"],"INT")
    tag_corner=g.switch("Corner follows collapsed bend","BOOLEAN",i["collapse"],tag_corner,
                         g.boolean("Represent actual collapsed corner","AND",a,g.compare("Corner exists","GREATER_EQUAL",i["corner_idx"],0,"INT")))
    tags=0
    for flag,cond in ((TAG_START,tag_start),(TAG_A,a),(TAG_B,b_rep),(TAG_END,tag_end),(TAG_CORNER,tag_corner)):
        tags=g.math("Accumulate tag "+str(flag),"ADD",tags,g.switch("Tag "+str(flag),"INT",cond,0,flag))
    curve=store_point(g,"Capture all semantic tags",i["curve"],GUIDE_TAG,"INT",tags)
    collapsed_tail=and_all(g,"Remove later collapsed bend stations",i["collapse"],
       g.compare("After A","GREATER_THAN",idx,1,"INT"),g.compare("Through B","LESS_EQUAL",idx,B,"INT"))
    drop=and_all(g,"Remove zero start shoulder",start,i["drop_start"])
    drop=g.boolean("Or zero end shoulder","OR",drop,and_all(g,"Remove coincident End",end,i["drop_end"]))
    drop=g.boolean("Or collapsed bend tail","OR",drop,collapsed_tail)
    reduced=g.delete("Remove only declared consecutive duplicate points",curve,"POINT","ALL",drop)
    size=g.node("Reduced spline size","GeometryNodeAttributeDomainSize",component="CURVE");g.wire(size,Geometry=reduced)
    param=g.node("Measured traversal length field","GeometryNodeSplineParameter")
    reduced=store_point(g,"Capture immutable station distance",reduced,"Z_Bend_S","FLOAT",g.output(param,"Length"))
    reduced=store_point(g,"Capture new ordered station ID",reduced,"Z_Bend_Station","INT",idx)
    length=g.node("Measured polygonal length","GeometryNodeCurveLength");g.wire(length,Curve=reduced)
    L=g.output(length,"Length")
    # Validate actual represented station distances, not just input sizes:
    # convert to mesh table, sample next S, require strictly positive gaps.
    wire=g.node("Verify represented station mesh","GeometryNodeCurveToMesh");g.wire(wire,Curve=reduced)
    mesh=g.output(wire,"Mesh");ms=g.node("Check wire table","GeometryNodeAttributeDomainSize",component="MESH");g.wire(ms,Geometry=mesh)
    cnt=g.output(ms,"Point Count")
    ss=read_point(g,"Stored S","Z_Bend_S","FLOAT")
    nxt=sample_point(g,"Next S",mesh,ss,g.math("Next index","ADD",idx,1.),"FLOAT")
    gap=g.math("Represented station gap","SUBTRACT",nxt,ss)
    active=g.compare("Has next station","LESS_THAN",idx,g.math("Last reduced point index","SUBTRACT",cnt,1.),"INT")
    valid=and_all(g,"Reduced valid guide",g.compare("One ordered spline","EQUAL",g.output(size,"Spline Count"),1,"INT"),
        g.compare("At least two stations","GREATER_EQUAL",cnt,2,"INT"),g.compare("Finite positive length","GREATER_THAN",L,0.),
        g.compare("Representable length","LESS_EQUAL",L,3.402823e38),
        g.compare("All actual station gaps positive","GREATER_THAN",point_stat(g,"Minimum represented gap",mesh,gap,active,"Min"),0.))
    curve_valid=empty_when(g,"Reject nonrepresentable guide",valid,reduced)
    flat=g.set_position("Unfold actual traversal",curve_valid,g.combine("Flat X",read_point(g,"Read immutable S","Z_Bend_S","FLOAT"),0.))
    for key,geo in (("bent",curve_valid),("flat",flat)):
        n=g.node("Output "+key+" mesh","GeometryNodeCurveToMesh");g.wire(n,Curve=geo);g.put(g.ins(o,key),g.output(n,"Mesh"))
    g.put(g.ins(o,"curve_out"),curve_valid);g.put(g.ins(o,"length"),L);g.put(g.ins(o,"valid"),valid)
    return g


def build_guide_pair_candidate(bpy,general,special,pair):
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),("s0","Effective Setback Before","DIST"),
        ("s1","Effective Setback After","DIST"),("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    g,i,o=stage(bpy,"D04 D05 Unified guide candidate",fields,
        (("bent","Bent Guide","GEO"),("flat","Flat Guide","GEO"),("curve","Ordered guide curve","GEO"),("valid","Guide valid","BOOL"),("length","Length","DIST")))
    regular=g.call("Regular numerical guide",general,**i)
    exact=g.call("Exact mathematical cases",special,**i)
    # Dispatch on requested mathematics, not a failure of the other solver.
    e=exact["supported"]
    raw=g.switch("Choose by exact case", "GEOMETRY",e,regular["curve"],exact["curve"])
    collapse=g.switch("Collapse declared", "BOOLEAN",e,False,exact["collapse"])
    corner=g.switch("Corner declared","INT",e,-1,exact["corner_idx"])
    zero=g.compare("Angle zero","EQUAL",i["angle"],0.)
    z0=g.switch("Zero start shoulder","BOOLEAN",zero,g.compare("Start exhausted","EQUAL",i["l0"],i["s0"]),g.compare("Zero incoming length","EQUAL",i["l0"],0.))
    z1=g.switch("Zero end shoulder","BOOLEAN",zero,g.compare("End exhausted","EQUAL",i["l1"],i["s1"]),g.compare("Zero outgoing length","EQUAL",i["l1"],0.))
    r=g.call("Reduce semantic stations and unfold",pair,curve=raw,segments=i["segments"],collapse=collapse,corner_idx=corner,drop_start=z0,drop_end=z1)
    valid=g.boolean("Guide stages both valid","AND",g.switch("Selected stage valid","BOOLEAN",e,regular["valid"],exact["valid"]),r["valid"])
    for k,v in (("bent",r["bent"]),("flat",r["flat"]),("curve",r["curve_out"]),("length",r["length"]),("valid",valid)):
        g.put(g.ins(o,k),v)
    return g


def build_flat_guide(bpy):
    """D05: keep ordered station IDs, accumulate true polygonal arc length.
    Input contract is ONE ordered open poly curve; no resampling or new grid.
    """
    g,i,o=stage(bpy,"D05 Matching Flat Guide",(("curve","Ordered Bent Curve","GEO"),("segments","Bend Segments","INT")),
        (("bent","Bent Guide","GEO"),("flat","Flat Guide","GEO"),("length","Guide Length","DIST")))
    param=g.node("Cumulative actual edge lengths","GeometryNodeSplineParameter")
    s=g.output(param,"Length")
    idx=g.output(g.node("Stable ordered station ID","GeometryNodeInputIndex"),"Index")
    bend_end=g.math("Bend End Station","ADD",i["segments"],1.)
    last=g.math("Guide End Station","ADD",i["segments"],2.)
    # Scoped D04 topology: two nonzero shoulders and N bevel segments.
    role=3
    for k,value,code in (("Guide Start",0,1),("Bend Start",1,2),("Bend End",bend_end,4),("Guide End",last,5)):
        role=g.switch("Role "+k,"INT",g.compare("Is "+k,"EQUAL",idx,value,"INT"),role,code)
    curve=store_point(g,"Capture ordered Station",i["curve"],"Z_Bend_Station","INT",idx)
    curve=store_point(g,"Capture semantic Role",curve,"Z_Bend_Role","INT",role)
    curve=store_point(g,"Capture immutable S",curve,"Z_Bend_S","FLOAT",s)
    length=g.node("Measured polygonal guide length","GeometryNodeCurveLength");g.wire(length,Curve=curve)
    named=g.node("Read captured S","GeometryNodeInputNamedAttribute",data_type="FLOAT");g.wire(named,Name="Z_Bend_S")
    flat=g.set_position("Unfold to X without resampling",curve,g.combine("Flat station X",g.output(named,"Attribute"),0.))
    for key,geometry in (("bent",curve),("flat",flat)):
        n=g.node("Wire mesh "+key,"GeometryNodeCurveToMesh");g.wire(n,Curve=geometry)
        g.put(g.ins(o,key),g.output(n,"Mesh"))
    g.put(g.ins(o,"length"),g.output(length,"Length"))
    return g



# G3-05: fixed/automatic Mapping in an isolated native GN pipeline.
# One immutable station table and one paired knot table; no mesh deformation.
MAP_X="Z_Bend_X"
MAP_S="Z_Bend_S"
MAP_ROLE="Z_Bend_MapRole"


def build_affine_map_field(bpy):
    """Map scalar field through protected ends + one proportional free class.

    Domain may be source X or target S; swapping intervals yields the inverse.
    Outside the occupied interval continue 1:1. Denominator is guarded;
    validity of the actual represented intervals is owned by the caller.
    """
    g=Graph(bpy,"Z-Bend | D06 Piecewise affine field","D06 Piecewise affine field")
    keys=(("x","Coordinate"),("a","Domain start"),("b","Domain end"),("q","Image start"),
          ("r","Image end"),("f0","Protected start length"),("f1","Protected end length"),
          ("cx","Free reference domain coordinate"),("cy","Free reference image coordinate"))
    for k,label in keys:g.interface(k,label,"FLOAT",field=(k=="x"))
    g.interface("center","Use interior reference","BOOL")
    g.interface("value","Mapped coordinate","FLOAT","OUTPUT")
    i0=g.inputs();o=g.outputs();i={k:g.outs(i0,k) for k,_ in keys};i["center"]=g.outs(i0,"center")
    a,b,q,r,f0,f1=[i[k] for k in ("a","b","q","r","f0","f1")]
    u=g.math("Domain start protected boundary","ADD",a,f0)
    v=g.math("Domain end protected boundary","SUBTRACT",b,f1)
    U=g.math("Image start protected boundary","ADD",q,f0)
    V=g.math("Image end protected boundary","SUBTRACT",r,f1)
    free=g.math("Domain free span","SUBTRACT",v,u)
    safe=g.switch("Guard zero free span","FLOAT",g.compare("Positive free span","GREATER_THAN",free,0.),1.,free)
    t=g.math("Free fraction","DIVIDE",g.math("From free start","SUBTRACT",i["x"],u),safe)
    middle=g.math("Free image","ADD",U,g.math("Scale free fraction","MULTIPLY",
        g.math("Image free span","SUBTRACT",V,U),t))
    # Same affine class, evaluated about the known anchor instead of the
    # distant start. This avoids catastrophic loss when inverse slope is large.
    # Endpoint identities below still use the very same paired boundaries.
    centered=g.math("Free image from interior reference","ADD",i["cy"],g.math("Scale relative to interior reference","MULTIPLY",
        g.math("Free slope","DIVIDE",g.math("Centered image free span","SUBTRACT",V,U),safe),
        g.math("From interior reference","SUBTRACT",i["x"],i["cx"])))
    middle=g.switch("Stable free reference","FLOAT",i["center"],middle,centered)
    left=g.math("Protected and outside start","ADD",q,g.math("Signed offset from start","SUBTRACT",i["x"],a))
    right=g.math("Protected and outside end","ADD",r,g.math("Signed offset from end","SUBTRACT",i["x"],b))
    result=g.switch("End branch","FLOAT",g.compare("At or beyond end protection","GREATER_EQUAL",i["x"],v),middle,right)
    result=g.switch("Start branch","FLOAT",g.compare("At or before start protection","LESS_EQUAL",i["x"],u),result,left)
    # Explicit boundary identities, avoiding a second rounding of q+f0.
    result=g.switch("Exact free start","FLOAT",g.compare("Exactly free start","EQUAL",i["x"],u),result,U)
    result=g.switch("Exact free end","FLOAT",g.compare("Exactly free end","EQUAL",i["x"],v),result,V)
    result=g.switch("Exact start","FLOAT",g.compare("Exactly domain start","EQUAL",i["x"],a),result,q)
    result=g.switch("Exact end","FLOAT",g.compare("Exactly domain end","EQUAL",i["x"],b),result,r)
    g.put(g.ins(o,"value"),result)
    return g


def tag_flag(g,key,bits,flag):
    # Exact on the small nonnegative integer flag combinations used in D05.
    val=g.math(key+" quotient floor","FLOOR",g.math(key+" divide","DIVIDE",bits,float(flag)))
    return g.compare(key+" flag set","EQUAL",g.math(key+" low bit","FLOORED_MODULO",val,2.),1.)



def limit_input_pair(g,key,length,x,y):
    """R42: only a conflicting two-sided INPUT pair gets the 0.02 allowance.
    Single positive input stays intact; zero remains inactive.
    Scale safely using the maximum magnitude, without summing huge raw values.
    Physical limits and represented topology are separate.
    """
    both=and_all(g,key+" both positive",g.compare(key+" start active","GREATER_THAN",x,0.),
                 g.compare(key+" end active","GREATER_THAN",y,0.))
    cap=g.math(key+" pair capacity","MAXIMUM",0.,g.math(key+" input allowance","SUBTRACT",length,RESERVE))
    largest=g.math(key+" largest request","MAXIMUM",x,y)
    divisor=g.switch(key+" safe maximum","FLOAT",g.compare(key+" positive maximum","GREATER_THAN",largest,0.),1.,largest)
    ratios=[g.math(key+" normalized "+k,"DIVIDE",v,divisor) for k,v in (("start",x),("end",y))]
    total=g.math(key+" normalized sum","ADD",*ratios)
    unit=g.math(key+" allowed unit","DIVIDE",cap,g.switch(key+" safe total","FLOAT",g.compare(key+" positive total","GREATER_THAN",total,0.),1.,total))
    changed=and_all(g,key+" conflicting input pair",both,g.compare(key+" exceeds input capacity","GREATER_THAN",largest,unit))
    a,b=[g.switch(key+" effective "+k,"FLOAT",changed,v,g.math(key+" proportional "+k,"MULTIPLY",n,unit)) for k,v,n in zip(("start","end"),(x,y),ratios)]
    return a,b,changed


def direction_violation(g,i,k,d,req,active):
    or_=lambda k,x,y:g.boolean(k,"OR",x,y)
    previous=and_all(g,k+" previous violation",g.compare(k+" rule Previous","EQUAL",i["rule"],0,"INT"),
        g.compare(k+" exceeds request","GREATER_THAN",d,req))
    next_=and_all(g,k+" next violation",g.compare(k+" rule Next","EQUAL",i["rule"],2,"INT"),
        g.compare(k+" below request","LESS_THAN",d,req))
    return and_all(g,k+" active violation",active,or_(k+" direction mismatch",previous,next_))


def best_station_pair(g,i,pair,d0,d1,total,prefer_sym,short_start,short_end,idx,extra=()):
    """Common Previous / Nearest / Next order on physically compatible guide rows."""
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    abs_=lambda k,x:g.math(k,"ABSOLUTE",x)
    violations=add("Count directional violations",direction_violation(g,i,"Start",d0,i["m0"],i["active0"]),direction_violation(g,i,"End",d1,i["m1"],i["active1"]))
    sym=g.switch("Symmetry priority","FLOAT",and_all(g,"Asymmetry in applicable tier",prefer_sym,g.compare("Unequal pair","NOT_EQUAL",d0,d1)),0.,1.)
    e0=abs_("Start absolute distance",sub("Start difference",d0,i["m0"]));e1=abs_("End absolute distance",sub("End difference",d1,i["m1"]))
    both=and_all(g,"Both sides active",i["active0"],i["active1"])
    longer=g.switch("Longer side distance","FLOAT",g.compare("Start shoulder longer","GREATER_THAN",short_start,short_end),
        g.switch("End shoulder longer","FLOAT",g.compare("End longer","GREATER_THAN",short_end,short_start),0.,e1),e0)
    longer=g.switch("No long side priority on single active","FLOAT",both,0.,longer)
    req_sum=add("Total clamped request",i["m0"],i["m1"])
    def ratio(k,x,y):
        return g.math(k,"DIVIDE",x,g.switch(k+" safe denominator","FLOAT",g.compare(k+" positive denominator","GREATER_THAN",y,0.),1.,y))
    share=abs_("Absolute share error",sub("Share difference",ratio("Candidate start share",d0,total),ratio("Requested start share",i["m0"],req_sum)))
    share=g.switch("Undefined nonzero-request proportion","FLOAT",and_all(g,"Undefined ratio",eq("Candidate zero total",total,0.),
        g.compare("Request nonzero","GREATER_THAN",req_sum,0.)),share,2.)
    share=g.switch("No proportion priority on single active","FLOAT",both,0.,share)
    # Exact global lexicographic rank: each tier filters the minimum from the
    # whole current candidate row plus its incumbent. For exact ordering this
    # yields the same winner as exhaustive comparison; no pairwise epsilon.
    for key,metric in (("Direction count",violations),("Applicable symmetry",sym),("Distance",add("Total absolute distance",e0,e1)),
                       ("Long shoulder tie",longer),("Proportions tie",share),("Smaller total",total),("Smaller start",d0),*extra):
        best=point_stat(g,"Best "+key,pair,metric,output="Min")
        pair=g.delete("Retain global minimum "+key,pair,"POINT","ALL",g.compare("Not minimum "+key,"NOT_EQUAL",metric,best))
    # The same pair can be carried twice (incumbent and current row); keep
    # exactly one identical winner record. No geometric weld.
    pair=g.delete("One winning record",pair,"POINT","ALL",g.compare("Only first winner","NOT_EQUAL",idx,0,"INT"))
    return pair


def build_snap_straights(bpy, *, freeze_fit=False, exterior=False):
    """Finite represented station rank, before any shape change.
    Linear candidate storage per row (outer Repeat over Start stations).
    All comparisons are exact in the represented fields; near-equality
    tolerance certification remains open, not a new product tolerance.
    """
    fields=(("guide","Immutable station guide","GEO"),("A","Original bend start","FLOAT"),("B","Original bend end","FLOAT"),
         ("length","Reference length","FLOAT"),("ai","Bend start index","INT"),("bi","Bend end index","INT"),
         ("m0","Clamped start request","FLOAT"),("m1","Clamped end request","FLOAT"),
         ("active0","Original start active","BOOL"),("active1","Original end active","BOOL"),("rule","Snap rule","INT"))
    if exterior and not freeze_fit:raise ValueError("Exterior rank is Freeze only")
    if freeze_fit:
        fields+=(("source_span","Source span","FLOAT"),("shoulder0","Actual start shoulder","FLOAT"),("shoulder1","Actual end shoulder","FLOAT"))
    if exterior:fields+=(("target_span","Requested occupied target span","FLOAT"),)
    g,i,o=stage(bpy,"D06 Fixed exterior Freeze pair rank" if exterior else "D06 Fit Freeze pair rank" if freeze_fit else "D06 Before Margins pair rank",fields,
        (("found","Compatible pair found","BOOL"),("u","Chosen start S","FLOAT"),("v","Chosen end S","FLOAT"),
         ("m0_out","Chosen start distance","FLOAT"),("m1_out","Chosen end distance","FLOAT"),
         ("violations","Direction violations","INT"),("symmetric_grid","Exact reflected grid","BOOL")))
    A,B=i["A"],i["B"];guide=i["guide"]
    ss=read_point(g,"Immutable S",MAP_S,"FLOAT")
    idx=g.output(g.node("Point index","GeometryNodeInputIndex"),"Index")
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    not_=lambda k,x:g.boolean(k,"NOT",x)
    or_=lambda k,x,y:g.boolean(k,"OR",x,y)
    # Exact represented reflection. Never classify a near-symmetric grid as
    # symmetric using either cutter or guide-dedup epsilon.
    inside=and_all(g,"Before bend station range",g.compare("After A index","GREATER_EQUAL",idx,i["ai"],"INT"),
        g.compare("Before B index","LESS_EQUAL",idx,i["bi"],"INT"))
    mirror=sub("Reflected station index",add("Bend endpoint indices",i["ai"],i["bi"]),idx)
    other=sample_point(g,"Reflected immutable S",guide,ss,mirror,"FLOAT")
    mismatch=g.switch("Reflection mismatch","FLOAT",eq("Equal reflected distances",sub("Distance from A",ss,0. if exterior else A),sub("Mirror distance from B",i["length"] if exterior else B,other)),1.,0.)
    symmetric=eq("Exact before grid reflection",point_stat(g,"Any asymmetric represented station",guide,mismatch,inside),0.)
    prefer_sym=and_all(g,"Applicable symmetry",symmetric,i["active0"],i["active1"],eq("Symmetric request",i["m0"],i["m1"]))
    count=add("Candidate count",sub("Number of bend edges",i["bi"],i["ai"]),1.)
    # Scan one Start row at a time. Incumbent is a single candidate point.
    empty=g.delete("Empty incumbent",guide,"POINT","ALL",True)
    ri,ro,prev=repeat_geo(g,"Scan original start stations",count,empty)
    j=add("Start station index",i["ai"],g.output(ri,"Iteration"))
    u=sample_point(g,"This original Start boundary",guide,ss,j,"FLOAT")
    line=g.node("One row of End candidates","GeometryNodeMeshLine");g.wire(line,Count=count)
    v=sample_point(g,"Each original End boundary",guide,ss,add("End station index",i["ai"],idx),"FLOAT")
    if exterior:
        # Inactive sides have a fixed occupied endpoint, not an extra Snap station.
        u=g.switch("Inactive Start endpoint","FLOAT",i["active0"],A,u)
        v=g.switch("Inactive End endpoint","FLOAT",i["active1"],B,v)
    row=g.set_position("Candidate pair coordinates",g.output(line,"Mesh"),g.combine("Actual immutable U V",u,v))
    pair=g.join("One candidate row and previous winner",row,prev)
    U,V,_=g.xyz("Read actual candidate boundaries",g.output(g.node("Pair coordinates","GeometryNodeInputPosition"),"Position"))
    d0=sub("Candidate Start conversion",U,A);d1=sub("Candidate End conversion",B,V)
    available=i["target_span"] if exterior else sub("Bend length",B,A)
    total=add("Candidate total conversion",d0,d1)
    # Snap operates on the normalized requests, not the reserve. Only actual
    # nonoverlap and physical Freeze compatibility constrain candidate pairs.
    physical=True
    if freeze_fit:
        source=i["source_span"]
        minspan=g.math("Shorter occupied interval","MINIMUM",available,source)
        below=g.compare("Less than physical capacity","LESS_THAN",total,minspan)
        full=and_all(g,"Entire equal intervals can be frozen",eq("Equal occupied lengths",source,available),eq("Full physical coverage",total,minspan))
        physical=or_("Positive free interval or exact full identity",below,full)
    keep=and_all(g,"Hard-compatible pair",
        g.compare("Start inside bend","GREATER_EQUAL",U,A),g.compare("End inside bend","LESS_EQUAL",V,B),
        g.compare("Nonoverlap","LESS_EQUAL",U,V),
        or_("Start inactive stays A",i["active0"],eq("Inactive Start identity",U,A)),
        or_("End inactive stays B",i["active1"],eq("Inactive End identity",V,B)),physical)
    pair=g.delete("Only compatible candidates",pair,"POINT","ALL",not_("Exclude incompatible",keep))
    short_end=i["shoulder1"] if freeze_fit else sub("Actual before end shoulder",i["length"],B)
    short_start=i["shoulder0"] if freeze_fit else A
    pair=best_station_pair(g,i,pair,d0,d1,total,prefer_sym,short_start,short_end,idx)
    g.wire(ro,Geometry=pair)
    result=g.output(ro)
    size=g.node("Winning row count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=result)
    found=g.compare("Winner exists","EQUAL",g.output(size,"Point Count"),1,"INT")
    P=sample_point(g,"Winner U V",result,g.output(g.node("Winner position","GeometryNodeInputPosition"),"Position"),0,"FLOAT_VECTOR")
    u,v,_=g.xyz("Winner boundaries",P)
    d0=sub("Winner Start conversion",u,A);d1=sub("Winner End conversion",B,v)
    count_v=add("Winner direction count",direction_violation(g,i,"Winner Start",d0,i["m0"],i["active0"]),direction_violation(g,i,"Winner End",d1,i["m1"],i["active1"]))
    for k,x in (("found",found),("u",u),("v",v),("m0_out",d0),("m1_out",d1),("violations",count_v),("symmetric_grid",symmetric)):
        g.put(g.ins(o,k),x)
    return g


def straight_margin_conversions(g,A,B,L,m0,m1):
    """R33/Q139: convert endpoint minima to additional profile lengths."""
    return (g.math("Start conversion beyond existing shoulder","MAXIMUM",0.,
                   g.math("Requested minus original start shoulder","SUBTRACT",m0,A)),
            g.math("End conversion beyond existing shoulder","MAXIMUM",0.,
                   g.math("Requested minus original end shoulder","SUBTRACT",m1,
                          g.math("Original end shoulder length","SUBTRACT",L,B))))


def build_straight_margins(bpy,selector=None, *, arc_requests=False):
    """D06 pre-Mapping geometry, one ordered wire table.

    Public Distance is the minimum reference shoulder length from the
    outer endpoint (R33). arc_requests is for historical internal stage
    regression fixtures expressed directly in profile-conversion lengths.

    The reference S is preserved, not re-measured to move retained stations.
    At contact the straight continues the outside edge. Only a strict
    crossing changes direction. Interior indexing always uses the inside edge.
    Old before-margin geometry remains immutable; after-margin IDs are new.
    """
    fields=(("before_bent","Before Bent Guide","GEO"),("before_flat","Before Flat Guide","GEO"),
        ("before_valid","Before guide valid","BOOL"),("before_length","Guide length","DIST"),
        ("m0","Start margin request","DIST"),("m1","End margin request","DIST"),("snap","Snap Straights","BOOL"))
    outputs=(("bent","After Bent Guide","GEO"),("flat","After Flat Guide","GEO"),
         ("length","Guide length","DIST"),("valid","After guide valid","BOOL"),("supported","Scope supported","BOOL"),
         ("m0_out","Effective start margin","DIST"),("m1_out","Effective end margin","DIST"))
    if selector is not None:
        fields+=(("rule","Snap rule","INT"),)
        outputs+=(("snap_found","Snap pair found","BOOL"),("violations","Direction violations","INT"),("sym_grid","Exact symmetric grid","BOOL"))
    g,i,o=stage(bpy,"D06 Straight Margins candidate",fields,outputs)
    geo=i["before_bent"];L=i["before_length"]
    ss=read_point(g,"Before station S",MAP_S,"FLOAT");tags=read_point(g,"Before tags",GUIDE_TAG,"INT")
    idx=g.output(g.node("Point index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Position","GeometryNodeInputPosition"),"Position")
    size=g.node("Before table size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=geo)
    last=g.math("Last before index","SUBTRACT",g.output(size,"Point Count"),1.)
    sel_a=tag_flag(g,"Before A",tags,TAG_A);sel_b=tag_flag(g,"Before B",tags,TAG_B)
    A=point_stat(g,"Before A distance",geo,ss,sel_a,"Max");B=point_stat(g,"Before B distance",geo,ss,sel_b,"Max")
    ai=point_stat(g,"Before A index",geo,idx,sel_a,"Max");bi=point_stat(g,"Before B index",geo,idx,sel_b,"Max")
    bend=g.math("Original bend length","SUBTRACT",B,A)
    # Normalize the two public endpoint lengths BEFORE converting to arc
    # deficits; the historical arc_requests fixture supplies arc distances.
    x,y,_=limit_input_pair(g,"Straight input",bend if arc_requests else L,i["m0"],i["m1"])
    requested=(x,y) if arc_requests else straight_margin_conversions(g,A,B,L,x,y)
    m0,m1=[g.math("Physical extent "+k,"MINIMUM",v,bend) for k,v in zip(("start","end"),requested)]
    request=g.math("Maximum margin conversion request","MAXIMUM",m0,m1)
    active=g.compare("Positive request","GREATER_THAN",request,0.)
    supported=g.boolean("No active Snap Straights","NOT",g.boolean("Active snapped margin request","AND",active,i["snap"]))
    U=g.switch("Reached original B exactly","FLOAT",g.compare("All start conversion","EQUAL",m0,bend),g.math("Retained start station","ADD",A,m0),B)
    V=g.switch("Reached original A exactly","FLOAT",g.compare("All end conversion","EQUAL",m1,bend),g.math("Retained end station","SUBTRACT",B,m1),A)
    if not arc_requests:
        # Avoid subtracting and adding the natural shoulder at an exact vertex.
        U=g.switch("Direct start coordinate","FLOAT",and_all(g,"Moving inside from start",
            g.compare("Beyond A","GREATER_THAN",x,A),g.compare("Not beyond B","LESS_EQUAL",x,B)),U,x)
        V=g.switch("Direct end coordinate","FLOAT",and_all(g,"Moving inside from end",
            g.compare("Inside B","GREATER_THAN",m1,0.),g.compare("Not through A","LESS_THAN",m1,bend)),V,
            g.math("Distance from end","SUBTRACT",L,y))
    if selector is not None:
        snap_on=and_all(g,"Active Snap request",i["snap"],active,i["before_valid"])
        rule_ok=and_all(g,"Snap rule valid",g.compare("Rule lower","GREATER_EQUAL",i["rule"],0,"INT"),g.compare("Rule upper","LESS_EQUAL",i["rule"],2,"INT"))
        supported=g.boolean("Inactive Snap or supported rule","OR",g.boolean("Snap inactive","NOT",snap_on),rule_ok)
        r=g.call("Rank immutable before-margin stations",selector,guide=geo,A=A,B=B,length=L,ai=ai,bi=bi,m0=m0,m1=m1,
            active0=g.compare("Start conversion requested","GREATER_THAN",requested[0],0.),active1=g.compare("End conversion requested","GREATER_THAN",requested[1],0.),rule=i["rule"])
        use=and_all(g,"Use valid snapped pair",snap_on,rule_ok,r["found"])
        # Boundaries use selected stored S directly, without ADD/SUBTRACT
        # reconstruction or another clamp after the Snap.
        U=g.switch("Final U","FLOAT",use,U,r["u"]);V=g.switch("Final V","FLOAT",use,V,r["v"])
        m0=g.switch("Final start distance","FLOAT",use,m0,r["m0_out"]);m1=g.switch("Final end distance","FLOAT",use,m1,r["m1_out"])
        for k,val in (("snap_found",use),("violations",g.switch("Reported violations","INT",use,0,r["violations"])),("sym_grid",r["symmetric_grid"])):
            g.put(g.ins(o,k),val)
    M0=g.compare("Effective start active","GREATER_THAN",m0,0.);M1=g.compare("Effective end active","GREATER_THAN",m1,0.)
    # Approaching a corner can leave two practically coincident cuts.
    # Resolve only toward an unpassed vertex, before constructing the wire.
    # As for Transit, reserve MIN_ZERO_SPAN for a movable cutter before
    # contact. This does not change R26 or merge two existing guide points.
    if not arc_requests:
        inside=and_all(g,"Still retained",g.compare("At or after U","GREATER_EQUAL",ss,U),
                       g.compare("At or before V","LESS_EQUAL",ss,V))
        first=point_stat(g,"First retained station",geo,ss,inside,"Min")
        last_inside=point_stat(g,"Last retained station",geo,ss,inside,"Max")
        present=g.compare("Has retained point","GREATER_EQUAL",first,U)
        for name,left,right,enabled in (("Start",U,first,M0),("End",last_inside,V,M1)):
            gap=g.math(name+" approaching gap","SUBTRACT",right,left)
            contact=and_all(g,name+" one contact",present,enabled,g.boolean(name+" continuous","NOT",i["snap"]),
                g.compare(name+" approaching","GREATER_THAN",gap,0.),
                g.compare(name+" inside cutter guard","LESS_EQUAL",gap,MIN_ZERO_SPAN))
            if name=="Start":
                U=g.switch("Share approaching Start vertex","FLOAT",contact,U,first)
                m0=g.switch("Contact start distance","FLOAT",contact,m0,g.math("Start contact deficit","SUBTRACT",first,A))
            else:
                V=g.switch("Share approaching End vertex","FLOAT",contact,V,last_inside)
                m1=g.switch("Contact end distance","FLOAT",contact,m1,g.math("End contact deficit","SUBTRACT",B,last_inside))
    changed=g.boolean("Actual shape changed","OR",M0,M1)
    nidx=g.math("Next before point","ADD",idx,1.)
    nxt=sample_point(g,"Next before S",geo,ss,nidx,"FLOAT")
    edge=g.compare("Not last point","LESS_THAN",idx,last,"INT")
    # Half-open intervals count strictly interior points, independent of tangent choice.
    start_sel=and_all(g,"Retained start segment",edge,g.compare("Start segment left closed","LESS_EQUAL",ss,U),g.boolean("Start segment right bound","OR",g.compare("Start segment right open","GREATER_THAN",nxt,U),and_all(g,"Start at terminal endpoint",g.compare("Start reaches last","EQUAL",U,L),g.compare("Next is terminal","EQUAL",nxt,L))))
    end_sel=and_all(g,"Retained end segment",edge,g.boolean("End segment left bound","OR",g.compare("End segment left open","LESS_THAN",ss,V),and_all(g,"End at initial endpoint",g.compare("End reaches first","EQUAL",V,0.),g.compare("First segment","EQUAL",idx,0,"INT"))),g.compare("End segment right closed","GREATER_EQUAL",nxt,V))
    j0=point_stat(g,"Start inner edge index",geo,idx,start_sel,"Max")
    j1=point_stat(g,"End inner edge index",geo,idx,end_sel,"Max")
    def sample(key,values,j,kind):return sample_point(g,key,geo,values,j,kind)
    def boundary(key,j,d):
        k=g.math(key+" next index","ADD",j,1.)
        x=sample(key+" edge start S",ss,j,"FLOAT");y=sample(key+" edge end S",ss,k,"FLOAT")
        p=sample(key+" edge start P",pos,j,"FLOAT_VECTOR");q=sample(key+" edge end P",pos,k,"FLOAT_VECTOR")
        delta=g.vector_math(key+" edge vector","SUBTRACT",q,p)
        span=g.math(key+" station span","SUBTRACT",y,x)
        safe=g.switch(key+" safe station span","FLOAT",g.compare(key+" positive span","GREATER_THAN",span,0.),1.,span)
        fact=g.math(key+" interpolation fraction","DIVIDE",g.math(key+" station offset","SUBTRACT",d,x),safe)
        interp=g.vector_math(key+" interpolated boundary","ADD",p,vscale(g,key+" interpolated displacement",delta,fact))
        interp=g.switch(key+" exact left vertex","VECTOR",g.compare(key+" exact left S","EQUAL",d,x),interp,p)
        interp=g.switch(key+" exact right vertex","VECTOR",g.compare(key+" exact right S","EQUAL",d,y),interp,q)
        norm=g.node(key+" actual unit tangent","ShaderNodeVectorMath",operation="NORMALIZE");g.put(norm.inputs[0],delta)
        # Check chosen segment contains d; statistics returning zero for empty
        # selection is not a valid alternative.
        ok=and_all(g,key+" edge covers boundary",g.compare(key+" left bound","LESS_EQUAL",x,d),g.compare(key+" right bound","GREATER_EQUAL",y,d),
            g.compare(key+" edge positive","GREATER_THAN",vlength(g,key+" actual edge length",delta),0.),g.compare(key+" positive coordinate span","GREATER_THAN",span,0.))
        return interp,g.output(norm,"Vector"),ok
    P,T0,ok0=boundary("Start",j0,U);Q,T1,ok1=boundary("End",j1,V)
    meeting=g.compare("Shared bend boundary","EQUAL",U,V)
    # A snapped station belongs to both segments. Use the segment on
    # the moving side for the straight, retaining the corner at U or V.
    # Do not swap j0/j1, which also control the distinct interior row count.
    def contact(key,j,step,station,point,tangent,active,overrun):
        adjacent=g.math(key+" outer index","ADD",j,step)
        p=sample(key+" outside point",pos,adjacent,"FLOAT_VECTOR")
        delta=g.vector_math(key+" previous direction","SUBTRACT",*((point,p) if step<0 else (p,point)))
        norm=g.node(key+" outside tangent","ShaderNodeVectorMath",operation="NORMALIZE")
        g.put(norm.inputs[0],delta)
        exact=and_all(g,key+" keep elbow",active,g.boolean(key+" not beyond last corner","NOT",overrun),
            g.compare(key+" exact contact","EQUAL",station,sample(key+" vertex S",ss,j,"FLOAT")),
            g.compare(key+" has outer edge","GREATER_THAN",vlength(g,key+" outside length",delta),0.))
        return g.switch(key+" tangent at contact","VECTOR",exact,tangent,g.output(norm,"Vector"))
    past0=and_all(g,"Start past terminal",g.compare("Start at B","EQUAL",U,B),
        g.compare("Start beyond entire bend","GREATER_THAN",requested[0],bend))
    past1=and_all(g,"End past terminal",g.compare("End at A","EQUAL",V,A),
        g.compare("End beyond entire bend","GREATER_THAN",requested[1],bend))
    T0=contact("Start",j0,-1.,U,P,T0,M0,past0)
    T1=contact("End",g.math("End right index","ADD",j1,1.),1.,V,Q,T1,M1,past1)

    # Preserve exactly the inactive shoulder and boundary.
    P=g.switch("Unchanged A","VECTOR",M0,sample("Old A position",pos,ai,"FLOAT_VECTOR"),P)
    Q=g.switch("Unchanged B","VECTOR",M1,sample("Old B position",pos,bi,"FLOAT_VECTOR"),Q)
    S=g.switch("Outer start","VECTOR",M0,sample("Old outer start",pos,0,"FLOAT_VECTOR"),
        g.vector_math("Extend start backward","SUBTRACT",P,vscale(g,"New entire start shoulder",T0,U)))
    tail=g.math("New end shoulder length","SUBTRACT",L,V)
    E=g.switch("Outer end","VECTOR",M1,sample("Old outer end",pos,last,"FLOAT_VECTOR"),
        g.vector_math("Extend end forward","ADD",Q,vscale(g,"New entire end shoulder",T1,tail)))
    # Retain original points strictly inside U,V. j0+1 through j1 inclusive.
    raw_interior=g.math("Original strict interior count","SUBTRACT",j1,j0)
    interior=g.switch("No interior at a shared boundary","FLOAT",meeting,raw_interior,0.)
    sh0=g.compare("Start shoulder exists","GREATER_THAN",U,0.)
    sh1=g.compare("End shoulder exists","GREATER_THAN",tail,0.)
    count=g.math("After station count","ADD",g.math("Boundary plus interior count","ADD",interior,g.switch("One shared or two distinct boundaries","FLOAT",meeting,2.,1.)),g.math("Shoulder count","ADD",sh0,sh1))
    line=g.node("Ordered After station wire","GeometryNodeMeshLine",mode="OFFSET");g.wire(line,Count=g.math("Safe after count","MAXIMUM",count,2.))
    final=g.math("After last index","SUBTRACT",count,1.);bend_end=g.math("After B index","SUBTRACT",final,sh1)
    is0=g.compare("After first","EQUAL",idx,0,"INT");is1=g.compare("After last","EQUAL",idx,final,"INT")
    isA=g.compare("After A","EQUAL",idx,sh0,"INT");isB=g.compare("After B","EQUAL",idx,bend_end,"INT")
    old_i=g.math("Original interior index","ADD",j0,g.math("After index beyond A","SUBTRACT",idx,sh0))
    xyz=sample("Retained inner positions",pos,old_i,"FLOAT_VECTOR");s=sample("Retained inner S",ss,old_i,"FLOAT")
    corner=tag_flag(g,"Retained sharp corner",sample("Old interior tags",tags,old_i,"INT"),TAG_CORNER)
    ca=and_all(g,"Unchanged A corner",g.boolean("No start conversion","NOT",M0),tag_flag(g,"Old A corner",sample("Old A tags",tags,ai,"INT"),TAG_CORNER))
    cb=and_all(g,"Unchanged B corner",g.boolean("No end conversion","NOT",M1),tag_flag(g,"Old B corner",sample("Old B tags",tags,bi,"INT"),TAG_CORNER))
    corner=g.switch("A corner remains only if inactive","BOOLEAN",isA,corner,ca)
    corner=g.switch("B corner remains only if inactive","BOOLEAN",isB,corner,cb)
    outer_only=g.boolean("Pure outer point","OR",and_all(g,"Distinct start endpoint",is0,sh0),and_all(g,"Distinct end endpoint",is1,sh1))
    corner=g.boolean("No spurious outer corner","AND",corner,g.boolean("Not pure outer point","NOT",outer_only))
    for key,test,p,d in (("A",isA,P,U),("B",isB,Q,V),("Start",is0,S,0.),("End",is1,E,L)):
        xyz=g.switch(key+" exact position","VECTOR",test,xyz,p);s=g.switch(key+" exact S","FLOAT",test,s,d)
    out_tags=0.
    for flag,test in ((TAG_START,is0),(TAG_A,isA),(TAG_B,isB),(TAG_END,is1),(TAG_CORNER,corner)):
        out_tags=g.math("After tag sum "+str(flag),"ADD",out_tags,g.switch("After tag "+str(flag),"INT",test,0,flag))
    after=store_point(g,"Store after distance",g.output(line,"Mesh"),MAP_S,"FLOAT",s)
    after=store_point(g,"Store after station ID",after,"Z_Bend_Station","INT",idx)
    after=store_point(g,"Store after semantic tags",after,GUIDE_TAG,"INT",out_tags)
    after=g.set_position("Set After Bent Guide positions",after,xyz)
    # Validate represented row spacing AND metric consistency rather than
    # re-measuring S and perturbing the preserved profile.
    ds=g.math("After actual S difference","SUBTRACT",sample_point(g,"After next S",after,ss,nidx,"FLOAT"),ss)
    dp=vdist(g,"After actual edge length",pos,sample_point(g,"After next P",after,pos,nidx,"FLOAT_VECTOR"))
    usable=g.compare("After has next","LESS_THAN",idx,final,"INT")
    metric=g.math("After metric residual","ABSOLUTE",g.math("Actual minus arc distance","SUBTRACT",dp,ds))
    # 16 binary32 eps of total path length is a research arithmetic bound,
    # not a merge/cut tolerance or a new user-facing setting.
    metric_bound=g.math("Arithmetic residual budget","MULTIPLY",L,16.*2.**-23)
    representation=and_all(g,"Represented conversion valid",ok0,ok1,g.compare("Retained interval ordered","GREATER_EQUAL",V,U),
        g.compare("Interior count nonnegative","GREATER_EQUAL",interior,0.),
        g.boolean("Start request represented","OR",g.boolean("Start inactive","NOT",M0),g.compare("Start advances","GREATER_THAN",U,A)),
        g.boolean("End request represented","OR",g.boolean("End inactive","NOT",M1),g.compare("End retreats","LESS_THAN",V,B)),
        g.compare("Positive actual After gaps","GREATER_THAN",point_stat(g,"Min After S gap",after,ds,usable,"Min"),0.),
        g.compare("Positive actual After edges","GREATER_THAN",point_stat(g,"Min After edge length",after,dp,usable,"Min"),0.),
        g.compare("Actual metric consistent","LESS_EQUAL",point_stat(g,"Max After metric residual",after,metric,usable,"Max"),metric_bound))
    valid=and_all(g,"Valid margin stage",i["before_valid"],supported,
        g.compare("Request start nonnegative","GREATER_EQUAL",i["m0"],0.),g.compare("Request end nonnegative","GREATER_EQUAL",i["m1"],0.),
        g.compare("Request start finite","LESS_EQUAL",i["m0"],3.402823e38),g.compare("Request end finite","LESS_EQUAL",i["m1"],3.402823e38),
        g.boolean("No change or represented conversion","OR",g.boolean("No effective change","NOT",changed),representation))
    flat=g.set_position("After Flat Guide",after,g.combine("After flat X",ss,0.))
    for k,v in (("bent",g.switch("Unchanged original Bent Guide","GEOMETRY",changed,i["before_bent"],after)),
                ("flat",g.switch("Unchanged original Flat Guide","GEOMETRY",changed,i["before_flat"],flat))):
        g.put(g.ins(o,k),empty_when(g,"Only valid "+k,valid,v))
    for k,v in (("valid",valid),("supported",supported),("length",L),("m0_out",m0),("m1_out",m1)):g.put(g.ins(o,k),v)
    return g



def build_auto_mapping(bpy,field):
    """D06 automatic candidate, all three Length Modes, unsnapped Freeze.
    No Manual Mapping, active Straight Margins or active Snap Freeze.
    It is not a substitute for the unresolved coupled solver.
    """
    fields=(("guide","Bent guide stations","GEO"),("guide_valid","Guide valid","BOOL"),("length","Guide length","DIST"),
        ("selected","Has selected faces","BOOL"),("a","Effective source min","FLOAT"),("b","Effective source max","FLOAT"),
        ("mode","Length mode","INT"),("custom","Custom length","DIST"),("alignment","Guide alignment","INT"),
        ("offset","Placement offset","DIST"),("f0","Freeze Start request","DIST"),("f1","Freeze End request","DIST"),
        ("manual","Manual Mapping","BOOL"),("snap","Snap Freeze","BOOL"),("m0","Start margin","DIST"),("m1","End margin","DIST"))
    g,i,o=stage(bpy,"D06 Automatic mapping candidate",fields,
        (("knots","Paired mapping knots","GEO"),("stations","Immutable guide stations in source space","GEO"),
        ("valid","Mapping valid","BOOL"),("supported","Candidate scope","BOOL"),("q","Target start","FLOAT"),
        ("r","Target end","FLOAT"),("f0_out","Effective Freeze Start","DIST"),("f1_out","Effective Freeze End","DIST"),
        ("anchor","Requested anchor","FLOAT"),("target_length","Requested occupied length","FLOAT"),("clamped","Freeze proportionally limited","BOOL"),("center","Use interior reference","BOOL"),("request_valid","Validated raw request and guide","BOOL")))
    a,b=i["a"],i["b"]
    S=g.math("Source span","SUBTRACT",b,a)
    fit=g.compare("Fit Guide","EQUAL",i["mode"],0,"INT")
    original=g.compare("Original Length","EQUAL",i["mode"],1,"INT")
    T=g.switch("Requested occupied length","FLOAT",fit,g.switch("Original or custom","FLOAT",original,i["custom"],S),i["length"])
    zero0=g.compare("No start margin","EQUAL",i["m0"],0.);zero1=g.compare("No end margin","EQUAL",i["m1"],0.)
    positive_request=g.boolean("Any Freeze requested","OR",g.compare("Start Freeze active","GREATER_THAN",i["f0"],0.),g.compare("End Freeze active","GREATER_THAN",i["f1"],0.))
    active_snap=g.boolean("Active snapped request","AND",i["snap"],positive_request)
    supported=and_all(g,"Automatic mode scope",g.boolean("Manual not enabled","NOT",i["manual"]),
        g.boolean("No active Snap Freeze","NOT",active_snap),zero0,zero1)
    finite_max=3.402823e38
    def finite(key,x):return g.compare(key+" finite","LESS_EQUAL",g.math(key+" absolute","ABSOLUTE",x),finite_max)
    inputs_ok=and_all(g,"Valid requested mapping",i["selected"],i["guide_valid"],supported,
        g.compare("Source span positive","GREATER_THAN",S,0.),g.compare("Occupied length positive","GREATER_THAN",T,0.),
        g.compare("Guide length positive","GREATER_THAN",i["length"],0.),
        g.compare("Length mode lower","GREATER_EQUAL",i["mode"],0,"INT"),g.compare("Length mode upper","LESS_EQUAL",i["mode"],2,"INT"),
        g.compare("Alignment lower","GREATER_EQUAL",i["alignment"],0,"INT"),g.compare("Alignment upper","LESS_EQUAL",i["alignment"],4,"INT"),
        g.compare("Nonnegative start Freeze","GREATER_EQUAL",i["f0"],0.),g.compare("Nonnegative end Freeze","GREATER_EQUAL",i["f1"],0.),
        finite("Source start",a),finite("Source end",b),finite("Source span",S),finite("Target length",T),finite("Guide length",i["length"]),
        finite("Start Freeze",i["f0"]),finite("End Freeze",i["f1"]),
        g.boolean("Offset unused or finite","OR",fit,finite("Placement offset",i["offset"])))
    capacity=g.math("Shorter occupied span","MINIMUM",S,T)
    raw0,raw1,pair_clamped=limit_input_pair(g,"Freeze input",capacity,i["f0"],i["f1"])
    f0,f1=[g.math("Physical Freeze extent "+k,"MINIMUM",v,capacity) for k,v in (("start",raw0),("end",raw1))]
    clamped=g.boolean("Input or physical limit applied","OR",pair_clamped,g.boolean("Physical extent changed","OR",
        g.compare("Start physical limit","NOT_EQUAL",raw0,f0),g.compare("End physical limit","NOT_EQUAL",raw1,f1)))
    # A/B are retrieved from exactly one immutable tagged guide point each.
    ss=read_point(g,"Immutable guide distance",MAP_S,"FLOAT")
    tags=read_point(g,"Guide semantic tags",GUIDE_TAG,"INT")
    def boundary(key,flag):
        sel=tag_flag(g,key,tags,flag)
        sep=g.node(key+" select tagged point","GeometryNodeSeparateGeometry",domain="POINT")
        g.wire(sep,Geometry=i["guide"],Selection=sel)
        size=g.node(key+" tagged count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(size,Geometry=g.output(sep,"Selection"))
        return point_stat(g,key+" station",i["guide"],ss,sel,"Max"),g.compare(key+" unique tag","EQUAL",g.output(size,"Point Count"),1,"INT")
    A,av=boundary("Bend Start",TAG_A);B,bv=boundary("Bend End",TAG_B)
    G0,g0v=boundary("Guide Start",TAG_START);G1,g1v=boundary("Guide End",TAG_END)
    tag_ok=and_all(g,"Guide role preconditions",av,bv,g0v,g1v,
        g.compare("Start at zero","EQUAL",G0,0.),
        g.compare("Bend starts inside guide","GREATER_EQUAL",A,0.),g.compare("Bend boundaries ordered","LESS_EQUAL",A,B),
        g.compare("Bend ends inside guide","LESS_EQUAL",B,G1),
        g.compare("Positive tagged guide length","GREATER_THAN",G1,0.))
    # Bend Middle is the midpoint of immutable arc-length boundaries,
    # not the arithmetic midpoint of 3D coordinates.
    middle=g.math("Bend middle station","ADD",A,g.math("Half bend span","MULTIPLY",g.math("Bend length","SUBTRACT",B,A),.5))
    anchor=0.
    for k,v in enumerate((G0,A,middle,B,G1)):
        anchor=g.switch("Alignment choice "+str(k),"FLOAT",g.compare("Alignment "+str(k),"EQUAL",i["alignment"],k,"INT"),anchor,v)
    anchor=g.math("Requested aligned station","ADD",anchor,i["offset"])
    # Automatic free slope does not depend on how target crosses the bend.
    # Thus f_rel(0) from the zero-based target interval is exact for interior,
    # protected and external anchors; q=anchor-f_rel(0). Fit always q=0.
    origin=g.call("Evaluate unplaced source Origin",field,x=0.,a=a,b=b,q=0.,r=T,f0=f0,f1=f1)["value"]
    q=g.switch("Fit ignores alignment and placement","FLOAT",fit,g.math("Place source Origin at anchor","SUBTRACT",anchor,origin),0.)
    r=g.math("Occupied interval end","ADD",q,T)
    x0=g.math("Start protected source knot","ADD",a,f0);x1=g.math("End protected source knot","SUBTRACT",b,f1)
    t0=g.math("Start protected target knot","ADD",q,f0);t1=g.math("End protected target knot","SUBTRACT",r,f1)
    # Center only if the known source Origin AND its requested anchor are
    # strictly inside the represented free class. It is a numeric reference,
    # not an extra station or cutter.
    center=and_all(g,"Interior reference available",g.boolean("Not fit","NOT",fit),
        g.compare("Origin after protected start","LESS_THAN",x0,0.),g.compare("Origin before protected end","GREATER_THAN",x1,0.),
        g.compare("Anchor after protected start","GREATER_THAN",anchor,t0),g.compare("Anchor before protected end","LESS_THAN",anchor,t1))
    have0=g.compare("Start protected interval exists","GREATER_THAN",f0,0.)
    have1=g.compare("End protected interval exists","GREATER_THAN",f1,0.)
    full=and_all(g,"Complete length-preserving protection",g.compare("Equal physical spans","EQUAL",S,T),
        g.compare("Source fully covered","EQUAL",x0,x1),g.compare("Target fully covered","EQUAL",t0,t1))
    interior0=and_all(g,"Distinct start protection knot",have0,g.boolean("Not full start knot","NOT",full))
    interior1=and_all(g,"Distinct end protection knot",have1,g.boolean("Not full end knot","NOT",full))

    def represented(key,active,x,y,z,w):
        actual=and_all(g,key+" represented positive",g.compare(key+" source positive","GREATER_THAN",y,x),g.compare(key+" target positive","GREATER_THAN",w,z))
        return g.boolean(key+" absent or represented","OR",g.boolean(key+" absent","NOT",active),actual)
    valid=and_all(g,"Representable automatic solution",inputs_ok,tag_ok,finite("Target start",q),finite("Target end",r),
        g.compare("Representable target interval","GREATER_THAN",r,q),
        g.boolean("Physical free intervals or exact full identity","OR",full,and_all(g,"Both free spans positive",g.compare("Actual source free span","GREATER_THAN",x1,x0),g.compare("Actual target free span","GREATER_THAN",t1,t0))),
        represented("Start",have0,a,x0,q,t0),represented("End",have1,x1,b,t1,r))
    # One exact paired knot table, omit inactive protected boundaries.
    count=g.math("Knot count","ADD",2.,g.math("Active boundary count","ADD",interior0,interior1))
    line=g.node("Paired knot table","GeometryNodeMeshLine");g.wire(line,Count=count)
    idx=g.output(g.node("Knot index","GeometryNodeInputIndex"),"Index")
    last=g.math("Last knot ID","SUBTRACT",count,1.)
    is0=g.compare("First knot","EQUAL",idx,0,"INT");is1=g.compare("Last knot","EQUAL",idx,last,"INT")
    start_knot=and_all(g,"Internal start freeze knot",interior0,g.compare("Second knot","EQUAL",idx,1,"INT"))
    x=g.switch("Internal X","FLOAT",start_knot,x1,x0);s=g.switch("Internal S","FLOAT",start_knot,t1,t0)
    role=g.switch("Protected boundary role","INT",start_knot,4,2)
    for k,test,X,Y,Role in (("First",is0,a,q,1),("Last",is1,b,r,8)):
        x=g.switch(k+" X","FLOAT",test,x,X);s=g.switch(k+" S","FLOAT",test,s,Y);role=g.switch(k+" role","INT",test,role,Role)
    knots=store_point(g,"Store source knot X",g.output(line,"Mesh"),MAP_X,"FLOAT",x)
    knots=store_point(g,"Store paired target S",knots,MAP_S,"FLOAT",s)
    knots=store_point(g,"Store mandatory knot role",knots,MAP_ROLE,"INT",role)
    knots=g.set_position("Knot table in working source space",knots,g.combine("Source coordinate",read_point(g,"Stored source X",MAP_X,"FLOAT"),0.))
    # No guide resampling and no future cut pruning. Retain outside-occupied
    # guide stations too; D07 will determine which cuts affect actual source.
    inv=g.call("Inverse mapping of immutable stations",field,x=ss,a=q,b=r,q=a,r=b,f0=f0,f1=f1,center=center,cx=anchor,cy=0.)["value"]
    stations=store_point(g,"Attach inverse mapped source X",i["guide"],MAP_X,"FLOAT",inv)
    stations=g.set_position("Source positions of guide stations",stations,g.combine("Mapped station X",read_point(g,"Mapped source X",MAP_X,"FLOAT"),0.))
    for key,value in (("knots",empty_when(g,"Only valid knot table",valid,knots)),("stations",empty_when(g,"Only valid mapped stations",valid,stations)),
        ("valid",valid),("supported",supported),("q",q),("r",r),("f0_out",f0),("f1_out",f1),("anchor",anchor),("target_length",T),("clamped",clamped),("center",center),("request_valid",and_all(g,"Raw request and guide valid",inputs_ok,tag_ok))):
        g.put(g.ins(o,key),value)
    return g



def build_paired_map_field(bpy):
    """Evaluate a validated monotone X/S knot table in either direction."""
    g=Graph(bpy,"Z-Bend | D06 Paired knot field","D06 Paired knot field")
    for k,label,kind in (("knots","Paired knots","GEO"),("x","Query","FLOAT"),("inverse","Inverse","BOOL")):
        g.interface(k,label,kind,field=k=="x")
    g.interface("value","Image","FLOAT","OUTPUT")
    n=g.inputs();o=g.outputs();i={k:g.outs(n,k) for k in ("knots","x","inverse")}
    xx=read_point(g,"Source coordinate",MAP_X,"FLOAT")
    ss=read_point(g,"Reference coordinate",MAP_S,"FLOAT")
    domain=g.switch("Lookup domain","FLOAT",i["inverse"],xx,ss)
    image=g.switch("Lookup image","FLOAT",i["inverse"],ss,xx)
    table=g.set_position("Monotone search coordinates",i["knots"],g.combine("Domain along X",domain,0.))
    size=g.node("Knot count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=table)
    last=g.math("Last row","SUBTRACT",g.output(size,"Point Count"),1.)
    def sample(key,v,k):return sample_point(g,key,table,v,k,"FLOAT")
    search=g.node("Nearest domain row","GeometryNodeSampleNearest",domain="POINT")
    g.wire(search,Geometry=table,Sample_Position=g.combine("Domain query",i["x"],0.))
    j=g.output(search,"Index")
    near=sample("Nearest domain",domain,j)
    lower=g.switch("Bracket lower index","INT",g.compare("Before nearest","LESS_THAN",i["x"],near),j,g.math("Previous row","SUBTRACT",j,1.))
    lo=g.math("Lower clamped","MAXIMUM",0.,g.math("At most penultimate","MINIMUM",lower,g.math("Penultimate","SUBTRACT",last,1.)))
    hi=g.math("Upper row","ADD",lo,1.)
    a=sample("Interval domain start",domain,lo);b=sample("Interval domain end",domain,hi)
    u=sample("Interval image start",image,lo);v=sample("Interval image end",image,hi)
    span=g.math("Domain interval","SUBTRACT",b,a)
    denom=g.switch("Guard empty interval","FLOAT",g.compare("Positive interval","GREATER_THAN",span,0.),1.,span)
    frac=g.math("Interval fraction","DIVIDE",g.math("From domain start","SUBTRACT",i["x"],a),denom)
    val=g.math("Interpolate paired rows","ADD",u,g.math("Scaled interval","MULTIPLY",frac,g.math("Image interval","SUBTRACT",v,u)))
    # Exact coincident knot values and unit slope beyond occupied ends.
    for key,k,op in (("Start",0,"LESS_EQUAL"),("End",last,"GREATER_EQUAL")):
        d=sample(key+" domain",domain,k);im=sample(key+" image",image,k)
        val=g.switch(key+" tail","FLOAT",g.compare(key+" outside",op,i["x"],d),val,
            g.math(key+" unit tail","ADD",im,g.math(key+" offset","SUBTRACT",i["x"],d)))
    val=g.switch("Return exact paired row","FLOAT",g.compare("Exactly at nearest row","EQUAL",i["x"],near),val,sample("Exact image",image,j))
    g.put(g.ins(o,"value"),val)
    return g


def allocate_widths(g,i):
    """Allocate shoulder / arc / shoulder in source units for fields or scalars."""
    q,r,L,R,x0,x1,A,B=(i[k] for k in ("q","r","L","R","x0","x1","A","B"))
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    mul=lambda k,x,y:g.math(k,"MULTIPLY",x,y)
    maximum=lambda k,x,y:g.math(k,"MAXIMUM",x,y)
    minimum=lambda k,x,y:g.math(k,"MINIMUM",x,y)
    def divide(k,x,y):
        safe=g.switch(k+" safe","FLOAT",g.compare(k+" denominator positive","GREATER_THAN",y,0.),1.,y)
        return g.math(k,"DIVIDE",x,safe)
    def clamp(k,x,lo,hi):return minimum(k+" max",maximum(k+" min",x,lo),hi)
    def positive(k,x):return g.compare(k,"GREATER_THAN",x,0.)
    def eq(k,x,y):return g.compare(k,"EQUAL",x,y)
    def or_(k,x,y):return g.boolean(k,"OR",x,y)
    def not_(k,x):return g.boolean(k,"NOT",x)
    S=sub("Movable source interval",x1,x0);T=sub("Movable target interval",R,L)
    c0=clamp("Free bend start",A,L,R);c1=clamp("Free bend end",B,L,R)
    A0=sub("Start class length",c0,L);Ab=sub("Bend class length",c1,c0);A1=sub("End class length",R,c1)
    p0=positive("Start active",A0);pb=positive("Bend active",Ab);p1=positive("End active",A1)
    E=sub("Protected bend overlap",maximum("Occupied bend overlap",0.,sub("Occupied overlap distance",minimum("Occupied overlap end",B,r),maximum("Occupied overlap start",A,q))),Ab)
    N=mul("Automatic free width",S,divide("Bend target fraction",Ab,T))
    full=add("Automatic full bend width",N,E)
    requested=add("Requested free bend width",N,mul("Width percentage effect",mul("Width ratio",i["width"],.01),full))
    shoulders=or_("Any free shoulder",p0,p1)
    wb=g.switch("No free bend width","FLOAT",pb,0.,g.switch("No free shoulders","FLOAT",shoulders,S,requested))
    rem=sub("Shoulder remainder",S,wb)
    alpha=divide("Neutral start share",A0,add("Total free shoulders",A0,A1))
    beta=g.switch("Bias signed interpolation","FLOAT",g.compare("Bias is positive","GREATER_EQUAL",i["bias"],0.),
        sub("Bias toward start",alpha,mul("Negative bias contribution",i["bias"],sub("Remaining share",1.,alpha))),
        mul("Bias toward end",alpha,sub("End bias reduction",1.,i["bias"])))
    w0=g.switch("Absent start width","FLOAT",p0,0.,g.switch("Only start shoulder","FLOAT",p1,rem,mul("Allocate start width",rem,beta)))
    w1=sub("Allocate remaining end width",rem,w0)
    # Boundary coordinates inherit the *exact* endpoint when a class is absent.
    sx0=g.switch("First class boundary","FLOAT",p0,x0,add("After start width",x0,w0))
    sx0=g.switch("Only free start exact end","FLOAT",and_all(g,"Only start class",p0,not_("No bend",pb),not_("No end",p1)),sx0,x1)
    sx1=g.switch("Last class boundary","FLOAT",p1,x1,sub("Before end width",x1,w1))
    sx1=g.switch("Zero bend shares one boundary","FLOAT",pb,sx0,sx1)
    # Validate all nonempty *represented* intervals and absent-class identities.
    def class_ok(k,t,u,v):
        return g.switch(k+" represented width","BOOLEAN",t,eq(k+" zero source",u,v),g.compare(k+" positive source","GREATER_THAN",v,u))
    width_ok=and_all(g,"Positive preserved class widths",class_ok("Start class",p0,x0,sx0),
        class_ok("Bend class",pb,sx0,sx1),class_ok("End class",p1,sx1,x1),
        g.compare("Requested Width lower","GREATER_EQUAL",i["width"],-100.),
        g.compare("Requested Bias lower","GREATER_EQUAL",i["bias"],-1.),g.compare("Requested Bias upper","LESS_EQUAL",i["bias"],1.),
        g.compare("Finite width request","LESS_EQUAL",g.math("Absolute request","ABSOLUTE",i["width"]),3.402823e38))
    return dict(sx0=sx0,sx1=sx1,c0=c0,c1=c1,ok=width_ok)


def build_width_field(bpy):
    g=Graph(bpy,".Z-Bend | T | Allocate widths","Allocate widths")
    for key in ("q","r","L","R","x0","x1","A","B","width","bias"):
        g.interface(key,key,"FLOAT",field=True)
    for key in ("sx0","sx1","c0","c1","ok"):
        g.interface(key,key,"BOOL" if key=="ok" else "FLOAT","OUTPUT")
    n=g.inputs();o=g.outputs()
    result=allocate_widths(g,{k:g.outs(n,k) for k,s in g.io.items() if s.in_out=="INPUT"})
    for key,v in result.items():g.put(g.ins(o,key),v)
    return g


def anchor_match(g,key,x,y,scale):
    # Limit this arithmetic check to evaluation of an interpolated origin.
    # Never change station equality, seam welding or cut spacing.
    delta=g.math(key+" absolute error","ABSOLUTE",g.math(key+" difference","SUBTRACT",x,y))
    budget=g.math(key+" float roundoff","MULTIPLY",scale,8.*2.**-23)
    return g.compare(key+" matches","LESS_EQUAL",delta,budget)


def build_manual_fixed(bpy,field,allocation=None):
    """Materialize exactly one verified placement as knots and station roles.

    Historical standalone tests derive contacts from widths. In the live
    modifier the caller supplies the same guide coordinates used for ranking.
    """
    fields=(("guide","After margins guide","GEO"),("auto_valid","Automatic valid","BOOL"),
        ("a","Source start","FLOAT"),("b","Source end","FLOAT"),("q","Occupied start","FLOAT"),("r","Occupied end","FLOAT"),
        ("f0","Effective Freeze start","FLOAT"),("f1","Effective Freeze end","FLOAT"),("fit","Fit Guide","BOOL"),
        ("anchor","Requested Origin image","FLOAT"),("width","Bend Width percent","FLOAT"),("bias","Allocation Bias","FLOAT"))
    if allocation is not None:
        fields+=(("lo","Start boundary S","FLOAT"),("hi","End boundary S","FLOAT"))
    g,i,o=stage(bpy,"D06 Fixed placement Manual allocation",fields,
        (("knots","Paired mapping knots","GEO"),("stations","Mapped immutable guide","GEO"),
         ("valid","Defined preserved solution","BOOL"),("supported","Fixed placement scope","BOOL"),
         ("width_ok","Positive class allocation","BOOL")))
    a,b,q,r,f0,f1=[i[k] for k in ("a","b","q","r","f0","f1")]
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    maximum=lambda k,x,y:g.math(k,"MAXIMUM",x,y)
    def positive(k,x):return g.compare(k,"GREATER_THAN",x,0.)
    def eq(k,x,y):return g.compare(k,"EQUAL",x,y)
    def or_(k,x,y):return g.boolean(k,"OR",x,y)
    def not_(k,x):return g.boolean(k,"NOT",x)
    x0=add("Free source start",a,f0);x1=sub("Free source end",b,f1)
    if allocation is None:
        L=add("Free reference start",q,f0);R=sub("Free reference end",r,f1)
    else:
        # Use the guide point itself. (q + (U - q)) need not round back to U.
        L,R=i["lo"],i["hi"]
    S=sub("Free source length",x1,x0);T=sub("Free reference length",R,L)
    full_protection=and_all(g,"Full exact 1:1 protection",eq("Equal total lengths",sub("Source interval length",b,a),sub("Occupied length",r,q)),eq("Zero free source",S,0.),eq("Zero free target",T,0.))

    ss=read_point(g,"Immutable reference S",MAP_S,"FLOAT");tags=read_point(g,"Semantic guide tags",GUIDE_TAG,"INT")
    A=point_stat(g,"Bend start metric",i["guide"],ss,tag_flag(g,"Start tag",tags,TAG_A))
    B=point_stat(g,"Bend end metric",i["guide"],ss,tag_flag(g,"End tag",tags,TAG_B))
    args=dict(q=q,r=r,L=L,R=R,x0=x0,x1=x1,A=A,B=B,width=i["width"],bias=i["bias"])
    result=(g.call("Allocate free spans",allocation,**args) if allocation is not None
            else allocate_widths(g,args))
    sx0,sx1,c0,c1,width_ok=(result[k] for k in ("sx0","sx1","c0","c1","ok"))
    protected=or_("Origin not inside free interval",g.compare("Origin <= protected start","GREATER_EQUAL",x0,0.),
        g.compare("Origin >= protected end","LESS_EQUAL",x1,0.))
    # Six possible ordered records; only genuinely distinct interior class
    # boundaries become knot rows. A/B keep their immutable guide tags.
    line=g.node("Six ordered possible knots","GeometryNodeMeshLine");g.wire(line,Count=6)
    idx=g.output(g.node("Candidate row index","GeometryNodeInputIndex"),"Index")
    shared=and_all(g,"Full protection shared interior boundary",full_protection,
        positive("Shared start distance",f0),positive("Shared end distance",f1))
    startf=and_all(g,"Start Freeze interior",positive("Start Freeze active",f0),
        or_("Distinct or shared interior boundary",not_("Not full Freeze start",full_protection),shared))
    endf=and_all(g,"End Freeze interior",positive("End Freeze active",f1),not_("Not full Freeze end",full_protection))
    start_role=g.switch("Combined shared Freeze roles","INT",shared,2,6)
    interior0=and_all(g,"First class boundary inside free",g.compare("First after L","GREATER_THAN",c0,L),g.compare("First before R","LESS_THAN",c0,R))
    interior1=and_all(g,"Second distinct class boundary inside free",g.compare("Second after L","GREATER_THAN",c1,L),
        g.compare("Second before R","LESS_THAN",c1,R),g.compare("Distinct from first","NOT_EQUAL",c1,c0))
    # Zero Bend span has one shared boundary; first records it once.
    X,Y,role,keep=a,q,1,True
    for j,u,v,rr,k in ((1,x0,L,start_role,startf),(2,sx0,c0,16,interior0),(3,sx1,c1,32,interior1),(4,x1,R,4,endf),(5,b,r,8,True)):
        sel=g.compare("Row "+str(j),"EQUAL",idx,j,"INT")
        X=g.switch("X row "+str(j),"FLOAT",sel,X,u);Y=g.switch("S row "+str(j),"FLOAT",sel,Y,v)
        role=g.switch("Role row "+str(j),"INT",sel,role,rr);keep=g.switch("Keep row "+str(j),"BOOLEAN",sel,keep,k)
    table=store_point(g,"Store source X",g.output(line,"Mesh"),MAP_X,"FLOAT",X)
    table=store_point(g,"Store target S",table,MAP_S,"FLOAT",Y)
    table=store_point(g,"Store mapping role",table,MAP_ROLE,"INT",role)
    table=g.delete("Remove inactive and duplicate boundary rows",table,"POINT","ALL",not_("Drop inactive rows",keep))
    table=g.set_position("Paired source coordinates",table,g.combine("Stored X positions",read_point(g,"Knot source X",MAP_X,"FLOAT"),0.))
    # Verify the same placement by evaluating the emitted knot table.
    at_origin=g.call("Verify actual represented Origin",field,knots=table,x=0.,inverse=False)["value"]
    if allocation is None:
        exact_anchor=eq("Actual Origin image",at_origin,i["anchor"])
    else:
        scale=maximum("Reference magnitude",sub("Actual span",r,q),g.math("Anchor magnitude","ABSOLUTE",i["anchor"]))
        exact_anchor=anchor_match(g,"Actual origin",at_origin,i["anchor"],scale)
    supported=or_("Fixed q or exact interior solution",or_("Fit or protected",i["fit"],protected),exact_anchor)
    anchor_ok=or_("Fit or exact represented anchor",i["fit"],exact_anchor)
    valid=and_all(g,"Valid fixed placement allocation",i["auto_valid"],supported,width_ok,anchor_ok,or_("Full identity or both free spans",full_protection,and_all(g,"Positive free intervals",positive("Free S positive",S),positive("Free T positive",T))))
    inv=g.call("Inverse from the same paired knot table",field,knots=table,x=ss,inverse=True)["value"]
    stations=store_point(g,"Map immutable guide station X",i["guide"],MAP_X,"FLOAT",inv)
    if allocation is not None:
        # Freeze contacts and the Straight A/B roles live on the same row
        # before transit, pruning or Boolean work. The two flags can coexist.
        for name,at,f,flag in (("Start",L,f0,TAG_FREEZE_START),("End",R,f1,TAG_FREEZE_END)):
            on=and_all(g,name+" frozen contact",positive(name+" protected",f),eq(name+" station",ss,at))
            tags=add(name+" station roles",tags,g.switch(name+" Freeze role","INT",on,0,flag))
        stations=store_point(g,"Mark shared guide roles",stations,GUIDE_TAG,"INT",tags)
    stations=g.set_position("Mapped station coordinates",stations,g.combine("Mapped X",read_point(g,"Station X",MAP_X,"FLOAT"),0.))
    for k,v in (("knots",empty_when(g,"Valid table only",valid,table)),("stations",empty_when(g,"Valid stations only",valid,stations)),
                ("valid",valid),("supported",supported),("width_ok",width_ok)):g.put(g.ins(o,k),v)
    return g




def build_checked_interval(bpy):
    """Represent the occupied interval and its two protected lengths exactly."""
    fields=(("q","Start","FLOAT"),("span","Length","FLOAT"),("free","Free length","FLOAT"),
            ("f0","Start freeze","FLOAT"),("f1","End freeze","FLOAT"),("anchor","Anchor","FLOAT"),("domain","In range","BOOL"))
    g,i,o=stage(bpy,"Check interval",fields,(("end","End","FLOAT"),("lo","Free start","FLOAT"),
                                            ("hi","Free end","FLOAT"),("valid","Valid","BOOL")))
    q,T0,T,f0,f1,H,domain=(i[k] for k in ("q","span","free","f0","f1","anchor","domain"))
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    finite=lambda k,x:g.compare(k,"LESS_EQUAL",g.math(k+" magnitude","ABSOLUTE",x),3.402823e38)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    lt=lambda k,x,y:g.compare(k,"LESS_THAN",x,y)
    r=add("occupied end",q,T0)
    L=add("free start",q,f0);R=sub("free end",r,f1)
    valid=and_all(g,"exact occupied and free intervals",domain,
        finite("finite start",q),finite("finite end",r),
        lt("free start before H",L,H),lt("free end after H",H,R),
        eq("exact occupied length",sub("represented occupied length",r,q),T0),
        eq("exact free length",sub("represented free length",R,L),T),
        eq("exact Start Freeze",sub("Start Freeze span",L,q),f0),
        eq("exact End Freeze",sub("End Freeze span",r,R),f1))
    for key,v in (("end",r),("lo",L),("hi",R),("valid",valid)):
        g.put(g.ins(o,key),v)
    return g


def build_positive_root(bpy):
    """Positive solution of A*u²+B*u=C, with a stable branch for B >= 0."""
    g,i,o=stage(bpy,"Positive root",(("a","A","FLOAT"),("b","B","FLOAT"),("c","C","FLOAT")),
                (("value","Root","FLOAT"),("valid","Valid","BOOL")))
    c2,c1,c=i["a"],i["b"],i["c"]
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    mul=lambda k,x,y:g.math(k,"MULTIPLY",x,y)
    finite=lambda k,x:g.compare(k,"LESS_EQUAL",g.math(k+" magnitude","ABSOLUTE",x),3.402823e38)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    lt=lambda k,x,y:g.compare(k,"LESS_THAN",x,y)
    def div(k,x,y):
        den=g.switch(k+" safe","FLOAT",g.compare(k+" positive denominator","GREATER_THAN",y,0.),1.,y)
        return g.math(k,"DIVIDE",x,den)
    # Solve c2*u^2+c1*u-c=0 for u>0, c>0, c2>=0.
    # Stable positive branch avoids cancellation for c1>=0.
    begin=len(g.nodes)
    linear=eq("degree one",c2,0.)
    disc=add("discriminant",mul("linear squared",c1,c1),
        mul("four quadratic constant",mul("four quadratic",4.,c2),c))
    root=g.math("discriminant root","SQRT",disc)
    den=add("positive denominator",c1,root)
    twice_a=mul("double quadratic",2.,c2)
    nonnegative_b=g.compare("linear nonnegative","GREATER_EQUAL",c1,0.)
    pos=div("positive linear radical",mul("double constant",2.,c),den)
    neg=div("negative linear radical",sub("radical minus linear",root,c1),twice_a)
    y=g.switch("stable quadratic root","FLOAT",nonnegative_b,neg,pos)
    y=g.switch("degree selected","FLOAT",linear,y,div("linear root",c,c1))
    g.frame_since("Solve A·u² + B·u = C",begin)
    begin=len(g.nodes)
    ok=and_all(g,"finite positive root",finite("coefficient A",c2),finite("coefficient B",c1),
        finite("coefficient C",c),lt("positive constant",0.,c),finite("root",y),lt("root positive",0.,y),
        g.switch("valid degree","BOOLEAN",linear,
            and_all(g,"quadratic valid",lt("quadratic positive",0.,c2),finite("finite discriminant",disc),
                lt("positive discriminant",0.,disc),
                g.switch("radical denominator valid","BOOLEAN",nonnegative_b,
                    finite("finite double quadratic",twice_a),
                    and_all(g,"positive formula valid",finite("finite denominator",den),lt("denominator positive",0.,den)))),
            lt("linear coefficient positive",0.,c1)))
    g.frame_since("Check the solution",begin)
    g.put(g.ins(o,"value"),y)
    g.put(g.ins(o,"valid"),ok)
    return g


def build_manual_unsnapped(bpy,fixed,*,interval_check=None,positive_root=None):
    """Exact preserved interior placement specialization of R28.

    For an Origin strictly inside the free source interval and H inside
    the bend, T_free > B-A and 0 < Wb(full bend) < S_free, solve the
    three overlap regimes. With Freeze, partial overlap includes the
    protected bend length in the Width request and is piecewise quadratic.
    Require k-p >= 0 when Freeze can contribute: a sufficient global
    uniqueness certificate, not a clamp on the requested parameters.
    No correction,
    trial grid, saturation, epsilon or optimization of a different request.
    """
    if interval_check is None:
        interval_check=build_checked_interval(bpy)
        interval_check.finish()
    if positive_root is None:
        positive_root=build_positive_root(bpy)
        positive_root.finish()
    fields=(("guide","After margins guide","GEO"),("auto_valid","Automatic valid","BOOL"),
        ("a","Source start","FLOAT"),("b","Source end","FLOAT"),("q","Automatic occupied start","FLOAT"),
        ("r","Automatic occupied end","FLOAT"),("target_length","Requested occupied length","FLOAT"),
        ("f0","Effective Freeze start","FLOAT"),("f1","Effective Freeze end","FLOAT"),("fit","Fit Guide","BOOL"),
        ("anchor","Requested Origin image","FLOAT"),("width","Bend Width percent","FLOAT"),("bias","Allocation Bias","FLOAT"))
    outputs=(("knots","Paired mapping knots","GEO"),("stations","Mapped immutable guide","GEO"),
        ("valid","Defined preserved solution","BOOL"),("supported","Preserved scope","BOOL"),("width_ok","Positive class allocation","BOOL"),
        ("q_out","Actual occupied start","FLOAT"),("r_out","Actual occupied end","FLOAT"))
    g,i,o=stage(bpy,"D06 Unsnapped preserved Manual placement",fields,outputs)
    common_begin=len(g.nodes)
    common={k:i[k] for k in ("guide","auto_valid","a","b","f0","f1","fit","anchor","width","bias")}
    base=g.call("Exact fixed placement allocation",fixed,q=i["q"],r=i["r"],**common)
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    mul=lambda k,x,y:g.math(k,"MULTIPLY",x,y)
    def div(k,x,y):
        safe=g.switch(k+" safe","FLOAT",g.compare(k+" positive denominator","GREATER_THAN",y,0.),1.,y)
        return g.math(k,"DIVIDE",x,safe)
    def eq(k,x,y):return g.compare(k,"EQUAL",x,y)
    def lt(k,x,y):return g.compare(k,"LESS_THAN",x,y)
    def finite(k,x):return g.compare(k,"LESS_EQUAL",g.math(k+" magnitude","ABSOLUTE",x),3.402823e38)
    ss=read_point(g,"Immutable reference S",MAP_S,"FLOAT");tags=read_point(g,"Guide tags",GUIDE_TAG,"INT")
    A=point_stat(g,"Bend start station",i["guide"],ss,tag_flag(g,"Start tag",tags,TAG_A))
    B=point_stat(g,"Bend end station",i["guide"],ss,tag_flag(g,"End tag",tags,TAG_B))
    a,b,H,d,T0,f0,f1=(i[k] for k in ("a","b","anchor","bias","target_length","f0","f1"))
    x0=add("Free source start",a,f0);x1=sub("Free source end",b,f1)
    S=sub("Free source span",x1,x0)
    T=sub("Free target span",sub("Target without start Freeze",T0,f0),f1)
    D=sub("Full target bend span",B,A);U=sub("Full target shoulders",T,D)
    N=mul("Neutral full bend width",S,div("Bend fraction",D,T))
    p=mul("Requested Width ratio",i["width"],.01)
    wb=add("Requested full bend width",N,mul("Width request effect",p,N))
    rem=sub("Source shoulder remainder",S,wb)
    inside=mul("Origin offset inside source bend",wb,div("Anchor fraction in bend",sub("Anchor beyond A",H,A),D))
    beta=div("Required biased shoulder share",sub("Source start to bend start",sub("Origin from free source start",0.,x0),inside),rem)
    alpha=g.switch("Invert signed Bias","FLOAT",g.compare("Nonnegative Bias","GREATER_EQUAL",d,0.),
        div("Negative bias inverse",add("Undo negative additive bias",beta,d),add("Negative bias slope",1.,d)),
        div("Positive bias inverse",beta,sub("Positive bias slope",1.,d)))
    qc=sub("Both shoulders occupied start",sub("Calculated full bend free start",A,mul("Target start shoulder length",alpha,U)),f0)
    k=mul("Partial bend source slope",div("Neutral source slope",S,T),add("Width slope factor",1.,p))
    kp=sub("Clipped protected bend slope",k,p)
    no_protected_width=g.boolean("No protected Width contribution","OR",eq("Neutral Width ratio",p,0.),
        and_all(g,"Both Freeze intervals absent",eq("No Start Freeze",f0,0.),eq("No End Freeze",f1,0.)))
    domain=and_all(g,"Interior anchor preserved root domain",i["auto_valid"],g.boolean("Not Fit","NOT",i["fit"]),
        finite("Finite requested Width",i["width"]),lt("Positive width factor",-1.,p),
        lt("Bias above negative endpoint",-1.,d),lt("Bias below positive endpoint",d,1.),
        lt("Origin after free source start",x0,0.),lt("Origin before free source end",0.,x1),
        lt("Anchor strictly after A",A,H),lt("Anchor strictly before B",H,B),
        lt("Positive target shoulder total",0.,U),lt("Positive requested bend source width",0.,wb),
        lt("Positive source shoulder total",0.,rem),lt("Positive bend slope",0.,k),
        g.boolean("Certified partial overlap monotonicity","OR",no_protected_width,g.compare("Clipped slope nonnegative","GREATER_EQUAL",kp,0.)),
        eq("Represented source Start Freeze",sub("Source start Freeze span",x0,a),f0),
        eq("Represented source End Freeze",sub("Source end Freeze span",b,x1),f1))
    def interval(label,q):
        value=g.call(label+" interval",interval_check,q=q,span=T0,free=T,f0=f0,f1=f1,anchor=H,domain=domain)
        return value["end"],value["lo"],value["hi"],value["valid"]
    candidates=[]
    rc,Lc,Rc,okc=interval("Both shoulders",qc)
    center=and_all(g,"Both shoulder root",okc,lt("Positive alpha",0.,alpha),lt("Alpha below one",alpha,1.),
        lt("Both shoulders free start before A",Lc,A),lt("Both shoulders free end after B",B,Rc))
    candidates.append(("Both shoulders",center,qc,rc))
    def quadratic(label,c2,c1,c):
        result=g.call(label,positive_root,a=c2,b=c1,c=c)
        return result["value"],result["valid"]
    # Start+Bend: u=R-H, h=H-A, e=B-H, z=x1, F=f1.
    # Bend+End is its reflection: u=H-L, h=B-H, e=H-A, z=-x0, F=f0.
    # Required origin equation: z = k*u + p*min(F,e-u)*u/(h+u).
    h0=sub("Anchor beyond bend start",H,A);h1=sub("Anchor before bend end",B,H)
    mirrored_start=sub("Mirrored source start",0.,x0)
    g.frame_since("Source and shoulders",common_begin)
    for name,is_left,h,e,z,F in (("Start and bend",True,h0,h1,x1,f1),
                                  ("Bend and end",False,h1,h0,mirrored_start,f0)):
        branch_begin=len(g.nodes)
        simple=g.boolean(name+" no protected contribution","OR",eq(name+" neutral Width",p,0.),eq(name+" no relevant Freeze",F,0.))
        constant=mul(name+" quadratic constant",z,h)
        kh=mul(name+" bend slope times anchor offset",k,h)
        fixed_b=sub(name+" fixed protection linear coefficient",add(name+" fixed linear sum",kh,mul(name+" fixed protected effect",p,F)),z)
        clip_b=sub(name+" clipped protection linear coefficient",add(name+" clipped linear sum",kh,mul(name+" clipped protected effect",p,e)),z)
        yf,okf=quadratic(name+" Full Freeze overlap",k,fixed_b,constant)
        yc,okq=quadratic(name+" Clipped Freeze overlap",kp,clip_b,constant)
        for typ,u,root_ok in (("Affine",div(name+" affine root",z,k),simple),
            ("Full Freeze",yf,and_all(g,name+" full protection root active",okf,g.boolean(name+" full protection not affine","NOT",simple))),
            ("Clipped Freeze",yc,and_all(g,name+" clipped protection root active",okq,g.boolean(name+" clipped protection not affine","NOT",simple)))):
            label=name+" "+typ
            if is_left:
                q=sub(label+" occupied start",sub(label+" calculated free start",add(label+" calculated free end",H,u),T),f0)
            else:
                q=sub(label+" occupied start",sub(label+" calculated free start",H,u),f0)
            r,L,R,ok=interval(label,q)
            if is_left:
                regime=and_all(g,label+" Start and Bend overlap",lt(label+" L before A",L,A),g.compare(label+" R at or before B","LESS_EQUAL",R,B))
                full=g.compare(label+" entire End Freeze inside bend","LESS_EQUAL",r,B)
            else:
                regime=and_all(g,label+" Bend and End overlap",g.compare(label+" L at or after A","GREATER_EQUAL",L,A),lt(label+" R after B",B,R))
                full=g.compare(label+" entire Start Freeze inside bend","GREATER_EQUAL",q,A)
            event=True if typ=="Affine" else full if typ=="Full Freeze" else g.boolean(label+" clipped protection event","NOT",full)
            accepted=and_all(g,label+" unique regime candidate",ok,regime,root_ok,event)
            candidates.append((label,accepted,q,r))
        g.frame_since(name,branch_begin)
    selection_begin=len(g.nodes)
    count=0.;q=i["q"];r=i["r"]
    for label,accept,start,end in candidates:
        count=add(label+" cumulative root count",count,accept)
        q=g.switch(label+" select analytic start","FLOAT",accept,q,start)
        r=g.switch(label+" select analytic end","FLOAT",accept,r,end)
    scope=eq("Exactly one represented regime root",count,1.)
    # q_auto is already the nearest possible preserved placement if the
    # actual paired field certifies it. Otherwise the analytic root is the
    # only possible preserved root in this domain, not a fallback mode.
    choose=and_all(g,"Use unique analytic preserved placement",scope,g.boolean("No exact preserved q_auto","NOT",base["valid"]))
    v={**common,"auto_valid":scope}
    solved=g.call("Validate analytic placement using the same paired allocator",fixed,q=q,r=r,**v)
    for k,kind in (("knots","GEOMETRY"),("stations","GEOMETRY"),("valid","BOOLEAN"),("supported","BOOLEAN"),("width_ok","BOOLEAN")):
        g.put(g.ins(o,k),g.switch("Selected preserved "+k,kind,choose,base[k],solved[k]))
    g.put(g.ins(o,"q_out"),g.switch("Selected occupied start","FLOAT",choose,i["q"],q))
    g.put(g.ins(o,"r_out"),g.switch("Selected occupied end","FLOAT",choose,i["r"],r))
    g.frame_since("Choose placement",selection_begin)
    return g


def build_fit_snap_manual(bpy,auto,selector,manual):
    """Fit Guide only: jointly select immutable After-Margins Freeze stations
    and allocate Manual at the forced q=0, r=guide length.

    Fit has no Origin constraint; in exact arithmetic every physically legal
    pair admits the physical allocation (R24 needs no extra anchor correction).
    Rank *all* pairs before attempting the selected allocation. Unimplemented
    physical saturation or unrepresentable protected knots block this candidate;
    they must not be mistaken for a reason to choose a lower-ranked pair.
    """
    fields=(("guide","After margins guide","GEO"),("guide_valid","Guide valid","BOOL"),
        ("length","Guide length","DIST"),("selected","Has selected faces","BOOL"),
        ("a","Source start","FLOAT"),("b","Source end","FLOAT"),("mode","Length mode","INT"),
        ("f0","Freeze Start request","DIST"),("f1","Freeze End request","DIST"),
        ("snap","Snap Freeze","BOOL"),("rule","Snap rule","INT"),("manual","Manual Mapping","BOOL"),
        ("width","Bend Width percent","FLOAT"),("bias","Allocation Bias","FLOAT"))
    g,i,o=stage(bpy,"D06 Fit Guide joint Snap Freeze Manual candidate",fields,
        (("knots","Paired mapping knots","GEO"),("stations","Mapped immutable guide","GEO"),
         ("valid","Defined Fit snapped solution","BOOL"),("supported","Fit active Snap scope","BOOL"),
         ("found","Ranked pair found","BOOL"),("f0_out","Selected Freeze Start","FLOAT"),("f1_out","Selected Freeze End","FLOAT"),
         ("u","Selected Start station","FLOAT"),("v","Selected End station","FLOAT"),("violations","Direction violations","INT"),
         ("sym_grid","Exact reflected grid","BOOL"),("represented","Protected knots represented","BOOL"),("width_ok","Preserved allocation represented","BOOL")))
    a,b,L=i["a"],i["b"],i["length"]
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    positive=lambda k,x:g.compare(k,"GREATER_THAN",x,0.)
    act0=positive("Raw Start active",i["f0"]);act1=positive("Raw End active",i["f1"])
    active=g.boolean("Any active raw request","OR",act0,act1)
    fit=g.compare("Fit Guide only","EQUAL",i["mode"],0,"INT")
    rule_ok=and_all(g,"Recognized snap rule",g.compare("Rule minimum","GREATER_EQUAL",i["rule"],0,"INT"),
             g.compare("Rule maximum","LESS_EQUAL",i["rule"],2,"INT"))
    supported=and_all(g,"Scoped Fit snapped request",fit,i["snap"],active,rule_ok)
    # Use the existing safe proportional clamp. Do not feed the chosen distances
    # back through it. Fit is evaluated only with q=0 and no placement anchor.
    pre=g.call("Preliminary unsnapped Fit clamp",auto,guide=i["guide"],guide_valid=i["guide_valid"],
        length=L,selected=i["selected"],a=a,b=b,mode=0,custom=L,alignment=0,offset=0.,
        f0=i["f0"],f1=i["f1"],manual=False,snap=False,m0=0.,m1=0.)
    ss=read_point(g,"After immutable S",MAP_S,"FLOAT")
    tags=read_point(g,"After guide roles",GUIDE_TAG,"INT")
    A=point_stat(g,"Actual after Start shoulder",i["guide"],ss,tag_flag(g,"After A",tags,TAG_A))
    B=point_stat(g,"Actual after Bend end",i["guide"],ss,tag_flag(g,"After B",tags,TAG_B))
    size=g.node("Actual after station count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=i["guide"])
    last=sub("Actual last station ID",g.output(size,"Point Count"),1.)
    span=sub("Source span",b,a)
    choice=g.call("Rank entire After-Margins candidate table",selector,guide=i["guide"],A=0.,B=L,length=L,ai=0,bi=last,
        m0=pre["f0_out"],m1=pre["f1_out"],active0=act0,active1=act1,rule=i["rule"],source_span=span,shoulder0=A,shoulder1=sub("Actual after End shoulder",L,B))
    f0,f1=choice["m0_out"],choice["m1_out"]
    U,V=choice["u"],choice["v"]
    x0=add("Represented protected source start",a,f0);x1=sub("Represented protected source end",b,f1)
    t1=sub("Reconstructed End knot",L,f1)
    retained=sub("Represented source free span",x1,x0)
    target_free=sub("Target free span",V,U)
    full=and_all(g,"Full equal Freeze spans",eq("Equal source target lengths",span,L),eq("Source free zero",retained,0.),eq("Target free zero",target_free,0.))
    physical=g.boolean("Physically compatible free intervals","OR",full,and_all(g,"Positive free spans",positive("Free source interval positive",retained),positive("Free target interval positive",target_free)))
    rep=and_all(g,"Exact selected coordinates and represented protected spans",eq("Start station identity",f0,U),eq("End station identity",t1,V),
        eq("Start protected source 1:1",sub("Represented Start span",x0,a),f0),
        eq("End protected source 1:1",sub("Represented End span",b,x1),f1),
        physical)
    verified=and_all(g,"Valid candidate prerequisites",supported,pre["request_valid"],choice["found"],rep)
    # At Fit q=0 there is no continuous placement choice. Absent Manual is
    # represented by the same allocation kernel with neutral effective values.
    r=g.call("Allocate chosen Fit Freeze pair",manual,guide=i["guide"],auto_valid=verified,a=a,b=b,q=0.,r=L,
        f0=f0,f1=f1,fit=True,anchor=0.,width=g.switch("Effective Manual Width","FLOAT",i["manual"],0.,i["width"]),
        bias=g.switch("Effective Manual Bias","FLOAT",i["manual"],0.,i["bias"]))
    for key,value in (("knots",r["knots"]),("stations",r["stations"]),("valid",r["valid"]),("supported",supported),
        ("found",choice["found"]),("f0_out",f0),("f1_out",f1),("u",U),("v",V),("violations",choice["violations"]),
        ("sym_grid",choice["symmetric_grid"]),("represented",rep),("width_ok",r["width_ok"])):
        g.put(g.ins(o,key),value)
    return g


def build_exterior_snap_manual(bpy,auto,selector,manual,field, *, extended=False, witness=False):
    """Original/Custom with source Origin outside or at a source endpoint.

    Exterior unit tails force a unique q independent of any Manual allocation,
    so no inner q search or extra R28 anchor correction is necessary. Active
    Freeze stations are actual After-guide rows within the occupied interval.
    Exact represented rank only. No inference of infeasibility from failed
    representation; a missing pair remains diagnostic pending empty proof.
    """
    fields=(("guide","After margins guide","GEO"),("guide_valid","Guide valid","BOOL"),
        ("length","Guide length","DIST"),("selected","Has selected faces","BOOL"),
        ("a","Source start","FLOAT"),("b","Source end","FLOAT"),("mode","Length mode","INT"),
        ("custom","Custom length","DIST"),("alignment","Alignment","INT"),("offset","Placement offset","DIST"),
        ("f0","Freeze Start request","DIST"),("f1","Freeze End request","DIST"),("snap","Snap Freeze","BOOL"),
        ("rule","Snap rule","INT"),("manual","Manual Mapping","BOOL"),("width","Bend Width percent","FLOAT"),("bias","Allocation Bias","FLOAT"))
    outputs=(("knots","Paired mapping knots","GEO"),("stations","Mapped immutable guide","GEO"),
         ("valid","Defined exterior snapped solution","BOOL"),("supported","Exterior active Snap scope","BOOL"),
         ("found","Ranked pair found","BOOL"),("q","Occupied start","FLOAT"),("r","Occupied end","FLOAT"),("anchor","Requested Origin image","FLOAT"),
         ("f0_out","Selected Freeze Start","FLOAT"),("f1_out","Selected Freeze End","FLOAT"),
         ("u","Selected Start station or inactive endpoint","FLOAT"),("v","Selected End station or inactive endpoint","FLOAT"),
         ("violations","Direction violations","INT"),("sym_grid","Exact reflected grid","BOOL"),
         ("represented","Protected knots represented","BOOL"),("width_ok","Preserved allocation represented","BOOL"))
    if witness and not extended:raise ValueError("Witness requires extended fixed scope")
    if extended:outputs+=(("unsnapped","Proven no station: unsnapped","BOOL"),("neutral_interior","Neutral Original interior scope","BOOL"))
    if witness:outputs+=(("witness","Exact request at preliminary q","BOOL"),)
    g,i,o=stage(bpy,"D06 Fixed placement joint Snap extended" if extended else "D06 Exterior Origin joint Snap Freeze Manual candidate",fields,outputs)
    a,b,L=i["a"],i["b"],i["length"]
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    positive=lambda k,x:g.compare(k,"GREATER_THAN",x,0.)
    or_=lambda k,x,y:g.boolean(k,"OR",x,y)
    act0=positive("Raw Start active",i["f0"]);act1=positive("Raw End active",i["f1"])
    orig=g.compare("Original Length","EQUAL",i["mode"],1,"INT")
    custom=g.compare("Custom Length","EQUAL",i["mode"],2,"INT")
    outside=or_("Origin at or outside source interval",g.compare("Origin before start","GREATER_EQUAL",a,0.),g.compare("Origin after end","LESS_EQUAL",b,0.))
    rule_ok=and_all(g,"Recognized rule",g.compare("Rule minimum","GREATER_EQUAL",i["rule"],0,"INT"),
             g.compare("Rule maximum","LESS_EQUAL",i["rule"],2,"INT"))
    neutral_interior=False
    fixed_scope=outside
    if extended:
        neutral=or_("Manual disabled or neutral parameters",g.boolean("Manual disabled","NOT",i["manual"]),
            and_all(g,"Both Manual parameters neutral",eq("Width zero",i["width"],0.),eq("Bias zero",i["bias"],0.)))
        neutral_interior=and_all(g,"Neutral Original within source",orig,neutral,g.boolean("Origin interior","NOT",outside))
        fixed_scope=or_("Unique q fixed cases",outside,neutral_interior)
    active_scope=and_all(g,"Valid active requested Snap",or_("Non Fit length",orig,custom),i["snap"],or_("Any active request",act0,act1),rule_ok)
    supported=and_all(g,"Scoped fixed snapped request",active_scope,fixed_scope)
    pre=g.call("Preliminary unsnapped automatic placement",auto,guide=i["guide"],guide_valid=i["guide_valid"],length=L,
        selected=i["selected"],a=a,b=b,mode=i["mode"],custom=i["custom"],alignment=i["alignment"],offset=i["offset"],
        f0=i["f0"],f1=i["f1"],manual=False,snap=False,m0=0.,m1=0.)
    q,r,H=pre["q"],pre["r"],pre["anchor"]
    ss=read_point(g,"Actual immutable S",MAP_S,"FLOAT");tags=read_point(g,"Actual guide tags",GUIDE_TAG,"INT")
    A=point_stat(g,"Actual After shoulder Start",i["guide"],ss,tag_flag(g,"Actual A",tags,TAG_A))
    B=point_stat(g,"Actual After bend End",i["guide"],ss,tag_flag(g,"Actual B",tags,TAG_B))
    size=g.node("Actual After station count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=i["guide"])
    last=sub("Actual last station ID",g.output(size,"Point Count"),1.)
    span=sub("Source span",b,a);T=g.switch("Requested target length","FLOAT",orig,i["custom"],span)
    choice=g.call("Rank fixed occupied interval against entire guide",selector,guide=i["guide"],A=q,B=r,length=L,ai=0,bi=last,
        m0=pre["f0_out"],m1=pre["f1_out"],active0=act0,active1=act1,rule=i["rule"],
        source_span=span,target_span=T,shoulder0=A,shoulder1=sub("Actual End shoulder",L,B))
    f0,f1=choice["m0_out"],choice["m1_out"];U,V=choice["u"],choice["v"]
    exact_witness=False
    if witness:
        exact_witness=and_all(g,"Global lower bound attained at automatic q",active_scope,
            g.boolean("General placement outside fixed scope","NOT",fixed_scope),pre["valid"],choice["found"],
            eq("Start request exactly attained",f0,pre["f0_out"]),eq("End request exactly attained",f1,pre["f1_out"]),
            g.compare("No direction violations","EQUAL",choice["violations"],0,"INT"))
    fallback=False
    if extended:
        # If the entire occupied interval is strictly separated from the
        # closed guide domain, no actual station can lie in either snapped
        # protected interval. This is a proof independent of rank/tolerance.
        disjoint=or_("Entire occupied interval outside guide",g.compare("Before guide start","LESS_THAN",r,0.),
            g.compare("After guide end","GREATER_THAN",q,L))
        fallback=and_all(g,"Proved-empty snapped domain",supported,pre["valid"],disjoint,g.boolean("No ranked pair","NOT",choice["found"]))
        f0=g.switch("Diagnostic fallback Start","FLOAT",fallback,f0,pre["f0_out"])
        f1=g.switch("Diagnostic fallback End","FLOAT",fallback,f1,pre["f1_out"])
        U=g.switch("Diagnostic fallback boundary Start","FLOAT",fallback,U,add("Unsnapped Start boundary",q,f0))
        V=g.switch("Diagnostic fallback boundary End","FLOAT",fallback,V,sub("Unsnapped End boundary",r,f1))
    x0=add("Protected source start",a,f0);x1=sub("Protected source end",b,f1)
    u=add("Reconstructed target start",q,f0);v=sub("Reconstructed target end",r,f1)
    free=sub("Actual free source span",x1,x0);target=sub("Actual free target span",V,U)
    full=and_all(g,"Full equal Freeze spans",eq("Equal source target lengths",span,T),eq("Free source zero",free,0.),eq("Free target zero",target,0.))
    physical=or_("Physical free intervals or full identity",full,and_all(g,"Positive free intervals",positive("Positive free source",free),positive("Positive free target",target)))
    rep=and_all(g,"Actual represented protected 1:1 and station identity",eq("Exact Start target station",u,U),eq("Exact End target station",v,V),
        eq("Exact occupied span",sub("Represented occupied span",r,q),T),
        eq("Start source length",sub("Actual protected Start source length",x0,a),f0),
        eq("End source length",sub("Actual protected End source length",b,x1),f1),
        physical)
    has_pair=choice["found"]
    if extended:
        # Neutral Original is a real translation. Require the represented q
        # obtained by preliminary Auto to match the exact forced placement.
        q_ok=or_("Exterior or forced neutral shift",g.boolean("Not neutral interior","NOT",neutral_interior),
            eq("Forced Original q",q,add("Anchor plus source start",H,a)))
        rep=and_all(g,"Extended fixed placement representation",rep,q_ok,
            eq("Actual protected target Start",sub("Target Start span",U,q),f0),
            eq("Actual protected target End",sub("Target End span",r,V),f1))
        has_pair=or_("Actual Snap or proven empty domain fallback",choice["found"],fallback)
    if witness:supported=or_("Fixed scope or lower-bound candidate",supported,exact_witness)
    valid=and_all(g,"Verified exterior pair prerequisites",supported,
        or_("Validated fixed placement request or existing exact solution",and_all(g,"Fixed scope and validated input",fixed_scope,pre["request_valid"]),pre["valid"]),has_pair,rep)
    rmap=g.call("Selected exterior Manual allocation",manual,guide=i["guide"],auto_valid=valid,a=a,b=b,q=q,r=r,
        f0=f0,f1=f1,fit=False,anchor=H,width=g.switch("Effective Manual Width","FLOAT",i["manual"],0.,i["width"]),
        bias=g.switch("Effective Manual Bias","FLOAT",i["manual"],0.,i["bias"]))
    final_valid=rmap["valid"]
    knots,stations=rmap["knots"],rmap["stations"]
    vio=choice["violations"]
    if extended:
        kx=read_point(g,"Final knot X",MAP_X,"FLOAT");ks=read_point(g,"Final knot S",MAP_S,"FLOAT")
        shift_ok=eq("Translation for every row",ks,add("Source knot plus Anchor",kx,H))
        mismatch=point_stat(g,"Any nontranslation row",knots,g.switch("Translation mismatch","FLOAT",shift_ok,1.,0.))
        final_valid=and_all(g,"Verified final fixed placement",final_valid,or_("No neutral translation check needed",
            g.boolean("Not neutral inside","NOT",neutral_interior),eq("All knots translate exactly",mismatch,0.)))
        knots=empty_when(g,"Final verified knots",final_valid,knots)
        stations=empty_when(g,"Final verified mapped stations",final_valid,stations)
        vio=g.switch("No snapped direction count on fallback","INT",fallback,vio,0)
        g.put(g.ins(o,"unsnapped"),fallback);g.put(g.ins(o,"neutral_interior"),neutral_interior)
    if witness:g.put(g.ins(o,"witness"),and_all(g,"Witness validated with uncorrected allocation",exact_witness,final_valid))
    for k,v in (("knots",knots),("stations",stations),("valid",final_valid),("supported",supported),("found",choice["found"]),
        ("q",q),("r",r),("anchor",H),("f0_out",f0),("f1_out",f1),("u",U),("v",V),("violations",vio),
        ("sym_grid",choice["symmetric_grid"]),("represented",rep),("width_ok",rmap["width_ok"])):
        g.put(g.ins(o,k),v)
    return g


def store_face(g,key,geom,name,value):
    n=g.node(key,"GeometryNodeStoreNamedAttribute",data_type="INT",domain="FACE")
    return g.output(g.wire(n,Geometry=geom,Name=name,Value=value))


def strip_boolean_remnants(g,key,mesh):
    """The selected slicer input has only faces; the original loose mesh
    already belongs to D02's untouched bypass. Any face-less edge or point
    produced by the Boolean pair is therefore not an authored loose element.
    Delete edges first, keeping their endpoints until face incidence is read.
    This also removes a loose edge whose two endpoints still belong to faces.
    """
    edge=g.node(key+" edge face incidence","GeometryNodeInputMeshEdgeNeighbors")
    no_face=g.compare(key+" edge has no faces","EQUAL",g.output(edge,"Face Count"),0,"INT")
    mesh=g.delete(key+" remove face-less edges",mesh,"EDGE","EDGE_FACE",no_face)
    vert=g.node(key+" point face incidence","GeometryNodeInputMeshVertexNeighbors")
    no_face=g.compare(key+" point has no faces","EQUAL",g.output(vert,"Face Count"),0,"INT")
    return g.delete(key+" remove face-less points",mesh,"POINT","ALL",no_face)


def build_transit_coordinate(bpy):
    """Two inverse piecewise-linear maps at a fixed working depth.

    D07 records use the nominal X chart. Every row in a given interval
    (including a Follow Profile support) inherits the two bracketing planes.
    D08 cuts the original mesh. D09 uses this chart for row lookup and
    for immediate neighbours at risk of reversing a triangle.
    """
    g=Graph(bpy,"Z-Bend | Transit coordinates","Transit coordinates")
    g.interface("table","Section controls","GEO")
    for name in ("x","y"):g.interface(name,name.upper(),"FLOAT",field=True)
    for k in ("nominal","source","slope","depth"):g.interface(k,k.title(),"FLOAT","OUTPUT")
    inputs=g.inputs();o=g.outputs()
    table,x,y=[g.outs(inputs,name) for name in ("table","x","y")]
    def data(j):
        key=TRANSIT_DATA[j]
        vector=sample_point(g,"Get "+key,table,read_point(g,"Read "+key,key,"FLOAT_VECTOR"),0,"FLOAT_VECTOR")
        return g.xyz("Controls "+key,vector)
    nominal=x;source=x;slope=0.;depth=0.
    for j,k in ((0,"Start "),(3,"End ")):
        L,a,u=data(j);R,b,v=data(j+1);m,n,d=data(j+2)
        local=x if not j else g.math(k+"reverse","MULTIPLY",x,-1.)
        def shift(label,c,m):
            return g.math(k+label+" on plane","ADD",c,g.math(k+label+" shift","MULTIPLY",m,dy))
        dy=g.math(k+"relative depth","SUBTRACT",y,d)
        U=shift("first",u,m);V=shift("last",v,n)
        interior=and_all(g,k+"active interior",g.compare(k+"after limit","GREATER_THAN",local,L),
            g.compare(k+"before limit","LESS_THAN",local,R))
        def interpolate(label,x0,x1,targets):
            # Bracket a point in either direction. Exact endpoints avoid
            # disagreement between the cutter, seam guard and D09.
            key=k+label
            first=g.compare(key+" near","LESS_THAN",local,x0)
            last=g.compare(key+" far","GREATER_THAN",local,x1)
            def choose(key0,l,a,b,r):
                lo=g.switch(key+key0+" lo","FLOAT",first,a,l)
                hi=g.switch(key+key0+" hi","FLOAT",first,b,a)
                return (g.switch(key+key0+" lower","FLOAT",last,lo,b),
                        g.switch(key+key0+" upper","FLOAT",last,hi,r))
            lo,hi=choose(" input",L,x0,x1,R)
            t=g.math(key+" factor","DIVIDE",g.math(key+" delta","SUBTRACT",local,lo),g.math(key+" extent","SUBTRACT",hi,lo))
            values=[]
            for name,coords in targets:
                low,high=choose(name,*coords)
                val=g.math(key+name+" lerp","ADD",low,g.math(key+name+" partial","MULTIPLY",t,
                    g.math(key+name+" span","SUBTRACT",high,low)))
                val=g.switch(key+name+" exact end","FLOAT",g.compare(key+name+" at end","EQUAL",local,hi),val,high)
                if j:val=g.math(key+name+" reflect","MULTIPLY",val,-1.)
                values.append(val)
            return values
        actual,tilt=interpolate(" to mesh",a,b,((" source",(L,u,v,R)),(" slope",(0.,m,n,0.))))
        mapped,=interpolate(" to guide",U,V,((" base",(L,a,b,R)),))
        nominal=g.switch(k+"nominal X","FLOAT",interior,nominal,mapped)
        source=g.switch(k+"axis X","FLOAT",interior,source,actual)
        slope=g.switch(k+"plane slope","FLOAT",interior,slope,tilt)
        depth=g.switch(k+"plane depth","FLOAT",interior,depth,d)
    for key,val in (("nominal",nominal),("source",source),("slope",slope),("depth",depth)):
        g.put(g.ins(o,key),val)
    return g


def plane_x(g,key,station,y,controls):
    """X coordinate of the current cutter at depth y, in source space."""
    if "tilt" not in controls:return station
    dy=g.math(key+" relative Y","SUBTRACT",y,controls["axis_y"])
    return g.math(key+" plane X","ADD",station,g.math(key+" plane offset","MULTIPLY",dy,controls["tilt"]))


PLANE_INPUTS=(("tilt","Cut slope","FLOAT"),("axis_y","Flat guide Y","FLOAT"))



def build_axis_cut(bpy, *, diagnostic_local_x=False, diagnostic_right_triangle=False, diagnostic_dyadic_triangle=False, diagnostic_circle=False, planar=False):
    """D08 primitive: one original island and one plane.
    Evaluate X = station + slope * (Y - guide depth) on the actual cutter.
    Caller must supply a face-only original island and a validated cut plan.
    Production uses the legacy analytical bounding triangle and removes
    generated face-less edges/points before the next Boolean iteration.
    Diagnostic switches are private, test-only, never selected by generate().
    They are separate numerical experiments, not an automatic recovery path.
    """
    if planar and (diagnostic_local_x or diagnostic_right_triangle or diagnostic_dyadic_triangle or diagnostic_circle):raise ValueError("Diagnostic X variants only")
    if diagnostic_dyadic_triangle and (diagnostic_local_x or diagnostic_right_triangle or diagnostic_circle):raise ValueError("Separate dyadic experiment")
    fields=(("geo","Island","GEO"),)+((("p","Plane origin","VECTOR"),("n","Unit plane normal","VECTOR")) if planar else (("x","Cut X","DIST"),))
    batch_x=not (planar or diagnostic_local_x or diagnostic_right_triangle or diagnostic_dyadic_triangle or diagnostic_circle)
    if batch_x:
        fields+=(("defer_weld","Defer X weld to island end","BOOL"),
                 ("bound_min","Original island min","VECTOR"),("bound_max","Original island max","VECTOR"),*PLANE_INPUTS)
    g,i,o=stage(bpy,"D08 Single Island Planar Cut" if planar else "D08 Single Island X Cut",fields,(("cut","Cut mesh","GEO"),("valid","Necessary partition checks pass","BOOL"),("cutter","Actual Boolean cutter","GEO")))
    mark="Z_Bend_CutterOrigin"
    working=i["geo"]
    cut_x=0. if planar else i["x"]
    if diagnostic_local_x:
        p=g.output(g.node("Experimental source position","GeometryNodeInputPosition"),"Position")
        px,py,pz=g.xyz("Experimental source coordinates",p)
        local=g.combine("Cut-relative X",g.math("Subtract cut origin","SUBTRACT",px,cut_x),py,pz)
        working=g.set_position("Experimental cut-relative source",working,local)
        cut_x=0.
    # FLOAT preserves original EDGE data on the split parts of input edges.
    # A new open boundary between the two partitions has no original edge.
    # Diagnostic variants keep the raw FLOAT coordinates for comparison.
    original_edge=None
    if not (planar or diagnostic_local_x or diagnostic_right_triangle or diagnostic_dyadic_triangle or diagnostic_circle):
        capture=g.node("Mark original edges","GeometryNodeCaptureAttribute",domain="EDGE")
        capture.capture_items.clear()
        capture.capture_items.new("INT","Original edge")
        g.wire(capture,Geometry=working,Original_edge=1)
        working=g.output(capture)
        original_edge=g.output(capture,"Original edge")
    source=store_face(g,"Mark source faces",working,mark,1)
    if planar:
        # No mesh rotation or translation. Project the envelope only; preserve
        # every authored coordinate through the FLOAT cut itself.
        nx,ny,_=g.xyz("Unit normal components",i["n"])
        uaxis=g.combine("Transverse plane unit axis",g.math("Negative normal Y","MULTIPLY",ny,-1.),nx)
        p=g.output(g.node("Source position for envelope","GeometryNodeInputPosition"),"Position")
        rel=g.vector_math("Relative to plane origin","SUBTRACT",p,i["p"])
        yy=vdot(g,"Projected in-plane coordinate",rel,uaxis);_,_,zz=g.xyz("Relative source height",rel)
        y0=point_stat(g,"Projected min U",source,yy,output="Min");y1=point_stat(g,"Projected max U",source,yy)
        z0=point_stat(g,"Projected min Z",source,zz,output="Min");z1=point_stat(g,"Projected max Z",source,zz)
    else:
        b=g.node("Island bounds","GeometryNodeBoundBox");g.wire(b,Geometry=source)
        lo,hi=g.output(b,"Min"),g.output(b,"Max")
        if batch_x:
            lo=g.switch("Fixed original island minimum","VECTOR",i["defer_weld"],lo,i["bound_min"])
            hi=g.switch("Fixed original island maximum","VECTOR",i["defer_weld"],hi,i["bound_max"])
        _,y0,z0=g.xyz("Lower bound",lo);_,y1,z1=g.xyz("Upper bound",hi)
    sy=g.math("Y span","SUBTRACT",y1,y0);sz=g.math("Z span","SUBTRACT",z1,z0)
    cy=g.math("Y center","ADD",y0,g.math("Y halfspan","MULTIPLY",sy,.5))
    pad=g.math("Padding min 0.01","MAXIMUM",.01,g.math("Padding 2 percent","MULTIPLY",.02,g.math("Max span","MAXIMUM",sy,sz)))
    circ=g.node("Triangle from Mesh Circle","GeometryNodeMeshCircle",fill_type="NGON")
    # The production cutter is exactly one filled triangle; Set Position
    # determines all three corners analytically (legacy 4.0.9 / 5.1).
    circle_variant=diagnostic_circle or diagnostic_local_x
    radius=1.
    if circle_variant:
        radius=g.math("Covering triangle radius","ADD",g.math("Span sum","ADD",sy,sz),g.math("Double padding","MULTIPLY",pad,2.))
    g.wire(circ,Vertices=3,Radius=radius)
    if diagnostic_dyadic_triangle:
        # Test an exact axis-aligned FLOAT cutter plane independently of
        # source transforms: equal power-of-two legs, hence exact cross-axis
        # normal for representable ordinary ranges. The triangle encloses
        # [-R,R]^2, which includes every padded transverse bound.
        # This is a fixed diagnostic variant, never automatic recovery.
        magnitudes=[g.math("Absolute transverse bound "+str(k),"ABSOLUTE",v) for k,v in enumerate((y0,y1,z0,z1))]
        maximum=g.math("Greatest bound magnitude","MAXIMUM",g.math("Largest Y magnitude","MAXIMUM",*magnitudes[:2]),g.math("Largest Z magnitude","MAXIMUM",*magnitudes[2:]))
        extent=g.math("Padded absolute extent","ADD",maximum,pad)
        exponent=g.math("Conservative binary exponent","ADD",g.math("Ceiling base two logarithm","CEIL",g.math("Logarithm of extent","LOGARITHM",extent,2.)),1.)
        R=g.math("Dyadic extent","POWER",2.,exponent)
        lo=g.math("Negative dyadic extent","MULTIPLY",R,-1.)
        hi=g.math("Triple dyadic extent","MULTIPLY",R,3.)
        idx=g.output(g.node("Dyadic triangle index","GeometryNodeInputIndex"),"Index")
        Y=g.switch("Dyadic triangle Y","FLOAT",g.compare("Dyadic second point","EQUAL",idx,1,"INT"),lo,hi)
        Z=g.switch("Dyadic triangle Z","FLOAT",g.compare("Dyadic third point","EQUAL",idx,2,"INT"),lo,hi)
        xyz=g.combine("Exactly axial dyadic triangle",cut_x,Y,Z)
    elif diagnostic_right_triangle:
        # Retain Mesh Circle(3) NGON topology. Place its vertices at a right
        # triangle enclosing the entire padded transverse bounding rectangle.
        # In local normalized rectangle coordinates the hypotenuse is u+v=2.
        idx=g.output(g.node("Experimental triangle index","GeometryNodeInputIndex"),"Index")
        lo_y=g.math("Padded lower Y","SUBTRACT",y0,pad)
        lo_z=g.math("Padded lower Z","SUBTRACT",z0,pad)
        def far(key,lo,span):
            twice_pad=g.math(key+" double pad","MULTIPLY",pad,2.)
            return g.math(key+" far endpoint","ADD",lo,g.math(key+" double padded span","MULTIPLY",
                g.math(key+" padded span","ADD",span,twice_pad),2.))
        Y=g.switch("Experimental triangle Y","FLOAT",g.compare("Triangle second point","EQUAL",idx,1,"INT"),lo_y,far("Y",lo_y,sy))
        Z=g.switch("Experimental triangle Z","FLOAT",g.compare("Triangle third point","EQUAL",idx,2,"INT"),lo_z,far("Z",lo_z,sz))
        xyz=g.combine("Exact right triangle X plane",cut_x,Y,Z)
    else:
        if circle_variant:
            # Preserve historical numerical circle experiment, not a fallback.
            cz=g.math("Z center","ADD",z0,g.math("Z halfspan","MULTIPLY",sz,.5))
            p=g.output(g.node("Circle local position","GeometryNodeInputPosition"),"Position")
            u,v,_=g.xyz("Circle XY",p)
            U=g.math("Center cutter Y","ADD",u,cy);Z=g.math("Center cutter Z","ADD",v,cz)
        else:
            # Legacy triangle: A=(yc, zmax+m+H), B=(yc-W,zmin-m),
            # C=(yc+W,zmin-m). W/H are padded transverse spans.
            # At padded top, the triangle covers [yc-W/2,yc+W/2].
            # Actual source bounds lie strictly inside; winding A,B,C
            # gives normal +X (or +n in the planar support frame).
            double_pad=g.math("Twice envelope padding","MULTIPLY",pad,2.)
            W=g.math("Padded transverse width","ADD",sy,double_pad)
            H=g.math("Padded transverse height","ADD",sz,double_pad)
            bottom=g.math("Triangle bottom","SUBTRACT",z0,pad)
            top=g.math("Triangle apex","ADD",g.math("Padded upper height","ADD",z1,pad),H)
            left=g.math("Triangle left","SUBTRACT",cy,W)
            right=g.math("Triangle right","ADD",cy,W)
            idx=g.output(g.node("Triangle vertex index","GeometryNodeInputIndex"),"Index")
            first=g.compare("Triangle apex index","EQUAL",idx,0,"INT")
            second=g.compare("Triangle left index","EQUAL",idx,1,"INT")
            U=g.switch("Triangle Y by vertex","FLOAT",first,g.switch("Triangle base Y","FLOAT",second,right,left),cy)
            Z=g.switch("Triangle Z by vertex","FLOAT",first,bottom,top)
        if planar:
            planar_offset=g.vector_math("In-plane triangle offset","ADD",vscale(g,"Transverse offset",uaxis,U),g.combine("Height offset",0.,0.,Z))
            xyz=g.vector_math("Place Planar triangle","ADD",i["p"],planar_offset)
        else:xyz=g.combine("Exact X plane",plane_x(g,"Cutter",cut_x,U,i),U,Z)
    cutter=store_face(g,"Mark cutter faces",g.set_position("Place triangle",g.output(circ,"Mesh"),xyz),mark,2)
    # Expose the very same geometry connected to both native Boolean nodes.
    g.put(g.ins(o,"cutter"),cutter)
    result=[]
    for op in ("DIFFERENCE","INTERSECT"):
        n=g.node("FLOAT "+op,"GeometryNodeMeshBoolean",operation=op,solver="FLOAT")
        # 5.3 Difference has Mesh 1/2; Intersect may use a single multi-input.
        inputs=[s for s in n.inputs if s.enabled and s.bl_idname=="NodeSocketGeometry"]
        if op=="INTERSECT" and len(inputs)==1 and inputs[0].is_multi_input:
            g.put(inputs[0],source);g.put(inputs[0],cutter)
        else:
            g.wire(n,Mesh_1=source,Mesh_2=cutter)
        a=g.node(op+" Provenance","GeometryNodeInputNamedAttribute",data_type="INT");g.wire(a,Name=mark)
        is_cutter=g.compare(op+" Cutter marker","EQUAL",g.output(a,"Attribute"),2,"INT")
        result.append(g.delete(op+" Remove cutter faces",g.output(n,"Mesh"),"FACE","ALL",is_cutter))
    j=g.join("Join both FLOAT partitions",*result)
    # Cutter FACE provenance alone cannot remove edges or points that FLOAT
    # emits without any adjacent face. Exclude them BEFORE welding and before
    # the next Repeat step recomputes its bounds from the surface.
    j=strip_boolean_remnants(g,"After Boolean pair",j)
    pos=g.output(g.node("Cut mesh position","GeometryNodeInputPosition"),"Position")
    if planar:signed=vdot(g,"Signed distance to Planar cut",g.vector_math("Relative output position","SUBTRACT",pos,i["p"]),i["n"])
    else:
        x,y,z=g.xyz("Cut mesh X",pos)
        cut_x=plane_x(g,"Seam",cut_x,y,i)
        if original_edge is not None:
            adjacency=g.node("Edge faces","GeometryNodeInputMeshEdgeNeighbors")
            boundary=g.boolean("New cut boundary","AND",g.compare("New edge","EQUAL",original_edge,0,"INT"),
                               g.compare("One face","EQUAL",g.output(adjacency,"Face Count"),1,"INT"))
            edges=g.node("Cut boundary edges","GeometryNodeFieldOnDomain",data_type="FLOAT",domain="EDGE")
            g.wire(edges,Value=boundary)
            on_cut=g.compare("Touches cut edge","GREATER_THAN",g.output(edges,"Value"),0.)
            # Correct the plane component of new native cut boundaries before
            # R26. Transverse positions, UV and material transfer stay native.
            project=g.node("Place cut on X","GeometryNodeSetPosition")
            g.wire(project,Geometry=j,Selection=on_cut,Position=g.combine("Exact cut X",cut_x,y,z))
            j=g.output(project)
        signed=g.math("X minus CutX","SUBTRACT",x,cut_x)
    dist=g.math("Distance to current plane","ABSOLUTE",signed)
    on=g.compare("Only current plane","LESS_EQUAL",dist,EPS_MERGE)
    merge=g.node("R26 Plane Local Merge","GeometryNodeMergeByDistance")
    # Verified via Blender 5.3.0 CI run 45887974728: Mode is a MENU INPUT.
    # Do not use node.mode and do not change the solver or EPS.
    g.wire(merge,Geometry=j,Selection=on,Distance=EPS_MERGE)
    set_menu(merge,"Mode","ALL","All")
    out=strip_boolean_remnants(g,"After local merge",g.output(merge))
    if batch_x:
        # Deliberately keep the two partitions unwelded for subsequent cuts.
        # The ordinary standalone primitive continues to weld immediately.
        out=g.switch("Leave partitions unwelded until island end","GEOMETRY",i["defer_weld"],out,j)
    # Necessary (not sufficient) partition witness. Read the actual output
    # positions in CORNER context at the same plane and EPS as R26. A retained
    # face whose corners straddle the plane outside EPS proves a missed or
    # drifted cut. This never changes geometry, the cutter, or merge selection.
    if OPT21_FACE_WITNESS and batch_x:
        # Each face's minimum and maximum signed corner distance suffice;
        # no need to count every positive/negative corner twice. Compare
        # the actual signed extrema against the original +/- EPS.
        fi=g.output(g.node("Current cut output face index","GeometryNodeInputIndex"),"Index")
        def extreme(key,weight):
            c=g.node(key+" corner","GeometryNodeCornersOfFace")
            g.wire(c,Face_Index=fi,Weights=weight,Sort_Index=0)
            return cleanup_at(g,key+" actual signed distance","CORNER","FLOAT",signed,g.output(c,"Corner Index"))
        low=extreme("Minimum cut face",signed)
        high=extreme("Maximum cut face",g.math("Descending signed distance","MULTIPLY",signed,-1.))
        crosses=and_all(g,"Retained face straddles actual cut",
            g.compare("Face min outside plane","LESS_THAN",low,-EPS_MERGE),
            g.compare("Face max outside plane","GREATER_THAN",high,EPS_MERGE))
        lineage=g.node("Post-merge source provenance","GeometryNodeInputNamedAttribute",data_type="INT");g.wire(lineage,Name=mark)
        source_face=and_all(g,"Retained face is known source",g.output(lineage,"Exists"),
            g.compare("Retained source face mark","EQUAL",g.output(lineage,"Attribute"),1,"INT"))
        bad=g.boolean("Crossed or unknown source face","OR",crosses,g.boolean("Unknown source face","NOT",source_face))
        stat=g.node("One postcondition scan of actual faces","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
        g.wire(stat,Geometry=out,Attribute=g.switch("Invalid face indicator","FLOAT",bad,0.,1.))
        no_cross=g.compare("Every retained face partitioned and known","EQUAL",g.output(stat,"Max"),0.)
        known=True
    else:
        corner=g.output(g.node("Actual post-merge corner index","GeometryNodeInputIndex"),"Index")
        face_of=g.node("Actual post-merge face of corner","GeometryNodeFaceOfCorner")
        g.wire(face_of,Corner_Index=corner);face=g.output(face_of,"Face Index")
        def crossing_side(key,op,bound):
            n=g.node(key+" corner count","GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
            g.wire(n,Value=g.compare(key+" outside R26 plane",op,signed,bound),Group_ID=face)
            return g.compare(key+" has corners","GREATER_THAN",g.output(n,"Total"),0,"INT")
        crosses=and_all(g,"Retained face straddles actual cut",
            crossing_side("Negative side","LESS_THAN",-EPS_MERGE),
            crossing_side("Positive side","GREATER_THAN",EPS_MERGE))
        cross_stat=g.node("Any surviving crossed face","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="CORNER")
        g.wire(cross_stat,Geometry=out,Attribute=g.switch("Crossed face indicator","FLOAT",crosses,0.,1.))
        no_cross=g.compare("All retained faces lie within one halfspace","EQUAL",g.output(cross_stat,"Max"),0.)
        lineage=g.node("Post-merge source provenance","GeometryNodeInputNamedAttribute",data_type="INT");g.wire(lineage,Name=mark)
        source_face=and_all(g,"Retained face is known source",g.output(lineage,"Exists"),
            g.compare("Retained source face mark","EQUAL",g.output(lineage,"Attribute"),1,"INT"))
        face_stat=g.node("Any ambiguous or retained cutter face","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
        g.wire(face_stat,Geometry=out,Attribute=g.switch("Unknown origin indicator","FLOAT",source_face,1.,0.))
        known=g.compare("No retained unknown face","EQUAL",g.output(face_stat,"Max"),0.)
    # Complete loss of a nonempty source is also an explicit failure.
    src_size=g.node("Count original source faces","GeometryNodeAttributeDomainSize",component="MESH");g.wire(src_size,Geometry=source)
    out_size=g.node("Count retained output faces","GeometryNodeAttributeDomainSize",component="MESH");g.wire(out_size,Geometry=out)
    nonempty=g.boolean("Empty input or nonempty partition","OR",
        g.compare("Source already empty","EQUAL",g.output(src_size,"Face Count"),0,"INT"),
        g.compare("Output retains a face","GREATER_THAN",g.output(out_size,"Face Count"),0,"INT"))
    valid=and_all(g,"Necessary native partition postconditions",no_cross,known,nonempty)
    g.put(g.ins(o,"valid"),valid)
    if diagnostic_local_x:
        p=g.output(g.node("Experimental output position","GeometryNodeInputPosition"),"Position")
        px,py,pz=g.xyz("Experimental output coordinates",p)
        restored=g.combine("Restore original coordinate frame",g.math("Add cut origin","ADD",px,i["x"]),py,pz)
        out=g.set_position("Experimental restore source X",out,restored)
    g.put(g.ins(o,"cut"),out)
    return g


# Provenance-aware cut cleanup (author-approved TEST16/17). A Boolean interpolates arbitrary vertex
# attributes: a copied Boolean flag is not provenance. Compare coordinates
# to the immutable original island and to the immediately preceding mesh.
SLICE_BIRTH="Z_Bend_SliceBirth"
SUPPORT_BIRTH="Z_Bend_SupportBirth"
SLICE_BIRTH_X="Z_Bend_SliceBirthX"
SUPPORT_BIRTH_X="Z_Bend_SupportBirthStation"
EDGE_BIRTH="Z_Bend_EdgeBirth"
CLEAN_CLASS="Z_Bend_CleanupClass"
CLEAN_BIRTH="Z_Bend_CleanupBirth"
CLEAN_UV="Z_Bend_CleanupUVSafe"
CLEAN_CANDIDATE="Z_Bend_CleanupCandidate"
COLLAPSE_IDS={d:"Z_Bend_Collapse"+d+"ID" for d in ("POINT","EDGE","FACE","CORNER")}


def cleanup_sample(g,key,geo,domain,kind,value,index):
    n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
    g.wire(n,Geometry=geo,Value=value,Index=index)
    return g.output(n,"Value")


def cleanup_at(g,key,domain,kind,value,index):
    n=g.node(key,"GeometryNodeFieldAtIndex",domain=domain,data_type=kind)
    g.wire(n,Index=index,Value=value)
    return g.output(n,"Value")


def cleanup_store(g,key,geo,domain,kind,name,value):
    n=g.node(key,"GeometryNodeStoreNamedAttribute",domain=domain,data_type=kind)
    g.wire(n,Geometry=geo,Name=name,Value=value)
    return g.output(n)


def cleanup_distance(g,key,a,b):
    n=g.node(key,"ShaderNodeVectorMath",operation="DISTANCE")
    g.put(n.inputs[0],a);g.put(n.inputs[1],b)
    return g.output(n,"Value")


def cleanup_proximity(g,key,geo,kind,pos):
    n=g.node(key,"GeometryNodeProximity",target_element=kind)
    g.wire(n,Geometry=geo,Sample_Position=pos)
    return g.output(n,"Distance"),g.output(n,"Is Valid")


def build_cut_birth(bpy, *, planar=False):
    """Mark actual creation stage; compare output against prior true positions.
    0 = pre-stage point; positive = chronological Boolean iteration;
    -1 = unexpected location (protect). Attributes are re-derived, not trusted
    from Boolean's integer interpolation. Keep the birth plane coordinate.
    """
    attr,position=(SUPPORT_BIRTH,SUPPORT_BIRTH_X) if planar else (SLICE_BIRTH,SLICE_BIRTH_X)
    fields=(("mesh","After Boolean","GEO"),("prior","Before Boolean","GEO"),
            ("step","One-based Boolean step","INT"),("station","Birth station","FLOAT"))
    if planar:fields+=(("p","Support plane origin","VECTOR"),("n","Support plane normal","VECTOR"))
    else:fields+=PLANE_INPUTS
    g,i,o=stage(bpy,"D10 Support point and edge birth" if planar else "D08 Slice point and edge birth",fields,(("mesh_out","Marked mesh","GEO"),))
    pos=g.output(g.node("Actual output position","GeometryNodeInputPosition"),"Position")
    nearest=g.node("Nearest pre-step point","GeometryNodeSampleNearest",domain="POINT")
    g.wire(nearest,Geometry=i["prior"],Sample_Position=pos)
    idx=g.output(nearest,"Index")
    prev_pos=sample_point(g,"Sample before-cut position",i["prior"],pos,idx,"FLOAT_VECTOR")
    same=g.compare("Previously existing coordinate","LESS_EQUAL",cleanup_distance(g,"Point difference",pos,prev_pos),EPS_MERGE)
    old=sample_point(g,"Read actual earlier birth",i["prior"],read_point(g,"Earlier birth",attr,"INT"),idx,"INT")
    old_x=sample_point(g,"Read earlier birth plane",i["prior"],read_point(g,"Earlier plane",position,"FLOAT"),idx,"FLOAT")
    signed=vdot(g,"Signed support distance",g.vector_math("Relative to support","SUBTRACT",pos,i["p"]),i["n"]) if planar else g.math("Signed X distance","SUBTRACT",g.xyz("Cut position",pos)[0],plane_x(g,"Birth",i["station"],g.xyz("Birth position",pos)[1],i))
    on=g.compare("At current actual plane","LESS_EQUAL",g.math("Absolute plane distance","ABSOLUTE",signed),EPS_MERGE)
    born=g.switch("Only proven newly created cut point","INT",on,-1,i["step"])
    birth=g.switch("Retain previous point birth","INT",same,born,old)
    stage_x=g.switch("Retain previous plane coordinate","FLOAT",same,i["station"],old_x)
    mesh=i["mesh"]
    if OPT21_SHARED_BIRTH:
        # Evaluate the shared nearest-predecessor field once. Independent
        # Store Named Attribute nodes otherwise materialize it twice.
        cap=g.node("Capture both proven point birth fields","GeometryNodeCaptureAttribute",domain="POINT")
        cap.capture_items.clear()
        cap.capture_items.new("INT","Birth ID")
        cap.capture_items.new("FLOAT","Birth station")
        g.wire(cap,Geometry=mesh,Birth_ID=birth,Birth_station=stage_x)
        mesh=g.output(cap);birth=g.output(cap,"Birth ID");stage_x=g.output(cap,"Birth station")
    mesh=store_point(g,"Write actual point birth",mesh,attr,"INT",birth)
    mesh=store_point(g,"Write birth station",mesh,position,"FLOAT",stage_x)
    # Edge IDs are reconstructed from actual geometry, not integer
    # interpolation by Boolean. A split piece of any previous edge keeps
    # its previous birth. Sample Nearest EDGE searches real segments (5.3).
    ev=g.node("Actual output edge endpoints","GeometryNodeInputMeshEdgeVertices")
    ea,eb=g.output(ev,"Position 1"),g.output(ev,"Position 2")
    mid=vscale(g,"Actual edge midpoint",g.vector_math("Sum edge endpoints","ADD",ea,eb),.5)
    near_edge=g.node("Nearest previous actual edge","GeometryNodeSampleNearest",domain="EDGE")
    g.wire(near_edge,Geometry=i["prior"],Sample_Position=mid)
    old_i=g.output(near_edge,"Index")
    old_a=cleanup_sample(g,"Previous edge first endpoint",i["prior"],"EDGE","FLOAT_VECTOR",ea,old_i)
    old_b=cleanup_sample(g,"Previous edge second endpoint",i["prior"],"EDGE","FLOAT_VECTOR",eb,old_i)
    old_id=cleanup_sample(g,"Previous edge birth ID",i["prior"],"EDGE","INT",read_point(g,"Previous edge provenance",EDGE_BIRTH,"INT"),old_i)
    span=g.vector_math("Previous edge segment","SUBTRACT",old_b,old_a)
    span2=vdot(g,"Previous segment squared length",span,span)
    def on_ancestor(key,point):
        rel=g.vector_math(key+" relative","SUBTRACT",point,old_a)
        t=g.math(key+" segment parameter","DIVIDE",vdot(g,key+" projected distance",rel,span),span2)
        clamped=g.math(key+" clamped upper","MINIMUM",g.math(key+" clamped lower","MAXIMUM",t,0.),1.)
        q=g.vector_math(key+" closest segment point","ADD",old_a,vscale(g,key+" segment offset",span,clamped))
        return g.compare(key+" on previous segment","LESS_EQUAL",cleanup_distance(g,key+" residual",point,q),EPS_MERGE)
    a_in=on_ancestor("First endpoint",ea);b_in=on_ancestor("Second endpoint",eb)
    mid_in=on_ancestor("Midpoint",mid)
    old_size=g.node("Previous edge count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(old_size,Geometry=i["prior"])
    has_old=g.compare("Prior edges exist","GREATER_THAN",g.output(old_size,"Edge Count"),0,"INT")
    inherited=and_all(g,"Both endpoints on one actual predecessor",has_old,a_in,b_in)
    def at_plane(key,p):
        d=vdot(g,key+" signed support distance",g.vector_math(key+" relative to plane","SUBTRACT",p,i["p"]),i["n"]) if planar else g.math(key+" signed station distance","SUBTRACT",g.xyz(key+" edge coordinates",p)[0],i["station"])
        return g.compare(key+" on actual cut plane","LESS_EQUAL",g.math(key+" absolute distance","ABSOLUTE",d),EPS_MERGE)
    # The original boundary cannot contain the entire output segment if an
    # interior witness lies away from all old edges. A midpoint coincident
    # with an unrelated pre-edge is ambiguous; retain rather than guess.
    away=g.boolean("Midpoint away from nearest actual old segment","NOT",mid_in)
    fresh=and_all(g,"Only new edges on actual cut",has_old,away,at_plane("First endpoint",ea),at_plane("Second endpoint",eb))
    new_id=g.switch("Unproven edge birth stays unknown","INT",fresh,-1,i["step"])
    edge_id=g.switch("Inherit both full and split old edges","INT",inherited,new_id,old_id)
    mesh=cleanup_store(g,"Record actual edge birth",mesh,"EDGE","INT",EDGE_BIRTH,edge_id)
    g.put(g.ins(o,"mesh_out"),mesh)
    return g


def cleanup_cut_candidate(g,key,birth):
    """Candidate iff the point and its EXACTLY two edges share a positive cut ID."""
    idx=g.output(g.node(key+" point index","GeometryNodeInputIndex"),"Index")
    vn=g.node(key+" vertex neighbours","GeometryNodeInputMeshVertexNeighbors")
    ids=[]
    for k in range(2):
        e=g.node(key+f" incident edge {k}","GeometryNodeEdgesOfVertex")
        g.wire(e,Vertex_Index=idx,Sort_Index=k,Weights=idx)
        ids.append(cleanup_at(g,key+f" edge birth {k}","EDGE","INT",
            read_point(g,key+f" read edge origin {k}",EDGE_BIRTH,"INT"),g.output(e,"Edge Index")))
    return and_all(g,key+" exactly two edges from point birth cut",
        g.compare(key+" exactly two edges","EQUAL",g.output(vn,"Vertex Count"),2,"INT"),
        g.compare(key+" point born in a cut","GREATER_THAN",birth,0,"INT"),
        g.compare(key+" first edge same cut","EQUAL",ids[0],birth,"INT"),
        g.compare(key+" second edge same cut","EQUAL",ids[1],birth,"INT"))


def cleanup_classify(g,geo,reference,birth_attr,on):
    pos=g.output(g.node("Classify actual point position","GeometryNodeInputPosition"),"Position")
    dp,vp=cleanup_proximity(g,"Distance to immutable input points",reference,"POINTS",pos)
    birth=read_point(g,"Read checked point birth",birth_attr,"INT")
    original=g.boolean("Protect zero birth and coincident original points","OR",
        g.compare("Born before slicing","EQUAL",birth,0,"INT"),
        and_all(g,"Coincident input point",vp,g.compare("Coincides with original point","LESS_EQUAL",dp,EPS_MERGE)))
    candidate=and_all(g,"Proven same-cut degree-two point",vp,on,cleanup_cut_candidate(g,"Classification",birth))
    known=g.compare("Positive birth","GREATER_THAN",birth,0,"INT")
    clazz=g.switch("New noncandidate or uncertain point","INT",known,3,1)
    clazz=g.switch("Mark only two-edge same-cut candidates","INT",candidate,clazz,2)
    clazz=g.switch("Protect original point","INT",original,clazz,0)
    marked=store_point(g,"Record origin class for diagnostics",geo,CLEAN_CLASS,"INT",clazz)
    return store_point(g,"Record actual candidate birth",marked,CLEAN_BIRTH,"INT",birth)


def cleanup_corner_context(g,key,idx):
    corner=g.node(key+" corners","GeometryNodeCornersOfVertex")
    g.wire(corner,Vertex_Index=idx,Sort_Index=0)
    c0=g.output(corner,"Corner Index")
    other=g.node(key+" second corner","GeometryNodeCornersOfVertex")
    g.wire(other,Vertex_Index=idx,Sort_Index=1)
    return c0,g.output(other,"Corner Index"),g.output(corner,"Total")


def build_cleanup_uv_witness(bpy):
    """All evaluated FLOAT2/CORNER layers (including all UV maps), discovered
    at evaluation. Protect any point where its UV is not a linear sample
    between its two face-adjacent corners. No fixed UVMap name.
    """
    g,i,o=stage(bpy,"D08 D10 Cleanup UV linearity",(("geo","Before cleanup","GEO"),),(("mesh","UV protected geometry","GEO"),))
    names=g.node("Discover all corner 2D attributes","GeometryNodeGetAttributeNames")
    g.wire(names,Geometry=i["geo"],Filter_Data_Type=True,Filter_Domain=True)
    set_menu(names,"Data Type","FLOAT2","2D Vector")
    set_menu(names,"Domain","CORNER","Face Corner")
    length=g.node("Number of UV layers","GeometryNodeListLength",data_type="STRING")
    g.wire(length,List=g.output(names,"Names"))
    initial=store_point(g,"Initially UV safe",i["geo"],CLEAN_UV,"BOOLEAN",True)
    ri,ro,previous=repeat_geo(g,"Check each 2D corner attribute",g.output(length,"Length"),initial)
    item=g.node("Actual UV name","GeometryNodeListGetItem",socket_type="STRING",structure_type="SINGLE")
    g.wire(item,List=g.output(names,"Names"),Index=g.output(ri,"Iteration"))
    attr=g.node("Current named UV coordinates","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR")
    g.wire(attr,Name=g.output(item,"Value"))
    uv=g.output(attr,"Attribute")
    idx=g.output(g.node("Actual corner or point index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Actual corner location","GeometryNodeInputPosition"),"Position")
    def offset(key,delta):
        n=g.node(key,"GeometryNodeOffsetCornerInFace")
        g.wire(n,Corner_Index=idx,Offset=delta)
        return g.output(n,"Corner Index")
    a,b=offset("Previous face corner",-1),offset("Next face corner",1)
    pa=cleanup_at(g,"Previous corner position","CORNER","FLOAT_VECTOR",pos,a)
    pb=cleanup_at(g,"Next corner position","CORNER","FLOAT_VECTOR",pos,b)
    line=g.vector_math("Face boundary span","SUBTRACT",pb,pa)
    den=vdot(g,"Squared span",line,line)
    t=g.math("Fraction along face boundary","DIVIDE",vdot(g,"Projection numerator",g.vector_math("Relative corner","SUBTRACT",pos,pa),line),den)
    ua=cleanup_at(g,"Previous corner UV","CORNER","FLOAT_VECTOR",uv,a)
    ub=cleanup_at(g,"Next corner UV","CORNER","FLOAT_VECTOR",uv,b)
    pred=g.vector_math("Interpolated UV","ADD",ua,vscale(g,"UV delta fraction",g.vector_math("UV delta","SUBTRACT",ub,ua),t))
    ok=and_all(g,"Corner UV is linear",g.output(attr,"Exists"),
        g.compare("Nonzero geometry span","GREATER_THAN",den,EPS_MERGE**2),
        g.compare("UV deviation","LESS_EQUAL",cleanup_distance(g,"UV residual",uv,pred),EPS_MERGE))
    c0,c1,ct=cleanup_corner_context(g,"Point incident",idx)
    check0=cleanup_at(g,"First corner UV safe","CORNER","BOOLEAN",ok,c0)
    check1=cleanup_at(g,"Second corner UV safe","CORNER","BOOLEAN",ok,c1)
    second=g.switch("Only one or two incident corners","BOOLEAN",g.compare("Two corners","EQUAL",ct,2,"INT"),True,check1)
    safe=and_all(g,"All checked corner layers",read_point(g,"Earlier UV safe",CLEAN_UV,"BOOLEAN"),check0,second)
    mark=g.node("Store UV validity only on topology candidates","GeometryNodeStoreNamedAttribute",domain="POINT",data_type="BOOLEAN")
    g.wire(mark,Geometry=previous,Name=CLEAN_UV,Selection=read_point(g,"Localized UV candidate mask",CLEAN_CANDIDATE,"BOOLEAN"),Value=safe)
    marked=g.output(mark)
    g.wire(ro,Geometry=marked)
    g.put(g.ins(o,"mesh"),g.output(ro))
    return g


def build_cleanup_one(bpy,uv_check):
    """Exactly one isolated degree-two vertex collapse with directed IDs.
    Native connected merge averages CORNER/POINT data; prepare an exact
    surviving point/corner correspondence then Transfer Attributes from the
    unchanged pre-collapse mesh. The native transfer expects a LIST of names;
    exclude the empty list to restore all transferable named attributes.
    """
    g,i,o=stage(bpy,"D08 D10 Dissolve one internal point",
        (("geo","Before collapse","GEO"),("normal","Cut plane normal","VECTOR")),
        (("mesh","Complete cleaned mesh","GEO"),("more","One point safely removed","BOOL")))
    src=i["geo"]
    idx=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Current point position","GeometryNodeInputPosition"),"Position")
    vn=g.node("Vertex topology","GeometryNodeInputMeshVertexNeighbors")
    fc=g.output(vn,"Face Count")
    vc=g.output(vn,"Vertex Count")
    ev=g.node("Actual edge endpoints","GeometryNodeInputMeshEdgeVertices")
    en=g.node("Edge incident faces","GeometryNodeInputMeshEdgeNeighbors")
    def neighbour(k):
        e=g.node(f"Incident edge {k}","GeometryNodeEdgesOfVertex")
        g.wire(e,Vertex_Index=idx,Sort_Index=k,Weights=idx)
        eid=g.output(e,"Edge Index")
        a=cleanup_at(g,f"Edge {k} first point","EDGE","INT",g.output(ev,"Vertex Index 1"),eid)
        b=cleanup_at(g,f"Edge {k} second point","EDGE","INT",g.output(ev,"Vertex Index 2"),eid)
        other=g.switch(f"Edge {k} other endpoint","INT",g.compare(f"Edge {k} first is current","EQUAL",a,idx,"INT"),a,b)
        p=cleanup_at(g,f"Neighbour {k} position","POINT","FLOAT_VECTOR",pos,other)
        count=cleanup_at(g,f"Edge {k} face count","EDGE","INT",g.output(en,"Face Count"),eid)
        # Do not alter authored/seam/sharp boundaries, including a cut boundary
        # whose transferred edge flags are ambiguous.
        seam=cleanup_at(g,f"Edge {k} seam","EDGE","BOOLEAN",read_point(g,f"Read seam {k}","uv_seam","BOOLEAN"),eid)
        sharp=cleanup_at(g,f"Edge {k} sharp","EDGE","BOOLEAN",read_point(g,f"Read sharp {k}","sharp_edge","BOOLEAN"),eid)
        clean=and_all(g,f"Edge {k} safe",g.compare(f"Edge {k} equal incidence","EQUAL",count,fc,"INT"),
            g.boolean(f"Edge {k} not seam","NOT",seam),g.boolean(f"Edge {k} not sharp","NOT",sharp))
        return other,p,clean
    ai,a,ok0=neighbour(0);bi,b,ok1=neighbour(1)
    line=g.vector_math("Neighbour span","SUBTRACT",b,a)
    rel=g.vector_math("Candidate from first endpoint","SUBTRACT",pos,a)
    den=vdot(g,"Squared neighbour span",line,line)
    t=g.math("Fraction between neighbours","DIVIDE",vdot(g,"Projection numerator",rel,line),den)
    projected=g.vector_math("Point on neighbour segment","ADD",a,vscale(g,"Neighbour span fraction",line,t))
    da=cleanup_distance(g,"Distance to first neighbour",pos,a)
    db=cleanup_distance(g,"Distance to second neighbour",pos,b)
    same_planes=[g.compare(f"Neighbour {k} on same cut plane","LESS_EQUAL",g.math(f"Plane absolute {k}","ABSOLUTE",
        vdot(g,f"Plane offset {k}",g.vector_math(f"Relative neighbour {k}","SUBTRACT",p,pos),i["normal"])),EPS_MERGE) for k,p in enumerate((a,b))]
    c0,c1,ct=cleanup_corner_context(g,"Candidate",idx)
    fo=g.node("Face of each corner","GeometryNodeFaceOfCorner")
    g.wire(fo,Corner_Index=idx)
    face=g.output(fo,"Face Index")
    fn=g.node("Incident face size","GeometryNodeInputMeshFaceNeighbors")
    planar=g.node("Incident face planar","GeometryNodeInputMeshFaceIsPlanar")
    g.wire(planar,Threshold=EPS_MERGE)
    def face_ok(k,c):
        f=cleanup_at(g,f"Incident face {k} ID","CORNER","INT",face,c)
        count=cleanup_at(g,f"Incident face {k} size","FACE","INT",g.output(fn,"Vertex Count"),f)
        planar_ok=cleanup_at(g,f"Incident face {k} planar","FACE","BOOLEAN",g.output(planar,"Planar"),f)
        return and_all(g,f"Face {k} survives valid dissolve",g.compare(f"Face {k} at least four corners","GREATER_EQUAL",count,4,"INT"),planar_ok)
    faces=and_all(g,"All touching faces are suitable",face_ok(0,c0),
        g.switch("Second face if present","BOOLEAN",g.compare("Two incident corners","EQUAL",ct,2,"INT"),True,face_ok(1,c1)))
    eligible=and_all(g,"Only certified redundant cut points",
        g.compare("Generated same-cut class","EQUAL",read_point(g,"Stored origin class",CLEAN_CLASS,"INT"),2,"INT"),
        cleanup_cut_candidate(g,"Dissolve current topology",read_point(g,"Actual candidate cut birth",CLEAN_BIRTH,"INT")),
        g.compare("Exactly two incident edges","EQUAL",vc,2,"INT"),
        g.compare("At least one face","GREATER_EQUAL",fc,1,"INT"),g.compare("At most two faces","LESS_EQUAL",fc,2,"INT"),
        g.compare("No ambiguous face incidence","EQUAL",ct,fc,"INT"),ok0,ok1,faces,
        g.compare("Defined span","GREATER_THAN",den,EPS_MERGE**2),
        g.compare("Strictly inside span lower","GREATER_THAN",t,0.),g.compare("Strictly inside span upper","LESS_THAN",t,1.),
        g.compare("Not too close to endpoint A","GREATER_THAN",da,2*EPS_MERGE),
        g.compare("Not too close to endpoint B","GREATER_THAN",db,2*EPS_MERGE),
        g.compare("Collinear within existing tolerance","LESS_EQUAL",cleanup_distance(g,"Line residual",pos,projected),EPS_MERGE),
        *same_planes)
    # Skip UV evaluation on geometry without any topological candidates.
    possible=g.compare("Any topological candidate","GREATER_THAN",point_stat(g,"Candidate count",src,eligible,output="Sum"),0.)
    marked=store_point(g,"Capture topology candidate selection",src,CLEAN_CANDIDATE,"BOOLEAN",eligible)
    uv_checked=g.call("Check dynamic UV layers",uv_check,geo=marked)["mesh"]
    checked=g.switch("Skip UV checks without any candidates","GEOMETRY",possible,src,uv_checked)
    uv_safe=and_all(g,"UV and topology eligible",read_point(g,"Captured candidate selection",CLEAN_CANDIDATE,"BOOLEAN"),read_point(g,"Read UV safe",CLEAN_UV,"BOOLEAN"))
    have=g.switch("No safe candidate if no topology candidate","BOOLEAN",possible,False,g.compare("Any safe candidate","GREATER_THAN",point_stat(g,"Safe candidate count",checked,uv_safe,output="Sum"),0.))
    size=g.node("Before counts","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    bounded=g.compare("Index fits precise statistic","LESS_EQUAL",g.output(size,"Point Count"),16777216,"INT")
    selected=and_all(g,"Ready to dissolve",possible,have,bounded)
    winner=point_stat(g,"Lowest eligible point index",checked,idx,uv_safe,"Min")
    is_candidate=g.compare("Only this redundant point","EQUAL",idx,winner,"INT")
    # Collapse onto deterministic lower-index neighbour. Exactly two selected
    # points, connected merge, no global weld, no coordinate drift.
    dest_field=g.switch("Deterministic endpoint","INT",g.compare("Lower index first","LESS_THAN",ai,bi,"INT"),bi,ai)
    dest=sample_point(g,"Read chosen endpoint",src,dest_field,winner,"INT")
    dest_pos=sample_point(g,"Exact surviving position",src,pos,dest,"FLOAT_VECTOR")
    is_dest=g.compare("Only chosen neighbour","EQUAL",idx,dest,"INT")
    geo=cleanup_store(g,"Map surviving point indices",src,"POINT","INT",COLLAPSE_IDS["POINT"],g.switch("Candidate inherits destination ID","INT",is_candidate,idx,dest))
    # For every removed point corner, use the adjacent surviving corner in that
    # SAME polygon. Setting both IDs equal prevents merge's ID averaging.
    v=g.node("Vertex of current corner","GeometryNodeVertexOfCorner")
    g.wire(v,Corner_Index=idx)
    cv=g.output(v,"Vertex Index")
    def corner_offset(key,delta):
        q=g.node(key,"GeometryNodeOffsetCornerInFace");g.wire(q,Corner_Index=idx,Offset=delta)
        return g.output(q,"Corner Index")
    prev=corner_offset("Corner before candidate",-1);nxt=corner_offset("Corner after candidate",1)
    prev_v=cleanup_at(g,"Previous corner vertex","CORNER","INT",cv,prev)
    corner_dest=g.switch("Choose neighbour corner on same face","INT",g.compare("Destination is previous corner","EQUAL",prev_v,dest,"INT"),nxt,prev)
    corner_id=g.switch("Map removed corners to surviving corner","INT",g.compare("Corner belongs to candidate","EQUAL",cv,winner,"INT"),idx,corner_dest)
    geo=cleanup_store(g,"Map surviving corner indices",geo,"CORNER","INT",COLLAPSE_IDS["CORNER"],corner_id)
    geo=cleanup_store(g,"Map surviving edges",geo,"EDGE","INT",COLLAPSE_IDS["EDGE"],idx)
    geo=cleanup_store(g,"Map surviving faces",geo,"FACE","INT",COLLAPSE_IDS["FACE"],idx)
    move=g.node("Move only redundant point to exact neighbour","GeometryNodeSetPosition")
    g.wire(move,Geometry=geo,Selection=is_candidate,Position=dest_pos)
    merge=g.node("Connected directed collapse","GeometryNodeMergeByDistance")
    set_menu(merge,"Mode","CONNECTED","Connected")
    g.wire(merge,Geometry=g.output(move),Distance=EPS_MERGE,Selection=g.boolean("Exactly two endpoints selected","OR",is_candidate,is_dest))
    merged=g.output(merge)
    ids={d:read_point(g,"Read collapse "+d,COLLAPSE_IDS[d],"INT") for d in COLLAPSE_IDS}
    out_size=g.node("After counts","GeometryNodeAttributeDomainSize",component="MESH");g.wire(out_size,Geometry=merged)
    counts=and_all(g,"Exactly one redundant point and edge gone; faces intact",
        g.compare("Point reduction one","EQUAL",g.output(out_size,"Point Count"),g.math("Expected point count","SUBTRACT",g.output(size,"Point Count"),1.)),
        g.compare("Edge reduction one","EQUAL",g.output(out_size,"Edge Count"),g.math("Expected edge count","SUBTRACT",g.output(size,"Edge Count"),1.)),
        g.compare("Face count unchanged","EQUAL",g.output(out_size,"Face Count"),g.output(size,"Face Count"),"INT"))
    # Exact correspondence certificate at every retained point and corner.
    expected=cleanup_sample(g,"Expected surviving position",src,"POINT","FLOAT_VECTOR",pos,ids["POINT"])
    coords=g.compare("Every remaining point at original pre-collapse position","LESS_EQUAL",
        point_stat(g,"Largest surviving coordinate error",merged,cleanup_distance(g,"Actual retained coordinate error",pos,expected)),EPS_MERGE)
    old_cv=cleanup_sample(g,"Source corner vertex identity",src,"CORNER","INT",cv,ids["CORNER"])
    actual_cv=cleanup_at(g,"Current corner point identity","POINT","INT",ids["POINT"],cv)
    old_f=cleanup_sample(g,"Source corner face identity",src,"CORNER","INT",face,ids["CORNER"])
    actual_f=cleanup_at(g,"Current corner face identity","FACE","INT",ids["FACE"],face)
    corner_ok=and_all(g,"Corner maps to exact same surviving point and polygon",g.compare("Corner point matches","EQUAL",old_cv,actual_cv,"INT"),
        g.compare("Corner face matches","EQUAL",old_f,actual_f,"INT"))
    bad=g.node("Check every retained corner mapping","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="CORNER")
    g.wire(bad,Geometry=merged,Attribute=g.switch("Bad correspondence","FLOAT",corner_ok,1.,0.))
    correspondence=g.compare("No ambiguous corners","EQUAL",g.output(bad,"Max"),0.)
    # Every surviving edge must represent the same original edge, with only
    # the one removed endpoint substituted by its certified neighbour.
    def edge_endpoint(k):
        field=g.output(ev,"Vertex Index "+str(k))
        old=cleanup_sample(g,"Original edge endpoint "+str(k),src,"EDGE","INT",field,ids["EDGE"])
        old=g.switch("Substitute removed endpoint "+str(k),"INT",
            g.compare("Edge endpoint was candidate "+str(k),"EQUAL",old,winner,"INT"),old,dest)
        actual=cleanup_at(g,"Actual retained endpoint "+str(k),"POINT","INT",ids["POINT"],field)
        return old,actual
    old_a,real_a=edge_endpoint(1);old_b,real_b=edge_endpoint(2)
    edge_direct=and_all(g,"Directed edge correspondence",g.compare("Edge first endpoint","EQUAL",old_a,real_a,"INT"),g.compare("Edge second endpoint","EQUAL",old_b,real_b,"INT"))
    edge_reverse=and_all(g,"Reversed edge correspondence",g.compare("Edge reversed first endpoint","EQUAL",old_a,real_b,"INT"),g.compare("Edge reversed second endpoint","EQUAL",old_b,real_a,"INT"))
    edge_ok=g.boolean("Actual edge maps to known source edge","OR",edge_direct,edge_reverse)
    es=g.node("Check all surviving edge correspondence","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="EDGE")
    g.wire(es,Geometry=merged,Attribute=g.switch("Bad edge correspondence","FLOAT",edge_ok,1.,0.))
    edges_ok=g.compare("No ambiguous surviving edge IDs","EQUAL",g.output(es,"Max"),0.)
    transfer=g.node("Restore all named attributes by directed IDs","GeometryNodeTransferAttributes")
    g.wire(transfer,Target=merged,Source=src,Exclude_Names=True,
        Target_Point_ID=ids["POINT"],Source_Point_ID=idx,
        Target_Edge_ID=ids["EDGE"],Source_Edge_ID=idx,
        Target_Face_ID=ids["FACE"],Source_Face_ID=idx,
        Target_Corner_ID=ids["CORNER"],Source_Corner_ID=idx)
    # Empty name-list + Exclude = copy all. Verified on native 5.3.0:
    # surviving POINT and CORNER values (including all UV maps) are restored,
    # not averaged by Connected Merge. Preserve all original positions.
    clean=g.node("Remove transient collapse IDs","GeometryNodeRemoveAttribute")
    set_menu(clean,"Pattern Mode","WILDCARD","Wildcard")
    g.wire(clean,Geometry=g.output(transfer,"Target"),Name="Z_Bend_Collapse*")
    success=g.switch("Evaluate collapse certificate only when selected","BOOLEAN",selected,False,and_all(g,"Verified single point dissolution",counts,coords,correspondence,edges_ok))
    g.put(g.ins(o,"mesh"),g.switch("Reject unsafe collapse without affecting mesh","GEOMETRY",success,src,g.output(clean)))
    g.put(g.ins(o,"more"),success)
    return g


def build_cleanup_slice_vertices(bpy,one, *, planar=False, transit=False):
    fields=(("geo","After last cut","GEO"),("reference","Immutable stage input","GEO"))
    fields+=((("p","Plane origin","VECTOR"),("n","Plane normal","VECTOR")) if planar else (("plan","Original cut plan","GEO"),))
    if transit:fields+=(("station","Actual cut","FLOAT"),*PLANE_INPUTS)
    g,i,o=stage(bpy,"D10 Cleanup support vertices" if planar else "D08 Cleanup slice vertices",fields,(("mesh","Cleaned cuts","GEO"),))
    pos=g.output(g.node("Classify final station position","GeometryNodeInputPosition"),"Position")
    if planar:
        signed=vdot(g,"Actual support cut signed distance",g.vector_math("Relative to support plane","SUBTRACT",pos,i["p"]),i["n"])
        normal=i["n"]
    elif transit:
        x,y,_=g.xyz("Working point",pos)
        signed=g.math("Actual cut distance","SUBTRACT",x,plane_x(g,"Current",i["station"],y,i))
        unit=g.node("Normalize plane normal","ShaderNodeVectorMath",operation="NORMALIZE")
        g.put(unit.inputs[0],g.combine("Plane normal",1.,g.math("Negative slope","MULTIPLY",i["tilt"],-1.)))
        normal=g.output(unit,"Vector")
    else:
        x=g.xyz("Working X",pos)[0]
        near=g.node("Closest actual plan station","GeometryNodeSampleNearest",domain="POINT")
        g.wire(near,Geometry=i["plan"],Sample_Position=g.combine("Source X query",x,0.,0.))
        p=sample_point(g,"Actual nearest plan position",i["plan"],pos,g.output(near,"Index"),"FLOAT_VECTOR")
        signed=g.math("Actual source plane distance","SUBTRACT",x,g.xyz("Nearest plan X",p)[0])
        normal=(1.,0.,0.)
    on=g.compare("On actual station plane","LESS_EQUAL",g.math("Absolute signed distance","ABSOLUTE",signed),EPS_MERGE)
    if not planar:
        stamp=read_point(g,"Recorded actual birth station",SLICE_BIRTH_X,"FLOAT")
        on=and_all(g,"Actual and stamped planes agree",on,
            g.compare("Birth station residual","LESS_EQUAL",g.math("Absolute birth residual","ABSOLUTE",
                g.math("X minus birth station","SUBTRACT",i["station"] if transit else x,stamp)),EPS_MERGE))
    marked=cleanup_classify(g,i["geo"],i["reference"],SUPPORT_BIRTH if planar else SLICE_BIRTH,on)
    potential=g.compare("Only proven new interior points","EQUAL",read_point(g,"Read origin class",CLEAN_CLASS,"INT"),2,"INT")
    cnt=point_stat(g,"Bound iterations by all potential new interior points",marked,potential,output="Sum")
    ri,ro,previous=repeat_geo(g,"Dissolve certified subset of new points",cnt,marked)
    ro.repeat_items.new("BOOLEAN","Continue")
    g.wire(ri,Continue=True)
    step=g.call("One safe point at a time",one,geo=previous,normal=normal)
    nxt=g.switch("Skip steps after no safe collapse","GEOMETRY",g.output(ri,"Continue"),previous,step["mesh"])
    g.wire(ro,Geometry=nxt,Continue=g.switch("Do not check a stopped collapse repeat","BOOLEAN",g.output(ri,"Continue"),False,step["more"]))
    g.put(g.ins(o,"mesh"),g.output(ro))
    return g


def build_cut_boundary_agreement(bpy):
    """Compare the actual new boundary edge sets of the unwelded halves.
    A unit match needs both segment endpoints, not just point proximity.
    Ignore pre-existing edges lying on the cut plane (not cut-born).
    """
    g,i,o=stage(bpy,"D08 Current cut boundary agreement",
        (("left","Negative half","GEO"),("right","Positive half","GEO"),("step","Actual cut ID","INT")),
        (("agree","Both new boundary edge sets coincide","BOOL"),))
    born=read_point(g,"Read new edge ID",EDGE_BIRTH,"INT")
    current=g.compare("Only current cut edges","EQUAL",born,i["step"],"INT")
    e=g.node("Boundary face incidence","GeometryNodeInputMeshEdgeNeighbors")
    boundary=and_all(g,"Only newly formed open cut edges",current,g.compare("One face at seam","EQUAL",g.output(e,"Face Count"),1,"INT"))
    def subset(key,geo):
        n=g.node(key+" actual cut edges","GeometryNodeSeparateGeometry",domain="EDGE")
        g.wire(n,Geometry=geo,Selection=boundary)
        out=g.output(n,"Selection")
        sz=g.node(key+" seam size","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(sz,Geometry=out)
        return out,g.output(sz,"Edge Count")
    left,lc=subset("Negative",i["left"]);right,rc=subset("Positive",i["right"])
    ev=g.node("Actual seam edge endpoints","GeometryNodeInputMeshEdgeVertices")
    a,b=g.output(ev,"Position 1"),g.output(ev,"Position 2")
    mid=vscale(g,"Current seam midpoint",g.vector_math("Sum seam endpoints","ADD",a,b),.5)
    def matches(key,src,dst):
        n=g.node(key+" corresponding edge","GeometryNodeSampleNearest",domain="EDGE")
        g.wire(n,Geometry=dst,Sample_Position=mid)
        k=g.output(n,"Index")
        p=cleanup_sample(g,key+" corresponding endpoint A",dst,"EDGE","FLOAT_VECTOR",a,k)
        q=cleanup_sample(g,key+" corresponding endpoint B",dst,"EDGE","FLOAT_VECTOR",b,k)
        def close(name,x,y):
            return g.compare(key+name,"LESS_EQUAL",cleanup_distance(g,key+name+" distance",x,y),EPS_MERGE)
        okay=g.boolean(key+" both endpoints coincide","OR",
            and_all(g,key+" direct correspondence",close(" A to A",a,p),close(" B to B",b,q)),
            and_all(g,key+" reversed correspondence",close(" A to B",a,q),close(" B to A",b,p)))
        stat=g.node(key+" seam mismatch","GeometryNodeAttributeStatistic",domain="EDGE",data_type="FLOAT")
        g.wire(stat,Geometry=src,Attribute=g.switch(key+" mismatch indicator","FLOAT",okay,1.,0.))
        return g.compare(key+" all edges match","EQUAL",g.output(stat,"Max"),0.)
    equal=g.compare("Same number of new boundary edges","EQUAL",lc,rc,"INT")
    good=g.switch("Only compare equally segmented seams","BOOLEAN",equal,False,g.switch("Empty seam matches without spatial search","BOOLEAN",g.compare("No fresh boundary edges","EQUAL",lc,0,"INT"),and_all(g,"Unwelded seam agreement",matches("Left to right",left,right),matches("Right to left",right,left)),True))
    g.put(g.ins(o,"agree"),good)
    return g


def build_peel_pair(bpy,cleanup,agreement, *, runtime=False):
    """The current Boolean's two unwelded parts are cleaned independently.
    Commit both only when the resulting new boundary edges agree exactly.
    Reject unsafe cleanup (not an alternate slicing solver). If even the
    unmodified pair is incompatible, report an invalid cut, not a hole.
    """
    g,i,o=stage(bpy,"D08 Clean and certify both halves",
        (("geo","Unwelded marked cut pair","GEO"),("reference","Before this cut","GEO"),("plan","Full immutable plan","GEO"),
         ("x","Current station","FLOAT"),("step","Actual cut ID","INT"),*PLANE_INPUTS),
        (("left","Finalized clean negative half","GEO"),("right","Clean remaining positive half","GEO"),
         ("valid","Compatible new boundary","BOOL"),("removed","Removed point copies","INT")))
    pos=g.output(g.node("Actual output position","GeometryNodeInputPosition"),"Position")
    px,py,_=g.xyz("Working X",pos)
    px=g.math("Signed side","SUBTRACT",px,plane_x(g,"Partition",i["x"],py,i))
    fi=g.output(g.node("Actual output face index","GeometryNodeInputIndex"),"Index")
    c=g.node("Rightmost face corner","GeometryNodeCornersOfFace")
    g.wire(c,Face_Index=fi,Weights=g.math("Descending X","MULTIPLY",px,-1.),Sort_Index=0)
    maxx=cleanup_at(g,"Actual rightmost X","CORNER","FLOAT",px,g.output(c,"Corner Index"))
    choose=g.compare("Faces on positive side","GREATER_THAN",maxx,EPS_MERGE)
    split=g.node("Partition actual unwelded faces by side","GeometryNodeSeparateGeometry",domain="FACE")
    g.wire(split,Geometry=i["geo"],Selection=choose)
    raw_r=g.output(split,"Selection");raw_l=g.output(split,"Inverted")
    birth=read_point(g,"Current step point provenance",SLICE_BIRTH,"INT")
    current=g.compare("New point of current cut","EQUAL",birth,i["step"],"INT")
    unknown=g.compare("Unproven point birth","LESS_THAN",birth,0,"INT")
    candidate=cleanup_cut_candidate(g,"Quick current cut decision",birth)
    needs_proof=g.boolean("Candidate or unknown birth needs full cleanup","OR",candidate,unknown)
    selected=g.boolean("Only current points or unknown birth","OR",current,unknown)
    def maybe_clean(key,raw):
        # A positive current ID is assigned only to a point with no previous
        # coordinate witness. Earlier points were protected by reference.
        # For an unknown birth do not assume a diagnostic class; run the
        # exact pre.5 classifier. Otherwise no same-cut degree-two point
        # implies every current point is class 1, previous points class 0.
        have=g.compare(key+" any possible cut point or unknown ID","GREATER_THAN",point_stat(g,key+" cheap candidate count",raw,needs_proof,selection=selected,output="Sum"),0.)
        # These two debug records are not inputs to any later cut decision.
        # The full classifier always rewrites them from actual SLICE_BIRTH.
        # Isolated diagnostic stages keep their original complete reporting.
        no_candidates=raw
        if not (runtime and OPT21_RUNTIME_CLASS):
            no_candidates=store_point(g,key+" mark known noncandidate or previous point",raw,CLEAN_CLASS,"INT",g.switch(key+" known current noncandidate","INT",current,0,1))
            no_candidates=store_point(g,key+" retain actual birth for diagnostics",no_candidates,CLEAN_BIRTH,"INT",birth)
        extra=dict(station=i["x"],tilt=i["tilt"],axis_y=i["axis_y"]) if "tilt" in cleanup.io else {}
        full=g.call(key+" full pre.5 procedure only when needed",cleanup,geo=raw,reference=i["reference"],plan=i["plan"],**extra)["mesh"]
        return g.switch(key+" skip certification on no possible point","GEOMETRY",have,no_candidates,full)
    clean_l=maybe_clean("Negative half",raw_l)
    clean_r=maybe_clean("Positive half",raw_r)
    clean_ok=g.call("Agree on cleaned seam",agreement,left=clean_l,right=clean_r,step=i["step"])["agree"]
    raw_ok=g.call("Validate untouched seam when cleanup is not accepted",agreement,left=raw_l,right=raw_r,step=i["step"])["agree"]
    out_l=g.switch("Accept negative cleanup only jointly","GEOMETRY",clean_ok,raw_l,clean_l)
    out_r=g.switch("Accept positive cleanup only jointly","GEOMETRY",clean_ok,raw_r,clean_r)
    g.put(g.ins(o,"left"),out_l);g.put(g.ins(o,"right"),out_r)
    g.put(g.ins(o,"valid"),g.switch("Only a compatible seam may continue","BOOLEAN",clean_ok,raw_ok,True))
    def count(key,mesh):
        n=g.node(key,"GeometryNodeAttributeDomainSize",component="MESH");g.wire(n,Geometry=mesh)
        return g.output(n,"Point Count")
    removed=g.math("Number of point copies removed","SUBTRACT",
        g.math("Raw both half point count","ADD",count("Raw left count",raw_l),count("Raw right count",raw_r)),
        g.math("Clean both half point count","ADD",count("Clean left count",out_l),count("Clean right count",out_r)))
    g.put(g.ins(o,"removed"),removed)
    return g


def build_repeat_choice(bpy,legacy,peel):
    """Explicit switch, not an automatic failure fallback. OFF is pre.4."""
    g,i,o=stage(bpy,"D08 Local peel or pre.4 comparison",
        (("geo","Original island","GEO"),("plan","Validated ordered cut plan","GEO"),
         ("plan_valid","Cut plan valid","BOOL"),("collect","Collect actual cutters","BOOL"),("cleanup","Cleanup Cut Vertices","BOOL"),
         *((( "table","Transit controls","GEO"),) if "table" in legacy.io else ())),
        (("cut","Sliced island","GEO"),("valid","All partition checks pass","BOOL"),("cutters","Applied X cutters","GEO")))
    args={k:i[k] for k in ("geo","plan","plan_valid","collect")}
    if "table" in i:args["table"]=i["table"]
    old=g.call("OFF pre.4 center-out repeat",legacy,**args)
    new=g.call("ON ascending local peel",peel,cleanup=True,**args)
    for key,kind in (("cut","GEOMETRY"),("valid","BOOLEAN"),("cutters","GEOMETRY")):
        g.put(g.ins(o,key),g.switch("Explicit selected slicing path "+key,kind,i["cleanup"],old[key],new[key]))
    return g


def build_axis_repeat(bpy,cut, *, guard=False, birth=None, cleanup=None, pair=None, transit=None):
    """D08 candidate: one original island, validated ordered X cut-plan mesh.
    Plan point X is the cut coordinate; no independent cuts or sorting here.
    X production repeats use previous cleaned, projected but unwelded partitions;
    ordinary diagnostic variants retain the original immediate-weld schedule.
    Upstream D07 and per-island isolation are still required.
    Raw diagnostic mode preserves historical failing geometry for evidence.
    The guarded candidate carries sticky validity and never emits a partial
    selected result when a necessary native partition check fails.
    """
    experimental=birth is not None and cleanup is not None
    peeling=pair is not None
    if peeling and (not experimental or "defer_weld" not in cut.io):raise ValueError("Peel requires guarded X cut and provenance")
    fields=(("geo","Original island","GEO"),("plan","Validated ordered cut plan","GEO"),
         ("plan_valid","Cut plan valid","BOOL"),("collect","Collect actual cutters","BOOL"))
    if transit:fields+=(("table","Transit controls","GEO"),)
    if experimental:fields+=(("cleanup","Cleanup Cut Vertices","BOOL"),)
    g,i,o=stage(bpy,("D08 Local ascending peel" if peeling else "D08 Single Island X Repeat")+(" guarded" if guard else ""),fields,
        (("cut","Sliced island","GEO"),("valid","All partition checks pass","BOOL"),("cutters","Applied X cutters","GEO")))
    size=g.node("Count cut plan points","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=i["plan"])
    count=g.switch("Do not iterate invalid plan","INT",i["plan_valid"],0,g.output(size,"Point Count"))
    initial=i["geo"]
    if experimental:
        marked=store_point(g,"Mark all user source points before any Boolean",initial,SLICE_BIRTH,"INT",0)
        marked=store_point(g,"Initial non-cut source station",marked,SLICE_BIRTH_X,"FLOAT",0.)
        marked=cleanup_store(g,"Mark all input edges as pre-cut",marked,"EDGE","INT",EDGE_BIRTH,0)
        initial=g.switch("Only mark cut provenance when cleanup is enabled","GEOMETRY",i["cleanup"],initial,marked)
    ri,ro,previous=repeat_geo(g,"Apply each cut in order",count,initial)
    ro.repeat_items.new("BOOLEAN","AllCutsValid")
    ro.repeat_items.new("GEOMETRY","Cutters")
    if peeling:
        ro.repeat_items.new("GEOMETRY","Completed")
    g.wire(ri,AllCutsValid=i["plan_valid"])
    pos=g.output(g.node("Cut plan position","GeometryNodeInputPosition"),"Position")
    # Traverse the immutable plan center-out. No cut coordinates change.
    # For N=odd: mid, mid-1, mid+1, ...; for N=even: upper mid, lower mid,
    # next right, next left, ... . Every original index is read exactly once.
    it=g.output(ri,"Iteration")
    batch_x="defer_weld" in cut.io
    index=it
    if batch_x and not peeling:
        half=g.math("Center index","FLOOR",g.math("Half plan","MULTIPLY",count,.5))
        radius=g.math("Radius around center","CEIL",g.math("Iteration half","MULTIPLY",it,.5))
        even=g.compare("Even steps","EQUAL",g.math("Index parity","MODULO",it,2.),0.)
        side=g.switch("Side of center","FLOAT",even,-1.,1.)
        index=g.math("Center-out station","ADD",half,g.math("Signed index offset","MULTIPLY",radius,side))
    station=sample_point(g,"Read immutable cut plan point",i["plan"],pos,index,"FLOAT_VECTOR")
    x,_,_=g.xyz("Current cut X",station)
    options={}
    if batch_x:
        b=g.node("Immutable original island envelope","GeometryNodeBoundBox")
        g.wire(b,Geometry=i["geo"])
        options=dict(defer_weld=True,bound_min=g.output(b,"Min"),bound_max=g.output(b,"Max"))
    plane={}
    if transit:
        row=g.call("Source cut from nominal row",transit,table=i["table"],x=x,y=0.)
        x=row["source"]
        plane=dict(tilt=row["slope"],axis_y=row["depth"])
    result=g.call("Cut previous iteration mesh",cut,geo=previous,x=x,**plane,**options)
    valid=and_all(g,"Keep earlier failure sticky",g.output(ri,"AllCutsValid"),result["valid"])
    cut_mesh=result["cut"]
    if experimental:
        born=g.call("Record actual point and edge creation after this Boolean",birth,mesh=cut_mesh,prior=previous,
            step=g.math("One-based slice step","ADD",it,1.),station=x,**plane)["mesh_out"]
        cut_mesh=g.switch("Mark birth only with cleanup enabled","GEOMETRY",i["cleanup"],cut_mesh,born)
    if peeling:
        pair_result=g.call("Clean both halves of current cut only",pair,geo=cut_mesh,reference=previous,plan=i["plan"],x=x,
            step=g.math("Current actual cut ID","ADD",it,1.),**plane)
        valid=and_all(g,"Only compatible paired seams",valid,pair_result["valid"])
        instance=g.node("Store completed piece as a geometry instance","GeometryNodeGeometryToInstance")
        g.wire(instance,Geometry=pair_result["left"])
        completed=g.join("Accumulate only completed instance references",g.output(ri,"Completed"),g.output(instance,"Instances"))
        g.wire(ro,Completed=empty_when(g,"Discard completed pieces after failed cut",valid,completed))
        cut_mesh=pair_result["right"]
    next_geo=empty_when(g,"No geometry after partition failure",valid,cut_mesh) if guard else cut_mesh
    # Collect only on explicit request; do not join meshes for normal output.
    # Production X cutters are calculated from the immutable original island envelope.
    collect_cut=empty_when(g,"Collect cutter only in diagnostic mode",i["collect"],result["cutter"])
    cutters=g.join("Accumulate actual cut triangles",g.output(ri,"Cutters"),collect_cut)
    g.wire(ro,Geometry=next_geo,AllCutsValid=valid,Cutters=cutters)
    passed=g.output(ro,"AllCutsValid")
    out=g.output(ro,"Geometry")
    if peeling:
        out=g.join("Join finished pieces and final right part only once",g.output(ro,"Completed"),out)
        realize=g.node("Realize completed parts immediately before end weld","GeometryNodeRealizeInstances")
        g.wire(realize,Geometry=out)
        out=g.output(realize,"Geometry")
    if batch_x:
        # Only vertices on actual plan planes are eligible; no global mesh weld.
        # Work on this original island only, once after every Boolean operation.
        px,py,_=g.xyz("Final seam coordinate X",pos)
        if transit:
            px=g.call("Validate in ordered coordinates",transit,table=i["table"],x=px,y=py)["nominal"]
        def closest_station(key,x):
            nearest=g.node(key+" nearest station","GeometryNodeSampleNearest",domain="POINT")
            g.wire(nearest,Geometry=i["plan"],Sample_Position=g.combine(key+" axial coordinate",x,0.,0.))
            q=sample_point(g,key+" sample exact station",i["plan"],pos,g.output(nearest,"Index"),"FLOAT_VECTOR")
            return g.xyz(key+" station X",q)[0]
        near=closest_station("Weld",px)
        eligible=g.compare("Only vertices at actual plan planes","LESS_EQUAL",
            g.math("Nearest plan plane distance","ABSOLUTE",g.math("Signed distance to nearest plan plane","SUBTRACT",px,near)),EPS_MERGE)
        weld=g.node("One end weld per original island","GeometryNodeMergeByDistance")
        g.wire(weld,Geometry=out,Distance=EPS_MERGE,Selection=eligible)
        set_menu(weld,"Mode","ALL","All")
        post=strip_boolean_remnants(g,"After island end weld",g.output(weld))
        has_cuts=g.compare("Actual plan is nonempty","GREATER_THAN",count,0,"INT")
        if experimental and not peeling:
            cleaned=g.call("Selective dissolve after complete island weld",cleanup,
                geo=post,reference=i["geo"],plan=i["plan"])["mesh"]
            post=g.switch("Cleanup cuts when requested","GEOMETRY",i["cleanup"],post,cleaned)
        # Validate all cut planes on final topology. The closest station to
        # the midpoint of a face interval is inside the interval iff any
        # station is inside it (with symmetric EPS inset).
        fi=g.output(g.node("Actual final face index","GeometryNodeInputIndex"),"Index")
        def extreme(key,weight):
            corners=g.node(key+" corner","GeometryNodeCornersOfFace")
            g.wire(corners,Face_Index=fi,Weights=weight,Sort_Index=0)
            sample=g.node(key+" X","GeometryNodeFieldAtIndex",data_type="FLOAT",domain="CORNER")
            g.wire(sample,Index=g.output(corners,"Corner Index"),Value=px)
            return g.output(sample,"Value")
        low=extreme("Minimum face X",px)
        high=extreme("Maximum face X",g.math("Sort descending X","MULTIPLY",px,-1.))
        mid=g.math("Face interval center","ADD",low,g.math("Face interval half width","MULTIPLY",g.math("Face interval width","SUBTRACT",high,low),.5))
        station=closest_station("Validate final face",mid)
        cross=and_all(g,"Final face has points on both sides of a real cut",
            g.compare("Low corner outside plane tolerance","LESS_THAN",g.math("Low signed distance","SUBTRACT",low,station),-EPS_MERGE),
            g.compare("High corner outside plane tolerance","GREATER_THAN",g.math("High signed distance","SUBTRACT",high,station),EPS_MERGE))
        stats=g.node("Any face crosses final plan","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
        g.wire(stats,Geometry=post,Attribute=g.switch("Crossed final face indicator","FLOAT",cross,0.,1.))
        no_cross=g.compare("Final faces all partitioned","EQUAL",g.output(stats,"Max"),0.)
        end_size=g.node("Count final faces","GeometryNodeAttributeDomainSize",component="MESH")
        start_size=g.node("Count input island faces","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(end_size,Geometry=post);g.wire(start_size,Geometry=i["geo"])
        nonempty=g.boolean("Empty source or retained final faces","OR",
            g.compare("Input island already empty","EQUAL",g.output(start_size,"Face Count"),0,"INT"),
            g.compare("Output has final faces","GREATER_THAN",g.output(end_size,"Face Count"),0,"INT"))
        end_valid=and_all(g,"Island end-weld necessary postconditions",no_cross,nonempty)
        if peeling:
            born=g.compare("Only proved cut-born edges","GREATER_THAN",read_point(g,"Birth of final edge",EDGE_BIRTH,"INT"),0,"INT")
            neighbors=g.node("Final seam incident faces","GeometryNodeInputMeshEdgeNeighbors")
            open_edge=g.compare("Cut-born edge has fewer than two incident faces","LESS_THAN",g.output(neighbors,"Face Count"),2,"INT")
            seam_stat=g.node("Check all earlier seam welds","GeometryNodeAttributeStatistic",domain="EDGE",data_type="FLOAT")
            g.wire(seam_stat,Geometry=post,Selection=born,Attribute=g.switch("Open final seam indicator","FLOAT",open_edge,0.,1.))
            end_valid=and_all(g,"All final cut-born boundaries closed",end_valid,g.compare("No open generated seam edges","EQUAL",g.output(seam_stat,"Max"),0.))
        passed=and_all(g,"All cuts and final weld valid",passed,g.switch("No-cut plan needs no end validation","BOOLEAN",has_cuts,True,end_valid))
        out=g.switch("No cuts preserves authored island","GEOMETRY",has_cuts,i["geo"],post)
    g.put(g.ins(o,"cut"),empty_when(g,"Only valid guarded result" if guard else "Only valid raw plan",passed if guard else i["plan_valid"],out))
    g.put(g.ins(o,"valid"),passed)
    g.put(g.ins(o,"cutters"),empty_when(g,"Complete valid cut triangles only",passed,g.output(ro,"Cutters")))
    return g


# D09 uses reference distance S, not nearest spatial XY on a folded bend.
SECTION_P="Z_Bend_SectionP"
SECTION_M="Z_Bend_SectionM"
SECTION_T="Z_Bend_SectionT"


def build_section_table(bpy):
    """Scoped M03: ordered planar guide with two positive straight shoulders.
    Reject singular/undefined normals and unsupported full-round endpoints.
    No modification of the guide itself; the lookup table is flattened by S.
    """
    g,i,o=stage(bpy,"D09 Reference section table",
        (("guide","Final bent guide","GEO"),("guide_valid","Guide valid","BOOL"),("mode","Uniform weight (0=Offset, 1=Uniform)","FLOAT")),
        (("table","Sections by reference distance","GEO"),("valid","Section table valid","BOOL")))
    geo=i["guide"]
    size=g.node("Guide point count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=geo)
    count=g.output(size,"Point Count");last=g.math("Last station","SUBTRACT",count,1.)
    idx=g.output(g.node("Current ordered station","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Reference position","GeometryNodeInputPosition"),"Position")
    s=read_point(g,"Immutable reference distance",MAP_S,"FLOAT")
    tags=read_point(g,"Reference roles",GUIDE_TAG,"INT")
    def sample(key,field,j,kind="FLOAT_VECTOR"):
        return sample_point(g,key,geo,field,j,kind)
    prev=sample("Previous reference position",pos,g.math("Previous station","SUBTRACT",idx,1.))
    nxt=sample("Next reference position",pos,g.math("Next station","ADD",idx,1.))
    first=g.compare("At start","EQUAL",idx,0,"INT");end=g.compare("At end","EQUAL",idx,last,"INT")
    incoming=g.vector_math("Incoming edge","SUBTRACT",pos,prev)
    outgoing=g.vector_math("Outgoing edge","SUBTRACT",nxt,pos)
    def normalized(key,v):
        n=g.node(key,"ShaderNodeVectorMath",operation="NORMALIZE");g.put(n.inputs[0],v);return g.output(n,"Vector")
    def normal(key,v):
        x,y,_=g.xyz(key+" components",v)
        return g.combine(key,g.math(key+" -Y","MULTIPLY",y,-1.),x)
    before=normalized("Incoming unit tangent",g.switch("First incoming is outgoing","VECTOR",first,incoming,outgoing))
    after=normalized("Outgoing unit tangent",g.switch("Last outgoing is incoming","VECTOR",end,outgoing,incoming))
    n0=normal("Incoming left normal",before);n1=normal("Outgoing left normal",after)
    def miter(key,n0,n1):
        den=g.math(key+" denominator","ADD",1.,vdot(g,key+" normal dot",n0,n1))
        good=g.compare(key+" denominator positive","GREATER_THAN",den,0.)
        safe=g.switch(key+" safe denominator","FLOAT",good,1.,den)
        m=vscale(g,key+" compensated miter",g.vector_math(key+" normal sum","ADD",n0,n1),
            g.math(key+" reciprocal","DIVIDE",1.,safe))
        return m,good
    offset,offset_ok=miter("Local offset",n0,n1)
    p0=sample("Start position",pos,0);p1=sample("Second position",pos,1)
    pe=sample("End position",pos,last);pp=sample("Penultimate position",pos,g.math("Penultimate station","SUBTRACT",last,1.))
    t0=normalized("Start shoulder tangent",g.vector_math("Start shoulder edge","SUBTRACT",p1,p0))
    t1=normalized("End shoulder tangent",g.vector_math("End shoulder edge","SUBTRACT",pe,pp))
    sn=normal("Start shoulder normal",t0);en=normal("End shoulder normal",t1)
    uniform,uniform_ok=miter("Uniform bisector",sn,en)
    tag_a=tag_flag(g,"Bend start",tags,TAG_A);tag_b=tag_flag(g,"Bend end",tags,TAG_B)
    A=point_stat(g,"Bend start distance",geo,s,tag_a,"Max")
    B=point_stat(g,"Bend end distance",geo,s,tag_b,"Max")
    begin=sample("Start S",s,0,"FLOAT");finish=sample("End S",s,last,"FLOAT")
    inside=and_all(g,"Within closed bend",g.compare("At or past A","GREATER_EQUAL",s,A),
        g.compare("At or before B","LESS_EQUAL",s,B))
    # With one edge on each straight shoulder, interpolation between its two
    # endpoint sections is the exact affine normal-to-bisector transition.
    uf=g.switch("After bend normal","VECTOR",g.compare("Before A","LESS_THAN",s,A),en,sn)
    uf=g.switch("Uniform bend basis","VECTOR",inside,uf,uniform)
    # Retain the historical internal 0=Offset, 1=Uniform convention so
    # isolated endpoint fixtures can still supply 0 or 1. The public
    # percentage is converted once in ROOT; it has the opposite polarity.
    u=i["mode"]
    pure_offset=g.compare("Exact Offset endpoint","EQUAL",u,0.)
    pure_uniform=g.compare("Exact Uniform endpoint","EQUAL",u,1.)
    mixed=g.vector_math("Interpolated bend basis","ADD",offset,
        vscale(g,"Weighted uniform difference",g.vector_math("Uniform minus offset basis","SUBTRACT",uf,offset),u))
    # Exact endpoint selection avoids interpolation rounding or depending on
    # the unused basis, preserving the stable endpoint behavior.
    basis=g.switch("Exact Offset or intermediate basis","VECTOR",pure_offset,mixed,offset)
    basis=g.switch("Exact Uniform or remaining basis","VECTOR",pure_uniform,basis,uf)
    ns=sample("Next distance",s,g.math("Next distance index","ADD",idx,1.),"FLOAT")
    ds=g.math("Next distance gap","SUBTRACT",ns,s)
    bad_local=g.math("Invalid offset section as number","SUBTRACT",1.,offset_ok)
    # Ordinary scope excludes unresolved zero/full shoulders and reversals;
    # R42 additionally permits a fully straight two-endpoint wire.
    # No use of fictitious normal or substitute mode on a singular result.
    offset_valid=g.compare("All local offsets defined","EQUAL",point_stat(g,"Maximum invalid local basis",geo,bad_local),0.)
    mixed_ok=g.boolean("Both mixed bases defined","AND",offset_valid,uniform_ok)
    good_mode=g.switch("Exact Offset validity or mixed validity","BOOLEAN",pure_offset,mixed_ok,offset_valid)
    good_mode=g.switch("Exact Uniform validity or remaining validity","BOOLEAN",pure_uniform,good_mode,uniform_ok)
    finite=g.compare("Finite section magnitude","LESS_EQUAL",point_stat(g,"Maximum basis magnitude",geo,vlength(g,"Basis length",basis)),3.402823e38)
    two_point_straight=and_all(g,"Exact two-point fully straight result",
        g.compare("Two endpoints only","EQUAL",count,2,"INT"),g.compare("Shared A B","EQUAL",A,B),
        g.boolean("Shared at an endpoint","OR",g.compare("Shared at start","EQUAL",A,begin),g.compare("Shared at end","EQUAL",A,finish)))
    shoulders=and_all(g,"Ordinary two positive shoulders",g.compare("At least three stations","GREATER_EQUAL",count,3,"INT"),
        g.compare("Positive start shoulder","GREATER_THAN",A,begin),g.compare("Positive end shoulder","GREATER_THAN",finish,B))
    valid=and_all(g,"Valid scoped section table",i["guide_valid"],
        g.boolean("Ordinary or fully straight endpoint collapse","OR",shoulders,two_point_straight),
        g.compare("Uniform weight nonnegative","GREATER_EQUAL",u,0.),
        g.compare("Uniform weight at most one","LESS_EQUAL",u,1.),
        g.compare("Ordered bend","GREATER_EQUAL",B,A),
        g.compare("All reference gaps positive","GREATER_THAN",point_stat(g,"Minimum gap",geo,ds,g.boolean("Not last point","NOT",end),"Min"),0.),
        good_mode,finite)
    table=store_point(g,"Capture original reference position",geo,SECTION_P,"FLOAT_VECTOR",pos)
    table=store_point(g,"Capture chosen section basis",table,SECTION_M,"FLOAT_VECTOR",basis)
    # At endpoints the incoming/outgoing switch gives the real straight tail tangent.
    table=store_point(g,"Capture tail tangent",table,SECTION_T,"FLOAT_VECTOR",after)
    table=g.set_position("Index sections by monotone reference distance",table,g.combine("Reference lookup X",read_point(g,"Read reference S",MAP_S,"FLOAT"),0.))
    g.put(g.ins(o,"table"),empty_when(g,"Only valid sections",valid,table))
    g.put(g.ins(o,"valid"),valid)
    return g



# G3-78: one shared section solution for cut planning and deformation.
# The original D06 map, original D09 section builder and D08 are unchanged.
TAG_THICKNESS=32
TAG_FREEZE_START=64
TAG_FREEZE_END=128

TRANSITION_INPUTS=(
    ("auto","Automatic placement","BOOL"),("position0","Start fraction","FLOAT"),
    ("position1","End fraction","FLOAT"),
    ("x0","Start X","DIST"),("y0","Start Y","DIST"),("scale0","Start Scale","PERCENT"),
    ("pivot0","Start Pivot","FLOAT"),("angles0","Start Cut Angle","ANGLES"),
    ("x1","End X","DIST"),("y1","End Y","DIST"),("scale1","End Scale","PERCENT"),
    ("pivot1","End Pivot","FLOAT"),("angles1","End Cut Angle","ANGLES"),
    ("f0","Effective Freeze start","FLOAT"),("f1","Effective Freeze end","FLOAT"),
    ("ymin","Source depth min","FLOAT"),("ymax","Source depth max","FLOAT"),("origin","Guide depth","FLOAT"))


def ordered_transition_cuts(g,key,x,y):
    return g.math(key+" nearer cut","MINIMUM",x,y),g.math(key+" farther cut","MAXIMUM",x,y)


# Each side uses an increasing local coordinate from its end towards the arc.
# Three uniform vectors per side on the PRIVATE station table hold
# (limit, nominal, actual) for each cut and (slope A, slope B, depth origin).
TRANSIT_DATA=tuple("Z_Bend_Transit"+side+key for side in ("Start","End") for key in ("Outer","Inner","Slope"))


def build_transit_side(bpy,paired):
    fields=(("knots","Paired map","GEO"),("stations","Station map","GEO"),("end","End side","BOOL"),
        ("start","Occupied start","FLOAT"),("stop","Occupied end","FLOAT"),
        ("lower","After start freeze","FLOAT"),("upper","Before end freeze","FLOAT"),
        ("arc","Bend contact S","FLOAT"),("different","Different section basis","BOOL"),
        ("x","Transit X","DIST"),("y","Transit Y","DIST"),("scale","Scale","PERCENT"),
        ("pivot","Pivot","FLOAT"),("angles","Cut angles","ANGLES"),
        ("ymin","Minimum Y","FLOAT"),("ymax","Maximum Y","FLOAT"),("origin","Guide depth","FLOAT"))
    outputs=(("active","Active","BOOL"),("near","Outer S","FLOAT"),("far","Inner S","FLOAT"),
        ("outer","Outer source control","VECTOR"),("inner","Inner source control","VECTOR"),
        ("slope","Plane controls","VECTOR"),("limited","Limited","BOOL"),("zero","Coincident","BOOL"))
    g,i,o=stage(bpy,"Transit on one straight arm",fields,outputs)
    add=lambda k,a,b:g.math(k,"ADD",a,b)
    sub=lambda k,a,b:g.math(k,"SUBTRACT",a,b)
    mul=lambda k,a,b:g.math(k,"MULTIPLY",a,b)
    low=lambda k,a,b:g.math(k,"MINIMUM",a,b)
    high=lambda k,a,b:g.math(k,"MAXIMUM",a,b)
    le=lambda k,a,b:g.compare(k,"LESS_EQUAL",a,b)
    eq=lambda k,a,b:g.compare(k,"EQUAL",a,b)
    gt=lambda k,a,b:g.compare(k,"GREATER_THAN",a,b)
    choose=lambda k,c,a,b:g.switch(k,"FLOAT",c,a,b)
    either=lambda k,a,b:g.boolean(k,"OR",a,b)
    side=lambda k,a,b:choose(k,i["end"],a,b)
    sign=side("Working direction",1.,-1.)
    orient=lambda k,v:mul(k,v,sign)
    origin=orient("Arm origin",side("Occupied end selector",i["start"],i["stop"]))
    left=orient("First possible contact",side("Outer freeze",i["lower"],i["upper"]))
    right=low("Last possible contact",orient("Arc limit",i["arc"]),
              orient("Opposite protection",side("Inner freeze",i["upper"],i["lower"])))
    a,b=ordered_transition_cuts(g,"Order",i["x"],i["y"])
    def contact(key,s):
        # Return the exact station at a protected contact. No near-duplicate cutter.
        s=choose(key+" touch freeze",le(key+" near outer",sub(key+" outer gap",s,left),EPS_GUIDE),s,left)
        return choose(key+" touch bend",le(key+" near inner",sub(key+" inner gap",right,s),EPS_GUIDE),s,right)
    A=contact("Near",add("Near requested S",origin,a))
    B=contact("Far",add("Far requested S",origin,b))
    zero=and_all(g,"Coincident nonzero request",eq("Same value",a,b),gt("Cut requested",b,0.),i["different"])
    ax,ay,_=g.xyz("Two plane rotations",i["angles"])
    neutral=and_all(g,"No source change",eq("No rotation X",ax,0.),eq("No rotation Y",ay,0.),eq("Unit scale",i["scale"],100.))
    requested=either("Compensation or mapping",i["different"],g.boolean("Mapping edited","NOT",neutral))
    active=and_all(g,"Distinct inside free shoulder",requested,gt("Nonempty shoulder",right,left),gt("Nonempty transition",B,A))
    # Direct scale of the source footprint. A pinned contact cannot move or
    # it would require mapping a positive input interval to a single station.
    at0=eq("Pinned outer",A,left);at1=eq("Pinned inner",B,right)
    t=choose("Anchor pinned far",at1,choose("Anchor pinned near",at0,i["pivot"],0.),1.)
    pivot=add("Fixed pivot",A,mul("Pivot offset",t,sub("Nominal extent",B,A)))
    k=mul("Scale fraction",i["scale"],.01)
    def scaled(key,s,pinned):
        v=add(key+" scaled",pivot,mul(key+" product",k,sub(key+" delta",s,pivot)))
        exact=either(key+" hold",pinned,eq(key+" neutral",k,1.))
        return choose(key+" exact",exact,contact(key+" scaled",v),s)
    u=scaled("Outer",A,at0);v=scaled("Inner",B,at1)
    valid_span=gt("Enough source width",sub("Scaled span",v,u),EPS_GUIDE)
    u=choose("Representable outer",valid_span,A,u);v=choose("Representable inner",valid_span,B,v)
    # Upon reaching an existing end plane use it for both source and target.
    A=choose("Own outer contact",eq("Reached outer",u,left),A,left)
    B=choose("Own inner contact",eq("Reached inner",v,right),B,right)
    outer_s=orient("Near station",A);inner_s=orient("Far station",B)
    def inverse(key,s):
        x=g.call(key+" position",paired,knots=i["knots"],x=s,inverse=True)["value"]
        # Match the exact source X used by the immutable guide rows.
        near=g.node(key+" station index","GeometryNodeSampleNearest",domain="POINT")
        g.wire(near,Geometry=i["stations"],Sample_Position=g.combine(key+" query",x,0.))
        j=g.output(near,"Index")
        def fetch(label,name):
            return sample_point(g,key+" "+label,i["stations"],read_point(g,key+" read "+label,name,"FLOAT"),j,"FLOAT")
        return orient(key+" signed X",choose(key+" station",eq(key+" exact",s,fetch("S",MAP_S)),x,fetch("X",MAP_X)))
    L=inverse("Limit A",orient("Outer S",left));R=inverse("Limit B",orient("Inner S",right))
    n=inverse("Nominal A",outer_s);f=inverse("Nominal B",inner_s)
    U=inverse("Source A",orient("Physical outer",u));V=inverse("Source B",orient("Physical inner",v))
    # Angles travel with their X/Y channels. Positive rotation around the bend
    # axis sends +Y towards -X. Limit slopes against BOTH physical depth extrema.
    swapped=gt("Reversed controls",i["x"],i["y"])
    da=sub("Lowest depth",i["ymin"],i["origin"]);db=sub("Highest depth",i["ymax"],i["origin"])
    def rotation_room(key,room):
        # Keep acute tips out of the Boolean tolerance band. Exact contacts
        # were welded above and use no extra row, regardless of this guard.
        guard=high(key+" cutter guard",MIN_ZERO_SPAN,mul(key+" relative guard",room,.001))
        return high(key+" available",0.,sub(key+" remaining gap",room,guard))
    def slope(key,angle,x,pin):
        raw=orient(key+" arm slope",mul(key+" rotation",-1.,g.math(key+" tangent","TANGENT",angle)))
        dl=mul(key+" minimum offset",raw,da);dh=mul(key+" maximum offset",raw,db)
        def fit(label,room,reach):
            available=rotation_room(key+label,room)
            return choose(key+label+" reduction",gt(key+label+" outside",reach,available),1.,
                          g.math(key+label+" factor","DIVIDE",available,reach))
        c0=fit(" outer",sub(key+" left room",x,L),mul(key+" left reach",-1.,low(key+" minimum",dl,dh)))
        c1=fit(" inner",sub(key+" right room",R,x),high(key+" maximum",dl,dh))
        c=choose(key+" pinned",pin,low(key+" independent limit",c0,c1),0.)
        m=mul(key+" slope",raw,c)
        return m,g.compare(key+" rotation limited","NOT_EQUAL",raw,m)
    m0,c0=slope("Outer",choose("Outer angle",swapped,ax,ay),U,eq("At outer limit",u,left))
    m1,c1=slope("Inner",choose("Inner angle",swapped,ay,ax),V,eq("At inner limit",v,right))
    gap=sub("Source interval",V,U);diff=sub("Closing slope",m0,m1)
    reach=high("Worst convergence",mul("At first depth",diff,da),mul("At last depth",diff,db))
    space=rotation_room("Between planes",gap)
    collision=gt("Crossing planes",reach,space)
    limit=choose("Joint slope limit",collision,1.,g.math("Maximum angular fraction","DIVIDE",space,reach))
    m0=mul("Safe outer rotation",m0,limit);m1=mul("Safe inner rotation",m1,limit)
    # A disabled side is the identity, including for Exact Main.
    remap=and_all(g,"Source remapping active",active,g.boolean("Actual remap","NOT",neutral))
    def control(key,limit,base,actual):
        return g.switch(key+" enabled","VECTOR",remap,(0.,0.,0.),g.combine(key+" record",limit,base,actual))
    outer=control("Outer",L,n,U);inner=control("Inner",R,f,V)
    slopes=g.switch("Enabled angles","VECTOR",remap,(0.,0.,0.),g.combine("Slope record",m0,m1,i["origin"]))
    clipped=either("Angle or scale limited",either("Outer or inner limited",c0,c1),
                   either("Coincident or crossed",collision,g.boolean("Collapsed scale","NOT",valid_span)))
    for key,val in (("active",active),("near",outer_s),("far",inner_s),("outer",outer),("inner",inner),
                    ("slope",slopes),("limited",g.boolean("Active limits","AND",active,clipped)),("zero",zero)):
        g.put(g.ins(o,key),val)
    return g


# (protected end, chosen station, arc or opposite protection) in the
# unscaled S chart. Only active interior Automatic cuts have three rows.
AUTO_ROWS=(("fit0","Start fit stations","VECTOR"),("fit1","End fit stations","VECTOR"))


def build_thickness_zone_limits(bpy,side):
    fields=(("knots","Mapping knots","GEO"),("stations","Mapped guide stations","GEO"),
        ("main","Main uniform weight","FLOAT"),("start","Start uniform weight","FLOAT"),("end","End uniform weight","FLOAT"),
        *TRANSITION_INPUTS)
    outputs=(("active0","Start active","BOOL"),("active1","End active","BOOL"),("l0","Start outer boundary","FLOAT"),
        ("l1","Start inner boundary","FLOAT"),("r0","End inner boundary","FLOAT"),("r1","End outer boundary","FLOAT"),
        ("valid","Represented zones valid","BOOL"),("limited","Source scale or angle limited","BOOL"),("zero","Coincident cuts","BOOL"),
        *AUTO_ROWS,*((k,k,"VECTOR") for k in TRANSIT_DATA))
    g,i,o=stage(bpy,"Straight transit limits",fields,outputs)
    S=read_point(g,"Mapped S",MAP_S,"FLOAT")
    q=point_stat(g,"Start S",i["knots"],S,output="Min")
    r=point_stat(g,"End S",i["knots"],S)
    lo=g.math("First unfrozen S","ADD",q,i["f0"])
    hi=g.math("Last unfrozen S","SUBTRACT",r,i["f1"])
    tag=read_point(g,"Arc semantics",GUIDE_TAG,"INT")
    arms=[]
    for j,(name,flag,near,far) in enumerate((("start",TAG_A,"l0","l1"),("end",TAG_B,"r1","r0"))):
        s=point_stat(g,name+" arc",i["stations"],S,tag_flag(g,name+" arc tag",tag,flag))
        # Automatic is expressed in the unscaled station chart, including
        # actual snapped Freeze boundaries and the end of the opposite Freeze.
        outer,other=(hi,lo) if j else (lo,hi)
        inner=g.math(name+" available end","MAXIMUM" if j else "MINIMUM",s,other)
        span=g.math(name+" straight span","SUBTRACT",outer if j else inner,inner if j else outer)
        fraction=i["position"+str(j)]
        offset=g.math(name+" chosen span","MULTIPLY",fraction,span)
        free=g.math(name+" free distance","ADD",i["f"+str(j)],offset)
        usable=and_all(g,name+" free cut available",g.compare(name+" nonempty","GREATER_THAN",offset,EPS_GUIDE),
            g.compare(name+" arm exists","GREATER_THAN",span,EPS_GUIDE))
        interior=g.compare(name+" away from arc","GREATER_THAN",g.math(name+" remaining","SUBTRACT",span,offset),EPS_GUIDE)
        # Resolve section stations first. Physical plane fitting requires
        # the resulting basis and the final free-length factor.
        overrides=dict(x=g.switch(name+" outer contact","FLOAT",usable,0.,i["f"+str(j)]),
                       y=g.switch(name+" inner distance","FLOAT",usable,0.,free),
                       scale=100.,pivot=.5,angles=(0.,0.,0.))
        controls={k:g.switch(name+" automatic "+k,"VECTOR" if k=="angles" else "FLOAT",
                              i["auto"],i[k+str(j)],v) for k,v in overrides.items()}
        out=g.call(name+" transit",side,knots=i["knots"],stations=i["stations"],end=bool(j),
            start=q,stop=r,lower=lo,upper=hi,arc=s,different=g.compare(name+" different","NOT_EQUAL",i[name],i["main"]),
            **controls,**{k:i[k] for k in ("ymin","ymax","origin")})
        arms.append(out)
        fit=and_all(g,name+" adjustable cut",i["auto"],usable,interior,out["active"],
            g.compare(name+" distinct from contact","NOT_EQUAL",out["far"],inner))
        g.put(g.ins(o,"fit"+str(j)),g.switch(name+" fit rows","VECTOR",fit,(0.,0.,0.),
            g.combine(name+" nominal rows",out["near"],out["far"],inner)))
        for key,val in zip(TRANSIT_DATA[3*j:3*j+3],("outer","inner","slope")):g.put(g.ins(o,key),out[val])
        g.put(g.ins(o,"active"+str(j)),out["active"])
        g.put(g.ins(o,near),out["near"]);g.put(g.ins(o,far),out["far"])
    for k in ("limited","zero"):g.put(g.ins(o,k),g.boolean("Either "+k,"OR",arms[0][k],arms[1][k]))
    g.put(g.ins(o,"valid"),g.compare("Positive original interval","GREATER_THAN",r,q))
    return g


def thickness_sample_sections(g,key,table,query,full=False):
    """Read exact old stations or interpolate P/M; extend original linear tails."""
    ss=read_point(g,key+" stored S",MAP_S,"FLOAT")
    size=g.node(key+" table count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=table)
    last=g.math(key+" last index","SUBTRACT",g.output(size,"Point Count"),1.)
    near=g.node(key+" nearest S","GeometryNodeSampleNearest",domain="POINT")
    g.wire(near,Geometry=table,Sample_Position=g.combine(key+" query",query,0.))
    j=g.output(near,"Index")
    def sample(k,v,index,kind="FLOAT_VECTOR"):return sample_point(g,key+" "+k,table,v,index,kind)
    at=sample("nearest S value",ss,j,"FLOAT")
    lower=g.switch(key+" bracket side","INT",g.compare(key+" before nearest","LESS_THAN",query,at),j,g.math(key+" previous","SUBTRACT",j,1.))
    lo=g.math(key+" clamp lower","MAXIMUM",0.,g.math(key+" clamp upper","MINIMUM",lower,g.math(key+" penultimate","SUBTRACT",last,1.)))
    hi=g.math(key+" upper","ADD",lo,1.)
    a=sample("lower S",ss,lo,"FLOAT");b=sample("upper S",ss,hi,"FLOAT")
    span=g.math(key+" span","SUBTRACT",b,a)
    safe=g.switch(key+" positive span","FLOAT",g.compare(key+" span positive","GREATER_THAN",span,0.),1.,span)
    f=g.math(key+" fraction","DIVIDE",g.math(key+" query minus lower","SUBTRACT",query,a),safe)
    f=g.math(key+" clamp fraction high","MINIMUM",1.,g.math(key+" clamp fraction low","MAXIMUM",0.,f))
    exact=g.compare(key+" exact station","EQUAL",query,at)
    def vector(k,attribute):
        field=read_point(g,key+" "+k+" field",attribute,"FLOAT_VECTOR")
        u=sample(k+" lower",field,lo);v=sample(k+" upper",field,hi)
        value=g.vector_math(key+" "+k+" interpolation","ADD",u,vscale(g,key+" "+k+" weighted delta",g.vector_math(key+" "+k+" delta","SUBTRACT",v,u),f))
        return g.switch(key+" "+k+" exact station","VECTOR",exact,value,sample(k+" nearest",field,j))
    m=vector("M",SECTION_M)
    if not full:return m
    p=vector("P",SECTION_P)
    tf=read_point(g,key+" tangent field",SECTION_T,"FLOAT_VECTOR")
    t=sample("nearest tangent",tf,j)
    pf=read_point(g,key+" position field",SECTION_P,"FLOAT_VECTOR")
    for label,k,op in (("Before",0,"LESS_THAN"),("After",last,"GREATER_THAN")):
        endpoint=sample(label+" S",ss,k,"FLOAT")
        outside=g.compare(key+" "+label+" table",op,query,endpoint)
        tail=g.vector_math(key+" "+label+" linear extension","ADD",sample(label+" P",pf,k),
            vscale(g,key+" "+label+" tangent extension",sample(label+" tangent",tf,k),g.math(key+" "+label+" distance","SUBTRACT",query,endpoint)))
        p=g.switch(key+" "+label+" path","VECTOR",outside,p,tail)
    return p,m,t


def build_thickness_zones(bpy,sections,paired,limits):
    """Augment immutable stations and build matching piecewise-affine sections.
    Only new mandatory cuts are added; D06 knots and the Bent Guide stay intact.
    Unsafe near-distinct mandatory rows retain the complete Main result with warning.
    """
    fields=(("guide","Final guide","GEO"),("guide_valid","Guide valid","BOOL"),("map","Final mapping","BUNDLE"),
        ("main","Main uniform weight","FLOAT"),("start","Start uniform weight","FLOAT"),("end","End uniform weight","FLOAT"),
        *TRANSITION_INPUTS)
    g,i,o=stage(bpy,"Thickness compensation sections",fields,
        (("mapped_out","Mapping with actual section stations","BUNDLE"),("table","Section table","GEO"),("valid","Sections valid","BOOL"),
         ("limited","Distances limited","BOOL"),("zero","Missing transition","BOOL"),("rejected","Zones rejected","BOOL"),*AUTO_ROWS))
    mapped=g.unpack("Original mapping",MAP_ITEMS,i["map"])
    base=g.call("Unchanged Main sections",sections,guide=i["guide"],guide_valid=i["guide_valid"],mode=i["main"])
    lim=g.call("Resolve actual transition boundaries",limits,knots=mapped["knots"],stations=mapped["stations"],
        **{k:i[k] for k in ("main","start","end",*(key for key,_,_ in TRANSITION_INPUTS))})
    NOT=lambda k,a:g.boolean(k,"NOT",a)
    OR=lambda k,a,b:g.boolean(k,"OR",a,b)
    eq=lambda k,a,b:g.compare(k,"EQUAL",a,b)
    any_active=OR("Any active zone",lim["active0"],lim["active1"])
    # Always preserve original rows, including the original endpoints and guide tags.
    stations=mapped["stations"];knots=mapped["knots"]
    sfield=read_point(g,"Original S",MAP_S,"FLOAT");xfield=read_point(g,"Original X",MAP_X,"FLOAT")
    tagfield=read_point(g,"Original station tags",GUIDE_TAG,"INT")
    mandatory=False;safe_checks=[];new_rows=[];previous=[]
    for key,act in (("l0",lim["active0"]),("l1",lim["active0"]),("r0",lim["active1"]),("r1",lim["active1"])):
        S=lim[key]
        X=g.call(key+" inverse through actual map",paired,knots=knots,x=S,inverse=True)["value"]
        nearest=g.node(key+" nearest original station","GeometryNodeSampleNearest",domain="POINT")
        g.wire(nearest,Geometry=stations,Sample_Position=g.combine(key+" source query",X,0.))
        j=g.output(nearest,"Index")
        ns=sample_point(g,key+" nearest original S",stations,sfield,j,"FLOAT")
        nx=sample_point(g,key+" nearest original X",stations,xfield,j,"FLOAT")
        exact=eq(key+" exact original S",S,ns)
        X=g.switch(key+" preserve exact station X","FLOAT",exact,X,nx)
        mandatory=OR(key+" existing mandatory union",mandatory,and_all(g,key+" original station mandatory",act,eq(key+" original station at boundary",sfield,S)))
        for label,geo in (("Station",stations),("Knot",knots)):
            search=g.node(key+" nearest "+label,"GeometryNodeSampleNearest",domain="POINT")
            g.wire(search,Geometry=geo,Sample_Position=g.combine(key+" "+label+" query",X,0.))
            idx=g.output(search,"Index")
            sx=sample_point(g,key+" "+label+" X",geo,xfield,idx,"FLOAT")
            ss=sample_point(g,key+" "+label+" S",geo,sfield,idx,"FLOAT")
            delta=g.math(key+" "+label+" distance","ABSOLUTE",g.math(key+" "+label+" X difference","SUBTRACT",X,sx))
            same=and_all(g,key+" same "+label,eq(key+" same "+label+" X",X,sx),eq(key+" same "+label+" S",S,ss))
            separated=OR(key+" "+label+" separated or identical",same,g.compare(key+" "+label+" above dedup epsilon","GREATER_THAN",delta,EPS_GUIDE))
            safe_checks.append(OR(key+" inactive or "+label+" compatible",NOT(key+" inactive "+label,act),separated))
        duplicate=False
        for oldkey,oldS,oldX,oldact in previous:
            same=and_all(g,key+" same "+oldkey,eq(key+" equal S "+oldkey,S,oldS),eq(key+" equal X "+oldkey,X,oldX))
            duplicate=OR(key+" duplicate "+oldkey,duplicate,and_all(g,key+" active identical "+oldkey,oldact,same))
            delta=g.math(key+" distance "+oldkey,"ABSOLUTE",g.math(key+" X difference "+oldkey,"SUBTRACT",X,oldX))
            safe_checks.append(OR(key+" compatible with "+oldkey,NOT(key+" either inactive "+oldkey,and_all(g,key+" both active "+oldkey,act,oldact)),
                OR(key+" equal or separate "+oldkey,same,g.compare(key+" positive separation "+oldkey,"GREATER_THAN",delta,EPS_GUIDE))))
        previous.append((key,S,X,act))
        keep=and_all(g,key+" new active mandatory row",act,NOT(key+" not original station",exact),NOT(key+" not previous boundary",duplicate))
        line=g.node(key+" singleton","GeometryNodeMeshLine");g.wire(line,Count=1)
        row=store_point(g,key+" store S",g.output(line,"Mesh"),MAP_S,"FLOAT",S)
        row=store_point(g,key+" store X",row,MAP_X,"FLOAT",X)
        row=store_point(g,key+" mark mandatory",row,GUIDE_TAG,"INT",TAG_THICKNESS)
        row=g.set_position(key+" source position",row,g.combine(key+" source X",X,0.))
        new_rows.append(empty_when(g,key+" keep distinct row",keep,row))
    tag=g.math("Add mandatory role on coincident original row","ADD",tagfield,g.switch("Original transition role","INT",mandatory,0,TAG_THICKNESS))
    old=store_point(g,"Mark only coincident original stations",stations,GUIDE_TAG,"INT",tag)
    rows=g.join("Original stations and transition boundaries",old,*new_rows)
    sort=g.node("Order section rows by reference distance","GeometryNodeSortElements",domain="POINT")
    g.wire(sort,Geometry=rows,Sort_Weight=sfield)
    rows=g.output(sort)
    offset=g.call("Exact offset sections",sections,guide=i["guide"],guide_valid=i["guide_valid"],mode=0.)
    uniform=g.call("Exact uniform sections",sections,guide=i["guide"],guide_valid=i["guide_valid"],mode=1.)
    P,M,T=thickness_sample_sections(g,"Main",base["table"],sfield,full=True)
    M0=thickness_sample_sections(g,"Offset",offset["table"],sfield)
    M1=thickness_sample_sections(g,"Uniform",uniform["table"],sfield)
    # End zones use the true shoulder normal, not the legacy Offset miter
    # interpolated along that shoulder. Keep the unmodified Main table.
    guide=i["guide"]
    guide_tags=read_point(g,"Actual guide roles",GUIDE_TAG,"INT")
    A=point_stat(g,"Actual start shoulder boundary",guide,sfield,tag_flag(g,"Actual A role",guide_tags,TAG_A))
    B=point_stat(g,"Actual end shoulder boundary",guide,sfield,tag_flag(g,"Actual B role",guide_tags,TAG_B))
    size=g.node("Original section count","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=offset["table"])
    last=g.math("Original last section","SUBTRACT",g.output(size,"Point Count"),1.)
    tangent=read_point(g,"Actual outer shoulder tangent",SECTION_T,"FLOAT_VECTOR")
    def mix(k,a,b,f):
        value=g.vector_math(k+" interpolation","ADD",a,vscale(g,k+" weighted delta",
            g.vector_math(k+" difference","SUBTRACT",b,a),f))
        value=g.switch(k+" exact first","VECTOR",eq(k+" at zero",f,0.),value,a)
        return g.switch(k+" exact second","VECTOR",eq(k+" at one",f,1.),value,b)
    def region(k,weight,outer,inner,boundary,index,start_side):
        t=sample_point(g,k+" actual tangent",offset["table"],tangent,index,"FLOAT_VECTOR")
        tx,ty,_=g.xyz(k+" tangent components",t)
        normal=g.combine(k+" perpendicular shoulder",g.math(k+" negative tangent Y","MULTIPLY",ty,-1.),tx)
        op="LESS_EQUAL" if start_side else "GREATER_EQUAL"
        on_shoulder=g.compare(k+" on corresponding straight shoulder",op,sfield,boundary)
        corrected=g.switch(k+" regional offset","VECTOR",on_shoulder,M0,normal)
        local=mix(k+" regional basis",corrected,M1,weight)
        delta=g.math(k+" signed transition span","SUBTRACT",inner,outer)
        span=g.math(k+" absolute transition span","ABSOLUTE",delta)
        positive=g.compare(k+" positive transition span","GREATER_THAN",span,0.)
        denom=g.switch(k+" signed safe span","FLOAT",positive,1.,delta)
        f=g.math(k+" fraction","DIVIDE",g.math(k+" from outer boundary","SUBTRACT",sfield,outer),denom)
        f=g.math(k+" clamp upper","MINIMUM",1.,g.math(k+" clamp lower","MAXIMUM",0.,f))
        # A wholly straight transition interpolates its actual endpoint
        # vectors. For a bend-crossing transition retain the local section
        # profile at every original station; D09 interpolates between them.
        outer_uniform=thickness_sample_sections(g,k+" outer Uniform",uniform["table"],outer)
        outer_basis=mix(k+" outer corrected basis",normal,outer_uniform,weight)
        inner_basis=thickness_sample_sections(g,k+" inner Main",base["table"],inner)
        straight=mix(k+" straight transition",outer_basis,inner_basis,f)
        curved=mix(k+" curved transition",local,M,f)
        wholly_straight=g.compare(k+" entire transition on shoulder",op,inner,boundary)
        blended=g.switch(k+" transition geometry","VECTOR",wholly_straight,curved,straight)
        # Keep the full plateau, and never change the Main boundary.
        plateau=g.compare(k+" on outer plateau",op,sfield,outer)
        blended=g.switch(k+" preserve regional plateau","VECTOR",plateau,blended,local)
        return g.switch(k+" exact Main at inner","VECTOR",eq(k+" at inner boundary",sfield,inner),blended,M)
    left=region("Start",i["start"],lim["l0"],lim["l1"],A,0,True)
    right=region("End",i["end"],lim["r1"],lim["r0"],B,last,False)
    left=g.switch("Retain same Start basis","VECTOR",eq("Start matches Main",i["start"],i["main"]),left,M)
    right=g.switch("Retain same End basis","VECTOR",eq("End matches Main",i["end"],i["main"]),right,M)
    basis=g.switch("Use Start regional sections","VECTOR",and_all(g,"Start side of Main",lim["active0"],
        g.compare("At or before start inner","LESS_EQUAL",sfield,lim["l1"])),M,left)
    basis=g.switch("Use End regional sections","VECTOR",and_all(g,"End side of Main",lim["active1"],
        g.compare("At or after end inner","GREATER_EQUAL",sfield,lim["r0"])),basis,right)
    table=store_point(g,"Sample original reference path",rows,SECTION_P,"FLOAT_VECTOR",P)
    table=store_point(g,"Store zoned section basis",table,SECTION_M,"FLOAT_VECTOR",basis)
    table=store_point(g,"Store original tangent",table,SECTION_T,"FLOAT_VECTOR",T)
    for key in TRANSIT_DATA:
        table=store_point(g,"Bind "+key,table,key,"FLOAT_VECTOR",lim[key])
    table=g.set_position("Ordered reference lookup",table,g.combine("Section lookup S",sfield,0.))
    safe=and_all(g,"All active zones represented and compatible",lim["valid"],offset["valid"],uniform["valid"],*safe_checks)
    use=g.switch("Only active zones require extra section validation","BOOLEAN",any_active,False,safe)
    for k,_,_ in AUTO_ROWS:
        g.put(g.ins(o,k),g.switch(k+" accepted rows","VECTOR",use,(0.,0.,0.),lim[k]))
    outrows=g.switch("Keep original or augmented stations","GEOMETRY",use,stations,rows)
    outtable=g.switch("Keep exact Main or zoned table","GEOMETRY",use,base["table"],table)
    outmap=g.pack("Shared actual mapping",MAP_ITEMS,dict(knots=knots,stations=outrows,valid=mapped["valid"]))
    rejected=OR("Invalid request or unsafe active zone",NOT("Invalid represented zone request",lim["valid"]),
        g.switch("Only active zone rejection","BOOLEAN",any_active,False,NOT("Active configuration unsafe",safe)))
    for k,v in (("mapped_out",outmap),("table",outtable),("valid",base["valid"]),("limited",lim["limited"]),("zero",lim["zero"]),
                ("rejected",rejected)):
        g.put(g.ins(o,k),v)
    return g


# Keep the pre-scale S metric for every cut, lookup and support. Store only
# uniform scale data on the private D09 table, never on the source mesh.
LENGTH_DATA=(("Factor","FLOAT"),("Start","FLOAT"),("End","FLOAT"),
             ("P0","FLOAT_VECTOR"),("P1","FLOAT_VECTOR"))

def build_final_length(bpy):
    fields=(("table","Reference sections","GEO"),("knots","Original map","GEO"),
        ("custom","Use custom length","BOOL"),("target","Target length","DIST"),
        ("f0","Actual Freeze start","FLOAT"),("f1","Actual Freeze end","FLOAT"),
        ("span","Planned guide span","FLOAT"))
    g,i,o=stage(bpy,"Final longitudinal scale",fields,
        (("table_out","Final section controls","GEO"),("invalid","No free length","BOOL")))
    S=read_point(g,"Mapped stations",MAP_S,"FLOAT")
    q=point_stat(g,"Occupied start",i["knots"],S,output="Min")
    r=point_stat(g,"Occupied end",i["knots"],S)
    frozen=g.math("Protected total","ADD",i["f0"],i["f1"])
    free=g.math("Available length","SUBTRACT",i["span"],frozen)
    target=g.math("Requested free length","SUBTRACT",i["target"],frozen)
    k=g.math("Free length ratio","DIVIDE",target,free)
    changed=g.boolean("Custom resize","AND",i["custom"],g.compare("Different length","NOT_EQUAL",i["span"],i["target"]))
    fits=and_all(g,"Valid custom scale",g.compare("Free length available","GREATER_THAN",free,0.),
        g.compare("Positive ratio","GREATER_THAN",k,0.),g.compare("Finite ratio","LESS_EQUAL",k,3.402823e38))
    use=g.boolean("Scale requested and feasible","AND",changed,fits)
    invalid=g.boolean("Not enough free length","AND",changed,g.boolean("Invalid ratio","NOT",fits))
    a=g.math("Free start S","ADD",q,i["f0"])
    b=g.math("Free end S","SUBTRACT",r,i["f1"])
    p0=thickness_sample_sections(g,"Freeze start contact",i["table"],a,full=True)[0]
    p1=thickness_sample_sections(g,"Freeze end contact",i["table"],b,full=True)[0]
    # With no protection the free arms extend beyond the occupied interval.
    a=g.switch("Start tail","FLOAT",g.compare("Freeze at start","GREATER_THAN",i["f0"],0.),-3.402823e38,a)
    b=g.switch("End tail","FLOAT",g.compare("Freeze at end","GREATER_THAN",i["f1"],0.),3.402823e38,b)
    table=i["table"]
    for (key,kind),value in zip(LENGTH_DATA,(g.math("Scale increment","SUBTRACT",k,1.),a,b,p0,p1)):
        table=store_point(g,"Store length "+key,table,"Z_Bend_Length"+key,kind,value)
    g.put(g.ins(o,"table_out"),g.switch("Original or resized sections","GEOMETRY",use,i["table"],table))
    g.put(g.ins(o,"invalid"),invalid)
    return g


def scaled_path_point(g,key,table,s,p):
    """P + (k - 1) P(clamp(S)). The frozen parts translate rigidly.
    No multiplier on the section basis, profile depth or height.
    """
    d,a,b,p0,p1=[sample_point(g,key+" constant "+item,table,
        read_point(g,key+" data "+item,"Z_Bend_Length"+item,kind),0,kind) for item,kind in LENGTH_DATA]
    fixed=g.switch(key+" start clamp","VECTOR",g.compare(key+" before free","LESS_THAN",s,a),p,p0)
    fixed=g.switch(key+" end clamp","VECTOR",g.compare(key+" after free","GREATER_THAN",s,b),fixed,p1)
    moved=g.vector_math(key+" adjusted point","ADD",p,vscale(g,key+" length displacement",fixed,d))
    return g.switch(key+" has adjustment","VECTOR",g.compare(key+" active","NOT_EQUAL",d,0.),p,moved)


def build_auto_transit_fit(bpy,paired,arm):
    """Balance the longitudinal stretch of two adjacent spans at each skin.

    The ordered S rows and D09 basis are immutable. Only the source plane
    changes. Fit in mesh X, then convert the intercept back to Scale in S
    so Automatic goes through the same arm constraints as a manual edit.
    """
    fields=(("geo","Prepared source","GEO"),("table","Resolved sections","GEO"),
        ("knots","Paired map","GEO"),("stations","Station map","GEO"),("end","End side","BOOL"),
        ("rows","Outer, free and last S","VECTOR"),("ymin","Minimum Y","FLOAT"),
        ("ymax","Maximum Y","FLOAT"),("origin","Guide depth","FLOAT"))
    g,i,o=stage(bpy,"Fit automatic transit",fields,(("use","Fitted plane","BOOL"),
        ("outer","Outer control","VECTOR"),("inner","Inner control","VECTOR"),
        ("slope","Plane slopes","VECTOR"),("limited","Limited","BOOL")))
    add=lambda k,a,b:g.math(k,"ADD",a,b)
    sub=lambda k,a,b:g.math(k,"SUBTRACT",a,b)
    mul=lambda k,a,b:g.math(k,"MULTIPLY",a,b)
    div=lambda k,a,b:g.math(k,"DIVIDE",a,b)
    gt=lambda k,a,b:g.compare(k,"GREATER_THAN",a,b)
    table=i["table"]
    a,b,r=g.xyz("Nominal stations",i["rows"])
    enabled=g.compare("Interior free cut","NOT_EQUAL",a,b)

    # A and B are mandatory table rows. R can be the opposite Freeze
    # inside a segment, so sample its interpolated basis as in D09.
    def mandatory(key,s):
        node=g.node(key+" row","GeometryNodeSampleNearest",domain="POINT")
        g.wire(node,Geometry=table,Sample_Position=g.combine(key+" query",s,0.))
        def get(label,attr,kind="FLOAT_VECTOR"):
            return sample_point(g,key+" "+label,table,read_point(g,key+" read "+label,attr,kind),g.output(node,"Index"),kind)
        return get("point",SECTION_P),get("basis",SECTION_M),get("source",MAP_X,"FLOAT")
    pa,ma,xa=mandatory("Outer",a)
    pb,mb,xb=mandatory("Free",b)
    pr,mr,_=thickness_sample_sections(g,"Last",table,r,full=True)
    xr=g.call("Last source X",paired,knots=i["knots"],x=r,inverse=True)["value"]

    # Intersect source edges numerically with the nominal plane. Long
    # low-poly faces may have no vertices between Freeze and the arc.
    edges=g.node("Profile edges","GeometryNodeInputMeshEdgeVertices")
    x0,y0,_=g.xyz("First endpoint",g.output(edges,"Position 1"))
    x1,y1,_=g.xyz("Last endpoint",g.output(edges,"Position 2"))
    across=and_all(g,"Edges across cut",g.compare("Has X extent","NOT_EQUAL",x0,x1),
        g.compare("Reaches low side","LESS_EQUAL",g.math("Edge low","MINIMUM",x0,x1),xb),
        g.compare("Reaches high side","GREATER_EQUAL",g.math("Edge high","MAXIMUM",x0,x1),xb))
    t=div("Crossing fraction",sub("Crossing offset",xb,x0),sub("Edge span",x1,x0))
    y=add("Profile depth",y0,mul("Depth offset",t,sub("Edge rise",y1,y0)))
    stat=g.node("Local profile envelope","GeometryNodeAttributeStatistic",data_type="FLOAT_VECTOR",domain="EDGE")
    g.wire(stat,Geometry=i["geo"],Selection=across,Attribute=g.combine("Depth and presence",y,1.))
    low=g.xyz("Profile minimum",g.output(stat,"Min"))[0]
    high,present,_=g.xyz("Profile maximum",g.output(stat,"Max"))

    # In legacy mode use D09's final scale. Explicit Cut Length gets the
    # unscaled table, locking the cut even when Final Length changes.
    name="Z_Bend_LengthFactor"
    k=add("Effective longitudinal factor",1.,sample_point(g,"Length change",table,
        read_point(g,"Stored length change",name,"FLOAT"),0,"FLOAT"))
    def delta(key,p0,m0,p1,m1):
        dp=vscale(g,key+" resized",g.vector_math(key+" delta P","SUBTRACT",p1,p0),k)
        return dp,g.vector_math(key+" delta M","SUBTRACT",m1,m0)
    first=delta("Transit",pa,ma,pb,mb)
    second=delta("Remainder",pb,mb,pr,mr)
    span=sub("Signed source span",xr,xa)
    def target(key,depth):
        offset=sub(key+" depth from guide",depth,i["origin"])
        def length(label,pair):
            dp,dm=pair
            return vlength(g,key+label+" length",g.vector_math(key+label+" bent interval","ADD",dp,
                vscale(g,key+label+" profile offset",dm,offset)))
        u=length(" transit",first);v=length(" remainder",second)
        fraction=div(key+" material fraction",u,add(key+" total",u,v))
        return add(key+" target X",xa,mul(key+" source width",span,fraction))
    xlow=target("Low",low);xhigh=target("High",high)
    width=sub("Local thickness",high,low)
    slope=g.switch("Single layer is square","FLOAT",gt("Two layers",width,EPS_GUIDE),0.,
        div("Plane slope",sub("Target separation",xhigh,xlow),width))
    centre=add("Plane intercept",xlow,mul("Shift to guide",slope,sub("Guide above low layer",i["origin"],low)))
    mapped=g.call("Intercept in S",paired,knots=i["knots"],x=centre,inverse=False)["value"]
    sign=g.switch("Arm orientation","FLOAT",i["end"],1.,-1.)
    dist=lambda key,s:mul(key+" distance",sign,sub(key+" offset",s,a))
    nominal=dist("Nominal",b)
    fitted=dist("Fitted",mapped)
    # Use the exact original plane if there is no crossing or no interior
    # intercept. Never replace a nominal station by a different contact.
    usable=and_all(g,"Representable fit",gt("Profile present",present,0.),gt("After outer",fitted,EPS_GUIDE),
        gt("Before arc",sub("Room after intercept",dist("Last",r),fitted),EPS_GUIDE))
    use=g.switch("Only automatic free cuts","BOOLEAN",enabled,False,usable)
    scale=mul("Auto Scale",100.,div("Ratio in S",fitted,nominal))
    angle=g.math("Auto Angle","ARCTANGENT",mul("Angle sign",-1.,slope))
    lower=g.switch("Lower contact","FLOAT",i["end"],a,r)
    upper=g.switch("Upper contact","FLOAT",i["end"],r,a)
    fit=g.call("Constrain fitted plane",arm,knots=i["knots"],stations=i["stations"],end=i["end"],
        start=lower,stop=upper,lower=lower,upper=upper,arc=r,different=True,
        x=0.,y=nominal,scale=scale,pivot=.5,angles=g.combine("Only free cut rotates",0.,angle),
        **{key:i[key] for key in ("ymin","ymax","origin")})
    g.put(g.ins(o,"use"),use)
    g.put(g.ins(o,"limited"),g.switch("Only requested limits","BOOLEAN",use,False,fit["limited"]))
    for key in ("outer","inner","slope"):g.put(g.ins(o,key),fit[key])
    return g


def build_deform_sections(bpy):
    """D09 isolated point deformation. Caller supplies already-sliced mesh,
    validated section table and the actual D06 forward-mapped S field.
    No slicing, remapping, UV/material operations, or topology changes here.
    """
    name="D09 Deform sliced mesh"
    g=Graph(bpy,"Z-Bend | "+name,name)
    fields=(("geo","Sliced source mesh","GEO"),("table","Section table","GEO"),("valid","Validated input","BOOL"),
        ("s","Mapped reference distance","FLOAT"),("angle","Effective angle","ANGLE"),("depth","Curve depth","DIST"))
    for k,label,kind in fields:g.interface(k,label,kind,field=(k=="s"))
    g.interface("mesh","Deformed mesh","GEO","OUTPUT");g.interface("deform_valid","Deformation valid","BOOL","OUTPUT")
    i0=g.inputs();o=g.outputs();i={k:g.outs(i0,k) for k,_,_ in fields}
    table=i["table"];s=i["s"]
    size=g.node("Section table count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=table)
    last=g.math("Last section","SUBTRACT",g.output(size,"Point Count"),1.)
    ds=read_point(g,"Reference S field",MAP_S,"FLOAT")
    P=read_point(g,"Section point field",SECTION_P,"FLOAT_VECTOR")
    M=read_point(g,"Section basis field",SECTION_M,"FLOAT_VECTOR")
    T=read_point(g,"Tail tangent field",SECTION_T,"FLOAT_VECTOR")
    def sample(key,value,index,kind="FLOAT_VECTOR"):
        return sample_point(g,key,table,value,index,kind)
    nearest=g.node("Nearest ordered distance","GeometryNodeSampleNearest",domain="POINT")
    g.wire(nearest,Geometry=table,Sample_Position=g.combine("Mapped query in monotone table",s,0.))
    near=g.output(nearest,"Index")
    near_s=sample("Nearest S",ds,near,"FLOAT")
    # Nearest can select either side on a tie. Select the unique bracketing
    # segment by comparing S, not by spatial proximity to the folded guide.
    lower=g.switch("Preceding interval","INT",g.compare("Query before nearest","LESS_THAN",s,near_s),
                   near,g.math("Previous nearest index","SUBTRACT",near,1.))
    lo=g.math("Clamp lower segment","MAXIMUM",0.,g.math("Clamp before last","MINIMUM",lower,g.math("Last interval","SUBTRACT",last,1.)))
    hi=g.math("Next section","ADD",lo,1.)
    a=sample("Segment start S",ds,lo,"FLOAT");b=sample("Segment end S",ds,hi,"FLOAT")
    span=g.math("Segment S span","SUBTRACT",b,a)
    safe=g.switch("Safe positive span","FLOAT",g.compare("Segment span positive","GREATER_THAN",span,0.),1.,span)
    f=g.math("Fraction clamp high","MINIMUM",1.,g.math("Fraction clamp low","MAXIMUM",0.,g.math("Interpolate S","DIVIDE",g.math("S minus segment start","SUBTRACT",s,a),safe)))
    def mix(key,v0,v1):
        return g.vector_math(key+" interpolation","ADD",v0,vscale(g,key+" weighted delta",g.vector_math(key+" delta","SUBTRACT",v1,v0),f))
    base=mix("Reference path",sample("Start section P",P,lo),sample("End section P",P,hi))
    basis=mix("Section basis",sample("Start section M",M,lo),sample("End section M",M,hi))
    for key,j,op in (("Before",0,"LESS_THAN"),("After",last,"GREATER_THAN")):
        endpoint=sample(key+" endpoint S",ds,j,"FLOAT")
        outside=g.compare(key+" guide",op,s,endpoint)
        tail=g.vector_math(key+" linear tail","ADD",sample(key+" endpoint P",P,j),
            vscale(g,key+" tangent extension",sample(key+" endpoint tangent",T,j),g.math(key+" signed distance","SUBTRACT",s,endpoint)))
        base=g.switch(key+" reference path","VECTOR",outside,base,tail)
        basis=g.switch(key+" constant normal","VECTOR",outside,basis,sample(key+" endpoint M",M,j))
    base=scaled_path_point(g,"Final mesh length",table,s,base)
    p=g.output(g.node("Original sliced vertex","GeometryNodeInputPosition"),"Position")
    _,y,z=g.xyz("Original vertex coordinates",p)
    sign=g.math("Effective turn sign","SIGN",i["angle"])
    depth=g.math("Effective depth","SUBTRACT",y,g.math("Signed Curve Depth","MULTIPLY",sign,i["depth"]))
    shifted=g.vector_math("Apply cross-section displacement","ADD",base,vscale(g,"Depth times section basis",basis,depth))
    xx,yy,_=g.xyz("Deformed planar coordinates",shifted)
    outpos=g.combine("Preserve source height",xx,yy,z)
    prepared=i["geo"]
    if OPT21_DEFORM_CAPTURE:
        cap=g.node("Compute deformed positions once","GeometryNodeCaptureAttribute",domain="POINT")
        cap.capture_items.clear()
        cap.capture_items.new("VECTOR","Deformed position")
        g.wire(cap,Geometry=prepared,Deformed_position=outpos)
        prepared=g.output(cap);outpos=g.output(cap,"Deformed position")
    finite=g.compare("Finite represented output","LESS_EQUAL",point_stat(g,"Max output magnitude",prepared,vlength(g,"Output length",outpos)),3.402823e38)
    valid=and_all(g,"Valid input and evaluated positions",i["valid"],g.compare("At least two sections","GREATER_EQUAL",g.output(size,"Point Count"),2,"INT"),finite)
    out=g.set_position("Deform only sliced mesh positions",prepared,outpos)
    g.put(g.ins(o,"mesh"),empty_when(g,"Only defined deformation",valid,out));g.put(g.ins(o,"deform_valid"),valid)
    return g


def build_cut_plan(bpy):
    """D07 candidate for one prepared island with validated D06/D09 tables.
    Mandatory source knots + guide stations, no independent sampling grid.
    Exact duplicates combine roles. Distinct near mandatory coordinates are
    rejected rather than silently changing the deformation function.
    Supports and the general joint Manual/Snap solution remain out of scope.
    """
    g,i,o=stage(bpy,"D07 Ordered source cut plan",
        (("stations","Mapped guide stations","GEO"),("knots","Paired mapping knots","GEO"),
         ("sections","Reference section table","GEO"),("valid_in","Validated input","BOOL"),
         ("min_x","Actual island minimum X","FLOAT"),("max_x","Actual island maximum X","FLOAT"),("optimize","Optimize Cuts","BOOL")),
        (("plan","Ordered cut plan","GEO"),("valid","Cut plan valid","BOOL")))
    def count(key,geo):
        node=g.node(key,"GeometryNodeAttributeDomainSize",component="MESH");g.wire(node,Geometry=geo);return g.output(node,"Point Count")
    def not_(key,v):return g.boolean(key,"NOT",v)
    def or_(key,a,b):return g.boolean(key,"OR",a,b)
    stations=i["stations"];knots=i["knots"];sections=i["sections"]
    idx=g.output(g.node("Point index","GeometryNodeInputIndex"),"Index")
    x=read_point(g,"Stored source X",MAP_X,"FLOAT")
    s=read_point(g,"Stored reference S",MAP_S,"FLOAT")
    tags=read_point(g,"Guide semantic tags",GUIDE_TAG,"INT")
    roles=read_point(g,"Mapping semantic roles",MAP_ROLE,"INT")
    n=count("Mapped guide count",stations);nk=count("Mapping knot count",knots)
    last=g.math("Last guide point","SUBTRACT",n,1.)
    prev=g.math("Previous guide index","SUBTRACT",idx,1.)
    nxt=g.math("Next guide index","ADD",idx,1.)
    ds0=g.math("Previous reference step","SUBTRACT",s,sample_point(g,"Previous guide S",stations,s,prev,"FLOAT"))
    ds1=g.math("Next reference step","SUBTRACT",sample_point(g,"Next guide S",stations,s,nxt,"FLOAT"),s)
    P=read_point(g,"Section reference position",SECTION_P,"FLOAT_VECTOR")
    M=read_point(g,"Section basis",SECTION_M,"FLOAT_VECTOR")
    def unchanged(key,val):
        p0=sample_point(g,key+" previous",sections,val,prev,"FLOAT_VECTOR")
        p=sample_point(g,key+" current",sections,val,idx,"FLOAT_VECTOR")
        p1=sample_point(g,key+" next",sections,val,nxt,"FLOAT_VECTOR")
        left=vscale(g,key+" left weighted delta",g.vector_math(key+" left delta","SUBTRACT",p,p0),ds1)
        right=vscale(g,key+" right weighted delta",g.vector_math(key+" right delta","SUBTRACT",p1,p),ds0)
        # No new tolerance: prune only represented exactly equal cross products.
        equality=g.vector_math(key+" represented difference","SUBTRACT",left,right)
        ex,ey,ez=g.xyz(key+" difference components",equality)
        return and_all(g,key+" unchanged",*[g.compare(key+" exact "+k,"EQUAL",v,0.) for k,v in zip("XYZ",(ex,ey,ez))])
    redundant=and_all(g,"Proven redundant basic subdivision",i["optimize"],
        g.compare("Has preceding station","GREATER_THAN",idx,0,"INT"),g.compare("Has next station","LESS_THAN",idx,last,"INT"),
        g.compare("No semantic guide role","EQUAL",tags,0,"INT"),
        g.compare("Previous S step positive","GREATER_THAN",ds0,0.),g.compare("Next S step positive","GREATER_THAN",ds1,0.),
        unchanged("Position slope",P),unchanged("Basis slope",M))
    # Any mapping discontinuity is retained separately in the knot table.
    # Only basic subdivisions with unchanged P(S) and M(S) are removed.
    rows=store_point(g,"Initialize guide row mapping role",stations,MAP_ROLE,"INT",0)
    rows=g.delete("Optimize proved redundant subdivisions",rows,"POINT","ALL",redundant)
    krows=store_point(g,"Initialize knot row guide role",knots,GUIDE_TAG,"INT",0)
    joined=g.join("Union mapped guide and mandatory knots",rows,krows)
    joined=g.set_position("Canonical source cut positions",joined,g.combine("Source X only",x,0.))
    inside=and_all(g,"Strict actual occupied island interior",g.compare("After true minimum","GREATER_THAN",x,i["min_x"]),
        g.compare("Before true maximum","LESS_THAN",x,i["max_x"]))
    interior=g.delete("No cuts outside or at actual endpoints",joined,"POINT","ALL",not_("Not interior",inside))
    sort=g.node("Sort by source X","GeometryNodeSortElements",domain="POINT")
    g.wire(sort,Geometry=interior,Sort_Weight=x)
    ordered=g.output(sort);nc=count("Sorted candidate count",ordered)
    olast=g.math("Last sorted row","SUBTRACT",nc,1.)
    xp=sample_point(g,"Sorted previous X",ordered,x,prev,"FLOAT")
    xn=sample_point(g,"Sorted next X",ordered,x,nxt,"FLOAT")
    has_prev=g.compare("Has previous sorted row","GREATER_THAN",idx,0,"INT")
    has_next=g.compare("Has next sorted row","LESS_THAN",idx,olast,"INT")
    equal_prev=and_all(g,"Duplicate preceding X",has_prev,g.compare("Same previous coordinate","EQUAL",x,xp))
    equal_next=and_all(g,"Duplicate following X",has_next,g.compare("Same next coordinate","EQUAL",x,xn))
    next_tags=sample_point(g,"Next guide tag",ordered,tags,nxt,"INT")
    next_roles=sample_point(g,"Next mapping tag",ordered,roles,nxt,"INT")
    next_s=sample_point(g,"Next target S",ordered,s,nxt,"FLOAT")
    # Exactly one guide row and one mapping row at a coincident coordinate.
    this_knot=g.compare("Current is knot","NOT_EQUAL",roles,0,"INT")
    next_knot=g.compare("Next is knot","NOT_EQUAL",next_roles,0,"INT")
    duplicate_ok=and_all(g,"Coincident rows agree",g.boolean("Different row classes","XOR",this_knot,next_knot),
                      g.compare("Same represented target coordinate","EQUAL",s,next_s))
    bad_pair=and_all(g,"Conflicting duplicate pair",equal_next,not_("Pair not proven coincident",duplicate_ok))
    triple=and_all(g,"More than two equal rows",equal_prev,equal_next)
    gap=g.math("Sorted next X gap","SUBTRACT",xn,x)
    near_distinct=and_all(g,"Distinct near coordinates",has_next,g.compare("Strict positive gap","GREATER_THAN",gap,0.),
        g.compare("Within guide dedup tolerance","LESS_EQUAL",gap,EPS_GUIDE))
    conflict=or_("Any conflicting coordinates",or_("Duplicates invalid",bad_pair,triple),near_distinct)
    bad=point_stat(g,"Any conflict on actual cut rows",ordered,g.switch("Conflict flag","FLOAT",conflict,0.,1.))
    # Only equal coordinates with equal S are combined. Preserve both role
    # bitsets (the two classes have disjoint namespaces).
    t=g.math("Union guide tags","ADD",tags,g.switch("Take following guide role","INT",equal_next,0,next_tags))
    r=g.math("Union mapping roles","ADD",roles,g.switch("Take following mapping role","INT",equal_next,0,next_roles))
    merged=store_point(g,"Capture combined guide tags",ordered,GUIDE_TAG,"INT",t)
    merged=store_point(g,"Capture combined mapping tags",merged,MAP_ROLE,"INT",r)
    plan=g.delete("Drop duplicate trailing row",merged,"POINT","ALL",equal_prev)
    matched_s=g.compare("Section corresponds to mapped station","EQUAL",s,sample_point(g,"Paired section S",sections,s,idx,"FLOAT"))
    mismatches=point_stat(g,"Any mismatched reference S",stations,g.switch("Mismatch indicator","FLOAT",matched_s,1.,0.))
    valid=and_all(g,"Valid ordered plan",i["valid_in"],g.compare("At least two stations","GREATER_EQUAL",n,2,"INT"),
        g.compare("Section and station counts agree","EQUAL",count("Section count",sections),n,"INT"),
        g.compare("At least two map knots","GREATER_EQUAL",nk,2,"INT"),
        g.compare("Section correspondence verified","EQUAL",mismatches,0.),
        g.compare("Actual interval nonnegative","GREATER_EQUAL",i["max_x"],i["min_x"]),
        g.compare("No unresolved dedup conflicts","EQUAL",bad,0.))
    g.put(g.ins(o,"plan"),empty_when(g,"Only valid cut plan",valid,plan))
    g.put(g.ins(o,"valid"),valid)
    return g


SUPPORT_ROLE="Z_Bend_SupportRole"


def build_support_stations(bpy,paired):
    """D10/Follow Profile: immutable After-Margins shoulder gap coordinates.
    Gap inheritance is decoded upstream. Zero effective gap emits no new cut.
    The inverse of the ONE validated paired map is used; no re-snap.
    This table also provides S for later Planar support work.
    """
    g,i,o=stage(bpy,"D10 Support reference stations",
        (("guide","After-Margins guide","GEO"),("guide_valid","Guide valid","BOOL"),
         ("knots","Paired mapping knots","GEO"),("mapping_valid","Mapping valid","BOOL"),
         ("start","Support Start","BOOL"),("end","Support End","BOOL"),
         ("g0","Start gap request","FLOAT"),("g1","End gap request","FLOAT")),
        (("rows","Active positive gap rows","GEO"),("valid","Support stations valid","BOOL"),
         ("g0_out","Effective Start gap","FLOAT"),("g1_out","Effective End gap","FLOAT"),
         ("clamp0","Start gap clamped","BOOL"),("clamp1","End gap clamped","BOOL")))
    s=read_point(g,"Immutable guide reference S",MAP_S,"FLOAT")
    tags=read_point(g,"Immutable guide semantic tags",GUIDE_TAG,"INT")
    A=point_stat(g,"Actual bend start",i["guide"],s,tag_flag(g,"A role",tags,TAG_A))
    B=point_stat(g,"Actual bend end",i["guide"],s,tag_flag(g,"B role",tags,TAG_B))
    L=point_stat(g,"Actual guide end",i["guide"],s)
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    C=sub("Actual end shoulder length",L,B)
    gaps=[];flags=[];enabled=[];checks=[]
    for key,side,raw,upper in (("Start",i["start"],i["g0"],A),("End",i["end"],i["g1"],C)):
        clamped=g.math(key+" upper bound","MINIMUM",upper,g.math(key+" lower bound","MAXIMUM",0.,raw))
        effective=g.switch(key+" inactive gap","FLOAT",side,0.,clamped)
        gaps.append(effective)
        flags.append(and_all(g,key+" clamp diagnostic",side,g.compare(key+" request changed","NOT_EQUAL",raw,effective)))
        enabled.append(and_all(g,key+" positive enabled gap",side,g.compare(key+" positive gap","GREATER_THAN",effective,0.)))
        finite=g.compare(key+" finite request","LESS_EQUAL",g.math(key+" request magnitude","ABSOLUTE",raw),3.402823e38)
        checks.append(g.boolean(key+" inactive or finite","OR",g.boolean(key+" inactive","NOT",side),finite))
    t0=g.switch("Start exact endpoint","FLOAT",eq("Start reaches guide start",gaps[0],A),
               sub("Start gap from bend",A,gaps[0]),0.)
    t1=g.switch("End exact endpoint","FLOAT",eq("End reaches guide end",gaps[1],C),
               add("End gap from bend",B,gaps[1]),L)
    line=g.node("Two possible support rows","GeometryNodeMeshLine");g.wire(line,Count=2)
    idx=g.output(g.node("Support row index","GeometryNodeInputIndex"),"Index")
    end=g.compare("End row","EQUAL",idx,1,"INT")
    target=g.switch("Support reference S","FLOAT",end,t0,t1)
    keep=g.switch("Support row active","BOOLEAN",end,*enabled)
    role=g.switch("Support role bit","INT",end,1,2)
    rows=store_point(g,"Store support target",g.output(line,"Mesh"),MAP_S,"FLOAT",target)
    rows=store_point(g,"Store support bit",rows,SUPPORT_ROLE,"INT",role)
    rows=g.delete("Remove inactive or zero gap",rows,"POINT","ALL",g.boolean("Inactive support row","NOT",keep))
    ss=read_point(g,"Stored support reference",MAP_S,"FLOAT")
    inv=g.call("Inverse unchanged paired solution",paired,knots=i["knots"],x=ss,inverse=True)["value"]
    rows=store_point(g,"Store support source",rows,MAP_X,"FLOAT",inv)
    x=read_point(g,"Stored support X",MAP_X,"FLOAT")
    rows=g.set_position("Support source positions",rows,g.combine("Source X",x,0.))
    valid=and_all(g,"Valid support station table",i["guide_valid"],i["mapping_valid"],*checks,
        g.compare("Guide A nonnegative","GREATER_EQUAL",A,0.),g.compare("Guide B after A","GREATER_EQUAL",B,A),
        g.compare("Guide end after B","GREATER_EQUAL",L,B),g.compare("Finite guide length","LESS_EQUAL",L,3.402823e38),
        g.compare("Finite support source rows","LESS_EQUAL",point_stat(g,"Max support X magnitude",rows,g.math("Support X magnitude","ABSOLUTE",x)),3.402823e38))
    for key,value in (("rows",empty_when(g,"Only valid support rows",valid,rows)),("valid",valid),
        ("g0_out",gaps[0]),("g1_out",gaps[1]),("clamp0",flags[0]),("clamp1",flags[1])):
        g.put(g.ins(o,key),value)
    return g


SUPPORT_P="Z_Bend_SupportP"
SUPPORT_N="Z_Bend_SupportN"


def build_planar_support_rows(bpy):
    """Convert the same selected support reference S to a world-space
    (canonical bend space, pre-Invert) plane. No source mesh changes here.
    Positive gap guarantees a corresponding nonzero reference shoulder.
    """
    g,i,o=stage(bpy,"D10 Planar support plane records",
        (("guide","After-Margins guide","GEO"),("rows","Positive gap support rows","GEO"),("valid_in","Validated support input","BOOL")),
        (("planes","Planar support records","GEO"),("valid","Plane records valid","BOOL")))
    guide=i["guide"];rows=i["rows"]
    tags=read_point(g,"Guide semantic roles",GUIDE_TAG,"INT")
    S=read_point(g,"Guide reference S",MAP_S,"FLOAT")
    idx=g.output(g.node("Guide point index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Guide point positions","GeometryNodeInputPosition"),"Position")
    size=g.node("Guide point count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=guide)
    last=g.math("Last guide index","SUBTRACT",g.output(size,"Point Count"),1.)
    Ja=point_stat(g,"Bend start index",guide,idx,tag_flag(g,"Bend start role",tags,TAG_A))
    Jb=point_stat(g,"Bend end index",guide,idx,tag_flag(g,"Bend end role",tags,TAG_B))
    def smp(key,attr,j,kind):return sample_point(g,key,guide,attr,j,kind)
    ps=smp("Reference start",pos,0,"FLOAT_VECTOR");pa=smp("Reference A",pos,Ja,"FLOAT_VECTOR")
    pb=smp("Reference B",pos,Jb,"FLOAT_VECTOR");pe=smp("Reference end",pos,last,"FLOAT_VECTOR")
    A=smp("Start shoulder end S",S,Ja,"FLOAT");B=smp("End shoulder begin S",S,Jb,"FLOAT");L=smp("Guide end S",S,last,"FLOAT")
    t=read_point(g,"Support reference S",MAP_S,"FLOAT");role=read_point(g,"Support side",SUPPORT_ROLE,"INT")
    end=g.compare("End support row","EQUAL",role,2,"INT")
    p0=g.switch("Shoulder origin","VECTOR",end,ps,pb);p1=g.switch("Shoulder destination","VECTOR",end,pa,pe)
    lo=g.switch("Shoulder starting metric","FLOAT",end,0.,B);hi=g.switch("Shoulder ending metric","FLOAT",end,A,L)
    ds=g.math("Actual shoulder span","SUBTRACT",hi,lo)
    span_ok=g.compare("Positive active shoulder metric","GREATER_THAN",ds,0.)
    safe=g.switch("Safe nonzero shoulder metric","FLOAT",span_ok,1.,ds)
    frac=g.math("Support shoulder fraction","DIVIDE",g.math("From shoulder start","SUBTRACT",t,lo),safe)
    delta=g.vector_math("Actual shoulder direction","SUBTRACT",p1,p0)
    ln=vlength(g,"Actual shoulder length",delta)
    n=g.node("Normalize actual shoulder","ShaderNodeVectorMath",operation="NORMALIZE");g.put(n.inputs[0],delta)
    direction=g.output(n,"Vector")
    point=g.vector_math("Reference support plane point","ADD",p0,vscale(g,"Shoulder fraction distance",delta,frac))
    point=g.switch("Exact support at shoulder start","VECTOR",g.compare("At lower endpoint","EQUAL",t,lo),point,p0)
    point=g.switch("Exact support at shoulder end","VECTOR",g.compare("At upper endpoint","EQUAL",t,hi),point,p1)
    eligible=and_all(g,"Represented actual shoulder plane",span_ok,g.compare("Actual shoulder direction nonzero","GREATER_THAN",ln,0.),
        g.compare("Finite shoulder length","LESS_EQUAL",ln,3.402823e38),
        g.compare("Support within shoulder start","GREATER_EQUAL",t,lo),
        g.compare("Support within shoulder end","LESS_EQUAL",t,hi))
    bad=point_stat(g,"Any invalid active plane",rows,g.switch("Invalid plane flag","FLOAT",eligible,1.,0.))
    valid=and_all(g,"Valid Planar support table",i["valid_in"],g.compare("No invalid row","EQUAL",bad,0.))
    planes=store_point(g,"Capture actual plane point",rows,SUPPORT_P,"FLOAT_VECTOR",point)
    planes=store_point(g,"Capture actual plane normal",planes,SUPPORT_N,"FLOAT_VECTOR",direction)
    planes=g.set_position("Reference support positions",planes,read_point(g,"Stored plane point",SUPPORT_P,"FLOAT_VECTOR"))
    g.put(g.ins(o,"planes"),empty_when(g,"Defined planes",valid,planes));g.put(g.ins(o,"valid"),valid)
    return g


def build_planar_support_repeat(bpy,cut, *, birth=None, cleanup=None):
    """Exactly the existing D08 partition/merge routine in Planar mode.
    Caller preserves original island identity before pre-cutting/deformation.
    Cut the polygons themselves so a support adds only the plane intersection.
    A failed partition is reported by the public output.
    No-op only if the physical plane does not strictly cross a single face.
    """
    experimental=birth is not None and cleanup is not None
    fields=(("geo","Deformed original island","GEO"),("planes","Validated reference planes","GEO"),("valid_in","Valid input","BOOL"))
    if experimental:fields+=(("cleanup","Cleanup Cut Vertices","BOOL"),)
    g,i,o=stage(bpy,"D10 Planar cuts one original island",fields,
        (("mesh","Planar support mesh","GEO"),("valid","Support valid","BOOL")))
    size=g.node("Planar support row count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=i["planes"])
    count=g.output(size,"Point Count")
    valid=and_all(g,"Validated at most two supports",i["valid_in"],g.compare("No extra support rows","LESS_EQUAL",count,2,"INT"))
    count=g.switch("No iteration of invalid input","INT",valid,0,count)
    initial=i["geo"]
    if experimental:
        marked=store_point(g,"Mark pre-support bend point origins",initial,SUPPORT_BIRTH,"INT",0)
        marked=store_point(g,"Initial support birth station",marked,SUPPORT_BIRTH_X,"FLOAT",0.)
        marked=cleanup_store(g,"Mark all pre-support edges as pre-cut",marked,"EDGE","INT",EDGE_BIRTH,0)
        initial=g.switch("Only mark support point origins if requested","GEOMETRY",i["cleanup"],initial,marked)
    ri,ro,previous=repeat_geo(g,"Apply requested shoulder planes",count,initial)
    ro.repeat_items.new("BOOLEAN","AllCutsValid")
    g.wire(ri,AllCutsValid=valid)
    idx=g.output(ri,"Iteration")
    p=sample_point(g,"Plane reference point",i["planes"],read_point(g,"Stored support point",SUPPORT_P,"FLOAT_VECTOR"),idx,"FLOAT_VECTOR")
    n=sample_point(g,"Plane unit tangent normal",i["planes"],read_point(g,"Stored support normal",SUPPORT_N,"FLOAT_VECTOR"),idx,"FLOAT_VECTOR")
    pos=g.output(g.node("Deformed vertex position","GeometryNodeInputPosition"),"Position")
    signed=vdot(g,"Signed distance",g.vector_math("Relative to plane","SUBTRACT",pos,p),n)
    # Face Of Corner provides original grouping for an exact corner-side test:
    # a nondegenerate polygon crosses iff at least one corner is on each side.
    corner=g.output(g.node("Current corner index","GeometryNodeInputIndex"),"Index")
    f=g.node("Face of current corner","GeometryNodeFaceOfCorner");g.wire(f,Corner_Index=corner)
    face=g.output(f,"Face Index")
    def count_side(key,op):
        n=g.node(key,"GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
        threshold=-EPS_MERGE if op=="LESS_THAN" else EPS_MERGE
        g.wire(n,Value=g.compare(key+" signed side",op,signed,threshold),Group_ID=face)
        return g.compare(key+" has corners","GREATER_THAN",g.output(n,"Total"),0,"INT")
    crosses=and_all(g,"Face contains both sides",count_side("Before plane","LESS_THAN"),count_side("After plane","GREATER_THAN"))
    stat=g.node("Any crossed face corners","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="CORNER")
    g.wire(stat,Geometry=previous,Attribute=g.switch("Face crosses as float","FLOAT",crosses,0.,1.))
    needed=g.compare("Actual crossing exists","GREATER_THAN",g.output(stat,"Max"),0.)
    direct=g.call("Cut polygons on support plane",cut,geo=previous,p=p,n=n)
    # The support plane is vertical in working space. Lifting a folded ribbon
    # along Z by its pre-bend longitudinal coordinate leaves all signed distances
    # and edge intersection fractions unchanged. Restore D09's original height
    # from the corner reference after the same FLOAT cut.
    reference=g.node("Pre-bend corner positions","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR")
    g.wire(reference,Name=TRI_SOURCE)
    source_x,_,source_z=g.xyz("Reference coordinates",g.output(reference,"Attribute"))
    lift=g.node("Unfold for support cut","GeometryNodeSetPosition")
    g.wire(lift,Geometry=previous,Offset=g.combine("Vertical lift",0.,0.,source_x))
    unfolded=g.call("Cut unfolded polygons",cut,geo=g.output(lift),p=p,n=n)
    xx,yy,_=g.xyz("Support cut coordinates",pos)
    restored=g.set_position("Restore physical height",unfolded["cut"],g.combine("Physical position",xx,yy,source_z))
    has_ref=point_stat(g,"Has reference on this island",previous,g.output(reference,"Exists"),output="Min")
    chart_ok=and_all(g,"Valid unfolded partition",g.compare("Has pre-bend positions","GREATER_THAN",has_ref,.5),unfolded["valid"])
    mesh=g.switch("Keep valid physical partition","GEOMETRY",direct["valid"],restored,direct["cut"])
    cut_ok=g.switch("Polygon partition valid","BOOLEAN",direct["valid"],chart_ok,True)
    if experimental:
        born=g.call("Mark actual post-restoration support point and edge birth",birth,mesh=mesh,prior=previous,
                    step=g.math("One-based support step","ADD",idx,1.),station=idx,p=p,n=n)["mesh_out"]
        clean=g.call("Selective support cut dissolve",cleanup,geo=born,reference=previous,p=p,n=n)["mesh"]
        mesh=g.switch("Cleanup support intersections only if enabled","GEOMETRY",i["cleanup"],mesh,clean)
    nxt=g.switch("Only cut an actual crossing","GEOMETRY",needed,previous,mesh)
    step_ok=g.switch("No crossing or complete cut","BOOLEAN",needed,True,cut_ok)
    passed=and_all(g,"Keep earlier Planar failure sticky",g.output(ri,"AllCutsValid"),step_ok)
    g.wire(ro,Geometry=empty_when(g,"No geometry after failed Planar partition",passed,nxt),AllCutsValid=passed)
    passed=g.output(ro,"AllCutsValid")
    output=g.output(ro,"Geometry")
    if experimental:output=g.switch("No supports preserves exact bend","GEOMETRY",g.compare("Has support rows","GREATER_THAN",count,0,"INT"),i["geo"],output)
    g.put(g.ins(o,"mesh"),empty_when(g,"Only valid support result",passed,output))
    g.put(g.ins(o,"valid"),passed)
    return g


def build_follow_cut_union(bpy):
    """Merge active support rows with the already validated base cut plan.
    R85 uses ordered adjacent coordinates, EPS_GUIDE, not EPS_MERGE.
    One canonical retained base row has priority over support rows in an
    adjacent cluster. Never replace two distinct retained base boundaries.
    In a support-only cluster retain the first ordered support coordinate.
    Support bits are disjoint and collected on the retained row.
    """
    g,i,o=stage(bpy,"D07 Follow Profile cut union",
        (("base_plan","Validated base cut plan","GEO"),("base_valid","Base valid","BOOL"),
         ("rows","Support station rows","GEO"),("support_valid","Supports valid","BOOL"),
         ("min_x","Actual minimum X","FLOAT"),("max_x","Actual maximum X","FLOAT")),
        (("plan","Combined ordered cut plan","GEO"),("valid","Combined plan valid","BOOL")))
    base=store_point(g,"Zero support bits on base",i["base_plan"],SUPPORT_ROLE,"INT",0)
    rows=store_point(g,"No mapping role on support",i["rows"],MAP_ROLE,"INT",0)
    rows=store_point(g,"No guide role on support",rows,GUIDE_TAG,"INT",0)
    x=read_point(g,"Row source X",MAP_X,"FLOAT")
    roles=read_point(g,"Support role bits",SUPPORT_ROLE,"INT")
    inside=and_all(g,"Actual island interior",
        g.compare("After actual minimum","GREATER_THAN",x,i["min_x"]),
        g.compare("Before actual maximum","LESS_THAN",x,i["max_x"]))
    rows=g.delete("Ignore supports outside island",rows,"POINT","ALL",g.boolean("Not interior","NOT",inside))
    merged=g.join("Union base and support rows",base,rows)
    merged=g.set_position("Canonical row source positions",merged,g.combine("Source X only",x,0.))
    sort=g.node("Sort all cut records by X","GeometryNodeSortElements",domain="POINT");g.wire(sort,Geometry=merged,Sort_Weight=x)
    ordered=g.output(sort)
    idx=g.output(g.node("Sorted row index","GeometryNodeInputIndex"),"Index")
    prev=g.math("Previous row index","SUBTRACT",idx,1.)
    xp=sample_point(g,"Previous sorted X",ordered,x,prev,"FLOAT")
    is_first=g.compare("First row","EQUAL",idx,0,"INT")
    gap=g.math("Previous adjacent gap","SUBTRACT",x,xp)
    start=g.boolean("New adjacent cluster","OR",is_first,g.compare("Gap above dedup EPS","GREATER_THAN",gap,EPS_GUIDE))
    def accumulate(key,val,group,output):
        n=g.node(key,"GeometryNodeAccumulateField",data_type="INT",domain="POINT")
        g.wire(n,Value=val,Group_ID=group)
        return g.output(n,output)
    group=accumulate("Adjacent cluster IDs",start,0,"Leading")
    base_row=g.compare("Retained base row","EQUAL",roles,0,"INT")
    base_count=accumulate("Base boundaries in cluster",base_row,group,"Total")
    first_in_group=g.compare("First row in cluster","EQUAL",accumulate("Rows in cluster",1,group,"Leading"),1,"INT")
    has_base=g.compare("Cluster contains base","GREATER_THAN",base_count,0,"INT")
    keep=g.switch("Keep original base or first support","BOOLEAN",has_base,first_in_group,base_row)
    conflict=g.compare("Multiple base boundaries","GREATER_THAN",base_count,1,"INT")
    bad=point_stat(g,"Any unresolved boundary conflict",ordered,g.switch("Conflict indicator","FLOAT",conflict,0.,1.))
    bits=accumulate("Support role union",roles,group,"Total")
    combined=store_point(g,"Capture canonical row before bit union",ordered,"Z_Bend_InternalSupportKeep","BOOLEAN",keep)
    combined=store_point(g,"Capture all cluster support bits",combined,SUPPORT_ROLE,"INT",bits)
    retained=read_point(g,"Read captured canonical row","Z_Bend_InternalSupportKeep","BOOLEAN")
    combined=g.delete("Remove noncanonical cut rows",combined,"POINT","ALL",g.boolean("Not canonical row","NOT",retained))
    clean=g.node("Remove temporary plan bit","GeometryNodeRemoveAttribute")
    g.wire(clean,Geometry=combined,Name="Z_Bend_InternalSupportKeep");combined=g.output(clean)
    valid=and_all(g,"Valid support-augmented plan",i["base_valid"],i["support_valid"],
        g.compare("No multi-base conflict","EQUAL",bad,0.))
    g.put(g.ins(o,"plan"),empty_when(g,"Only valid augmented plan",valid,combined))
    g.put(g.ins(o,"valid"),valid)
    return g


def build_follow_cut_plan(bpy,base,union):
    fields=(("stations","Mapped guide stations","GEO"),("knots","Paired mapping knots","GEO"),
        ("sections","Reference section table","GEO"),("valid_in","Validated input","BOOL"),
        ("min_x","Actual island minimum X","FLOAT"),("max_x","Actual island maximum X","FLOAT"),("optimize","Optimize Cuts","BOOL"))
    g,i,o=stage(bpy,"D07 Ordered Follow Profile plan",fields+(
        ("support_rows","Support rows","GEO"),("support_valid","Support valid","BOOL")),
        (("plan","Ordered cut plan","GEO"),("valid","Cut plan valid","BOOL")))
    r=g.call("Base mandatory and basic cut plan",base,**{k:i[k] for k,_,_ in fields})
    f=g.call("Union Follow Profile cuts",union,base_plan=r["plan"],base_valid=r["valid"],rows=i["support_rows"],
        support_valid=i["support_valid"],min_x=i["min_x"],max_x=i["max_x"])
    for key in ("plan","valid"):g.put(g.ins(o,key),f[key])
    return g


def build_finalized_flat_candidate(bpy,plan, *, follow=False, transit=None):
    """D07 full represented native row union and its one-to-one preview wire.

    Uses the actual same cut-planning kernel over the entire finite range,
    not a sampled independent grid. Finalize once before island filtering
    (R05/85 A); local boundary placement must not change canonical rows.
    """
    fields=(("stations","Immutable mapped guide","GEO"),("knots","Paired mapping knots","GEO"),
        ("sections","Reference section table","GEO"),("valid_in","Validated input","BOOL"),("optimize","Optimize Cuts","BOOL"))
    if follow:fields+=(("support_rows","Follow Profile rows","GEO"),("support_valid","Support rows valid","BOOL"))
    g,i,o=stage(bpy,"D07 Full-domain finalized Flat Guide candidate",fields,
        (("rows","Canonical complete row table","GEO"),("wire","Actual final Flat Guide wire","GEO"),("valid","Full row table valid","BOOL")))
    result=g.call("Actual D07 full-domain canonical union",plan,min_x=-3.402823e38,max_x=3.402823e38,
        **{k:i[k] for k,_,_ in fields})
    rows=result["plan"]
    size=g.node("Count canonical rows","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=rows);count=g.output(size,"Point Count")
    # D07 supplies sorted unique source positions and exact role data.
    # Audit the strict order rather than trusting the native sort by itself.
    idx=g.output(g.node("Canonical row index","GeometryNodeInputIndex"),"Index")
    x=read_point(g,"Actual canonical source X",MAP_X,"FLOAT")
    previous=sample_point(g,"Previous actual row X",rows,x,g.math("Previous row index","SUBTRACT",idx,1.),"FLOAT")
    ordered=g.boolean("First row or increasing source coordinate","OR",
        g.compare("First row","EQUAL",idx,0,"INT"),g.compare("Strict order","GREATER_THAN",x,previous))
    contradiction=point_stat(g,"Any unordered source row",rows,g.switch("Order failure indicator","FLOAT",ordered,1.,0.))
    valid=and_all(g,"Defined full-domain row table",result["valid"],
        g.compare("At least two distinct source stations","GREATER_EQUAL",count,2,"INT"),
        g.compare("No ordering contradiction","EQUAL",contradiction,0.))
    line=g.node("One vertex per actual canonical row","GeometryNodeMeshLine")
    g.wire(line,Count=count)
    P=g.output(g.node("Actual canonical row position","GeometryNodeInputPosition"),"Position")
    wire=g.set_position("Exact canonical source coordinates",g.output(line,"Mesh"),
        sample_point(g,"Read ordered row position verbatim",rows,P,idx,"FLOAT_VECTOR"))
    # Copy only documented INTERNAL guide data, not user geometry/UV/materials.
    attrs=[(MAP_X,"FLOAT"),(MAP_S,"FLOAT"),(MAP_ROLE,"INT"),(GUIDE_TAG,"INT")]
    if follow:attrs.append((SUPPORT_ROLE,"INT"))
    for attr,kind in attrs:
        value=sample_point(g,"Read actual row "+attr,rows,read_point(g,"Row field "+attr,attr,kind),idx,kind)
        wire=store_point(g,"Guide row metadata "+attr,wire,attr,kind,value)
    if transit:
        # The canonical table stays nominal. The guide preview displays
        # the physical intersection of each plane with the flat guide.
        actual=g.call("Physical flat guide",transit,table=i["sections"],x=x,y=0.)["source"]
        wire=g.set_position("Physical source positions",wire,g.combine("Guide axis",actual,0.))
        wire=store_point(g,"Physical X metadata",wire,MAP_X,"FLOAT",actual)
    g.put(g.ins(o,"rows"),empty_when(g,"Valid complete rows only",valid,rows))
    g.put(g.ins(o,"wire"),empty_when(g,"Valid complete wire only",valid,wire))
    g.put(g.ins(o,"valid"),valid)
    return g


def build_finalized_plan_filter(bpy):
    """Filter already-finalized rows for one original island; no recompute."""
    g,i,o=stage(bpy,"D07 Filter finalized rows for original island",
        (("rows","Validated full-domain rows","GEO"),("valid_in","Valid full-domain table","BOOL"),
         ("min_x","Actual island minimum X","FLOAT"),("max_x","Actual island maximum X","FLOAT")),
        (("plan","Ordered actual island cuts","GEO"),("valid","Filtered plan valid","BOOL")))
    x=read_point(g,"Canonical row X",MAP_X,"FLOAT")
    interior=and_all(g,"Strict original island interior",g.compare("Above island lower","GREATER_THAN",x,i["min_x"]),
        g.compare("Below island upper","LESS_THAN",x,i["max_x"]))
    plan=g.delete("No cuts at or outside actual island ends",i["rows"],"POINT","ALL",g.boolean("Exclude exterior row","NOT",interior))
    valid=and_all(g,"Defined island interval",i["valid_in"],g.compare("Ordered actual bounds","LESS_EQUAL",i["min_x"],i["max_x"]))
    g.put(g.ins(o,"plan"),empty_when(g,"Valid filtered plan only",valid,plan))
    g.put(g.ins(o,"valid"),valid)
    return g


TRI_SOURCE = "Z_Bend_SourcePosition"
TRI_PLAN = "Z_Bend_TrianglePlan"


def capture_triangle_source(g,geo):
    """D11 per-corner prepared position immediately before deformation.
    D08 generated vertices have actual prepared coordinates; D10 must
    interpolate these corner references along its final-space cut edges.
    """
    pos=g.output(g.node("Actual pre-deform position","GeometryNodeInputPosition"),"Position")
    n=g.node("Preserve D11 source corner reference","GeometryNodeStoreNamedAttribute",data_type="FLOAT_VECTOR",domain="CORNER")
    return g.output(g.wire(n,Geometry=geo,Name=TRI_SOURCE,Value=pos))


def build_local_transit(bpy,transit):
    """Q140B: place active rows and keep the remaining points at source X
    wherever the bracketing cuts allow it. The previous inverse map orders
    the physical planes only. It must not stretch the rest of the island.
    """
    g,i,o=stage(bpy,"D09 Local transit",
        (("mesh","Sliced island","GEO"),("rows","Canonical rows","GEO"),
         ("table","Transit controls","GEO"),("min","Island lower X","FLOAT"),("max","Island upper X","FLOAT")),
        (("result","Adjusted island","GEO"),))
    pos=g.output(g.node("Sliced point","GeometryNodeInputPosition"),"Position")
    x,y,z=g.xyz("Source XYZ",pos)
    q=g.call("Ordered source query",transit,table=i["table"],x=x,y=y)["nominal"]
    near=g.node("Nearest nominal section","GeometryNodeSampleNearest",domain="POINT")
    g.wire(near,Geometry=i["rows"],Sample_Position=g.combine("Section query",q,0.))
    j=g.output(near,"Index")
    attr=read_point(g,"Nominal row X",MAP_X,"FLOAT")
    def sample(key,index):return sample_point(g,key,i["rows"],attr,index,"FLOAT")
    before=g.compare("Below nearest","LESS_THAN",q,sample("Closest row X",j))
    idx=g.switch("Lower section index","INT",before,j,g.math("Preceding row","SUBTRACT",j,1.))
    a=sample("Left X",idx);b=sample("Right X",g.math("Following row","ADD",idx,1.))
    def section(key,target):
        row=g.call(key+" plane",transit,table=i["table"],x=target,y=y)
        physical=plane_x(g,key,row["source"],y,dict(tilt=row["slope"],axis_y=row["depth"]))
        dx=g.math(key+" difference","SUBTRACT",physical,target)
        active=and_all(g,key+" cut on island",
            g.compare(key+" after first","GREATER_THAN",target,i["min"]),
            g.compare(key+" before last","LESS_THAN",target,i["max"]),
            g.compare(key+" displaced","GREATER_THAN",g.math(key+" distance","ABSOLUTE",dx),EPS_MERGE))
        return physical,active
    A,left=section("Left",a);B,right=section("Right",b)
    span=g.math("Source interval","SUBTRACT",B,A)
    width=g.math("Nominal interval","SUBTRACT",b,a)
    active=and_all(g,"Valid affected interval",g.boolean("Either cut moves","OR",left,right),
        g.compare("Increasing cut positions","GREATER_THAN",span,0.),
        g.compare("Increasing targets","GREATER_THAN",width,0.),
        g.compare("In lower bound","GREATER_EQUAL",q,a),g.compare("In upper bound","LESS_EQUAL",q,b))
    # Intersect the admissible slope ranges from both ends. The closest
    # feasible value to x leaves distant vertices exactly where they were.
    # Retain a positive slope even in an unusually tight source interval.
    rate=g.math("Interval ratio","DIVIDE",width,span)
    slow=g.math("Compression bound","MINIMUM",.25,rate)
    fast=g.math("Expansion bound","MAXIMUM",4.,rate)
    dl=g.math("From left plane","MAXIMUM",0.,g.math("Left gap","SUBTRACT",x,A))
    dr=g.math("From right plane","MAXIMUM",0.,g.math("Right gap","SUBTRACT",B,x))
    def limit(key,op,dl_rate,dr_rate):
        l=g.math(key+" from left","ADD",a,g.math(key+" left delta","MULTIPLY",dl,dl_rate))
        r=g.math(key+" from right","SUBTRACT",b,g.math(key+" right delta","MULTIPLY",dr,dr_rate))
        return g.math(key+" envelope",op,l,r)
    lower=limit("Lower","MAXIMUM",slow,fast)
    upper=limit("Upper","MINIMUM",fast,slow)
    candidate=g.math("Keep closest X","MINIMUM",upper,g.math("Respect lower limit","MAXIMUM",x,lower))
    for k,dist,target in (("Left",dl,a),("Right",dr,b)):
        candidate=g.switch(k+" exact contact","FLOAT",g.compare(k+" coincident","LESS_EQUAL",dist,EPS_MERGE),candidate,target)
    xn=g.switch("Local movement only","FLOAT",active,x,candidate)
    # Ordering along X is insufficient for a thin, oblique triangle.
    # Capture the two choices once, on the source. A temporary triangulation
    # is used only to test signed area. It must never feed the output mesh.
    points=g.node("Cache local X and neighbouring X","GeometryNodeCaptureAttribute",domain="POINT")
    points.capture_items.clear()
    for label in ("Local","Neighbour"):points.capture_items.new("FLOAT",label)
    g.wire(points,Geometry=i["mesh"],Local=xn,
           Neighbour=g.switch("Keep inactive sections fixed","FLOAT",active,x,q))
    src=g.output(points)
    delta=g.math("Requested movement","SUBTRACT",g.output(points,"Local"),x)
    moving=g.compare("This island has moving cuts","GREATER_THAN",
        point_stat(g,"Largest movement",src,g.math("Absolute movement","ABSOLUTE",delta)),EPS_MERGE)
    triangles=triangulate_native(g,"Winding probe only",src,True,"BEAUTY")
    normal=g.output(g.node("Triangle normal","GeometryNodeInputNormal"),"Normal")
    area=g.output(g.node("Triangle area","GeometryNodeInputMeshFaceArea"),"Area")
    saved=g.node("Remember source triangle orientation","GeometryNodeCaptureAttribute",domain="FACE")
    saved.capture_items.clear()
    saved.capture_items.new("VECTOR","Initial normal");saved.capture_items.new("FLOAT","Initial area")
    g.wire(saved,Geometry=triangles,Initial_normal=normal,Initial_area=area)
    original=g.output(saved)
    signed=g.math("Projected triangle area","MULTIPLY",area,vdot(g,"Relative orientation",normal,g.output(saved,"Initial normal")))
    initial=g.output(saved,"Initial area")
    defined=g.compare("Has source area","GREATER_THAN",initial,EPS_MERGE**2)
    ratio=g.math("Area relative to input","DIVIDE",signed,initial)
    at_risk=and_all(g,"Oblique triangle conflict",defined,g.compare("Losing orientation","LESS_THAN",ratio,.02))
    probe=g.set_position("Test local X",original,g.combine("Local trial",g.output(points,"Local"),y,z))
    incident=g.node("Faces needing neighbours","GeometryNodeFieldOnDomain",data_type="FLOAT",domain="FACE")
    g.wire(incident,Value=at_risk)
    index=g.output(g.node("Same point index","GeometryNodeInputIndex"),"Index")
    hits=sample_point(g,"Incident conflicts",probe,g.output(incident,"Value"),index,"FLOAT")
    more=g.compare("Include neighbouring vertex","GREATER_THAN",hits,0.)
    resolved=g.switch("Share motion at conflict","FLOAT",more,g.output(points,"Local"),g.output(points,"Neighbour"))
    # Recheck shared vertices. Only X changes, hence projected area is
    # affine in the displacement. Limit any residual reversal and report it.
    check=g.set_position("Test incident correction",original,g.combine("Corrected trial",resolved,y,z))
    stat=g.node("Remaining area deficits","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    deficit=g.math("Area loss","SUBTRACT",1.,ratio)
    g.wire(stat,Geometry=check,Selection=defined,Attribute=deficit)
    worst=g.output(stat,"Max")
    limited=g.compare("Residual winding conflict","GREATER_THAN",worst,.98)
    factor=g.math("Keep positive signed area","DIVIDE",.98,worst)
    reduced=g.math("Bounded displacement","ADD",x,g.math("Scaled delta","MULTIPLY",factor,
        g.math("Neighbour displacement","SUBTRACT",resolved,x)))
    final=g.switch("Respect orientation","FLOAT",limited,resolved,reduced)
    warning=g.node("Report residual transit limit","GeometryNodeWarning",warning_type="WARNING")
    g.wire(warning,Show=g.switch("Only moving islands","BOOLEAN",moving,False,limited),
           Message="Transit reduced on this island to preserve triangle orientation. Reduce Scale or Cut Angle.")
    adjusted=g.set_position("Place affected points",src,g.combine("Local XYZ",final,y,z))
    g.put(g.ins(o,"result"),g.switch("Bypass stationary islands","GEOMETRY",moving,i["mesh"],adjusted))
    return g


def build_island_slicing(bpy,plan,repeat, *, follow=False, post=None, canonical=False, transit=None, local=None):
    """D07/D08: dispatch immutable original selected mesh islands independently.
    All islands use the same global mapping and section table. No Join weld.
    A zero-span island has an empty strict-interior cut plan, not a fallback.
    """
    fields=(("geo","Prepared selected mesh","GEO"),("stations","Mapped guide stations","GEO"),
         ("knots","Mapping knots","GEO"),("sections","Section table","GEO"),
         ("valid_in","Upstream valid","BOOL"),("optimize","Optimize Cuts","BOOL"))
    if canonical:
        # The root path receives exclusively the finalized global rows. Knots
        # and sections are forwarded only for deformation, not cut planning.
        fields=(("geo","Prepared selected mesh","GEO"),("rows","Canonical finalized cut rows","GEO"),
            ("knots","Mapping knots","GEO"),("sections","Section table","GEO"),("valid_in","Validated finalized rows","BOOL"))
    elif follow:fields+=(("support_rows","Support rows","GEO"),("support_valid","Supports valid","BOOL"))
    fields+=(("collect","Collect actual cutters","BOOL"),)
    if "cleanup" in repeat.io:fields+=(("cleanup","Cleanup Cut Vertices","BOOL"),)
    outputs=(("cut","All original sliced islands","GEO"),("valid","All plans valid","BOOL"),("cutters","All pre-bend cutters","GEO"))
    if post:
        fields+=(("planes","Post-deform planes","GEO"),("planes_valid","Planes valid","BOOL"),("angle","Angle","ANGLE"),("depth","Curve Depth","DIST"))
        outputs+=(("mesh","All original deformed islands with Planar supports","GEO"),("final_valid","Final islands valid","BOOL"),
                  ("bent","All islands before Planar cuts","GEO"),("deform_valid","All islands deformed","BOOL"))
    g,i,o=stage(bpy,"D08 D10 Original island pipeline" if post else "D08 Island dispatch with Follow Profile" if follow else "D08 Original island dispatch",fields,outputs)
    island=g.node("Original mesh island field","GeometryNodeInputMeshIsland")
    src=i["geo"]
    count=sample_point(g,"Original island count",src,g.output(island,"Island Count"),0,"INT")
    empty=g.delete("Empty original mesh accumulator",src,"POINT","ALL",True)
    ri=g.node("Original islands input","GeometryNodeRepeatInput")
    ro=g.node("Original islands output","GeometryNodeRepeatOutput")
    ri.pair_with_output(ro)
    ro.repeat_items.new("BOOLEAN","AllValid")
    ro.repeat_items.new("GEOMETRY","Cutters")
    if post:
        ro.repeat_items.new("GEOMETRY","FinalMesh")
        ro.repeat_items.new("BOOLEAN","AllFinalValid")
        ro.repeat_items.new("GEOMETRY","BentMesh")
        ro.repeat_items.new("BOOLEAN","AllDeformValid")
    g.wire(ri,Iterations=count,Geometry=empty,AllValid=i["valid_in"])
    if post:g.wire(ri,FinalMesh=empty,AllFinalValid=i["planes_valid"],BentMesh=empty,AllDeformValid=i["valid_in"])
    select=g.compare("Read index on immutable original mesh","EQUAL",g.output(island,"Island Index"),g.output(ri,"Iteration"),"INT")
    sep=g.node("Extract one original island","GeometryNodeSeparateGeometry",domain="POINT")
    g.wire(sep,Geometry=src,Selection=select)
    component=g.output(sep,"Selection")
    bounds=g.node("This island actual bounds","GeometryNodeBoundBox");g.wire(bounds,Geometry=component)
    lo,_,_=g.xyz("This island minimum X",g.output(bounds,"Min"))
    hi,_,_=g.xyz("This island maximum X",g.output(bounds,"Max"))
    if transit:
        pos=g.output(g.node("Prepared coordinates","GeometryNodeInputPosition"),"Position")
        x,y,_=g.xyz("Island filter point",pos)
        projected=g.call("Bounds along ordered cuts",transit,table=i["sections"],x=x,y=y)["nominal"]
        lo=point_stat(g,"Lowest nominal X",component,projected,output="Min")
        hi=point_stat(g,"Highest nominal X",component,projected)
    if canonical:
        p=g.call("Filter finalized rows to this original island",plan,rows=i["rows"],valid_in=i["valid_in"],min_x=lo,max_x=hi)
    else:
        # Historical isolated stage fixtures, not the generated root route.
        extra={k:i[k] for k in ("support_rows","support_valid")} if follow else {}
        p=g.call("Plan restricted to this original island",plan,stations=i["stations"],knots=i["knots"],
            sections=i["sections"],valid_in=i["valid_in"],min_x=lo,max_x=hi,optimize=i["optimize"],**extra)
    cleanup_args={"cleanup":i["cleanup"]} if "cleanup" in repeat.io else {}
    if transit:cleanup_args["table"]=i["sections"]
    sliced=g.call("Slice only this island",repeat,geo=component,plan=p["plan"],plan_valid=p["valid"],collect=i["collect"],**cleanup_args)
    cleanup_args.pop("table",None)
    island_valid=and_all(g,"Actual plan and partition checks",p["valid"],sliced["valid"])
    result=empty_when(g,"Discard invalid island output",island_valid,sliced["cut"])
    valid=g.boolean("Accumulate every island validity","AND",g.output(ri,"AllValid"),island_valid)
    joined=g.join("Accumulate without cross-island welding",g.output(ri),result)
    collected=g.join("Accumulate per-island actual cutters",g.output(ri,"Cutters"),sliced["cutters"])
    g.wire(ro,Geometry=joined,AllValid=valid,Cutters=collected)
    if post:
        paired,deform,planar_repeat=post
        pos=g.output(g.node("Sliced component vertex","GeometryNodeInputPosition"),"Position")
        x,y,z=g.xyz("Sliced source coordinate",pos)
        prepared=result
        if local:
            prepared=g.call("Local transit correction",local,mesh=result,rows=i["rows"],table=i["sections"],min=lo,max=hi)["result"]
        elif transit:
            # UV interpolation already happened on the untouched source.
            # Capture the same nominal coordinates that D11 evaluates.
            x=g.call("Restore section abscissa",transit,table=i["sections"],x=x,y=y)["nominal"]
            prepared=g.set_position("Nominal source for deformation",result,g.combine("Remapped XYZ",x,y,z))
            x=g.xyz("Reading nominal X",pos)[0]
        mapped=g.call("Forward per-original-island map",paired,knots=i["knots"],x=x,inverse=False)["value"]
        D=g.call("Actual original island deformation",deform,geo=capture_triangle_source(g,prepared),table=i["sections"],valid=island_valid,
            s=mapped,angle=i["angle"],depth=i["depth"])
        # Preserve a separate complete D09 checkpoint before optional Planar
        # cuts. A single failed support must never discard a valid bend.
        bent_size=g.node("Bent island face count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(bent_size,Geometry=D["mesh"])
        d_ok=and_all(g,"Defined nonempty deformed island",D["deform_valid"],
            g.compare("Bent island retains faces","GREATER_THAN",g.output(bent_size,"Face Count"),0,"INT"))
        bent_all=g.boolean("Accumulate all island deformation validity","AND",g.output(ri,"AllDeformValid"),d_ok)
        bent_join=g.join("Keep complete bend before Planar supports",g.output(ri,"BentMesh"),D["mesh"])
        g.wire(ro,BentMesh=bent_join,AllDeformValid=bent_all)
        post_ok=and_all(g,"All upstream island stages valid",d_ok,i["planes_valid"])
        F=g.call("Post-deform cut original island",planar_repeat,geo=D["mesh"],planes=i["planes"],valid_in=post_ok,**(cleanup_args if "cleanup" in planar_repeat.io else {}))
        final_valid=g.boolean("Accumulate original island final validity","AND",g.output(ri,"AllFinalValid"),F["valid"])
        final_join=g.join("No weld between original islands",g.output(ri,"FinalMesh"),F["mesh"])
        g.wire(ro,FinalMesh=final_join,AllFinalValid=final_valid)
        passed=and_all(g,"No partial final result",g.output(ro,"AllValid"),g.output(ro,"AllFinalValid"))
        g.put(g.ins(o,"mesh"),empty_when(g,"Only valid original islands",passed,g.output(ro,"FinalMesh")))
        g.put(g.ins(o,"final_valid"),passed)
        bend_passed=and_all(g,"All original islands deformed",g.output(ro,"AllValid"),g.output(ro,"AllDeformValid"))
        g.put(g.ins(o,"bent"),empty_when(g,"Only complete checkpoint bend",bend_passed,g.output(ro,"BentMesh")))
        g.put(g.ins(o,"deform_valid"),bend_passed)
    valid=g.output(ro,"AllValid")
    g.put(g.ins(o,"cut"),empty_when(g,"Refuse partial selected result",valid,g.output(ro)))
    g.put(g.ins(o,"valid"),valid)
    g.put(g.ins(o,"cutters"),empty_when(g,"Complete per-island cutters only",valid,g.output(ro,"Cutters")))
    return g


def split_support_rows(g,rows,valid,placement):
    planar=g.compare("Planar","EQUAL",placement,0,"INT")
    follow=g.compare("Follow profile","EQUAL",placement,1,"INT")
    return (g.switch("Before bend","GEOMETRY",follow,None,rows),
            g.switch("After bend","GEOMETRY",planar,None,rows),
            g.boolean("Valid placement","AND",valid,g.boolean("Known mode","OR",planar,follow)))


def build_support_guides(bpy,resolver,planes):
    fields=(("guide","Bent guide","GEO"),("guide_valid","Guide valid","BOOL"),("knots","Knots","GEO"),
            ("mapping_valid","Mapping valid","BOOL"),("start","Start","BOOL"),("end","End","BOOL"),
            ("g0","Start gap","DIST"),("g1","End gap","DIST"),("placement","Placement","INT"))
    outputs=(("rows","Follow profile cuts","GEO"),("planes","Planar cuts","GEO"),("valid","Placement valid","BOOL"),
             ("stations_valid","Stations valid","BOOL"),("planes_valid","Planes valid","BOOL"))
    g,i,o=stage(bpy,"Support guides",fields,outputs)
    records=g.call("Support stations",resolver,**{k:v for k,v in i.items() if k!="placement"})
    pre,post,valid=split_support_rows(g,records["rows"],records["valid"],i["placement"])
    plane=g.call("Planar cuts",planes,guide=i["guide"],rows=post,valid_in=valid)
    for k,v in (("rows",pre),("planes",plane["planes"]),("valid",valid),
                ("stations_valid",records["valid"]),("planes_valid",plane["valid"])):
        g.put(g.ins(o,k),v)
    return g


def build_paired_deform_pipeline(bpy,sections,plan,islands,paired,deform, *, supports=None, planar=None, finalized=None, recover=False, support_guides=None, external_sections=False):
    """D06/D07/D08/D09 shared candidate consuming ONE validated paired table.

    The source is the prepared selected mesh, not presliced or joined bypass.
    The same paired solution supplies both inverse guide stations and the
    forward field after slicing. In the root route, the same finalized rows
    drive the preview and each original island's exact strict filter.
    The legacy isolated stage fixtures retain their directly restricted plan.
    """
    fields=(("geo","Prepared selected mesh","GEO"),("guide","Actual After-Margins guide","GEO"),
         ("guide_valid","Guide valid","BOOL"),("knots","Paired mapping knots","GEO"),("stations","Inverse mapped immutable guide","GEO"),("mapping_valid","Mapping valid","BOOL"),
         ("bend_mode","Uniform weight (0=Offset, 1=Uniform)","FLOAT"),("angle","Effective angle","ANGLE"),
         ("depth","Curve Depth","DIST"),("optimize","Optimize Cuts","BOOL"))
    outputs=(("mesh","Deformed selected mesh","GEO"),("sliced","Sliced selected mesh","GEO"),
         ("plan","Whole-bounds diagnostic plan","GEO"),("mapping_sections_valid","Map and sections valid","BOOL"),
         ("plan_valid","All original island plans valid","BOOL"),("valid","Deformation valid","BOOL"))
    if supports:
        fields+=(("start","Follow Profile Start","BOOL"),("end","Follow Profile End","BOOL"),("g0","Start gap","FLOAT"),("g1","End gap","FLOAT"))
        outputs+=(("support_rows","Reference support rows","GEO"),("support_valid","Support stations valid","BOOL"),
                  ("g0_out","Effective Start gap","FLOAT"),("g1_out","Effective End gap","FLOAT"),
                  ("clamp0","Start gap clamped","BOOL"),("clamp1","End gap clamped","BOOL"))
    if finalized:outputs+=(("flat","Finalized Flat Guide","GEO"),("flat_valid","Finalized guide valid","BOOL"))
    if planar:
        if not supports:raise ValueError("Planar requires the support resolver")
        fields+=(("placement","Support placement","INT"),)
        outputs+=(("planes","Planar support planes","GEO"),)
        if recover:
            outputs+=(("planar_valid","All Planar cuts valid","BOOL"),)
    if support_guides:
        # The public modifier consumes the per-island cuts. The whole-bounds
        # probe and its reporting sockets belong to the isolated stage fixture.
        fields=tuple(f for f in fields if f[0] not in {"knots","stations","mapping_valid"})+(("map","Mapping","BUNDLE"),)
        fields+=(("collect","Collect actual cutters","BOOL"),)
        outputs=tuple(f for f in outputs if f[0] in {"mesh","sliced","flat"})+(("checks","Cut checks","BUNDLE"),("cutters","Actual pre-bend cutters","GEO"))
        if OPT21_DIRECT_PREVIEW_CHECKS:
            outputs+=(("preview_flat_valid","Flat preview valid","BOOL"),("preview_slicing_valid","Slice preview valid","BOOL"))
    if "cleanup" in islands.io:fields+=(("cleanup","Cleanup Cut Vertices","BOOL"),)
    if external_sections:
        fields=tuple(f for f in fields if f[0]!="bend_mode")+(("section_table","Shared section table","GEO"),("sections_valid","Shared sections valid","BOOL"))
    g,i,o=stage(bpy,"D06 D10 Support candidate" if planar else "D06 D09 Follow Profile candidate" if supports else "D06 D09 Paired mapping to actual selected mesh",fields,outputs)
    if support_guides:
        mapped=g.unpack("Mapping",MAP_ITEMS,i["map"])
        i.update(knots=mapped["knots"],stations=mapped["stations"],mapping_valid=mapped["valid"])
    sec=dict(table=i["section_table"],valid=i["sections_valid"]) if external_sections else g.call("After guide sections",sections,guide=i["guide"],guide_valid=i["guide_valid"],mode=i["bend_mode"])
    ok=and_all(g,"Shared upstream validity",i["mapping_valid"],sec["valid"])
    if not support_guides:
        bounds=g.node("Prepared whole bounds","GeometryNodeBoundBox");g.wire(bounds,Geometry=i["geo"])
        lo,_,_=g.xyz("Diagnostic whole minimum",g.output(bounds,"Min"))
        hi,_,_=g.xyz("Diagnostic whole maximum",g.output(bounds,"Max"))
    common=dict(stations=i["stations"],knots=i["knots"],sections=sec["table"],valid_in=ok,optimize=i["optimize"])
    if support_guides:
        routed=g.call("Support guides",support_guides,**{k:i[k] for k in support_guides.io if support_guides.io[k].in_out=="INPUT"})
        common.update(support_rows=routed["rows"],support_valid=routed["valid"])
        planes=routed["planes"]
        if external_sections:
            moved=scaled_path_point(g,"Planar support length",sec["table"],read_point(g,"Plane S",MAP_S,"FLOAT"),
                read_point(g,"Guide plane point",SUPPORT_P,"FLOAT_VECTOR"))
            planes=store_point(g,"Adjust support plane origin",planes,SUPPORT_P,"FLOAT_VECTOR",moved)
            planes=g.set_position("Place scaled support planes",planes,read_point(g,"Final support point",SUPPORT_P,"FLOAT_VECTOR"))
        plane={"planes":planes,"valid":routed["planes_valid"]}
    elif supports:
        D=g.call("Reference support station resolver",supports,guide=i["guide"],guide_valid=i["guide_valid"],
            knots=i["knots"],mapping_valid=i["mapping_valid"],**{k:i[k] for k in ("start","end","g0","g1")})
        if planar:
            rows,post_rows,plane_valid=split_support_rows(g,D["rows"],D["valid"],i["placement"])
            plane=g.call("Actual reference planes",planar,guide=i["guide"],rows=post_rows,valid_in=plane_valid)
            g.put(g.ins(o,"planes"),plane["planes"])
            common.update(support_rows=rows,support_valid=plane_valid)
        else:common.update(support_rows=D["rows"],support_valid=D["valid"])
        for key,value in (("support_rows",D["rows"]),("support_valid",D["valid"]),*( (k,D[k]) for k in ("g0_out","g1_out","clamp0","clamp1"))):
            g.put(g.ins(o,key),value)
    if finalized:
        # D05/R85: prioritize and deduplicate once across the complete ordered
        # guide before filtering to physical islands. The guide's canonical
        # point does not change merely because another island starts nearby.
        full=g.call("Plan cuts",finalized,**common)
        g.put(g.ins(o,"flat"),full["wire"])
        if not support_guides:
            g.put(g.ins(o,"flat_valid"),full["valid"])
            whole=g.call("Filter same rows to whole physical bounds",plan,rows=full["rows"],valid_in=full["valid"],min_x=lo,max_x=hi)
        slice_args=dict(rows=full["rows"],valid_in=full["valid"],knots=i["knots"],sections=sec["table"])
    else:
        whole=g.call("Whole-bounds diagnostic plan",plan,min_x=lo,max_x=hi,**common)
        slice_args=common
    post_args=dict(planes=plane["planes"],planes_valid=plane["valid"],angle=i["angle"],depth=i["depth"]) if planar else {}
    collect_args={"collect":i["collect"]} if support_guides else {}
    sliced=g.call("Cut each island",islands,geo=i["geo"],**slice_args,**post_args,**collect_args,**({"cleanup":i["cleanup"]} if "cleanup" in islands.io else {}))
    if planar:
        geometry=sliced["mesh"];valid=sliced["final_valid"]
        if recover:
            # Transaction: either all requested Planar cuts are valid or
            # show the whole pre-Planar bend. Never publish partial islands.
            geometry=g.switch("Complete bend","GEOMETRY",sliced["final_valid"],sliced["bent"],sliced["mesh"])
            valid=sliced["deform_valid"]
            if support_guides:
                checks=dict(sections=ok,stations=routed["stations_valid"],flat=full["valid"],
                            slicing=sliced["valid"],bend=valid,planar=sliced["final_valid"])
                g.put(g.ins(o,"checks"),g.pack("Cut checks",CUT_CHECKS,checks))
                if OPT21_DIRECT_PREVIEW_CHECKS:
                    # The Bundle is needed for full result error precedence,
                    # not to ask whether an earlier standalone preview is valid.
                    g.put(g.ins(o,"preview_flat_valid"),full["valid"])
                    g.put(g.ins(o,"preview_slicing_valid"),sliced["valid"])
                g.put(g.ins(o,"mesh"),geometry)
                g.put(g.ins(o,"sliced"),sliced["cut"])
                g.put(g.ins(o,"cutters"),sliced["cutters"])
                return g
            g.put(g.ins(o,"planar_valid"),sliced["final_valid"])
        for k,v in (("mesh",geometry),("sliced",sliced["cut"]),("plan",whole["plan"]),
            ("mapping_sections_valid",ok),("plan_valid",sliced["valid"]),("valid",valid)):
            g.put(g.ins(o,k),v)
        return g
    pos=g.output(g.node("Actual sliced position","GeometryNodeInputPosition"),"Position")
    x,_,_=g.xyz("Actual sliced source X",pos)
    mapped=g.call("Forward from the same paired table",paired,knots=i["knots"],x=x,inverse=False)["value"]
    final=g.call("Actual selected deformation",deform,geo=sliced["cut"],table=sec["table"],valid=sliced["valid"],
        s=mapped,angle=i["angle"],depth=i["depth"])
    for k,v in (("mesh",final["mesh"]),("sliced",sliced["cut"]),("plan",whole["plan"]),
        ("mapping_sections_valid",ok),("plan_valid",sliced["valid"]),("valid",final["deform_valid"])):
        g.put(g.ins(o,k),v)
    return g


TRI_MATCH_COUNT = "Z_Bend_MatchCount"
TRI_MATCH_FACE = "Z_Bend_MatchFace"
TRI_MATCH_SHIFT = "Z_Bend_MatchShift"
TRI_MATCH_RECIPROCAL = "Z_Bend_MatchReciprocal"


TRI_REFLECTION_ERROR = "Z_Bend_ReflectionError"
TRI_REFLECTION_ORIGIN = "Z_Bend_ReflectionOrigin"
TRI_REFLECTION_NORMAL = "Z_Bend_ReflectionNormal"


def build_reflection_witness(bpy,sections,paired,deform, *, external_sections=False):
    """D11 experimental global reflection certificate on the actual map.

    A plane candidate is the perpendicular bisector of the two actual
    mapped centerline endpoints of the source interval. Check the real D09
    function at every Mapping knot and inverse mapped guide station in that
    interval, plus its endpoints. At fixed source Y, the function is
    piecewise affine in X; reflecting X also reflects its breakpoints.
    Checking Y=0 and Y=1 certifies the two affine depth coefficients in the
    mathematical model, not arbitrary-depth float32 tolerance.
    Uncertified global symmetry is not proof of no partial face symmetry.
    """
    fields=(("guide","Actual final guide","GEO"),("knots","Actual paired knots","GEO"),
         ("stations","Actual inverse mapped stations","GEO"),("valid_in","Trusted upstream","BOOL"),
         ("a","Source interval start","FLOAT"),("b","Source interval end","FLOAT"),
         ("mode","Uniform weight (0=Offset, 1=Uniform)","FLOAT"),("angle","Effective angle","ANGLE"),("depth","Curve Depth","DIST"),
         ("tol","Diagnostic reference distance","FLOAT"))
    if external_sections:
        fields=tuple(f for f in fields if f[0]!="mode")+(("section_table","Shared section table","GEO"),("sections_valid","Shared sections valid","BOOL"))
    g,i,o=stage(bpy,"D11 Actual mapped reflection witness",fields,
        (("rows","Actual sampled reference witness","GEO"),("origin","Candidate plane origin","VECTOR"),
         ("normal","Candidate plane normal","VECTOR"),("defined","Plane candidate defined","BOOL"),
         ("valid","Global reflection witness valid","BOOL"),("error","Maximum sampled error","FLOAT")))
    S=dict(table=i["section_table"],valid=i["sections_valid"]) if external_sections else g.call("Actual D09 section table",sections,guide=i["guide"],guide_valid=i["valid_in"],mode=i["mode"])
    coherent=and_all(g,"Actual section and mapping valid",i["valid_in"],S["valid"],
        g.compare("Nonzero source interval","GREATER_THAN",i["b"],i["a"]))
    xfield=read_point(g,"Immutable source breakpoint X",MAP_X,"FLOAT")
    def evaluate_at(key,geo,x,y,depth):
        posed=g.set_position(key+" source query rows",geo,g.combine(key+" coordinates",x,y,0.))
        pos=g.output(g.node(key+" field Position","GeometryNodeInputPosition"),"Position")
        X,_,_=g.xyz(key+" actual query X",pos)
        mapped=g.call(key+" actual paired map",paired,knots=i["knots"],x=X,inverse=False)
        return g.call(key+" actual D09 function",deform,geo=posed,table=S["table"],valid=coherent,
            s=mapped["value"],angle=i["angle"],depth=depth)
    line=g.node("Two endpoint source queries","GeometryNodeMeshLine");g.wire(line,Count=2)
    ix=g.output(g.node("Actual point row index","GeometryNodeInputIndex"),"Index")
    x=g.switch("Source endpoint coordinates","FLOAT",g.compare("Second endpoint","EQUAL",ix,1,"INT"),i["a"],i["b"])
    E=evaluate_at("Centerline endpoints",g.output(line,"Mesh"),x,0.,0.)
    pos=g.output(g.node("Actual evaluated sample Position","GeometryNodeInputPosition"),"Position")
    A=sample_point(g,"Read evaluated centerline start",E["mesh"],pos,0,"FLOAT_VECTOR")
    B=sample_point(g,"Read evaluated centerline end",E["mesh"],pos,1,"FLOAT_VECTOR")
    delta=g.vector_math("Chord between actual mapped endpoints","SUBTRACT",B,A)
    origin=g.vector_math("Midpoint of actual mapped endpoints","ADD",A,vscale(g,"Half actual chord",delta,.5))
    n=g.node("Unit reflection normal of endpoint chord","ShaderNodeVectorMath",operation="NORMALIZE");g.put(n.inputs[0],delta)
    normal=g.output(n,"Vector")
    defined=and_all(g,"Noncoincident finite actual endpoints",E["deform_valid"],
        g.compare("Actual chord nonzero","GREATER_THAN",vlength(g,"Actual chord length",delta),0.))
    endpoints=store_point(g,"Include exact interval endpoints",g.output(line,"Mesh"),MAP_X,"FLOAT",x)
    merged=g.join("All actual mapping and guide breakpoints",i["knots"],i["stations"],endpoints)
    inside=and_all(g,"Source breakpoint in relevant interval",g.compare("At or past source a","GREATER_EQUAL",xfield,i["a"]),
        g.compare("At or before source b","LESS_EQUAL",xfield,i["b"]))
    rows=g.delete("Exclude unrelated breakpoints",merged,"POINT","ALL",g.boolean("Outside source interval","NOT",inside))
    rows=g.set_position("Stable source query table",rows,g.combine("Breakpoint coordinates",xfield,0.))
    mirror=g.math("Reflected source X","SUBTRACT",g.math("Source interval sum","ADD",i["a"],i["b"]),xfield)
    errors=[];valid=[defined]
    for k in (0,1):
        L=evaluate_at("Direct depth "+str(k),rows,xfield,float(k),i["depth"])
        R=evaluate_at("Mirrored depth "+str(k),rows,mirror,float(k),i["depth"])
        valid.extend((L["deform_valid"],R["deform_valid"]))
        p=sample_point(g,"Direct evaluated position "+str(k),L["mesh"],pos,ix,"FLOAT_VECTOR")
        q=sample_point(g,"Mirrored evaluated position "+str(k),R["mesh"],pos,ix,"FLOAT_VECTOR")
        r=g.vector_math("Relative actual sample "+str(k),"SUBTRACT",p,origin)
        d=vdot(g,"Sample signed distance "+str(k),r,normal)
        reflected=g.vector_math("Reflect actual sample "+str(k),"SUBTRACT",p,vscale(g,"Reflection displacement "+str(k),normal,
            g.math("Twice sample signed distance "+str(k),"MULTIPLY",d,2.)))
        errors.append(vdist(g,"Actual reflection residual "+str(k),reflected,q))
    residual=g.math("Maximum of both depth witnesses","MAXIMUM",*errors)
    error=point_stat(g,"Max actual breakpoint residual",rows,residual)
    valid=and_all(g,"Numerical reflection witness",*valid,g.compare("Diagnostic distance nonnegative","GREATER_EQUAL",i["tol"],0.),
        g.compare("All samples satisfy diagnostic bound","LESS_EQUAL",error,i["tol"]))
    # Retain diagnostic data on query rows (not a user mesh operation).
    rows=store_point(g,"Store actual point residual",rows,TRI_REFLECTION_ERROR,"FLOAT",residual)
    rows=store_point(g,"Store candidate plane normal",rows,TRI_REFLECTION_NORMAL,"FLOAT_VECTOR",normal)
    rows=store_point(g,"Store candidate plane origin",rows,TRI_REFLECTION_ORIGIN,"FLOAT_VECTOR",origin)
    for key,val in (("rows",rows),("origin",origin),("normal",normal),("defined",defined),("valid",valid),("error",error)):
        g.put(g.ins(o,key),val)
    return g


def build_quad_cycle_witness(bpy):
    """D11 experimental exhaustive quad correspondence, no diagonal decision.

    Both reflection planes and test tolerance are explicit inputs, not a new
    product criterion. Compare ALL candidate face + cyclic reversal shifts
    in both spaces, then check reciprocity. No nearest-face choice.
    Nonquads remain out of scope, not "unmatched"/Beauty.
    """
    g,i,o=stage(bpy,"D11 Quad cycle witness",
        (("geo","Post-support mesh","GEO"),("source_sum","Source interval a+b","FLOAT"),
         ("origin","Independent final reflection origin","VECTOR"),("normal","Independent final reflection normal","VECTOR"),
         ("tol","Diagnostic match distance","FLOAT")),
        (("mesh","Actual FACE cycle evidence","GEO"),))
    src=i["geo"]
    size=g.node("Number of actual faces","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    face_idx=g.output(g.node("Current FACE index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual face count field","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    a_quad=g.compare("Current face is quad","EQUAL",count,4,"INT")
    ref=g.node("Read preserved source corner vector","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR")
    g.wire(ref,Name=TRI_SOURCE)
    refpos=g.output(ref,"Attribute")
    finalpos=g.output(g.node("Actual final corners Position","GeometryNodeInputPosition"),"Position")
    normal_len=vlength(g,"Final plane normal length",i["normal"])
    N=g.node("Normalize actual plane normal","ShaderNodeVectorMath",operation="NORMALIZE");g.put(N.inputs[0],i["normal"])
    unit=g.output(N,"Vector")
    valid=and_all(g,"Witness input validity",g.compare("Nonzero normal","GREATER_THAN",normal_len,0.),
        g.compare("Nonnegative diagnostic tolerance","GREATER_EQUAL",i["tol"],0.))
    def sample(domain,key,value,index,kind):
        n=g.node(key,"GeometryNodeSampleIndex",data_type=kind,domain=domain,clamp=False)
        g.wire(n,Geometry=src,Value=value,Index=index);return g.output(n,"Value")
    def corner(key,index,j):
        # Mesh loops are contiguous per face. Sorting on actual CORNER index
        # rather than equal weights makes the native cyclic origin explicit.
        n=g.node(key+" read corner","GeometryNodeCornersOfFace")
        g.wire(n,Face_Index=index,Weights=face_idx,Sort_Index=j)
        c=g.output(n,"Corner Index")
        return (sample("CORNER",key+" source",refpos,c,"FLOAT_VECTOR"),sample("CORNER",key+" final",finalpos,c,"FLOAT_VECTOR"))
    initial=src
    for attr,v in ((TRI_MATCH_COUNT,0),(TRI_MATCH_FACE,-1),(TRI_MATCH_SHIFT,-1)):
        initial=store_face(g,"Initialize "+attr,initial,attr,v)
    ri,ro,previous=repeat_geo(g,"Exhaustive candidate face",g.output(size,"Face Count"),initial)
    B=g.output(ri,"Iteration")
    b_quad=g.compare("Candidate is quad","EQUAL",sample("FACE","Candidate actual corner count",count,B,"INT"),4,"INT")
    ac=[corner("A"+str(j),face_idx,j) for j in range(4)]
    bc=[corner("B"+str(j),B,j) for j in range(4)]
    reflected=[]
    for j,(a,p) in enumerate(ac):
        tag="A"+str(j)
        x,y,zz=g.xyz(tag+" source vector",a)
        r=g.combine(tag+" source reflection",g.math(tag+" mirror X","SUBTRACT",i["source_sum"],x),y,zz)
        rel=g.vector_math(tag+" plane relative","SUBTRACT",p,i["origin"])
        d=vdot(g,tag+" signed distance",rel,unit)
        offset=vscale(g,tag+" double normal offset",unit,g.math(tag+" twice distance","MULTIPLY",d,2.))
        q=g.vector_math(tag+" final reflection","SUBTRACT",p,offset)
        reflected.append((r,q))
    pair_tests={}
    for j,(a,p) in enumerate(reflected):
        for k,(b,q) in enumerate(bc):
            tag=f"Joint A{j} B{k}"
            source_ok=g.compare(tag+" source match","LESS_EQUAL",vdist(g,tag+" source error",a,b),i["tol"])
            final_ok=g.compare(tag+" final match","LESS_EQUAL",vdist(g,tag+" final error",p,q),i["tol"])
            pair_tests[j,k]=g.boolean(tag+" both spaces","AND",source_ok,final_ok)
    shifts=[]
    for shift in range(4):
        shifts.append(and_all(g,"Reverse cyclic shift "+str(shift),valid,a_quad,b_quad,g.output(ref,"Exists"),
            *(pair_tests[j,(shift-j)%4] for j in range(4))))
    # Accumulate all face+shift hits rather than selecting first/nearest.
    match_n=0;match_shift=-1
    for j,hit in enumerate(shifts):
        match_n=g.math("Number of matching shifts "+str(j),"ADD",match_n,hit)
        match_shift=g.switch("Latest matching shift "+str(j),"INT",hit,match_shift,j)
    hit=g.compare("Any shift matches","GREATER_THAN",match_n,0.)
    old_n=read_point(g,"Read previous count",TRI_MATCH_COUNT,"INT")
    old_face=read_point(g,"Read previous face",TRI_MATCH_FACE,"INT")
    old_shift=read_point(g,"Read previous shift",TRI_MATCH_SHIFT,"INT")
    new_n=g.math("Accumulate all matching face shifts","ADD",old_n,match_n)
    new_face=g.switch("Remember candidate index","INT",hit,old_face,B)
    new_shift=g.switch("Remember reversal shift","INT",hit,old_shift,match_shift)
    # Write all independent updated values to the same immutable topology.
    out=store_face(g,"Accumulate count on FACE",previous,TRI_MATCH_COUNT,new_n)
    out=store_face(g,"Keep candidate on FACE",out,TRI_MATCH_FACE,new_face)
    out=store_face(g,"Keep shift on FACE",out,TRI_MATCH_SHIFT,new_shift)
    g.wire(ro,Geometry=out)
    all_hits=g.output(ro,"Geometry")
    a_n=read_point(g,"Read completed match count",TRI_MATCH_COUNT,"INT")
    a_match=read_point(g,"Read completed candidate",TRI_MATCH_FACE,"INT")
    a_shift=read_point(g,"Read completed shift",TRI_MATCH_SHIFT,"INT")
    def other(key,value):
        node=g.node(key,"GeometryNodeSampleIndex",data_type="INT",domain="FACE",clamp=False)
        g.wire(node,Geometry=all_hits,Value=value,Index=a_match)
        return g.output(node,"Value")
    reciprocal=and_all(g,"Unique reciprocal face and same reversal",g.compare("Current unique","EQUAL",a_n,1,"INT"),
        g.compare("Other unique","EQUAL",other("Other count",a_n),1,"INT"),
        g.compare("Other points back","EQUAL",other("Other reciprocal face",a_match),face_idx,"INT"),
        g.compare("Inverse is same reversal shift","EQUAL",other("Other inverse shift",a_shift),a_shift,"INT"))
    final=store_face(g,"Mark only reciprocal unique quad cycles",all_hits,TRI_MATCH_RECIPROCAL,reciprocal)
    g.put(g.ins(o,"mesh"),final)
    return g


def build_quad_cycle_indexed(bpy):
    """D11 production broad phase over immutable quad minimum source X.

    All exact both-space tests and ambiguous match multiplicities remain.
    If corners match, their represented minima match within the source
    tolerance (each reflected corner has one corresponding source corner).
    For the product tolerance 1e-5, 2*tol is a conservative float32 search
    radius, NOT a changed final match tolerance. Unusual tolerances or
    nonfinite keys use the complete compact candidate range. No mesh edits.
    """
    g,i,o=stage(bpy,"D11 Indexed quad cycle witness",
        (("geo","Post-support mesh","GEO"),("source_sum","Source interval a+b","FLOAT"),
         ("origin","Independent final reflection origin","VECTOR"),("normal","Independent final reflection normal","VECTOR"),
         ("tol","Diagnostic match distance","FLOAT")),
        (("mesh","Actual FACE cycle evidence","GEO"),))
    src=i["geo"]
    size=g.node("Number of actual faces","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    face_idx=g.output(g.node("Current FACE index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual face count field","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    a_quad=g.compare("Current face is quad","EQUAL",count,4,"INT")
    ref=g.node("Read preserved source corner vector","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR")
    g.wire(ref,Name=TRI_SOURCE)
    refpos=g.output(ref,"Attribute")
    finalpos=g.output(g.node("Actual final corners Position","GeometryNodeInputPosition"),"Position")
    normal_len=vlength(g,"Final plane normal length",i["normal"])
    N=g.node("Normalize actual plane normal","ShaderNodeVectorMath",operation="NORMALIZE");g.put(N.inputs[0],i["normal"])
    unit=g.output(N,"Vector")
    valid=and_all(g,"Witness input validity",g.compare("Nonzero normal","GREATER_THAN",normal_len,0.),
        g.compare("Nonnegative diagnostic tolerance","GREATER_EQUAL",i["tol"],0.))
    def sample(domain,key,value,index,kind):
        n=g.node(key,"GeometryNodeSampleIndex",data_type=kind,domain=domain,clamp=False)
        g.wire(n,Geometry=src,Value=value,Index=index);return g.output(n,"Value")
    def corner(key,index,j):
        # Mesh loops are contiguous per face. Sorting on actual CORNER index
        # rather than equal weights makes the native cyclic origin explicit.
        n=g.node(key+" read corner","GeometryNodeCornersOfFace")
        g.wire(n,Face_Index=index,Weights=face_idx,Sort_Index=j)
        c=g.output(n,"Corner Index")
        return (sample("CORNER",key+" source",refpos,c,"FLOAT_VECTOR"),sample("CORNER",key+" final",finalpos,c,"FLOAT_VECTOR"))
    ac=[corner("A"+str(j),face_idx,j) for j in range(4)]
    reflected=[]
    for j,(a,p) in enumerate(ac):
        tag="A"+str(j)
        x,y,zz=g.xyz(tag+" source vector",a)
        r=g.combine(tag+" source reflection",g.math(tag+" mirror X","SUBTRACT",i["source_sum"],x),y,zz)
        rel=g.vector_math(tag+" plane relative","SUBTRACT",p,i["origin"])
        d=vdot(g,tag+" signed distance",rel,unit)
        offset=vscale(g,tag+" double normal offset",unit,g.math(tag+" twice distance","MULTIPLY",d,2.))
        q=g.vector_math(tag+" final reflection","SUBTRACT",p,offset)
        reflected.append((r,q))
    # Capture reflected corners and both keys once. Use the same source
    # and final vector expressions as the exhaustive matcher.
    def minx(key,vs):
        x=[g.xyz(key+str(j),v)[0] for j,v in enumerate(vs)]
        return g.math(key+" minimum","MINIMUM",g.math(key+" pair 01","MINIMUM",x[0],x[1]),
                      g.math(key+" pair 23","MINIMUM",x[2],x[3]))
    source_key=minx("Source corner X",[a for a,p in ac])
    query_key=minx("Reflected corner X",[a for a,p in reflected])
    cap=g.node("Capture immutable query fields once","GeometryNodeCaptureAttribute",domain="FACE")
    cap.capture_items.clear()
    # Attribute Capture item type names are the same used for existing PCR state.
    for j in range(4):
        cap.capture_items.new("VECTOR","Reflected source "+str(j))
        cap.capture_items.new("VECTOR","Reflected final "+str(j))
    cap.capture_items.new("FLOAT","Query X")
    cap.capture_items.new("FLOAT","Source X")
    g.wire(cap,Geometry=src)
    for j,(a,p) in enumerate(reflected):
        g.put(socket(cap.inputs,"Reflected source "+str(j)),a)
        g.put(socket(cap.inputs,"Reflected final "+str(j)),p)
    g.put(socket(cap.inputs,"Query X"),query_key);g.put(socket(cap.inputs,"Source X"),source_key)
    cached=g.output(cap)
    reflected=[(g.output(cap,"Reflected source "+str(j)),g.output(cap,"Reflected final "+str(j))) for j in range(4)]
    query_key=g.output(cap,"Query X");source_key=g.output(cap,"Source X")
    # One row per actual quad, carrying its original FACE index. Sort only
    # the private table, not the authored mesh.
    addr="Z_Bend_QuadSearchFace"
    m=store_face(g,"Preserve actual quad address",cached,addr,face_idx)
    table_node=g.node("One private row per actual quad","GeometryNodeMeshToPoints",mode="FACES")
    g.wire(table_node,Mesh=m,Selection=a_quad,Position=g.combine("Index coordinate",source_key,0.,0.))
    verts=g.node("Private queryable mesh vertices","GeometryNodePointsToVertices")
    g.wire(verts,Points=g.output(table_node,"Points"))
    table=g.output(verts,"Mesh")
    px=g.xyz("Table key coordinate",g.output(g.node("Table point position","GeometryNodeInputPosition"),"Position"))[0]
    sort=g.node("Sort private quad rows","GeometryNodeSortElements",domain="POINT");g.wire(sort,Geometry=table,Sort_Weight=px)
    table=g.output(sort)
    rows=g.node("Private quad count","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(rows,Geometry=table);Nrows=g.output(rows,"Point Count")
    def tab(key,val,index,kind):
        n=g.node(key,"GeometryNodeSampleIndex",domain="POINT",data_type=kind,clamp=True)
        g.wire(n,Geometry=table,Value=val,Index=index);return g.output(n,"Value")
    def im(key,op,a,b):
        n=g.node(key,"FunctionNodeIntegerMath",operation=op);g.put(n.inputs[0],a);g.put(n.inputs[1],b)
        return n.outputs[0]
    # Exact integer binary search. The extra round handles powers of two.
    rounds=g.math("Conservative logarithmic search rounds","ADD",
        g.math("Search round ceiling","CEIL",g.math("Logarithm of private count","LOGARITHM",g.math("At least one record","MAXIMUM",Nrows,1.),2.)),1.)
    radius=g.math("Conservative broadphase radius only","MULTIPLY",i["tol"],2.)
    finite=lambda key,v:g.compare(key,"LESS_EQUAL",g.math(key+" absolute","ABSOLUTE",v),3.4028234663852886e38)
    finite_stat=g.node("Any invalid scalar search key","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(finite_stat,Geometry=cached,Selection=a_quad,Attribute=g.boolean("Invalid source or query key","NOT",
        and_all(g,"Both search keys finite",finite("Finite source key",source_key),finite("Finite query key",query_key))))
    use_index=and_all(g,"Only conservatively bounded product float32 search",
        g.compare("Exact product match tolerance","EQUAL",i["tol"],TRI_MATCH_EPS),
        g.compare("All actual quad keys finite","EQUAL",g.output(finite_stat,"Max"),0.))
    # Low/high bounds for each query stored as integer attributes. Capture
    # both updated values simultaneously before either is written.
    def bound(key,geo,upper):
        low_attr="Z_Bend_QuadSearchLow"+key;high_attr="Z_Bend_QuadSearchHigh"+key
        geo=store_face(g,key+" initial low",geo,low_attr,0)
        geo=store_face(g,key+" initial high",geo,high_attr,Nrows)
        ri,ro,prior=repeat_geo(g,key+" binary range bound",g.switch(key+" indexed range","INT",use_index,0,rounds),geo)
        low=read_point(g,key+" read low",low_attr,"INT");high=read_point(g,key+" read high",high_attr,"INT")
        mid=im(key+" middle","ADD",low,im(key+" half width","DIVIDE",im(key+" width","SUBTRACT",high,low),2))
        k=tab(key+" sorted middle key",px,mid,"FLOAT")
        # Compare the actual rounded coordinate difference, not q +/- tol
        # (which can round inward for large coordinates).
        dx=g.math(key+" rounded key difference","SUBTRACT",k,query_key)
        before=g.compare(key+" key before lower bound","LESS_THAN",dx,g.math(key+" negative radius","MULTIPLY",radius,-1.))
        if upper:before=g.compare(key+" key at or below upper bound","LESS_EQUAL",dx,radius)
        active=g.compare(key+" unfinished interval","LESS_THAN",low,high,"INT")
        nl=g.switch(key+" update low","INT",and_all(g,key+" advance",active,before),low,im(key+" past middle","ADD",mid,1))
        nh=g.switch(key+" update high","INT",and_all(g,key+" contract",active,g.boolean(key+" not before","NOT",before)),high,mid)
        cap2=g.node(key+" simultaneous bound update","GeometryNodeCaptureAttribute",domain="FACE")
        cap2.capture_items.clear();cap2.capture_items.new("INT","Low");cap2.capture_items.new("INT","High")
        g.wire(cap2,Geometry=prior,Low=nl,High=nh)
        nxt=store_face(g,key+" store low",g.output(cap2),low_attr,g.output(cap2,"Low"))
        nxt=store_face(g,key+" store high",nxt,high_attr,g.output(cap2,"High"))
        g.wire(ro,Geometry=nxt)
        result=g.output(ro,"Geometry")
        return result,read_point(g,key+" finished bound",low_attr if not upper else high_attr,"INT")
    ranges,lo=bound("Lower",cached,False)
    ranges,hi=bound("Upper",ranges,True)
    width=im("Actual candidate range length","SUBTRACT",hi,lo)
    widest=g.node("Maximum local candidate count","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(widest,Geometry=ranges,Selection=a_quad,Attribute=width)
    initial=ranges
    for attr,v in ((TRI_MATCH_COUNT,0),(TRI_MATCH_FACE,-1),(TRI_MATCH_SHIFT,-1)):
        initial=store_face(g,"Initialize "+attr,initial,attr,v)
    ri,ro,previous=repeat_geo(g,"Only candidates in local mirror ranges",g.output(widest,"Max"),initial)
    j=g.output(ri,"Iteration")
    in_range=g.compare("Candidate exists for this quad","LESS_THAN",j,width,"INT")
    B=tab("Actual original FACE address",read_point(g,"Table original FACE",addr,"INT"),im("Local sorted record index","ADD",lo,j),"INT")
    b_quad=in_range
    bc=[corner("B"+str(j),B,j) for j in range(4)]
    pair_tests={}
    for j,(a,p) in enumerate(reflected):
        for k,(b,q) in enumerate(bc):
            tag=f"Joint A{j} B{k}"
            source_ok=g.compare(tag+" source match","LESS_EQUAL",vdist(g,tag+" source error",a,b),i["tol"])
            final_ok=g.compare(tag+" final match","LESS_EQUAL",vdist(g,tag+" final error",p,q),i["tol"])
            pair_tests[j,k]=g.boolean(tag+" both spaces","AND",source_ok,final_ok)
    shifts=[]
    for shift in range(4):
        shifts.append(and_all(g,"Reverse cyclic shift "+str(shift),valid,a_quad,b_quad,g.output(ref,"Exists"),
            *(pair_tests[j,(shift-j)%4] for j in range(4))))
    # Accumulate all face+shift hits rather than selecting first/nearest.
    match_n=0;match_shift=-1
    for j,hit in enumerate(shifts):
        match_n=g.math("Number of matching shifts "+str(j),"ADD",match_n,hit)
        match_shift=g.switch("Latest matching shift "+str(j),"INT",hit,match_shift,j)
    hit=g.compare("Any shift matches","GREATER_THAN",match_n,0.)
    old_n=read_point(g,"Read previous count",TRI_MATCH_COUNT,"INT")
    old_face=read_point(g,"Read previous face",TRI_MATCH_FACE,"INT")
    old_shift=read_point(g,"Read previous shift",TRI_MATCH_SHIFT,"INT")
    new_n=g.math("Accumulate all matching face shifts","ADD",old_n,match_n)
    latest=and_all(g,"Original exhaustive order last hit",hit,g.compare("Greater actual original FACE address","GREATER_EQUAL",B,old_face,"INT"))
    new_face=g.switch("Remember candidate index","INT",latest,old_face,B)
    new_shift=g.switch("Remember reversal shift","INT",latest,old_shift,match_shift)
    # Write all independent updated values to the same immutable topology.
    update=g.node("Capture exact three next match fields once","GeometryNodeCaptureAttribute",domain="FACE")
    update.capture_items.clear()
    for k in ("Count","Mate","Shift"):update.capture_items.new("INT",k)
    g.wire(update,Geometry=previous,Count=new_n,Mate=new_face,Shift=new_shift)
    out=g.output(update)
    for k,attr in (("Count",TRI_MATCH_COUNT),("Mate",TRI_MATCH_FACE),("Shift",TRI_MATCH_SHIFT)):
        n=g.node("Update local "+k+" only","GeometryNodeStoreNamedAttribute",domain="FACE",data_type="INT")
        g.wire(n,Geometry=out,Selection=and_all(g,"Local active "+k,a_quad,in_range),Name=attr,Value=g.output(update,k))
        out=g.output(n)
    g.wire(ro,Geometry=out)
    all_hits=g.output(ro,"Geometry")
    a_n=read_point(g,"Read completed match count",TRI_MATCH_COUNT,"INT")
    a_match=read_point(g,"Read completed candidate",TRI_MATCH_FACE,"INT")
    a_shift=read_point(g,"Read completed shift",TRI_MATCH_SHIFT,"INT")
    def other(key,value):
        node=g.node(key,"GeometryNodeSampleIndex",data_type="INT",domain="FACE",clamp=False)
        g.wire(node,Geometry=all_hits,Value=value,Index=a_match)
        return g.output(node,"Value")
    reciprocal=and_all(g,"Unique reciprocal face and same reversal",g.compare("Current unique","EQUAL",a_n,1,"INT"),
        g.compare("Other unique","EQUAL",other("Other count",a_n),1,"INT"),
        g.compare("Other points back","EQUAL",other("Other reciprocal face",a_match),face_idx,"INT"),
        g.compare("Inverse is same reversal shift","EQUAL",other("Other inverse shift",a_shift),a_shift,"INT"))
    final=store_face(g,"Mark only reciprocal unique quad cycles",all_hits,TRI_MATCH_RECIPROCAL,reciprocal)
    # One wildcard covers only the reserved quad-search scratch namespace.
    # Unlike four exact-name removals, this emits no missing-attribute
    # warning on a face-less input after an unresolved polygon certificate.
    r=g.node("Remove private quad search attributes","GeometryNodeRemoveAttribute")
    set_menu(r,"Pattern Mode","WILDCARD","Wildcard")
    g.wire(r,Geometry=final,Name="Z_Bend_QuadSearch*");final=g.output(r)
    g.put(g.ins(o,"mesh"),final)
    return g


TRI_GENERAL_SCOPE = "Z_Bend_GeneralCycleScope"


def build_general_cycle_witness(bpy, *, runtime=False):
    """Exhaustive actual native polygon cycles, variable boundary length.

    Read actual CORNER-domain positions and source reference, match complete
    reverse cyclic sequences in both spaces, then require unique reciprocal
    face AND shift. Nested native repeats, no per-vertex Python computation.
    This test-only witness does not solve or emit arbitrary triangulations.
    """
    g,i,o=stage(bpy,"D11 General actual polygon cycle witness",
        (("geo","Actual post-support mesh","GEO"),("source_sum","Source interval a+b","FLOAT"),
         ("origin","Actual final reflection origin","VECTOR"),("normal","Actual final reflection normal","VECTOR"),
         ("tol","Diagnostic correspondence distance","FLOAT")),
        (("mesh","Actual variable-length cycle evidence","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    size=g.node("Actual mesh domain sizes","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    F=g.output(size,"Face Count");C=g.output(size,"Face Corner Count")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    ref=g.node("Actual preserved source CORNER reference","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR")
    g.wire(ref,Name=TRI_SOURCE);source=g.output(ref,"Attribute")
    final=g.output(g.node("Actual post-support corner positions","GeometryNodeInputPosition"),"Position")
    fc=g.node("Actual face of each boundary corner","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    face=g.output(fc,"Face Index")
    def first(key,index):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=index,Weights=ix,Sort_Index=0)
        return g.output(n,"Corner Index")
    def sample(key,geo,domain,kind,value,index):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=geo,Value=value,Index=index);return g.output(n,"Value")
    def src_sample(key,domain,kind,value,index):return sample(key,src,domain,kind,value,index)
    # Exact address arithmetic in the scoped binary32 range (including
    # shift + candidate count and count accumulation). Not a public limit.
    range_ok=g.compare("Private address math range supported","LESS_EQUAL",C,8388608,"INT")
    nlen=vlength(g,"Actual final normal length",i["normal"])
    N=g.node("Normalize actual reflection normal","ShaderNodeVectorMath",operation="NORMALIZE");g.put(N.inputs[0],i["normal"]);unit=g.output(N,"Vector")
    context=and_all(g,"Certified witness context",range_ok,g.compare("Nonzero normal","GREATER_THAN",nlen,0.),
        g.compare("Nonnegative diagnostic match tolerance","GREATER_EQUAL",i["tol"],0.))
    face_scope=and_all(g,"Complete actual polygon reference context",context,g.output(ref,"Exists"),
        g.compare("At least three actual boundary corners","GREATER_EQUAL",count,3,"INT"))
    # Current CORNER-domain ordinal: actual loops are contiguous per FACE.
    start=first("Actual first corner of current FACE",face)
    ordinal=g.math("Actual local cyclic ordinal","SUBTRACT",ix,start)
    a_count=src_sample("Actual current corner FACE count","FACE","INT",count,face)
    sx,sy,sz=g.xyz("Current source corner",source)
    rsource=g.combine("Actual source reflection",g.math("Mirror actual source X","SUBTRACT",i["source_sum"],sx),sy,sz)
    rel=g.vector_math("Actual final corner relative to plane","SUBTRACT",final,i["origin"])
    d=vdot(g,"Actual signed plane distance",rel,unit)
    rfinal=g.vector_math("Actual final corner reflection","SUBTRACT",final,
        vscale(g,"Actual twice normal displacement",unit,g.math("Twice actual signed distance","MULTIPLY",d,2.)))
    initial=src
    for attr,v in ((TRI_MATCH_COUNT,0),(TRI_MATCH_FACE,-1),(TRI_MATCH_SHIFT,-1)):
        initial=store_face(g,"Initialize "+attr,initial,attr,v)
    initial=store_face(g,"Distinguish scoped unmatched from unresolved",initial,TRI_GENERAL_SCOPE,face_scope)
    candidate_count=F
    if runtime:
        address="Z_Bend_NgonCandidateFace"
        records=store_face(g,"Private original n-gon address",src,address,ix)
        n=g.node("Only actual n-gon candidates","GeometryNodeMeshToPoints",mode="FACES")
        g.wire(n,Mesh=records,Selection=g.compare("Candidate has five or more corners","GREATER_EQUAL",count,5,"INT"))
        v=g.node("Private n-gon candidate vertices","GeometryNodePointsToVertices")
        g.wire(v,Points=g.output(n,"Points"))
        table=g.output(v,"Mesh")
        size_n=g.node("Actual n-gon candidate count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(size_n,Geometry=table);candidate_count=g.output(size_n,"Point Count")
    ri,ro,p=repeat_geo(g,"Every actual candidate polygon",g.switch("Candidate repeat only in supported range","INT",context,0,candidate_count),initial)
    B=g.output(ri,"Iteration")
    if runtime:
        B=sample("Actual n-gon source FACE address",table,"POINT","INT",read_point(g,"Private n-gon address",address,"INT"),B)
    b_count=src_sample("Candidate actual boundary size","FACE","INT",count,B)
    # Sample first corner address from candidate FACE field, so index
    # evaluation remains in the correct actual FACE/CORNER domains.
    b_first=src_sample("Candidate actual first corner address","FACE","INT",first("First corner address field",ix),B)
    si,so,previous=repeat_geo(g,"Every actual cyclic reversal shift",b_count,p)
    shift=g.output(si,"Iteration")
    # For matching lengths, shift+n-ordinal is nonnegative and the exact
    # residue lies in [0,n). Mismatched length comparisons are rejected.
    off=g.math("Positive reversed corner offset","SUBTRACT",g.math("Shift plus actual candidate count","ADD",shift,b_count),ordinal)
    rev=g.math("Actual reversed cyclic ordinal","MODULO",off,g.math("Safe actual candidate count","MAXIMUM",b_count,1.))
    index=g.math("Candidate actual corner address","ADD",b_first,rev)
    S=src_sample("Candidate actual source reference","CORNER","FLOAT_VECTOR",source,index)
    P=src_sample("Candidate actual final position","CORNER","FLOAT_VECTOR",final,index)
    match=and_all(g,"Every local corner correspondence required",g.compare("Equal actual polygon sizes","EQUAL",a_count,b_count,"INT"),
        g.compare("Current shift actual source match","LESS_EQUAL",vdist(g,"Actual source corner mismatch",rsource,S),i["tol"]),
        g.compare("Current shift actual final match","LESS_EQUAL",vdist(g,"Actual final corner mismatch",rfinal,P),i["tol"]))
    acc=g.node("Count mismatched corners for each actual FACE","GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
    g.wire(acc,Value=g.boolean("Corner mismatch","NOT",match),Group_ID=face)
    # CORNER statistic has the same total on every corner of a FACE;
    # explicitly sample the first actual corner to read it on FACE.
    bad=src_sample("Read actual FACE mismatch count","CORNER","INT",g.output(acc,"Total"),first("Current FACE first actual corner",ix))
    hit=and_all(g,"Entire actual source and final cycles agree",face_scope,
        g.compare("Corresponding actual boundary length","EQUAL",count,b_count,"INT"),g.compare("No mismatched corners","EQUAL",bad,0,"INT"))
    old_n=read_point(g,"Prior candidate shift count",TRI_MATCH_COUNT,"INT")
    old_face=read_point(g,"Prior candidate actual face",TRI_MATCH_FACE,"INT")
    old_shift=read_point(g,"Prior candidate cyclic shift",TRI_MATCH_SHIFT,"INT")
    out=store_face(g,"Accumulate every joint matching shift",previous,TRI_MATCH_COUNT,g.math("Add actual shift match","ADD",old_n,hit))
    out=store_face(g,"Record matching candidate FACE",out,TRI_MATCH_FACE,g.switch("Current shift hit FACE","INT",hit,old_face,B))
    out=store_face(g,"Record matching cyclic shift",out,TRI_MATCH_SHIFT,g.switch("Current shift hit ordinal","INT",hit,old_shift,shift))
    g.wire(so,Geometry=out);g.wire(ro,Geometry=g.output(so,"Geometry"))
    all_hits=g.output(ro,"Geometry")
    n=read_point(g,"Actual completed match count",TRI_MATCH_COUNT,"INT")
    mate=read_point(g,"Actual completed mate address",TRI_MATCH_FACE,"INT")
    q=read_point(g,"Actual completed reversal shift",TRI_MATCH_SHIFT,"INT")
    def other(key,val):return sample(key,all_hits,"FACE","INT",val,mate)
    reciprocal=and_all(g,"Actual unique reciprocal general cycles",g.compare("Own exactly one match","EQUAL",n,1,"INT"),
        g.compare("Mate exactly one match","EQUAL",other("Mate unique shift count",n),1,"INT"),
        g.compare("Mate maps to current FACE","EQUAL",other("Mate reciprocal FACE address",mate),ix,"INT"),
        g.compare("Mate inverse cyclic reversal","EQUAL",other("Mate reciprocal shift",q),q,"INT"))
    all_hits=store_face(g,"Store actual reciprocal general cycles",all_hits,TRI_MATCH_RECIPROCAL,reciprocal)
    g.put(g.ins(o,"mesh"),all_hits)
    return g


TRI_CONVEX_SCOPE = "Z_Bend_ConvexScope"


def build_general_convex_witness(bpy):
    """Strict convex planar polygon certification on actual final CORNERs.

    For a nonzero actual oriented FACE normal, all nonincident vertices
    must lie strictly on the positive side of each oriented boundary edge.
    This simultaneously excludes concavity, repeated corners, collinearity,
    and a self-crossing boundary. Plane-distance input remains diagnostic.
    A negative witness is not a proof that triangulation is impossible.
    """
    g,i,o=stage(bpy,"D11 General strictly convex polygon witness",
        (("geo","Actual post-support geometry","GEO"),("tol","Diagnostic plane tolerance","FLOAT")),
        (("mesh","Actual convex-domain evidence","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    pos=g.output(g.node("Actual final vertex positions","GeometryNodeInputPosition"),"Position")
    normal=g.output(g.node("Actual polygon normal","GeometryNodeInputNormal"),"Normal")
    fc=g.node("Actual FACE of CORNER","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    face=g.output(fc,"Face Index")
    def first(key,f):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=f,Weights=ix,Sort_Index=0);return g.output(n,"Corner Index")
    def sample(key,domain,kind,value,address):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False);g.wire(n,Geometry=src,Value=value,Index=address)
        return g.output(n,"Value")
    size=g.node("Actual mesh address range","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    scope=and_all(g,"Initial actual planar convex scope",
        g.compare("Finite private address range","LESS_EQUAL",g.output(size,"Face Corner Count"),8388608,"INT"),
        g.compare("Actual polygon has at least three corners","GREATER_EQUAL",count,3,"INT"),
        g.compare("Usable actual oriented normal","GREATER_THAN",vlength(g,"Face normal length",normal),0.),
        g.compare("Nonnegative diagnostic plane bound","GREATER_EQUAL",i["tol"],0.))
    initial=store_face(g,"Initialize strict polygon scope",src,TRI_CONVEX_SCOPE,scope)
    stat=g.node("Largest actual boundary length","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(stat,Geometry=src,Attribute=count)
    ri,ro,prev=repeat_geo(g,"Every actual boundary vertex",g.output(stat,"Max"),initial)
    j=g.output(ri,"Iteration");start=first("Actual first corner per FACE",face)
    c=sample("Actual FACE boundary count","FACE","INT",count,face)
    A=pos;next_corner=g.node("Next actual boundary corner","GeometryNodeOffsetCornerInFace")
    g.wire(next_corner,Corner_Index=ix,Offset=1)
    next_index=g.output(next_corner,"Corner Index")
    B=sample("Actual oriented next corner","CORNER","FLOAT_VECTOR",pos,next_index)
    at=g.math("Candidate actual CORNER address","ADD",start,j)
    P=sample("Candidate actual boundary vertex","CORNER","FLOAT_VECTOR",pos,at)
    N=sample("Actual oriented FACE normal on corner","FACE","FLOAT_VECTOR",normal,face)
    base=sample("Actual first boundary position","CORNER","FLOAT_VECTOR",pos,start)
    plane=g.math("Absolute distance to actual polygon plane","ABSOLUTE",vdot(g,"Signed planar distance",
        g.vector_math("Vertex relative to actual face origin","SUBTRACT",P,base),N))
    edge=g.vector_math("Current actual oriented edge","SUBTRACT",B,A)
    offset=g.vector_math("Candidate relative to current edge","SUBTRACT",P,A)
    side=vdot(g,"Strict actual oriented edge halfspace",g.vector_math("Actual edge and vertex cross","CROSS_PRODUCT",edge,offset),N)
    incident=g.boolean("Candidate is either edge endpoint","OR",g.compare("Candidate is current endpoint","EQUAL",at,ix,"INT"),
        g.compare("Candidate is next endpoint","EQUAL",at,next_index,"INT"))
    good=and_all(g,"All actual boundary vertices in strict plane/halfspace",
        g.compare("Within diagnostic plane tolerance","LESS_EQUAL",plane,i["tol"]),
        g.boolean("Incident or strict positive side","OR",incident,g.compare("Strictly in positive halfspace","GREATER_THAN",side,0.)))
    bad=and_all(g,"Only inspect real local candidate vertices",g.compare("Candidate within actual polygon","LESS_THAN",j,c,"INT"),
        g.boolean("Invalid actual plane or convexity","NOT",good))
    acc=g.node("Actual polygon bad-corner count","GeometryNodeAccumulateField",domain="CORNER",data_type="INT")
    g.wire(acc,Value=bad,Group_ID=face)
    n=sample("Actual per-face violations this iteration","CORNER","INT",g.output(acc,"Total"),first("Actual first corner field",ix))
    old=read_point(g,"Previous strict convex scope",TRI_CONVEX_SCOPE,"INT")
    valid=and_all(g,"Maintain only certified convex polygons",old,g.compare("No bad actual corners","EQUAL",n,0,"INT"))
    out=store_face(g,"Update actual strict convex scope",prev,TRI_CONVEX_SCOPE,valid)
    g.wire(ro,Geometry=out);g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


TRI_SIMPLE_SCOPE = "Z_Bend_SimpleScope"


def build_general_simple_witness(bpy):
    """Actual simple planar polygon certificate, including concave polygons.

    Require exact nonzero edges, positive actual area, no reversing
    collinear consecutive edges, within supplied diagnostic plane bound,
    and no crossing/touching between any nonincident boundary segments.
    Straight collinear continuation is allowed, and is not a zero triangle
    permission in the subsequent triangulation feasibility solver.
    """
    g,i,o=stage(bpy,"D11 General simple planar polygon witness",
        (("geo","Actual post-support geometry","GEO"),("tol","Diagnostic plane tolerance","FLOAT")),
        (("mesh","Actual simple polygon evidence","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    pos=g.output(g.node("Actual final vertex positions","GeometryNodeInputPosition"),"Position")
    normal=g.output(g.node("Actual polygon normal","GeometryNodeInputNormal"),"Normal")
    area=g.output(g.node("Actual polygon area","GeometryNodeInputMeshFaceArea"),"Area")
    fc=g.node("Actual FACE of CORNER","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix);face=g.output(fc,"Face Index")
    def corner(key,f):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=f,Weights=ix,Sort_Index=0);return g.output(n,"Corner Index")
    def sample(key,domain,kind,v,addr):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False);g.wire(n,Geometry=src,Value=v,Index=addr)
        return g.output(n,"Value")
    def offset(key,addr,off):
        n=g.node(key,"GeometryNodeOffsetCornerInFace");g.wire(n,Corner_Index=addr,Offset=off);return g.output(n,"Corner Index")
    size=g.node("Actual source mesh size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    cert=and_all(g,"Actual simple polygon initial domain",
        g.compare("Private exact address range","LESS_EQUAL",g.output(size,"Face Corner Count"),8388608,"INT"),
        g.compare("Actual polygon boundary count","GREATER_EQUAL",count,3,"INT"),g.compare("Nonzero actual FACE area","GREATER_THAN",area,0.),
        g.compare("Usable actual normal","GREATER_THAN",vlength(g,"Actual normal magnitude",normal),0.),
        g.compare("Diagnostic plane tolerance nonnegative","GREATER_EQUAL",i["tol"],0.))
    initial=store_face(g,"Initialize actual simple polygon scope",src,TRI_SIMPLE_SCOPE,cert)
    M=g.node("Actual maximum polygon boundary size","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(M,Geometry=src,Attribute=count)
    ri,ro,prev=repeat_geo(g,"Check every actual nonadjacent boundary segment",g.output(M,"Max"),initial)
    j=g.output(ri,"Iteration");first=corner("Actual first corner of current face",face)
    n=sample("Actual current face boundary count","FACE","INT",count,face)
    N=sample("Actual oriented face normal on corner","FACE","FLOAT_VECTOR",normal,face)
    bn=offset("Next actual corner",ix,1);ap=offset("Previous actual corner",ix,-1)
    A=pos;B=sample("Actual next corner position","CORNER","FLOAT_VECTOR",pos,bn);W=sample("Actual previous corner position","CORNER","FLOAT_VECTOR",pos,ap)
    ci=g.math("Candidate start ordinal","ADD",first,j)
    di=offset("Candidate next corner",ci,1)
    C=sample("Candidate actual edge start","CORNER","FLOAT_VECTOR",pos,ci);D=sample("Candidate actual edge end","CORNER","FLOAT_VECTOR",pos,di)
    def sub(key,a,b):return g.vector_math(key,"SUBTRACT",a,b)
    def orient(key,a,b,c):return vdot(g,key+" signed side",g.vector_math(key+" cross","CROSS_PRODUCT",sub(key+" AB",b,a),sub(key+" AC",c,a)),N)
    def opposite(key,a,b):return g.boolean(key+" opposite strict signs","OR",
        and_all(g,key+" positive negative",g.compare(key+" first positive","GREATER_THAN",a,0.),g.compare(key+" second negative","LESS_THAN",b,0.)),
        and_all(g,key+" negative positive",g.compare(key+" first negative","LESS_THAN",a,0.),g.compare(key+" second positive","GREATER_THAN",b,0.)))
    ABC=orient("ABC",A,B,C);ABD=orient("ABD",A,B,D);CDA=orient("CDA",C,D,A);CDB=orient("CDB",C,D,B)
    proper=and_all(g,"Actual proper segment crossing",opposite("C-D against AB",ABC,ABD),opposite("A-B against CD",CDA,CDB))
    def onseg(key,a,b,p,v):
        return and_all(g,key+" actual inclusive segment",g.compare(key+" collinear","EQUAL",v,0.),
            g.compare(key+" within endpoints","LESS_EQUAL",vdot(g,key+" endpoint relative dot",sub(key+" P-A",p,a),sub(key+" P-B",p,b)),0.))
    touches=False
    for key,a,b,p,v in (("C on AB",A,B,C,ABC),("D on AB",A,B,D,ABD),("A on CD",C,D,A,CDA),("B on CD",C,D,B,CDB)):
        touches=g.boolean(key+" or prior touching","OR",touches,onseg(key,a,b,p,v))
    shares=False
    for k,x,y in (("AC",ix,ci),("AD",ix,di),("BC",bn,ci),("BD",bn,di)):
        shares=g.boolean("Shared endpoint "+k,"OR",shares,g.compare("Same actual corner "+k,"EQUAL",x,y,"INT"))
    intersect=and_all(g,"Nonincident actual edge intersection",
        g.boolean("No shared boundary corner","NOT",shares),g.boolean("Crosses or touches","OR",proper,touches))
    # At a shared endpoint, collinear reverse direction means overlapping
    # adjacent edges and invalid polygon; collinear forward is permitted.
    incoming=sub("Incoming actual edge",A,W);outgoing=sub("Outgoing actual edge",B,A)
    turn=vdot(g,"Actual consecutive turn",g.vector_math("Actual consecutive edge cross","CROSS_PRODUCT",incoming,outgoing),N)
    backtrack=and_all(g,"Collinear adjacent reversal",g.compare("No actual turn","EQUAL",turn,0.),
        g.compare("Adjacent edges oppose","LESS_THAN",vdot(g,"Consecutive edge dot",incoming,outgoing),0.))
    zero=g.compare("Zero actual boundary edge","EQUAL",vdist(g,"Actual edge length",A,B),0.)
    O=sample("Actual first boundary position","CORNER","FLOAT_VECTOR",pos,first)
    plane=g.math("Actual vertex absolute plane distance","ABSOLUTE",vdot(g,"Actual vertex plane signed distance",sub("Candidate relative to first",C,O),N))
    offplane=g.compare("Actual vertex beyond diagnostic plane bound","GREATER_THAN",plane,i["tol"])
    invalid=g.boolean("Any bad actual local condition","OR",g.boolean("Local topology invalid","OR",zero,backtrack),
         and_all(g,"Candidate actual local address",g.compare("Actual candidate within same face","LESS_THAN",j,n,"INT"),g.boolean("Actual intersection or off plane","OR",intersect,offplane)))
    acc=g.node("Count actual bad corners per FACE","GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
    g.wire(acc,Value=invalid,Group_ID=face)
    num=sample("Actual current FACE failure count","CORNER","INT",g.output(acc,"Total"),corner("Actual first corner field",ix))
    old=read_point(g,"Prior simple polygon certificate",TRI_SIMPLE_SCOPE,"INT")
    out=store_face(g,"Retain only actual simple planar certificates",prev,TRI_SIMPLE_SCOPE,
        and_all(g,"No actual boundary violations",old,g.compare("No bad actual corners","EQUAL",num,0,"INT")))
    g.wire(ro,Geometry=out);g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


TRI_NGON_COMMON_FEASIBLE = "Z_Bend_NgonCommonFeasible"


def build_ngon_common_feasibility(bpy, *, runtime=False):
    """Scoped interval DP of common planar triangulation existence.

    Each private table cell (i,j) stores existence for the subchain i..j.
    Base adjacent endpoints, then all increasing spans and pivots k.
    Require positive oriented area triangle on both real reciprocal
    boundaries, with actual reflection reversal on the mate. Because both
    boundaries are certified simple and planar, summing the oriented
    triangle chains yields their winding functions: all positive triangles
    imply no overlap or exterior coverage. This proves common existence
    without an arbitrary native emitter or product quality decision.
    Central self-invariant cases are NOT solved by this witness.
    """
    g,i,o=stage(bpy,"D11 Native common polygon interval feasibility",
        (("geo","Actual reciprocal simple polygon records","GEO"),),
        (("mesh","Actual common triangulation feasibility evidence","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    Nface=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    pos=g.output(g.node("Actual final corner position","GeometryNodeInputPosition"),"Position")
    normal=g.output(g.node("Actual final polygon orientation","GeometryNodeInputNormal"),"Normal")
    mate_field=read_point(g,"Actual reciprocal polygon index",TRI_MATCH_FACE,"INT")
    shift_field=read_point(g,"Actual cyclic reverse shift",TRI_MATCH_SHIFT,"INT")
    def sample(key,geo,domain,kind,v,addr):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False);g.wire(n,Geometry=geo,Value=v,Index=addr)
        return g.output(n,"Value")
    def read(key,domain,kind,v,addr):return sample(key,src,domain,kind,v,addr)
    def first(key,f):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=f,Weights=ix,Sort_Index=0);return g.output(n,"Corner Index")
    first_field=first("Actual first CORNER address on FACE",ix)
    size=g.node("Actual source mesh domain size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    F=g.output(size,"Face Count")
    init=store_face(g,"Initialize unknown actual common feasibility",src,TRI_NGON_COMMON_FEASIBLE,-1)
    if runtime:
        # If the actual native child set is accepted, or the polygon is
        # unmatched, feasibility cannot affect the public class. Avoid DP.
        need=and_all(g,"Only unresolved paired n-gons need common feasibility",
            g.compare("Actual n-gon","GREATER_EQUAL",Nface,5,"INT"),
            read_point(g,"Actual general scope",TRI_GENERAL_SCOPE,"INT"),
            read_point(g,"Actual pair",TRI_MATCH_RECIPROCAL,"INT"),
            g.compare("Distinct polygon","NOT_EQUAL",mate_field,ix,"INT"),
            read_point(g,"Actual native emission",TRI_NGON_EMITTED,"INT"),
            g.compare("Native compatibility not certified","NOT_EQUAL",read_point(g,"Actual native compatibility",TRI_NGON_NATIVE_OK,"INT"),1,"INT"))
        address="Z_Bend_FeasibilityFace"
        candidate=store_face(g,"Original pending FACE identity",src,address,ix)
        n=g.node("One record per required proof","GeometryNodeMeshToPoints",mode="FACES")
        g.wire(n,Mesh=candidate,Selection=need)
        v=g.node("Private feasibility records","GeometryNodePointsToVertices");g.wire(v,Points=g.output(n,"Points"))
        candidate=g.output(v,"Mesh")
        size_n=g.node("Required common proof count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(size_n,Geometry=candidate);F=g.output(size_n,"Point Count")
    ri,ro,prev=repeat_geo(g,"Solve each actual polygon correspondence",F,init)
    j=g.output(ri,"Iteration")
    if runtime:
        j=sample("Actual pending FACE identity",candidate,"POINT","INT",read_point(g,"Pending FACE address",address,"INT"),j)
    mate=read("Current actual reciprocal FACE","FACE","INT",mate_field,j)
    shift=read("Current actual reversal shift","FACE","INT",shift_field,j)
    n=read("Current actual boundary count","FACE","INT",Nface,j)
    a0=read("Current actual first corner","FACE","INT",first_field,j)
    b0=read("Actual mate first corner","FACE","INT",first_field,mate)
    A_N=read("Actual current oriented normal","FACE","FLOAT_VECTOR",normal,j)
    B_N=read("Actual mate oriented normal","FACE","FLOAT_VECTOR",normal,mate)
    simple=read_point(g,"Actual simple planar scope",TRI_SIMPLE_SCOPE,"INT")
    context=and_all(g,"Distinct certified reciprocal simple polygons in diagnostic table range",
        read("Current actual correspondence certificate","FACE","INT",read_point(g,"Current general scope certificate",TRI_GENERAL_SCOPE,"INT"),j),
        read("Current actual reciprocal certificate","FACE","INT",read_point(g,"Actual reciprocal",TRI_MATCH_RECIPROCAL,"INT"),j),
        read("Current polygon is actual simple","FACE","INT",simple,j),
        read("Mate polygon is actual simple","FACE","INT",simple,mate),
        g.compare("Distinct reciprocal polygon","NOT_EQUAL",mate,j,"INT"),
        g.compare("Actual polygon has three or more corners","GREATER_EQUAL",n,3,"INT"),
        g.compare("Diagnostic table size only","LESS_EQUAL",n,32,"INT"))
    N=g.switch("Safe table size in supported scope","INT",context,3,n)
    # Private point table, no changes to user topology. Contiguous address
    # a*N+b is exact for the diagnostic N<=32 bound.
    line=g.node("Private interval table vertices","GeometryNodeMeshLine");g.wire(line,Count=g.math("Private table size","MULTIPLY",N,N))
    a=g.math("Table start ordinal","FLOOR",g.math("Table address divided by count","DIVIDE",ix,N))
    b=g.math("Table end ordinal","MODULO",ix,N)
    span=g.math("Table interval span","SUBTRACT",b,a)
    base=and_all(g,"Digitally exact empty/adjacent interval cases",
        g.compare("Nonnegative table interval","GREATER_EQUAL",span,0.),g.compare("At most one boundary edge","LESS_EQUAL",span,1.))
    attr="Z_Bend_DPFeasible"
    table=store_point(g,"Initialize private interval table",g.output(line,"Mesh"),attr,"INT",base)
    si,so,prior_span=repeat_geo(g,"Increasing polygon subchain spans",g.math("Number of nontrivial spans","SUBTRACT",N,2.),table)
    current_span=g.math("Current interval span","ADD",g.output(si,"Iteration"),2.)
    ki,ko,prior_k=repeat_geo(g,"All internal triangle split ordinals",N,prior_span)
    k=g.output(ki,"Iteration")
    old=read_point(g,"Previously established interval feasibility",attr,"INT")
    def cell(key,u,v):
        address=g.math(key+" table address","ADD",g.math(key+" row","MULTIPLY",u,N),v)
        return sample(key+" feasibility",prior_k,"POINT","INT",old,address)
    left=cell("Left subinterval",a,k);right=cell("Right subinterval",k,b)
    def pt(key,start,ordinal,reverse=False):
        u=ordinal
        if reverse:
            u=g.math(key+" actual reversed ordinal","MODULO",g.math(key+" positive reversal offset","SUBTRACT",
                g.math(key+" shift plus count","ADD",shift,N),ordinal),N)
        return read(key+" real final corner","CORNER","FLOAT_VECTOR",pos,g.math(key+" actual corner address","ADD",start,u))
    A,B,C=(pt(key,a0,v) for key,v in (("Own i",a),("Own k",k),("Own j",b)))
    U,V,W=(pt(key,b0,v,True) for key,v in (("Mate i",a),("Mate k",k),("Mate j",b)))
    def orient(key,p,q,r,norm):
        return vdot(g,key+" oriented area",g.vector_math(key+" cross","CROSS_PRODUCT",
            g.vector_math(key+" first vector","SUBTRACT",q,p),g.vector_math(key+" second vector","SUBTRACT",r,p)),norm)
    own=orient("Own actual triangle",A,B,C,A_N);other=orient("Actual reversed mate triangle",U,W,V,B_N)
    possible=and_all(g,"One common valid combinatorial triangle and both subchains",
        g.compare("Current increasing interval span","EQUAL",span,current_span),
        g.compare("Split after left endpoint","GREATER_THAN",k,a),
        g.compare("Split before right endpoint","LESS_THAN",k,b),left,right,
        g.compare("Strict positive own actual area","GREATER_THAN",own,0.),
        g.compare("Strict positive reversed mate actual area","GREATER_THAN",other,0.))
    out=store_point(g,"Record existence without selecting quality",prior_k,attr,"INT",g.boolean("Already feasible or current witness","OR",old,possible))
    g.wire(ko,Geometry=out);g.wire(so,Geometry=g.output(ko,"Geometry"))
    answer=sample("Root interval feasibility",g.output(so,"Geometry"),"POINT","INT",old,g.math("Root final corner index","SUBTRACT",N,1.))
    result=g.switch("Uncertified is not impossible","INT",context,-1,answer)
    old_answer=read_point(g,"Previously recorded polygon feasibility",TRI_NGON_COMMON_FEASIBLE,"INT")
    out=store_face(g,"Write current actual reciprocal feasibility",prev,TRI_NGON_COMMON_FEASIBLE,
        g.switch("Only current actual polygon","INT",g.compare("Current original FACE index","EQUAL",ix,j,"INT"),old_answer,result))
    g.wire(ro,Geometry=out);g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


TRI_DIAG_SCOPE = "Z_Bend_DiagonalScope"
TRI_DIAG_MASK = "Z_Bend_DiagonalMask"
TRI_COMMON_MASK = "Z_Bend_CommonMask"
TRI_SELF_MASK = "Z_Bend_SelfInvariantMask"


def build_quad_diagonal_witness(bpy, *, runtime=False):
    """D11 diagnostic planar quad feasibility, then actual reciprocal mask.
    No selected quality metric or final triangulation plan yet. Planarity
    tolerance is a private experimental fixture input, never a public input.
    A nonplanar / degenerate footprint is outside this witness, not Beauty.
    """
    g,i,o=stage(bpy,"D11 Planar quad diagonal witness",(("geo","Quad cycles with actual correspondence","GEO"),
        ("tol","Diagnostic planarity distance","FLOAT")),(("mesh","Face feasibility evidence","GEO"),))
    src=i["geo"]
    ix=g.output(g.node("Actual FACE index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    pos=g.output(g.node("Actual final positions","GeometryNodeInputPosition"),"Position")
    pts=[]
    for k in range(4):
        c=g.node("Cyclic corner "+str(k),"GeometryNodeCornersOfFace")
        g.wire(c,Face_Index=ix,Weights=ix,Sort_Index=k)
        n=g.node("Read actual final corner "+str(k),"GeometryNodeSampleIndex",data_type="FLOAT_VECTOR",domain="CORNER",clamp=False)
        g.wire(n,Geometry=src,Value=pos,Index=g.output(c,"Corner Index"));pts.append(g.output(n,"Value"))
    def delta(key,j,k):return g.vector_math(key,"SUBTRACT",pts[k],pts[j])
    def tri(key,j,k,l):
        return g.vector_math(key,"CROSS_PRODUCT",delta(key+" e1",j,k),delta(key+" e2",j,l))
    a=tri("Triangle 012",0,1,2);b=tri("Triangle 023",0,2,3)
    c=tri("Triangle 123",1,2,3);d=tri("Triangle 130",1,3,0)
    N=g.vector_math("Oriented polygon area vector","ADD",a,b)
    n=g.node("Unit polygon orientation","ShaderNodeVectorMath",operation="NORMALIZE");g.put(n.inputs[0],N);unit=g.output(n,"Vector")
    checks=[g.compare("Exactly four actual corners","EQUAL",count,4,"INT"),g.compare("Usable oriented area","GREATER_THAN",vlength(g,"Area vector length",N),0.),
        g.compare("Nonnegative diagnostic tolerance","GREATER_EQUAL",i["tol"],0.)]
    for k in range(1,4):
        dist=g.math("Absolute corner plane distance "+str(k),"ABSOLUTE",vdot(g,"Signed corner plane distance "+str(k),delta("Corner plane relative "+str(k),0,k),unit))
        checks.append(g.compare("Within diagnostic plane "+str(k),"LESS_EQUAL",dist,i["tol"]))
    planar=and_all(g,"Planar quadrilateral witness",*checks)
    # For a real bent nonplanar quad, two nondegenerate triangles with
    # positive orientation in the polygon's own area projection constitute
    # a usable native diagonal. No geometry is projected or moved.
    if runtime:
        planar=and_all(g,"Quad has usable oriented projection",*checks[:3])
    def admissible(key,u,v):
        # Both oriented triangles are positive; across their common diagonal
        # the two triangle interiors are on opposite sides (simple footprint).
        return and_all(g,key,planar,g.compare(key+" first positive","GREATER_THAN",vdot(g,key+" first oriented area",u,unit),0.),
            g.compare(key+" second positive","GREATER_THAN",vdot(g,key+" second oriented area",v,unit),0.))
    d0=admissible("Valid diagonal 0-2",a,b);d1=admissible("Valid diagonal 1-3",c,d)
    def mask(key,u,v):
        return g.math(key,"ADD",u,g.switch(key+" second bit","INT",v,0,2))
    own=mask("Actual allowed diagonal mask",d0,d1)
    # A finite simple planar polygon must have one valid triangulation.
    # Zero here is an unresolved geometry/degeneracy witness, never a
    # product proof of no possible triangulation.
    scope=and_all(g,"Certified simple planar quad domain",planar,g.boolean("At least one valid diagonal","OR",d0,d1))
    out=store_face(g,"Store actual diagonal feasibility mask",src,TRI_DIAG_MASK,own)
    out=store_face(g,"Store geometric witness domain",out,TRI_DIAG_SCOPE,scope)
    mate=read_point(g,"Other face index",TRI_MATCH_FACE,"INT")
    shift=read_point(g,"Reciprocal cyclic shift",TRI_MATCH_SHIFT,"INT")
    paired=read_point(g,"Actual reciprocal cycle",TRI_MATCH_RECIPROCAL,"INT")
    own_mask=read_point(g,"Local geometric mask",TRI_DIAG_MASK,"INT")
    own_scope=read_point(g,"Local geometric scope",TRI_DIAG_SCOPE,"INT")
    def sample_mate(key,value):
        n=g.node(key,"GeometryNodeSampleIndex",data_type="INT",domain="FACE",clamp=False)
        g.wire(n,Geometry=out,Value=value,Index=mate);return g.output(n,"Value")
    other_mask=sample_mate("Other actual geometric mask",own_mask)
    other_scope=sample_mate("Other actual geometric scope",own_scope)
    def bit0(key,m):return g.compare(key,"EQUAL",g.math(key+" mod2","MODULO",m,2.),1.)
    def bit1(key,m):return g.compare(key,"GREATER_EQUAL",m,2,"INT")
    b0=bit0("Other has 0-2",other_mask);b1=bit1("Other has 1-3",other_mask)
    odd=g.compare("Reflection swaps native diagonals","EQUAL",g.math("Cyclic shift parity","MODULO",shift,2.),1.)
    o0=g.switch("Mate diagonal corresponding to local 0-2","BOOLEAN",odd,b0,b1)
    o1=g.switch("Mate diagonal corresponding to local 1-3","BOOLEAN",odd,b1,b0)
    ok=and_all(g,"Both certified planar reciprocal quads",paired,own_scope,other_scope)
    C0=and_all(g,"First common diagonal",ok,bit0("Local has 0-2",own_mask),o0)
    C1=and_all(g,"Second common diagonal",ok,bit1("Local has 1-3",own_mask),o1)
    common=mask("Actual pair common mask",C0,C1)
    self_pair=and_all(g,"Same actual face with reciprocal match",ok,g.compare("Face reflects to itself","EQUAL",ix,mate,"INT"))
    invariant=g.switch("Only invariant central diagonals","INT",and_all(g,"Central and does not swap",self_pair,g.boolean("Reflection retains diagonal parity","NOT",odd)),0,common)
    # Store separate diagnostics; never use common mask alone as planner.
    out=store_face(g,"Store paired common mask",out,TRI_COMMON_MASK,common)
    out=store_face(g,"Store central invariant mask",out,TRI_SELF_MASK,invariant)
    g.put(g.ins(o,"mesh"),out)
    return g


def triangulate_native(g,key,geometry,selection,quad_method,*,ngon_method="BEAUTY"):
    """Native emitter only, never a Python topology edit or fallback solver."""
    n=g.node(key,"GeometryNodeTriangulate")
    for prop,label,value in (("quad_method","Quad Method",quad_method),("ngon_method","N-gon Method",ngon_method)):
        if hasattr(n,prop):
            try:
                setattr(n,prop,value)
                if getattr(n,prop)==value:continue
            except (TypeError,ValueError,AttributeError):pass
        set_menu(n,label,value,value.replace("_"," ").title(),value.replace("_"," ").capitalize())
    g.wire(n,Mesh=geometry,Selection=selection)
    if n.inputs.get("Minimum Vertices"):g.wire(n,Minimum_Vertices=4)
    return g.output(n,"Mesh")


TRI_BEAUTY_PARENT = "Z_Bend_BeautyParent"
TRI_BEAUTY_CORNER = "Z_Bend_BeautyCorner"
TRI_BEAUTY_CODE = "Z_Bend_BeautyCode"


def build_quad_beauty_witness(bpy):
    """Read the real native Beauty diagonal without changing source topology.

    FACE address and CORNER ordinal identify lineage, never choose the
    diagonal by index. Only quads are triangulated on a diagnostic branch.
    The two native child triangles must be the complementary masks 7+13
    (0-2) or 11+14 (1-3). Anything else yields an uncertified class 0.
    """
    g,i,o=stage(bpy,"D11 Native Beauty diagonal witness",(("geo","Actual final geometry","GEO"),),
        (("mesh","Original mesh with Beauty witness","GEO"),("native","Diagnostic native quad triangles","GEO")))
    src=i["geo"]
    ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual FACE corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    quad=g.compare("Original four corner FACE","EQUAL",count,4,"INT")
    parent=store_face(g,"Capture current FACE address",src,TRI_BEAUTY_PARENT,ix)
    fc=g.node("Actual FACE of each corner","GeometryNodeFaceOfCorner")
    g.wire(fc,Corner_Index=ix)
    start=g.node("First actual corner address","GeometryNodeCornersOfFace")
    g.wire(start,Face_Index=g.output(fc,"Face Index"),Weights=ix,Sort_Index=0)
    ordinal=g.math("Local cyclic corner ordinal","SUBTRACT",ix,g.output(start,"Corner Index"))
    attr=g.node("Capture CORNER ordinal","GeometryNodeStoreNamedAttribute",data_type="INT",domain="CORNER")
    g.wire(attr,Geometry=parent,Name=TRI_BEAUTY_CORNER,Value=ordinal)
    marked=g.output(attr)
    native=triangulate_native(g,"Actual Beauty on diagnostic quads",marked,quad,"BEAUTY")
    g.put(g.ins(o,"native"),native)
    # Evaluate CORNER ordinals on the actual triangulated diagnostic geometry.
    # The bitset uses tiny exactly represented integers, not geometry keys.
    old=read_point(g,"Read preserved actual corner ordinal",TRI_BEAUTY_CORNER,"INT")
    weights=0
    for k in range(4):
        x=g.compare("Ordinal "+str(k),"EQUAL",old,k,"INT")
        weights=g.switch("Ordinal bit "+str(k),"INT",x,weights,1<<k)
    # Sum the presence bits of distinct ordinals. Separately certify that
    # every ordinal occurs at most once and all three corners are in range.
    face=g.output(fc,"Face Index")
    bits=[];distinct=[]
    for k in range(4):
        a=g.node("Count child corners with ordinal "+str(k),"GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
        g.wire(a,Value=g.compare("Child ordinal equals "+str(k),"EQUAL",old,k,"INT"),Group_ID=face)
        n=g.output(a,"Total")
        distinct.append(g.compare("No repeated ordinal "+str(k),"LESS_EQUAL",n,1,"INT"))
        bits.append(g.switch("Present ordinal bit "+str(k),"INT",g.compare("Contains ordinal "+str(k),"EQUAL",n,1,"INT"),0,1<<k))
    mask=0
    for k,bit in enumerate(bits):mask=g.math("Combine ordinal presence bits "+str(k),"ADD",mask,bit)
    total=g.node("Count corners with valid ordinal","GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
    g.wire(total,Value=g.compare("Ordinal inside range","GREATER_THAN",weights,0,"INT"),Group_ID=face)
    ok=and_all(g,"Valid native triangle ordinal set",g.compare("Child is a triangle","EQUAL",count,3,"INT"),
        g.compare("Three valid ordinals","EQUAL",g.output(total,"Total"),3,"INT"),*distinct)
    child_mask=g.switch("Only valid child ordinal mask","FLOAT",ok,0.,mask)
    native_parent=read_point(g,"Read native child parent",TRI_BEAUTY_PARENT,"INT")
    size=g.node("Source face count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    initial=store_face(g,"Initialize no witnessed choice",src,TRI_BEAUTY_CODE,0)
    ri,ro,previous=repeat_geo(g,"Read native children per source FACE",g.output(size,"Face Count"),initial)
    j=g.output(ri,"Iteration")
    child_group=g.compare("This FACE parent address","EQUAL",native_parent,j,"INT")
    def statistic(key,value):
        n=g.node(key,"GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
        g.wire(n,Geometry=native,Selection=child_group,Attribute=value);return g.output(n,"Sum")
    n=statistic("Number of actual child faces",1.)
    summed=statistic("Sum of actual child masks",child_mask)
    two=g.compare("Exactly two native child triangles","EQUAL",n,2.)
    d0=and_all(g,"Witness native diagonal 0-2",two,g.compare("Complementary masks 7 and 13","EQUAL",summed,20.))
    d1=and_all(g,"Witness native diagonal 1-3",two,g.compare("Complementary masks 11 and 14","EQUAL",summed,25.))
    code=g.switch("Classify actual native diagonal","INT",d0,g.switch("Second diagonal witness","INT",d1,0,2),1)
    current=and_all(g,"Only original quad being read",quad,g.compare("On this original FACE","EQUAL",ix,j,"INT"))
    oldcode=read_point(g,"Retain already witnessed FACE choice",TRI_BEAUTY_CODE,"INT")
    result=store_face(g,"Write verified choice on immutable topology",previous,TRI_BEAUTY_CODE,g.switch("Update one current quad","INT",current,oldcode,code))
    g.wire(ro,Geometry=result)
    g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


def build_triangulation(bpy):
    """D11 scoped native emitter. Not the symmetric correspondence solver.
    FACE plan 0=existing triangle, 1=known 0-2 quad diagonal,
    2=known 1-3 quad diagonal, 3=explicitly authorized Beauty.
    Caller must certify the actual geometric plan; an absent/incomplete
    classification cannot silently fall back to Beauty.
    """
    g,i,o=stage(bpy,"D11 Native triangulation emitter",
        (("geo","Post-support selected mesh","GEO"),("valid_in","Upstream valid","BOOL"),
         ("enabled","Triangulate","BOOL"),("method","Method index","INT"),("plan_valid","Certified complete plan","BOOL")),
        (("mesh","Triangulated candidate","GEO"),("valid","Triangulation valid","BOOL")))
    count=g.output(g.node("Polygon vertex count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    triangle=g.compare("Already a triangle","EQUAL",count,3,"INT")
    quad=g.compare("Exactly four corners","EQUAL",count,4,"INT")
    polygon=g.compare("Four or more corners","GREATER_EQUAL",count,4,"INT")
    a=g.node("Read certified FACE diagonal plan","GeometryNodeInputNamedAttribute",data_type="INT")
    g.wire(a,Name=TRI_PLAN);code=g.output(a,"Attribute")
    choices=[g.compare("Plan code "+str(k),"EQUAL",code,k,"INT") for k in range(4)]
    valid_tri=and_all(g,"Valid triangle class",triangle,choices[0])
    valid_quad=and_all(g,"Valid quad class",quad,g.boolean("Either explicit diagonal","OR",choices[1],choices[2]))
    valid_beauty=and_all(g,"Authorized Beauty class",polygon,choices[3])
    good=g.boolean("Any valid polygon class","OR",valid_tri,g.boolean("Valid nontriangle class","OR",valid_quad,valid_beauty))
    stat=g.node("Detect incomplete or illegal FACE plan","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
    g.wire(stat,Geometry=i["geo"],Attribute=g.switch("Illegal class indicator","FLOAT",and_all(g,"Known FACE class",good,g.output(a,"Exists")),1.,0.))
    known=and_all(g,"Complete certified diagonal plan",i["plan_valid"],
        g.compare("No invalid class","EQUAL",g.output(stat,"Max"),0.))
    src=i["geo"]
    planned=src
    for k,mode in ((1,"FIXED"),(2,"FIXED_ALTERNATE"),(3,"BEAUTY")):
        sel=and_all(g,"Emit assigned class "+str(k),choices[k],quad if k<3 else polygon)
        planned=triangulate_native(g,"Emit certified "+mode,planned,sel,mode)
    beauty=triangulate_native(g,"Native all-face Beauty",src,polygon,"BEAUTY")
    is_beauty=g.compare("Beauty method","EQUAL",i["method"],0,"INT")
    sym=g.compare("Symmetric method","EQUAL",i["method"],1,"INT")
    alt=g.compare("Symmetric Alternate method","EQUAL",i["method"],2,"INT")
    planned_ok=and_all(g,"Known symmetric mode and plan",g.boolean("Known symmetric method","OR",sym,alt),known)
    active_ok=g.boolean("Valid active emission","OR",is_beauty,planned_ok)
    valid=and_all(g,"Valid enabled or exact bypass",i["valid_in"],
        g.boolean("Disabled or valid triangulation","OR",g.boolean("Triangulate disabled","NOT",i["enabled"]),active_ok))
    active=g.switch("Choose native Beauty or certified plan","GEOMETRY",is_beauty,planned,beauty)
    result=g.switch("Disabled leaves all topology unchanged","GEOMETRY",i["enabled"],src,active)
    g.put(g.ins(o,"mesh"),empty_when(g,"No invalid partial triangulation",valid,result))
    g.put(g.ins(o,"valid"),valid)
    return g


def build_forced_quad_symmetry(bpy,pairing,feasibility,emitter):
    """D11 native end-to-end diagnostic Symmetric for forced planar quads.

    Only cases with a unique admissible mirrored diagonal are fully proved
    here. Existing triangles pass. Two candidates, n-gons, unmatched pairs,
    nonplanarity and unresolved self-symmetric choices BLOCK this scoped
    candidate, rather than being falsely called impossible or Beauty.
    Reflection planes and experimental tolerances explicitly supplied.
    """
    g,i,o=stage(bpy,"D11 Forced quad Symmetric witness",
        (("geo","Post-support selected mesh","GEO"),("valid_in","Trusted upstream","BOOL"),
         ("source_sum","Source interval a+b","FLOAT"),("origin","Final reflection origin","VECTOR"),
         ("normal","Final reflection normal","VECTOR"),("match_tol","Experimental match distance","FLOAT"),
         ("plane_tol","Experimental plane distance","FLOAT")),
        (("mesh","Native symmetry witness mesh","GEO"),("valid","Complete forced plan valid","BOOL")))
    witness=g.call("Read actual reciprocal source and final cycles",pairing,geo=i["geo"],source_sum=i["source_sum"],
        origin=i["origin"],normal=i["normal"],tol=i["match_tol"])
    F=g.call("Check both actual planar polygons",feasibility,geo=witness["mesh"],tol=i["plane_tol"])
    geo=F["mesh"]
    count=g.output(g.node("Actual FACE corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    ix=g.output(g.node("Current FACE index","GeometryNodeInputIndex"),"Index")
    mate=read_point(g,"Read unique mirror candidate",TRI_MATCH_FACE,"INT")
    pair=read_point(g,"Read reciprocal pair witness",TRI_MATCH_RECIPROCAL,"INT")
    sc=read_point(g,"Read planar geometric scope",TRI_DIAG_SCOPE,"INT")
    common=read_point(g,"Read actual common diagonal mask",TRI_COMMON_MASK,"INT")
    invariant=read_point(g,"Read self invariant mask",TRI_SELF_MASK,"INT")
    same=g.compare("Central self pair","EQUAL",ix,mate,"INT")
    candidate=g.switch("Use invariant mask only for central face","INT",same,common,invariant)
    d0=g.compare("Only first diagonal feasible","EQUAL",candidate,1,"INT")
    d1=g.compare("Only second diagonal feasible","EQUAL",candidate,2,"INT")
    forced=and_all(g,"Actual reciprocal certified forced quad",g.compare("Quad boundary","EQUAL",count,4,"INT"),
        pair,sc,g.boolean("Exactly one permitted diagonal","OR",d0,d1))
    triangle=g.compare("Existing triangle","EQUAL",count,3,"INT")
    good=g.boolean("Every face in forced scope","OR",triangle,forced)
    code=g.switch("Unique diagonal code on quad","INT",forced,-1,candidate)
    code=g.switch("Existing triangles code zero","INT",triangle,code,0)
    stat=g.node("Validate all FACE classifications","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
    g.wire(stat,Geometry=geo,Attribute=g.switch("Illegal scope bit","FLOAT",good,1.,0.))
    certified=and_all(g,"Only fully forced symmetric plans",i["valid_in"],g.compare("All actual face classes certified","EQUAL",g.output(stat,"Max"),0.))
    planned=store_face(g,"Assign actual native diagonal choice",geo,TRI_PLAN,code)
    result=g.call("Native certified diagonal emission",emitter,geo=planned,valid_in=i["valid_in"],enabled=True,method=1,plan_valid=certified)
    g.put(g.ins(o,"mesh"),result["mesh"]);g.put(g.ins(o,"valid"),result["valid"])
    return g


TRI_NGON_NATIVE_OK = "Z_Bend_NgonNativeOK"
TRI_NGON_EMITTED = "Z_Bend_NgonEmitted"
TRI_NGON_CHILD_HITS = "Z_Bend_NgonChildHits"
TRI_NGON_CHILD_SCOPE = "Z_Bend_NgonChildScope"


TRI_FAN_ORIGINAL = "Z_Bend_FanOriginalPosition"


def build_convex_pair_fan_pose(bpy):
    """Candidate only: a strict convex reciprocal pair with isolated vertices.

    Every non-root proxy point lies on a convex parabola above the fan root.
    The interior is below that chain; non-root nonboundary diagonals lie
    outside the proxy polygon. Native CLIP must choose a fan. We still check
    the actual reflected child sets and restore exact carried POINT positions.
    No proxy is applied to shared vertices, unmatched, central or concave faces.
    """
    g,i,o=stage(bpy,"D11 Isolated convex reciprocal fan pose",(("geo","Certified original polygons","GEO"),),
                 (("mesh","Private posed native input","GEO"),))
    src=i["geo"]
    ix=g.output(g.node("Original domain index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Original point position","GeometryNodeInputPosition"),"Position")
    count=g.output(g.node("Original polygon boundary count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    fc=g.node("Original corner face and ordinal","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    face=g.output(fc,"Face Index");ordinal=g.output(fc,"Index in Face")
    vc=g.node("Corner incident point","GeometryNodeVertexOfCorner");g.wire(vc,Corner_Index=ix)
    neighbors=g.node("Original point face incidence","GeometryNodeInputMeshVertexNeighbors")
    def sample(key,domain,kind,value,address):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=src,Value=value,Index=address);return g.output(n,"Value")
    def corner(key,f,weight):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=f,Weights=weight,Sort_Index=0)
        return g.output(n,"Corner Index")
    first=corner("Original first corner",ix,ix)
    incidence=sample("Original corner point face incidence","POINT","INT",g.output(neighbors,"Face Count"),g.output(vc,"Vertex Index"))
    bad=g.compare("Shared corner point","NOT_EQUAL",incidence,1,"INT")
    acc=g.node("Count shared points per face","GeometryNodeAccumulateField",data_type="INT",domain="CORNER")
    g.wire(acc,Value=bad,Group_ID=face)
    isolated=g.compare("Original face has only isolated points","EQUAL",sample("Original face shared point count","CORNER","INT",g.output(acc,"Total"),first),0,"INT")
    mate=read_point(g,"Reciprocal original face address",TRI_MATCH_FACE,"INT")
    pair=read_point(g,"Original unique reciprocal cycle",TRI_MATCH_RECIPROCAL,"INT")
    convex=read_point(g,"Original strict convex certificate",TRI_CONVEX_SCOPE,"INT")
    eligible=and_all(g,"Both distinct convex faces have isolated points",pair,convex,isolated,
        g.compare("At least five original corners","GREATER_EQUAL",count,5,"INT"),
        g.compare("Distinct reciprocal polygons","NOT_EQUAL",mate,ix,"INT"),
        sample("Reciprocal polygon convex certificate","FACE","INT",convex,mate),
        sample("Reciprocal polygon isolated vertices","FACE","BOOLEAN",isolated,mate))
    # Choose the master on the smaller source-X side so the fan root is
    # geometrically stable under FACE/POINT indexing permutations.
    sx,sy,sz=g.xyz("Original source corner coordinate",read_point(g,"Source lineage position",TRI_SOURCE,"FLOAT_VECTOR"))
    remote_x=sample("Mirror face source center X","FACE","FLOAT",sx,mate)
    choose_own=g.compare("Source center on canonical smaller X side","LESS_THAN",sx,remote_x)
    different=g.compare("Distinct source center X","NOT_EQUAL",sx,remote_x)
    master=g.switch("Canonical master face","INT",choose_own,mate,ix)
    # Rank using source X, then Z, then Y, with other candidates excluded.
    min_x=sample("Actual least X on this corner's face","CORNER","FLOAT",sx,corner("Least source X corner",face,sx))
    x_ok=g.compare("Source X tied with actual minimum","EQUAL",sx,min_x)
    z_weight=g.switch("Only source X minima compete on Z","FLOAT",x_ok,3.402823e38,sz)
    min_z=sample("Actual least Z among X minima","CORNER","FLOAT",sz,corner("Least source Z among X minima",face,z_weight))
    xz_ok=and_all(g,"X and Z minima",x_ok,g.compare("Source Z tied with minimum","EQUAL",sz,min_z))
    y_weight=g.switch("Only source XZ minima compete on Y","FLOAT",xz_ok,3.402823e38,sy)
    root_corner=corner("Canonical master geometric root",master,y_weight)
    root=sample("Master root boundary ordinal","CORNER","INT",ordinal,root_corner)
    shift=read_point(g,"Reversal correspondence",TRI_MATCH_SHIFT,"INT")
    safe_count=g.math("Safe polygon corner count","MAXIMUM",count,3.)
    reversed_root=g.math("Reflected master ordinal","MODULO",g.math("Positive reverse root","SUBTRACT",g.math("Count plus shift","ADD",count,shift),root),safe_count)
    face_root=g.switch("Matched actual root ordinal","INT",choose_own,reversed_root,root)
    good=and_all(g,"Safe isolated strict convex pair",eligible,different)
    # Read the only incident face and corner explicitly in POINT context.
    cv=g.node("Point's unique incident corner","GeometryNodeCornersOfVertex")
    g.wire(cv,Vertex_Index=ix,Weights=0.,Sort_Index=0)
    c=g.output(cv,"Corner Index")
    f=sample("Point's original face","CORNER","INT",face,c)
    k=sample("Point's original ordinal","CORNER","INT",ordinal,c)
    n=sample("Point's original face corner count","FACE","INT",count,f)
    r=sample("Point's face matched root","FACE","INT",face_root,f)
    use=and_all(g,"Pose only original isolated points of eligible face",
        g.compare("Point has exactly one incident face","EQUAL",g.output(neighbors,"Face Count"),1,"INT"),
        sample("Original face eligibility","FACE","BOOLEAN",good,f))
    t=g.math("Cyclic ordinal from fan root","MODULO",g.math("Positive cyclic offset","SUBTRACT",g.math("Ordinal plus count","ADD",k,n),r),g.math("Safe point polygon count","MAXIMUM",n,3.))
    x=g.math("Parabola X","SUBTRACT",g.math("Scale parabola to [-1,1]","MULTIPLY",2.,g.math("Normalized non-root ordinal","DIVIDE",g.math("Exclude root ordinal","SUBTRACT",t,1.),g.math("Safe n minus two","MAXIMUM",g.math("Non-root span","SUBTRACT",n,2.),1.))),1.)
    y=g.math("Parabola height","MULTIPLY",x,x)
    proxy=g.switch("Fan root or unique parabola chain","VECTOR",g.compare("Fan root","EQUAL",t,0.),g.combine("Parabola proxy",x,y,0.),(0.,-2.,0.))
    snapshot=store_point(g,"Capture original position exactly",src,TRI_FAN_ORIGINAL,"FLOAT_VECTOR",pos)
    posed=g.set_position("Pose isolated certified convex pair only",snapshot,g.switch("Keep every other point","VECTOR",use,pos,proxy))
    g.put(g.ins(o,"mesh"),posed);return g


def build_ngon_native_witness(bpy, *, ngon_method="BEAUTY", only_ngons=False, runtime=False, fan_pose=None):
    """Actual reflected native n-gon triangles on certified convex domain.

    Record original FACE and CORNER identities prior to native operation.
    Every emitted triangle must match exactly one triangle on the actual
    reciprocal polygon after reversing its original corner ordinals.
    Verify counts n-2 and complete child evidence on both parents.
    Native incompatibility is not a proof of impossible triangulation.
    """
    g,i,o=stage(bpy,"D11 Actual n-gon "+ngon_method+(" fan" if fan_pose else "")+" compatibility witness",
        (("geo","Actual general cycles and convex certificates","GEO"),),
        (("mesh","Original FACE with native compatibility evidence","GEO"),("native","Actual diagnostic triangles","GEO")))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    fc=g.node("Actual parent of each original corner","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    def first(key,f):
        n=g.node(key,"GeometryNodeCornersOfFace");g.wire(n,Face_Index=f,Weights=ix,Sort_Index=0);return g.output(n,"Corner Index")
    ordinal=g.math("Original actual cyclic corner ordinal","SUBTRACT",ix,first("First original CORNER of parent",g.output(fc,"Face Index")))
    parent=store_face(g,"Capture actual original FACE identity",src,TRI_BEAUTY_PARENT,ix)
    n=g.node("Capture actual cyclic CORNER ordinal","GeometryNodeStoreNamedAttribute",domain="CORNER",data_type="INT")
    marked=g.output(g.wire(n,Geometry=parent,Name=TRI_BEAUTY_CORNER,Value=ordinal))
    polygon=g.compare("Only requested nontriangle polygons","GREATER_EQUAL",count,5 if only_ngons else 4,"INT")
    if fan_pose:
        marked=g.call("Private isolated convex fan pose",fan_pose,geo=marked)["mesh"]
    native=triangulate_native(g,"Actual native "+ngon_method,marked,polygon,"BEAUTY",ngon_method=ngon_method)
    if fan_pose:
        native=g.set_position("Exact original positions from native POINT lineage",native,
            read_point(g,"Carried unposed point position",TRI_FAN_ORIGINAL,"FLOAT_VECTOR"))
    size=g.node("Actual triangulated mesh sizes","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=native)
    F=g.output(size,"Face Count")
    def sample(key,geo,domain,kind,value,address):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=geo,Value=value,Index=address);return g.output(n,"Value")
    own_parent=read_point(g,"Actual original parent on native child",TRI_BEAUTY_PARENT,"INT")
    own_ord=read_point(g,"Actual native child corner ordinal",TRI_BEAUTY_CORNER,"INT")
    n_original=sample("Original actual parent size",src,"FACE","INT",count,own_parent)
    mate=sample("Original actual parent mirror address",src,"FACE","INT",read_point(g,"Original reciprocal face",TRI_MATCH_FACE,"INT"),own_parent)
    shift=sample("Original actual parent reversal shift",src,"FACE","INT",read_point(g,"Original actual reversal",TRI_MATCH_SHIFT,"INT"),own_parent)
    own_ok=sample("Original parent reciprocal and convex scope",src,"FACE","INT",
        and_all(g,"Original pair is certified convex",read_point(g,"Actual general context",TRI_GENERAL_SCOPE,"INT"),
            read_point(g,"Actual reciprocal general pair",TRI_MATCH_RECIPROCAL,"INT"),
            True if runtime else read_point(g,"Actual strict convex certificate",TRI_CONVEX_SCOPE,"INT")),own_parent)
    def corner(key,face,k):
        n=g.node(key+" actual corner","GeometryNodeCornersOfFace");g.wire(n,Face_Index=face,Weights=ix,Sort_Index=k)
        return sample(key+" actual inherited ordinal",native,"CORNER","INT",own_ord,g.output(n,"Corner Index"))
    A=[corner("Actual child A "+str(k),ix,k) for k in range(3)]
    valid_child=and_all(g,"Actual valid child ordinal set",g.compare("Native child exactly triangle","EQUAL",count,3,"INT"),
        *(g.compare("Original ordinal nonnegative "+str(k),"GREATER_EQUAL",a,0,"INT") for k,a in enumerate(A)),
        *(g.compare("Original ordinal inside boundary "+str(k),"LESS_THAN",a,n_original,"INT") for k,a in enumerate(A)),
        *(g.compare("Distinct ordinal "+str(k),"NOT_EQUAL",A[k],A[(k+1)%3],"INT") for k in range(3)))
    C=[g.math("Reflect original ordinal "+str(k),"MODULO",g.math("Positive reversal offset "+str(k),"SUBTRACT",
         g.math("Shift plus original count "+str(k),"ADD",shift,n_original),a),g.math("Safe original size "+str(k),"MAXIMUM",n_original,1.))
       for k,a in enumerate(A)]
    initial=store_face(g,"Initialize native child hit count",native,TRI_NGON_CHILD_HITS,0)
    initial=store_face(g,"Record actual child ordinal certification",initial,TRI_NGON_CHILD_SCOPE,valid_child)
    def private_addresses(key,mesh,selection):
        attr="Z_Bend_NgonNativeAddress"
        marked=store_face(g,key+" original actual FACE address",mesh,attr,ix)
        points=g.node(key+" selected FACE records","GeometryNodeMeshToPoints",mode="FACES")
        g.wire(points,Mesh=marked,Selection=selection)
        v=g.node(key+" private address vertices","GeometryNodePointsToVertices")
        g.wire(v,Points=g.output(points,"Points"))
        table=g.output(v,"Mesh")
        size=g.node(key+" address count","GeometryNodeAttributeDomainSize",component="MESH")
        g.wire(size,Geometry=table)
        return table,g.output(size,"Point Count"),read_point(g,key+" actual address",attr,"INT")
    if runtime and only_ngons:
        children,F,child_address=private_addresses("Actual n-gon children",native,
            and_all(g,"Only child triangles of a five-plus parent",
                g.compare("Native child triangle","EQUAL",count,3,"INT"),
                g.compare("Native child n-gon parent","GREATER_EQUAL",n_original,5,"INT")))
    ri,ro,prev=repeat_geo(g,"Every actual native triangle candidate",F,initial)
    B=g.output(ri,"Iteration")
    if runtime and only_ngons:
        B=sample("Actual n-gon child FACE",children,"POINT","INT",child_address,B)
    candidate_parent=sample("Actual candidate original FACE",native,"FACE","INT",own_parent,B)
    candidate_count=sample("Actual candidate boundary count",native,"FACE","INT",count,B)
    Q=[corner("Actual candidate B "+str(k),B,k) for k in range(3)]
    matches=[]
    for k,c in enumerate(C):
        same=False
        for l,q in enumerate(Q):same=g.boolean(f"Compare reflected {k} to candidate {l}","OR",same,g.compare(f"Ordinal equality {k} {l}","EQUAL",c,q,"INT"))
        matches.append(same)
    hit=and_all(g,"Actual reflected child set present",own_ok,valid_child,
        g.compare("Candidate is actual mate FACE child","EQUAL",mate,candidate_parent,"INT"),
        g.compare("Candidate is triangle","EQUAL",candidate_count,3,"INT"),*matches)
    old=read_point(g,"Previous native child hit count",TRI_NGON_CHILD_HITS,"INT")
    out=store_face(g,"Accumulate actual reflected native child hit",prev,TRI_NGON_CHILD_HITS,g.math("Add native child match","ADD",old,hit))
    g.wire(ro,Geometry=out);witness=g.output(ro,"Geometry")
    g.put(g.ins(o,"native"),witness)
    orig_size=g.node("Actual original FACE count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(orig_size,Geometry=src)
    initial=store_face(g,"Initialize original native compatible evidence",src,TRI_NGON_NATIVE_OK,0)
    initial=store_face(g,"Initialize actual emission evidence",initial,TRI_NGON_EMITTED,0)
    parent_count=g.output(orig_size,"Face Count")
    if runtime and only_ngons:
        parents,parent_count,parent_address=private_addresses("Actual n-gon parents",src,
            g.compare("Only original n-gon parent","GREATER_EQUAL",count,5,"INT"))
    ri,ro,prev=repeat_geo(g,"Verify actual native children per original FACE",parent_count,initial)
    j=g.output(ri,"Iteration")
    if runtime and only_ngons:
        j=sample("Actual n-gon parent FACE",parents,"POINT","INT",parent_address,j)
    own=read_point(g,"Actual native child parent identity",TRI_BEAUTY_PARENT,"INT")
    selection=g.compare("Child of current original FACE","EQUAL",own,j,"INT")
    ok=and_all(g,"Actual child origin and unique reflected match",read_point(g,"Actual child scope",TRI_NGON_CHILD_SCOPE,"INT"),
        g.compare("One actual reflected native triangle","EQUAL",read_point(g,"Completed native child hits",TRI_NGON_CHILD_HITS,"INT"),1,"INT"))
    def stat(key,value):
        n=g.node(key,"GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT");g.wire(n,Geometry=witness,Selection=selection,Attribute=value)
        return g.output(n,"Sum")
    total=stat("Number of actual native triangles for parent",1.)
    good=stat("Number of unique actual reflected child triangles",ok)
    nverts=sample("Actual current original polygon size",src,"FACE","INT",count,j)
    expected=g.math("Expected original triangle count","SUBTRACT",nverts,2.)
    complete=and_all(g,"Every actual original child triangle is uniquely mirrored",g.compare("Expected native child count","EQUAL",total,expected),
        g.compare("Every child certified","EQUAL",total,good))
    old=read_point(g,"Previous original native compatibility",TRI_NGON_NATIVE_OK,"INT")
    out=store_face(g,"Store parent actual child-set compatibility",prev,TRI_NGON_NATIVE_OK,
        g.switch("Update only current original FACE","INT",g.compare("Current FACE address","EQUAL",ix,j,"INT"),old,complete))
    # The exact native output also verifies real triangle count and
    # inherited source corner ordinals for authorized unmatched faces.
    correct_count=g.compare("Expected emitted child count","EQUAL",total,expected)
    ordinals=stat("Number of valid native child ordinal sets",read_point(g,"Actual child ordinal scope only",TRI_NGON_CHILD_SCOPE,"INT"))
    emitted=and_all(g,"Actual child count and ordinal evidence",correct_count,g.compare("All children valid ordinals","EQUAL",ordinals,total))
    old_emit=read_point(g,"Previous native emission evidence",TRI_NGON_EMITTED,"INT")
    out=store_face(g,"Write actual emission certificate",out,TRI_NGON_EMITTED,
        g.switch("Update emission evidence for current FACE","INT",g.compare("Emission FACE address","EQUAL",ix,j,"INT"),old_emit,emitted))
    g.wire(ro,Geometry=out)
    result=g.output(ro,"Geometry")
    own=read_point(g,"Actual own complete native child set",TRI_NGON_NATIVE_OK,"INT")
    mate=read_point(g,"Actual original reciprocal mate",TRI_MATCH_FACE,"INT")
    remote=sample("Actual mate complete native child set",result,"FACE","INT",own,mate)
    own_scope=and_all(g,"Both certified convex actual reciprocal parents",
        read_point(g,"Actual general cycle context",TRI_GENERAL_SCOPE,"INT"),read_point(g,"Actual reciprocal cycle",TRI_MATCH_RECIPROCAL,"INT"),
        True if runtime else read_point(g,"Actual own convex certificate",TRI_CONVEX_SCOPE,"INT"),
        True if runtime else sample("Actual mate convex certificate",src,"FACE","INT",read_point(g,"Actual mate convex flag",TRI_CONVEX_SCOPE,"INT"),mate))
    # -1: unproved scope, 0: valid convex scope but native mismatch, 1:
    # actual native triangles match; no general product quality policy.
    result=store_face(g,"Store reciprocal native n-gon compatibility class",result,TRI_NGON_NATIVE_OK,
        g.switch("Actual native class or unknown scope","INT",own_scope,-1,g.boolean("Both actual native child sets compatible","AND",own,remote)))
    g.put(g.ins(o,"mesh"),result)
    return g


# Host-proved uniquely triangulatable diagnostic proxy templates. Each
# tuple is (n, exact integer CCW proxy points, unique triangles in local
# cyclic ordinal order). Complete dihedral coverage for 5<=n<=8 only.
# No runtime Python geometry; constants populate a private GN atlas.
TRI_PROXY_ATLAS = (
    (5, ((15, 3), (7, 9), (5, 11), (7, 3), (10, 6)), ((1, 2, 3), (1, 3, 4), (0, 1, 4))),
    (6, ((10, 4), (8, 4), (3, 9), (2, 1), (15, 4), (7, 13)), ((1, 2, 3), (0, 1, 3), (0, 3, 4), (0, 4, 5))),
    (6, ((3, 12), (6, 8), (1, 14), (3, 6), (13, 12), (8, 11)), ((1, 2, 3), (1, 3, 4), (1, 4, 5), (0, 1, 5))),
    (6, ((0, 10), (5, 7), (5, 2), (10, 13), (11, 14), (5, 9)), ((1, 2, 3), (3, 4, 5), (1, 3, 5), (0, 1, 5))),
    (7, ((15, 1), (13, 14), (3, 5), (6, 7), (10, 8), (7, 3), (2, 4)), ((1, 2, 3), (1, 3, 4), (0, 1, 4), (0, 4, 5), (0, 5, 6))),
    (7, ((3, 14), (7, 6), (3, 2), (15, 0), (14, 15), (9, 2), (10, 12)), ((3, 4, 5), (2, 3, 5), (1, 2, 5), (1, 5, 6), (0, 1, 6))),
    (7, ((6, 5), (8, 10), (11, 2), (12, 3), (6, 14), (3, 6), (7, 10)), ((1, 2, 3), (1, 3, 4), (4, 5, 6), (1, 4, 6), (0, 1, 6))),
    (7, ((9, 10), (12, 0), (13, 6), (14, 10), (0, 12), (7, 10), (1, 3)), ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6))),
    (8, ((5, 12), (8, 14), (1, 15), (6, 13), (5, 13), (1, 1), (7, 11), (9, 11)), ((1, 2, 3), (0, 1, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (0, 6, 7))),
    (8, ((3, 12), (4, 9), (5, 12), (11, 11), (7, 0), (12, 9), (13, 5), (11, 14)), ((0, 1, 2), (3, 4, 5), (5, 6, 7), (3, 5, 7), (2, 3, 7), (0, 2, 7))),
    (8, ((15, 1), (13, 9), (11, 8), (12, 12), (2, 15), (2, 3), (4, 8), (8, 11)), ((0, 1, 2), (4, 5, 6), (4, 6, 7), (3, 4, 7), (2, 3, 7), (0, 2, 7))),
    (8, ((6, 5), (5, 4), (6, 7), (11, 0), (11, 8), (12, 15), (1, 6), (7, 0)), ((2, 3, 4), (2, 4, 5), (2, 5, 6), (1, 2, 6), (1, 6, 7), (0, 1, 7))),
    (8, ((9, 8), (1, 14), (8, 1), (2, 0), (8, 0), (12, 5), (8, 6), (14, 6)), ((2, 3, 4), (2, 4, 5), (2, 5, 6), (1, 2, 6), (0, 1, 6), (0, 6, 7))),
    (8, ((5, 5), (1, 14), (0, 0), (9, 7), (14, 9), (8, 8), (15, 12), (9, 15)), ((0, 1, 2), (0, 2, 3), (3, 4, 5), (0, 3, 5), (5, 6, 7), (0, 5, 7))),
    (8, ((2, 8), (13, 0), (10, 3), (9, 15), (7, 11), (5, 9), (1, 8), (7, 1)), ((0, 1, 2), (2, 3, 4), (2, 4, 5), (0, 2, 5), (0, 5, 6), (0, 6, 7))),
    (8, ((3, 11), (6, 8), (3, 7), (10, 4), (12, 14), (7, 11), (2, 12), (9, 10)), ((1, 2, 3), (5, 6, 7), (4, 5, 7), (3, 4, 7), (1, 3, 7), (0, 1, 7))),
    (8, ((3, 0), (10, 3), (2, 14), (10, 13), (0, 15), (3, 12), (4, 1), (2, 5)), ((2, 3, 4), (2, 4, 5), (1, 2, 5), (1, 5, 6), (0, 1, 6), (0, 6, 7))),
    (8, ((13, 14), (13, 6), (11, 11), (9, 6), (2, 15), (7, 3), (1, 0), (14, 6)), ((1, 2, 3), (3, 4, 5), (1, 3, 5), (5, 6, 7), (1, 5, 7), (0, 1, 7))),
    (8, ((6000, -7919), (1000, 8000), (5000, -4849), (4000, -5764), (2000, -7024), (0, -8000), (7000, -8000), (3000, 8000)), ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (0, 6, 7))),
    (8, ((5000, 6222), (6000, 8000), (0, -1731), (1000, -1825), (2000, -8000), (3000, -2947), (4000, -3977), (7000, -8000)), ((0, 1, 2), (0, 2, 3), (3, 4, 5), (0, 3, 5), (0, 5, 6), (0, 6, 7))),
)

def index_vector_table(g,key,index,rows):
    """Construction-time constants; selection is a native field at runtime."""
    n=g.node(key,"GeometryNodeIndexSwitch",data_type="VECTOR")
    n.index_switch_items.clear()
    for _ in rows:n.index_switch_items.new()
    g.wire(n,Index=index)
    for j,v in enumerate(rows):g.put(socket(n.inputs,str(j)),v)
    return g.output(n,"Output")


def build_proxy_atlas_witness(bpy):
    """Finite diagnostic exact plan-to-proxy lookup, no product cap.

    Each n=5..8 has every labeled triangulation in the atlas. A plan mask
    is exact: one bit per nonboundary cyclic diagonal in (a,b) order.
    Python expands verified construction-time constants only, not mesh
    data. Runtime selects native table entry by exact (n,mask) and emits
    the appropriate oriented ordered proxy point positions in GN.
    """
    g,i,o=stage(bpy,"D11 Finite exact proxy atlas witness",
        (("n","Actual polygon boundary count","INT"),("mask","Certified desired diagonal bitset","INT")),
        (("proxy","Private exact ordered proxy coordinates","GEO"),("valid","Exact finite atlas lookup","BOOL")))
    # Enumerate construction-time static dihedral aliases, not user mesh
    # geometry. A reflected alias reflects proxy X as well as cyclic order.
    rows={};positions=[]
    for t,(n,P,T) in enumerate(TRI_PROXY_ATLAS):
        positions.extend([(float(x),float(y),0.) for x,y in P]+[(0.,0.,0.)]*(8-n))
        bits={(a,b):j for j,(a,b) in enumerate((a,b) for a in range(n) for b in range(a+2,n) if (a,b)!=(0,n-1))}
        for sign in (1,-1):
            for shift in range(n):
                edges={}
                for tri in T:
                    q=[(sign*a+shift)%n for a in tri]
                    for a,b in zip(q,q[1:]+q[:1]):
                        d=tuple(sorted((a,b)));edges[d]=edges.get(d,0)+1
                mask=sum(1<<bits[e] for e,c in edges.items() if c==2)
                assert len([e for e,c in edges.items() if c==2])==n-3
                rows.setdefault((n,mask),(float(t),float(shift),float(sign)))
    assert len(rows)==193
    keys=sorted(rows)
    record_keys=[(float(n),float(m%4096),float(m//4096)) for n,m in keys]
    values=[rows[k] for k in keys]
    ix=g.output(g.node("Actual private table row index","GeometryNodeInputIndex"),"Index")
    line=g.node("All exact labeled plan lookup rows","GeometryNodeMeshLine");g.wire(line,Count=len(keys))
    table=g.set_position("Make exact integer lookup coordinates",g.output(line,"Mesh"),index_vector_table(g,"Static exact plan keys",ix,record_keys))
    n=i["n"];mask=i["mask"]
    query=g.combine("Exact requested private plan identity",n,g.math("Requested mask low digits","MODULO",mask,4096.),
        g.math("Requested mask high digits","FLOOR",g.math("Requested mask quotient","DIVIDE",mask,4096.)))
    nearest=g.node("Find exact finite plan table candidate","GeometryNodeSampleNearest",domain="POINT")
    g.wire(nearest,Geometry=table,Sample_Position=query);j=g.output(nearest,"Index")
    pos=g.output(g.node("Exact private lookup record coordinates","GeometryNodeInputPosition"),"Position")
    actual=sample_point(g,"Read actual candidate identity",table,pos,j,"FLOAT_VECTOR")
    valid=and_all(g,"Exact existing finite table identity",g.compare("Mask not negative","GREATER_EQUAL",mask,0,"INT"),
        g.compare("Diagnostic 20-bit exact mask range","LESS_THAN",mask,1048576,"INT"),
        g.compare("Finite atlas includes this exact requested key","EQUAL",vdist(g,"Actual lookup key residual",actual,query),0.))
    rec=index_vector_table(g,"Static template alias records",j,values)
    t,shift,sign=g.xyz("Read native template alias",rec)
    count=g.switch("Safe finite diagnostic boundary count","INT",valid,5,n)
    line=g.node("Private actual ordered proxy boundary","GeometryNodeMeshLine");g.wire(line,Count=count)
    k=g.math("Inverse actual template ordinal","MODULO",g.math("Nonnegative inverse template ordinal","ADD",count,
        g.math("Inverse signed ordinal","MULTIPLY",sign,g.math("Subtract template shift","SUBTRACT",ix,shift))),count)
    address=g.math("Exact template coordinate row","ADD",g.math("Base template address","MULTIPLY",t,8.),k)
    Q=index_vector_table(g,"Static proxy template coordinates",address,positions)
    X,Y,Z=g.xyz("Selected actual proxy vertex",Q)
    Q=g.combine("Restore oriented cyclic order",g.math("Reflect template X for reversed cyclic alias","MULTIPLY",sign,X),Y,Z)
    proxy=g.set_position("Emit ordered exact diagnostic proxy",g.output(line,"Mesh"),Q)
    g.put(g.ins(o,"proxy"),empty_when(g,"No unsupported or nonexact lookup",valid,proxy));g.put(g.ins(o,"valid"),valid)
    return g


TRI_PROXY_ORIGINAL_POINT = "Z_Bend_ProxyOriginalPoint"


def build_native_polygon_proxy_witness(bpy, *, ngon_method="CLIP"):
    """Diagnostic only: native one-face triangulation via a supplied proxy.

    Snapshot exact POINT positions on the original mesh. Temporarily set
    the vertices of one actual polygon to a private proxy boundary with
    identical cyclic vertex correspondence. Native Triangulate selection
    is ONLY that FACE. Restore every original position from its native
    carried POINT field. No separation/rejoin, weld, new vertex or custom
    UV/material transfer. Proxy construction and arbitrary-plan control
    are NOT implemented in this marked witness.
    """
    g,i,o=stage(bpy,"D11 Native one-polygon proxy "+ngon_method,
        (("geo","Actual connected mesh","GEO"),("proxy","Private ordered proxy boundary points","GEO"),("face","Actual selected polygon address","INT"),
         ("valid_in","Independently certified proxy and original plan","BOOL")),
        (("mesh","Restored actual native topology","GEO"),("posed","Diagnostic temporary proxy pose","GEO"),("valid","Scoped witness valid","BOOL")))
    src=i["geo"];proxy=i["proxy"];target=i["face"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Actual POINT Position","GeometryNodeInputPosition"),"Position")
    size=g.node("Actual original mesh sizes","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=src)
    qs=g.node("Actual proxy boundary size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(qs,Geometry=proxy)
    count=g.output(g.node("Actual original boundary count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    def sample(key,geo,domain,kind,v,addr):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False);g.wire(n,Geometry=geo,Value=v,Index=addr);return g.output(n,"Value")
    n=sample("Actual selected boundary length",src,"FACE","INT",count,target)
    qn=g.output(qs,"Point Count")
    valid=and_all(g,"Explicit certified proxy scope",i["valid_in"],
        g.compare("Actual target face nonnegative","GREATER_EQUAL",target,0,"INT"),
        g.compare("Actual target face within mesh","LESS_THAN",target,g.output(size,"Face Count"),"INT"),
        g.compare("Only n-gon trial","GREATER_EQUAL",n,5,"INT"),
        g.compare("Actual proxy boundary length equals source","EQUAL",n,qn,"INT"))
    original=store_point(g,"Snapshot exact original POINT positions",src,TRI_PROXY_ORIGINAL_POINT,"FLOAT_VECTOR",pos)
    fc=g.node("Actual incident FACE of CORNER","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    face=g.output(fc,"Face Index")
    ordinal=g.output(fc,"Index in Face")
    cv=g.node("Choose incident corner of the target actual polygon","GeometryNodeCornersOfVertex")
    is_target=g.compare("Corner belongs to target polygon","EQUAL",face,target,"INT")
    # The actual selected polygon's incident corner receives lowest weight.
    g.wire(cv,Vertex_Index=ix,Weights=g.switch("Prefer target actual incident corner","FLOAT",is_target,1.,0.),Sort_Index=0)
    corner=g.output(cv,"Corner Index")
    has=g.compare("Actual point has incident corner","GREATER_THAN",g.output(cv,"Total"),0,"INT")
    f=sample("Read selected actual incident face",src,"CORNER","INT",face,corner)
    k=sample("Read actual selected cyclic ordinal",src,"CORNER","INT",ordinal,corner)
    on=and_all(g,"This POINT belongs to selected actual polygon",has,g.compare("Actual incident selected FACE","EQUAL",f,target,"INT"))
    Q=sample("Corresponding private proxy point",proxy,"POINT","FLOAT_VECTOR",pos,k)
    posed=g.set_position("Temporarily pose only selected polygon vertices",original,g.switch("Other positions unchanged","VECTOR",on,pos,Q))
    g.put(g.ins(o,"posed"),empty_when(g,"Only certified temporary diagnostic pose",valid,posed))
    selected=g.compare("Only actual selected FACE triangulated","EQUAL",ix,target,"INT")
    tri=triangulate_native(g,"Native single selected polygon triangulation",posed,selected,"BEAUTY",ngon_method=ngon_method)
    saved=read_point(g,"Exact native carried original POINT positions",TRI_PROXY_ORIGINAL_POINT,"FLOAT_VECTOR")
    restored=g.set_position("Restore original point positions exactly",tri,saved)
    g.put(g.ins(o,"mesh"),empty_when(g,"No invalid proxy output",valid,restored))
    g.put(g.ins(o,"valid"),valid)
    return g


TRI_CHOICE_STATUS = "Z_Bend_TriChoiceStatus"


def build_coordinate_order(bpy):
    """Shared face-field comparator for geometric diagonal ties."""
    g=Graph(bpy,"Z-Bend | Compare points","Compare points")
    for key in ("a","b"):
        g.interface(key,key.upper(),"VECTOR",field=True)
    for key in ("less","greater","equal"):
        g.interface(key,key.capitalize(),"BOOL","OUTPUT")
    inputs=g.inputs();outputs=g.outputs()
    a=g.outs(inputs,"a");b=g.outs(inputs,"b")
    x,y,z=g.xyz("Point A",a);u,v,w=g.xyz("Point B",b)
    same_x=g.compare("Same X","EQUAL",x,u);same_y=g.compare("Same Y","EQUAL",y,v)
    for key,op in (("less","LESS_THAN"),("greater","GREATER_THAN")):
        dx=g.compare(key+" X",op,x,u);dy=g.compare(key+" Y",op,y,v);dz=g.compare(key+" Z",op,z,w)
        yz=g.boolean(key+" XY tie","AND",same_y,dz)
        tied=g.boolean(key+" X tie","AND",same_x,g.boolean(key+" Y or Z","OR",dy,yz))
        g.put(g.ins(outputs,key),g.boolean(key+" result","OR",dx,tied))
    g.put(g.ins(outputs,"equal"),g.compare("Coincident","EQUAL",vdist(g,"Distance",a,b),0.))
    return g


def build_quad_symmetry_plan(bpy,pairing,feasibility,beauty=None, *, runtime=False, order=None):
    """Experimental D11 classification on the certified planar quad domain.

    0 existing triangle; 1 forced common diagonal; 2 mutually compatible
    native Beauty choice; 3 authorized unmatched/ambiguous native Beauty;
    4 proven no common planar diagonal; -1 unresolved. Native compatible
    choices are witnessed per evaluation, not a proof of stable quality ties.
    A trusted actual plane and complete source reference are prerequisites.
    """
    g,i,o=stage(bpy,"D11 Quad symmetric plan witness",
        (("geo","Actual post-support geometry","GEO"),("valid_in","Trusted upstream and reflection context","BOOL"),
         ("source_sum","Source interval a+b","FLOAT"),("origin","Actual reflection origin","VECTOR"),
         ("normal","Actual reflection normal","VECTOR"),("match_tol","Experimental match distance","FLOAT"),
         ("plane_tol","Experimental plane distance","FLOAT")),
        (("mesh","Actual FACE classification","GEO"),("valid","All face classes certified in scope","BOOL")))
    pair=g.call("Reciprocal face cycle",pairing,geo=i["geo"],source_sum=i["source_sum"],origin=i["origin"],normal=i["normal"],tol=i["match_tol"])
    mask=g.call("Actual common and invariant diagonals",feasibility,geo=pair["mesh"],tol=i["plane_tol"])
    # Production symmetric quads are solved directly. The historical
    # strict diagnostic still observes native Beauty for its old fixtures.
    src=mask["mesh"] if runtime else g.call("Witness actual native Beauty choice",beauty,geo=mask["mesh"])["mesh"]
    ix=g.output(g.node("Current face address","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual polygon corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    quad=g.compare("Quad boundary","EQUAL",count,4,"INT")
    triangle=g.compare("Preserve existing triangle","EQUAL",count,3,"INT")
    mate=read_point(g,"Read actual paired face",TRI_MATCH_FACE,"INT")
    shift=read_point(g,"Read actual cyclic reversal",TRI_MATCH_SHIFT,"INT")
    paired=read_point(g,"Read unique reciprocal witness",TRI_MATCH_RECIPROCAL,"INT")
    scope=read_point(g,"Read proven planar domain",TRI_DIAG_SCOPE,"INT")
    common=read_point(g,"Read common valid diagonal mask",TRI_COMMON_MASK,"INT")
    inv=read_point(g,"Read central invariant mask",TRI_SELF_MASK,"INT")
    ref=g.node("Required actual source CORNER reference","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR");g.wire(ref,Name=TRI_SOURCE)
    context=and_all(g,"Defined trusted diagnostic reflection",i["valid_in"],
        g.compare("Nonzero final plane normal","GREATER_THAN",vlength(g,"Final normal length",i["normal"]),0.),
        g.compare("Nonnegative match distance","GREATER_EQUAL",i["match_tol"],0.),
        g.compare("Nonnegative plane distance","GREATER_EQUAL",i["plane_tol"],0.))
    usable=and_all(g,"Complete source reference on planar quad",quad,scope,g.output(ref,"Exists"),context)
    self_pair=g.compare("Actual central self pair","EQUAL",ix,mate,"INT")
    candidate=g.switch("Central polygon uses invariant feasibility","INT",self_pair,common,inv)
    B0=g.compare("Only first admissible","EQUAL",candidate,1,"INT");B1=g.compare("Only second admissible","EQUAL",candidate,2,"INT")
    forced=and_all(g,"Geometrically forced mirror class",usable,paired,g.boolean("Exactly one geometric choice","OR",B0,B1))
    def other(key,val):
        n=g.node(key,"GeometryNodeSampleIndex",data_type="INT",domain="FACE",clamp=False)
        g.wire(n,Geometry=src,Value=val,Index=mate);return g.output(n,"Value")
    odd=g.compare("Reflection swaps diagonal parity","EQUAL",g.math("Actual reversal parity","MODULO",shift,2.),1.)
    # The public route tests complete corner cycles in BOTH spaces. A missing
    # or ambiguous pair is Beauty under R105, even for a nonplanar quad.
    # Historical diagnostic fixtures retain their stricter planar-only scope.
    unmatched_scope=and_all(g,"Actual quad source and reflection available",quad,g.output(ref,"Exists"),context) if runtime else usable
    unmatched=and_all(g,"Genuine missing or ambiguous reciprocal pair",unmatched_scope,g.boolean("No unique reciprocal witness","NOT",paired))
    no_common=and_all(g,"Distinct pair proved no common planar diagonal",usable,paired,
        g.boolean("Not central self polygon","NOT",self_pair),other("Mate planar scope",scope),
        g.compare("No jointly valid planar diagonal","EQUAL",common,0,"INT"))
    decisions=[("Unmatched",unmatched,3,3),("No common",no_common,4,3)]
    if not runtime:
        code=read_point(g,"Read observed native choice",TRI_BEAUTY_CODE,"INT")
        remote=other("Mate native code",code)
        target=g.switch("Native code reflected by cyclic parity","INT",odd,code,g.math("Other native diagonal code","SUBTRACT",3.,code))
        native_ok=and_all(g,"Known native diagonal",g.compare("Native code at least one","GREATER_EQUAL",code,1,"INT"),
            g.compare("Native code at most two","LESS_EQUAL",code,2,"INT"))
        compatible=and_all(g,"Both observed native choices satisfy reflection",usable,paired,native_ok,
            g.compare("Both geometric choices valid","EQUAL",candidate,3,"INT"),g.compare("Remote native is reflected local","EQUAL",remote,target,"INT"))
        decisions.append(("Compatible native",compatible,2,code))
    decisions.append(("Forced",forced,1,candidate))
    if runtime:
        # Give each reciprocal pair ONE geometric decision. Never require
        # native Beauty to discover a diagonal on an ordinary matched quad.
        source=g.output(ref,"Attribute")
        source_corners=[];final_corners=[]
        position=g.output(g.node("Actual choice final corner Position","GeometryNodeInputPosition"),"Position")
        for j in range(4):
            c=g.node("Actual choice corner "+str(j),"GeometryNodeCornersOfFace")
            g.wire(c,Face_Index=ix,Weights=ix,Sort_Index=j)
            for key,value,table in (("source",source,source_corners),("final",position,final_corners)):
                n=g.node("Read choice "+key+" corner "+str(j),"GeometryNodeSampleIndex",data_type="FLOAT_VECTOR",domain="CORNER",clamp=False)
                g.wire(n,Geometry=src,Value=value,Index=g.output(c,"Corner Index"))
                table.append(g.output(n,"Value"))
        if order is None:
            order=build_coordinate_order(bpy)
            order.finish()
        def compare_points(key,a,b):
            return g.call(key,order,a=a,b=b)
        # Each unordered corner pair supplies both strict directions. Equality leaves
        # neither corner uniquely least, even when the source cycles start differently.
        less={}
        for j in range(4):
            for k in range(j+1,4):
                src_order=compare_points(f"Source corners {j} and {k}",source_corners[j],source_corners[k])
                final_order=compare_points(f"Bent corners {j} and {k}",final_corners[j],final_corners[k])
                for left,right,key in ((j,k,"less"),(k,j,"greater")):
                    less[left,right]=g.boolean(f"Corner {left} before {right}","OR",src_order[key],
                        g.boolean(f"Bent tie {left} and {right}","AND",src_order["equal"],final_order[key]))
        tie_code=0
        for j in range(4):
            smallest=and_all(g,"Least corner "+str(j),*(less[j,k] for k in range(4) if k!=j))
            tie_code=g.switch("Geometric diagonal code "+str(j),"INT",smallest,tie_code,1+j%2)
        d0=vdist(g,"Actual first diagonal length",final_corners[0],final_corners[2])
        d1=vdist(g,"Actual second diagonal length",final_corners[1],final_corners[3])
        tie=g.compare("Exact diagonal length equality","EQUAL",d0,d1)
        shorter=g.switch("Shorter admissible diagonal","INT",g.compare("First shorter than second","LESS_THAN",d0,d1),2,1)
        preferred=g.switch("Direct geometric diagonal","INT",tie,shorter,tie_code)
        remote_preferred=other("Mate direct geometric diagonal",preferred)
        # Compare sorted source corner sets lexicographically. This orders
        # distinct paired polygons even if their source centroids have the
        # same X. The sorting network is independent of corner storage order.
        ordered=list(source_corners)
        for k,(j,l) in enumerate(((0,1),(2,3),(0,2),(1,3),(1,2))):
            p,q=ordered[j],ordered[l]
            swap=compare_points("Sort corners "+str(k),q,p)["less"]
            ordered[j]=g.switch("Sorted source low "+str(k),"VECTOR",swap,p,q)
            ordered[l]=g.switch("Sorted source high "+str(k),"VECTOR",swap,q,p)
        before=False;after=False;same=True
        for j,p in enumerate(ordered):
            n=g.node("Mate sorted source corner "+str(j),"GeometryNodeSampleIndex",data_type="FLOAT_VECTOR",domain="FACE",clamp=False)
            g.wire(n,Geometry=src,Value=p,Index=mate);q=g.output(n,"Value")
            pair_order=compare_points("Compare mirror corner "+str(j),p,q)
            before=g.boolean("Canonical earlier "+str(j),"OR",before,and_all(g,"First differing lower "+str(j),same,pair_order["less"]))
            after=g.boolean("Canonical later "+str(j),"OR",after,and_all(g,"First differing higher "+str(j),same,pair_order["greater"]))
            same=and_all(g,"Equal source prefix "+str(j),same,pair_order["equal"])
        reflected_remote=g.switch("Reflect mate chosen diagonal","INT",odd,remote_preferred,g.math("Other mate direct diagonal","SUBTRACT",3.,remote_preferred))
        own_known=g.compare("Local direct diagonal known","GREATER_THAN",preferred,0,"INT")
        mate_known=g.compare("Mate direct diagonal known","GREATER_THAN",remote_preferred,0,"INT")
        agree=and_all(g,"Equal corner sets already agree",own_known,mate_known,g.compare("Direct choices mirror","EQUAL",preferred,reflected_remote,"INT"))
        chosen=g.switch("Canonical pair direct choice","INT",after,reflected_remote,preferred)
        chosen_known=g.boolean("Unique canonical geometric decision","OR",
            and_all(g,"Canonical local decision",after,own_known),
            g.boolean("Mate or already mirrored equal sets","OR",and_all(g,"Canonical mate decision",before,mate_known),and_all(g,"Equal sets with matching choices",same,agree)))
        both=and_all(g,"Both common diagonals are feasible",usable,paired,g.compare("Two common valid diagonals","EQUAL",candidate,3,"INT"))
        choose_pair=and_all(g,"Ordinary mirrored quad pair solved directly",both,g.boolean("Distinct actual mate","NOT",self_pair),chosen_known)
        decisions.append(("Geometric pair decision",choose_pair,2,chosen))
        decisions.append(("Central invariant geometric decision",and_all(g,"Central invariant diagonal available",both,self_pair,own_known),2,preferred))
        # A central polygon whose reflection swaps diagonals cannot have
        # invariant triangulation without inserting a new vertex (R106).
        central=and_all(g,"Central face has no invariant diagonal",usable,paired,self_pair,
            g.compare("Central common feasible choices","GREATER_THAN",common,0,"INT"),
            g.compare("No invariant choice","EQUAL",inv,0,"INT"))
        decisions.append(("Central invariant impossible",central,4,3))
        central_choice=and_all(g,"Central admissible direct choice",central,own_known,
            g.compare("Both central choices feasible","EQUAL",common,3,"INT"))
        decisions.append(("Central geometric decision",central_choice,4,preferred))
    decisions.append(("Existing triangle",triangle,0,0))
    status=-1;plan=-1
    for tag,condition,kind,value in decisions:
        status=g.switch(tag+" diagnostic class","INT",condition,status,kind)
        plan=g.switch(tag+" emitter plan","INT",condition,plan,value)
    marked=store_face(g,"Store witnessed plan class",src,TRI_PLAN,plan)
    marked=store_face(g,"Store diagnostic reason per FACE",marked,TRI_CHOICE_STATUS,status)
    stat=g.node("Any unsupported FACE classification","GeometryNodeAttributeStatistic",data_type="FLOAT",domain="FACE")
    g.wire(stat,Geometry=marked,Attribute=g.switch("Unclassified face indicator","FLOAT",g.compare("Class unresolved","LESS_THAN",status,0,"INT"),0.,1.))
    valid=and_all(g,"All witnessed classes valid",context,g.compare("No unsupported face","EQUAL",g.output(stat,"Max"),0.))
    if runtime:
        written=read_point(g,"Actual written quad diagonal",TRI_PLAN,"INT")
        addressed=g.node("Read actual reciprocal written quad diagonal","GeometryNodeSampleIndex",domain="FACE",data_type="INT",clamp=False)
        g.wire(addressed,Geometry=marked,Value=written,Index=mate)
        expected=g.switch("Reflection of actual written diagonal","INT",odd,written,g.math("Other written diagonal","SUBTRACT",3.,written))
        sym_class=g.boolean("Actual symmetric quad class","OR",g.compare("Forced class","EQUAL",status,1,"INT"),g.compare("Direct class","EQUAL",status,2,"INT"))
        inconsistent=and_all(g,"A claimed mirrored diagonal must mirror",sym_class,
            g.compare("Written reflected diagonal mismatch","NOT_EQUAL",g.output(addressed,"Value"),expected,"INT"))
        check=g.node("Verify reciprocal concrete quad choices","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
        g.wire(check,Geometry=marked,Attribute=inconsistent)
        valid=and_all(g,"All real quad choices mirror",valid,g.compare("No inconsistent reciprocal choice","EQUAL",g.output(check,"Max"),0.))
    g.put(g.ins(o,"mesh"),marked);g.put(g.ins(o,"valid"),valid)
    return g


ALT_ROOT = "Z_Bend_AltRoot"
ALT_ALLOWED = "Z_Bend_AltAllowed"
ALT_PHASE = "Z_Bend_AltPhase"
ALT_CONFLICT = "Z_Bend_AltConflict"


def build_alternate_parity_witness(bpy):
    """R27 solve a certified strip adjacency graph, not actual strip extraction.

    Vertices stand for strips, mesh edges are certified actual neighboring
    strips; one geometrically identified root per component. Allowed mask
    bit0/bit1 is a common valid phase. Shortest unit edge distance from root
    yields candidate parity; all edges must satisfy opposite phase. If
    compatible, exactly two global phase possibilities exist per component.
    Class -1 means component must use ordinary Symmetric under R27; -2
    means input certification is incomplete, not mathematical conflict.
    """
    g,i,o=stage(bpy,"D11 Alternate component parity witness",
        (("geo","Certified adjacency graph of strips","GEO"),("valid_in","Actual strip graph certified","BOOL")),
        (("mesh","Per-strip phase evidence","GEO"),))
    src=i["geo"]
    root=g.node("Read uniquely identified geometric roots","GeometryNodeInputNamedAttribute",data_type="BOOLEAN")
    g.wire(root,Name=ALT_ROOT)
    mask=g.node("Read certified allowed phase mask","GeometryNodeInputNamedAttribute",data_type="INT")
    g.wire(mask,Name=ALT_ALLOWED)
    allowed=g.output(mask,"Attribute")
    island=g.node("Connected component of strip graph","GeometryNodeInputMeshIsland")
    island_id=g.output(island,"Island Index")
    N=sample_point(g,"Read component count",src,g.output(island,"Island Count"),0,"INT")
    path=g.node("Unit cost distance from component roots","GeometryNodeInputShortestEdgePaths")
    g.wire(path,End_Vertex=g.output(root,"Attribute"),Edge_Cost=1.)
    dist=g.output(path,"Total Cost")
    parity=g.math("Distance parity from geometric root","MODULO",dist,2.)
    is0=g.compare("At even root distance","EQUAL",parity,0.)
    only0=g.compare("Phase zero allowed","EQUAL",allowed,1,"INT")
    only1=g.compare("Phase one allowed","EQUAL",allowed,2,"INT")
    either=g.compare("Both phases allowed","EQUAL",allowed,3,"INT")
    # mask zero is a meaningful forced-masks conflict, not bad input.
    known=and_all(g,"Certified input mask exists",g.output(root,"Exists"),g.output(mask,"Exists"),
        g.compare("Mask not negative","GREATER_EQUAL",allowed,0,"INT"),g.compare("Mask within bits","LESS_EQUAL",allowed,3,"INT"))
    first=g.boolean("Base parity compatible","OR",either,g.switch("Phase mask by base parity","BOOLEAN",is0,only1,only0))
    second=g.boolean("Flipped parity compatible","OR",either,g.switch("Phase mask by inverse parity","BOOLEAN",is0,only0,only1))
    E=g.node("Actual strip adjacency edge endpoints","GeometryNodeInputMeshEdgeVertices")
    p=sample_point(g,"First strip distance parity",src,parity,g.output(E,"Vertex Index 1"),"FLOAT")
    q=sample_point(g,"Second strip distance parity",src,parity,g.output(E,"Vertex Index 2"),"FLOAT")
    edge_conflict=g.compare("Adjacent strips have identical parity","EQUAL",p,q)
    initial=store_point(g,"Initialize unresolved strip phase",src,ALT_PHASE,"INT",-2)
    initial=store_point(g,"Initialize unresolved strip reason",initial,ALT_CONFLICT,"INT",-2)
    ri,ro,previous=repeat_geo(g,"Solve independent strip components",N,initial)
    select=g.compare("Current connected component","EQUAL",island_id,g.output(ri,"Iteration"),"INT")
    def stat(key,domain,field):
        n=g.node(key,"GeometryNodeAttributeStatistic",domain=domain,data_type="FLOAT")
        g.wire(n,Geometry=src,Selection=select,Attribute=field);return g.output(n,"Sum")
    roots=stat("Count roots in current component","POINT",g.switch("Root as number","FLOAT",g.output(root,"Attribute"),0.,1.))
    invalid=stat("Unknown phase records in component","POINT",g.switch("Unknown record as number","FLOAT",known,1.,0.))
    valid=and_all(g,"Certified graph and unique geometric root",i["valid_in"],g.compare("Exactly one root","EQUAL",roots,1.),
        g.compare("All phase records known","EQUAL",invalid,0.))
    odd=stat("Count actual conflicting adjacency edges","EDGE",g.switch("Conflict edge indicator","FLOAT",edge_conflict,0.,1.))
    phase0=stat("Count incompatible base phases","POINT",g.switch("Base phase invalid","FLOAT",first,1.,0.))
    phase1=stat("Count incompatible flipped phases","POINT",g.switch("Flipped phase invalid","FLOAT",second,1.,0.))
    edge_ok=g.compare("Every edge has opposite parity","EQUAL",odd,0.)
    ok0=g.compare("Base phase satisfies every strip","EQUAL",phase0,0.)
    ok1=g.compare("Flipped phase satisfies every strip","EQUAL",phase1,0.)
    solvable=and_all(g,"Entire component has a feasible phase",edge_ok,g.boolean("At least one phase compatible","OR",ok0,ok1))
    # Diagnostic root phase zero preferred when both choices possible.
    phase=g.switch("Choose certified root phase","INT",ok0,g.math("Flip root phase","SUBTRACT",1.,parity),parity)
    phase=g.switch("Conflict uses ordinary Symmetric outside solver","INT",solvable,-1,phase)
    phase=g.switch("Uncertified is distinct from conflict","INT",valid,-2,phase)
    reason=g.switch("Forced mask or no conflict","INT",g.boolean("At least one phase","OR",ok0,ok1),2,0)
    reason=g.switch("Odd edge conflict takes precedence","INT",edge_ok,1,reason)
    reason=g.switch("Uncertified graph is not R27 conflict","INT",valid,-2,reason)
    old=read_point(g,"Previously solved phase",ALT_PHASE,"INT")
    why=read_point(g,"Previously solved reason",ALT_CONFLICT,"INT")
    result=store_point(g,"Store actual component phase",previous,ALT_PHASE,"INT",g.switch("Modify only current component phase","INT",select,old,phase))
    result=store_point(g,"Store actual component conflict",result,ALT_CONFLICT,"INT",g.switch("Modify only current component reason","INT",select,why,reason))
    g.wire(ro,Geometry=result)
    g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


ALT_ELIGIBLE = "Z_Bend_AltEligible"
ALT_LO = "Z_Bend_AltSourceLo"
ALT_HI = "Z_Bend_AltSourceHi"
ALT_CODE0 = "Z_Bend_AltCode0"
ALT_ADJ_TYPE = "Z_Bend_AltEdgeType"
ALT_ADJ_A = "Z_Bend_AltFaceA"
ALT_ADJ_B = "Z_Bend_AltFaceB"
ALT_ADJ_COUNT = "Z_Bend_AltEdgeIncidence"


def build_regular_strip_witness(bpy, *, runtime=False):
    """R27 actual regular quad and shared edge extraction witness.

    Canonical positive source half only, two exact X stations per quad;
    actual reciprocal pair and planar common mask prerequisites. The
    transverse lexicographic phase orientation is diagnostic, not approved
    quality tie policy. Actual edge incidences classify longitudinal same
    strip vs transverse adjacent strips. No grouping by coordinates alone.
    """
    g,i,o=stage(bpy,"D11 Regular source strip edge witness",
        (("geo","Actual paired quad mesh","GEO"),("source_sum","Source interval a+b","FLOAT")),
        (("mesh","Actual regular FACE and EDGE records","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    mid=g.math("Source interval midpoint","MULTIPLY",i["source_sum"],.5)
    ref=g.node("Per-corner prepared source reference","GeometryNodeInputNamedAttribute",data_type="FLOAT_VECTOR");g.wire(ref,Name=TRI_SOURCE)
    refpos=g.output(ref,"Attribute")
    vertex=g.node("Actual vertex address of corner","GeometryNodeVertexOfCorner");g.wire(vertex,Corner_Index=ix)
    vindex=g.output(vertex,"Vertex Index")
    count=g.output(g.node("Actual face corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    def sample(key,geo,domain,kind,value,index):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=geo,Value=value,Index=index);return g.output(n,"Value")
    ps=[]
    for j in range(4):
        c=g.node("Actual source corner "+str(j),"GeometryNodeCornersOfFace")
        g.wire(c,Face_Index=ix,Weights=ix,Sort_Index=j)
        ps.append(g.xyz("Source reference components "+str(j),sample("Read source corner "+str(j),src,"CORNER","FLOAT_VECTOR",refpos,g.output(c,"Corner Index"))))
    x=[p[0] for p in ps]
    lo=x[0];hi=x[0]
    for j in range(1,4):
        lo=g.math("Minimum station "+str(j),"MINIMUM",lo,x[j]);hi=g.math("Maximum station "+str(j),"MAXIMUM",hi,x[j])
    def same_station_value(key,a,b):
        if runtime:
            return g.compare(key,"LESS_EQUAL",g.math(key+" absolute station difference","ABSOLUTE",g.math(key+" station difference","SUBTRACT",a,b)),TRI_MATCH_EPS)
        return g.compare(key,"EQUAL",a,b)
    low=[same_station_value("Corner at lower station "+str(j),x[j],lo) for j in range(4)]
    high=[same_station_value("Corner at upper station "+str(j),x[j],hi) for j in range(4)]
    def sum_bits(key,flags):
        result=0
        for j,b in enumerate(flags):result=g.math(key+" "+str(j),"ADD",result,b)
        return result
    nlo=sum_bits("Count lower station",low);nhi=sum_bits("Count upper station",high)
    adjacent=False
    for j in range(4):
        adjacent=g.boolean("Adjacent lower pair "+str(j),"OR",adjacent,g.boolean("Lower pair "+str(j),"AND",low[j],low[(j+1)%4]))
    def lex(key,j,k):
        _,y,z=ps[j];_,Y,Z=ps[k]
        return g.boolean(key+" less Y or Z tie","OR",g.compare(key+" less Y","LESS_THAN",y,Y),
            and_all(g,key+" Z tie",g.compare(key+" equal Y","EQUAL",y,Y),g.compare(key+" less Z","LESS_THAN",z,Z)))
    choose=[]
    for j in range(4):
        choose.append(and_all(g,"Canonical lower corner "+str(j),low[j],*(g.boolean(f"Other low {j} {k} resolved","OR",
            g.boolean(f"Other not lower {j} {k}","NOT",low[k]),lex(f"Lex {j} {k}",j,k)) for k in range(4) if k!=j)))
    code=0
    for j,b in enumerate(choose):code=g.switch("Geometric phase code "+str(j),"INT",b,code,1+j%2)
    reciprocal=read_point(g,"Actual reciprocal source pair",TRI_MATCH_RECIPROCAL,"INT")
    common=read_point(g,"Actual shared valid diagonal mask",TRI_COMMON_MASK,"INT")
    regular=and_all(g,"Regular canonical half quad",g.output(ref,"Exists"),reciprocal,
        g.compare("Some valid common diagonal","GREATER_THAN",common,0,"INT"),
        g.compare("Quad count","EQUAL",count,4,"INT"),g.compare("Positive station span","GREATER_THAN",g.math("Actual station span","SUBTRACT",hi,lo),2.*TRI_MATCH_EPS if runtime else 0.),
        g.compare("Two lower station vertices","EQUAL",nlo,2.),g.compare("Two upper station vertices","EQUAL",nhi,2.),adjacent,
        g.compare("On canonical half","GREATER_EQUAL",lo,g.math("Canonical tolerance threshold","SUBTRACT",mid,TRI_MATCH_EPS) if runtime else mid),g.compare("Unique transverse orientation","EQUAL",sum_bits("Unique lower chosen",choose),1.))
    # Actual face attributes; no change in topology.
    out=src
    for name,kind,value in ((ALT_LO,"FLOAT",lo),(ALT_HI,"FLOAT",hi),(ALT_ELIGIBLE,"INT",regular),
                            (ALT_CODE0,"INT",g.switch("Outside regular scope no phase","INT",regular,0,code))):
        n=g.node("Record "+name,"GeometryNodeStoreNamedAttribute",domain="FACE",data_type=kind);out=g.output(g.wire(n,Geometry=out,Name=name,Value=value))
    # Actual edge incidence, sample the two corners of the edge and their
    # FACE indices; no same-coordinate neighbor test.
    edge=g.node("Current actual edge vertex addresses","GeometryNodeInputMeshEdgeVertices")
    v0=g.output(edge,"Vertex Index 1");v1=g.output(edge,"Vertex Index 2")
    fc=g.node("Actual face address of corner","GeometryNodeFaceOfCorner");g.wire(fc,Corner_Index=ix)
    corners=[];faces=[]
    for j in range(2):
        n=g.node("Actual incident edge corner "+str(j),"GeometryNodeCornersOfEdge")
        g.wire(n,Edge_Index=ix,Weights=ix,Sort_Index=j)
        corners.append(g.output(n,"Corner Index"))
        if j==0:incidence=g.output(n,"Total")
        faces.append(sample("Incident FACE address "+str(j),src,"CORNER","INT",g.output(fc,"Face Index"),corners[-1]))
    def face_value(key,name,kind,face):return sample(key,out,"FACE",kind,read_point(g,key+" field",name,kind),face)
    A,B=faces
    e0=face_value("Eligible side A",ALT_ELIGIBLE,"INT",A);e1=face_value("Eligible side B",ALT_ELIGIBLE,"INT",B)
    alo=face_value("Source low A",ALT_LO,"FLOAT",A);ahi=face_value("Source high A",ALT_HI,"FLOAT",A)
    blo=face_value("Source low B",ALT_LO,"FLOAT",B);bhi=face_value("Source high B",ALT_HI,"FLOAT",B)
    two=g.compare("Exactly two actual incident corners","EQUAL",incidence,2,"INT")
    relevant=and_all(g,"Both adjacent actual regular faces",two,e0,e1,g.compare("Distinct actual face addresses","NOT_EQUAL",A,B,"INT"))
    # Recover both edge endpoint reference records on each actual face.
    # Validate next/previous corner against the original edge vertex IDs.
    records=[];edge_ok=[]
    for j,c in enumerate(corners):
        tag=f"Side {j}"
        a=sample(tag+" incident vertex",src,"CORNER","INT",vindex,c)
        is0=g.compare(tag+" corner is first edge vertex","EQUAL",a,v0,"INT")
        is1=g.compare(tag+" corner is second edge vertex","EQUAL",a,v1,"INT")
        other=g.switch(tag+" opposite edge endpoint","INT",is0,v0,v1)
        around=[]
        for offset,suf in ((1,"next"),(-1,"previous")):
            n=g.node(tag+" "+suf+" in boundary","GeometryNodeOffsetCornerInFace");g.wire(n,Corner_Index=c,Offset=offset)
            k=g.output(n,"Corner Index")
            around.append((k,g.compare(tag+" "+suf+" is other endpoint","EQUAL",sample(tag+" "+suf+" vertex",src,"CORNER","INT",vindex,k),other,"INT")))
        corner=g.switch(tag+" verified opposite corner","INT",around[0][1],around[1][0],around[0][0])
        ok=and_all(g,tag+" actual edge endpoint evidence",g.boolean(tag+" incident vertex valid","OR",is0,is1),
            g.boolean(tag+" exactly one neighbor","XOR",around[0][1],around[1][1]))
        edge_ok.append(ok)
        P=sample(tag+" base source reference",src,"CORNER","FLOAT_VECTOR",refpos,c)
        Q=sample(tag+" other source reference",src,"CORNER","FLOAT_VECTOR",refpos,corner)
        records.append((g.switch(tag+" ordered first endpoint","VECTOR",is0,Q,P),g.switch(tag+" ordered second endpoint","VECTOR",is0,P,Q)))
    same_ref=and_all(g,"Both edge endpoint source references agree exactly",*edge_ok,
        *(g.compare("Shared source endpoint "+str(j),"LESS_EQUAL",vdist(g,"Shared endpoint difference "+str(j),records[0][j],records[1][j]),TRI_MATCH_EPS if runtime else 0.) for j in range(2)))
    u=g.xyz("First shared endpoint source X",records[0][0])[0];v=g.xyz("Second shared endpoint source X",records[0][1])[0]
    same_station=same_station_value("Actual edge lies at one station",u,v)
    longitudinal=and_all(g,"Actual longitudinal same strip adjacency",relevant,same_ref,
        g.boolean("Spans two stations","NOT",same_station),same_station_value("Identical lower station",alo,blo),same_station_value("Identical upper station",ahi,bhi))
    abutting=g.boolean("Intervals meet at actual shared endpoint","OR",
        and_all(g,"A high B low",same_station_value("A upper equals B lower",ahi,blo),same_station_value("Actual shared station A high",u,ahi)),
        and_all(g,"B high A low",same_station_value("B upper equals A lower",bhi,alo),same_station_value("Actual shared station B high",u,bhi)))
    transverse=and_all(g,"Actual transverse adjacent strips",relevant,same_ref,same_station,abutting)
    edge_type=g.switch("Unsupported eligible adjacency","INT",relevant,0,-1)
    edge_type=g.switch("Longitudinal class","INT",longitudinal,edge_type,1)
    edge_type=g.switch("Transverse class","INT",transverse,edge_type,2)
    edge_type=g.switch("Nonmanifold diagnostic class","INT",g.compare("More than two incidences","GREATER_THAN",incidence,2,"INT"),edge_type,-2)
    for name,value in ((ALT_ADJ_TYPE,edge_type),(ALT_ADJ_COUNT,incidence),(ALT_ADJ_A,A),(ALT_ADJ_B,B)):
        n=g.node("Record edge "+name,"GeometryNodeStoreNamedAttribute",domain="EDGE",data_type="INT");out=g.output(g.wire(n,Geometry=out,Name=name,Value=value))
    g.put(g.ins(o,"mesh"),out)
    return g


ALT_STRIP_ID = "Z_Bend_AltStripId"


def build_strip_components_witness(bpy):
    """Native connectivity on certified longitudinal FACE adjacency only.

    Label propagation over actual shared edges. The integer label is a
    private address of a representative face, NOT a geometric root or a
    diagonal tie-break. The user's mesh topology remains unchanged.
    After at most F-1 synchronous rounds all adjacent labels in the same
    longitudinal component equal its minimum actual FACE address.
    """
    g,i,o=stage(bpy,"D11 Longitudinal connectivity witness",
        (("geo","Actual regular FACE and EDGE records","GEO"),),
        (("mesh","Actual mesh with strip membership","GEO"),))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    eligible=read_point(g,"Regular canonical FACE",ALT_ELIGIBLE,"INT")
    size=g.node("Actual source FACE count","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=src);N=g.output(size,"Face Count")
    initial=store_face(g,"One label per eligible FACE",src,ALT_STRIP_ID,
        g.switch("Outside scope has no strip","INT",eligible,-1,ix))
    ri,ro,prev=repeat_geo(g,"Propagate labels along actual longitudinal edges",N,initial)
    old=read_point(g,"Previous synchronous strip labels",ALT_STRIP_ID,"INT")
    kind=read_point(g,"Actual certified edge class",ALT_ADJ_TYPE,"INT")
    fa=read_point(g,"Actual incident FACE A",ALT_ADJ_A,"INT")
    fb=read_point(g,"Actual incident FACE B",ALT_ADJ_B,"INT")
    def sample(key,domain,field,address):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type="INT",clamp=False)
        g.wire(n,Geometry=prev,Value=field,Index=address);return g.output(n,"Value")
    label=old
    for j in range(4):
        key="Boundary side "+str(j)
        c=g.node(key+" actual corner","GeometryNodeCornersOfFace")
        g.wire(c,Face_Index=ix,Weights=ix,Sort_Index=j)
        edge=g.node(key+" actual incident edge","GeometryNodeEdgesOfCorner")
        g.wire(edge,Corner_Index=g.output(c,"Corner Index"))
        e=g.output(edge,"Next Edge Index")
        k=sample(key+" actual class","EDGE",kind,e)
        A=sample(key+" actual face A","EDGE",fa,e)
        B=sample(key+" actual face B","EDGE",fb,e)
        isA=g.compare(key+" current face is A","EQUAL",A,ix,"INT")
        isB=g.compare(key+" current face is B","EQUAL",B,ix,"INT")
        other=g.switch(key+" neighboring face","INT",isA,A,B)
        v=sample(key+" neighbor previous label","FACE",old,other)
        use=and_all(g,key+" certified longitudinal adjacency",eligible,
            g.compare(key+" longitudinal class","EQUAL",k,1,"INT"),g.boolean(key+" unique incidence","XOR",isA,isB),
            g.compare(key+" eligible neighbor","GREATER_EQUAL",v,0,"INT"),
            g.compare(key+" neighbor lower label","LESS_THAN",v,label,"INT"))
        label=g.switch(key+" propagate only valid minimum","INT",use,label,v)
    result=store_face(g,"Synchronous connected-strip labels",prev,ALT_STRIP_ID,label)
    g.wire(ro,Geometry=result);g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


def grouped_min(g,key,domain,kind,value,group):
    n=g.node(key,"GeometryNodeFieldMinAndMax",data_type=kind,domain=domain)
    g.wire(n,Value=value,Group_ID=group)
    return g.output(n,"Min")


def build_strip_components_grouped(bpy):
    """Exact class-1 components; canonical representative is minimum FACE ID."""
    g,i,o=stage(bpy,"D11 Native longitudinal groups",(("geo","Actual regular FACE and EDGE records","GEO"),),
                (("mesh","Actual mesh with strip membership","GEO"),))
    ix=g.output(g.node("Original FACE identity","GeometryNodeInputIndex"),"Index")
    eligible=read_point(g,"Original eligible FACE",ALT_ELIGIBLE,"INT")
    kind=read_point(g,"Actual certified edge class",ALT_ADJ_TYPE,"INT")
    groups=g.node("Group only longitudinal adjacency","GeometryNodeEdgesToFaceGroups")
    g.wire(groups,Boundary_Edges=g.compare("Every other edge is a boundary","NOT_EQUAL",kind,1,"INT"))
    representative=grouped_min(g,"Minimum actual FACE identity","FACE","INT",ix,g.output(groups,"Face Group ID"))
    g.put(g.ins(o,"mesh"),store_face(g,"Canonical strip representative",i["geo"],ALT_STRIP_ID,
        g.switch("Ineligible FACE stays outside strip","INT",eligible,-1,representative)))
    return g


ALT_GRAPH_LABEL = "Z_Bend_AltGraphLabel"
ALT_GRAPH_LO = "Z_Bend_AltGraphLo"
ALT_GRAPH_HI = "Z_Bend_AltGraphHi"


def build_strip_graph_witness(bpy):
    """Native private quotient graph of actual certified strips.

    The only graph links come from actual class-2 shared mesh edges. Each
    actual longitudinal component is represented once, including isolated
    components. Store the original representative FACE address as an
    identity, never as a preference. Private integer-coded graph positions
    are not user geometry and are used only to coalesce equal addresses.
    Phase convention is the G3-29 local diagnostic code, not yet a certified
    orientation policy for arbitrary strips.
    """
    g,i,o=stage(bpy,"D11 Actual quotient graph witness",
        (("geo","Actual mesh with certified strip records","GEO"),),
        (("graph","Private strip adjacency graph","GEO"),("valid","Address encoding supported","BOOL")))
    src=i["geo"];ix=g.output(g.node("Actual domain index","GeometryNodeInputIndex"),"Index")
    size=g.node("Actual source mesh size","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=src)
    F=g.output(size,"Face Count");E=g.output(size,"Edge Count")
    label=read_point(g,"Private face strip representative",ALT_STRIP_ID,"INT")
    eligible=read_point(g,"Canonical regular eligible faces",ALT_ELIGIBLE,"INT")
    rep=and_all(g,"Unique representative per eligible strip",eligible,g.compare("Own representative address","EQUAL",ix,label,"INT"))
    # Exact private address coding; integers at most 2^24-1 are individually
    # representable as binary32. Split them into two 12-bit coordinates to
    # keep positions small; the private graph never touches the source mesh.
    valid=g.compare("Address range certified", "LESS_EQUAL",F,16777216,"INT")
    def encode(key,address):
        return g.combine(key,g.math(key+" low bits","MODULO",address,4096.),
            g.math(key+" high bits","FLOOR",g.math(key+" quotient","DIVIDE",address,4096.)),0.)
    # Store private integer identifiers on the source branch before converting
    # the representative faces into points, including disconnected strips.
    marked=store_face(g,"Capture representative identifier",src,ALT_GRAPH_LABEL,label)
    n=g.node("One point per actual representative face","GeometryNodeMeshToPoints",mode="FACES")
    g.wire(n,Mesh=marked,Selection=rep,Position=encode("Representative address position",label))
    v=g.node("Representative graph vertices","GeometryNodePointsToVertices");g.wire(v,Points=g.output(n,"Points"))
    vertices=g.output(v,"Mesh")
    # A separate private two-point edge for each certified transverse edge.
    def sample(key,domain,kind,value,index):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=src,Value=value,Index=index);return g.output(n,"Value")
    ri,ro,prev=repeat_geo(g,"Assemble actual transverse edge records",E,vertices)
    j=g.output(ri,"Iteration")
    typ=sample("Actual current edge class","EDGE","INT",read_point(g,"Certified edge type",ALT_ADJ_TYPE,"INT"),j)
    A=sample("Actual incident face A on current edge","EDGE","INT",read_point(g,"Actual edge face A",ALT_ADJ_A,"INT"),j)
    B=sample("Actual incident face B on current edge","EDGE","INT",read_point(g,"Actual edge face B",ALT_ADJ_B,"INT"),j)
    a=sample("Strip of actual incident face A","FACE","INT",label,A)
    b=sample("Strip of actual incident face B","FACE","INT",label,B)
    link=and_all(g,"Only certified interstrip edge",valid,g.compare("Transverse adjacency","EQUAL",typ,2,"INT"),
        g.compare("Distinct strips","NOT_EQUAL",a,b,"INT"),g.compare("Valid strip A","GREATER_EQUAL",a,0,"INT"),
        g.compare("Valid strip B","GREATER_EQUAL",b,0,"INT"))
    line=g.node("One edge for actual source transverse edge","GeometryNodeMeshLine")
    g.wire(line,Count=2)
    address=g.switch("Exact incident representative address","INT",g.compare("First endpoint","EQUAL",ix,0,"INT"),b,a)
    linegeo=g.set_position("Encode actual edge endpoints",g.output(line,"Mesh"),encode("Edge endpoint address position",address))
    linegeo=store_point(g,"Set exact private endpoint identifier",linegeo,ALT_GRAPH_LABEL,"INT",address)
    linegeo=empty_when(g,"No edge outside certified connection",link,linegeo)
    g.wire(ro,Geometry=g.join("Accumulate private edges",prev,linegeo))
    merge=g.node("Coalesce only identical private integer graph addresses","GeometryNodeMergeByDistance")
    g.wire(merge,Geometry=g.output(ro,"Geometry"),Distance=EPS_MERGE)
    set_menu(merge,"Mode","ALL","All")
    graph=g.output(merge)
    # Recover exact representative addresses from private graph positions
    # after native topology construction, not from attribute interpolation.
    pos=g.output(g.node("Private graph position","GeometryNodeInputPosition"),"Position")
    x,y,_=g.xyz("Private exact address coordinates",pos)
    # Native merge can average even identical float coordinates and
    # introduce roundoff. Decode each private integer digit separately and
    # restore exact graph positions from the encoded address; this is never
    # a correction to authored mesh coordinates or an EPS change.
    xd=g.math("Round private low address digit","ROUND",x)
    yd=g.math("Round private high address digit","ROUND",y)
    addr=g.math("Reconstruct private integer address","ADD",xd,g.math("High address digits","MULTIPLY",yd,4096.))
    graph=store_point(g,"Canonical exact graph identifier",graph,ALT_GRAPH_LABEL,"INT",addr)
    graph=g.set_position("Restore exact private graph coordinates",graph,encode("Canonical graph address",read_point(g,"Exact private representative for placement",ALT_GRAPH_LABEL,"INT")))
    code=read_point(g,"Geometrically oriented local base code",ALT_CODE0,"INT")
    common=read_point(g,"Actual common mirror diagonal mask",TRI_COMMON_MASK,"INT")
    C0=g.compare("Local diagonal zero allowed","EQUAL",g.math("First mask bit","MODULO",common,2.),1.)
    C1=g.compare("Local diagonal one allowed","GREATER_EQUAL",common,2,"INT")
    base=g.compare("Local phase zero uses first diagonal","EQUAL",code,1,"INT")
    p0=g.switch("Phase zero local mask","BOOLEAN",base,C1,C0)
    p1=g.switch("Phase one local mask","BOOLEAN",base,C0,C1)
    def allowed(key,bit):
        n=g.node(key+" count forbidden faces per strip","GeometryNodeAccumulateField",domain="FACE",data_type="INT")
        g.wire(n,Value=g.boolean(key+" forbidden face","NOT",bit),Group_ID=label)
        return g.compare(key+" all faces allow phase","EQUAL",g.output(n,"Total"),0,"INT")
    m0=allowed("Strip phase zero",p0);m1=allowed("Strip phase one",p1)
    mask=g.math("Intersection of all local phase masks","ADD",m0,g.switch("Second phase bit","INT",m1,0,2))
    # Sample aggregate fields from representative FACE, indexed by exact
    # private graph identifier, with no dependence on resulting point order.
    addr=read_point(g,"Private exact representative identifier",ALT_GRAPH_LABEL,"INT")
    for name,kind,value in ((ALT_ALLOWED,"INT",mask),(ALT_GRAPH_LO,"FLOAT",read_point(g,"Actual strip lower station",ALT_LO,"FLOAT")),
                             (ALT_GRAPH_HI,"FLOAT",read_point(g,"Actual strip upper station",ALT_HI,"FLOAT"))):
        graph=store_point(g,"Graph "+name,graph,name,kind,sample("Sample representative "+name,"FACE",kind,value,addr))
    g.put(g.ins(o,"graph"),empty_when(g,"Address encoding supported",valid,graph))
    g.put(g.ins(o,"valid"),valid)
    return g


def build_strip_root_witness(bpy, *, runtime=False):
    """Identify nearest-center roots; tied minima deliberately uncertified."""
    g,i,o=stage(bpy,"D11 Actual graph root witness",(("geo","Private strip graph","GEO"),),
        (("mesh","Graph with actual nearest-station roots","GEO"),))
    src=i["geo"]
    n=g.node("Actual strip graph components","GeometryNodeInputMeshIsland")
    cid=g.output(n,"Island Index")
    count=sample_point(g,"Number of actual components",src,g.output(n,"Island Count"),0,"INT")
    lo=read_point(g,"Actual graph strip lower station",ALT_GRAPH_LO,"FLOAT")
    initial=store_point(g,"Initialize root flag",src,ALT_ROOT,"BOOLEAN",False)
    ri,ro,prev=repeat_geo(g,"Find minimum station for each component",count,initial)
    sel=g.compare("Actual component under examination","EQUAL",cid,g.output(ri,"Iteration"),"INT")
    lowest=point_stat(g,"Minimum source station of actual component",src,lo,selection=sel,output="Min")
    root=g.compare("Equals actual nearest station","EQUAL",lo,lowest)
    if runtime:
        hi=read_point(g,"Actual graph strip upper station",ALT_GRAPH_HI,"FLOAT")
        upper=point_stat(g,"Minimum upper station among tied nearest roots",src,hi,
            selection=and_all(g,"Only nearest stations of component",sel,root),output="Min")
        root=and_all(g,"Nearest root with lowest upper station",root,g.compare("Geometric upper station tie resolved","EQUAL",hi,upper))
    old=read_point(g,"Retain root flags of other components",ALT_ROOT,"BOOLEAN")
    graph=store_point(g,"Mark all tied or unique nearest roots",prev,ALT_ROOT,"BOOLEAN",g.switch("Only current component","BOOLEAN",sel,old,root))
    g.wire(ro,Geometry=graph);g.put(g.ins(o,"mesh"),g.output(ro,"Geometry"))
    return g


def build_strip_roots_grouped(bpy):
    """Two native grouped reductions; retain ALL exactly tied roots."""
    g,i,o=stage(bpy,"D11 Grouped actual graph roots",(("geo","Private strip graph","GEO"),),
                (("mesh","Graph with actual nearest-station roots","GEO"),))
    cid=g.output(g.node("Actual graph components","GeometryNodeInputMeshIsland"),"Island Index")
    lo=read_point(g,"Actual lower station",ALT_GRAPH_LO,"FLOAT")
    hi=read_point(g,"Actual upper station",ALT_GRAPH_HI,"FLOAT")
    low=grouped_min(g,"Minimum actual lower station","POINT","FLOAT",lo,cid)
    tied=g.compare("All exact lower station ties","EQUAL",lo,low)
    # Mask non-minimal candidates with the maximum finite float.
    # Even an actual max-finite upper tie passes only with tied=True.
    masked=g.switch("Only minimum lower stations compete on upper","FLOAT",tied,3.4028234663852886e38,hi)
    upper=grouped_min(g,"Minimum upper among tied lower","POINT","FLOAT",masked,cid)
    root=and_all(g,"Actual lexicographic minima",tied,g.compare("All exact upper ties","EQUAL",hi,upper))
    g.put(g.ins(o,"mesh"),store_point(g,"Root flag",i["geo"],ALT_ROOT,"BOOLEAN",root))
    return g


ALT_TRANSFER_STATUS = "Z_Bend_AltTransferStatus"


def build_alt_transfer_witness(bpy, *, runtime=False):
    """Transfer certified graph phases to actual mirrored quad diagonals.

    Input mesh contains scoped ordinary Symmetric records plus strip
    records; input graph contains solved phases. R27 conflict may use
    ordinary Symmetric only if that exact face pair was already certified.
    Uncertified graph/geometry is not a mathematical conflict. Preserve
    diagnostics on original topology; caller chooses certified native
    emitter, not a Python topology operation.
    """
    g,i,o=stage(bpy,"D11 Alternate reflected face plan witness",
        (("geo","Actual mesh with ordinary and strip records","GEO"),("graph","Solved actual quotient graph","GEO"),
         ("valid_in","Trusted upstream scope","BOOL")),
        (("mesh","Original topology with Alternate plan","GEO"),("valid","Complete diagnostic face plan","BOOL")))
    src=i["geo"];graph=i["graph"];ix=g.output(g.node("Actual FACE address","GeometryNodeInputIndex"),"Index")
    count=g.output(g.node("Actual FACE corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    mate=read_point(g,"Actual reciprocal face address",TRI_MATCH_FACE,"INT")
    pair=read_point(g,"Actual reciprocal cycle flag",TRI_MATCH_RECIPROCAL,"INT")
    shift=read_point(g,"Actual reciprocal reversal shift",TRI_MATCH_SHIFT,"INT")
    eligible=read_point(g,"Canonical regular eligible FACE",ALT_ELIGIBLE,"INT")
    label=read_point(g,"Canonical strip representative address",ALT_STRIP_ID,"INT")
    base=read_point(g,"Canonical local phase zero diagonal",ALT_CODE0,"INT")
    common=read_point(g,"Actual common valid mask",TRI_COMMON_MASK,"INT")
    ordinary=read_point(g,"Already witnessed ordinary diagonal",TRI_PLAN,"INT")
    status=read_point(g,"Already witnessed ordinary class",TRI_CHOICE_STATUS,"INT")
    def sample(key,geo,domain,kind,value,address):
        n=g.node(key,"GeometryNodeSampleIndex",domain=domain,data_type=kind,clamp=False)
        g.wire(n,Geometry=geo,Value=value,Index=address);return g.output(n,"Value")
    def other(key,value):return sample(key,src,"FACE","INT",value,mate)
    mate_eligible=other("Counterpart canonical eligibility",eligible)
    self_pair=g.compare("Actual self pair","EQUAL",ix,mate,"INT")
    quad=g.compare("Actual quad","EQUAL",count,4,"INT")
    triangle=g.compare("Preserve existing triangle","EQUAL",count,3,"INT")
    strip_pair=and_all(g,"Exactly one eligible canonical face",quad,pair,
        g.boolean("Not central self pair","NOT",self_pair),g.boolean("Canonical only one side","XOR",eligible,mate_eligible))
    canonical=g.switch("Canonical strip exact identifier","INT",eligible,other("Mate exact strip identifier",label),label)
    code0=g.switch("Canonical side phase zero code","INT",eligible,other("Mate base diagonal code",base),base)
    X=g.math("Query low address digits","MODULO",canonical,4096.)
    Y=g.math("Query high address digits","FLOOR",g.math("Query address quotient","DIVIDE",canonical,4096.))
    nearest=g.node("Find private graph address","GeometryNodeSampleNearest",domain="POINT")
    g.wire(nearest,Geometry=graph,Sample_Position=g.combine("Exact private graph query",X,Y,0.))
    address=g.output(nearest,"Index")
    fields={};exists=[]
    for name in (ALT_GRAPH_LABEL,ALT_PHASE,ALT_CONFLICT):
        n=g.node("Read solved graph "+name,"GeometryNodeInputNamedAttribute",data_type="INT");g.wire(n,Name=name)
        fields[name]=sample("Sample solved graph "+name,graph,"POINT","INT",g.output(n,"Attribute"),address)
        exists.append(sample("Verify solved graph field "+name,graph,"POINT","BOOLEAN",g.output(n,"Exists"),address))
    size=g.node("Private graph point count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=graph)
    exact=and_all(g,"Exact graph address and complete solution",g.compare("Nonempty graph","GREATER_THAN",g.output(size,"Point Count"),0,"INT"),
        g.compare("Nonnegative canonical address","GREATER_EQUAL",canonical,0,"INT"),
        g.compare("Graph address equals exact representative","EQUAL",fields[ALT_GRAPH_LABEL],canonical,"INT"),*exists)
    phase=fields[ALT_PHASE];why=fields[ALT_CONFLICT]
    z0=g.compare("Base strip phase","EQUAL",phase,0,"INT")
    z1=g.compare("Flipped strip phase","EQUAL",phase,1,"INT")
    valid_phase=and_all(g,"Certified two-color phase",strip_pair,exact,
        g.compare("No component conflict","EQUAL",why,0,"INT"),g.boolean("Binary phase","OR",z0,z1))
    c=g.switch("Apply phase on canonical face","INT",z0,g.math("Canonical alternate diagonal","SUBTRACT",3.,code0),code0)
    odd=g.compare("Actual reflection reverses diagonal parity","EQUAL",g.math("Cyclic reversal parity","MODULO",shift,2.),1.)
    reflect=and_all(g,"Reflect canonical diagonal to mate",g.boolean("Noncanonical face","NOT",eligible),odd)
    alt=g.switch("Actual local reflected code","INT",reflect,c,g.math("Reflected other diagonal","SUBTRACT",3.,c))
    conflict=and_all(g,"Only proven R27 graph conflict",strip_pair,exact,g.compare("Graph mathematical conflict","EQUAL",phase,-1,"INT"),
        g.boolean("Odd cycle or phase mask conflict","OR",g.compare("Odd graph conflict","EQUAL",why,1,"INT"),g.compare("Incompatible masks","EQUAL",why,2,"INT")))
    ordinary_pair=g.boolean("Ordinary pair class certified","OR",g.compare("Forced mirror","EQUAL",status,1,"INT"),
        g.compare("Compatible actual Beauty","EQUAL",status,2,"INT"))
    fallback=and_all(g,"R27 conflict has certified ordinary pair solution",conflict,ordinary_pair)
    def permitted(key,code):
        bit0=and_all(g,key+" first bit",g.compare(key+" first code","EQUAL",code,1,"INT"),
            g.compare(key+" first allowed bit","EQUAL",g.math(key+" first mask bit","MODULO",common,2.),1.))
        bit1=and_all(g,key+" second bit",g.compare(key+" second code","EQUAL",code,2,"INT"),
            g.compare(key+" second allowed bit","GREATER_EQUAL",common,2,"INT"))
        return g.boolean(key+" choice allowed","OR",bit0,bit1)
    do_alt=and_all(g,"Actual mirrored Alternate choice allowed",valid_phase,permitted("Alternate",alt))
    fallback=and_all(g,"Actual mirrored ordinary choice allowed",fallback,permitted("Fallback",ordinary))
    # Outside regular scope, only explicit existing non-strip exceptions
    # remain: triangle, proved unmatched/no-common, central certified plan.
    exempt=and_all(g,"Already authorized ordinary non-strip exception",
        g.boolean("No regular strip pair","NOT",strip_pair),
        g.boolean("Existing triangle or known exception","OR",triangle,g.boolean("Beauty or central pair","OR",
            g.boolean("Proved unmatched or no-common","OR",g.compare("Unmatched class","EQUAL",status,3,"INT"),g.compare("No common class","EQUAL",status,4,"INT")),
            and_all(g,"Certified actual central invariant pair",self_pair,pair,ordinary_pair))))
    check_mate=strip_pair
    if runtime:
        # The alternating rule is defined across regular strips. A real
        # reciprocal quad outside both sides of that domain still receives
        # its certified mirrored diagonal, not an untriangulated mesh.
        nonstrip=and_all(g,"Both faces outside regular strip domain",quad,pair,
            g.boolean("Neither face eligible","NOT",g.boolean("Either side eligible","OR",eligible,mate_eligible)),
            ordinary_pair,permitted("Non-strip ordinary",ordinary))
        exempt=g.boolean("Authorized non-strip symmetric quad","OR",exempt,nonstrip)
        check_mate=g.boolean("Check every reused mirrored diagonal","OR",strip_pair,nonstrip)
    code=g.switch("Authorized non-strip plan","INT",exempt,-1,ordinary)
    code=g.switch("R27 ordinary fallback plan","INT",fallback,code,ordinary)
    code=g.switch("Certified Alternate plan","INT",do_alt,code,alt)
    result_status=g.switch("Non-strip exception label","INT",exempt,-2,3)
    result_status=g.switch("R27 conflict reason","INT",fallback,result_status,why)
    result_status=g.switch("Actual Alternate successful", "INT",do_alt,result_status,0)
    out=store_face(g,"Store actual Alternate emitter plan",src,TRI_PLAN,code)
    out=store_face(g,"Store actual Alternate diagnostic status",out,ALT_TRANSFER_STATUS,result_status)
    # Independent reciprocal check of the actual written choices for strip
    # pairs. A single unresolved face blocks the active diagnostic output.
    written=read_point(g,"Read written face plan",TRI_PLAN,"INT")
    remote=sample("Read written actual mate plan",out,"FACE","INT",written,mate)
    target=g.switch("Expected mate diagonal","INT",odd,written,g.math("Expected swapped diagonal","SUBTRACT",3.,written))
    mirrored=g.compare("Written actual mate equals reflected choice","EQUAL",remote,target,"INT")
    good=and_all(g,"Complete valid per-face plan",g.compare("Nonnegative actual written plan","GREATER_EQUAL",written,0,"INT"),
        g.boolean("No strip pair or exact mirrored plan","OR",g.boolean("No paired diagonal","NOT",check_mate),mirrored))
    stat=g.node("Check every actual FACE plan","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(stat,Geometry=out,Attribute=g.switch("Invalid written face plan","FLOAT",good,1.,0.))
    valid=and_all(g,"Trusted complete Alternate witness",i["valid_in"],g.compare("Every face plan certified","EQUAL",g.output(stat,"Max"),0.))
    g.put(g.ins(o,"mesh"),out);g.put(g.ins(o,"valid"),valid)
    return g


def build_ngon_topology(bpy,cycles,convex,simple,feasibility,native, *, alternate_native=None, fan_native=None):
    """D11 consume the actual witnessed n-gon triangulation, not a replay.

    Existing triangles and quads remain unchanged. Accept an n-gon only
    under authorized unmatched/ambiguous context, proven no common planar
    triangulation, or an actually mirrored native triangle set in the
    certified convex scope. Incompatible native output with a possible
    common solution is unresolved, never a reason to use Beauty.
    """
    fields=(("geo","Post-support mesh","GEO"),("valid_in","Certified reflection context","BOOL"),
        ("source_sum","Source interval sum","FLOAT"),("origin","Actual reflection origin","VECTOR"),
        ("normal","Actual reflection normal","VECTOR"),("match_tol","Diagnostic match distance","FLOAT"),
        ("plane_tol","Diagnostic plane distance","FLOAT"))
    g,i,o=stage(bpy,"D11 Certified actual n-gon topology",fields,
        (("mesh","Native n-gon triangles and untouched quads","GEO"),("valid","N-gon topology valid","BOOL")))
    src=i["geo"]
    count=g.output(g.node("Actual boundary count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    ngon=g.compare("Only n-gon parent","GREATER_EQUAL",count,5,"INT")
    present=g.node("Any n-gon requiring processing","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(present,Geometry=src,Attribute=ngon)
    has_ngons=g.compare("N-gon present","GREATER_THAN",g.output(present,"Max"),0.)
    C=g.call("Actual mirrored source and final cycles",cycles,geo=src,
        source_sum=i["source_sum"],origin=i["origin"],normal=i["normal"],tol=i["match_tol"])
    P=g.call("Actual convex certificates",convex,geo=C["mesh"],tol=i["plane_tol"])
    S=g.call("Single immutable parent simplicity",simple,geo=P["mesh"],tol=i["plane_tol"])
    B=g.call("Native n-gon output and actual child evidence",native,geo=S["mesh"])
    F=g.call("Actual common planar feasibility",feasibility,geo=B["mesh"])
    scope=read_point(g,"Certified general cycle domain",TRI_GENERAL_SCOPE,"INT")
    pair=read_point(g,"Unique reciprocal pair",TRI_MATCH_RECIPROCAL,"INT")
    compatible=g.compare("Native actual child sets mirror each other","EQUAL",read_point(g,"Actual reciprocal native class",TRI_NGON_NATIVE_OK,"INT"),1,"INT")
    no_common=g.compare("Proved no common planar triangulation","EQUAL",read_point(g,"Actual common feasibility",TRI_NGON_COMMON_FEASIBLE,"INT"),0,"INT")
    unmatched=g.boolean("Unmatched or ambiguous is authorized Beauty","NOT",pair)
    allowed=and_all(g,"Authorized actual native n-gon",scope,read_point(g,"Actual native child emission verified",TRI_NGON_EMITTED,"INT"),
        g.boolean("Accepted actual native n-gon class","OR",unmatched,g.boolean("Compatible or impossible","OR",compatible,no_common)))
    bad=g.node("Reject unresolved n-gon plan","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(bad,Geometry=F["mesh"],Selection=ngon,Attribute=g.switch("Unresolved n-gon indicator","FLOAT",allowed,1.,0.))
    valid=and_all(g,"Every required n-gon accomplished",i["valid_in"],g.compare("No unresolved n-gon parent","EQUAL",g.output(bad,"Max"),0.))
    native_result=B["native"]
    if alternate_native is not None:
        # Native CLIP is a second candidate, NOT a substitution for symmetry.
        # It is only accepted when the actual triangle sets mirror across
        # every paired n-gon (or the same explicit R105/106 exceptions hold).
        K=g.call("Second actual native n-gon candidate",alternate_native,geo=S["mesh"])
        K_common=g.call("Second candidate common feasibility",feasibility,geo=K["mesh"])
        test=g.node("Reject unresolved second n-gon candidate","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
        g.wire(test,Geometry=K_common["mesh"],Selection=ngon,Attribute=g.switch("Second unresolved n-gon indicator","FLOAT",allowed,1.,0.))
        alt_valid=and_all(g,"Second candidate actually certified",i["valid_in"],
            g.compare("No unresolved second n-gon","EQUAL",g.output(test,"Max"),0.))
        native_result=g.switch("Only accepted actual n-gon candidate","GEOMETRY",valid,K["native"],B["native"])
        valid=g.switch("First candidate or independently certified second","BOOLEAN",valid,alt_valid,True)
    if fan_native is not None:
        J=g.call("Third actual certified convex pair candidate",fan_native,geo=S["mesh"])
        J_common=g.call("Third candidate common feasibility",feasibility,geo=J["mesh"])
        test=g.node("Reject unresolved third n-gon candidate","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
        g.wire(test,Geometry=J_common["mesh"],Selection=ngon,Attribute=g.switch("Third unresolved n-gon indicator","FLOAT",allowed,1.,0.))
        fan_valid=and_all(g,"Third actual candidate certified",i["valid_in"],
            g.compare("No unresolved third n-gon","EQUAL",g.output(test,"Max"),0.))
        native_result=g.switch("Preserve accepted native topology or actual certified fan","GEOMETRY",valid,J["native"],native_result)
        valid=g.switch("Existing candidate or actual certified fan","BOOLEAN",valid,fan_valid,True)
    complete=g.switch("No n-gons needs no planning","BOOLEAN",has_ngons,i["valid_in"],valid)
    # Consume the actual witnessed native geometry, never replay it.
    out=g.switch("Leave triangles and quads alone when no n-gons","GEOMETRY",has_ngons,src,native_result)
    g.put(g.ins(o,"mesh"),empty_when(g,"Only fully certified actual n-gon output",complete,out))
    g.put(g.ins(o,"valid"),complete)
    return g


def build_symmetric_topology(bpy,ordinary,strip,membership,graph,roots,solve,transfer,emitter, *, ngons=None):
    """Shared D11 exact-scope native plan/emission, with no fallback on failure.

    The caller must separately certify the reflection context. Incomplete
    curved/tolerant correspondence, general n-gons and uncertified tie/root
    policies stay outside the current candidate. R27 is handled by transfer.
    """
    fields=(("geo","Post-support mesh","GEO"),("valid_in","Upstream valid","BOOL"),
        ("enabled","Triangulate","BOOL"),("method","Method index","INT"),
        ("context","Certified reflection context","BOOL"),("source_sum","Source interval sum","FLOAT"),
        ("origin","Actual reflection origin","VECTOR"),("normal","Actual reflection normal","VECTOR"),
        ("match_tol","Diagnostic match distance","FLOAT"),("plane_tol","Diagnostic plane distance","FLOAT"))
    g,i,o=stage(bpy,"D11 Requested native topology",fields,
        (("mesh","Triangulated candidate","GEO"),("valid","Triangulation valid","BOOL"),("plan","Requested FACE plan","GEO")))
    count=g.output(g.node("Actual face corner count","GeometryNodeInputMeshFaceNeighbors"),"Vertex Count")
    mark=g.node("Identify faces to triangulate","GeometryNodeCaptureAttribute",domain="FACE")
    mark.capture_items.clear()
    mark.capture_items.new("BOOLEAN","From polygon")
    g.wire(mark,Geometry=i["geo"],From_polygon=g.compare("Has more than three corners","GREATER_THAN",count,3,"INT"))
    marked_input=g.output(mark)
    ctx=and_all(g,"Upstream and exact reflection context",i["valid_in"],i["context"])
    source=marked_input
    if ngons:
        N=g.call("Resolve actual n-gons before quad planning",ngons,geo=source,valid_in=ctx,
            **{k:i[k] for k in ("source_sum","origin","normal","match_tol","plane_tol")})
        source=N["mesh"]
        ctx=and_all(g,"Actual n-gon topology and reflection certified",ctx,N["valid"])
    P=g.call("Actual reciprocal symmetric plan",ordinary,geo=source,valid_in=ctx,
        **{k:i[k] for k in ("source_sum","origin","normal","match_tol","plane_tol")})
    T=g.call("Actual eligible strip faces and edges",strip,geo=P["mesh"],source_sum=i["source_sum"])
    C=g.call("Actual strip components",membership,geo=T["mesh"])
    G=g.call("Actual strip quotient graph",graph,geo=C["mesh"])
    Q=g.call("Actual geometric roots",roots,geo=G["graph"])
    A=g.call("Actual component phase solve",solve,geo=Q["mesh"],valid_in=G["valid"])
    B=g.call("Actual reflected Alternate plan",transfer,geo=C["mesh"],graph=A["mesh"],
        valid_in=ctx)
    alt=g.compare("Alternate explicitly requested","EQUAL",i["method"],2,"INT")
    plan=g.switch("Choose only requested symmetric plan","GEOMETRY",alt,P["mesh"],B["mesh"])
    valid=g.switch("Requested symmetric plan validity","BOOLEAN",alt,P["valid"],B["valid"])
    plan=g.switch("No correspondence work outside certified context","GEOMETRY",ctx,marked_input,plan)
    valid=g.switch("No certified plan outside context","BOOLEAN",ctx,False,valid)
    beauty=g.compare("Beauty explicitly requested","EQUAL",i["method"],0,"INT")
    bypass=g.boolean("Beauty or triangulate disabled","OR",beauty,g.boolean("Triangulate disabled","NOT",i["enabled"]))
    geo=g.switch("No diagnostic planning on Beauty or disabled","GEOMETRY",bypass,plan,marked_input)
    # Existing triangles already satisfy every mode without reflection or
    # topology edits. This is not a fallback for failed nontriangle plans.
    stat=g.node("Any nontriangle face","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(stat,Geometry=i["geo"],Attribute=g.switch("Nontriangle indicator","FLOAT",
        g.compare("Already triangle","EQUAL",count,3,"INT"),1.,0.))
    all_triangles=g.compare("All faces already triangles","EQUAL",g.output(stat,"Max"),0.)
    identity=store_face(g,"Existing triangle plan",marked_input,TRI_PLAN,0)
    needs_identity=and_all(g,"Triangular input needs identity only for requested symmetric mode",all_triangles,g.boolean("Symmetric requested","NOT",bypass))
    geo=g.switch("Already triangular needs no correspondence","GEOMETRY",needs_identity,geo,identity)
    valid=g.switch("Already triangles need no computed plan","BOOLEAN",all_triangles,valid,True)
    valid=g.switch("Only symmetric requests need planning","BOOLEAN",bypass,valid,True)
    E=g.call("Native requested emission",emitter,geo=geo,valid_in=i["valid_in"],enabled=i["enabled"],method=i["method"],plan_valid=valid)
    # Valid planning is not evidence that the emitter actually created
    # triangles. Verify the complete native topology, including n-gon children.
    final_count=g.node("Verify emitted face corner count","GeometryNodeInputMeshFaceNeighbors")
    final_bad=g.node("Check every emitted face is triangular","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    triangle=g.compare("Emitted exactly three corners","EQUAL",g.output(final_count,"Vertex Count"),3,"INT")
    area=g.output(g.node("Emitted face area","GeometryNodeInputMeshFaceArea"),"Area")
    # Do not reject authored triangles, including degenerate ones. A newly
    # emitted zero-area triangle cannot cover any of its parent polygon.
    usable=g.boolean("Keep authored or positive area","OR",g.boolean("Authored triangle","NOT",g.output(mark,"From polygon")),
                     g.compare("Positive triangle area","GREATER_THAN",area,0.))
    g.wire(final_bad,Geometry=E["mesh"],Attribute=g.switch("Invalid emitted face","FLOAT",
        g.boolean("Valid triangle","AND",triangle,usable),1.,0.))
    expected=g.node("Expected actual n minus two triangles","GeometryNodeAttributeStatistic",domain="FACE",data_type="FLOAT")
    g.wire(expected,Geometry=i["geo"],Attribute=g.math("Triangles per input polygon","SUBTRACT",count,2.))
    before=g.node("Before triangulation domain size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(before,Geometry=i["geo"])
    after=g.node("After triangulation domain size","GeometryNodeAttributeDomainSize",component="MESH");g.wire(after,Geometry=E["mesh"])
    complete=and_all(g,"Actual native triangulation complete",
        g.compare("Every output face triangle","EQUAL",g.output(final_bad,"Max"),0.),
        g.compare("All expected triangles emitted","EQUAL",g.output(after,"Face Count"),g.output(expected,"Sum")),
        g.compare("No new or lost vertices","EQUAL",g.output(after,"Point Count"),g.output(before,"Point Count"),"INT"))
    enabled_valid=and_all(g,"Complete native triangles",E["valid"],complete)
    valid=g.switch("Check topology when enabled","BOOLEAN",i["enabled"],i["valid_in"],enabled_valid)
    mesh=g.switch("Triangulate when enabled","GEOMETRY",i["enabled"],i["geo"],E["mesh"])
    g.put(g.ins(o,"mesh"),empty_when(g,"Complete requested triangulation only",valid,mesh))
    g.put(g.ins(o,"valid"),valid);g.put(g.ins(o,"plan"),plan)
    return g


def build_final_topology(bpy,reflection,topology, *, external_sections=False):
    fields=(("mesh","Bent mesh","GEO"),("map","Mapping","BUNDLE"),("guide","Bent guide","GEO"),
            ("valid","Bend valid","BOOL"),("a","Source start","DIST"),("b","Source end","DIST"),
            ("mode","Uniform weight (0=Offset, 1=Uniform)","FLOAT"),("angle","Angle","ANGLE"),("depth","Curve depth","DIST"),
            ("enabled","Triangulate","BOOL"),("method","Method","INT"))
    if external_sections:
        fields=tuple(f for f in fields if f[0]!="mode")+(("section_table","Shared section table","GEO"),("sections_valid","Shared sections valid","BOOL"))
    g,i,o=stage(bpy,"Final triangulation",fields,(("result","Mesh","GEO"),("complete","Topology valid","BOOL")))
    mapped=g.unpack("Mapping",MAP_ITEMS,i["map"])
    section_args=dict(section_table=i["section_table"],sections_valid=i["sections_valid"]) if external_sections else dict(mode=i["mode"])
    ref=g.call("Reflection plane",reflection,guide=i["guide"],knots=mapped["knots"],stations=mapped["stations"],
               valid_in=i["valid"],a=i["a"],b=i["b"],angle=i["angle"],depth=i["depth"],tol=0.,**section_args)
    # A defined plane permits locally reciprocal pairs on an asymmetric mesh.
    context=g.boolean("Plane available","AND",i["valid"],ref["defined"])
    tri=g.call("Build triangles",topology,geo=i["mesh"],valid_in=i["valid"],enabled=i["enabled"],method=i["method"],
               context=context,source_sum=g.math("Mirror span","ADD",i["a"],i["b"]),origin=ref["origin"],
               normal=ref["normal"],match_tol=TRI_MATCH_EPS,plane_tol=TRI_MATCH_EPS)
    size=g.node("Triangle count","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=tri["mesh"])
    complete=g.boolean("Complete mesh","AND",tri["valid"],g.compare("Has faces","GREATER_THAN",g.output(size,"Face Count"),0,"INT"))
    valid=g.switch("Check enabled","BOOLEAN",i["enabled"],True,complete)
    recovered=g.switch("Keep complete bend","GEOMETRY",valid,i["mesh"],tri["mesh"])
    g.put(g.ins(o,"result"),g.switch("Use triangles","GEOMETRY",i["enabled"],i["mesh"],recovered))
    g.put(g.ins(o,"complete"),valid)
    return g


def build_station_pairs(bpy,allocation):
    """Solve placement against actual guide rows, retaining one ranked pair per start.

    Positions carry (U,V,q), never bent XYZ. With Snap disabled there's one
    row with prescribed Freeze widths. Active sides use U and/or V verbatim.
    The scalar solve is for the origin only. No resnap of a moved window.
    """
    fields=(("guide","Guide points","GEO"),("a","Source minimum","FLOAT"),("b","Source maximum","FLOAT"),
        ("span","Occupied length","FLOAT"),("anchor","Origin station","FLOAT"),("fit","Fit Guide","BOOL"),
        ("q0","Automatic placement","FLOAT"),("m0","Start protection","FLOAT"),("m1","End protection","FLOAT"),
        ("active0","Snap start","BOOL"),("active1","Snap end","BOOL"),("rule","Snap rule","INT"),
        ("width","Bend width","FLOAT"),("bias","Allocation bias","FLOAT"))
    g,i,o=stage(bpy,"Guide point placement",fields,(("found","Compatible placement","BOOL"),
        ("q","Start","FLOAT"),("lo","Free start","FLOAT"),("hi","Free end","FLOAT")))
    add=lambda k,x,y:g.math(k,"ADD",x,y)
    sub=lambda k,x,y:g.math(k,"SUBTRACT",x,y)
    mul=lambda k,x,y:g.math(k,"MULTIPLY",x,y)
    mx=lambda k,x,y:g.math(k,"MAXIMUM",x,y)
    mn=lambda k,x,y:g.math(k,"MINIMUM",x,y)
    eq=lambda k,x,y:g.compare(k,"EQUAL",x,y)
    ge=lambda k,x,y:g.compare(k,"GREATER_EQUAL",x,y)
    gt=lambda k,x,y:g.compare(k,"GREATER_THAN",x,y)
    either=lambda k,x,y:g.boolean(k,"OR",x,y)
    pick=lambda k,test,no,yes:g.switch(k,"FLOAT",test,no,yes)
    guide,a,b,T,H,fit,q0,s0,s1=(i[k] for k in ("guide","a","b","span","anchor","fit","q0","active0","active1"))
    S=sub("Source span",b,a)
    ss=read_point(g,"Guide distance",MAP_S,"FLOAT")
    tags=read_point(g,"Guide point roles",GUIDE_TAG,"INT")
    A=point_stat(g,"Start of bend",guide,ss,tag_flag(g,"Start role",tags,TAG_A))
    B=point_stat(g,"End of bend",guide,ss,tag_flag(g,"End role",tags,TAG_B))
    G=point_stat(g,"Guide extent",guide,ss)
    end_arm=sub("End shoulder",G,B)
    size=g.node("Number of guide points","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=guide)
    n=g.output(size,"Point Count")
    idx=g.output(g.node("Candidate index","GeometryNodeInputIndex"),"Index")
    pos=g.output(g.node("Pair data","GeometryNodeInputPosition"),"Position")
    mirror=sub("Reflected point",sub("Last point",n,1.),idx)
    other=sample_point(g,"Reflected distance",guide,ss,mirror,"FLOAT")
    reflected=eq("Reflected grid",point_stat(g,"Grid error",guide,
        pick("Mirror mismatch",eq("Same distances",ss,sub("From end",G,other)),1.,0.)),0.)
    prefer=and_all(g,"Symmetric request",s0,s1,reflected,eq("Equal requests",i["m0"],i["m1"]))
    neutral=and_all(g,"Neutral allocation",eq("No adjustment",i["width"],0.),eq("No bias",i["bias"],0.))
    translated=and_all(g,"Translation",neutral,eq("One to one",S,T))
    external=either("Origin outside free interval bounds",ge("Before source",a,0.),ge("After source",0.,b))
    fixed=either("Placement is fixed",fit,either("Unit placement",external,translated))
    fixed_q=pick("Translation or automatic",translated,q0,add("Translation start",H,a))
    fixed_q=pick("Fit starts at zero",fit,fixed_q,0.)
    scale=mx("Arithmetic scale",T,g.math("Anchor magnitude","ABSOLUTE",H))
    # O(n) live storage. Only the moving sides need a scan.
    empty=g.delete("Empty point pair",guide,"POINT","ALL",True)
    ri,ro,prev=repeat_geo(g,"Scan start guide points",g.switch("Start count","INT",s0,1,n),empty)
    line=g.node("One row of partners","GeometryNodeMeshLine")
    g.wire(line,Count=g.switch("Partner count","INT",s1,1,n))
    u=sample_point(g,"Start candidate",guide,ss,g.output(ri,"Iteration"),"FLOAT")
    v=sample_point(g,"End candidate",guide,ss,idx,"FLOAT")
    rows=g.set_position("Reference U and V",g.output(line,"Mesh"),g.combine("Candidate points",u,v))
    U,V,_=g.xyz("Station pair",pos)
    # For an interior origin H lies in [q,q+T]. Intersect this with the
    # interval for each candidate to keep both protected widths nonnegative.
    cap=mn("Protection capacity",S,T)
    low=sub("Earliest placement",H,T);high=H
    low=pick("Start constraint",s0,low,mx("Earliest start",low,sub("Start capacity",U,cap)))
    high=pick("Start upper constraint",s0,high,mn("Latest start",high,U))
    end_min=sub("Earliest from end",V,T)
    low=pick("End constraint",s1,low,mx("Earliest end",low,end_min))
    high=pick("End upper constraint",s1,high,mn("Latest end",high,add("End capacity",end_min,cap)))
    low=pick("Forced start",fixed,low,fixed_q);high=pick("Forced end",fixed,high,fixed_q)
    good=and_all(g,"Possible interval",ge("Ordered bracket",high,low),
        either("No crossed pair",g.boolean("One or both free","NOT",and_all(g,"Both snapped",s0,s1)),ge("Ordered contacts",V,U)))
    rows=g.delete("Discard impossible pairs",rows,"POINT","ALL",g.boolean("Impossible","NOT",good))
    def limits(k,q):
        r=add(k+" end",q,T)
        f0=pick(k+" frozen start",s0,i["m0"],sub(k+" start distance",U,q))
        f1=pick(k+" frozen end",s1,i["m1"],sub(k+" end distance",r,V))
        L=pick(k+" start contact",s0,add(k+" fixed start",q,f0),U)
        R=pick(k+" end contact",s1,sub(k+" fixed end",r,f1),V)
        x0=add(k+" start X",a,f0);x1=sub(k+" end X",b,f1)
        widths=g.call(k+" allocation",allocation,q=q,r=r,L=L,R=R,x0=x0,x1=x1,A=A,B=B,width=i["width"],bias=i["bias"])
        return r,f0,f1,L,R,x0,x1,widths
    def interpolate(k,t,left,right,x,y):
        alpha=g.math(k+" ratio","DIVIDE",sub(k+" offset",t,left),sub(k+" span",right,left))
        return add(k+" value",x,mul(k+" interpolation",alpha,sub(k+" range",y,x)))
    def origin(k,t,l,h,c,d,x0,x1,y0,y1,tail0,tail1):
        value=interpolate(k+" arc",t,c,d,y0,y1)
        value=pick(k+" before bend",ge(k+" in first",c,t),value,interpolate(k+" first",t,l,c,x0,y0))
        value=pick(k+" after bend",ge(k+" in last",t,d),value,interpolate(k+" last",t,d,h,y1,x1))
        value=pick(k+" before free",ge(k+" before L",l,t),value,tail0)
        return pick(k+" after free",ge(k+" after R",t,h),value,tail1)
    # A bounded bisection in the reference metric, independently for each
    # pair in the row. Check the forward image in the actual knot table too.
    name="Z_Bend_PlacementBracket"
    rows=store_point(g,"Initial bracket",rows,name,"FLOAT_VECTOR",g.combine("Lower and upper",low,high))
    _,done,trial=repeat_geo(g,"Solve interior placement",g.switch("Skip known placements","INT",fixed,26,0),rows)
    left,right,_=g.xyz("Bounds",read_point(g,"Placement limits",name,"FLOAT_VECTOR"))
    def midpoint(k):return add(k,left,mul(k+" half",sub(k+" gap",right,left),.5))
    q=midpoint("Trial q")
    r,_,_,L,R,x0,x1,w=limits("Trial",q)
    residual=origin("Inverse",H,L,R,w["c0"],w["c1"],x0,x1,w["sx0"],w["sx1"],
        add("Before translation",a,sub("Offset before",H,q)),add("After translation",b,sub("Offset after",H,r)))
    lo=pick("Move lower",ge("Move window forward",residual,0.),left,q)
    hi=pick("Move upper",ge("Move window back",0.,residual),right,q)
    g.wire(done,Geometry=store_point(g,"Narrow bracket",trial,name,"FLOAT_VECTOR",g.combine("Next bracket",lo,hi)))
    q=midpoint("Solved q")
    r,f0,f1,L,R,x0,x1,w=limits("Final",q)
    anchor=origin("Forward",0.,x0,x1,w["sx0"],w["sx1"],L,R,w["c0"],w["c1"],
        sub("Start unit tail",q,a),sub("End unit tail",r,b))
    exact=either("No anchor or verified",fit,anchor_match(g,"Solved anchor",anchor,H,scale))
    full=and_all(g,"Full protection",eq("Equal total spans",S,T),eq("Shared source",x0,x1),eq("Shared contact",L,R))
    physical=either("Free or identity",full,and_all(g,"Positive spans",gt("Movable X",x1,x0),gt("Movable S",R,L)))
    keep=and_all(g,"Feasible pair",physical,exact,w["ok"],ge("Start nonnegative",f0,0.),ge("End nonnegative",f1,0.),
        either("Start represented",eq("No Start",f0,0.),and_all(g,"Real Start",gt("Start gap",L,q),gt("Start width",x0,a))),
        either("End represented",eq("No End",f1,0.),and_all(g,"Real End",gt("End gap",r,R),gt("End width",b,x1))))
    valid=g.delete("Only verified pairs",g.output(done),"POINT","ALL",g.boolean("Not feasible","NOT",keep))
    row=g.set_position("Solved guide contacts",valid,g.combine("Contacts and placement",L,R,q))
    pairs=g.join("Previous winner and row",row,prev)
    u,v,q=g.xyz("Ranked interval",pos)
    d0=sub("Actual start",u,q);d1=sub("Actual end",add("Ranked end",q,T),v)
    delta=g.math("Placement deviation","ABSOLUTE",sub("From automatic",q,q0))
    pair=best_station_pair(g,i,pairs,d0,d1,add("Protected total",d0,d1),prefer,A,end_arm,idx,(("Placement",delta),))
    g.wire(ro,Geometry=pair)
    winner=g.output(ro)
    size=g.node("Feasible placement count","GeometryNodeAttributeDomainSize",component="MESH");g.wire(size,Geometry=winner)
    g.put(g.ins(o,"found"),g.compare("Solution exists","EQUAL",g.output(size,"Point Count"),1,"INT"))
    u,v,q=g.xyz("Resolved boundaries",sample_point(g,"Winning guide pair",winner,pos,0,"FLOAT_VECTOR"))
    for key,val in (("lo",u),("hi",v),("q",q)):g.put(g.ins(o,key),val)
    return g


def build_mapping_choice(bpy,automatic,pairs,manual):
    """One choice of guide contacts upstream of transit, slicing and deformation."""
    fields=(("guide","Bent guide","GEO"),("guide_valid","Guide valid","BOOL"),("length","Guide length","DIST"),
            ("selected","Has faces","BOOL"),("a","Source start","DIST"),("b","Source end","DIST"),
            ("mode","Length mode","INT"),("custom","Custom length","DIST"),("alignment","Alignment","INT"),
            ("offset","Placement offset","DIST"),("f0","Freeze start","DIST"),("f1","Freeze end","DIST"),
            ("snap","Snap freeze","BOOL"),("rule","Snap rule","INT"),("manual","Manual","BOOL"),
            ("width","Bend width","PERCENT"),("bias","Allocation bias","FLOAT"))
    g,i,o=stage(bpy,"Map length",fields,(("map","Mapping","BUNDLE"),("f0_out","Effective start","FLOAT"),
        ("f1_out","Effective end","FLOAT"),("miss","No compatible snap","BOOL"),("conflict","Manual conflict","BOOL")))
    auto_args={k:i[k] for k in "guide guide_valid length selected a b mode custom alignment offset f0 f1".split()}
    auto=g.call("Reference interval",automatic,**auto_args,manual=False,snap=False,m0=0.,m1=0.)
    fit=g.compare("Fit guide","EQUAL",i["mode"],0,"INT")
    acts=[and_all(g,k+" snap active",i["snap"],g.compare(k+" positive","GREATER_THAN",i[k],0.)) for k in ("f0","f1")]
    active=g.boolean("Any contact","OR",*acts)
    args=dict(guide=i["guide"],a=i["a"],b=i["b"],anchor=auto["anchor"],fit=fit,
        width=g.switch("Manual width","FLOAT",i["manual"],0.,i["width"]),
        bias=g.switch("Manual bias","FLOAT",i["manual"],0.,i["bias"]))
    T=auto["target_length"]
    common=dict(**args,span=T,q0=auto["q"],m0=auto["f0_out"],m1=auto["f1_out"],rule=i["rule"])
    snapped=g.call("Station contacts",pairs,**common,active0=acts[0],active1=acts[1])
    free=g.call("Fixed protection",pairs,**common,active0=False,active1=False)
    hit=g.switch("Only solve requested snap","BOOLEAN",active,False,snapped["found"])
    miss=and_all(g,"No matching station",active,g.boolean("No pair","NOT",hit))
    found=g.switch("Compatible request","BOOLEAN",hit,free["found"],True)
    q,L,R=[g.switch("Chosen "+k,"FLOAT",hit,free[k],snapped[k]) for k in ("q","lo","hi")]
    r=g.math("Occupied end","ADD",q,T)
    f0=g.switch("Freeze start","FLOAT",hit,auto["f0_out"],g.math("Start to contact","SUBTRACT",L,q))
    f1=g.switch("Freeze end","FLOAT",hit,auto["f1_out"],g.math("End to contact","SUBTRACT",r,R))
    fixed=g.call("Shared mapping knots",manual,**args,auto_valid=and_all(g,"Certified interval",auto["request_valid"],found),
        q=q,r=r,f0=f0,f1=f1,lo=L,hi=R)
    use=g.boolean("Manual or station contacts","OR",i["manual"],hit)
    for key,v in (("f0_out",f0),("f1_out",f1),("miss",miss),
                  ("conflict",and_all(g,"Unusable manual request",i["manual"],auto["valid"],g.boolean("No allocation","NOT",found)))):
        g.put(g.ins(o,key),v)
    g.put(g.ins(o,"map"),g.switch("Final mapping","BUNDLE",use,g.pack("Automatic",MAP_ITEMS,auto),
        g.pack("Protected",MAP_ITEMS,fixed)))
    return g


def build_origin_anchor(bpy):
    """Translate only the supplied branch using the guide before Straight Margins.

    Public Result supplies restored selected geometry, never its bypass.
    Bent Guide supplies its standalone preview.
    """
    fields=(("geo","Finished geometry","GEO"),("active","Place output","BOOL"),("guide","Original guide","GEO"),
            ("mode","Anchor","INT"),("before","Length before","DIST"),("axis","Bend axis","INT"),
            ("invert","Invert bend","BOOL"),("offset","Local offset","VECTOR"),("table","Length controls","GEO"))
    g,i,o=stage(bpy,"Origin Anchor",fields,(("result","Placed geometry","GEO"),))
    guide=i["guide"]
    pos=g.output(g.node("Position","GeometryNodeInputPosition"),"Position")
    index=g.output(g.node("Station index","GeometryNodeInputIndex"),"Index")
    size=g.node("Guide size","GeometryNodeAttributeDomainSize",component="MESH")
    g.wire(size,Geometry=guide)
    last=g.math("Last station","SUBTRACT",g.output(size,"Point Count"),1.)
    start=sample_point(g,"Start",guide,pos,0,"FLOAT_VECTOR")
    end=sample_point(g,"End",guide,pos,last,"FLOAT_VECTOR")
    corner=g.combine("Virtual corner",i["before"],0.)

    # Use ordered arc distance, including when the two arms overlap in XYZ.
    distance=read_point(g,"Distance",MAP_S,"FLOAT")
    tags=read_point(g,"Station roles",GUIDE_TAG,"INT")
    begin=point_stat(g,"Bend start",guide,distance,tag_flag(g,"Start tag",tags,TAG_A))
    finish=point_stat(g,"Bend end",guide,distance,tag_flag(g,"End tag",tags,TAG_B))
    half=g.math("Half bend","MULTIPLY",g.math("Bend length","SUBTRACT",finish,begin),.5)
    middle_s=g.math("Middle distance","ADD",begin,half)
    precedes=g.compare("Before middle","LESS_EQUAL",distance,middle_s)
    left=point_stat(g,"Left station",guide,index,precedes)
    right=g.math("Right station","ADD",left,1.)
    a=sample_point(g,"Left distance",guide,distance,left,"FLOAT")
    b=sample_point(g,"Right distance",guide,distance,right,"FLOAT")
    p=sample_point(g,"Left point",guide,pos,left,"FLOAT_VECTOR")
    q=sample_point(g,"Right point",guide,pos,right,"FLOAT_VECTOR")
    # At the last or collapsed station the clamped positions coincide.
    fraction=g.math("Edge fraction","DIVIDE",g.math("Offset","SUBTRACT",middle_s,a),
                    g.math("Edge length","SUBTRACT",b,a))
    middle=g.vector_math("Bend middle","ADD",p,vscale(g,"Edge offset",g.vector_math("Edge","SUBTRACT",q,p),fraction))

    # Uniform switches keep the midpoint statistics off the simple paths.
    point=g.switch("Middle or start","VECTOR",g.compare("Use middle","EQUAL",i["mode"],1,"INT"),start,middle)
    point=g.switch("Use end point","VECTOR",g.compare("Use end","EQUAL",i["mode"],2,"INT"),point,end)
    point=g.switch("Use corner point","VECTOR",g.compare("Use corner","EQUAL",i["mode"],3,"INT"),point,corner)
    anchor_s=g.switch("Middle or start S","FLOAT",g.compare("Middle ref","EQUAL",i["mode"],1,"INT"),0.,middle_s)
    anchor_s=g.switch("End S","FLOAT",g.compare("End ref","EQUAL",i["mode"],2,"INT"),anchor_s,point_stat(g,"Final S",guide,distance))
    anchor_s=g.switch("Corner S","FLOAT",g.compare("Corner ref","EQUAL",i["mode"],3,"INT"),anchor_s,middle_s)
    point=scaled_path_point(g,"Length anchor",i["table"],anchor_s,point)
    factors=g.combine("Invert length",g.switch("Length sign","FLOAT",i["invert"],1.,-1.),1.,1.)
    local=axis_coordinates(g,g.vector_math("Orient anchor","MULTIPLY",point,factors),i["axis"],inverse=True)
    delta=g.vector_math("Place anchor at offset","SUBTRACT",i["offset"],local)
    move=g.node("Translate finished geometry","GeometryNodeTransform")
    g.wire(move,Geometry=i["geo"],Translation=delta)
    g.put(g.ins(o,"result"),g.switch("Positioned output","GEOMETRY",i["active"],i["geo"],g.output(move)))
    return g


def build_finish(bpy):
    """D12 selected result only: canonical J then T^T (R22), winding and R18 cleanup.
    R02 all-False exact bypass; no welding or cleanup of bypass.
    """
    g,i,o=stage(bpy,"D12 Restore and join",
        (("geo","Deformed selected result","GEO"),("bypass","Unchanged bypass","GEO"),("has_faces","Has selection","BOOL"),
         ("axis","Original working axis","INT"),("invert","Invert Bend","BOOL")),
        (("result","Restored result","GEO"),("selected","Restored selected","GEO")))
    pos=g.output(g.node("Final canonical position","GeometryNodeInputPosition"),"Position")
    x,y,z=g.xyz("Canonical components",pos)
    x=g.switch("Independent Invert Length","FLOAT",i["invert"],x,g.math("Reflect canonical X","MULTIPLY",x,-1.))
    p=axis_coordinates(g,g.combine("Canonical reflected position",x,y,z),i["axis"],inverse=True)
    mesh=g.set_position("Restore local coordinates",i["geo"],p)
    flip=g.node("Correct Invert winding","GeometryNodeFlipFaces");g.wire(flip,Mesh=mesh,Selection=i["invert"])
    remove=g.node("Remove only reserved attributes on selected result","GeometryNodeRemoveAttribute")
    set_menu(remove,"Pattern Mode","WILDCARD","Wildcard")
    g.wire(remove,Geometry=g.output(flip,"Mesh"),Name="Z_Bend_*")
    selected=g.output(remove)
    final=g.join("Join selected and untouched bypass",selected,i["bypass"])
    g.put(g.ins(o,"selected"),selected)
    g.put(g.ins(o,"result"),g.switch("Exact all-False bypass","GEOMETRY",i["has_faces"],i["bypass"],final))
    return g


def build_preview_candidate(bpy):
    """D13 native internal selector; supplied stage geometry is authoritative.

    Result is already restored/cleaned by D12; do not touch its bypass.
    Preview branches are standalone, not overlays. Pre-deformation branches
    use T_inverse only, while the bent guide also receives output J.
    The separate Bounds setup is handled by the root, not this selector.
    Flat Guide remains the actual finalized stage output.
    """
    modes=("result","bent","flat","prepared","sliced","cutters")
    fields=(("mode","Preview index","INT"),("axis","Working axis","INT"),
            ("invert","Invert Bend","BOOL"),("radius","Guide point radius","DIST"))
    for k in modes:
        fields+=((k,k.capitalize()+" stage geometry","GEO"),(k+"_valid",k.capitalize()+" stage valid","BOOL"))
    g,i,o=stage(bpy,"D13 Internal Preview selector",fields,(("preview","Selected preview geometry","GEO"),("valid","Selected preview valid","BOOL")))
    pos=g.output(g.node("Working position","GeometryNodeInputPosition"),"Position")
    x,y,zz=g.xyz("Working coordinates",pos)
    reflected=g.combine("Bent output J",g.switch("Independent bent preview invert","FLOAT",i["invert"],x,g.math("Reflect bent X","MULTIPLY",x,-1.)),y,zz)
    # axis_coordinates has local node IDs, so compute its inverse field once
    # using the stage-selected reflection before any geometry is decorated.
    is_bent=g.compare("Bent Guide selected","EQUAL",i["mode"],1,"INT")
    local=axis_coordinates(g,g.switch("Reflection only for bent guide","VECTOR",is_bent,pos,reflected),i["axis"],inverse=True)
    nonresult=i["bent"]
    selected_valid=i["result_valid"]
    for j,k in enumerate(modes):
        active=g.compare("Preview choice "+k,"EQUAL",i["mode"],j,"INT")
        selected_valid=g.switch("Validity "+k,"BOOLEAN",active,selected_valid,i[k+"_valid"])
        if j>1:nonresult=g.switch("Select "+k,"GEOMETRY",active,nonresult,i[k])
    recognized=and_all(g,"Known Preview index",g.compare("Preview lower","GREATER_EQUAL",i["mode"],0,"INT"),
                  g.compare("Preview upper","LESS_EQUAL",i["mode"],len(modes)-1,"INT"))
    axis_ok=and_all(g,"Known working axis",g.compare("Axis lower","GREATER_EQUAL",i["axis"],0,"INT"),
                  g.compare("Axis upper","LESS_EQUAL",i["axis"],2,"INT"))
    guide=g.boolean("Guide display mode","OR",is_bent,g.compare("Flat Guide selected","EQUAL",i["mode"],2,"INT"))
    radius_ok=g.compare("Finite point radius","LESS_EQUAL",g.math("Absolute radius","ABSOLUTE",i["radius"]),3.402823e38)
    # The agreed technical minimum applies to the displayed radius, never
    # to source meshes or positions. The actual mesh edges are preserved.
    radius=g.math("Effective preview point radius","MAXIMUM",i["radius"],1e-5)
    local_geo=g.set_position("Restore stage to object space",nonresult,local)
    # Mesh instances use ordinary mesh shaders rather than the Point Cloud
    # draw path (author observed stalled EEVEE point shader compilation).
    marker=g.node("Guide marker ico sphere","GeometryNodeMeshIcoSphere")
    g.wire(marker,Radius=radius,Subdivisions=1)
    wire_marker=g.delete("Keep marker edges without faces",g.output(marker,"Mesh"),"FACE","ONLY_FACE",True)
    points=g.node("Instance guide markers directly on vertices","GeometryNodeInstanceOnPoints")
    g.wire(points,Points=local_geo,Instance=wire_marker)
    decorated=g.join("Guide wire and marker instances",local_geo,g.output(points,"Instances"))
    preview=g.switch("Decorate guides only","GEOMETRY",guide,local_geo,decorated)
    remove=g.node("Clean reserved attributes only on standalone preview","GeometryNodeRemoveAttribute")
    set_menu(remove,"Pattern Mode","WILDCARD","Wildcard")
    g.wire(remove,Geometry=preview,Name="Z_Bend_*")
    is_result=g.compare("Result selected","EQUAL",i["mode"],0,"INT")
    valid=and_all(g,"Valid selected stage only",recognized,selected_valid,
        g.boolean("Result already in local space or valid basis","OR",is_result,axis_ok),
        g.boolean("Guide radius only when applicable","OR",g.boolean("Not guide","NOT",guide),radius_ok))
    selected=g.switch("Result already finished, never clean bypass","GEOMETRY",is_result,g.output(remove),i["result"])
    g.put(g.ins(o,"preview"),empty_when(g,"Invalid requested stage has no substitute",valid,selected))
    g.put(g.ins(o,"valid"),valid)
    return g


def public_value_matches(param,actual):
    """Compare RNA read-back with the agreed default, allowing float32 rounding."""
    expected=param.default
    if param.kind in ("PAIR","ANGLES","VECTOR"):
        actual=tuple(actual)
        return len(actual)==len(expected) and all(isclose(a,b,rel_tol=1e-6,abs_tol=1e-8) for a,b in zip(actual,expected))
    if param.kind in ("ANGLE","FLOAT","DIST","PERCENT"):
        return isclose(actual,expected,rel_tol=1e-6,abs_tol=1e-8)
    return actual==expected


def finalize_public_interface(root):
    """Finish interface propagation *before* attaching to a NodesModifier.

    Menu values are RNA enum identifiers, not the integers emitted by the
    corresponding internal Menu Switch. Obtain fresh interface items by ID.
    """
    ids={p.key:root.io[p.key].identifier for p in PARAMS}
    root.tree.interface_update(root.bpy.context)
    items={s.identifier:s for s in root.tree.interface.items_tree if s.item_type=="SOCKET"}
    for p in PARAMS:
        item=items[ids[p.key]]
        if p.kind=="MENU":
            menu=root.nodes["Decode "+p.key]
            if tuple(it.name for it in menu.enum_items)!=p.entries:
                raise BuildError(f"{p.key}: unexpected menu items")
        item.default_value=p.default
    root.tree.interface_update(root.bpy.context)
    items={s.identifier:s for s in root.tree.interface.items_tree if s.item_type=="SOCKET"}
    for p in PARAMS:
        actual=items[ids[p.key]].default_value
        if not public_value_matches(p,actual):
            raise BuildError(f"{p.key}: group default {actual!r} != {p.default!r}")
    return ids


def initialize_modifier_inputs(mod,ids):
    """Set actual per-modifier RNA properties, not only node-group defaults.

    This is the 5.2+ RNA API used by target Blender 5.3. The group is complete
    and the new modifier stays disabled until every input reads back correctly.
    Do not use legacy mod['Socket_N'] IDProperties or reset existing modifiers.
    """
    for p in PARAMS:
        try:
            prop=getattr(mod.properties.inputs,ids[p.key])
            if p.key=="selective":
                prop.type="VALUE"
            prop.value=p.default
        except Exception as exc:
            raise BuildError(f"{p.key} ({ids[p.key]}): cannot initialize modifier input: {exc}") from exc
    values={}
    for p in PARAMS:
        try:
            prop=getattr(mod.properties.inputs,ids[p.key])
            actual=prop.value
            if p.key=="selective" and prop.type!="VALUE":
                raise BuildError("Selective must start in VALUE mode")
            if not public_value_matches(p,actual):
                raise BuildError(f"modifier value {actual!r} != {p.default!r}")
            values[p.key]=list(actual) if p.kind in ("PAIR","ANGLES","VECTOR") else actual
        except Exception as exc:
            raise BuildError(f"{p.key} ({ids[p.key]}): modifier read-back failed: {exc}") from exc
    return values


def build_public_output(bpy):
    """Return the live diagnostics for the output the user is actually viewing."""
    flags=(("setup_active","Show bounds"),("is_result","Show result"),("selected","Has faces"),
           ("guide","Guide"),("margins","Margins"),("tri_enabled","Use triangles"),("tri_valid","Triangles"),
           ("preview","Preview"),("bounds","Bounds"))
    fields=(("normal","Result or preview","GEO"),("setup","Bounds display","GEO"),("angle","Angle","ANGLE"),
            ("checks","Cut checks","BUNDLE"),("map","Mapping","BUNDLE"))
    fields+=tuple((key,label,"BOOL") for key,label in flags)
    g,i,o=stage(bpy,"Result and messages",fields,(
        ("result","Geometry","GEO"),("failed","Output unavailable","BOOL"),("reason","Reason","STRING"),
        ("planar_failed","Planar skipped","BOOL"),("tri_failed","Triangulation skipped","BOOL"),
        ("large_angle","Large angle","BOOL")))
    i.update(g.unpack("Cut checks",CUT_CHECKS,i["checks"]))
    i["mapping"]=g.unpack("Mapping",MAP_ITEMS,i["map"])["valid"]
    output=g.switch("Bounds setup or normal output","GEOMETRY",i["setup_active"],i["normal"],i["setup"])
    g.put(g.ins(o,"result"),output)
    normal=g.boolean("Normal display","NOT",i["setup_active"])
    result=and_all(g,"Selected result",normal,i["is_result"],i["selected"])
    stages=(("guide","Bend guide"),("margins","Straight Margins"),("mapping","Mapping / Freeze / Snap"),
            ("sections","Bend sections"),("stations","Support stations"),("flat","Flat Guide or cut plan"),
            ("slicing","Island slicing"),("bend","Deformation"))
    # Choose the earliest failed dependency; skip stages unused by this preview.
    message=""
    valid=True
    for key,label in reversed(stages):
        message=g.switch(label+" message","STRING",i[key],
                         label+" could not be calculated. Showing the original mesh.",message)
        valid=g.boolean(label+" valid","AND",i[key],valid)
    if OPT21_LAZY_MESSAGES:
        result_error=g.switch("Only requested result checks stages","BOOLEAN",result,False,g.boolean("Invalid bend stages","NOT",valid))
        preview_mode=and_all(g,"Requested non-result preview",normal,g.boolean("Preview selected","NOT",i["is_result"]))
        preview_error=g.switch("Only requested preview validity","BOOLEAN",preview_mode,False,g.boolean("Preview unavailable","NOT",i["preview"]))
        bounds_error=g.switch("Only displayed bounds validity","BOOLEAN",i["setup_active"],False,g.boolean("Bounds unavailable","NOT",i["bounds"]))
        message=g.switch("Only a failed result needs stage details","STRING",result_error,"",message)
    else:
        result_error=and_all(g,"Required stage failed",result,g.boolean("Invalid bend stages","NOT",valid))
        preview_error=and_all(g,"Preview failed",normal,g.boolean("Preview selected","NOT",i["is_result"]),
                              g.boolean("Preview unavailable","NOT",i["preview"]))
        bounds_error=and_all(g,"Bounds failed",i["setup_active"],g.boolean("Bounds unavailable","NOT",i["bounds"]))
    message=g.switch("Requested preview message","STRING",preview_error,message,
                     "Requested preview unavailable. Showing the original mesh.")
    message=g.switch("Bounds message","STRING",bounds_error,message,
                     "Active bounds are undefined. Showing the original mesh.")
    g.put(g.ins(o,"reason"),message)
    g.put(g.ins(o,"failed"),g.boolean("Output failed","OR",result_error,
                                      g.boolean("Preview or bounds failed","OR",preview_error,bounds_error)))
    if OPT21_LAZY_MESSAGES:
        recovered=g.switch("Only requested result needs complete bend","BOOLEAN",result,False,i["bend"])
        g.put(g.ins(o,"planar_failed"),g.switch("Check Planar only for complete displayed bend","BOOLEAN",recovered,False,g.boolean("Invalid Planar","NOT",i["planar"])))
        need_tri=and_all(g,"Enabled triangulation of complete bend",recovered,i["tri_enabled"])
        g.put(g.ins(o,"tri_failed"),g.switch("Check triangles only for requested triangulation","BOOLEAN",need_tri,False,g.boolean("Invalid triangles","NOT",i["tri_valid"])))
    else:
        recovered=and_all(g,"Complete bend available",result,i["bend"])
        g.put(g.ins(o,"planar_failed"),and_all(g,"Skipped Planar",recovered,g.boolean("Invalid Planar","NOT",i["planar"])))
        g.put(g.ins(o,"tri_failed"),and_all(g,"Skipped triangulation",recovered,i["tri_enabled"],
                                            g.boolean("Invalid triangles","NOT",i["tri_valid"])))
    g.put(g.ins(o,"large_angle"),and_all(g,"Large bend angle",normal,i["selected"],
        g.compare("Over 120 degrees","GREATER_THAN",g.math("Absolute angle","ABSOLUTE",i["angle"]),2*pi/3)))
    return g


def modifier_messages(root, status):
    """Root warnings feed Blender's per-modifier Errors panel, including saved .blend files."""
    for key,label,severity,message in (
        ("failed","Output","ERROR",status["reason"]),
        ("planar_failed","Planar supports","ERROR",
         "Planar supports skipped. Showing the complete bend without these cuts. Check folded faces or use Follow Profile."),
        ("tri_failed","Triangulation","ERROR",
         "Requested triangulation skipped. Showing the polygons before triangulation. Check for collapsed faces or change Method."),
        ("large_angle","Angle","WARNING","Bend angles beyond 120 degrees can produce folded faces."),
    ):
        warning=root.node(label+" message","GeometryNodeWarning",warning_type=severity)
        root.wire(warning,Show=status[key],Message=message)


def generate(obj=None):
    """Build a NEW independent Z-Bend modifier. Returns (modifier, report).
    No data mutation before target/object checks. Preserve disabled partial
    graphs on failure. Success means assembled, not native-verified.
    """
    import bpy
    require_target(bpy)
    if obj is None:obj=bpy.context.view_layer.objects.active
    if obj is None or obj.type!="MESH":raise BuildError("Active mesh object required")
    if obj.mode!="OBJECT":raise BuildError("Run Z-Bend in Object Mode")
    t=time.monotonic();groups=[];report={"checkpoint":CHECKPOINT,"release_version":VERSION,"test_build":VERSION,
        "version":list(bpy.app.version),"status":"BUILDING","ready_for_manual_test":False,
        "manual_qa_ready":False,"native_validation":"EXPERIMENT_NOT_RUN",
        "open":INCOMPLETE,"stages":[],"errors":[]}
    mod=None;root=None
    try:
        mod=obj.modifiers.new(f"Z-Bend [{VERSION} - building]","NODES")
        mod.show_viewport=False;mod.show_render=False
        root=Graph(bpy,f"Z-Bend | {VERSION}","ROOT")
        groups.append(root)
        # Do not bind an empty interface; construction changes its menu definitions and defaults.
        root.tree.description=f"Z-Bend {VERSION}. Reserved attributes Z_Bend_*. Preview replaces Result (Render/Apply)."
        root.interface("geo","Geometry","GEO")
        panels={}
        for p in (p for p in PARAMS if p.panel!="Final Position" and p.key not in ("cleanup_cuts","only_selective","invert_selective","cut_length")+THICKNESS_ZONE_KEYS):
            # Create panels lazily so Geometry and Selective precede all panels.
            panel_name="Guide Shape" if p.key=="thickness_compensation" else p.panel
            if panel_name and panel_name not in panels:
                panel=root.tree.interface.new_panel(name=panel_name,default_closed=dict(PANELS)[panel_name])
                panels[panel_name]=panel
            panel=panels.get(panel_name)
            item=root.interface(p.key,p.label,p.kind,default=p.default,panel=panel,limits=p.limits,description=p.description,field=p.key=="selective")
            if p.key=="width" and hasattr(item,"step"):
                item.step=.1
        root.interface("result","Geometry","GEO","OUTPUT")
        # Allocate the TEST 10 anchor ID before adding the new panel and socket.
        anchor_param=BY_KEY["origin_anchor"]
        anchor_item=root.interface(anchor_param.key,anchor_param.label,anchor_param.kind,description=anchor_param.description)
        final_panel=root.tree.interface.new_panel(name=anchor_param.panel,default_closed=False)
        panels[anchor_param.panel]=final_panel
        root.tree.interface.move_to_parent(anchor_item,final_panel,0)
        offset_param=BY_KEY["anchor_offset"]
        root.interface(offset_param.key,offset_param.label,offset_param.kind,default=offset_param.default,
                       panel=final_panel,description=offset_param.description)
        # Move the existing panel after allocating every stable socket ID.
        root.tree.interface.move(final_panel,panels["Orientation"].position)
        cleanup_param=BY_KEY["cleanup_cuts"]
        cleanup_item=root.interface(cleanup_param.key,cleanup_param.label,cleanup_param.kind,
            default=cleanup_param.default,panel=panels["Topology"],description=cleanup_param.description)
        root.tree.interface.move_to_parent(cleanup_item,panels["Topology"],0)
        # Allocate only after all TEST22 sockets, preserving Modifier Link IDs.
        only_param=BY_KEY["only_selective"]
        only_item=root.interface(only_param.key,only_param.label,only_param.kind,
            default=only_param.default,panel=panels["Advanced"],description=only_param.description)
        root.tree.interface.move_to_parent(only_item,panels["Advanced"],root.io["preview"].position+1)
        # Allocate the new panel and sockets after every historical socket ID.
        thickness_panel=root.tree.interface.new_panel(name="Thickness Compensation",default_closed=False)
        panels["Thickness Compensation"]=thickness_panel
        root.tree.interface.move(thickness_panel,panels["Bounds"].position)
        root.tree.interface.move_to_parent(root.io["thickness_compensation"],thickness_panel,0)
        for key in THICKNESS_ZONE_KEYS:
            if key in AUTO_TRANSIT_KEYS:continue
            p=BY_KEY[key]
            root.interface(p.key,p.label,p.kind,default=p.default,panel=thickness_panel,limits=p.limits,description=p.description)
        # Keep the accepted Start/End pair identifiers 61 and 63. Retire Snap Zones.
        root.tree.interface.move_to_parent(root.io["thickness_end_cuts"],thickness_panel,8)
        # Append new sockets after the 1.3 interface to preserve public IDs.
        p=BY_KEY["invert_selective"]
        inv=root.interface(p.key,p.label,p.kind,default=p.default,description=p.description)
        root.tree.interface.move(inv,root.io["selective"].position+1)
        for key in AUTO_TRANSIT_KEYS:
            p=BY_KEY[key]
            root.interface(key,p.label,p.kind,default=p.default,panel=thickness_panel,limits=p.limits,description=p.description)
        detail=root.tree.interface.new_panel(name="Manual Transit",default_closed=True)
        root.tree.interface.move_to_parent(detail,thickness_panel,len(thickness_panel.interface_items))
        for arm_key in ("start","end"):
            for opt in ("cuts","scale","pivot","angles"):
                root.tree.interface.move_to_parent(root.io["thickness_"+arm_key+"_"+opt],detail,len(detail.interface_items))
        # Allocate last so the existing 61 socket identifiers survive group replacement.
        p=BY_KEY["cut_length"]
        cut_item=root.interface(p.key,p.label,p.kind,default=p.default,panel=panels[p.panel],limits=p.limits,description=p.description)
        root.tree.interface.move_to_parent(cut_item,panels[p.panel],root.io["custom_length"].position)
        i=root.inputs();o=root.outputs()
        # Keep a panel's inputs near their consumers.
        local_inputs={name:root.node(name+" inputs","NodeGroupInput") for name in panels}
        raw={p.key:root.outs(local_inputs[p.panel] if p.panel else i,p.key) for p in PARAMS}
        values={k:(root.select_menu(k,v,BY_KEY[k]) if BY_KEY[k].kind=="MENU" else v) for k,v in raw.items()}
        # Public 0..100% -> internal 1..0. No clamp: D09 guards the valid range.
        uniform_weight=root.math("Uniform weight from thickness compensation","DIVIDE",
            root.math("Remaining uniform percentage","SUBTRACT",100.,values["thickness_compensation"]),100.)
        linked_pair=build_distance_pair(bpy,True)
        independent_pair=build_distance_pair(bpy,False)
        groups.extend((linked_pair,independent_pair))
        pairs={}
        for key in sorted(INHERITED|INDEPENDENT):
            pair=root.call("Read "+key.replace("_"," "),linked_pair if key in INHERITED else independent_pair,pair=values[key])
            pairs[key]=pair["first"],pair["second"]
        sel=build_selective(bpy);groups.append(sel)
        mask=root.boolean("Effective Selective on faces","XOR",values["selective"],values["invert_selective"])
        split=root.call("D02 Selective",sel,geo=root.outs(i,"geo"),mask=mask,realize=values["realize"])
        prep=build_prepare(bpy);groups.append(prep)
        use_custom=root.compare("Use Custom Bounds","EQUAL",values["bounds_mode"],1,"INT")
        prepared=root.call("D03 Prepare",prep,geo=split["selected"],axis=values["axis"],mx=values["mirror_x"],my=values["mirror_y"],mz=values["mirror_z"],
                           custom=use_custom,min=values["bounds_min"],max=values["bounds_max"])
        lengths=pairs["length"]
        size=build_size(bpy);groups.append(size)
        decoded=root.call("D01 Effective Setbacks",size,l0=lengths[0],l1=lengths[1],
                          a0=pairs["setback"][0],a1=pairs["setback"][1],r0=pairs["radius"][0],r1=pairs["radius"][1],
                          h0=pairs["straight_length"][0],h1=pairs["straight_length"][1],mode=values["size_mode"],angle=values["angle"])
        seed=build_seed(bpy);groups.append(seed)
        bent=build_bent_guide(bpy);groups.append(bent)
        profile=build_profile_field(bpy);groups.append(profile)
        pcr=build_pcr(bpy);groups.append(pcr)
        delta=build_profile_delta(bpy);groups.append(delta)
        measure=build_chord_measure(bpy,profile,delta);groups.append(measure)
        solver=build_equal_chord(bpy,profile,pcr,delta,check=measure);groups.append(solver)
        general=build_general_guide(bpy,seed,bent,profile,solver);groups.append(general)
        special=build_special_guide(bpy,seed,bent);groups.append(special)
        station_pair=build_station_pair(bpy);groups.append(station_pair)
        unified=build_guide_pair_candidate(bpy,general,special,station_pair);groups.append(unified)
        unified_out=root.call("D04 D05 Unified guide candidate",unified,l0=lengths[0],l1=lengths[1],
                    s0=decoded["s0"],s1=decoded["s1"],angle=values["angle"],profile=values["profile"],segments=values["segments"])
        # Single unified GuidePair supplies the D06 research pipeline.
        # Older G3-02/03 groups remain regression fixtures, not fallback.
        snap_straights=build_snap_straights(bpy);groups.append(snap_straights)
        margins=build_straight_margins(bpy,snap_straights);groups.append(margins)
        after=root.call("D06 Straight Margins",margins,before_bent=unified_out["bent"],before_flat=unified_out["flat"],before_valid=unified_out["valid"],before_length=unified_out["length"],m0=pairs["margins"][0],m1=pairs["margins"][1],snap=values["snap_margins"],rule=values["snap_rule"])
        affine=build_affine_map_field(bpy);groups.append(affine)
        auto=build_auto_mapping(bpy,affine);groups.append(auto)
        ax,_,_=root.xyz("Effective source minimum",prepared["eff_min"])
        bx,_,_=root.xyz("Effective source maximum",prepared["eff_max"])
        paired_field=build_paired_map_field(bpy);groups.append(paired_field)
        allocation=build_width_field(bpy);groups.append(allocation)
        manual_fixed=build_manual_fixed(bpy,paired_field,allocation);groups.append(manual_fixed)
        pairs_solver=build_station_pairs(bpy,allocation);groups.append(pairs_solver)
        mapper=build_mapping_choice(bpy,auto,pairs_solver,manual_fixed);groups.append(mapper)
        resize=root.compare("Custom final length","EQUAL",values["length_mode"],2,"INT")
        on_guide=root.compare("Custom on guide","EQUAL",values["length_mode"],3,"INT")
        custom=root.boolean("Custom planning","OR",resize,on_guide)
        explicit_cut=and_all(root,"User specified cut span",custom,root.compare("Positive Cut Length","GREATER_THAN",values["cut_length"],0.))
        original_span=root.math("Effective mesh span","SUBTRACT",bx,ax)
        cut_span=root.switch("Virtual occupied length","FLOAT",explicit_cut,original_span,values["cut_length"])
        planning_mode=root.switch("Use fixed guide interval","INT",custom,values["length_mode"],
            root.switch("Source length or custom interval","INT",explicit_cut,1,2))
        resize=and_all(root,"Separate final length",resize,root.compare("Positive Final Length","GREATER_THAN",values["custom_length"],0.))
        solution=root.call("Map length",mapper,
            guide=after["bent"],guide_valid=after["valid"],length=after["length"],selected=split["has_faces"],
            a=ax,b=bx,mode=planning_mode,custom=cut_span,alignment=values["alignment"],offset=values["placement"],
            f0=pairs["freeze"][0],f1=pairs["freeze"][1],snap=values["snap_freeze"],rule=values["snap_rule"],
            manual=values["manual"],width=values["width"],bias=values["bias"])
        mapping=solution["map"]

        uv_check=build_cleanup_uv_witness(bpy);groups.append(uv_check)
        dissolve_one=build_cleanup_one(bpy,uv_check);groups.append(dissolve_one)
        slice_birth=build_cut_birth(bpy);groups.append(slice_birth)
        transit=build_transit_coordinate(bpy);groups.append(transit)
        slice_cleanup=build_cleanup_slice_vertices(bpy,dissolve_one,transit=True);groups.append(slice_cleanup)
        support_birth=build_cut_birth(bpy,planar=True);groups.append(support_birth)
        support_cleanup=build_cleanup_slice_vertices(bpy,dissolve_one,planar=True);groups.append(support_cleanup)
        cut=build_axis_cut(bpy);groups.append(cut)
        boundary_agreement=build_cut_boundary_agreement(bpy);groups.append(boundary_agreement)
        paired_cleanup=build_peel_pair(bpy,slice_cleanup,boundary_agreement,runtime=True);groups.append(paired_cleanup)
        legacy_repeat=build_axis_repeat(bpy,cut,guard=True,transit=transit);groups.append(legacy_repeat)
        peel_repeat=build_axis_repeat(bpy,cut,guard=True,birth=slice_birth,cleanup=slice_cleanup,pair=paired_cleanup,transit=transit);groups.append(peel_repeat)
        repeat=build_repeat_choice(bpy,legacy_repeat,peel_repeat);groups.append(repeat)
        sections=build_section_table(bpy);groups.append(sections)
        arm=build_transit_side(bpy,paired_field);groups.append(arm)
        zone_limits=build_thickness_zone_limits(bpy,arm);groups.append(zone_limits)
        zone_sections=build_thickness_zones(bpy,sections,paired_field,zone_limits);groups.append(zone_sections)
        side_weights={key:root.math(key+" uniform weight","DIVIDE",
            root.math(key+" remaining percentage","SUBTRACT",100.,values[key]),100.) for key in ("thickness_start","thickness_end")}
        auto_mode=root.compare("Automatic transit","EQUAL",values["transit_mode"],0,"INT")
        position=root.math("Position fraction","MULTIPLY",values["transit_position"],.01)
        end_position=root.switch("Link arm fractions","FLOAT",values["transit_symmetric"],
            root.math("End position fraction","MULTIPLY",values["transit_end_position"],.01),position)
        profile_depth=dict(ymin=root.xyz("Minimum shape depth",prepared["actual_min"])[1],
            ymax=root.xyz("Maximum shape depth",prepared["actual_max"])[1],
            origin=root.math("Flat guide depth","MULTIPLY",root.math("Signed turn","SIGN",values["angle"]),values["curve_depth"]))
        references=root.unpack("Length references",MAP_ITEMS,mapping)
        zone=root.call("Thickness compensation",zone_sections,guide=after["bent"],guide_valid=after["valid"],map=mapping,main=uniform_weight,
            auto=auto_mode,position0=position,position1=end_position,
            start=side_weights["thickness_start"],end=side_weights["thickness_end"],
            x0=pairs["thickness_start_cuts"][0],y0=pairs["thickness_start_cuts"][1],
            x1=pairs["thickness_end_cuts"][0],y1=pairs["thickness_end_cuts"][1],
            scale0=values["thickness_start_scale"],scale1=values["thickness_end_scale"],
            pivot0=values["thickness_start_pivot"],pivot1=values["thickness_end_pivot"],
            angles0=values["thickness_start_angles"],angles1=values["thickness_end_angles"],
            f0=solution["f0_out"],f1=solution["f1_out"],**profile_depth)
        final_length=build_final_length(bpy);groups.append(final_length)
        resize_data=root.call("Final length controls",final_length,table=zone["table"],
            knots=references["knots"],custom=resize,target=values["custom_length"],
            f0=solution["f0_out"],f1=solution["f1_out"],span=cut_span)
        fit_arm=build_auto_transit_fit(bpy,paired_field,arm);groups.append(fit_arm)
        # An explicit Cut Length locks even the automatic oblique cuts. At
        # zero retain 1.4's skin balancing calibrated on the resized spans.
        fit_table=root.switch("Automatic transit calibration","GEOMETRY",explicit_cut,resize_data["table_out"],zone["table"])
        zone["table"]=resize_data["table_out"]
        for j,name in enumerate(("Start","End")):
            fit=root.call(name+" automatic transit",fit_arm,geo=prepared["geo_out"],table=fit_table,
                knots=references["knots"],stations=references["stations"],end=bool(j),rows=zone["fit"+str(j)],**profile_depth)
            updated=zone["table"]
            for key,val in zip(TRANSIT_DATA[3*j:3*j+3],("outer","inner","slope")):
                updated=store_point(root,"Balance "+key,updated,key,"FLOAT_VECTOR",fit[val])
            zone["table"]=root.switch(name+" fitted controls","GEOMETRY",fit["use"],zone["table"],updated)
            zone["limited"]=root.boolean(name+" or previous limit","OR",zone["limited"],fit["limited"])
        deform=build_deform_sections(bpy);groups.append(deform)
        plan=build_cut_plan(bpy);groups.append(plan)
        support_stations=build_support_stations(bpy,paired_field);groups.append(support_stations)
        follow_union=build_follow_cut_union(bpy);groups.append(follow_union)
        follow_plan=build_follow_cut_plan(bpy,plan,follow_union);groups.append(follow_plan)
        finalized=build_finalized_flat_candidate(bpy,follow_plan,follow=True,transit=transit);groups.append(finalized)
        filter_plan=build_finalized_plan_filter(bpy);groups.append(filter_plan)
        planar_rows=build_planar_support_rows(bpy);groups.append(planar_rows)
        support_guides=build_support_guides(bpy,support_stations,planar_rows);groups.append(support_guides)
        planar_cut=build_axis_cut(bpy,planar=True);groups.append(planar_cut)
        planar_repeat=build_planar_support_repeat(bpy,planar_cut,birth=support_birth,cleanup=support_cleanup);groups.append(planar_repeat)
        local=build_local_transit(bpy,transit);groups.append(local)
        islands=build_island_slicing(bpy,filter_plan,repeat,canonical=True,transit=transit,local=local,post=(paired_field,deform,planar_repeat));groups.append(islands)
        paired_pipeline=build_paired_deform_pipeline(bpy,sections,filter_plan,islands,paired_field,deform,
            supports=support_stations,planar=planar_rows,finalized=finalized,recover=True,support_guides=support_guides,external_sections=True);groups.append(paired_pipeline)
        support_args=dict(start=values["support_start"],end=values["support_end"],placement=values["support_placement"],
            g0=pairs["support_gap"][0],g1=pairs["support_gap"][1])
        candidate=root.call("D06 D10 Requested selected pipeline",paired_pipeline,
            geo=prepared["geo_out"],guide=after["bent"],guide_valid=after["valid"],map=zone["mapped_out"],section_table=zone["table"],sections_valid=zone["valid"],
            angle=values["angle"],depth=values["curve_depth"],optimize=values["optimize"],
            collect=root.compare("Slicing Cutters selected","EQUAL",values["preview"],5,"INT"),cleanup=values["cleanup_cuts"],**support_args)
        checks=root.unpack("Cut checks",CUT_CHECKS,candidate["checks"])
        tri=build_triangulation(bpy);groups.append(tri)
        reflection=build_reflection_witness(bpy,sections,paired_field,deform,external_sections=True);groups.append(reflection)
        pairing=build_quad_cycle_indexed(bpy);groups.append(pairing)
        feasibility=build_quad_diagonal_witness(bpy,runtime=True);groups.append(feasibility)
        order=build_coordinate_order(bpy);groups.append(order)
        ordinary=build_quad_symmetry_plan(bpy,pairing,feasibility,runtime=True,order=order);groups.append(ordinary)
        strip=build_regular_strip_witness(bpy,runtime=True);groups.append(strip)
        membership=build_strip_components_grouped(bpy);groups.append(membership)
        graph=build_strip_graph_witness(bpy);groups.append(graph)
        roots=build_strip_roots_grouped(bpy);groups.append(roots)
        solve=build_alternate_parity_witness(bpy);groups.append(solve)
        transfer=build_alt_transfer_witness(bpy,runtime=True);groups.append(transfer)
        cycles=build_general_cycle_witness(bpy,runtime=True);groups.append(cycles)
        convex=build_general_convex_witness(bpy);groups.append(convex)
        simple=build_general_simple_witness(bpy);groups.append(simple)
        common=build_ngon_common_feasibility(bpy,runtime=True);groups.append(common)
        native_ngons=build_ngon_native_witness(bpy,only_ngons=True,runtime=True);groups.append(native_ngons)
        clip_ngons=build_ngon_native_witness(bpy,ngon_method="CLIP",only_ngons=True,runtime=True);groups.append(clip_ngons)
        fan_pose=build_convex_pair_fan_pose(bpy);groups.append(fan_pose)
        fan_native=build_ngon_native_witness(bpy,ngon_method="CLIP",only_ngons=True,runtime=True,fan_pose=fan_pose);groups.append(fan_native)
        ngons=build_ngon_topology(bpy,cycles,convex,simple,common,native_ngons,alternate_native=clip_ngons,fan_native=fan_native);groups.append(ngons)
        topology=build_symmetric_topology(bpy,ordinary,strip,membership,graph,roots,solve,transfer,tri,ngons=ngons);groups.append(topology)
        triangulate=build_final_topology(bpy,reflection,topology,external_sections=True);groups.append(triangulate)
        triangulated=root.call("Triangulate",triangulate,mesh=candidate["mesh"],map=zone["mapped_out"],guide=after["bent"],
                              valid=checks["bend"],a=ax,b=bx,section_table=zone["table"],sections_valid=zone["valid"],angle=values["angle"],
                              depth=values["curve_depth"],enabled=values["triangulate"],method=values["tri_method"])
        finish=build_finish(bpy);groups.append(finish)
        # Optional Planar supports and triangulation may fail independently
        # of a valid bend. Keep the last complete valid stage with a warning.
        # If no complete bend is available, the PUBLIC output returns the
        # unchanged incoming geometry (not a partially generated mesh).
        if OPT21_LAZY_ROOT:
            selected_ok=root.switch("Only selected faces need deformation validity","BOOLEAN",split["has_faces"],False,checks["bend"])
        else:
            selected_ok=and_all(root,"Valid bent selected branch only",split["has_faces"],checks["bend"])
        finished=root.call("D12 Restore selected and preserve bypass",finish,
            geo=empty_when(root,"Invalid selected geometry is empty",selected_ok,triangulated["result"]),bypass=split["bypass"],
            has_faces=selected_ok,axis=values["axis"],invert=values["invert"])
        if OPT21_LAZY_ROOT:
            result_valid=root.switch("All-False needs no cut or deformation","BOOLEAN",split["has_faces"],True,checks["bend"])
        else:
            result_valid=root.boolean("Exact all-False or valid bent candidate","OR",
                root.boolean("No selected faces","NOT",split["has_faces"]),checks["bend"])
        # R02 / author correction after TEST20: Final Position belongs to
        # the selected branch. Use the existing D12 restored selected output
        # (not its joined result) and preserve the bypass verbatim.
        anchor=build_origin_anchor(bpy);groups.append(anchor)
        anchor_args=dict(table=zone["table"],guide=unified_out["bent"],mode=values["origin_anchor"],before=lengths[0],
                         axis=values["axis"],invert=values["invert"],offset=values["anchor_offset"])
        placed_selected=root.call("Final position",anchor,geo=finished["selected"],active=selected_ok,**anchor_args)["result"]
        joined=root.join("Join positioned selection and untouched bypass",placed_selected,split["bypass"])
        positioned_result=root.switch("Exact all-False final bypass","GEOMETRY",selected_ok,split["bypass"],joined)
        # Only Selective changes the output route, not processing or selection.
        positioned_result=root.switch("Only selective Result","GEOMETRY",values["only_selective"],positioned_result,placed_selected)
        bounds=build_bounds_preview(bpy);groups.append(bounds)
        bound_preview=root.call("D13 Bounds setup on incoming source",bounds,geo=root.outs(i,"geo"),
            min=prepared["design_min"],max=prepared["design_max"],
            defined=root.boolean("Custom or actual selected bounds","OR",use_custom,split["has_faces"]),
            axis=values["axis"],mx=values["mirror_x"],my=values["mirror_y"],mz=values["mirror_z"])
        preview=build_preview_candidate(bpy);groups.append(preview)
        guide_pos=root.output(root.node("Preview path position","GeometryNodeInputPosition"),"Position")
        preview_guide=root.set_position("Resized bent guide",after["bent"],scaled_path_point(root,"Preview metric",zone["table"],
            read_point(root,"Preview station",MAP_S,"FLOAT"),guide_pos))
        if OPT21_ISOLATED_PREVIEW:
            # One independently demanded geometry route per preview. The
            # dynamic group accepting all six stage inputs was observed to
            # evaluate the complete bend while displaying Prepared Mesh.
            # Fixed-mode copies share the same D13 node tree; no duplication
            # of its implementation or change of coordinate/validity rules.
            preview_inputs=(
                ("bent",preview_guide,after["valid"]),
                ("flat",candidate["flat"],candidate["preview_flat_valid"] if OPT21_DIRECT_PREVIEW_CHECKS else checks["flat"]),
                ("prepared",prepared["geo_out"],split["has_faces"]),
                ("sliced",candidate["sliced"],candidate["preview_slicing_valid"] if OPT21_DIRECT_PREVIEW_CHECKS else checks["slicing"]),
                ("cutters",root.join("Prepared mesh and actual slicing cutters",prepared["geo_out"],candidate["cutters"]),
                 root.boolean("Prepared mesh and complete cutters valid","AND",split["has_faces"],candidate["preview_slicing_valid"] if OPT21_DIRECT_PREVIEW_CHECKS else checks["slicing"])),
            )
            chosen_geo=None
            chosen_valid=False
            for mode,(key,mesh,valid) in enumerate(preview_inputs,1):
                branch=root.call("D13 isolated "+key,preview,mode=mode,
                    axis=values["axis"],invert=values["invert"],radius=values["point_size"],
                    **{key:mesh,key+"_valid":valid})
                use=root.compare("Request only "+key,"EQUAL",values["preview"],mode,"INT")
                chosen_geo=root.switch("Dispatch "+key,"GEOMETRY",use,chosen_geo,branch["preview"])
                chosen_valid=root.switch("Validity of requested "+key,"BOOLEAN",use,chosen_valid,branch["valid"])
            preview_out={"preview":chosen_geo,"valid":chosen_valid}
        else:
            preview_out=root.call("D13 Requested preview",preview,mode=values["preview"],
                axis=values["axis"],invert=values["invert"],radius=values["point_size"],
                result=positioned_result,result_valid=result_valid,
                bent=preview_guide,bent_valid=after["valid"],flat=candidate["flat"],flat_valid=checks["flat"],
                prepared=prepared["geo_out"],prepared_valid=split["has_faces"],
                sliced=candidate["sliced"],sliced_valid=checks["slicing"],
                cutters=root.join("Prepared mesh and actual slicing cutters",prepared["geo_out"],candidate["cutters"]),
                cutters_valid=root.boolean("Prepared mesh and complete cutters valid","AND",split["has_faces"],checks["slicing"]))
        # Normal Advanced preview behavior is unchanged. Show Bounds is a
        # separate viewport-only setup override, so no cut/deform is needed
        # to see the raw mesh and its design bounds.
        is_result=root.compare("Public Result selected","EQUAL",values["preview"],0,"INT")
        output_valid=root.switch("Requested public output valid","BOOLEAN",is_result,preview_out["valid"],result_valid)
        bent_preview=root.compare("Bent preview","EQUAL",values["preview"],1,"INT")
        bent_position=root.call("Bent Guide final position",anchor,geo=preview_out["preview"],active=True,**anchor_args)["result"]
        preview_position=root.switch("Position only Bent Guide preview","GEOMETRY",bent_preview,preview_out["preview"],bent_position)
        # Join after restoring coordinates, cleaning preview attributes and
        # positioning Bent Guide. The bypass is never transformed or welded.
        preview_joined=root.join("Join preview and untouched bypass",preview_position,split["bypass"])
        preview_display=root.switch("Only selective preview","GEOMETRY",values["only_selective"],preview_joined,preview_position)
        normal_output=root.switch("Positioned Result or preview with bypass","GEOMETRY",is_result,preview_display,positioned_result)
        normal_output=root.switch("Invalid stage shows exact incoming geometry","GEOMETRY",output_valid,root.outs(i,"geo"),normal_output)
        viewport=root.output(root.node("Is viewport setup","GeometryNodeIsViewport"),"Is Viewport")
        setup_active=and_all(root,"Show Bounds in viewport only",values["show_bounds"],viewport)
        display=build_public_output(bpy);groups.append(display)
        status=root.call("Bounds setup or normal output",display,normal=normal_output,setup=bound_preview["setup"],
            setup_active=setup_active,is_result=is_result,selected=split["has_faces"],angle=values["angle"],
            guide=unified_out["valid"],margins=after["valid"],map=mapping,
            checks=candidate["checks"],
            tri_enabled=values["triangulate"],tri_valid=triangulated["complete"],preview=preview_out["valid"],bounds=bound_preview["valid"])
        conflict=root.switch("Only diagnose failed mapping","BOOLEAN",status["failed"],False,
            and_all(root,"Invalid manual mapping",root.boolean("Outside bounds setup","NOT",setup_active),
                after["valid"],solution["conflict"]))
        status["reason"]=root.switch("Explain manual constraint","STRING",conflict,status["reason"],
            "Manual Mapping cannot fit the bend between the protected edges at this placement. Reduce Bend Width, Allocation Bias or Freeze. Showing the original mesh.")
        modifier_messages(root,status)
        zone_preview=root.boolean("Result or affected cut previews","OR",is_result,root.boolean("Flat or sliced or cutters","OR",
            root.compare("Flat preview affected","EQUAL",values["preview"],2,"INT"),root.compare("Slice or cutter preview affected","GREATER_EQUAL",values["preview"],4,"INT")))
        zone_requested=and_all(root,"Thickness diagnostics requested",zone_preview,root.boolean("Not bounds setup","NOT",setup_active))
        zone_upstream=and_all(root,"Valid selected output for thickness diagnostics",split["has_faces"],after["valid"],
            root.unpack("Original mapping validity for warnings",MAP_ITEMS,mapping)["valid"])
        zone_display=root.switch("Only requested previews need thickness upstream validity","BOOLEAN",zone_requested,False,zone_upstream)
        for key,message in (("limited","Transit scale or angle limited to keep cuts inside a free arm and prevent crossings."),
                            ("zero","Thickness Compensation: coincident cuts disable that transition. Main used on that side."),
                            ("rejected","Thickness Compensation: requested zones cannot be represented safely. Showing the complete Main compensation.")):
            warning=root.node("Thickness "+key+" warning","GeometryNodeWarning",warning_type="WARNING")
            root.wire(warning,Show=root.switch("Only displayed thickness "+key,"BOOLEAN",zone_display,False,zone[key]),Message=message)
        missed=root.node("No snap pair","GeometryNodeWarning",warning_type="WARNING")
        root.wire(missed,Show=root.switch("Show missing snap on valid output","BOOLEAN",zone_display,False,solution["miss"]),
            Message="No compatible guide points for Snap Freeze at this placement. Using the unsnapped Freeze distances.")
        length_warning=root.node("Custom length warning","GeometryNodeWarning",warning_type="WARNING")
        root.wire(length_warning,Show=root.boolean("Invalid selected length","AND",split["has_faces"],resize_data["invalid"]),
                  Message="Final Length leaves no free span outside Freeze. Keeping the planned guide length.")
        output=status["result"]
        root.put(root.ins(o,"result"),output)
        missing=[p.key for p in PARAMS if not raw[p.key].links]
        if missing:raise BuildError(f"Unconnected public controls: {missing}")
        links=root.ins(o,"result").links
        if len(links)!=1 or links[0].from_socket!=output:raise BuildError("Public output is not the requested Result/Preview")
        for g in groups:report["stages"].append(g.finish())
        report["build_graph"]="ASSEMBLED_UNVERIFIED"
        ids=finalize_public_interface(root)
        root.tree["Z_Bend_public_socket_ids"]=json.dumps(ids,sort_keys=True)
        # The modifier gets its runtime RNA properties from the FINISHED tree.
        root.tree.show_modifier_manage_panel=False
        mod.node_group=root.tree
        mod.show_manage_panel=False
        mod.open_warnings_panel=True
        report["modifier_inputs"]=initialize_modifier_inputs(mod,ids)
        report["modifier_inputs_verified"]=len(report["modifier_inputs"])
        obj.update_tag()
        mod.name=f"Z-Bend [{VERSION}]"
        mod.show_render=True;mod.show_viewport=True
        report["status"]="ASSEMBLED_UNVERIFIED";report["ready_for_manual_test"]=True
    except Exception as exc:
        report["status"]="BUILD_ERROR";report["ready_for_manual_test"]=False
        report["errors"].append(f"{type(exc).__name__}: {exc}")
        report["traceback"]=traceback.format_exc()
        if mod is not None:
            mod.show_viewport=False;mod.show_render=False;mod.name=f"Z-Bend [{VERSION} - BUILD ERROR]"
            if root is not None and mod.node_group is None:
                try:
                    mod.node_group=root.tree
                except Exception as attach_error:
                    report["errors"].append(f"Partial graph attachment: {attach_error}")
    report["elapsed_seconds"]=time.monotonic()-t
    if root is not None:root.tree["Z_Bend_BuildReport"]=json.dumps(report,ensure_ascii=False,allow_nan=False)
    print("ZB_BUILD_REPORT "+json.dumps(report,ensure_ascii=False,allow_nan=False),flush=True)
    if report["ready_for_manual_test"]:
        print(f"Z-Bend {VERSION} assembled. Experimental build. Assembly only. Preview replaces Render/Apply output.",flush=True)
    else:
        print(report.get("traceback","Z-Bend build failed"),flush=True)
    return mod,report


if __name__=="__main__":
    _,build_report=generate()
    if not build_report["ready_for_manual_test"]:
        raise BuildError("; ".join(build_report["errors"]))

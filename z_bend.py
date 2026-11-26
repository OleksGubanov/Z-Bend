"""Z-Bend — internal generator checkpoint 02, Blender 5.3.x ONLY.

Creates a new, disabled, visibly incomplete modifier and real GN stage groups.
D01-D05 are scoped implementation candidates. D08's reusable
single-island axis cut is isolated; no incomplete stage is called a Result.
Python constructs nodes; all geometry computation is in Geometry Nodes.
Not a user test build. No external packages, no legacy generator code.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import pi
import json
import time

CHECKPOINT = "G3-02"
EPS_MERGE = 1e-6
EPS_GUIDE = 1e-5
MIN_ZERO_SPAN = 1e-4
RESERVE = .02
INCOMPLETE = ( "D04 full profile/asymmetric/equal-chord, D05 full dedup/roles, "
              "D06 joint mapping, D07 cut plan, D08 island/plane Repeat, "
              "D09 deformation, D10 supports, D11 symmetry, D12 cleanup, "
              "D13 actual previews, M10/M11 and V01-V16 acceptance")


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
    ("Orientation",False), ("Shape",False), ("Bounds",False),
    ("Mapping",False), ("Freeze",True), ("Straight Margins",True),
    ("Supports",True), ("Topology",False), ("Advanced",True),
)
# Stable IDs, not labels (the two Distance sockets deliberately share a label).
PARAMS = (
    P("selective","","Selective","BOOL",True,description="FACE field: only selected faces are processed."),
    P("axis","Orientation","Bend Axis","MENU","X",entries=("X","Y","Z")),
    P("invert","Orientation","Invert Bend","BOOL",False,description="Independent reflection along incoming working Length."),
    P("mirror_x","Orientation","Mirror X","BOOL",False),
    P("mirror_y","Orientation","Mirror Y","BOOL",False),
    P("mirror_z","Orientation","Mirror Z","BOOL",False),
    P("bend_mode","Shape","Bend Mode","MENU","Offset Bend",entries=("Offset Bend","Uniform Fillet")),
    P("angle","Shape","Angle","ANGLE",pi/2,(-pi,pi),description="Signed angle, ±180° inclusive; |Angle| > 120° not recommended."),
    P("length","Shape","Length Before/After","PAIR",(1.5,0.),(0.,None),description="Second value 0 inherits first; measured from virtual Corner."),
    P("size_mode","Shape","Size Mode","MENU","Setback",entries=("Setback","Radius","Straight Length")),
    P("setback","Shape","Setback","PAIR",(.5,0.),(0.,None)),
    P("radius","Shape","Radius","PAIR",(.5,0.),(0.,None)),
    P("straight_length","Shape","Straight Length","PAIR",(1.,0.),(0.,None)),
    P("profile","Shape","Profile","FLOAT",.5,(-1.,1.)),
    P("segments","Shape","Segments","INT",8,(1,None)),
    P("optimize","Shape","Optimize Cuts","BOOL",True),
    P("curve_depth","Shape","Curve Depth","DIST",0.),
    P("bounds_mode","Bounds","Bounds Mode","MENU","Auto",entries=("Auto","Custom")),
    P("bounds_min","Bounds","Min","VECTOR",(0.,-.5,0.)),
    P("bounds_max","Bounds","Max","VECTOR",(4.,.5,1.)),
    P("length_mode","Mapping","Length Mode","MENU","Fit Guide",entries=("Fit Guide","Original Length","Custom Length")),
    P("custom_length","Mapping","Custom Mesh Length","DIST",4.,(0.,None)),
    P("alignment","Mapping","Guide Alignment","MENU","Guide Start",entries=("Guide Start","Bend Start","Bend Middle","Bend End","Guide End")),
    P("placement","Mapping","Placement Offset","DIST",0.),
    P("manual","Mapping","Manual Mapping","BOOL",False),
    P("width","Mapping","Bend Width","PERCENT",0.,(-100.,None)),
    P("bias","Mapping","Allocation Bias","FLOAT",0.,(-1.,1.)),
    P("freeze","Freeze","Distance","PAIR",(0.,0.),(0.,None),description="Independent sides; second 0 is inactive."),
    P("snap_freeze","Freeze","Snap Freeze","BOOL",False),
    P("margins","Straight Margins","Distance","PAIR",(0.,0.),(0.,None),description="Independent sides; second 0 is inactive."),
    P("snap_margins","Straight Margins","Snap Straights","BOOL",False),
    P("support_start","Supports","Start","BOOL",False),
    P("support_end","Supports","End","BOOL",False),
    P("support_gap","Supports","Gap","PAIR",(.02,0.),(0.,None),description="Second value 0 inherits first; toggles independent."),
    P("support_placement","Supports","Placement","MENU","Planar",entries=("Planar","Follow Profile")),
    P("triangulate","Topology","Triangulate","BOOL",False),
    P("tri_method","Topology","Method","MENU","Symmetric",entries=("Beauty","Symmetric","Symmetric Alternate")),
    P("snap_rule","Advanced","Snap Rule","MENU","Nearest",entries=("Previous","Nearest","Next")),
    P("preview","Advanced","Preview","MENU","Result",entries=("Result","Bounds","Bent Guide","Flat Guide","Prepared Mesh","Sliced Mesh"),description="Preview replaces Result, including Render/Apply."),
    P("point_size","Advanced","Point Size","DIST",.025,(0.,None)),
    P("realize","Advanced","Realize Instances","BOOL",False),
)
INHERITED = frozenset(("length","setback","radius","straight_length","support_gap"))
INDEPENDENT = frozenset(("freeze","margins"))
TYPES = dict(BOOL="NodeSocketBool", MENU="NodeSocketMenu", ANGLE="NodeSocketFloatAngle",
             PAIR="NodeSocketVectorTranslation2D", VECTOR="NodeSocketVectorTranslation",
             FLOAT="NodeSocketFloat", INT="NodeSocketInt", DIST="NodeSocketFloatDistance",
             PERCENT="NodeSocketFloatPercentage", GEO="NodeSocketGeometry")
# Blender 5.3 interface.new_socket accepts only base socket types. The
# effective subtype/dimensions must be set on the new interface item.
BASE_TYPES = {**TYPES, "ANGLE":"NodeSocketFloat","DIST":"NodeSocketFloat",
              "PERCENT":"NodeSocketFloat","PAIR":"NodeSocketVector","VECTOR":"NodeSocketVector"}
SUBTYPES = {"ANGLE":"ANGLE","DIST":"DISTANCE","PERCENT":"PERCENTAGE","PAIR":"TRANSLATION","VECTOR":"TRANSLATION"}
BY_KEY = {p.key:p for p in PARAMS}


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


class Graph:
    """Strict node builder, stable IDs and logical routes; estimated initial layout only."""
    def __init__(self, bpy, name, stage):
        self.bpy=bpy
        self.tree=bpy.data.node_groups.new(name,"GeometryNodeTree")
        self.tree["Z_Bend_stage"]=stage
        self.nodes={}
        self.routes=[]
        self.io={}
        self.io_kind={}
        self.depth={}
        self.counts={}

    def interface(self,key,label,kind,direction="INPUT",default=None,panel=None,limits=(None,None),description="",field=False):
        params=dict(name=label,in_out=direction,socket_type=BASE_TYPES[kind],description=description)
        if panel is not None:params["parent"]=panel
        s=self.tree.interface.new_socket(**params)
        uid=s.identifier
        def current():
            return next(item for item in self.tree.interface.items_tree
                        if item.item_type=="SOCKET" and item.identifier==uid)
        if kind=="PAIR":
            s.dimensions=2
            s=current()
            if s.dimensions!=2:raise BuildError("native 2D vector dimensions unavailable")
        if kind in SUBTYPES:
            s.subtype=SUBTYPES[kind]
            s=current()
            if s.subtype!=SUBTYPES[kind]:raise BuildError(f"{key}: incorrect socket subtype")
        if direction=="INPUT" and kind not in ("MENU","GEO"):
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
        n.name=key;n.label=key.replace("_"," ")
        for k,v in properties.items():
            setattr(n,k,v)
            if getattr(n,k)!=v:raise BuildError(f"{key}: {k} not set")
        self.nodes[key]=n;self.depth[key]=0
        return n

    def ins(self,n,key):return socket(n.inputs,self.io[key].identifier,True)
    def outs(self,n,key):return socket(n.outputs,self.io[key].identifier,True)

    def put(self,target,value):
        if isinstance(value,self.bpy.types.NodeSocket):
            if not value.is_output or target.is_output:raise BuildError("incorrect link directions")
            self.tree.links.new(value,target)
            self.routes.append((value.node.name,value.identifier,target.node.name,target.identifier))
            self.depth[target.node.name]=max(self.depth[target.node.name],self.depth[value.node.name]+1)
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
        self.wire(n,**{"Switch":condition,"False":no,"True":yes})
        return self.output(n,"Output")

    def select_menu(self,key,menu,param):
        n=self.node("Decode "+key,"GeometryNodeMenuSwitch",data_type="INT")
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

    def finish(self):
        # Topological columns; conservative initial spacing, not viewport-certified.
        for key,n in self.nodes.items():
            d=self.depth[key];r=self.counts.get(d,0);self.counts[d]=r+1
            n.location=(d*250,-r*460);n.width=200
            if n.bl_idname=="NodeGroupInput":n.hide=True
        invalid=[(l.from_node.name,l.to_node.name) for l in self.tree.links if not l.is_valid]
        if invalid:raise BuildError(f"{self.tree.name}: invalid logical links {invalid}")
        if len(self.routes)!=len(self.tree.links):raise BuildError(f"{self.tree.name}: logical/physical mismatch")
        return dict(stage=self.tree["Z_Bend_stage"],nodes=len(self.nodes),
                    links=len(self.routes),layout="initial estimate; not viewport verified")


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
    x,y,z=g.xyz("Read Position",p)
    nx=g.math("Negative X","MULTIPLY",x,-1.)
    ny=g.math("Negative Y","MULTIPLY",y,-1.)
    nz=g.math("Negative Z","MULTIPLY",z,-1.)
    v_y=g.combine("Y axis basis",ny if inverse else y,x if inverse else nx,z)
    v_z=g.combine("Z axis basis",nz if inverse else z,y,x if inverse else nx)
    is_y=g.compare("Axis Y","EQUAL",axis,1,"INT");is_z=g.compare("Axis Z","EQUAL",axis,2,"INT")
    return g.switch("Axis Z choice","VECTOR",is_z,g.switch("Axis Y choice","VECTOR",is_y,p,v_y),v_z)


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


def decode_pair(g,key,value,inherit):
    a,b,_=g.xyz("Read "+key,value)
    a=g.math(key+" nonnegative first","MAXIMUM",a,0.)
    b=g.math(key+" nonnegative second","MAXIMUM",b,0.)
    if inherit:b=g.switch(key+" second inherits","FLOAT",g.compare(key+" second zero","EQUAL",b,0.),b,a)
    return a,b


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



def store_face(g,key,geom,name,value):
    n=g.node(key,"GeometryNodeStoreNamedAttribute",data_type="INT",domain="FACE")
    return g.output(g.wire(n,Geometry=geom,Name=name,Value=value))


def build_axis_cut(bpy):
    """D08 primitive: ONE original island, ONE plane X=cut; not full Slicer.
    No rotation: coordinate permutation makes cutter X exactly equal to CutX.
    Caller must supply island isolation and a validated cut plan.
    """
    g,i,o=stage(bpy,"D08 Single Island X Cut",(("geo","Island","GEO"),("x","Cut X","DIST")),(("cut","Cut mesh","GEO"),))
    mark="Z_Bend_CutterOrigin"
    source=store_face(g,"Mark source faces",i["geo"],mark,1)
    b=g.node("Island bounds","GeometryNodeBoundBox");g.wire(b,Geometry=source)
    _,y0,z0=g.xyz("Lower bound",g.output(b,"Min"));_,y1,z1=g.xyz("Upper bound",g.output(b,"Max"))
    sy=g.math("Y span","SUBTRACT",y1,y0);sz=g.math("Z span","SUBTRACT",z1,z0)
    cy=g.math("Y center","ADD",y0,g.math("Y halfspan","MULTIPLY",sy,.5))
    cz=g.math("Z center","ADD",z0,g.math("Z halfspan","MULTIPLY",sz,.5))
    # Conservative enclosing triangle: inradius R/2. Half diagonal <= (sy+sz)/2.
    pad=g.math("Padding min 0.01","MAXIMUM",.01,g.math("Padding 2 percent","MULTIPLY",.02,g.math("Max span","MAXIMUM",sy,sz)))
    radius=g.math("Covering triangle radius","ADD",g.math("Span sum","ADD",sy,sz),g.math("Double padding","MULTIPLY",pad,2.))
    circ=g.node("Triangle from Mesh Circle","GeometryNodeMeshCircle",fill_type="NGON")
    g.wire(circ,Vertices=3,Radius=radius)
    p=g.output(g.node("Circle local position","GeometryNodeInputPosition"),"Position")
    u,v,_=g.xyz("Circle XY",p)
    xyz=g.combine("Exact X plane",i["x"],g.math("Center cutter Y","ADD",u,cy),g.math("Center cutter Z","ADD",v,cz))
    cutter=store_face(g,"Mark cutter faces",g.set_position("Place triangle",g.output(circ,"Mesh"),xyz),mark,2)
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
    pos=g.output(g.node("Cut mesh position","GeometryNodeInputPosition"),"Position")
    x,_,_=g.xyz("Cut mesh X",pos)
    dist=g.math("Distance to current plane","ABSOLUTE",g.math("X minus CutX","SUBTRACT",x,i["x"]))
    on=g.compare("Only current plane","LESS_EQUAL",dist,EPS_MERGE)
    merge=g.node("R26 Plane Local Merge","GeometryNodeMergeByDistance")
    # Verified via Blender 5.3.0 CI run 45887974728: Mode is a MENU INPUT.
    # Do not use node.mode and do not change the solver or EPS.
    g.wire(merge,Geometry=j,Selection=on,Distance=EPS_MERGE)
    set_menu(merge,"Mode","ALL","All")
    g.put(g.ins(o,"cut"),g.output(merge))
    return g


def generate(obj=None):
    """Build a NEW independent disabled modifier. Returns (modifier, report).
    No data mutation before target check. Preserves incomplete graphs for diagnosis.
    """
    import bpy
    require_target(bpy)
    if obj is None:obj=bpy.context.view_layer.objects.active
    if obj is None or obj.type!="MESH":raise BuildError("Active mesh object required")
    t=time.monotonic();groups=[];report={"checkpoint":CHECKPOINT,"version":list(bpy.app.version),
        "status":"INCOMPLETE","manual_qa_ready":False,"open":INCOMPLETE,"stages":[],"errors":[]}
    mod=obj.modifiers.new("Z-Bend [INTERNAL - INCOMPLETE]","NODES")
    mod.show_viewport=False;mod.show_render=False
    try:
        root=Graph(bpy,"Z-Bend | INTERNAL G3-02","ROOT")
        groups.append(root);mod.node_group=root.tree
        root.tree.description="INCOMPLETE; not for user testing. Reserved attributes Z_Bend_*. Preview replaces Result (Render/Apply)."
        root.interface("geo","Geometry","GEO")
        for p in PARAMS:
            # Create panels lazily so Geometry and Selective precede all panels.
            if p.panel and p.panel not in root.counts:
                panel=root.tree.interface.new_panel(name=p.panel,default_closed=dict(PANELS)[p.panel])
                root.counts[p.panel]=panel
            panel=root.counts.get(p.panel)
            root.interface(p.key,p.label,p.kind,default=p.default,panel=panel,limits=p.limits,description=p.description,field=p.key=="selective")
        root.counts.clear()
        root.interface("result","Geometry","GEO","OUTPUT")
        i=root.inputs();o=root.outputs()
        raw={p.key:root.outs(i,p.key) for p in PARAMS}
        values={k:(root.select_menu(k,v,BY_KEY[k]) if BY_KEY[k].kind=="MENU" else v) for k,v in raw.items()}
        pairs={k:decode_pair(root,k,values[k],k in INHERITED) for k in sorted(INHERITED|INDEPENDENT)}
        sel=build_selective(bpy);groups.append(sel)
        split=root.call("D02 Selective",sel,geo=root.outs(i,"geo"),mask=values["selective"],realize=values["realize"])
        prep=build_prepare(bpy);groups.append(prep)
        prepared=root.call("D03 Prepare",prep,geo=split["selected"],axis=values["axis"],mx=values["mirror_x"],my=values["mirror_y"],mz=values["mirror_z"],
                           custom=root.compare("Use Custom Bounds","EQUAL",values["bounds_mode"],1,"INT"),min=values["bounds_min"],max=values["bounds_max"])
        lengths=pairs["length"]
        size=build_size(bpy);groups.append(size)
        decoded=root.call("D01 Effective Setbacks",size,l0=lengths[0],l1=lengths[1],
                          a0=pairs["setback"][0],a1=pairs["setback"][1],r0=pairs["radius"][0],r1=pairs["radius"][1],
                          h0=pairs["straight_length"][0],h1=pairs["straight_length"][1],mode=values["size_mode"],angle=values["angle"])
        seed=build_seed(bpy);groups.append(seed)
        seed_out=root.call("D04 Seed",seed,l0=lengths[0],l1=lengths[1],s0=decoded["s0"],s1=decoded["s1"],angle=values["angle"])
        bent=build_bent_guide(bpy);groups.append(bent)
        bent_out=root.call("D04 Native Bent Guide candidate",bent,seed=seed_out["seed"],l0=lengths[0],l1=lengths[1],
                           s0=decoded["s0"],s1=decoded["s1"],angle=values["angle"],profile=values["profile"],segments=values["segments"])
        flat=build_flat_guide(bpy);groups.append(flat)
        root.call("D05 Matching Flat Guide candidate",flat,curve=bent_out["curve"],segments=values["segments"])
        cut=build_axis_cut(bpy);groups.append(cut)
        # D08 is not routed until D06/D07/island isolation exist.
        holder=root.node("D08 isolated primitive - NOT ROUTED","GeometryNodeGroup");holder.node_tree=cut.tree
        warning=root.node("INCOMPLETE - selected branch unavailable","GeometryNodeWarning")
        root.wire(warning,Show=True,Message="Z-Bend internal checkpoint: deformation not implemented. Result contains bypass only; do not enable on production geometry.")
        # No silent raw mesh fallback. Genuine all-False/bypass only (R02/R17).
        root.put(root.ins(o,"result"),split["bypass"])
        root.tree["Z_Bend_public_socket_ids"]=json.dumps({p.key:root.io[p.key].identifier for p in PARAMS},sort_keys=True)
        for g in groups:report["stages"].append(g.finish())
        report["build_graph"]="ASSEMBLED_UNVERIFIED"
    except Exception as exc:
        report["status"]="BUILD_ERROR";report["errors"].append(f"{type(exc).__name__}: {exc}")
    report["elapsed_seconds"]=time.monotonic()-t
    if mod.node_group is not None:mod.node_group["Z_Bend_BuildReport"]=json.dumps(report,ensure_ascii=False,allow_nan=False)
    print("ZB_BUILD_REPORT "+json.dumps(report,ensure_ascii=False,allow_nan=False),flush=True)
    return mod,report


if __name__=="__main__":
    generate()

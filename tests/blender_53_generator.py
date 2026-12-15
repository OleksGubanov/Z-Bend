"""Actual Blender 5.3-only tests of assembled initial stage groups.
Run through tools/run_generator_checks.py. Not complete V01–V16."""
import bpy
import json
import math
import sys
import traceback
from collections import Counter
import random
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z
z.require_target(bpy)

CASES=[]
def run(case,fn):
    try:
        result=fn()
        CASES.append(dict(case=case,status="PASS",details=result))
    except Exception as exc:
        CASES.append(dict(case=case,status="FAIL",reason=str(exc),trace=traceback.format_exc(limit=8)))
    print("ZB_GENERATOR_CASE "+json.dumps(CASES[-1],allow_nan=False),flush=True)

def mesh(name,verts,faces=(),edges=()):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,edges,faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    return o

def evaluate(obj,child,output,**values):
    h,inputs,o=z.stage(bpy,"Test "+child.tree["Z_Bend_stage"],(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
    if "geo" in child.io:values["geo"]=inputs["geo"]
    # A callable value builds a real field in the wrapper, not a Python mesh edit.
    for key,v in list(values.items()):
        if callable(v):values[key]=v(h)
    x=h.call("Stage under test",child,**values)[output]
    h.put(h.ins(o,"out"),x);child.finish();h.finish()
    mod=obj.modifiers.new("Stage under test","NODES");mod.node_group=h.tree
    try:
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
        out=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        if out is None:raise AssertionError("no evaluated mesh")
        try:
            return dict(verts=[tuple(v.co) for v in out.vertices],
                        faces=[tuple(f.vertices) for f in out.polygons],
                        edges=[tuple(e.vertices) for e in out.edges],
                        area=sum(f.area for f in out.polygons),
                        attrs={name:[tuple(a.vector) if out.attributes[name].data_type=="FLOAT_VECTOR" else a.value for a in out.attributes[name].data]
                               for name in ("Z_Bend_Station","Z_Bend_Role","Z_Bend_S","Z_Bend_Tags","Z_Bend_X","Z_Bend_MapRole","Z_Bend_SupportRole","Z_Bend_SupportP","Z_Bend_SupportN",z.TRI_MATCH_COUNT,z.TRI_MATCH_FACE,z.TRI_MATCH_SHIFT,z.TRI_MATCH_RECIPROCAL,z.TRI_DIAG_SCOPE,z.TRI_DIAG_MASK,z.TRI_COMMON_MASK,z.TRI_SELF_MASK,z.TRI_BEAUTY_PARENT,z.TRI_BEAUTY_CORNER,z.TRI_BEAUTY_CODE,z.TRI_REFLECTION_ERROR,z.TRI_REFLECTION_ORIGIN,z.TRI_REFLECTION_NORMAL,z.TRI_PLAN,z.TRI_CHOICE_STATUS,z.ALT_PHASE,z.ALT_CONFLICT,z.ALT_ELIGIBLE,z.ALT_LO,z.ALT_HI,z.ALT_CODE0,z.ALT_ADJ_TYPE,z.ALT_ADJ_A,z.ALT_ADJ_B,z.ALT_ADJ_COUNT,z.ALT_STRIP_ID,z.ALT_GRAPH_LABEL,z.ALT_GRAPH_LO,z.ALT_GRAPH_HI,z.ALT_ALLOWED,z.ALT_ROOT,z.ALT_TRANSFER_STATUS,z.TRI_GENERAL_SCOPE,z.TRI_CONVEX_SCOPE,z.TRI_NGON_NATIVE_OK,z.TRI_NGON_CHILD_HITS,z.TRI_NGON_CHILD_SCOPE,z.TRI_SIMPLE_SCOPE,z.TRI_NGON_COMMON_FEASIBLE)
                               if name in out.attributes})
        finally:ev.to_mesh_clear()
    finally:obj.modifiers.remove(mod)

def key(v):return tuple(round(x,5) for x in v)

def public_build():
    o=mesh("Interface fixture",[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)])
    mod,report=z.generate(o)
    assert report["status"]=="ASSEMBLED_UNVERIFIED",report
    assert report["build_graph"]=="ASSEMBLED_UNVERIFIED",report
    assert report["ready_for_manual_test"] and not report["manual_qa_ready"] and mod.show_viewport and mod.show_render
    assert report["modifier_inputs_verified"]==len(z.PARAMS)==51,report
    tree=mod.node_group
    assert z.VERSION=="0.1.1-dev.4" and report["release_version"]==z.VERSION
    assert mod.name==f"Z-Bend [{z.VERSION}]" and tree.name==f"Z-Bend | {z.VERSION}",(mod.name,tree.name)
    assert tree.description.startswith(f"Z-Bend {z.VERSION}.")
    ids=json.loads(tree["Z_Bend_public_socket_ids"])
    sockets=[s for s in tree.interface.items_tree if s.item_type=="SOCKET" and s.in_out=="INPUT"]
    assert len(sockets)==52,[(s.name,s.identifier) for s in sockets]
    assert ids["thickness_compensation"]=="Socket_9" and [ids[k] for k in z.THICKNESS_ZONE_KEYS]==[f"Socket_{n}" for n in range(59,64)]
    assert ids["origin_anchor"]=="Socket_53" and ids["placement"]=="Socket_29",ids
    panel_order=[s.name for s in tree.interface.items_tree if s.item_type=="PANEL"]
    assert panel_order[:2]==["Final Position","Orientation"],panel_order
    position_panel=[s for s in sockets if s.parent and s.parent.name=="Final Position"]
    assert [s.name for s in position_panel]==["Origin Anchor","Anchor Offset"]
    panels=['']+[name for name,_ in z.PANELS]
    assert [s.identifier for s in sockets[1:]]==[ids[p.key] for panel in panels for p in z.PARAMS if p.panel==panel]
    for p in z.PARAMS:
        s=next(s for s in sockets if s.identifier==ids[p.key])
        assert s.name==p.label
        if p.kind in z.SUBTYPES:
            assert s.subtype==z.SUBTYPES[p.kind],(p.key,s.subtype)
        else:assert s.bl_socket_idname==z.TYPES[p.kind],(p.key,s.bl_socket_idname)
        if p.kind=="MENU":assert s.default_value==p.default,(p.key,s.default_value)
        elif p.kind=="PAIR":assert s.dimensions==2 and len(s.default_value)==2,(p.key,s.default_value)
        # Actual per-modifier RNA values, not just group interface metadata.
        prop=getattr(mod.properties.inputs,ids[p.key])
        assert z.public_value_matches(p,prop.value),(p.key,prop.value,p.default)
        if p.key=="selective":assert prop.type=="VALUE"
    assert o.modifiers[-1].show_viewport
    output=next(n for n in tree.nodes if n.bl_idname=="NodeGroupOutput")
    assert z.socket(output.inputs,"Geometry").links[0].from_node.name=="Bounds setup or normal output"
    return {"inputs":len(sockets)-1,"groups":report["stages"],"manual_qa_ready":False,
            "build_seconds":report["elapsed_seconds"],
            "total_nodes":sum(stage["nodes"] for stage in report["stages"]),
            "total_links":sum(stage["links"] for stage in report["stages"])}

def selective():
    # Wall panel with separated face, an attached loose edge, isolated edge and vertex.
    V=[(0,0,0),(1,0,0),(1,1,0),(0,1,0),(3,0,0),(4,0,0),(4,1,0),(3,1,0),
       (0,-1,0),(6,0,0),(7,0,0),(8,0,0),(3,-1,0)]
    F=[(0,1,2,3),(4,5,6,7)];E=[(0,8),(9,10),(4,12)]
    o=mesh("Selective modular panel",V,F,E)
    attr=o.data.attributes.new("ZB_Test_Selection","BOOLEAN","FACE")
    attr.data[0].value=True;attr.data[1].value=False
    def mask(h):
        n=h.node("Fixture FACE mask","GeometryNodeInputNamedAttribute",data_type="BOOLEAN")
        h.wire(n,Name=attr.name);return h.output(n,"Attribute")
    g=z.build_selective(bpy)
    a=evaluate(o,g,"selected",mask=mask,realize=False);b=evaluate(o,g,"bypass",mask=mask,realize=False)
    assert len(a["faces"])==1 and {key(v) for v in a["verts"]}=={key(v) for v in V[:4]},a
    assert len(b["faces"])==1 and {key(v) for v in b["verts"]}=={key(V[j]) for j in (0,4,5,6,7,8,9,10,11,12)},b
    assert len(b["edges"])==7 and len(b["verts"])==10,b
    bedges={frozenset((key(b["verts"][u]),key(b["verts"][v]))) for u,v in b["edges"]}
    assert bedges=={frozenset((key(V[u]),key(V[v]))) for u,v in ((4,5),(5,6),(6,7),(7,4),(0,8),(9,10),(4,12))},b
    all_selected=evaluate(o,g,"bypass",mask=True,realize=False)
    assert not all_selected["faces"] and len(all_selected["edges"])==3 and len(all_selected["verts"])==7,all_selected
    off=evaluate(o,g,"bypass",mask=False,realize=False)
    assert off["verts"]==[tuple(v.co) for v in o.data.vertices],off
    assert off["faces"]==[tuple(p.vertices) for p in o.data.polygons],off
    return {"selected_faces":len(a["faces"]),"bypass_faces":len(b["faces"]),"bypass_edges":len(b["edges"])}

def prepare():
    V=[(.2,-.5,.7),(3.,-.4,.7),(3.,.8,.7),(.2,.8,.7)]
    o=mesh("Asymmetric trim",V,[(0,1,2,3)])
    g=z.build_prepare(bpy);cases=0
    for axis in range(3):
        for bits in range(8):
            m=tuple(-1 if bits>>k&1 else 1 for k in range(3))
            def expected(v):
                x,y,zz=(a*b for a,b in zip(v,m))
                return ((zz,y,-x),(x,zz,-y),(x,y,zz))[axis]
            out=evaluate(o,g,"geo_out",axis=axis,mx=m[0]<0,my=m[1]<0,mz=m[2]<0,custom=False,min=(0.,0.,0.),max=(0.,0.,0.))
            assert sorted(map(key,out["verts"]))==sorted(key(expected(v)) for v in V),(axis,bits,out)
            actual=[key(out["verts"][j]) for j in out["faces"][0]]
            want=[key(expected(v)) for v in V]
            if bits.bit_count()%2:want.reverse()
            assert any(actual==want[j:]+want[:j] for j in range(4)),(axis,bits,actual,want)
            cases+=1
    return {"axis_mirror_cases":cases}

def five_point_seed():
    o=mesh("Guide fixture",[(0,0,0)])
    g=z.build_seed(bpy)
    for a in (math.pi/2,-math.pi/2,math.pi,-math.pi):
        out=evaluate(o,g,"seed",l0=1.5,l1=2.,s0=.5,s1=.7,angle=a)
        expected=[(0,0,0),(1,0,0),(1.5,0,0),(1.5+.7*math.cos(a),.7*math.sin(a),0),(1.5+2*math.cos(a),2*math.sin(a),0)]
        assert len(out["verts"])==5 and len(out["edges"])==4,out
        assert list(map(key,out["verts"]))==list(map(key,expected)),out
    return {"angles_degrees":[90,-90,180,-180],"not_beveled":True}

def single_plane_cut():
    g=z.build_axis_cut(bpy)
    for scale in (.001,1.,100.):
        V=[(-scale,-scale,0),(scale,-scale,0),(scale,scale,0),(-scale,scale,0)]
        o=mesh("Open facade "+str(scale),V,[(0,1,2,3)])
        out=evaluate(o,g,"cut",x=0.)
        assert len(out["faces"])==2,out
        assert len(out["verts"])==6,out
        assert math.isclose(out["area"],4*scale*scale,rel_tol=1e-4,abs_tol=1e-12),out
        seam=[v for v in out["verts"] if abs(v[0])<=1e-6]
        assert len(seam)==2,out
        for f in out["faces"]:
            xs=[out["verts"][j][0] for j in f]
            assert not(min(xs)<-1e-6 and max(xs)>1e-6),out
    return {"scale_cases":3,"scope":"one island, X plane, open quad"}

def check_oblique_cut_vertices(cut):
    """Check new X exactly and preserve every authored point on sloped faces."""
    cases=[]
    ring=[(2*math.cos(.13+j*2*math.pi/17),2*math.sin(.13+j*2*math.pi/17)) for j in range(17)]
    for name,xy,faces,plane in (
        ("sloped_quad",[(-100,-4),(100,-3),(100,6),(-100,5)],[(0,1,2,3)],50.),
        ("fan_near_plane",[(.000123,0.)]+ring,[(0,j+1,(j+1)%17+1) for j in range(17)],0.),
        ("authored_vertex_on_plane",[(0,-1),(2,0),(0,1),(-2,0)],[(0,1,2,3)],0.)):
        obj=mesh(name,[(x,y,.25*x+.125*y) for x,y in xy],faces)
        original=[tuple(v.co) for v in obj.data.vertices]
        expected=[]
        for edge in obj.data.edges:
            a,b=(original[i] for i in edge.vertices)
            if (a[0]-plane)*(b[0]-plane)<0:
                t=(plane-a[0])/(b[0]-a[0])
                expected.append((plane,a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2])))
        out=evaluate(obj,cut,"cut",x=plane)
        assert all(out["verts"].count(p)==1 for p in original), (name,"authored points changed")
        new=[p for p in out["verts"] if p not in original]
        assert len(new)==len(expected), (name,"unexpected new vertices",len(new),len(expected))
        assert all(p[0]==plane for p in new), (name,"new vertex off the cut plane",new)
        # The approved absolute plane and weld tolerance applies to X. Y/Z
        # still come directly from FLOAT's original edge interpolation.
        magnitude=max(abs(c) for p in original for c in p[1:])
        transverse_ulp=2.**(math.frexp(magnitude)[1]-24)
        worst=max((min(math.dist(p,q) for q in new) for p in expected),default=0.)
        for p in expected:
            assert sum(math.dist(p,q)<=4*transverse_ulp for q in new)==1,(name,"wrong transverse coordinates",p,new)
        cases.append(dict(fixture=name,authored=len(original),new=len(new),max_transverse_error=worst))
    return cases

def repeated_axis_cuts():
    """Native ordered repeat with independent rectangular-strip expectations.
    Tests accumulated topology, plane locality and source FACE/CORNER data.
    """
    cut=z.build_axis_cut(bpy);g=z.build_axis_repeat(bpy,cut)
    cases=0;failures=[]
    for scale in (.001,1.,100.):
        V=[(-scale,-scale,0),(scale,-scale,0),(scale,scale,0),(-scale,scale,0)]
        for fractions in ((),(-.5,.5),(-.75,0.,.75)):
            obj=mesh("Repeat facade",V,[(0,1,2,3)])
            src=obj.data
            uv=src.uv_layers.new(name="Repeat UV")
            for f in src.polygons:
                for j in f.loop_indices:
                    p=src.vertices[src.loops[j].vertex_index].co
                    uv.data[j].uv=((p.x/scale+1)*.5,(p.y/scale+1)*.5)
            mat=bpy.data.materials.new("Repeat material");src.materials.append(mat)
            marker=src.attributes.new("RepeatParent","INT","FACE");marker.data[0].value=51
            positions=[scale*x for x in fractions]
            def plan(h):
                if not positions:return h.delete("Empty cut plan",h.output(h.node("Dummy point","GeometryNodeMeshLine"),"Mesh"),"POINT","ALL",True)
                line=h.node("Explicit validated fixture plan","GeometryNodeMeshLine")
                h.wire(line,Count=len(positions),Start_Location=(positions[0],0.,0.),
                       Offset=((positions[1]-positions[0]) if len(positions)>1 else 0.,0.,0.))
                return h.output(line,"Mesh")
            h,i,o=z.stage(bpy,"Repeat fixture",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
            out=h.call("Actual repeat group",g,geo=i["geo"],plan=plan(h),plan_valid=True)["cut"]
            h.put(h.ins(o,"out"),out);g.finish();h.finish()
            mod=obj.modifiers.new("Repeat fixture","NODES");mod.node_group=h.tree
            try:
                bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
                m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    try:
                        n=len(positions)
                        assert len(m.polygons)==n+1 and len(m.vertices)==2*(n+2),(scale,fractions,len(m.polygons),len(m.vertices))
                        used_vertices={v for f in m.polygons for v in f.vertices}
                        used_edges={m.loops[j].edge_index for f in m.polygons for j in f.loop_indices}
                        assert len(used_vertices)==len(m.vertices) and len(used_edges)==len(m.edges),("Boolean remnants",scale,fractions)

                        assert abs(sum(f.area for f in m.polygons)-4*scale*scale)<=max(1e-12,4*scale*scale*1e-4)
                        for p in positions:
                            assert sum(abs(v.co.x-p)<=z.EPS_MERGE for v in m.vertices)==2,(scale,p)
                            for f in m.polygons:
                                xs=[m.vertices[j].co.x-p for j in f.vertices]
                                assert not(min(xs)<-z.EPS_MERGE and max(xs)>z.EPS_MERGE),(scale,p,xs)
                        assert all(v.value==51 for v in m.attributes["RepeatParent"].data)
                        assert all(m.materials[f.material_index] is not None and m.materials[f.material_index].name==mat.name for f in m.polygons),(scale,fractions,mat.name,[v.name if v else None for v in m.materials])
                        u=m.uv_layers["Repeat UV"]
                        for loop in m.loops:
                            p=m.vertices[loop.vertex_index].co
                            target=((p.x/scale+1)*.5,(p.y/scale+1)*.5)
                            assert math.dist(u.data[loop.index].uv,target)<2e-5,(scale,fractions,p[:],u.data[loop.index].uv[:],target)
                    except (AssertionError,KeyError) as exc:
                        evidence=dict(scale=scale,fractions=fractions,reason=str(exc),
                            vertices=[list(v.co) for v in m.vertices],
                            faces=[list(p.vertices) for p in m.polygons],
                            edges=[list(e.vertices) for e in m.edges],
                            cut_planes=positions)
                        failures.append(evidence)
                        print("ZB_AXIS_REPEAT_FAILURE "+json.dumps(evidence,allow_nan=False),flush=True)
                finally:ev.to_mesh_clear()
            finally:obj.modifiers.remove(mod)
            bad=evaluate(obj,g,"cut",plan=plan,plan_valid=False)
            assert not bad["verts"] and not bad["faces"],bad
            cases+=1
    assert not failures,[(e["scale"],e["fractions"],e["reason"]) for e in failures]
    return {"native_cases":cases,"invalid_plan_cases":cases,"oblique_and_authored":check_oblique_cut_vertices(cut),
            "scope":"one original island; ordered X cuts only"}


def axis_frame_experiment():
    """Diagnostic matrix, not a replacement solver or a product PASS.

    The production graph and five independent controls use FLOAT/Join/R26. Compare
    against source coordinates and an analytic rectangular strip partition.
    A rejected variant stays rejected, even if it improves the original two
    failures. All variants and failures are retained in CI output.
    """
    specs=[
        ("small",[-.001,.001],[-.0005,.0005],-.001,.001,0.),
        ("ordinary",[-1.,1.],[-.75,0.,.75],-1.,1.,0.),
        ("large_two",[-100.,100.],[-50.,50.],-100.,100.,0.),
        ("large_three",[-100.,100.],[-75.,0.,75.],-100.,100.,0.),
        ("authored_near_zero",[-100.,.000123,100.],[-50.,50.],-100.,100.,0.),
        ("translated", [900.,1000.,1100.],[950.,1050.],-32.,13.,17.),
        ("asymmetric",[-.00037,100.],[25.,50.,75.],-4.,11.,3.),
    ]
    rows=[]
    variants=(("production",False,False,False),("direct_circle",False,False,False),("local_circle",True,False,False),
                             ("direct_right_triangle",False,True,False),("local_right_triangle",True,True,False),
                             ("direct_dyadic_triangle",False,False,True))
    for name,local,right,dyadic in variants:
        cut=z.build_axis_cut(bpy,diagnostic_local_x=local,diagnostic_right_triangle=right,diagnostic_dyadic_triangle=dyadic,diagnostic_circle=name=="direct_circle")
        g=z.build_axis_repeat(bpy,cut)
        cut.finish();g.finish()
        for label,xs,positions,y0,y1,z0 in specs:
            V=[(x,y,z0) for x in xs for y in (y0,y1)]
            F=[(2*j,2*j+2,2*j+3,2*j+1) for j in range(len(xs)-1)]
            obj=mesh("Axis experiment "+label,V,F)
            src=obj.data
            # Test against actual float32 input coordinates, not Python doubles.
            original=[tuple(v.co) for v in src.vertices]
            xs=[original[2*j][0] for j in range(len(xs))]
            y0,y1,z0=original[0][1],original[1][1],original[0][2]
            mats=[bpy.data.materials.new("Axis experiment material") for j in F]
            for mat in mats:src.materials.append(mat)
            parent=src.attributes.new("AxisExperimentParent","INT","FACE")
            uv=src.uv_layers.new(name="Axis experiment UV")
            for face in src.polygons:
                j=face.index;face.material_index=j;parent.data[j].value=51+j
                for k in face.loop_indices:
                    x,y,_=src.vertices[src.loops[k].vertex_index].co
                    uv.data[k].uv=(2*j+(x-xs[j])/(xs[j+1]-xs[j]),(y-y0)/(y1-y0))
            h,i,o=z.stage(bpy,"Axis frame experiment",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
            line=h.node("Immutable fixture plan","GeometryNodeMeshLine")
            h.wire(line,Count=len(positions),Start_Location=(positions[0],0.,0.),
                   Offset=(positions[1]-positions[0],0.,0.))
            result=h.call("Actual repeat candidate",g,geo=i["geo"],plan=h.output(line,"Mesh"),plan_valid=True)["cut"]
            h.put(h.ins(o,"out"),result);h.finish()
            mod=obj.modifiers.new("Axis experiment","NODES");mod.node_group=h.tree
            try:
                bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
                m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    verts=[tuple(v.co) for v in m.vertices];faces=[tuple(f.vertices) for f in m.polygons]
                    columns=sorted(xs+positions)
                    target=[(x,y,z0) for x in columns for y in (y0,y1)]
                    errors=[]
                    if len(verts)!=len(target):errors.append("vertex_count")
                    if len(faces)!=len(columns)-1:errors.append("face_count")
                    if len(m.edges)!=3*len(columns)-2:errors.append("edge_count")
                    if any(v not in verts for v in original):errors.append("authored_vertices_changed_or_missing")
                    # One and only one vertex per expected position, with
                    # Euclidean absolute 1e-6, same as R26, not a relative tolerance.
                    matches=[[k for k,w in enumerate(target) if math.dist(v,w)<=z.EPS_MERGE] for v in verts]
                    unique=all(len(row)==1 for row in matches)
                    if not unique or sorted(row[0] for row in matches if len(row)==1)!=list(range(len(target))):
                        errors.append("missing_duplicate_or_off_plane_vertex")
                    cycles=[]
                    if unique:
                        for f in faces:cycles.append(tuple(matches[k][0] for k in f))
                    expected_cycles=[(2*j,2*j+2,2*j+3,2*j+1) for j in range(len(columns)-1)]
                    def canonical(f):return min(f[j:]+f[:j] for j in range(len(f))) if f else ()
                    if not unique or sorted(map(canonical,cycles))!=sorted(map(canonical,expected_cycles)):
                        errors.append("partition_or_winding")
                    expected_area=(xs[-1]-xs[0])*(y1-y0)
                    if abs(sum(f.area for f in m.polygons)-expected_area)>max(1e-12,expected_area*1e-4):
                        errors.append("area")
                    parent_attr=m.attributes.get("AxisExperimentParent")
                    out_uv=m.uv_layers.get("Axis experiment UV")
                    if parent_attr is None or out_uv is None:errors.append("missing_face_or_corner_attribute")
                    else:
                        for face in m.polygons:
                            xvals=[verts[k][0] for k in face.vertices]
                            mid=(min(xvals)+max(xvals))*.5
                            j=next((j for j in range(len(xs)-1) if xs[j]<mid<xs[j+1]),None)
                            if j is None or parent_attr.data[face.index].value!=51+j:
                                errors.append("face_parent");continue
                            mat=m.materials[face.material_index] if face.material_index<len(m.materials) else None
                            if mat is None or mat.name!=mats[j].name:errors.append("face_material")
                            for k in face.loop_indices:
                                x,y,_=verts[m.loops[k].vertex_index]
                                expected=(2*j+(x-xs[j])/(xs[j+1]-xs[j]),(y-y0)/(y1-y0))
                                if math.dist(out_uv.data[k].uv,expected)>=2e-5:errors.append("corner_uv")
                    evidence=dict(variant=name,fixture=label,status="REJECTED" if errors else "MATCH",
                                  violations=sorted(set(errors)),vertices=len(verts),faces=len(faces),
                                  max_nearest_error=max((min(math.dist(v,w) for w in target) for v in verts),default=None),
                                  changed_originals=[v for v in original if v not in verts])
                    if errors:evidence["actual_vertices"]=verts
                    rows.append(evidence)
                    print("ZB_AXIS_FRAME_TRIAL "+json.dumps(evidence,allow_nan=False),flush=True)
                finally:ev.to_mesh_clear()
            finally:obj.modifiers.remove(mod)
    assert len(rows)==len(variants)*len(specs)
    assert all(r["status"]=="MATCH" for r in rows if r["variant"]=="production"), [
        r for r in rows if r["variant"]=="production" and r["status"]!="MATCH"]
    return dict(scope="Production X cuts and five raw numerical controls",trials=len(rows),
                matches={name:sum(r["variant"]==name and r["status"]=="MATCH" for r in rows)
                         for name, *_ in variants},fixtures=len(specs))


def axis_repeat_postcondition():
    """Real R26 raw result plus a necessary postcondition and sticky guard.

    Preserve the original regression and independently verify that the two
    known off-plane seam defects are detected, not hidden by a new tolerance.
    A rejected fixture is *not* a successful partition.
    """
    cut=z.build_axis_cut(bpy,diagnostic_circle=True)
    raw=z.build_axis_repeat(bpy,cut)
    guarded=z.build_axis_repeat(bpy,cut,guard=True)
    for g in (cut,raw,guarded):g.finish()
    rows=[]
    for scale in (.001,1.,100.):
        V=[(-scale,-scale,0.),(scale,-scale,0.),(scale,scale,0.),(-scale,scale,0.)]
        obj=mesh("Guarded actual repeat "+str(scale),V,[(0,1,2,3)])
        for cuts in ((),(-.5,.5),(-.75,0.,.75)):
            positions=[scale*x for x in cuts]
            h,i,o=z.stage(bpy,"Postcondition actual raw and guarded repeat",
                (("geo","Geometry","GEO"),("plan_valid","Plan valid","BOOL")),
                (("raw","Raw evidence","GEO"),("guarded","Guarded candidate","GEO"),("state","Actual validity","GEO")))
            plan=h.node("Independent exact fixture stations","GeometryNodeMeshLine")
            h.wire(plan,Count=max(1,len(positions)),Start_Location=(positions[0] if positions else 0.,0.,0.),
                Offset=(positions[1]-positions[0] if len(positions)>1 else 0.,0.,0.))
            plan=h.output(plan,"Mesh")
            if not positions:plan=h.delete("Explicit no-cut plan",plan,"POINT","ALL",True)
            R=h.call("Actual raw diagnostic",raw,geo=i["geo"],plan=plan,plan_valid=i["plan_valid"])
            G=h.call("Actual sticky guarded candidate",guarded,geo=i["geo"],plan=plan,plan_valid=i["plan_valid"])
            h.put(h.ins(o,"raw"),R["cut"]);h.put(h.ins(o,"guarded"),G["cut"])
            line=h.node("Native validity witness","GeometryNodeMeshLine");h.wire(line,Count=1)
            h.put(h.ins(o,"state"),h.set_position("Actual two validity flags",h.output(line,"Mesh"),h.combine("Raw and guarded",R["valid"],G["valid"])))
            h.finish()
            a=evaluate(obj,h,"raw",plan_valid=True)
            b=evaluate(obj,h,"guarded",plan_valid=True)
            state=evaluate(obj,h,"state",plan_valid=True)["verts"]
            # Independent host-side check from actual output coordinates,
            # not an assertion of the node implementation's own flag.
            bad_faces=[]
            for x in positions:
                for k,face in enumerate(a["faces"]):
                    d=[a["verts"][v][0]-x for v in face]
                    if min(d)<-z.EPS_MERGE and max(d)>z.EPS_MERGE:bad_faces.append((x,k))
            expect=not (scale==100. and bool(cuts))
            row=dict(scale=scale,cuts=positions,raw_vertices=len(a["verts"]),raw_faces=len(a["faces"]),
                actual_crossed_faces=bad_faces,validity=state,guarded_vertices=len(b["verts"]),guarded_faces=len(b["faces"]))
            assert bool(bad_faces)==(not expect),(row,a)
            assert state==[(float(expect),float(expect),0.)],row
            if expect:
                assert a["verts"]==b["verts"] and a["edges"]==b["edges"] and a["faces"]==b["faces"],row
                assert len(a["verts"])==2*(len(positions)+2) and len(a["faces"])==len(positions)+1,row
            else:assert not b["verts"] and not b["faces"],row
            for output in ("raw","guarded"):
                invalid=evaluate(obj,h,output,plan_valid=False)
                assert not invalid["verts"] and not invalid["faces"],invalid
            assert evaluate(obj,h,"state",plan_valid=False)["verts"]==[(0.,0.,0.)]
            row["status"]="PASS"
            print("ZB_AXIS_GUARD_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
            rows.append(row)
    return dict(native_cases=len(rows),defined=sum(r["validity"][0][0]==1. for r in rows),
                detected_actual_failed_partitions=sum(bool(r["actual_crossed_faces"]) for r in rows),
                invalid_plan_cases=len(rows),scope="necessary postcondition only; no solved FLOAT precision claim")


def size_modes():
    """Test native size decode by emitting the two scalar outputs as one point."""
    stage=z.build_size(bpy)
    inputs=[(k,s.name,stage.io_kind[k]) for k,s in stage.io.items() if s.in_out=="INPUT"]
    h,i,o=z.stage(bpy,"Size Decode Fixture",inputs,(("out","Geometry","GEO"),))
    v=h.call("Actual size group",stage,**i)
    line=h.node("Single value point","GeometryNodeMeshLine");h.wire(line,Count=1)
    h.put(h.ins(o,"out"),h.set_position("Encode only for test",h.output(line,"Mesh"),h.combine("Setbacks",v["s0"],v["s1"])))
    stage.finish()
    ob=mesh("Size Fixture",[(0,0,0)])
    cases=[
        # (mode, angle, lengths, requested setbacks, radius, straight, expected)
        (0,90,(1.5,1.5),(.5,.5),(.5,.5),(1.,1.),(.5,.5)),
        (0,90,(.3,1.5),(.5,.5),(.5,.5),(1.,1.),(.3,.3)),
        (0,90,(.3,1.5),(.5,.7),(.5,.5),(1.,1.),(.3,.7)),
        (1,90,(1.5,1.5),(.5,.5),(.5,.5),(1.,1.),(.5,.5)),
        (1,-90,(.3,1.5),(.5,.5),(.5,.5),(1.,1.),(.3,.3)),
        (1,0,(.3,1.5),(.5,.5),(.5,.5),(1.,1.),(0.,0.)),
        (1,180,(.3,1.5),(.5,.5),(.5,.5),(1.,1.),(.3,.3)),
        (1,-180,(.3,1.5),(.5,.5),(0.,.5),(1.,1.),(0.,1.5)),
        (2,90,(1.5,2.),(.5,.5),(.5,.5),(1.,1.7),(.5,.3)),
        (2,90,(.1,2.),(.5,.5),(.5,.5),(1.,3.),(0.,0.)),
    ]
    for mode,angle,L,A,R,H,expected in cases:
        out=evaluate(ob,h,"out",l0=L[0],l1=L[1],a0=A[0],a1=A[1],r0=R[0],r1=R[1],h0=H[0],h1=H[1],mode=mode,angle=math.radians(angle))
        assert len(out["verts"])==1,out
        assert all(abs(a-b)<2e-6 for a,b in zip(out["verts"][0][:2],expected)),(mode,angle,expected,out)
    return {"native_cases":len(cases),"halfturn_exact":True}


def guide_fixture():
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),
            ("s0","Setback Before","DIST"),("s1","Setback After","DIST"),
            ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    h,i,o=z.stage(bpy,"Guide Pair Fixture",fields,(("bent","Bent Mesh","GEO"),("flat","Flat Mesh","GEO"),("raw","Raw native Bevel","GEO"),("stitched","Stitched native mesh","GEO")))
    seed=z.build_seed(bpy);bent=z.build_bent_guide(bpy,diagnostic=True);flat=z.build_flat_guide(bpy)
    seed_values={k:i[k] for k in ("l0","l1","s0","s1","angle")}
    s=h.call("Actual seed",seed,**seed_values)
    b=h.call("Actual bevel candidate",bent,seed=s["seed"],**i)
    f=h.call("Actual Flat Guide",flat,curve=b["curve"],segments=i["segments"])
    for key in ("bent","flat"):h.put(h.ins(o,key),f[key])
    for key in ("raw","stitched"):h.put(h.ins(o,key),b[key])
    for child in (seed,bent,flat):child.finish()
    return h


def ordered(out,N):
    assert len(out["verts"])==N+3 and len(out["edges"])==N+2,out
    assert not out["faces"],out
    attrs=out["attrs"]
    assert set(attrs)=={"Z_Bend_Station","Z_Bend_Role","Z_Bend_S"},attrs
    ids=attrs["Z_Bend_Station"]
    assert sorted(ids)==list(range(N+3)),ids
    order=sorted(range(len(ids)),key=ids.__getitem__)
    assert {tuple(sorted((ids[a],ids[b]))) for a,b in out["edges"]}=={(j,j+1) for j in range(N+2)},out
    assert [attrs["Z_Bend_Role"][j] for j in order]==[1,2]+[3]*(N-1)+[4,5],attrs
    return [out["verts"][j] for j in order],[attrs["Z_Bend_S"][j] for j in order]


def arc_oracle(angle,p,N,L0,L1,S):
    """Independent mathematical oracle; never called by the generator."""
    A=(L0-S,0.,0.);B=(L0+S*math.cos(angle),S*math.sin(angle),0.)
    R=S/math.tan(abs(angle)/2);sign=1 if angle>0 else -1
    center=(A[0],sign*R,0.)
    result=[(0.,0.,0.)]
    for j in range(N+1):
        t=j/N
        if p==0. or N==1:v=tuple(a+(b-a)*t for a,b in zip(A,B))
        else:
            v=(center[0]+sign*R*math.sin(angle*t),center[1]-sign*R*math.cos(angle*t),0.)
            if p<0:
                delta=tuple(b-a for a,b in zip(A,B))
                u=sum((q-a)*d for q,a,d in zip(v,A,delta))/sum(d*d for d in delta)
                v=tuple(2*(a+u*d)-q for a,d,q in zip(A,delta,v))
        result.append(v)
    result.append((L0+L1*math.cos(angle),L1*math.sin(angle),0.))
    return result


def guides():
    o=mesh("Guide fixture object",[(0,0,0)])
    h=guide_fixture()
    trials=[(90,.5,8,1.5,1.5,.5),(-90,.5,8,1.5,2.,.5),
            (90,-.5,8,1.5,2.,.5),(-90,-.5,4,1.5,2.,.5),
            (60,0.,6,1.5,1.5,.5),(120,.5,5,2.,2.5,.75),
            (90,-.75,1,1.5,1.5,.5),
            (30,.5,7,1.5,2.,.4),(-120,.5,5,2.,2.5,.75),
            (120,-.5,5,2.,2.5,.75),(-120,-.5,5,2.,2.5,.75),
            (150,.5,7,2.,2.5,.75),(-150,-.5,7,2.,2.5,.75),
            (150,0.,5,2.,2.5,.75)]
    max_error=0.;length_default=None; failures=[]
    for a,p,N,L0,L1,S in trials:
        angle=math.radians(a)
        options=dict(l0=L0,l1=L1,s0=S,s1=S,angle=angle,profile=p,segments=N)
        bout=evaluate(o,h,"bent",**options);fout=evaluate(o,h,"flat",**options)
        try:
            bp,bs=ordered(bout,N);fp,fs=ordered(fout,N)
        except AssertionError as exc:
            evidence=dict(trial=(a,p,N,L0,L1,S),reason=str(exc),raw=evaluate(o,h,"raw",**options),stitched=evaluate(o,h,"stitched",**options))
            failures.append(evidence)
            print("ZB_GUIDE_TOPOLOGY_FAILURE "+json.dumps(evidence,allow_nan=False),flush=True)
            continue
        expected=arc_oracle(angle,p,N,L0,L1,S)
        cumulative=[0.]
        for k in range(1,len(expected)):cumulative.append(cumulative[-1]+math.dist(expected[k-1],expected[k]))
        max_error=max(max_error,max(math.dist(x,y) for x,y in zip(bp,expected)))
        assert max(math.dist(x,y) for x,y in zip(bp,expected))<2e-5,(a,p,N,bp,expected)
        assert max(abs(x-y) for x,y in zip(bs,cumulative))<2e-5,(a,p,N,bs,cumulative)
        assert max(math.dist(x,(y,0.,0.)) for x,y in zip(fp,cumulative))<2e-5,(fp,cumulative)
        assert max(abs(x-y) for x,y in zip(fs,bs))<2e-5,(fs,bs)
        lengths=[math.dist(bp[k],bp[k+1]) for k in range(1,N+1)]
        assert max(lengths)-min(lengths)<2e-5,lengths
        if (a,p,N)==(90,.5,8):length_default=bs[-1]
        print("ZB_GUIDE_TRIAL_PASS "+json.dumps(dict(trial=(a,p,N,L0,L1,S),position_error=max(math.dist(x,y) for x,y in zip(bp,expected))),allow_nan=False),flush=True)
    assert not failures,[(f["trial"],f["reason"]) for f in failures]
    assert abs(length_default-2.78413712)<2e-5,length_default
    return {"native_cases":len(trials),"max_oracle_position_error":max_error,"default_measured_length":length_default}


def guide_scope():
    """Not a pass of general D04; confirms the candidate never substitutes its curve."""
    o=mesh("Scope guard fixture",[(0,0,0)])
    h=guide_fixture()
    base=dict(l0=1.5,l1=1.5,s0=.5,s1=.5,angle=math.pi/2,profile=.5,segments=8)
    for patch in (dict(s1=.3),dict(profile=.3),dict(angle=math.pi),dict(angle=-math.pi),dict(s0=1.5,s1=1.5),dict(angle=0.)):
        v=dict(base,**patch)
        assert not evaluate(o,h,"bent",**v)["verts"],patch
        assert not evaluate(o,h,"flat",**v)["verts"],patch
    return {"rejected_candidate_requests":6,"full_D04_remains_open":True}


def profile_oracle(angle,p,s0,s1,u):
    """Independent Cartesian unit-circle -> skew basis, then blend and reflect.
    Restricted to 0<|angle|<pi; no generator formulas reused.
    """
    pabs=abs(p);t=complex(math.cos(angle),math.sin(angle))
    A=-s0+0j;B=s1*t;chord=A+(B-A)*u
    R=1/math.tan(abs(angle)/2);sign=1 if angle>0 else -1
    arc0=complex(-1+sign*R*math.sin(u*angle),sign*R*(1-math.cos(u*angle)))
    b=arc0.imag/t.imag;a=-(arc0.real-b*t.real)
    arc=-s0*a+s1*b*t
    sharp=A*(1-2*u) if u<=.5 else B*(2*u-1)
    q=chord+(arc-chord)*2*pabs if pabs<=.5 else arc+(sharp-arc)*(2*pabs-1)
    if p<0:
        ab=B-A;f=((q-A)*ab.conjugate()).real/abs(ab)**2
        q=2*(A+ab*f)-q
    return q


def profile_field():
    # Real field input u varies over a mesh point domain; compare derivative
    # against a Cartesian finite difference, not GN analytic derivatives.
    V=[(u,0,0) for u in (.03,.12,.27,.43,.57,.81,.97)]
    o=mesh("Profile parameter fixture",V)
    p=z.build_profile_field(bpy)
    h,i,out=z.stage(bpy,"Profile field fixture",(("geo","Geometry","GEO"),("s0","Before","FLOAT"),
        ("s1","After","FLOAT"),("angle","Angle","ANGLE"),("p","Profile","FLOAT"),
        ("derivative","Derivative","BOOL")),(("out","Geometry","GEO"),))
    u,_,_=h.xyz("Input U",h.output(h.node("Input points","GeometryNodeInputPosition"),"Position"))
    r=h.call("Profile and derivative",p,u=u,s0=i["s0"],s1=i["s1"],angle=i["angle"],p=i["p"])
    q=h.switch("Check requested field","VECTOR",i["derivative"],r["point"],r["derivative"])
    h.put(h.ins(out,"out"),h.set_position("Evaluate field as positions",i["geo"],q))
    p.finish();h.finish()
    err=0.;derr=0.;count=0
    for a in (15,90,-60,120,-150):
        theta=math.radians(a)
        for s0,s1 in ((1.,1.),(.4,1.),(1.,.15)):
            for pm in (0.,.2,.5,.75,.95,1.):
                args=dict(s0=s0,s1=s1,angle=theta,p=pm)
                q=evaluate(o,h,"out",derivative=False,**args)["verts"]
                d=evaluate(o,h,"out",derivative=True,**args)["verts"]
                assert len(q)==len(V) and len(d)==len(V),(a,s0,s1,pm,q,d)
                for (u,_,_),v,w in zip(V,q,d):
                    expected=profile_oracle(theta,pm,s0,s1,u)
                    deriv=(profile_oracle(theta,pm,s0,s1,u+1e-6)-profile_oracle(theta,pm,s0,s1,u-1e-6))/2e-6
                    e=abs(complex(*v[:2])-expected);de=abs(complex(*w[:2])-deriv)
                    err=max(err,e);derr=max(derr,de)
                    assert e<3e-6 and de<8e-6,(a,s0,s1,pm,u,v,w,expected,deriv,e,de)
                    count+=1
    return dict(points=count,max_position_error=err,max_derivative_error=derr)


def chord_field():
    from struct import pack,unpack
    def f32(v):return unpack("f",pack("f",v))[0]
    pairs=[(f32(u),f32(v)) for u,v in ((.1,.100001),(.49,.51),(.5,.500001),(.7,.71),(.99,.9900001),(0.,1.),(.9,.1))]
    o=mesh("Close parameter pairs",[(u,v,0.) for u,v in pairs])
    d=z.build_profile_delta(bpy)
    h,i,out=z.stage(bpy,"Chord delta fixture",(("geo","Geometry","GEO"),("s0","Before","FLOAT"),
        ("s1","After","FLOAT"),("angle","Angle","ANGLE"),("p","Profile","FLOAT")),(("out","Geometry","GEO"),))
    u,v,_=h.xyz("Input parameters",h.output(h.node("Input points","GeometryNodeInputPosition"),"Position"))
    q=h.call("Stable chord field",d,u=u,v=v,s0=i["s0"],s1=i["s1"],angle=i["angle"],p=i["p"])["delta"]
    h.put(h.ins(out,"out"),h.set_position("Expose chord as position",i["geo"],q))
    d.finish();h.finish()
    max_rel=0.;n=0
    for a in (15,60,-90,120,-150):
        theta=math.radians(a)
        for s0,s1 in ((1.,1.),(.4,1.),(1.,.15)):
            for p in (0.,.2,.5,.75,.95,1.):
                q=evaluate(o,h,"out",s0=s0,s1=s1,angle=theta,p=p)["verts"]
                assert len(q)==len(pairs),q
                for (u,v),w in zip(pairs,q):
                    expected=profile_oracle(theta,p,s0,s1,v)-profile_oracle(theta,p,s0,s1,u)
                    err=abs(complex(*w[:2])-expected)/abs(expected);max_rel=max(max_rel,err)
                    assert err<4e-5,(a,s0,s1,p,u,v,w,expected,err)
                    n+=1
    return dict(chords=n,max_relative_error=max_rel)


def pcr_fixture():
    # Independently manufactured diagonally dominant systems with known solution.
    p=z.build_pcr(bpy);h,i,out=z.stage(bpy,"PCR fixture",(("geo","Geometry","GEO"),("count","Rows","INT")),(("out","Geometry","GEO"),))
    r=h.call("Native PCR",p,geo=i["geo"],count=i["count"])
    step=z.read_point(h,"Read solved attribute",z.SOLVER_STEP,"FLOAT")
    position=h.combine("Solved step and validity",step,h.switch("Valid flag","FLOAT",r["valid"],0.,1.))
    h.put(h.ins(out,"out"),h.set_position("Expose step",r["geo_out"],position))
    p.finish();h.finish();max_err=0.
    for N in (1,2,3,4,7,16,31):
        o=mesh("Tridiagonal rows",[(0,0,0)]*N)
        expected=[math.sin(j+.3) for j in range(N)]
        row=o.data.attributes.new(z.SOLVER_ROW,"FLOAT_VECTOR","POINT")
        rhs=o.data.attributes.new(z.SOLVER_RHS,"FLOAT","POINT")
        for j in range(N):
            a=-.8 if j else 0.;b=3.1+.1*j;c=.7 if j+1<N else 0.
            row.data[j].vector=(a,b,c)
            rhs.data[j].value=b*expected[j]+(a*expected[j-1] if j else 0.)+(c*expected[j+1] if j+1<N else 0.)
        r=evaluate(o,h,"out",count=N)["verts"]
        assert len(r)==N and all(v[1]==1. for v in r),r
        e=max(abs(v[0]-x) for v,x in zip(r,expected));max_err=max(max_err,e)
        assert e<2e-6,(N,r,expected,e)
    return dict(systems=7,max_step_error=max_err)


def solve_oracle(theta,p,s0,s1,N):
    """Independent double Newton with numerical derivatives and dense Gaussian
    elimination; modest fixtures, not the candidate GN PCR implementation.
    """
    if N==1:return [0.,1.]
    u=[j/N for j in range(N+1)]
    def residual(t):
        q=[profile_oracle(theta,p,s0,s1,v) for v in t]
        d=[abs(b-a)**2 for a,b in zip(q,q[1:])]
        return [a-b for a,b in zip(d,d[1:])]
    def cost(r):return sum(x*x for x in r)
    for it in range(50):
        r=residual(u);err=cost(r)
        if err<1e-25:return u
        n=N-1;J=[[0.]*n for _ in range(n)]
        for j in range(n):
            plus=u.copy();minus=u.copy();plus[j+1]+=1e-6;minus[j+1]-=1e-6
            v,w=residual(plus),residual(minus)
            for k in range(n):J[k][j]=(v[k]-w[k])/2e-6
        rhs=[-x for x in r]
        for j in range(n):
            k=max(range(j,n),key=lambda k:abs(J[k][j]))
            J[j],J[k]=J[k],J[j];rhs[j],rhs[k]=rhs[k],rhs[j]
            assert abs(J[j][j])>1e-18,("oracle singular",theta,p,s0,s1,N)
            for k in range(j+1,n):
                f=J[k][j]/J[j][j]
                for l in range(j,n):J[k][l]-=f*J[j][l]
                rhs[k]-=f*rhs[j]
        dx=[0.]*n
        for j in range(n-1,-1,-1):dx[j]=(rhs[j]-sum(J[j][k]*dx[k] for k in range(j+1,n)))/J[j][j]
        for j in range(24):
            cand=[0.]+[u[k+1]+dx[k]*2**(-j) for k in range(n)]+[1.]
            if all(a<b for a,b in zip(cand,cand[1:])) and cost(residual(cand))<err:
                u=cand;break
        else:break
    assert cost(residual(u))<1e-22,("oracle convergence",theta,p,s0,s1,N,u)
    return u


def general_fixture():
    fields=(("l0","Length Before","DIST"),("l1","Length After","DIST"),("s0","Before","DIST"),("s1","After","DIST"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    h,i,o=z.stage(bpy,"Regular guide test fixture",fields,(("bent","Bent","GEO"),("flat","Flat","GEO"),
        ("candidate","Numerical guide","GEO"),("state","Solver state","GEO")))
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);pcr=z.build_pcr(bpy)
    delta=z.build_profile_delta(bpy);solver=z.build_equal_chord(bpy,p,pcr,delta);general=z.build_general_guide(bpy,seed,bevel,p,solver);flat=z.build_flat_guide(bpy)
    r=h.call("Regular candidate",general,**i)
    f=h.call("Matching Flat Guide",flat,curve=r["curve"],segments=i["segments"])
    diagnostic=h.call("Last actual numerical guide",flat,curve=r["candidate"],segments=i["segments"])
    # Scalar results exposed as a separate point mesh solely for the fixtures.
    line=h.node("State point","GeometryNodeMeshLine",mode="OFFSET");h.wire(line,Count=1)
    state=h.set_position("Solver state",h.output(line,"Mesh"),h.combine("Valid and spread",r["valid"],r["spread"]))
    for key,value in (("bent",f["bent"]),("flat",f["flat"]),("candidate",diagnostic["bent"]),("state",state)):
        h.put(h.ins(o,key),value)
    for g in (seed,bevel,p,pcr,delta,solver,general,flat,h):g.finish()
    return h


def general_guides():
    h=general_fixture();o=mesh("Regular asymmetric guide",[(0,0,0)])
    trials=[(90,.5,8,.5,.5),(120,.5,5,.75,.75),(120,-.5,5,.75,.75),
        (45,0.,5,.5,.25),(90,.2,8,.5,.3),(90,.75,8,.5,.3),
        (-90,-.75,8,.5,.3),(60,.5,7,.4,.7),(120,-.25,5,.7,.35),
        (30,.9,8,.4,.4),(90,.5,16,.3,.6),(90,-.9,1,.4,.6)]
    max_pos=0.;max_spread=0.;fail=[]
    for a,p,N,s0,s1 in trials:
        theta=math.radians(a);L0=1.5;L1=2.
        options=dict(l0=L0,l1=L1,s0=s0,s1=s1,angle=theta,profile=p,segments=N)
        state=evaluate(o,h,"state",**options)["verts"]
        try:
            assert len(state)==1 and state[0][0]==1.,state
            bp,bs=ordered(evaluate(o,h,"bent",**options),N)
            fp,fs=ordered(evaluate(o,h,"flat",**options),N)
            p_eff=p if N>1 else 0.
            u=solve_oracle(theta,p_eff,s0,s1,N)
            expected=[(0.,0.,0.)]+[(L0+q.real,q.imag,0.) for q in (profile_oracle(theta,p_eff,s0,s1,v) for v in u)]+[(L0+L1*math.cos(theta),L1*math.sin(theta),0.)]
            err=max(math.dist(x,y) for x,y in zip(bp,expected));max_pos=max(max_pos,err)
            d=[math.dist(bp[j],bp[j+1]) for j in range(1,N+1)]
            spread=(max(d)-min(d))/(sum(d)/len(d));max_spread=max(max_spread,spread)
            assert err<2e-5 and spread<1e-5,(err,spread,bp,expected)
            cumulative=[0.]
            for k in range(1,len(bp)):cumulative.append(cumulative[-1]+math.dist(bp[k-1],bp[k]))
            assert max(abs(x-y) for x,y in zip(bs,cumulative))<2e-5
            assert max(math.dist(x,(y,0.,0.)) for x,y in zip(fp,cumulative))<2e-5
            assert max(abs(x-y) for x,y in zip(fs,bs))<2e-5
            print("ZB_GENERAL_TRIAL "+json.dumps(dict(trial=(a,p,N,s0,s1),status="PASS",spread=spread,error=err)),flush=True)
        except AssertionError as exc:
            diagnostic=evaluate(o,h,"candidate",**options)
            fail.append({"trial":(a,p,N,s0,s1),"state":state,"error":str(exc),"diagnostic":diagnostic})
            print("ZB_GENERAL_TRIAL "+json.dumps(dict(status="FAIL",**fail[-1])),flush=True)
    assert not fail,[(f["trial"],f["state"],f["error"]) for f in fail]
    return dict(native_cases=len(trials),max_position_error=max_pos,max_relative_spread=max_spread)


def unified_fixture():
    fields=(("l0","Before length","DIST"),("l1","After length","DIST"),("s0","Before","DIST"),("s1","After","DIST"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    h,i,o=z.stage(bpy,"Unified guide fixture",fields,(("bent","Bent","GEO"),("flat","Flat","GEO"),("state","State","GEO")))
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);d=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,d);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    r=h.call("Unified candidate",unified,**i)
    point=h.node("State point","GeometryNodeMeshLine",mode="OFFSET");h.wire(point,Count=1)
    state=h.set_position("Expose state",h.output(point,"Mesh"),h.combine("Valid and length",r["valid"],r["length"]))
    for k,v in (("bent",r["bent"]),("flat",r["flat"]),("state",state)):h.put(h.ins(o,k),v)
    for g in (seed,bevel,p,d,pcr,solver,general,special,pair,unified,h):g.finish()
    return h


def tagged_oracle(a,p,N,L0,L1,s0,s1):
    """Construct expected ordered path by independent complex arithmetic.
    Exhaustive sharp split ranking, never uses generator's floor/ceil logic.
    None = explicitly undefined or still-unresolved exact case.
    """
    theta=math.radians(a);C=complex(L0,0)
    tangent=complex(-1,0) if abs(a)==180 else complex(math.cos(theta),math.sin(theta))
    A=C-s0;B=C+s1*tangent;E=C+L1*tangent
    if a==0:
        A=B=C
        qs=[C]*(N+1);corner=0
    elif s0==s1==0:
        qs=[C]*(N+1);corner=0
    elif N==1 or s0==0 or s1==0:
        qs=[A+(B-A)*j/N for j in range(N+1)];corner=(0 if s0==0 else N if s1==0 else -1)
    elif abs(a)==180 and s0==s1 and p<0:
        return None
    elif abs(p)==1:
        from fractions import Fraction
        x,y=Fraction(str(s0)),Fraction(str(s1))
        k=min(range(1,N),key=lambda k:(abs(x/k-y/(N-k)),k))
        qs=[A+(C-A)*j/k for j in range(k+1)]+[C+(B-C)*j/(N-k) for j in range(1,N-k+1)]
        if p<0:
            ab=B-A;qs=[2*(A+ab*((q-A)*ab.conjugate()).real/abs(ab)**2)-q for q in qs]
        corner=k
    elif abs(a)==180:
        if abs(p)>.5:return None
        qs=[A+(B-A)*j/N for j in range(N+1)];corner=-1
    else:
        u=solve_oracle(theta,p,s0,s1,N)
        qs=[C+profile_oracle(theta,p,s0,s1,v) for v in u];corner=-1
    pts=[0j]+qs+[E];tags=[1]+[2]+[0]*(N-1)+[4,8]
    if corner>=0:tags[corner+1]|=16
    result=[]
    for q,t in zip(pts,tags):
        if result and abs(q-result[-1][0])<1e-12:
            result[-1]=(result[-1][0],result[-1][1]|t)
        else:result.append((q,t))
    if len(result)<2:return None
    return result


def unified_guides():
    h=unified_fixture();obj=mesh("Unified guide test",[(0,0,0)])
    # sharp asymmetry, odd N and sign; full shoulder(s); zero setback(s);
    # zero angle; exact signed 180 and overlapping non-adjacent stations.
    trials=[
        (90,1.,8,1.5,2.,.5,.3),(-90,-1.,8,1.5,2.,.5,.3),
        (90,1.,5,1.5,1.5,.5,.5),(90,-1.,5,1.5,1.5,.5,.5),
        (60,1.,2,1.5,2.,.4,.8),(60,-1.,1,1.5,2.,.4,.8),
        (90,.5,8,.5,1.5,.5,.5),(90,-.75,8,1.5,.3,.5,.3),
        (120,.2,5,.7,.35,.7,.35),(90,1.,8,.5,.3,.5,.3),
        (90,.5,8,1.5,2.,0.,.5),(-90,-.9,5,1.5,2.,.5,0.),
        (90,.5,8,1.5,2.,0.,0.),(90,-1.,5,0.,1.5,0.,.5),
        (90,.4,6,1.5,0.,.5,0.),(90,0.,1,0.,2.,0.,0.),
        (0,.5,8,1.5,2.,.5,.7),(0,-1.,7,0.,2.,0.,.5),
        (0,.5,8,0.,0.,0.,0.),
        (180,.5,8,1.5,1.5,.5,.5),(-180,.5,8,1.5,1.5,.5,.5),
        (180,.25,5,1.5,2.,.4,.8),(-180,-.5,6,1.5,2.,.4,.8),
        (180,1.,8,1.5,1.5,.5,.5),(-180,1.,5,1.5,2.,.4,.8),
        (180,-1.,3,1.5,2.,.4,.8),(180,-1.,8,1.5,1.5,.5,.5),
        (-180,-.5,8,1.5,1.5,.5,.5),(180,.75,8,1.5,2.,.5,.7),
        (-180,-1.,1,1.5,1.5,.5,.5),(180,.5,8,.5,.5,.5,.5),
        (180,1.,8,.5,.5,.5,.5),(-180,.5,8,1.5,2.,0.,.5)]
    failures=[];maxerr=0.;blocked=0;overlaps=0
    for trial in trials:
        a,p,N,L0,L1,s0,s1=trial
        options=dict(l0=L0,l1=L1,s0=s0,s1=s1,angle=math.radians(a),profile=p,segments=N)
        b=evaluate(obj,h,"bent",**options);f=evaluate(obj,h,"flat",**options);state=evaluate(obj,h,"state",**options)["verts"]
        expected=tagged_oracle(*trial)
        try:
            if expected is None:
                assert len(state)==1 and state[0][0]==0. and not b["verts"] and not f["verts"],(state,b,f)
                blocked+=1
            else:
                assert len(state)==1 and state[0][0]==1.,state
                M=len(expected)
                assert len(b["verts"])==M and len(f["verts"])==M,(M,b,f)
                assert not b["faces"] and not f["faces"],(b,f)
                for out in (b,f):
                    ids=out["attrs"]["Z_Bend_Station"]
                    assert sorted(ids)==list(range(M)),ids
                    assert {tuple(sorted((ids[a],ids[b]))) for a,b in out["edges"]}=={(j,j+1) for j in range(M-1)},out
                ids=b["attrs"]["Z_Bend_Station"];order=sorted(range(M),key=ids.__getitem__)
                fids=f["attrs"]["Z_Bend_Station"];fo=sorted(range(M),key=fids.__getitem__)
                pts=[b["verts"][j] for j in order]
                tags=[b["attrs"]["Z_Bend_Tags"][j] for j in order]
                ft=[f["attrs"]["Z_Bend_Tags"][j] for j in fo]
                assert tags==[t for _,t in expected]==ft,(tags,ft,expected)
                e=max(math.dist(v,(q.real,q.imag,0.)) for v,(q,t) in zip(pts,expected));maxerr=max(maxerr,e)
                assert e<2e-5,(e,pts,expected)
                if abs(a)==180:assert all(v[1]==0. and v[2]==0. for v in pts),pts
                ss=[0.]
                for v,w in zip(pts,pts[1:]):
                    d=math.dist(v,w);assert d>0.,pts;ss.append(ss[-1]+d)
                assert abs(state[0][1]-ss[-1])<2e-5,(state,ss)
                assert max(abs(b["attrs"]["Z_Bend_S"][j]-ss[k]) for k,j in enumerate(order))<2e-5
                assert max(abs(f["attrs"]["Z_Bend_S"][j]-ss[k]) for k,j in enumerate(fo))<2e-5
                assert max(math.dist(f["verts"][j],(ss[k],0.,0.)) for k,j in enumerate(fo))<2e-5
                if any(math.dist(pts[j],pts[k])<1e-7 for j in range(M) for k in range(j+2,M)):overlaps+=1
            print("ZB_UNIFIED_TRIAL "+json.dumps(dict(trial=trial,status="PASS",blocked=expected is None,points=len(b["verts"])),allow_nan=False),flush=True)
        except (AssertionError,KeyError) as exc:
            failures.append(dict(trial=trial,reason=str(exc),state=state,bent=b,flat=f))
            print("ZB_UNIFIED_TRIAL "+json.dumps(dict(status="FAIL",**failures[-1]),allow_nan=False),flush=True)
    assert not failures,[(f["trial"],f["reason"]) for f in failures]
    assert overlaps>=4,overlaps
    return dict(native_cases=len(trials),expected_blocked=blocked,overlapping_paths=overlaps,max_position_error=maxerr)


def automatic_mapping_fixture():
    fields=(("geo","Test points","GEO"),("a","Source min","FLOAT"),("b","Source max","FLOAT"),
        ("mode","Length mode","INT"),("custom","Custom length","DIST"),("alignment","Alignment","INT"),("offset","Placement","DIST"),
        ("f0","Freeze start","DIST"),("f1","Freeze end","DIST"),("manual","Manual","BOOL"),("snap","Snap","BOOL"),
        ("m0","Start margin","DIST"),("m1","End margin","DIST"),("selected","Selected","BOOL"),
        ("l0","Length before","DIST"),("l1","Length after","DIST"),("s0","Before setback","DIST"),("s1","After setback","DIST"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"))
    h,i,o=z.stage(bpy,"Automatic mapping fixture",fields,(("knots","Knots","GEO"),("stations","Stations","GEO"),
        ("state","State","GEO"),("roundtrip","Forward and inverse","GEO")))
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);d=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,d);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine)
    G=h.call("Real unified guide",unified,**{k:i[k] for k in ("l0","l1","s0","s1","angle","profile","segments")})
    r=h.call("Automatic mapping",auto,guide=G["bent"],guide_valid=G["valid"],length=G["length"],
        **{k:i[k] for k in ("a","b","mode","custom","alignment","offset","f0","f1","manual","snap","m0","m1","selected")})
    for k in ("knots","stations"):h.put(h.ins(o,k),r[k])
    line=h.node("Three state rows","GeometryNodeMeshLine",mode="OFFSET");h.wire(line,Count=3)
    idx=h.output(h.node("State row","GeometryNodeInputIndex"),"Index")
    v0=h.combine("Validity and interval",r["valid"],r["q"],r["r"])
    v1=h.combine("Effective Freeze and anchor",r["f0_out"],r["f1_out"],r["anchor"])
    v2=h.combine("Scope and clamp",r["supported"],r["clamped"],G["valid"])
    state=h.switch("Choose row two","VECTOR",h.compare("State row 2","EQUAL",idx,2,"INT"),
        h.switch("Choose row one","VECTOR",h.compare("State row 1","EQUAL",idx,1,"INT"),v0,v1),v2)
    h.put(h.ins(o,"state"),h.set_position("Expose scalar solution",h.output(line,"Mesh"),state))
    x,_,_=h.xyz("Source test X",h.output(h.node("Test Position","GeometryNodeInputPosition"),"Position"))
    fx=h.call("Forward actual map",affine,x=x,a=i["a"],b=i["b"],q=r["q"],r=r["r"],f0=r["f0_out"],f1=r["f1_out"],center=r["center"],cx=0.,cy=r["anchor"])["value"]
    back=h.call("Inverse actual map",affine,x=fx,a=r["q"],b=r["r"],q=i["a"],r=i["b"],f0=r["f0_out"],f1=r["f1_out"],center=r["center"],cx=r["anchor"],cy=0.)["value"]
    h.put(h.ins(o,"roundtrip"),h.set_position("Expose x f(x) inverse",i["geo"],h.combine("Round trip tuple",x,fx,back)))
    for g in (seed,bevel,p,d,pcr,solver,general,special,pair,unified,affine,auto,h):g.finish()
    return h


def automatic_oracle(guide,a,b,mode,custom,alignment,offset,F0,F1):
    """Independent double piecewise linear interpolation with explicit knots.
    Returns source/target knot arrays and bidirectional mapping.
    """
    s=[0.]
    for (p,_),(q,_) in zip(guide,guide[1:]):s.append(s[-1]+abs(q-p))
    tags=[t for _,t in guide];L=s[-1]
    A=next(x for x,t in zip(s,tags) if t&2)
    B=next(x for x,t in zip(s,tags) if t&4)
    anchor=(0.,A,(A+B)/2,B,L)[alignment]+offset
    T=(L,b-a,custom)[mode];reserve=max(min(b-a,T)-.02,0.)
    factor=min(1.,reserve/(F0+F1)) if F0>0 and F1>0 else 1.
    f0,f1=min(F0*factor,b-a,T),min(F1*factor,b-a,T)
    X=[a];Y=[0.]
    roles=[1]
    if 0<f0<min(b-a,T): X.append(a+f0);Y.append(f0);roles.append(2)
    if 0<f1<min(b-a,T): X.append(b-f1);Y.append(T-f1);roles.append(4)
    X.append(b);Y.append(T);roles.append(8)
    def interp(u,P,Q):
        if u<=P[0]:return Q[0]+(u-P[0])
        if u>=P[-1]:return Q[-1]+(u-P[-1])
        j=next(j for j in range(len(P)-1) if P[j]<=u<=P[j+1])
        return Q[j]+(Q[j+1]-Q[j])*(u-P[j])/(P[j+1]-P[j])
    q=0. if mode==0 else anchor-interp(0.,X,Y)
    Y=[v+q for v in Y]
    return (X,Y,roles,s,tags,f0,f1,anchor,
            lambda x:interp(x,X,Y),lambda t:interp(t,Y,X))


def automatic_mapping():
    h=automatic_mapping_fixture()
    base=dict(a=-1.,b=3.,mode=0,custom=2.5,alignment=0,offset=0.,f0=0.,f1=0.,manual=False,snap=False,
        m0=0.,m1=0.,selected=True,l0=1.5,l1=1.5,s0=.5,s1=.5,angle=math.pi/2,profile=.5,segments=8)
    trials=[
        {},dict(a=4.,b=7.,alignment=4,offset=9.5),dict(a=-7.,b=-2.,offset=-7.),
        dict(f0=.3,f1=.7),dict(f0=0.,f1=.8),dict(f0=.8,f1=0.),dict(f0=7.,f1=3.),dict(f0=1e30,f1=3e30),
        dict(a=-.003,b=.004,f0=.5,f1=.5),dict(a=0.,b=4.,snap=True),
        dict(mode=1,alignment=2,offset=.4,f0=.3,f1=.5),dict(mode=1,a=2.,b=5.,alignment=3,offset=-.3),
        dict(mode=1,a=-5.,b=-2.,alignment=4),dict(mode=2,a=-2.,b=4.,custom=3.,alignment=1,f0=.6,f1=.4),
        dict(mode=2,a=-.2,b=2.8,custom=6.,alignment=3,offset=-.7,f0=.4,f1=.2),
        dict(mode=2,a=-3.,b=.2,custom=1.5,alignment=4,offset=.8,f0=.4,f1=.4),
        dict(mode=2,a=1.,b=3.,custom=4.,alignment=2,offset=1.5,f0=.3),
        dict(mode=2,a=-3.,b=-1.,custom=4.,alignment=1,offset=-3.,f1=.5),
        dict(mode=2,custom=.01,f0=.5,f1=.7,alignment=2),
        dict(angle=0.,mode=2,alignment=2,custom=2.,f0=.1,f1=.2),
        dict(angle=math.pi,profile=.5,mode=1,alignment=2),
        dict(profile=-1.,s0=.4,s1=.8,mode=2,alignment=3,offset=.2),
        dict(l0=.5,s0=.5,l1=.5,s1=.5,mode=0,f0=.1,f1=.1),
        dict(manual=True),dict(snap=True,f0=.4),dict(m1=.1),dict(selected=False),
        dict(a=1.,b=1.),dict(mode=2,custom=0.),dict(angle=math.pi,profile=-.5),
    ]
    fail=[];maxerr=0.;max_round=0.;max_round_bound=0.;blocked=0
    for num,patch in enumerate(trials):
        i=dict(base,**patch);a,b=i["a"],i["b"];span=b-a
        Xtest=[a-1.,a,a+.1*span,a+.35*span,a+.5*span,a+.8*span,b,b+1.,0.]
        obj=mesh("Mapping sample "+str(num),[(x,0.,0.) for x in Xtest])
        state=evaluate(obj,h,"state",**i)["verts"]
        ks=evaluate(obj,h,"knots",**i);st=evaluate(obj,h,"stations",**i)
        # Independent real shape oracle (including exact tagged degeneracies).
        guide=tagged_oracle(round(math.degrees(i["angle"]),10),i["profile"],i["segments"],i["l0"],i["l1"],i["s0"],i["s1"])
        supported=not i["manual"] and not (i["snap"] and (i["f0"] or i["f1"])) and not (i["m0"] or i["m1"])
        valid=supported and i["selected"] and b>a and (i["mode"]!=2 or i["custom"]>0) and guide is not None
        try:
            assert len(state)==3 and state[0][0]==int(bool(valid)) and state[2][0]==int(bool(supported)),(state,valid,supported)
            if not valid:
                assert not ks["verts"] and not st["verts"],(ks,st);blocked+=1
            else:
                X,Y,roles,S,tags,f0,f1,anchor,forward,inverse=automatic_oracle(guide,a,b,i["mode"],i["custom"],i["alignment"],i["offset"],i["f0"],i["f1"])
                K=len(X)
                assert len(ks["verts"])==K and len(ks["edges"])==K-1 and not ks["faces"],ks
                assert ks["attrs"]["Z_Bend_MapRole"]==roles,ks
                tol=2e-5
                def delta(actual,expected):
                    return max(abs(x-y) for x,y in zip(actual,expected))
                assert len(ks["attrs"]["Z_Bend_X"])==K and len(ks["attrs"]["Z_Bend_S"])==K,ks
                err=max(delta(ks["attrs"]["Z_Bend_X"],X),delta(ks["attrs"]["Z_Bend_S"],Y),
                    delta(state[0][1:],[Y[0],Y[-1]]),delta(state[1][:2],[f0,f1]))
                assert err<tol,(err,state,X,Y,ks)
                assert all(x<y for x,y in zip(ks["attrs"]["Z_Bend_X"],ks["attrs"]["Z_Bend_X"][1:]))
                assert all(x<y for x,y in zip(ks["attrs"]["Z_Bend_S"],ks["attrs"]["Z_Bend_S"][1:]))
                assert max(math.dist(p,(x,0.,0.)) for p,x in zip(ks["verts"],X))<tol
                assert len(st["verts"])==len(S) and st["attrs"]["Z_Bend_Station"]==list(range(len(S))),st
                assert st["attrs"]["Z_Bend_Tags"]==tags,(tags,st)
                assert delta(st["attrs"]["Z_Bend_S"],S)<tol
                assert delta(st["attrs"]["Z_Bend_X"],[inverse(s) for s in S])<tol,(st,S)
                assert max(math.dist(p,(inverse(s),0.,0.)) for p,s in zip(st["verts"],S))<tol
                out=evaluate(obj,h,"roundtrip",**i)["verts"]
                assert len(out)==len(Xtest),out
                source_error=max(abs(v[2]-v[0]) for v in out);max_round=max(max_round,source_error)
                # The single FLOAT output f(x) itself must be rounded. Inverse
                # amplification of at most half of its binary32 ULP is unavoidable
                # in a compressed interval (e.g. 0.01 / 4 at S ~= 1.4).
                # Test all rows against a point-specific bound, not a widened
                # blanket tolerance, with the old 2e-5 retained as the floor.
                actual_X=ks["attrs"]["Z_Bend_X"];actual_Y=ks["attrs"]["Z_Bend_S"]
                def ulp32(v):
                    return max(2.**-149,2.**(math.frexp(abs(v))[1]-24))
                def inverse_lipschitz(y,rad):
                    slopes=[1.]
                    for left,right,start,end in zip(actual_X,actual_X[1:],actual_Y,actual_Y[1:]):
                        if y+rad>=start and y-rad<=end:slopes.append((right-left)/(end-start))
                    return max(slopes)
                for xx,yy,back in out:
                    half=.5*ulp32(yy)
                    limit=max(tol,half*inverse_lipschitz(yy,half)+4*ulp32(xx))
                    max_round_bound=max(max_round_bound,limit)
                    assert abs(back-xx)<=limit,(xx,yy,back,limit,out)
                if i["mode"]!=0 and a+f0<0<b-f1:
                    assert out[-1][1]==state[1][2],(out[-1],state)
                    # A real guide station at the exact represented anchor must
                    # inverse-map to the exact reference x=0.
                    for sx,gy in zip(st["attrs"]["Z_Bend_X"],st["attrs"]["Z_Bend_S"]):
                        if gy==state[1][2]:assert sx==0.,(sx,gy,state)
                assert max(abs(v[1]-forward(v[0])) for v in out)<tol,(out,Xtest,X,Y)
                if i["mode"]==0:assert state[0][1]==0.
                else:assert abs(out[-1][1]-anchor)<tol,(out[-1],anchor)
                # Check end-protected interval length preservation in paired knots.
                if f0>0:assert abs((Y[1]-Y[0])-(X[1]-X[0]))<tol
                if f1>0:assert abs((Y[-1]-Y[-2])-(X[-1]-X[-2]))<tol
                maxerr=max(maxerr,err)
            print("ZB_MAPPING_TRIAL "+json.dumps(dict(trial=num,status="PASS",blocked=not valid,patch=patch),allow_nan=False),flush=True)
        except (AssertionError,KeyError) as exc:
            fail.append(dict(trial=num,patch=patch,reason=str(exc),state=state,knots=ks,stations=st))
            print("ZB_MAPPING_TRIAL "+json.dumps(dict(status="FAIL",**fail[-1]),allow_nan=False),flush=True)
    assert not fail,[(f["trial"],f["patch"],f["reason"]) for f in fail]
    return dict(native_cases=len(trials),expected_blocked=blocked,max_knot_error=maxerr,max_roundtrip_error=max_round,max_roundtrip_bound=max_round_bound)



def straight_margin_fixture(*, snap_candidate=False, endpoint_requests=False):
    fields=(("m0","Start margin","DIST"),("m1","End margin","DIST"),("snap_m","Snap Straight","BOOL"),
        ("l0","Length before","DIST"),("l1","Length after","DIST"),("s0","Before setback","DIST"),("s1","After setback","DIST"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),("segments","Segments","INT"),("mode","Length mode","INT"),
        ("alignment","Alignment","INT"),("f0","Freeze start","DIST"),("f1","Freeze end","DIST"))
    outputs=(("before","Before bent","GEO"),("after","After bent","GEO"),
        ("flat","After flat","GEO"),("state","State","GEO"),("mapping","Map knots","GEO"),("mapped","Mapped stations","GEO"))
    if snap_candidate:
        fields+=(("rule","Snap rule","INT"),);outputs+=(("snap_state","Snap state","GEO"),)
    h,i,o=z.stage(bpy,"Straight margins fixture",fields,outputs)
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);d=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,d);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    G=h.call("Real unified guide",unified,**{k:i[k] for k in ("l0","l1","s0","s1","angle","profile","segments")})
    snap=z.build_snap_straights(bpy) if snap_candidate else None
    mg=z.build_straight_margins(bpy,snap,arc_requests=not endpoint_requests);M=h.call("Straight margins",mg,before_bent=G["bent"],before_flat=G["flat"],before_length=G["length"],before_valid=G["valid"],m0=i["m0"],m1=i["m1"],snap=i["snap_m"],**({"rule":i["rule"]} if snap_candidate else {}))
    if snap_candidate:
        l=h.node("Snap diagnostic point","GeometryNodeMeshLine");h.wire(l,Count=1)
        h.put(h.ins(o,"snap_state"),h.set_position("Expose selected pair status",h.output(l,"Mesh"),h.combine("Snap status",M["snap_found"],M["violations"],M["sym_grid"])))
        snap.finish()
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine)
    R=h.call("Mapping after conversion",auto,guide=M["bent"],guide_valid=M["valid"],length=M["length"],
        selected=True,a=-1.,b=3.,mode=i["mode"],custom=2.5,alignment=i["alignment"],offset=.1,
        f0=i["f0"],f1=i["f1"],manual=False,snap=False,m0=0.,m1=0.)
    for key,val in (("before",G["bent"]),("after",M["bent"]),("flat",M["flat"]),("mapping",R["knots"]),("mapped",R["stations"])):
        h.put(h.ins(o,key),val)
    line=h.node("Three state rows","GeometryNodeMeshLine",mode="OFFSET");h.wire(line,Count=3)
    idx=h.output(h.node("State row","GeometryNodeInputIndex"),"Index")
    r0=h.combine("Valid supported original",M["valid"],M["supported"],G["valid"])
    r1=h.combine("Margins and total length",M["m0_out"],M["m1_out"],M["length"])
    r2=h.combine("Mapping validity and placement",R["valid"],R["q"],R["r"])
    v=h.switch("Third row","VECTOR",h.compare("Third index","EQUAL",idx,2,"INT"),
        h.switch("Second row","VECTOR",h.compare("Second index","EQUAL",idx,1,"INT"),r0,r1),r2)
    h.put(h.ins(o,"state"),h.set_position("Expose scalar state",h.output(line,"Mesh"),v))
    for g in (seed,bevel,p,d,pcr,solver,general,special,pair,unified,mg,affine,auto,h):g.finish()
    return h


def margin_oracle(before,m0,m1,represented,exact_boundaries=None):
    """Independent retained-polyline clipping with double arithmetic.
    before is the actual immutable native table; upstream shape is tested separately.
    """
    points=[complex(p[0],p[1]) for p in before["verts"]];tags=before["attrs"]["Z_Bend_Tags"]
    s=before["attrs"]["Z_Bend_S"]
    ai=next(j for j,t in enumerate(tags) if t&2);bi=next(j for j,t in enumerate(tags) if t&4)
    a,b,L=s[ai],s[bi],s[-1]
    total=m0+m1;factor=min(1.,max(b-a-.02,0.)/total) if m0 and m1 and exact_boundaries is None else 1.
    m0=min(m0*factor,b-a);m1=min(m1*factor,b-a)
    if not(m0 or m1):return points,s,tags,m0,m1
    # Separately verify the effective request against the double clamp in the
    # caller. Topology must be judged at the actual FLOAT request and boundary
    # representation: a double-only sub-ULP interval is not a real station.
    from struct import pack,unpack
    def f32(x):return unpack("f",pack("f",x))[0]
    u,v=exact_boundaries if exact_boundaries is not None else (b if represented[0]==f32(b-a) else f32(a+represented[0]),a if represented[1]==f32(b-a) else f32(b-represented[1]))
    def clip(d,first):
        candidates=[j for j,(x,y) in enumerate(zip(s,s[1:])) if x<=d<=y]
        j=candidates[-1] if first else candidates[0]
        vec=points[j+1]-points[j]
        return points[j]+vec*((d-s[j])/(s[j+1]-s[j])),vec/abs(vec)
    P,T=clip(u,True);Q,W=clip(v,False)
    if u==v and m0 and m1:T,W=W,T
    start=P-T*u if m0 else points[0];end=Q+W*(L-v) if m1 else points[-1]
    rows=[]
    def row(x,p,t):
        if rows and x==rows[-1][0]:
            old=rows.pop();assert abs(old[1]-p)<1e-9
            rows.append((x,p,t|old[2]))
        else:rows.append((x,p,t))
    row(0.,start,1)
    row(u,P,2|(tags[ai]&16 if not m0 else 0))
    for d,p,t in zip(s,points,tags):
        if u<d<v:row(d,p,t&16)
    row(v,Q,4|(tags[bi]&16 if not m1 else 0));row(L,end,8)
    return [r[1] for r in rows],[r[0] for r in rows],[r[2] for r in rows],m0,m1


def straight_margins():
    h=straight_margin_fixture();obj=mesh("Margin fixture",[(0.,0.,0.)])
    base=dict(m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,s0=.5,s1=.5,
        angle=math.pi/2,profile=.5,segments=8,mode=0,alignment=2,f0=0.,f1=0.)
    trials=[{},dict(snap_m=True),dict(m0=.15),dict(m1=.15),dict(m0=.09,m1=.21),
        dict(m0=7.,m1=3.),dict(m0=1e30,m1=3e30),
        dict(m0=.2,m1=.1,angle=-math.pi/2,profile=-.5,s0=.3,s1=.8),
        dict(m0=.12,m1=.15,angle=math.pi/3,profile=.3,s0=.7,s1=.2,segments=5),
        dict(m0=.1,m1=.1,profile=0.,segments=7),
        dict(m0=.25,m1=.25,profile=1.,segments=4),
        dict(m0=.5,m1=.1,profile=1.,segments=4),
        dict(m0=.1,m1=.5,profile=1.,segments=4),
        dict(m0=.6,m1=.1,profile=1.,segments=4),
        dict(m0=.1,m1=.6,profile=-1.,segments=4),
        dict(m0=.1,m1=.15,l0=.5,l1=.5),
        dict(m0=.12,l0=.5),dict(m1=.12,l1=.5),
        dict(m0=.08,m1=.07,segments=1),
        dict(m0=.1,m1=.1,angle=0.),
        dict(m0=.1,m1=.1,s0=0.,s1=0.),
        dict(m0=.1,m1=.1,s0=.001,s1=.001),
        dict(m0=.1,m1=.1,angle=math.pi,profile=1.),
        dict(m0=.1,m1=.15,angle=-math.pi,profile=.5,s0=.4,s1=.8),
        dict(m0=.1,m1=.2,mode=1,alignment=1,f0=.2,f1=.1),
        dict(m0=.15,m1=.1,mode=2,alignment=3,f0=.2,f1=.35),
        dict(m0=.13,m1=.17,mode=2,alignment=2),
        dict(m0=.2,snap_m=True),dict(angle=math.pi,profile=-.5,m0=.1)]
    failures=[];blocked=0;max_pos=0.;max_s=0.;max_metric=0.;maps=0
    for n,patch in enumerate(trials):
        i=dict(base,**patch)
        state=evaluate(obj,h,"state",**i)["verts"];before=evaluate(obj,h,"before",**i)
        bent=evaluate(obj,h,"after",**i);flat=evaluate(obj,h,"flat",**i)
        knots=evaluate(obj,h,"mapping",**i);mapped=evaluate(obj,h,"mapped",**i)
        expected=bool(before["verts"]) and not (i["snap_m"] and (i["m0"] or i["m1"]))
        try:
            assert len(state)==3 and bool(state[0][0])==expected,(state,expected)
            assert bool(state[0][1])==(not(i["snap_m"] and (i["m0"] or i["m1"]))),state
            if not expected:
                blocked+=1
                assert not any(v["verts"] for v in (bent,flat,knots,mapped)) and not state[2][0]
            else:
                P,S,T,m0,m1=margin_oracle(before,i["m0"],i["m1"],state[1][:2])
                tol=2e-5
                assert abs(state[1][0]-m0)<tol and abs(state[1][1]-m1)<tol,(state,m0,m1)
                assert abs(state[1][2]-S[-1])<tol
                assert len(bent["verts"])==len(P),(len(bent["verts"]),len(P),S,bent)
                assert len(bent["edges"])==len(P)-1 and len(flat["edges"])==len(P)-1
                assert not bent["faces"] and not flat["faces"]
                assert bent["attrs"]["Z_Bend_Tags"]==T and flat["attrs"]==bent["attrs"],(T,bent,flat)
                assert bent["attrs"]["Z_Bend_Station"]==list(range(len(P)))
                ps=[complex(p[0],p[1]) for p in bent["verts"]];ss=bent["attrs"]["Z_Bend_S"]
                ep=max(abs(x-y) for x,y in zip(ps,P));es=max(abs(x-y) for x,y in zip(ss,S))
                metric=max(abs(abs(b-a)-(y-x)) for a,b,x,y in zip(ps,ps[1:],ss,ss[1:]))
                assert ep<tol and es<tol and metric<tol,(ep,es,metric)
                assert max(math.dist(p,(s,0.,0.)) for p,s in zip(flat["verts"],S))<tol
                assert all(y>x for x,y in zip(ss,ss[1:]))
                # Every retained strictly interior station stays bit-identical.
                sa=next(s for s,t in zip(ss,T) if t&2);sb=next(s for s,t in zip(ss,T) if t&4)
                old_s=before["attrs"]["Z_Bend_S"]
                for old_p,old_d in zip(before["verts"],old_s):
                    if sa<old_d<sb:
                        assert old_d in ss and bent["verts"][ss.index(old_d)]==old_p,(old_d,old_p,bent)
                if n==23:
                    # Asymmetric exact -180 regression: start lands exactly on
                    # represented station 3; end retains its distinct neighbor.
                    assert len(ss)==7 and ss[1]==old_s[3] and ss[-3]==old_s[6],(ss,old_s)
                if not(m0 or m1):assert bent==before
                A=next(s for s,t in zip(ss,T) if t&2);B=next(s for s,t in zip(ss,T) if t&4)
                assert B>=A
                # Mapping uses the new tags and retained S. Independent reference
                # with actual represented stations avoids remeasuring their S.
                assert state[2][0]==1 and knots["verts"] and mapped["verts"],state
                target=(ss[-1],4.,2.5)[i["mode"]]
                anchor=(0.,A,(A+B)/2,B,ss[-1])[i["alignment"]]+.1
                kx=knots["attrs"]["Z_Bend_X"];ks=knots["attrs"]["Z_Bend_S"]
                assert abs(ks[-1]-ks[0]-target)<tol
                def lookup(x,X,Y):
                    if x<=X[0]:return Y[0]+x-X[0]
                    if x>=X[-1]:return Y[-1]+x-X[-1]
                    j=next(j for j in range(len(X)-1) if X[j]<=x<=X[j+1])
                    return Y[j]+(Y[j+1]-Y[j])*(x-X[j])/(X[j+1]-X[j])
                assert (ks[0]==0. if i["mode"]==0 else abs(lookup(0.,kx,ks)-anchor)<tol)
                assert mapped["attrs"]["Z_Bend_Tags"]==T and mapped["attrs"]["Z_Bend_S"]==ss
                assert max(abs(x-lookup(s,ks,kx)) for x,s in zip(mapped["attrs"]["Z_Bend_X"],ss))<tol
                max_pos=max(max_pos,ep);max_s=max(max_s,es);max_metric=max(max_metric,metric);maps+=1
            print("ZB_MARGIN_TRIAL "+json.dumps(dict(trial=n,status="PASS",patch=patch,blocked=not expected),allow_nan=False),flush=True)
        except (AssertionError,KeyError,ValueError) as e:
            f=dict(trial=n,status="FAIL",patch=patch,reason=str(e),state=state,before=before,bent=bent,flat=flat)
            print("ZB_MARGIN_TRIAL "+json.dumps(f,allow_nan=False),flush=True);failures.append(f)
    assert not failures,[(f["trial"],f["reason"]) for f in failures]
    return dict(native_cases=len(trials),expected_blocked=blocked,mapped_cases=maps,max_position_error=max_pos,max_station_error=max_s,max_metric_error=max_metric)



def deformation_fixture():
    fields=(("geo","Presliced source","GEO"),("a","Source minimum","FLOAT"),("b","Source maximum","FLOAT"),
        ("mode","Length mode","INT"),("custom","Custom length","DIST"),("alignment","Alignment","INT"),("offset","Offset","DIST"),
        ("f0","Freeze start","DIST"),("f1","Freeze end","DIST"),("l0","Before length","DIST"),("l1","After length","DIST"),
        ("s0","Before setback","DIST"),("s1","After setback","DIST"),("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),
        ("segments","Segments","INT"),("bend_mode","Bend mode","INT"),("depth","Curve depth","DIST"))
    h,i,o=z.stage(bpy,"D09 deformation fixture",fields,(("mesh","Bent mesh","GEO"),("state","State","GEO")))
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);delta=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,delta);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine)
    sections=z.build_section_table(bpy);deform=z.build_deform_sections(bpy)
    G=h.call("Actual unified guide",unified,**{k:i[k] for k in ("l0","l1","s0","s1","angle","profile","segments")})
    r=h.call("Actual automatic map",auto,guide=G["bent"],guide_valid=G["valid"],length=G["length"],selected=True,manual=False,snap=False,m0=0.,m1=0.,
             **{k:i[k] for k in ("a","b","mode","custom","alignment","offset","f0","f1")})
    section=h.call("Actual section table",sections,guide=G["bent"],guide_valid=G["valid"],mode=i["bend_mode"])
    x,_,_=h.xyz("Prepared vertex X",h.output(h.node("Fixture source position","GeometryNodeInputPosition"),"Position"))
    mapped=h.call("Actual forward mapping field",affine,x=x,a=i["a"],b=i["b"],q=r["q"],r=r["r"],f0=r["f0_out"],f1=r["f1_out"],center=r["center"],cx=0.,cy=r["anchor"])["value"]
    valid=z.and_all(h,"Ready to deform",r["valid"],section["valid"])
    result=h.call("Actual GN mesh deformation",deform,geo=i["geo"],table=section["table"],valid=valid,s=mapped,angle=i["angle"],depth=i["depth"])
    h.put(h.ins(o,"mesh"),result["mesh"])
    state=h.node("Diagnostic point","GeometryNodeMeshLine");h.wire(state,Count=1)
    h.put(h.ins(o,"state"),h.set_position("Report validity only",h.output(state,"Mesh"),h.combine("State",r["valid"],section["valid"],result["deform_valid"])))
    for g in (seed,bevel,p,delta,pcr,solver,general,special,pair,unified,affine,auto,sections,deform,h):g.finish()
    return h


def deformation_oracle(guide,bend_mode,angle,depth,forward):
    """Independent complex-line intersection and piecewise section sampling.
    No graph evaluation, no nearest-point lookup, no builder helper use.
    """
    points=[q for q,_ in guide];tags=[t for _,t in guide]
    S=[0.]
    for a,b in zip(points,points[1:]):S.append(S[-1]+abs(b-a))
    tangents=[(b-a)/abs(b-a) for a,b in zip(points,points[1:])]
    normals=[1j*t for t in tangents]
    def intersect_normal(a,b):
        # Solve two scalar equations for a point at unit signed offset.
        # Parallel same-direction lines use their common unit normal.
        det=a.real*b.imag-a.imag*b.real
        if abs(det)<1e-12:
            if (a.conjugate()*b).real<0:raise ValueError("Antiparallel section")
            return a
        return complex((b.imag-a.imag)/det,(a.real-b.real)/det)
    if bend_mode==0:
        M=[normals[0]]+[intersect_normal(a,b) for a,b in zip(normals,normals[1:])]+[normals[-1]]
    else:
        b=intersect_normal(normals[0],normals[-1])
        A=next(j for j,t in enumerate(tags) if t&2);B=next(j for j,t in enumerate(tags) if t&4)
        M=[normals[0] if j<A else normals[-1] if j>B else b for j in range(len(points))]
    def evaluate(v):
        x,y,zz=v;s=forward(x);d=y-((1 if angle>0 else -1) if angle else 0)*depth
        Q=[p+d*m for p,m in zip(points,M)]
        if s<=0:q=Q[0]+s*tangents[0]
        elif s>=S[-1]:q=Q[-1]+(s-S[-1])*tangents[-1]
        else:
            j=next(j for j in range(len(S)-1) if S[j]<=s<=S[j+1])
            t=(s-S[j])/(S[j+1]-S[j]);q=(1-t)*Q[j]+t*Q[j+1]
        return (q.real,q.imag,zz)
    return evaluate


def deformed_meshes():
    h=deformation_fixture()
    base=dict(a=-.5,b=3.5,mode=0,custom=3.,alignment=2,offset=0.,f0=0.,f1=0.,l0=1.5,l1=1.7,s0=.5,s1=.5,
              angle=math.pi/2,profile=.5,segments=8,bend_mode=0,depth=0.)
    patches=[
        {},dict(bend_mode=1),dict(angle=-math.pi/2,depth=.12),dict(angle=-math.pi/2,bend_mode=1,depth=-.12),
        dict(angle=math.pi/3,profile=-.3,s0=.3,s1=.7,segments=5,depth=.18),
        dict(angle=math.pi/3,profile=-.3,s0=.3,s1=.7,segments=5,depth=.18,bend_mode=1),
        dict(profile=1.,segments=4,s1=.5,depth=.04),dict(profile=1.,segments=4,bend_mode=1,depth=.04),
        dict(profile=0.,segments=6,mode=1,offset=-.4,f0=.3,f1=.4),
        dict(profile=.65,mode=2,custom=4.8,offset=.5,bend_mode=1,f0=.2,f1=.4),
        dict(angle=0.,profile=.5,depth=.4,mode=1),dict(angle=0.,bend_mode=1,depth=-.5),
        dict(l0=.5),dict(angle=math.pi,bend_mode=1),dict(angle=math.pi,profile=-.5,bend_mode=0)]
    maxerr=0.;blocked=0;passed=0;fail=[]
    for num,patch in enumerate(patches):
        i=dict(base,**patch)
        guide=tagged_oracle(round(math.degrees(i["angle"]),10),i["profile"],i["segments"],i["l0"],i["l1"],i["s0"],i["s1"])
        expect_block=num>=12
        if expect_block:xs=[-.75,0.,1.,3.75]
        else:
            X,Y,roles,S,tags,_,_,_,forward,inverse=automatic_oracle(guide,i["a"],i["b"],i["mode"],i["custom"],i["alignment"],i["offset"],i["f0"],i["f1"])
            # Explicit presliced independent fixture: each mapping/guide
            # breakpoint, plus interior samples and tails. NOT D07 output.
            candidates=sorted(X+[inverse(s) for s in S]+[inverse(-.25),inverse(S[-1]+.25)])
            xs=[]
            for x in candidates:
                if not xs or x-xs[-1]>1e-6:xs.append(x)
            xs=sorted(xs+[(a+b)/2 for a,b in zip(xs,xs[1:])])
            oracle=deformation_oracle(guide,i["bend_mode"],i["angle"],i["depth"],forward)
        yz=[(-.17,.0),(.17,.0),(.17,.7),(-.17,.7)]
        V=[(x,y,zz) for x in xs for y,zz in yz]
        F=[(3,2,1,0)]
        for k in range(len(xs)-1):
            for j in range(4):F.append((4*k+j,4*k+(j+1)%4,4*(k+1)+(j+1)%4,4*(k+1)+j))
        F.append(tuple(range(len(V)-4,len(V))))
        obj=mesh("Presliced closed modular trim "+str(num),V,F);src=obj.data
        originals=[tuple(v.co) for v in src.vertices]
        uv=src.uv_layers.new(name="Deform UV");marker=src.attributes.new("DeformParent","INT","FACE")
        mats=[bpy.data.materials.new("ZB Deform material "+str(num)+" "+str(k)) for k in range(2)]
        for mat in mats:src.materials.append(mat)
        for face in src.polygons:
            face.material_index=face.index%2;marker.data[face.index].value=face.index+37
            for j in face.loop_indices:uv.data[j].uv=(j*.017,face.index*.023)
        expected_uv=[tuple(q.uv) for q in uv.data];expected_edges=[tuple(e.vertices) for e in src.edges]
        expected_faces=[tuple(f.vertices) for f in src.polygons]
        state=evaluate(obj,h,"state",**i)["verts"]
        w,wi,wo=z.stage(bpy,"Evaluate actual deform output",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
        w.put(w.ins(wo,"out"),w.call("Deform actual mesh",h,geo=wi["geo"],**i)["mesh"]);w.finish()
        mod=obj.modifiers.new("Deformation fixture","NODES");mod.node_group=w.tree
        try:
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
            m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            try:
                try:
                    if expect_block:
                        assert state[0][2]==0. and not m.vertices and not m.polygons,(state,len(m.vertices))
                        blocked+=1;err=0.
                    else:
                        assert state==[(1.,1.,1.)],state
                        assert len(m.vertices)==len(V) and [tuple(e.vertices) for e in m.edges]==expected_edges
                        assert [tuple(f.vertices) for f in m.polygons]==expected_faces
                        assert all(tuple(v.co)[2]==p[2] for v,p in zip(m.vertices,originals))
                        err=max(math.dist(tuple(v.co),oracle(p)) for v,p in zip(m.vertices,originals))
                        assert err<3e-5,(num,err)
                        assert [v.value for v in m.attributes["DeformParent"].data]==[k+37 for k in range(len(F))]
                        assert [m.materials[f.material_index].name for f in m.polygons]==[mats[k%2].name for k in range(len(F))]
                        assert [tuple(q.uv) for q in m.uv_layers["Deform UV"].data]==expected_uv
                        passed+=1;maxerr=max(maxerr,err)
                    print("ZB_DEFORM_TRIAL "+json.dumps(dict(trial=num,status="PASS",blocked=expect_block,max_position_error=err,
                        vertices=len(m.vertices),faces=len(m.polygons)),allow_nan=False),flush=True)
                except (AssertionError,KeyError,IndexError,ValueError) as exc:
                    evidence=dict(trial=num,status="FAIL",patch=patch,reason=str(exc),state=state,actual=[tuple(v.co) for v in m.vertices][:12])
                    fail.append(evidence);print("ZB_DEFORM_TRIAL "+json.dumps(evidence,allow_nan=False),flush=True)
            finally:ev.to_mesh_clear()
        finally:obj.modifiers.remove(mod)
    assert not fail,[(v["trial"],v["reason"]) for v in fail]
    return dict(native_cases=len(patches),defined_meshes=passed,expected_blocked=blocked,max_position_error=maxerr,
                scope="presliced closed trims, two positive shoulders, automatic Mapping only")


def cut_pipeline_fixture(*, island_dispatch=False, manual_path=False):
    """Actual GN stages on a single original open mesh, not a presliced input."""
    fields=(("geo","Original island","GEO"),("a","Source lower","FLOAT"),("b","Source upper","FLOAT"),
        ("mode","Length mode","INT"),("custom","Custom length","DIST"),("alignment","Alignment","INT"),("offset","Offset","DIST"),
        ("f0","Freeze start","DIST"),("f1","Freeze end","DIST"),("angle","Angle","ANGLE"),("profile","Profile","FLOAT"),
        ("segments","Segments","INT"),("bend_mode","Bend mode","INT"),("depth","Curve Depth","DIST"),("optimize","Optimize","BOOL"))
    outputs=(("plan","Plan","GEO"),("sliced","Sliced","GEO"),("mesh","Deformed","GEO"),("state","Validity","GEO"))
    if manual_path:
        fields+=(("width","Bend Width","FLOAT"),("bias","Bias","FLOAT"),("m0","Start margin","DIST"),("m1","End margin","DIST"))
        outputs+=(("knots","Paired knots","GEO"),("guide","Actual final guide","GEO"),("mapping_state","Placement and Freeze","GEO"))
    h,i,o=z.stage(bpy,"D07 D08 D09 pipeline fixture",fields,outputs)
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);delta=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,delta);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine);sections=z.build_section_table(bpy);plan=z.build_cut_plan(bpy)
    cut=z.build_axis_cut(bpy);repeat=z.build_axis_repeat(bpy,cut);deform=z.build_deform_sections(bpy)
    G=h.call("Actual unified guide",unified,l0=1.5,l1=1.5,s0=.5,s1=.5,**{k:i[k] for k in ("angle","profile","segments")})
    groups=[]
    if manual_path:
        margins=z.build_straight_margins(bpy,arc_requests=True);groups.append(margins)
        G=h.call("Actual Straight Margins",margins,before_bent=G["bent"],before_flat=G["flat"],before_length=G["length"],
            before_valid=G["valid"],m0=i["m0"],m1=i["m1"],snap=False)
    r=h.call("Actual automatic map",auto,guide=G["bent"],guide_valid=G["valid"],length=G["length"],selected=True,manual=False,snap=False,m0=0.,m1=0.,
        **{k:i[k] for k in ("a","b","mode","custom","alignment","offset","f0","f1")})
    if manual_path:
        paired=z.build_paired_map_field(bpy);fixed=z.build_manual_fixed(bpy,paired);manual=z.build_manual_unsnapped(bpy,fixed);groups.extend((paired,fixed,manual))
        m=h.call("Actual Manual allocation",manual,guide=G["bent"],auto_valid=r["valid"],target_length=r["target_length"],
            a=i["a"],b=i["b"],q=r["q"],r=r["r"],f0=r["f0_out"],f1=r["f1_out"],
            fit=h.compare("Fit disables anchor","EQUAL",i["mode"],0,"INT"),anchor=r["anchor"],width=i["width"],bias=i["bias"])
        state=h.node("Placement and Freeze rows","GeometryNodeMeshLine");h.wire(state,Count=2)
        idx=h.output(h.node("Mapping state index","GeometryNodeInputIndex"),"Index")
        coords=h.switch("Mapping state row","VECTOR",h.compare("Second mapping state row","EQUAL",idx,1,"INT"),
            h.combine("Placement",m["q_out"],m["r_out"],r["anchor"]),h.combine("Freeze",r["f0_out"],r["f1_out"],m["valid"]))
        h.put(h.ins(o,"mapping_state"),h.set_position("Report placement and Freeze",h.output(state,"Mesh"),coords))
        h.put(h.ins(o,"knots"),m["knots"]);h.put(h.ins(o,"guide"),G["bent"])
        r=dict(r,**{k:m[k] for k in ("knots","stations","valid")},q=m["q_out"],r=m["r_out"])
    sec=h.call("Actual section table",sections,guide=G["bent"],guide_valid=G["valid"],mode=i["bend_mode"])
    b=h.node("Actual original island bounds","GeometryNodeBoundBox");h.wire(b,Geometry=i["geo"])
    ax,_,_=h.xyz("Actual lower",h.output(b,"Min"));bx,_,_=h.xyz("Actual upper",h.output(b,"Max"))
    valid=z.and_all(h,"Valid mapping and sections",sec["valid"],r["valid"])
    cuts=h.call("Actual D07 plan",plan,stations=r["stations"],knots=r["knots"],sections=sec["table"],valid_in=valid,
                min_x=ax,max_x=bx,optimize=i["optimize"])
    if island_dispatch:
        islands=z.build_island_slicing(bpy,plan,repeat);groups.append(islands)
        all_islands=h.call("Actual independent original islands",islands,geo=i["geo"],stations=r["stations"],knots=r["knots"],
            sections=sec["table"],valid_in=valid,optimize=i["optimize"])
        sliced=all_islands["cut"];plan_valid=all_islands["valid"]
    else:
        sliced=h.call("Actual ordered FLOAT slicing",repeat,geo=i["geo"],plan=cuts["plan"],plan_valid=cuts["valid"])["cut"]
        plan_valid=cuts["valid"]
    x,_,_=h.xyz("Sliced vertex X",h.output(h.node("Source position","GeometryNodeInputPosition"),"Position"))
    if manual_path:
        mapped=h.call("Forward from the same Manual paired knots",paired,knots=r["knots"],x=x,inverse=False)["value"]
    else:
        mapped=h.call("Actual forward field",affine,x=x,a=i["a"],b=i["b"],q=r["q"],r=r["r"],f0=r["f0_out"],f1=r["f1_out"],center=r["center"],cx=0.,cy=r["anchor"])["value"]
    out=h.call("Actual deformation",deform,geo=sliced,table=sec["table"],valid=plan_valid,s=mapped,angle=i["angle"],depth=i["depth"])
    line=h.node("State point","GeometryNodeMeshLine");h.wire(line,Count=1)
    state=h.set_position("Report validity",h.output(line,"Mesh"),h.combine("Validity",valid,plan_valid,out["deform_valid"]))
    for k,v in (("plan",cuts["plan"]),("sliced",sliced),("mesh",out["mesh"]),("state",state)):h.put(h.ins(o,k),v)
    for g in (seed,bevel,p,delta,pcr,solver,general,special,pair,unified,affine,auto,sections,plan,cut,repeat,deform,*groups,h):g.finish()
    return h


def cut_plan_pipeline():
    h=cut_pipeline_fixture()
    base=dict(a=0.,b=3.,mode=0,custom=3.,alignment=0,offset=0.,f0=0.,f1=0.,
              angle=math.pi/2,profile=.5,segments=8,bend_mode=0,depth=0.,optimize=False)
    trials=[
        {},dict(bend_mode=1,angle=-math.pi/2,depth=.06),dict(profile=1.,segments=4),
        dict(profile=0.,segments=4,bend_mode=1),dict(profile=0.,segments=4,bend_mode=1,optimize=True),
        dict(angle=0.,profile=.5,segments=8,optimize=True),
        dict(mode=2,custom=3.5,alignment=2,offset=.1,f0=.23,f1=.19,bend_mode=1,depth=-.04),
        # An exact coordinate shared by guide/mapping rows strictly inside
        # actual source bounds. The input map uses Design, not Actual here.
        dict(a=.5,b=2.5,mode=0,segments=4),
    ]
    results=[];max_err=0.;fail=[]
    for num,patch in enumerate(trials):
        i=dict(base,**patch);a,b=0.,3.;y0,y1=-.15,.15
        guide=tagged_oracle(round(math.degrees(i["angle"]),10),i["profile"],i["segments"],1.5,1.5,.5,.5)
        X,Y,roles,S,tags,_,_,_,forward,inverse=automatic_oracle(guide,i["a"],i["b"],i["mode"],i["custom"],i["alignment"],i["offset"],i["f0"],i["f1"])
        oracle=deformation_oracle(guide,i["bend_mode"],i["angle"],i["depth"],forward)
        raw=sorted([x for x in X+[inverse(s) for s in S] if a+1e-7<x<b-1e-7])
        expected=[]
        for x in raw:
            if not expected or x-expected[-1]>1e-6:expected.append(x)
        obj=mesh("Uncut original facade "+str(num),[(a,y0,0),(b,y0,0),(b,y1,0),(a,y1,0)],[(0,1,2,3)])
        src=obj.data;uv=src.uv_layers.new(name="Uncut UV")
        mat=bpy.data.materials.new("Uncut material "+str(num));src.materials.append(mat)
        mark=src.attributes.new("UncutParent","INT","FACE");mark.data[0].value=59
        for loop in src.loops:
            x,y,_=src.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((x-a)/(b-a),(y-y0)/(y1-y0))
        state=evaluate(obj,h,"state",**i)["verts"]
        P=evaluate(obj,h,"plan",**i);sliced=evaluate(obj,h,"sliced",**i)
        cutxs=[p[0] for p in P["verts"]]
        row=dict(trial=num,patch=patch,plan=cutxs,expected=expected,state=state)
        try:
            assert state==[(1.,1.,1.)],state
            assert all(a<x<b for x in cutxs) and all(v-u>z.EPS_GUIDE for u,v in zip(cutxs,cutxs[1:])),cutxs
            assert all(abs(p[1])+abs(p[2])==0. for p in P["verts"])
            if not i["optimize"]:assert len(cutxs)==len(expected) and max((abs(x-y) for x,y in zip(cutxs,expected)),default=0.)<2e-5,(cutxs,expected)
            else:
                assert all(any(abs(x-y)<2e-5 for y in expected) for x in cutxs)
                # The reference/mapping endpoints and semantic bend boundaries
                # are not deleted: only untagged subdivisions may disappear.
                for x in X+[inverse(s) for s,t in zip(S,tags) if t]:
                    if a+1e-7<x<b-1e-7:assert any(abs(x-y)<2e-5 for y in cutxs),(x,cutxs)
            if num==7:
                # Both design endpoints coincide with guide endpoints and lie
                # inside the true mesh; one row per coordinate, both role sets.
                for x,role,tag in ((.5,1,1),(2.5,8,8)):
                    j=next(j for j,y in enumerate(cutxs) if abs(x-y)<2e-5)
                    assert P["attrs"]["Z_Bend_MapRole"][j]&role
                    assert P["attrs"]["Z_Bend_Tags"][j]&tag
            columns=[a]+cutxs+[b]
            assert len(sliced["verts"])==2*len(columns) and len(sliced["faces"])==len(columns)-1,(len(sliced["verts"]),len(sliced["faces"]),columns)
            ref=[(x,y,0.) for x in columns for y in (y0,y1)]
            match=[[j for j,p in enumerate(ref) if math.dist(p,q)<=z.EPS_MERGE] for q in sliced["verts"]]
            assert all(len(j)==1 for j in match) and sorted(j[0] for j in match)==list(range(len(ref))),match
            assert all(not(min(sliced["verts"][j][0] for j in f)<x-z.EPS_MERGE and max(sliced["verts"][j][0] for j in f)>x+z.EPS_MERGE)
                for x in cutxs for f in sliced["faces"])
            # D09 applied to actual Boolean result, native attributes unchanged.
            w,wi,wo=z.stage(bpy,"Evaluate cut-to-bend output",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
            w.put(w.ins(wo,"out"),w.call("Full internal scoped path",h,geo=wi["geo"],**i)["mesh"]);w.finish()
            mod=obj.modifiers.new("Cut and deform integration","NODES");mod.node_group=w.tree
            try:
                bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
                m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
                try:
                    assert len(m.vertices)==len(sliced["verts"])
                    assert [tuple(f.vertices) for f in m.polygons]==sliced["faces"]
                    assert [tuple(e.vertices) for e in m.edges]==sliced["edges"]
                    err=max(math.dist(tuple(v.co),oracle(q)) for v,q in zip(m.vertices,sliced["verts"]))
                    assert err<3e-5,err
                    assert all(v.value==59 for v in m.attributes["UncutParent"].data)
                    assert all(m.materials[f.material_index].name==mat.name for f in m.polygons)
                    for loop in m.loops:
                        x,y,_=sliced["verts"][loop.vertex_index]
                        want=((x-a)/(b-a),(y-y0)/(y1-y0))
                        assert math.dist(m.uv_layers["Uncut UV"].data[loop.index].uv,want)<2e-5,(loop.index,want)
                    max_err=max(max_err,err);row.update(status="PASS",vertices=len(m.vertices),faces=len(m.polygons),max_position_error=err)
                finally:ev.to_mesh_clear()
            finally:obj.modifiers.remove(mod)
        except (AssertionError,KeyError,ValueError,StopIteration,IndexError) as exc:
            row.update(status="FAIL",reason=str(exc),sliced_verts=sliced["verts"][:24]);fail.append(row)
        results.append(row);print("ZB_CUT_PIPELINE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    # Optimize may conservatively retain numerically unproven basic stations;
    # a straight fixture below independently verifies actual removal.
    return dict(native_cases=len(results),max_position_error=max_err,cut_counts=[len(r["plan"]) for r in results],
                scope="single original open island, actual auto map/plan/FLOAT/deform")


def cut_plan_contract():
    """Explicit represented tables independently verify dedup, optimization and
    fail-closed near mandatory conflicts, with no dependence on Boolean."""
    plan=z.build_cut_plan(bpy);plan.finish();cases=0
    for optimize,knot_x,knot_s,valid_expected,expected in (
            (False,2.,2.,True,[1.,2.,3.]),
            (True,2.,2.,True,[2.]),
            (False,2.000005,2.000005,False,[]),
            (False,2.,2.01,False,[])):
        h,i,o=z.stage(bpy,"Explicit cut plan contract",(("geo","Unused","GEO"),),(("out","Plan","GEO"),))
        def line(key,n,start,offset):
            l=h.node(key,"GeometryNodeMeshLine");h.wire(l,Count=n,Start_Location=(start,0.,0.),Offset=(offset,0.,0.));return h.output(l,"Mesh")
        station=line("Known five guide stations",5,0.,1.)
        idx=h.output(h.node("Guide point index","GeometryNodeInputIndex"),"Index")
        station=z.store_point(h,"Known X",station,z.MAP_X,"FLOAT",idx)
        station=z.store_point(h,"Known S",station,z.MAP_S,"FLOAT",idx)
        # Keep only the endpoints semantically tagged. Internal guide points
        # have exactly linear position, and constant basis.
        tags=h.switch("Start or no tag","INT",h.compare("At start","EQUAL",idx,0,"INT"),0,3)
        tags=h.switch("End or others","INT",h.compare("At end","EQUAL",idx,4,"INT"),tags,12)
        station=z.store_point(h,"Known guide tags",station,z.GUIDE_TAG,"INT",tags)
        sec=z.store_point(h,"Known section reference",station,z.SECTION_P,"FLOAT_VECTOR",h.combine("Exactly linear P",idx,0.))
        sec=z.store_point(h,"Known section basis",sec,z.SECTION_M,"FLOAT_VECTOR",(0.,1.,0.))
        knots=line("Known three mapping rows",3,0.,2.)
        mid=h.compare("Middle knot","EQUAL",idx,1,"INT")
        xx=h.switch("Middle X","FLOAT",mid,h.math("Ordinary knot X","MULTIPLY",idx,2.),knot_x)
        ss=h.switch("Middle S","FLOAT",mid,h.math("Ordinary knot S","MULTIPLY",idx,2.),knot_s)
        knots=z.store_point(h,"Known knot X",knots,z.MAP_X,"FLOAT",xx)
        knots=z.store_point(h,"Known knot S",knots,z.MAP_S,"FLOAT",ss)
        roles=h.switch("Start middle roles","INT",mid,1,2)
        roles=h.switch("End role","INT",h.compare("Last knot","EQUAL",idx,2,"INT"),roles,8)
        knots=z.store_point(h,"Known knot role",knots,z.MAP_ROLE,"INT",roles)
        r=h.call("Actual D07 plan",plan,stations=station,knots=knots,sections=sec,valid_in=True,min_x=0.,max_x=4.,optimize=optimize)
        state=line("Validity point",1,0.,0.)
        state=h.set_position("Encode validity",state,h.combine("Valid bit",r["valid"],0.))
        join=h.join("Plan plus sentinel state",r["plan"],state)
        h.put(h.ins(o,"out"),join);h.finish()
        obj=mesh("Unused fixture",[(0.,0.,0.)])
        out=evaluate(obj,h,"out")
        # State is 0 or 1, colliding spatially with an ordinary cut. Join
        # order is not assumed; compare the multiset of represented positions.
        want=sorted(expected+[float(valid_expected)])
        actual=sorted(v[0] for v in out["verts"])
        assert actual==want,(optimize,knot_x,knot_s,actual,want)
        cases+=1
    return dict(cases=cases,scope="exact synthetic table roles, strict near-conflict guard and actual optimization")


def finalized_flat_plan_contract():
    """Compare the isolated canonical full guide to the native island planner.
    Boundary-sensitive support clustering is recorded, not silently reconciled.
    """
    base=z.build_cut_plan(bpy);base.finish()
    union=z.build_follow_cut_union(bpy);union.finish()
    follow_plan=z.build_follow_cut_plan(bpy,base,union);follow_plan.finish()
    filt=z.build_finalized_plan_filter(bpy);filt.finish()
    ordinary=z.build_finalized_flat_candidate(bpy,base);ordinary.finish()
    follow=z.build_finalized_flat_candidate(bpy,follow_plan,follow=True);follow.finish()
    cases=0;boundary_witnesses=0
    trials=[
        (False,False,0.,4.,False,[0.,1.,2.,3.,4.],[1.,2.,3.]),
        (False,True,.5,2.5,False,[0.,2.,4.],[2.]),
        (False,False,2.,2.,False,[0.,1.,2.,3.,4.],[]),
        (False,True,-1.,5.,False,[0.,2.,4.],[0.,2.,4.]),
        (True,False,0.,4.,False,[0.,.5,1.,2.,3.,3.25,4.],[.5,1.,2.,3.,3.25]),
        (True,True,.5,3.25,False,[0.,.5,2.,3.25,4.],[2.]),
        (True,False,1.,4.,True,[0.,1.,2.,3.,3.25,4.],[2.,3.,3.25]),
        (False,False,0.,4.,False,[],[]),
    ]
    for j,(has_support,opt,lo,hi,near,expected,interior) in enumerate(trials):
        h,i,o=z.stage(bpy,"Canonical guide fixture "+str(j),(("geo","Unused","GEO"),),
            (("wire","Wire","GEO"),("rows","Rows","GEO"),("local","Local","GEO"),
             ("filtered","Filtered","GEO"),("state","Validity","GEO")))
        def line(key,n,start,step):
            l=h.node(key,"GeometryNodeMeshLine")
            h.wire(l,Count=n,Start_Location=(start,0.,0.),Offset=(step,0.,0.))
            return h.output(l,"Mesh")
        idx=h.output(h.node("Row index","GeometryNodeInputIndex"),"Index")
        stations=line("Known guide positions",5,0.,1.)
        stations=z.store_point(h,"Guide X",stations,z.MAP_X,"FLOAT",idx)
        stations=z.store_point(h,"Guide S",stations,z.MAP_S,"FLOAT",idx)
        tags=h.switch("First tag","INT",h.compare("First","EQUAL",idx,0,"INT"),0,3)
        tags=h.switch("Last tag","INT",h.compare("Last","EQUAL",idx,4,"INT"),tags,12)
        stations=z.store_point(h,"Guide tags",stations,z.GUIDE_TAG,"INT",tags)
        sections=z.store_point(h,"Reference P",stations,z.SECTION_P,"FLOAT_VECTOR",h.combine("Linear P",idx,0.))
        sections=z.store_point(h,"Reference M",sections,z.SECTION_M,"FLOAT_VECTOR",(0.,1.,0.))
        knots=line("Known knots",3,0.,2.)
        twice=h.math("Exact knot coordinate","MULTIPLY",idx,2.)
        knots=z.store_point(h,"Knot X",knots,z.MAP_X,"FLOAT",twice)
        knots=z.store_point(h,"Knot S",knots,z.MAP_S,"FLOAT",twice)
        role=h.switch("Start or center","INT",h.compare("Center","EQUAL",idx,1,"INT"),1,2)
        role=h.switch("Last knot role","INT",h.compare("Last knot","EQUAL",idx,2,"INT"),role,8)
        knots=z.store_point(h,"Knot role",knots,z.MAP_ROLE,"INT",role)
        valid_input=bool(expected)
        values=dict(stations=stations,knots=knots,sections=sections,valid_in=valid_input,optimize=opt)
        if has_support:
            coords=(1.000004 if near else .5,3.25)
            parts=[]
            for n,x in enumerate(coords):
                row=line("Support "+str(n),1,x,0.)
                row=z.store_point(h,"Support X "+str(n),row,z.MAP_X,"FLOAT",x)
                row=z.store_point(h,"Support S "+str(n),row,z.MAP_S,"FLOAT",x)
                row=z.store_point(h,"Support bit "+str(n),row,z.SUPPORT_ROLE,"INT",1<<n)
                parts.append(row)
            values.update(support_rows=h.join("Support rows",*parts),support_valid=True)
        full=h.call("Actual full finalized guide",follow if has_support else ordinary,**values)
        local=h.call("Existing restricted planner",follow_plan if has_support else base,min_x=lo,max_x=hi,**values)
        cut=h.call("Filter full rows",filt,rows=full["rows"],valid_in=full["valid"],min_x=lo,max_x=hi)
        for key,v in (("wire",full["wire"]),("rows",full["rows"]),("local",local["plan"]),("filtered",cut["plan"])):h.put(h.ins(o,key),v)
        state=h.combine("Validity XYZ",full["valid"],local["valid"],cut["valid"])
        h.put(h.ins(o,"state"),h.set_position("Encode valid bits",line("Validity row",1,0.,0.),state))
        h.finish()
        obj=mesh("Canonical guide fixture "+str(j),[(0.,0.,0.)])
        results={key:evaluate(obj,h,key) for key in ("wire","rows","local","filtered","state")}
        W,R,L,F=(results[key] for key in ("wire","rows","local","filtered"))
        assert results["state"]["verts"]==[(float(valid_input),)*3],results["state"]
        if not valid_input:
            assert all(not q["verts"] and not q["faces"] and not q["edges"] for q in (W,R,L,F)),results
            cases+=1
            continue
        def xs(out):return [p[0] for p in out["verts"]]
        assert xs(W)==xs(R)==expected,(j,xs(W),xs(R),expected)
        assert not W["faces"] and {tuple(sorted(e)) for e in W["edges"]}=={(k,k+1) for k in range(len(expected)-1)},W
        keys=[z.MAP_X,z.MAP_S,z.MAP_ROLE,z.GUIDE_TAG]+([z.SUPPORT_ROLE] if has_support else [])
        for k in keys:
            assert W["attrs"][k]==R["attrs"][k],(j,k,W,R)
        assert W["attrs"][z.MAP_X]==W["attrs"][z.MAP_S]==expected,W
        assert W["attrs"][z.MAP_ROLE][0]==1 and W["attrs"][z.MAP_ROLE][-1]==8,W
        assert W["attrs"][z.GUIDE_TAG][0]==3 and W["attrs"][z.GUIDE_TAG][-1]==12,W
        assert xs(F)==interior,(j,xs(F),interior)
        if near:
            # A support just above the bound is coalesced to a base coordinate
            # at the bound in the full-domain union. The old restricted
            # planner instead emits the interior support. Do not route either
            # interpretation until this boundary difference is resolved.
            assert len(L["verts"])==len(F["verts"])+1 and 1.<xs(L)[0]<1.+z.EPS_GUIDE,(L,F)
            assert xs(L)[1:]==xs(F), (L,F)
            boundary_witnesses+=1
        else:
            assert xs(L)==xs(F),(j,xs(L),xs(F))
            for k in keys:
                assert L["attrs"].get(k,[])==F["attrs"].get(k,[]),(j,k,L,F)
        print("ZB_FINALIZED_FLAT_TRIAL "+json.dumps(dict(trial=j,wire=xs(W),filtered=xs(F),legacy=xs(L),boundary_difference=near),allow_nan=False),flush=True)
        cases+=1
    return dict(native_cases=cases,known_boundary_differences=boundary_witnesses,root_routed=False)


def island_pipeline_fixture():
    pipeline=cut_pipeline_fixture(island_dispatch=True)
    select=z.build_selective(bpy);prepare=z.build_prepare(bpy);finish=z.build_finish(bpy)
    fields=(("geo","Geometry","GEO"),("axis","Axis","INT"),("mx","Mirror X","BOOL"),("my","Mirror Y","BOOL"),
        ("mz","Mirror Z","BOOL"),("invert","Invert","BOOL"),("angle","Angle","ANGLE"),("bend_mode","Mode","INT"),
        ("custom","Custom bounds","BOOL"))
    h,i,o=z.stage(bpy,"Original island and Finish pipeline",fields,
        (("sliced","Sliced","GEO"),("selected","Selected restored","GEO"),("result","Joined result","GEO"),("state","State","GEO")))
    attr=h.node("Fixture FACE selection","GeometryNodeInputNamedAttribute",data_type="BOOLEAN");h.wire(attr,Name="ZB_TestSelect")
    split=h.call("Actual Selective",select,geo=i["geo"],mask=h.output(attr,"Attribute"),realize=False)
    prep=h.call("Actual Prepare",prepare,geo=split["selected"],axis=i["axis"],mx=i["mx"],my=i["my"],mz=i["mz"],
        custom=i["custom"],min=(0.,-.25,-.25),max=(3.,.25,.25))
    a,_,_=h.xyz("Effective global minimum",prep["eff_min"]);b,_,_=h.xyz("Effective global maximum",prep["eff_max"])
    r=h.call("Actual multi-island bend",pipeline,geo=prep["geo_out"],a=a,b=b,mode=0,custom=3.,alignment=0,offset=0.,f0=0.,f1=0.,
        angle=i["angle"],profile=.5,segments=8,bend_mode=i["bend_mode"],depth=0.,optimize=False)
    final=h.call("Actual selected finish",finish,geo=r["mesh"],bypass=split["bypass"],has_faces=split["has_faces"],axis=i["axis"],invert=i["invert"])
    for k,v in (("sliced",r["sliced"]),("selected",final["selected"]),("result",final["result"]),("state",r["state"])):h.put(h.ins(o,k),v)
    for g in (select,prepare,finish,h):g.finish()
    return h


def evaluated_layers(obj,child,output,**values):
    h,i,o=z.stage(bpy,"Inspect native layers",(("geo","Geometry","GEO"),),(("out","Geometry","GEO"),))
    h.put(h.ins(o,"out"),h.call("Native stage",child,geo=i["geo"],**values)[output]);h.finish()
    mod=obj.modifiers.new("Native layer test","NODES");mod.node_group=h.tree
    try:
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
        m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            return dict(verts=[tuple(v.co) for v in m.vertices],faces=[tuple(f.vertices) for f in m.polygons],
                edges=[tuple(e.vertices) for e in m.edges],parent=[v.value for v in m.attributes["ZB_TestParent"].data] if "ZB_TestParent" in m.attributes else [],
                temp=([v.value for v in m.attributes["Z_Bend_TestTemporary"].data] if "Z_Bend_TestTemporary" in m.attributes else None),
                names=list(m.attributes.keys()),
                source_ref=([tuple(tuple(m.attributes[z.TRI_SOURCE].data[j].vector) for j in f.loop_indices) for f in m.polygons] if z.TRI_SOURCE in m.attributes else None),
                materials=[m.materials[f.material_index].name for f in m.polygons],
                uv=[tuple(tuple(m.uv_layers["Island UV"].data[j].uv) for j in f.loop_indices) for f in m.polygons])
        finally:ev.to_mesh_clear()
    finally:obj.modifiers.remove(mod)


def components(out):
    """Independent connectivity over the emitted edges (no GN Island Index oracle)."""
    adj=[set() for _ in out["verts"]]
    for a,b in out["edges"]:adj[a].add(b);adj[b].add(a)
    unvisited=set(range(len(adj)));result=[]
    while unvisited:
        pending=[unvisited.pop()];group=set(pending)
        while pending:
            for nxt in adj[pending.pop()]&unvisited:
                unvisited.remove(nxt);group.add(nxt);pending.append(nxt)
        result.append(group)
    return result


def island_pipeline():
    h=island_pipeline_fixture()
    def restore(p,axis):
        x,y,zz=p
        return ((-zz,y,x),(x,-zz,y),(x,y,zz))[axis]
    def cyclic(a,b):return len(a)==len(b) and any(a==b[j:]+b[:j] for j in range(len(b)))
    def topo_rows(out):
        return {k:[f for f,id_ in zip(out["faces"],out["parent"]) if id_==k] for k in set(out["parent"])}
    cases=[
        dict(name="near-coincident islands",axis=2,bits=0,invert=False,angle=90,closed=False),
        dict(name="Y mirrored inverted",axis=1,bits=1,invert=True,angle=-90,closed=False),
        dict(name="X mirrored inverted",axis=0,bits=6,invert=True,angle=90,closed=False),
        dict(name="closed seam trim",axis=2,bits=0,invert=False,angle=90,closed=True),
        dict(name="all False exact bypass",axis=0,bits=7,invert=True,angle=-90,closed=False,off=True),
    ]
    fail=[];maxerr=0.
    guide=tagged_oracle(90,.5,8,1.5,1.5,.5,.5)
    X,_,_,S,_,_,_,_,_,inverse=automatic_oracle(guide,0.,3.,0,3.,0,0.,0.,0.)
    cuts=[]
    for x in sorted(X+[inverse(s) for s in S]):
        if 0.<x<3. and (not cuts or x-cuts[-1]>1e-6):cuts.append(x)
    for num,c in enumerate(cases):
        axis=c["axis"];bits=c["bits"];invert=c["invert"];angle=math.radians(c["angle"])
        mir=tuple(-1 if bits>>j&1 else 1 for j in range(3))
        def source(p):return tuple(a*b for a,b in zip(restore(p,axis),mir))
        V=[];F=[];P=[];selected=[]
        def add(v,f,base,yes=True):
            shift=len(V);V.extend(v)
            for k,face in enumerate(f):
                F.append(tuple(shift+j for j in face));P.append(base+k);selected.append(yes and not c.get("off",False))
        def quad(a,b,z0,base):
            add([(a,-.15,z0),(b,-.15,z0),(b,.15,z0),(a,.15,z0)],[(0,1,2,3)],base)
        if c["closed"]:
            add([(x,y,zz) for x in (0.,3.) for y,zz in ((-.15,-.1),(.15,-.1),(.15,.1),(-.15,.1))],
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],10)
        else:
            quad(0.,3.,0.,10);quad(0.,3.,.5*z.EPS_MERGE,20)
            # Island with zero X span, and another entirely after design bounds.
            add([(1.25,-.1,.5),(1.25,.1,.5),(1.25,.1,.7),(1.25,-.1,.7)],[(0,1,2,3)],30)
            quad(4.,4.5,.3,40)
        # False face shares spatial positions with selected mesh but has distinct topology.
        add([(0.,-.15,0.),(3.,-.15,0.),(3.,-.35,0.),(0.,-.35,0.)],[(0,1,2,3)],90,False)
        # Loose complement must remain unchanged even with Invert/Mirror.
        V.extend([(5.,.5,0.),(5.2,.5,0.),(5.3,.6,0.)])
        obj=mesh(c["name"],[source(p) for p in V],F,[(len(V)-3,len(V)-2)])
        m=obj.data;mask=m.attributes.new("ZB_TestSelect","BOOLEAN","FACE");parent=m.attributes.new("ZB_TestParent","INT","FACE")
        temp=m.attributes.new("Z_Bend_TestTemporary","INT","FACE")
        uv=m.uv_layers.new(name="Island UV")
        # Every original face has separate chart and material; no UV reconstruction in graph.
        uvfun={}
        for f,id_,yes in zip(m.polygons,P,selected):
            mask.data[f.index].value=yes;parent.data[f.index].value=id_;temp.data[f.index].value=500+id_
            mat=bpy.data.materials.new("Island %d parent %d"%(num,id_));m.materials.append(mat);f.material_index=len(m.materials)-1
            # Nondegenerate source planar charts (X + Y or Z; caps use Y/Z).
            pos=[V[j] for j in F[f.index]]
            vary=[j for j in range(3) if max(q[j] for q in pos)>min(q[j] for q in pos)]
            u,v=vary[:2];uvfun[id_]=(u,v)
            for li in f.loop_indices:
                q=V[m.loops[li].vertex_index];uv.data[li].uv=(q[u]+id_*.1,q[v]+id_*.2)
        vals=dict(axis=axis,mx=mir[0]<0,my=mir[1]<0,mz=mir[2]<0,invert=invert,angle=angle,bend_mode=0,custom=True)
        row=dict(trial=num,name=c["name"])
        try:
            result=evaluated_layers(obj,h,"result",**vals)
            if c.get("off"):
                assert result["verts"]==[tuple(v.co) for v in m.vertices] and result["faces"]==[tuple(f.vertices) for f in m.polygons]
                assert result["parent"]==P and result["temp"]==[500+j for j in P]
                assert result["uv"]==[tuple(tuple(uv.data[j].uv) for j in f.loop_indices) for f in m.polygons]
                assert result["edges"]==[tuple(e.vertices) for e in m.edges]
                assert result["materials"]==[m.materials[f.material_index].name for f in m.polygons]
                row.update(status="PASS",exact_bypass=True)
            else:
                state=evaluate(obj,h,"state",**vals)["verts"];row["state"]=state
                assert state==[(1.,1.,1.)],state
                sliced=evaluated_layers(obj,h,"sliced",**vals);restored=evaluated_layers(obj,h,"selected",**vals)
                row.update(sliced_vertices=len(sliced["verts"]),sliced_faces=len(sliced["faces"]),
                           selected_components=len(components(sliced)),result_components=len(components(result)))
                assert len(components(sliced))==(1 if c["closed"] else 4),row
                assert len(components(result))==(4 if c["closed"] else 7),row
                assert not any(n.startswith("Z_Bend_") for n in restored["names"]),restored["names"]
                # Original parent IDs prove that a complete original island was
                # processed once, including no-cut/zero-span tails.
                expect={10:1,11:1,12:len(cuts)+1,13:len(cuts)+1,14:len(cuts)+1,15:len(cuts)+1} if c["closed"] else {10:len(cuts)+1,20:len(cuts)+1,30:1,40:1}
                assert Counter(sliced["parent"])==expect,(Counter(sliced["parent"]),expect)
                if c["closed"]:
                    edge_faces=Counter(tuple(sorted((f[j-1],f[j]))) for f in sliced["faces"] for j in range(len(f)))
                    assert len(sliced["verts"])==4*(len(cuts)+2) and set(edge_faces.values())=={2},(row,edge_faces)
                else:assert len(sliced["verts"])==4*(len(cuts)+2)+8,row
                assert len(restored["verts"])==len(sliced["verts"]) and restored["parent"]==sliced["parent"]
                guide=tagged_oracle(c["angle"],.5,8,1.5,1.5,.5,.5)
                *_,forward,inverse=automatic_oracle(guide,0.,3.,0,3.,0,0.,0.,0.)
                oracle=deformation_oracle(guide,0,angle,0.,forward)
                def target(q):
                    x,y,zz=oracle(q);return restore((-x if invert else x,y,zz),axis)
                err=max(math.dist(p,target(q)) for p,q in zip(restored["verts"],sliced["verts"]))
                assert err<3e-5,err;maxerr=max(maxerr,err)
                for j,(f,id_) in enumerate(zip(sliced["faces"],sliced["parent"])):
                    want=list(reversed(f)) if invert else list(f)
                    assert cyclic(list(restored["faces"][j]),want),(id_,f,restored["faces"][j])
                    u,v=uvfun[id_]
                    for vtx,tex in zip(f,sliced["uv"][j]):
                        q=sliced["verts"][vtx];assert math.dist(tex,(q[u]+id_*.1,q[v]+id_*.2))<3e-5,(id_,q,tex)
                    assert sliced["materials"][j]==restored["materials"][j]=="Island %d parent %d"%(num,id_)
                    # Corner UV follows winding, not numerical loop index.
                    before={k:t for k,t in zip(f,sliced["uv"][j])}
                    assert all(t==before[k] for k,t in zip(restored["faces"][j],restored["uv"][j]))
                fi=result["parent"].index(90);sf=m.polygons[P.index(90)]
                assert result["parent"].count(90)==1
                want=[tuple(m.vertices[k].co) for k in sf.vertices]
                got=[result["verts"][k] for k in result["faces"][fi]]
                assert cyclic(got,want),(got,want)
                assert result["temp"][fi]==590 and all(t==0 for k,t in zip(result["parent"],result["temp"]) if k!=90)
                uv_want=[tuple(uv.data[j].uv) for j in sf.loop_indices]
                assert cyclic(list(result["uv"][fi]),uv_want)
                assert result["materials"][fi]==m.materials[sf.material_index].name
                loose={tuple(m.vertices[j].co) for j in range(len(V)-3,len(V))}
                occupied=set().union(*(set(f) for f in result["faces"]))
                assert {q for j,q in enumerate(result["verts"]) if j not in occupied}==loose
                row.update(status="PASS",max_position_error=err)
        except (AssertionError,KeyError,IndexError,ValueError,TypeError) as exc:
            row.update(status="FAIL",reason=str(exc));fail.append(row)
        print("ZB_ISLAND_PIPELINE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["name"],r["reason"]) for r in fail]
    return dict(native_cases=len(cases),max_position_error=maxerr,scope="multiple original islands, Selective, closed UV seam, Finish")

def manual_fixed_fixture():
    fields=(("geo","Queries","GEO"),("a","Source start","FLOAT"),("b","Source end","FLOAT"),
        ("mode","Length mode","INT"),("custom","Custom length","FLOAT"),("alignment","Alignment","INT"),("offset","Offset","FLOAT"),
        ("f0","Freeze Start","FLOAT"),("f1","Freeze End","FLOAT"),("width","Width","FLOAT"),("bias","Bias","FLOAT"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"))
    h,i,o=z.stage(bpy,"Fixed placement Manual fixture",fields,(("knots","Knots","GEO"),("stations","Stations","GEO"),
        ("guide","Guide","GEO"),("state","State","GEO"),("sample","Roundtrip","GEO")))
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);delta=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,delta);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine);field=z.build_paired_map_field(bpy);fixed=z.build_manual_fixed(bpy,field);manual=z.build_manual_unsnapped(bpy,fixed)
    G=h.call("Actual guide",unified,l0=1.5,l1=1.5,s0=.5,s1=.5,angle=i["angle"],profile=i["profile"],segments=8)
    pre=h.call("Preliminary auto placement",auto,guide=G["bent"],guide_valid=G["valid"],length=G["length"],selected=True,
        manual=False,snap=False,m0=0.,m1=0.,**{k:i[k] for k in ("a","b","mode","custom","alignment","offset","f0","f1")})
    r=h.call("Actual Manual preserved allocation",manual,guide=G["bent"],auto_valid=pre["valid"],target_length=pre["target_length"],
        a=i["a"],b=i["b"],q=pre["q"],r=pre["r"],f0=pre["f0_out"],f1=pre["f1_out"],fit=h.compare("Fit","EQUAL",i["mode"],0,"INT"),
        anchor=pre["anchor"],width=i["width"],bias=i["bias"])
    for k in ("knots","stations"):h.put(h.ins(o,k),r[k])
    h.put(h.ins(o,"guide"),G["bent"])
    line=h.node("State triple","GeometryNodeMeshLine");h.wire(line,Count=3)
    idx=h.output(h.node("State index","GeometryNodeInputIndex"),"Index")
    row0=h.combine("Flags",r["valid"],r["supported"],r["width_ok"])
    row1=h.combine("Placement",r["q_out"],r["r_out"],pre["anchor"])
    row2=h.combine("Freeze and auto status",pre["f0_out"],pre["f1_out"],pre["valid"])
    pos=h.switch("Third state","VECTOR",h.compare("Third row","EQUAL",idx,2,"INT"),
        h.switch("Second state","VECTOR",h.compare("Second row","EQUAL",idx,1,"INT"),row0,row1),row2)
    h.put(h.ins(o,"state"),h.set_position("State positions",h.output(line,"Mesh"),pos))
    x,_,_=h.xyz("Source queries",h.output(h.node("Query positions","GeometryNodeInputPosition"),"Position"))
    y=h.call("Forward paired field",field,knots=r["knots"],x=x,inverse=False)["value"]
    back=h.call("Inverse same table",field,knots=r["knots"],x=y,inverse=True)["value"]
    h.put(h.ins(o,"sample"),h.set_position("Mapped query triples",i["geo"],h.combine("X S X",x,y,back)))
    for g in (seed,bevel,p,delta,pcr,solver,general,special,pair,unified,affine,auto,field,fixed,manual,h):g.finish()
    return h


def fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,width,bias):
    """Independent interval overlap and cumulative allocation, no graph helpers."""
    L=q+f0;R=r-f1;S=b-a-f0-f1
    blocks=[(L,min(A,R)),(max(A,L),min(B,R)),(max(B,L),R)]
    t=[max(0.,v-u) for u,v in blocks]
    e=max(0.,min(B,r)-max(A,q))-t[1]
    n=S*t[1]/(R-L) if R>L else 0.
    w=0. if t[1]==0 else S if t[0]+t[2]==0 else n+width/100*(n+e)
    if t[0]+t[2]==0:x=0.
    else:
        alpha=t[0]/(t[0]+t[2])
        beta=alpha*(1-bias) if bias>=0 else alpha+(1-alpha)*(-bias)
        x=(S-w)*beta if t[0] and t[2] else (S-w if t[0] else 0.)
    W=[x,w,S-w-x]
    X=[a];Y=[q]
    def add(u,v):
        X.append(X[-1]+u);Y.append(Y[-1]+v)
    if f0 and S>0:add(f0,f0)
    for u,v in zip(W,t):
        if v:
            assert u>0,(W,t)
            add(u,v)
    if f1 and S>0:add(f1,f1)
    if S==0 and R==L:
        if f0 and f1:add(f0,f0)
        X.append(b);Y.append(r)
    X[-1]=b;Y[-1]=r
    def map_(x,P,Q):
        if x<=P[0]:return Q[0]+x-P[0]
        if x>=P[-1]:return Q[-1]+x-P[-1]
        j=next(j for j in range(len(P)-1) if P[j]<=x<=P[j+1])
        return Q[j]+(Q[j+1]-Q[j])*(x-P[j])/(P[j+1]-P[j])
    return X,Y,lambda x:map_(x,X,Y),lambda s:map_(s,Y,X)


def manual_fixed():
    h=manual_fixed_fixture()
    base=dict(a=0.,b=3.,mode=0,custom=3.,alignment=0,offset=0.,f0=0.,f1=0.,width=30.,bias=.25,angle=math.pi/2,profile=.5)
    trials=[({},True),(dict(width=-40.,bias=-.6),True),(dict(width=0.,bias=0.),True),
        (dict(f0=.25,f1=.3,width=20.,bias=-.2),True),(dict(f0=1.2,f1=.15,width=-20.,bias=.15),True),
        (dict(a=1.,b=4.,mode=1,alignment=0,offset=0.,width=25.,bias=-.25),True),
        (dict(a=-4.,b=-1.,mode=2,custom=2.5,alignment=4,offset=0.,width=-20.,bias=.3),True),
        (dict(a=-1.,b=2.,mode=1,alignment=2,width=25.,bias=.2),False),
        (dict(width=-100.,bias=0.),False),(dict(width=500.,bias=0.),False),
        (dict(bias=1.,width=0.),False),(dict(bias=-1.,width=0.),False),
        (dict(angle=0.,width=0.,bias=.3),True),
        (dict(a=-1.5,b=1.5,mode=1,alignment=2,profile=1.,width=25.,bias=0.),True),
        (dict(a=-1.5,b=3.5,mode=1,alignment=2,profile=1.,width=0.,bias=.5),True),
        (dict(a=-3.5,b=1.5,mode=2,custom=5.,alignment=2,profile=1.,width=0.,bias=-.5),True),
        (dict(a=-1.75,b=3.25,mode=1,alignment=2,profile=1.,width=100.,bias=.5),True),
        (dict(a=-3.625,b=1.375,mode=2,custom=5.,alignment=2,profile=1.,width=-50.,bias=-.5),True),
        (dict(a=-4.5,b=.5,mode=1,alignment=2,profile=1.,width=100.,bias=.5),True),
        (dict(a=-.5,b=4.5,mode=2,custom=5.,alignment=2,profile=1.,width=100.,bias=-.5),True),
        (dict(a=-2.,b=4.,mode=1,alignment=2,profile=1.,f0=.5,f1=.5,width=0.,bias=.5),True),
        (dict(a=-2.25,b=3.75,mode=2,custom=6.,alignment=2,profile=1.,f0=.5,f1=.5,width=100.,bias=.5),True),
        (dict(a=-4.5,b=1.5,mode=1,alignment=2,offset=-.25,profile=1.,f0=.25,f1=.75,width=100.,bias=.5),True),
        (dict(a=-.875,b=5.125,mode=2,custom=6.,alignment=2,offset=.25,profile=1.,f0=.25,f1=.75,width=100.,bias=-.5),True)]
    fail=[];maxerr=0.;defined=0;blocked=0
    for num,(patch,expected) in enumerate(trials):
        v=dict(base,**patch);a,b=v["a"],v["b"]
        obj=mesh("Manual fixture "+str(num),[(x,0.,0.) for x in sorted(set([0.,a-1.,b+1.]+[a+(b-a)*j/32 for j in range(33)]))])
        state=evaluate(obj,h,"state",**v)["verts"];K=evaluate(obj,h,"knots",**v);M=evaluate(obj,h,"stations",**v)
        row=dict(trial=num,patch=patch,expected_defined=expected,state=state)
        try:
            assert (state[0][0]==1.)==expected,state
            if not expected:
                assert not K["verts"] and not M["verts"],(K,M);blocked+=1
            else:
                G=evaluate(obj,h,"guide",**v);q,r,anchor=state[1];f0,f1,_=state[2]
                if num in (14,15,16,17):assert (q,r,anchor)==(-1.,4.,1.5),state
                if num==18:assert (q,r,anchor)==(-3.25,1.75,1.5),state
                if num==19:assert (q,r,anchor)==(1.25,6.25,1.5),state
                if num in (20,21):assert (q,r,anchor,f0,f1)==(-1.5,4.5,1.5,.5,.5),state
                if num==22:assert (q,r,anchor,f0,f1)==(-3.75,2.25,1.25,.25,.75),state
                if num==23:assert (q,r,anchor,f0,f1)==(1.25,7.25,1.75,.25,.75),state
                S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"]
                A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,v["width"],v["bias"])
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(xx)==len(X) and len(yy)==len(Y),(xx,yy,X,Y)
                assert all(x<y for x,y in zip(xx,xx[1:])) and all(x<y for x,y in zip(yy,yy[1:]))
                err=max(abs(x-y) for x,y in zip(xx+yy,X+Y))
                assert err<3e-6,(xx,yy,X,Y)
                assert M["attrs"]["Z_Bend_S"]==S and M["attrs"]["Z_Bend_Tags"]==tags
                assert max(abs(x-inverse(s)) for x,s in zip(M["attrs"]["Z_Bend_X"],S))<3e-6
                for x,y,back in evaluate(obj,h,"sample",**v)["verts"]:
                    assert abs(y-forward(x))<4e-6 and abs(back-x)<4e-6,(x,y,back,forward(x))
                    if x==0. and v["mode"]!=0:assert y==anchor,(y,anchor)
                    err=max(err,abs(y-forward(x)),abs(back-x))
                maxerr=max(maxerr,err);defined+=1;row.update(knots=len(xx),max_error=err)
            row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,ValueError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),knots=K);fail.append(row)
        print("ZB_MANUAL_FIXED_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(f["trial"],f["reason"]) for f in fail]
    return dict(native_cases=len(trials),defined=defined,expected_scope_or_allocation_blocks=blocked,max_error=maxerr)



def manual_cut_pipeline():
    """Actual Manual -> immutable stations -> D07 -> per-island FLOAT -> D09."""
    h=cut_pipeline_fixture(island_dispatch=True,manual_path=True)
    auto=cut_pipeline_fixture()
    base=dict(a=0.,b=3.,mode=0,custom=3.,alignment=0,offset=0.,f0=0.,f1=0.,
        angle=math.pi/2,profile=.5,segments=8,bend_mode=0,depth=0.,optimize=False,
        width=30.,bias=.25,m0=0.,m1=0.)
    trials=[
        ("manual closed trim",{},True,True),
        ("narrow uniform negative",dict(width=-40.,bias=-.6,bend_mode=1,angle=-math.pi/2,depth=.04),False,True),
        ("protected bend",dict(f0=1.2,f1=.15,width=-20.,bias=.15),False,True),
        ("margins",dict(m0=.1,m1=.12,width=20.,bias=-.2),False,True),
        ("protected interior origin",dict(a=-.125,b=2.875,mode=1,alignment=0,offset=0.,f0=.25,f1=.125,width=20.,bias=.1),False,True),
        ("neutral manual",dict(width=0.,bias=0.),False,True),
        ("interior anchor at q_auto",dict(a=-1.5,b=1.5,mode=1,alignment=2,profile=1.,width=25.,bias=0.),False,True),
        ("unresolved allocation",dict(width=-100.,bias=0.),False,False),
    ]
    fail=[];maxerr=0.;defined=0;blocked=0
    for num,(name,patch,closed,want_valid) in enumerate(trials):
        i=dict(base,**patch);a,b=i["a"],i["b"];y0,y1=-.15,.15
        if closed:
            V=[(x,y,zz) for x in (a,b) for y,zz in ((y0,-.1),(y1,-.1),(y1,.1),(y0,.1))]
            F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        else:
            V=[(a,y0,0.),(b,y0,0.),(b,y1,0.),(a,y1,0.)];F=[(0,1,2,3)]
        obj=mesh(name,V,F);src=obj.data
        parent=src.attributes.new("ZB_TestParent","INT","FACE");uv=src.uv_layers.new(name="Island UV");uvfun=[]
        for f in src.polygons:
            n=f.index;parent.data[n].value=n+1
            mat=bpy.data.materials.new("Manual material %d %d"%(num,n));src.materials.append(mat);f.material_index=n
            dims=[j for j in range(3) if max(V[k][j] for k in f.vertices)>min(V[k][j] for k in f.vertices)]
            u,v=dims[:2];uvfun.append((u,v))
            for j in f.loop_indices:
                P=V[src.loops[j].vertex_index];uv.data[j].uv=(P[u]+n*.1,P[v]+n*.2)
        state=evaluate(obj,h,"state",**i)["verts"]
        mapping=evaluate(obj,h,"mapping_state",**i)["verts"]
        K=evaluate(obj,h,"knots",**i);P=evaluate(obj,h,"plan",**i);sliced=evaluated_layers(obj,h,"sliced",**i)
        row=dict(trial=num,name=name,patch=patch,state=state,mapping=mapping,plan=[v[0] for v in P["verts"]])
        try:
            if not want_valid:
                assert state==[(0.,0.,0.)],state
                assert not K["verts"] and not P["verts"] and not sliced["verts"] and not evaluate(obj,h,"mesh",**i)["verts"]
                blocked+=1
            else:
                assert state==[(1.,1.,1.)],state
                G=evaluate(obj,h,"guide",**i);S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"]
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                q,r,H=mapping[0];f0,f1,mv=mapping[1];assert mv==1.
                A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,i["width"],i["bias"])
                assert len(K["attrs"]["Z_Bend_X"])==len(X) and len(K["attrs"]["Z_Bend_S"])==len(Y),(K,X,Y)
                assert max(abs(x-y) for x,y in zip(K["attrs"]["Z_Bend_X"]+K["attrs"]["Z_Bend_S"],X+Y))<4e-6
                if i["mode"]!=0:assert abs(forward(0.)-H)<4e-6
                raw=sorted([x for x in X+[inverse(s) for s in S] if a+1e-7<x<b-1e-7]);want=[]
                for x in raw:
                    if not want or x-want[-1]>1e-6:want.append(x)
                cutxs=row["plan"];row["expected"]=want
                assert len(cutxs)==len(want) and max((abs(x-y) for x,y in zip(cutxs,want)),default=0.)<4e-6,(cutxs,want)
                assert all(y-x>z.EPS_GUIDE for x,y in zip(cutxs,cutxs[1:]))
                # Each bend class boundary emitted once and retains both roles.
                for x,s,role in zip(K["attrs"]["Z_Bend_X"],K["attrs"]["Z_Bend_S"],K["attrs"]["Z_Bend_MapRole"]):
                    if role in (16,32) and a+1e-7<x<b-1e-7:
                        j=next(j for j,v in enumerate(cutxs) if abs(v-x)<1e-7)
                        assert P["attrs"]["Z_Bend_MapRole"][j]&role
                        assert P["attrs"]["Z_Bend_Tags"][j]&(2 if role==16 else 4)
                columns=[a]+cutxs+[b]
                assert len(sliced["verts"])==(4 if closed else 2)*len(columns),len(sliced["verts"])
                assert len(sliced["faces"])==(4*(len(columns)-1)+2 if closed else len(columns)-1)
                assert len(components(sliced))==1
                for x in cutxs:
                    assert all(not(min(sliced["verts"][j][0] for j in f)<x-z.EPS_MERGE and max(sliced["verts"][j][0] for j in f)>x+z.EPS_MERGE) for f in sliced["faces"])
                if closed:
                    edges=Counter(tuple(sorted((f[j-1],f[j]))) for f in sliced["faces"] for j in range(len(f)))
                    assert set(edges.values())=={2},dict(edge_incidence=dict(Counter(edges.values())),nonmanifold=[(e,n) for e,n in edges.items() if n!=2])
                result=evaluated_layers(obj,h,"mesh",**i)
                # Two independent FLOAT evaluations may permute edge indices.
                # Keep exact vertex-index connectivity including multiplicity;
                # face winding/order, UV loops, parents remain strict.
                e0=Counter(tuple(sorted(e)) for e in sliced["edges"])
                e1=Counter(tuple(sorted(e)) for e in result["edges"])
                assert result["faces"]==sliced["faces"] and e0==e1,dict(result_faces=result["faces"],sliced_faces=sliced["faces"],result_edges=result["edges"],sliced_edges=sliced["edges"])
                row["edge_order_changed"]=result["edges"]!=sliced["edges"]
                assert result["parent"]==sliced["parent"] and result["materials"]==sliced["materials"] and result["uv"]==sliced["uv"],dict(parent_equal=result["parent"]==sliced["parent"],material_equal=result["materials"]==sliced["materials"],uv_equal=result["uv"]==sliced["uv"])
                oracle=deformation_oracle(guide,i["bend_mode"],i["angle"],i["depth"],forward)
                err=max(math.dist(p,oracle(q)) for p,q in zip(result["verts"],sliced["verts"]))
                assert err<3e-5,err
                for idx,(f,id_) in enumerate(zip(result["faces"],result["parent"])):
                    n=id_-1;u,v=uvfun[n]
                    assert result["materials"][idx]=="Manual material %d %d"%(num,n)
                    for j,t in zip(f,result["uv"][idx]):
                        p=sliced["verts"][j];assert math.dist(t,(p[u]+n*.1,p[v]+n*.2))<2e-5,(n,p,t)
                if name=="neutral manual":
                    ai={k:v for k,v in i.items() if k not in ("width","bias","m0","m1")}
                    ref=evaluate(obj,auto,"mesh",**ai);refplan=evaluate(obj,auto,"plan",**ai)
                    assert len(ref["verts"])==len(result["verts"]) and len(ref["faces"])==len(result["faces"])
                    assert len(refplan["verts"])==len(cutxs)
                    assert max(math.dist(p,q) for p,q in zip(refplan["verts"],P["verts"]))<2e-6
                    assert max(min(math.dist(p,q) for q in ref["verts"]) for p in result["verts"])<3e-6
                maxerr=max(maxerr,err);defined+=1;row.update(vertices=len(result["verts"]),faces=len(result["faces"]),max_position_error=err)
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),trace=traceback.format_exc(limit=4),knots=K["attrs"],sliced_vertices=len(sliced["verts"]),sliced_faces=len(sliced["faces"]));fail.append(row)
        print("ZB_MANUAL_PIPELINE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(v["name"],v["reason"]) for v in fail]
    return dict(native_cases=len(trials),defined=defined,expected_blocked=blocked,max_position_error=maxerr)



def snapped_margin_oracle(before,m0,m1,rule):
    """Independent exhaustive ranking over the actual binary32 station list.
    Each test metric emulates represented scalar arithmetic (exact tier
    equality), not the provisional global tolerance-band policy.
    """
    from struct import pack,unpack
    f=lambda x:unpack("f",pack("f",x))[0]
    from itertools import product
    s=before["attrs"]["Z_Bend_S"];tags=before["attrs"]["Z_Bend_Tags"]
    ai=next(j for j,t in enumerate(tags) if t&2);bi=next(j for j,t in enumerate(tags) if t&4)
    A,B,L=s[ai],s[bi],s[-1];stations=s[ai:bi+1]
    cap=max(0.,f(f(B-A)-f(.02)))
    raw=f(m0),f(m1)
    if all(raw):
        norm=[f(v/max(raw)) for v in raw]
        unit=f(cap/f(sum(norm)))
        a,b=tuple(f(v*unit) for v in norm) if max(raw)>unit else raw
    else:a,b=raw
    a,b=min(a,f(B-A)),min(b,f(B-A))
    symmetric=all(f(u-A)==f(B-v) for u,v in zip(stations,reversed(stations)))
    both=bool(raw[0] and raw[1]);sym=both and a==b and symmetric
    candidates=[]
    for U,V in product(stations,stations):
        x,y=f(U-A),f(B-V);total=f(x+y)
        if (not raw[0] and x!=0) or (not raw[1] and y!=0):continue
        if U>V:continue
        violation=sum(int(bool(active) and ((value>req and rule==0) or (value<req and rule==2)))
            for active,value,req in zip(raw,(x,y),(a,b)))
        e0,e1=abs(f(x-a)),abs(f(y-b))
        long=f(L-B);e_long=(e0 if A>long else e1 if long>A else 0.) if both else 0.
        prop=0.
        if both:
            reqsum=f(a+b)
            if total==0 and reqsum>0:prop=2.
            else:prop=abs(f((f(x/total) if total else 0.)-(f(a/reqsum) if reqsum else 0.)))
        rank=(violation,int(sym and x!=y),f(e0+e1),e_long,prop,total,x)
        candidates.append((rank,U,V,x,y))
    assert candidates
    return min(candidates),symmetric,(a,b),len(candidates)


def snapped_margins():
    h=straight_margin_fixture(snap_candidate=True);obj=mesh("Snap margin fixture",[(0.,0.,0.)])
    base=dict(m0=.21,m1=.24,snap_m=True,rule=1,l0=1.5,l1=1.5,s0=.5,s1=.5,
        angle=math.pi/2,profile=1.,segments=4,mode=0,alignment=2,f0=0.,f1=0.)
    patches=[
        {},dict(rule=0),dict(rule=2),dict(m0=.49,m1=.49,rule=2), # one direction violation
        dict(m0=.49,m1=.49,rule=1),dict(m0=.38,m1=.38,rule=1),
        dict(m0=.125,m1=0.,rule=1),dict(m0=.125,m1=0.,rule=0),dict(m0=.125,m1=0.,rule=2),
        dict(m0=0.,m1=.125,rule=1),dict(m0=.95,m1=0.,rule=2),
        dict(m0=100.,m1=100.,rule=2),dict(m0=.2,m1=.1,profile=.5,segments=8),
        dict(m0=.2,m1=.2,profile=.5,segments=8),dict(m0=.2,m1=.1,profile=-.5,angle=-math.pi/2,s0=.3,s1=.8,segments=5),
        dict(m0=.1,m1=.2,l0=2.,l1=1.5),dict(m0=.1,m1=.2,l0=1.5,l1=2.),
        dict(segments=1,profile=0.,m0=.2,m1=.3,rule=2),
        dict(angle=0.,m0=.2,m1=.2),dict(s0=.001,s1=.001,m0=.2,m1=.2,rule=2),
        dict(m0=.25,m1=.25,mode=2,alignment=3,f0=.2,f1=.35),dict(m0=0.,m1=0.),
    ]
    fail=[];maxerr=0.;partial=0;zero=0
    for num,patch in enumerate(patches):
        i=dict(base,**patch)
        before=evaluate(obj,h,"before",**i);state=evaluate(obj,h,"state",**i)["verts"];snap=evaluate(obj,h,"snap_state",**i)["verts"]
        after=evaluate(obj,h,"after",**i);flat=evaluate(obj,h,"flat",**i)
        row=dict(trial=num,patch=patch,state=state,snap=snap)
        try:
            assert before["verts"] and state[0]==(1.,1.,1.) and state[2][0]==1.,(before,state)
            (rank,U,V,d0,d1),sym,clamped,count=snapped_margin_oracle(before,i["m0"],i["m1"],i["rule"])
            row.update(expected_distances=[d0,d1],expected_boundaries=[U,V],clamped=clamped,candidate_count=count,rank=rank)
            assert state[1][:2]==(d0,d1),(state,rank)
            assert snap==[(float(bool(clamped[0] or clamped[1])),float(rank[0]),float(sym))],(snap,rank,sym)
            S=after["attrs"]["Z_Bend_S"];T=after["attrs"]["Z_Bend_Tags"]
            A=next(s for s,t in zip(S,T) if t&2);B=next(s for s,t in zip(S,T) if t&4)
            assert (A,B)==(U,V),(A,B,U,V)
            if d0 or d1:
                P,ss,tt,_,_=margin_oracle(before,d0,d1,(d0,d1),exact_boundaries=(U,V))
                assert B>=A and S==ss and T==tt,(S,ss,T,tt)
                err=max(abs(complex(p[0],p[1])-q) for p,q in zip(after["verts"],P))
                assert err<2e-5,err;maxerr=max(maxerr,err)
                for old_p,old_s in zip(before["verts"],before["attrs"]["Z_Bend_S"]):
                    if U<old_s<V:assert after["verts"][S.index(old_s)]==old_p
            else:
                zero+=1;assert before==after
            assert flat["attrs"]==after["attrs"]
            M=evaluate(obj,h,"mapped",**i);assert M["attrs"]["Z_Bend_S"]==S and M["attrs"]["Z_Bend_Tags"]==T
            assert all(y>x for x,y in zip(S,S[1:]))
            if rank[0]==1 and i["m0"] and i["m1"]:partial+=1
            row.update(status="PASS",stations=len(S))
        except (AssertionError,KeyError,IndexError,ValueError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),before=before,after=after);fail.append(row)
        print("ZB_SNAP_MARGIN_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(f["trial"],f["reason"]) for f in fail]
    assert partial>0 and zero>0,(partial,zero)
    # Q139: compare the public endpoint-distance group to the independently
    # tested internal conversion metric on the same actual represented guide.
    endpoint=straight_margin_fixture(snap_candidate=True,endpoint_requests=True)
    from struct import pack,unpack
    f32=lambda x:unpack("f",pack("f",x))[0]
    endpoint_base=dict(base,l0=1.5,l1=2.,m0=0.,m1=0.)
    base_guide=evaluate(obj,endpoint,"before",**endpoint_base)
    S=base_guide["attrs"]["Z_Bend_S"];T=base_guide["attrs"]["Z_Bend_Tags"]
    A=next(s for s,t in zip(S,T) if t&2);B=next(s for s,t in zip(S,T) if t&4)
    H0,H1=A,f32(S[-1]-B)
    endpoint_trials=[
        (0.,0.,False,1),(.5*H0,.5*H1,False,1),
        (H0,H1,True,2),(.5*H0,.5*H1,True,2),
        (H0+.125,0.,False,1),(0.,H1+.125,False,1),
        (H0+.125,H1+.25,False,1),(H0+.25,.5*H1,True,2),
        (.5*H0,H1+.25,True,2),(H0+.22,H1+.24,True,0),
        (H0+.22,H1+.24,True,1),(H0+.22,H1+.24,True,2),
        (H0+10.,H1+20.,False,1),(H0+10.,H1+20.,True,2),
    ]
    for x,y,snap_enabled,rule in endpoint_trials:
        x,y=f32(x),f32(y)
        req=dict(endpoint_base,m0=x,m1=y,snap_m=snap_enabled,rule=rule)
        if x and y:
            ratios=[f32(n/max(x,y)) for n in (x,y)];unit=f32(f32(base_guide["attrs"]["Z_Bend_S"][-1]-f32(.02))/f32(sum(ratios)))
            nx,ny=(f32(n*unit) for n in ratios) if max(x,y)>unit else (x,y)
        else:nx,ny=x,y
        d0,d1=max(0.,f32(nx-H0)),max(0.,f32(ny-H1))
        reference=dict(req,m0=d0,m1=d1)
        before=evaluate(obj,endpoint,"before",**req)
        after=evaluate(obj,endpoint,"after",**req)
        assert before==base_guide
        assert after==evaluate(obj,h,"after",**reference),(req,d0,d1)
        for out in ("state","snap_state","flat","mapping","mapped"):
            assert evaluate(obj,endpoint,out,**req)==evaluate(obj,h,out,**reference),(out,req,d0,d1)
        if not(d0 or d1):assert after==before,req
        stations=after["attrs"]["Z_Bend_S"];tags=after["attrs"]["Z_Bend_Tags"]
        start=next(s for s,t in zip(stations,tags) if t&2)
        end=next(s for s,t in zip(stations,tags) if t&4)
        assert start>=H0 and f32(stations[-1]-end)>=H1-2e-6,req
        assert end>=start,req
        if not snap_enabled and d0+d1<=B-A-.02:
            assert abs(start-max(H0,nx))<2e-6 and abs(stations[-1]-end-max(H1,ny))<2e-6,req
    return dict(native_cases=len(patches)+len(endpoint_trials),endpoint_distance_cases=len(endpoint_trials),partial_direction_cases=partial,unchanged_cases=zero,max_position_error=maxerr,
        scope="finite exact represented station rank; near-symmetry and tolerance bands remain open")



def fit_snap_fixture(*, integrated=False, exterior=False, extended=False, witness=False, follow=False, planar=False):
    fields=(("geo","Query geometry","GEO"),("a","Source start","FLOAT"),("b","Source end","FLOAT"),
        ("mode","Length mode","INT"),("f0","Freeze start","FLOAT"),("f1","Freeze end","FLOAT"),
        ("snap","Freeze Snap","BOOL"),("rule","Snap rule","INT"),("manual","Manual Mapping","BOOL"),
        ("width","Bend width","FLOAT"),("bias","Bias","FLOAT"),("m0","Margin start","FLOAT"),("m1","Margin end","FLOAT"),
        ("snap_m","Snap Straights","BOOL"),("l0","Before","FLOAT"),("l1","After","FLOAT"),
        ("angle","Angle","ANGLE"),("profile","Profile","FLOAT"))
    outputs=(("before","Before guide","GEO"),("guide","After guide","GEO"),("knots","Knots","GEO"),
        ("stations","Stations","GEO"),("state","State","GEO"),("sample","Roundtrip","GEO"))
    if exterior:
        fields+=(("custom","Custom length","FLOAT"),("alignment","Alignment","INT"),("offset","Offset","FLOAT"))
        outputs+=(("placement","Placement","GEO"),)
        if extended:outputs+=(("extension","Extension flags","GEO"),)
        if witness:outputs+=(("witness","Global rank witness","GEO"),)
    if integrated:
        fields+=(("bend_mode","Bend mode","INT"),("depth","Curve Depth","FLOAT"),("optimize","Optimize Cuts","BOOL"),("segments","Segments","INT"))
        outputs+=(("mesh","Deformed selected mesh","GEO"),("sliced","Sliced","GEO"),("plan","Plan","GEO"),("pipeline_state","Pipeline validity","GEO"))
    if follow:
        assert integrated
        fields+=(("start","Support start","BOOL"),("end","Support end","BOOL"),("g0","Start gap","FLOAT"),("g1","End gap","FLOAT"))
        outputs+=(("support_rows","Support rows","GEO"),("support_state","Support diagnostics","GEO"))
    if planar:
        assert follow
        fields+=(("placement","Support placement","INT"),)
        outputs+=(("planes","Planar planes","GEO"),)
    h,i,o=z.stage(bpy,"Fit joint snap manual fixture",fields,outputs)
    seed=z.build_seed(bpy);bevel=z.build_bent_guide(bpy);p=z.build_profile_field(bpy);d=z.build_profile_delta(bpy);pcr=z.build_pcr(bpy)
    solver=z.build_equal_chord(bpy,p,pcr,d);general=z.build_general_guide(bpy,seed,bevel,p,solver)
    special=z.build_special_guide(bpy,seed,bevel);pair=z.build_station_pair(bpy);unified=z.build_guide_pair_candidate(bpy,general,special,pair)
    G=h.call("Actual original guide",unified,l0=i["l0"],l1=i["l1"],s0=.5,s1=.5,angle=i["angle"],profile=i["profile"],segments=i["segments"] if integrated else 4)
    snapm=z.build_snap_straights(bpy);mg=z.build_straight_margins(bpy,snapm,arc_requests=True)
    M=h.call("Actual margins before Freeze",mg,before_bent=G["bent"],before_flat=G["flat"],before_length=G["length"],before_valid=G["valid"],
        m0=i["m0"],m1=i["m1"],snap=i["snap_m"],rule=i["rule"])
    affine=z.build_affine_map_field(bpy);auto=z.build_auto_mapping(bpy,affine)
    field=z.build_paired_map_field(bpy);manual=z.build_manual_fixed(bpy,field)
    rank=z.build_snap_straights(bpy,freeze_fit=True,exterior=exterior)
    joint=z.build_exterior_snap_manual(bpy,auto,rank,manual,field,extended=extended,witness=witness) if exterior else z.build_fit_snap_manual(bpy,auto,rank,manual)
    keys=("a","b","mode","f0","f1","snap","rule","manual","width","bias")+(("custom","alignment","offset") if exterior else ())
    R=h.call("Actual joint stage",joint,guide=M["bent"],guide_valid=M["valid"],length=M["length"],selected=True,
        **{k:i[k] for k in keys})
    if exterior:
        pl=h.node("Placement row","GeometryNodeMeshLine");h.wire(pl,Count=1)
        h.put(h.ins(o,"placement"),h.set_position("Occupied endpoints and anchor",h.output(pl,"Mesh"),h.combine("Placement",R["q"],R["r"],R["anchor"])))
        if extended:
            flags=h.node("Extension diagnostic row","GeometryNodeMeshLine");h.wire(flags,Count=1)
            h.put(h.ins(o,"extension"),h.set_position("Extension flags",h.output(flags,"Mesh"),h.combine("Flags",R["unsnapped"],R["neutral_interior"],R["valid"])))
        if witness:
            flags=h.node("Witness row","GeometryNodeMeshLine");h.wire(flags,Count=1)
            h.put(h.ins(o,"witness"),h.set_position("Witness flag",h.output(flags,"Mesh"),h.combine("Witness",R["witness"],R["valid"],R["supported"])))
    for k,x in (("before",G["bent"]),("guide",M["bent"]),("knots",R["knots"]),("stations",R["stations"])):
        h.put(h.ins(o,k),x)
    line=h.node("State rows","GeometryNodeMeshLine");h.wire(line,Count=4)
    index=h.output(h.node("State index","GeometryNodeInputIndex"),"Index")
    rows=[h.combine("Validity",R["valid"],R["supported"],R["found"]),
          h.combine("Freeze distances",R["f0_out"],R["f1_out"],R["violations"]),
          h.combine("Chosen actual boundaries",R["u"],R["v"],R["sym_grid"]),
          h.combine("Representation and allocation",R["represented"],R["width_ok"],M["valid"])]
    P=rows[0]
    for j,row in enumerate(rows[1:],1):
        P=h.switch("State row "+str(j),"VECTOR",h.compare("State index "+str(j),"EQUAL",index,j,"INT"),P,row)
    h.put(h.ins(o,"state"),h.set_position("State positions",h.output(line,"Mesh"),P))
    x,_,_=h.xyz("Source queries",h.output(h.node("Query positions","GeometryNodeInputPosition"),"Position"))
    y=h.call("Forward paired field",field,knots=R["knots"],x=x,inverse=False)["value"]
    back=h.call("Inverse same field",field,knots=R["knots"],x=y,inverse=True)["value"]
    h.put(h.ins(o,"sample"),h.set_position("Mapping tests",i["geo"],h.combine("X S X",x,y,back)))
    extra=[]
    if integrated:
        sec=z.build_section_table(bpy);plan=z.build_cut_plan(bpy);cut=z.build_axis_cut(bpy);repeat=z.build_axis_repeat(bpy,cut)
        supports=None;additional=[];sargs={}
        if follow:
            supports=z.build_support_stations(bpy,field);union=z.build_follow_cut_union(bpy);aug=z.build_follow_cut_plan(bpy,plan,union)
            additional=[supports,union,aug];sargs={k:i[k] for k in ("start","end","g0","g1")}
            used_plan=aug
        else:used_plan=plan
        deform=z.build_deform_sections(bpy);post=None;plane_rows=None
        if planar:
            plane_rows=z.build_planar_support_rows(bpy);plane_cut=z.build_axis_cut(bpy,planar=True)
            planar_repeat=z.build_planar_support_repeat(bpy,plane_cut)
            additional.extend((plane_rows,plane_cut,planar_repeat))
            post=(field,deform,planar_repeat);sargs["placement"]=i["placement"]
        islands=z.build_island_slicing(bpy,used_plan,repeat,follow=follow,post=post)
        pipeline=z.build_paired_deform_pipeline(bpy,sec,used_plan,islands,field,deform,supports=supports,planar=plane_rows)
        extra=[sec,plan,cut,repeat,*additional,islands,deform,pipeline]
        result=h.call("Shared production candidate",pipeline,geo=i["geo"],guide=M["bent"],guide_valid=M["valid"],
            knots=R["knots"],stations=R["stations"],mapping_valid=R["valid"],
            **{k:i[k] for k in ("bend_mode","depth","angle","optimize")},**sargs)
        if planar:h.put(h.ins(o,"planes"),result["planes"])
        if follow:
            h.put(h.ins(o,"support_rows"),result["support_rows"])
            dr=h.node("Support diagnostics","GeometryNodeMeshLine");h.wire(dr,Count=2)
            idx=h.output(h.node("Support diagnostic index","GeometryNodeInputIndex"),"Index")
            eff=h.combine("Effective gaps",result["g0_out"],result["g1_out"],result["support_valid"])
            clamped=h.combine("Gap clamp flags",result["clamp0"],result["clamp1"],0.)
            pos=h.switch("Support diagnostics row","VECTOR",h.compare("Clamp row","EQUAL",idx,1,"INT"),eff,clamped)
            h.put(h.ins(o,"support_state"),h.set_position("Support state",h.output(dr,"Mesh"),pos))
        for k in ("mesh","sliced","plan"):h.put(h.ins(o,k),result[k])
        line2=h.node("Pipeline state row","GeometryNodeMeshLine");h.wire(line2,Count=1)
        h.put(h.ins(o,"pipeline_state"),h.set_position("Pipeline state position",h.output(line2,"Mesh"),
            h.combine("Pipeline flags",result["mapping_sections_valid"],result["plan_valid"],result["valid"])))
    for g in (seed,bevel,p,d,pcr,solver,general,special,pair,unified,snapm,mg,affine,auto,field,manual,rank,joint,*extra,h):g.finish()
    return h


def fit_snap_oracle(guide,a,b,f0,f1,rule):
    """Exhaustive reference on the actual After-Margins binary32 station grid.
    No generator helpers, candidate state or sequential rank reductions."""
    from struct import pack,unpack
    from itertools import product
    f=lambda x:unpack("f",pack("f",x))[0]
    S=guide["attrs"]["Z_Bend_S"];tags=guide["attrs"]["Z_Bend_Tags"]
    L=S[-1];A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
    source=f(f(b)-f(a));cap=max(0.,f(min(source,L)-f(.02)))
    raw=f(f0),f(f1);req=raw
    if all(raw):
        norm=[f(x/max(raw)) for x in raw];unit=f(cap/f(sum(norm)))
        if max(raw)>unit:req=tuple(f(n*unit) for n in norm)
    req=tuple(min(x,source,L) for x in req)
    symmetric=all(x==f(L-y) for x,y in zip(S,reversed(S)))
    both=bool(raw[0] and raw[1]);sym=symmetric and both and req[0]==req[1]
    end=f(L-B);out=[]
    for U,V in product(S,S):
        x,y=U,f(L-V);total=f(x+y)
        if (not raw[0] and x) or (not raw[1] and y) or U>V or not (total<min(source,L) or source==L==total):continue
        vio=sum(bool(active) and (rule==0 and d>r or rule==2 and d<r) for d,r,active in zip((x,y),req,raw))
        ex,ey=abs(f(x-req[0])),abs(f(y-req[1]))
        long=(ex if A>end else ey if end>A else 0.) if both else 0.
        prop=0.
        if both:
            re=f(sum(req))
            prop=2. if not total and re else abs(f((f(x/total) if total else 0.)-(f(req[0]/re) if re else 0.)))
        key=(vio,int(sym and x!=y),f(ex+ey),long,prop,total,x)
        out.append((key,U,V,x,y))
    assert out
    return min(out),symmetric,len(out),req


def fit_snap_manual():
    h=fit_snap_fixture()
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=0.,snap=True,rule=1,manual=True,width=25.,bias=.2,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.)
    tests=[
        ({},True), (dict(rule=0),True), (dict(rule=2),True),
        (dict(f0=0.,f1=1.24),True), (dict(f0=1.24,f1=1.24),True),
        (dict(f0=1.48,f1=1.48,rule=2),True),
        (dict(b=1.5,f0=1.25,f1=1.25,rule=2),True),
        (dict(b=4.,f0=1.1,f1=1.2,width=-30.,bias=-.3),True),
        (dict(m0=.22,m1=.22,snap_m=True,f0=1.1,f1=1.1,width=15.),True),
        (dict(m0=.125,m1=.125,f0=1.11,f1=1.11,width=15.),True),
        (dict(l0=2.,b=4.,f0=1.55,f1=.6,rule=1,width=-20.),True),
        (dict(f0=1.24,manual=False,width=-100.,bias=1.),True),
        (dict(a=-1.,b=2.,f0=1.24,f1=.1,width=20.),True),
        (dict(f0=.2,f1=.2,width=-100.,bias=0.),False),
        (dict(f0=.2,f1=.2,width=0.,bias=1.),False),
        (dict(mode=1),False), (dict(mode=2),False),
        (dict(snap=False),False), (dict(f0=0.,f1=0.),False), (dict(rule=3),False),
        # Binary32 cancellation: chosen station cannot be reconstructed in
        # source X at this magnitude; must block, not choose a different pair.
        (dict(a=16777216.,b=16777220.,f0=1.24),False),
    ]
    fail=[];defined=blocked=0;maxerr=0.;after_changes=0;partial=0
    for j,(patch,expected) in enumerate(tests):
        v=dict(base,**patch);a,b=v["a"],v["b"]
        obj=mesh("Fit Freeze fixture "+str(j),[(x,0.,0.) for x in sorted(set([a-1.,b+1.]+[a+(b-a)*i/16 for i in range(17)]))])
        state=evaluate(obj,h,"state",**v)["verts"];K=evaluate(obj,h,"knots",**v);M=evaluate(obj,h,"stations",**v)
        guide=evaluate(obj,h,"guide",**v);before=evaluate(obj,h,"before",**v)
        row=dict(trial=j,patch=patch,state=state,expected_defined=expected)
        try:
            assert state[3][2]==1.,state
            scoped=v["mode"]==0 and v["snap"] and bool(v["f0"] or v["f1"]) and 0<=v["rule"]<=2
            assert state[0][1]==float(scoped),state
            if scoped:
                (rank,U,V,f0,f1),sym,count,req=fit_snap_oracle(guide,a,b,v["f0"],v["f1"],v["rule"])
                row.update(rank=rank,chosen=[U,V],candidates=count,clamped=req)
                assert state[0][2]==1. and state[1]==(f0,f1,float(rank[0])) and state[2]==(U,V,float(sym)),(state,rank,U,V)
                if rank[0]==1 and v["f0"] and v["f1"]:partial+=1
            assert bool(state[0][0])==expected,state
            if not expected:
                assert not K["verts"] and not M["verts"],(K,M)
                blocked+=1
            else:
                assert state[3][:2]==(1.,1.),state
                S=guide["attrs"]["Z_Bend_S"];T=guide["attrs"]["Z_Bend_Tags"]
                A=next(s for s,t in zip(S,T) if t&2);B=next(s for s,t in zip(S,T) if t&4)
                L=S[-1];ww=v["width"] if v["manual"] else 0.;bb=v["bias"] if v["manual"] else 0.
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,0.,L,f0,f1,A,B,ww,bb)
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(X)==len(xx) and len(Y)==len(yy) and xx[0]==a and xx[-1]==b and yy[0]==0. and yy[-1]==L,(K,X,Y)
                assert all(x<y for x,y in zip(xx,xx[1:])) and all(x<y for x,y in zip(yy,yy[1:]))
                if f0 and U!=yy[-1]:assert yy[1]==U and xx[1]-xx[0]==f0,(xx,yy)
                if f1 and V!=yy[0]:assert yy[-2]==V and xx[-1]-xx[-2]==f1,(xx,yy)
                err=max(abs(x-y) for x,y in zip(xx+yy,X+Y))
                assert err<3e-6,(xx,yy,X,Y)
                assert M["attrs"]["Z_Bend_S"]==S and M["attrs"]["Z_Bend_Tags"]==T
                assert max(abs(x-inverse(s)) for x,s in zip(M["attrs"]["Z_Bend_X"],S))<4e-6
                for x,y,back in evaluate(obj,h,"sample",**v)["verts"]:
                    assert abs(y-forward(x))<4e-6 and abs(back-x)<4e-6,(x,y,back,forward(x))
                    err=max(err,abs(y-forward(x)),abs(back-x))
                if before!=guide:after_changes+=1
                maxerr=max(maxerr,err);defined+=1;row.update(knots=len(xx),max_error=err)
            row.update(status="PASS")
        except (AssertionError,KeyError,IndexError,ValueError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),guide=guide,knots=K);fail.append(row)
        print("ZB_FIT_SNAP_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert after_changes>=2 and partial>=1,(after_changes,partial)
    return dict(native_cases=len(tests),defined=defined,expected_scope_blocks=blocked,
        changed_after_margin_cases=after_changes,partial_direction_cases=partial,max_error=maxerr,
        scope="Fit q=0; no additional Manual anchor correction; physical saturation and continuous Original/Custom unresolved")



def fit_snap_cut_pipeline():
    """Actual unsliced meshes, shared D06→D09 group also assembled in root."""
    h=fit_snap_fixture(integrated=True)
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=0.,snap=True,rule=1,manual=True,width=25.,bias=.2,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False)
    trials=[
        ("closed protected trim",{},True,1,True),
        ("negative uniform",dict(angle=-math.pi/2,bend_mode=1,depth=.04,rule=0),False,1,True),
        ("both Next conflict",dict(f0=1.48,f1=1.48,rule=2),False,1,True),
        ("snapped margins",dict(m0=.22,m1=.22,snap_m=True,f0=1.1,f1=1.1,width=15.),False,1,True),
        ("unsnapped margins",dict(m0=.125,m1=.125,f0=1.11,f1=1.11,width=15.,bend_mode=1),False,1,True),
        ("Manual disabled",dict(manual=False,width=-100.,bias=1.,f0=0.,f1=1.24),False,1,True),
        ("curved guide",dict(profile=.5,segments=8,f0=1.,f1=0.,rule=1,width=-25.,bias=-.15),False,1,True),
        ("asymmetric shoulder",dict(l0=2.,b=4.,f0=1.55,f1=.6,width=-20.),False,1,True),
        ("two near coincident islands",dict(f0=1.24,f1=1.24,width=-15.),False,2,True),
        ("shorter source",dict(b=1.5,f0=1.25,f1=1.25,rule=2),False,1,True),
        ("zero-angle optimized",dict(angle=0.,f0=.6,f1=.6,optimize=True,bend_mode=1,width=0.,bias=0.),False,1,True),
        ("unresolved saturation",dict(f0=.2,f1=.2,width=-100.,bias=0.),False,1,False),
        ("unsupported Custom",dict(mode=2),True,1,False),
    ]
    fail=[];defined=blocked=0;maxerr=0.
    for num,(name,patch,closed,n_islands,expected) in enumerate(trials):
        i=dict(base,**patch);a,b=i["a"],i["b"]
        V=[];F=[]
        for k in range(n_islands):
            shift=k*2e-7;y0,y1=-.15+shift,.15+shift;off=len(V)
            if closed:
                V.extend((x,y,zz) for x in (a,b) for y,zz in ((y0,-.1),(y1,-.1),(y1,.1),(y0,.1)))
                F.extend(tuple(j+off for j in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
            else:
                V.extend(((a,y0,0.),(b,y0,0.),(b,y1,0.),(a,y1,0.)));F.append(tuple(off+j for j in range(4)))
        obj=mesh(name,V,F);src=obj.data
        parent=src.attributes.new("ZB_TestParent","INT","FACE");uv=src.uv_layers.new(name="Island UV");uvfun=[]
        for face in src.polygons:
            n=face.index;parent.data[n].value=n+1
            mat=bpy.data.materials.new("Fit Snap material %d %d"%(num,n));src.materials.append(mat);face.material_index=n
            dims=[j for j in range(3) if max(V[k][j] for k in face.vertices)>min(V[k][j] for k in face.vertices)]
            u,v=dims[:2];uvfun.append((u,v))
            for j in face.loop_indices:
                P=V[src.loops[j].vertex_index];uv.data[j].uv=(P[u]+n*.1,P[v]+n*.2)
        state=evaluate(obj,h,"pipeline_state",**i)["verts"];ms=evaluate(obj,h,"state",**i)["verts"]
        K=evaluate(obj,h,"knots",**i);P=evaluate(obj,h,"plan",**i)
        sliced=evaluated_layers(obj,h,"sliced",**i);result=evaluated_layers(obj,h,"mesh",**i)
        row=dict(trial=num,name=name,patch=patch,state=state,mapping=ms,plan=[p[0] for p in P["verts"]])
        try:
            if not expected:
                assert state==[(0.,0.,0.)],state
                assert not K["verts"] and not P["verts"] and not sliced["verts"] and not result["verts"]
                blocked+=1
            else:
                assert state==[(1.,1.,1.)],state
                G=evaluate(obj,h,"guide",**i);S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"];L=S[-1]
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                (rank,U,W,f0,f1),sym,count,req=fit_snap_oracle(G,a,b,i["f0"],i["f1"],i["rule"])
                assert ms[1]==(f0,f1,float(rank[0])) and ms[2]==(U,W,float(sym)),(ms,rank,U,W)
                A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                w=i["width"] if i["manual"] else 0.;bias=i["bias"] if i["manual"] else 0.
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,0.,L,f0,f1,A,B,w,bias)
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(xx)==len(X) and len(yy)==len(Y),(xx,yy,X,Y)
                assert max(abs(x-y) for x,y in zip(xx+yy,X+Y))<4e-6,(xx,yy,X,Y)
                # Independently enumerate all expected station and mapping rows.
                raw=sorted(x for x in X+[inverse(s) for s in S] if a+1e-7<x<b-1e-7);want=[]
                for x in raw:
                    if not want or x-want[-1]>1e-6:want.append(x)
                cutxs=row["plan"];row["expected"]=want
                if not i["optimize"]:
                    assert len(cutxs)==len(want) and max((abs(x-y) for x,y in zip(cutxs,want)),default=0.)<4e-6,(cutxs,want)
                else:
                    assert all(any(abs(x-y)<4e-6 for y in want) for x in cutxs)
                    for x in X+[inverse(s) for s,t in zip(S,tags) if t]:
                        if a+1e-7<x<b-1e-7:assert any(abs(x-y)<4e-6 for y in cutxs),(x,cutxs)
                assert all(y-x>z.EPS_GUIDE for x,y in zip(cutxs,cutxs[1:]))
                # A snapped station is also a mandatory Freeze knot. The
                # shared cut survives Optimize and carries exactly one row.
                for d,target,role in ((f0,U,2),(f1,W,4)):
                    if not d or target in (yy[0],yy[-1]):continue
                    j=next(j for j,s in enumerate(yy) if s==target)
                    x=xx[j];ids=[k for k,c in enumerate(cutxs) if c==x]
                    assert len(ids)==1,(role,x,cutxs)
                    assert P["attrs"]["Z_Bend_MapRole"][ids[0]]&role
                    assert P["attrs"]["Z_Bend_S"][ids[0]]==target
                columns=[a]+cutxs+[b];per_column=4 if closed else 2
                assert len(sliced["verts"])==n_islands*per_column*len(columns),(len(sliced["verts"]),columns)
                assert len(sliced["faces"])==n_islands*(4*(len(columns)-1)+2 if closed else len(columns)-1)
                cc=components(sliced);assert len(cc)==n_islands,(len(cc),n_islands)
                for c in cc:
                    assert len(c)==per_column*len(columns)
                    # No cross-island weld even when entire islands nearly coincide.
                    parents={p for f,p in zip(sliced["faces"],sliced["parent"]) if set(f)<=c}
                    if n_islands>1:assert len(parents)==1,parents
                for x in cutxs:
                    assert all(not(min(sliced["verts"][j][0] for j in f)<x-z.EPS_MERGE and max(sliced["verts"][j][0] for j in f)>x+z.EPS_MERGE) for f in sliced["faces"])
                if closed:
                    incidence=Counter(tuple(sorted((f[j-1],f[j]))) for f in sliced["faces"] for j in range(len(f)))
                    assert set(incidence.values())=={2},Counter(incidence.values())
                e0=Counter(tuple(sorted(e)) for e in sliced["edges"]);e1=Counter(tuple(sorted(e)) for e in result["edges"])
                assert result["faces"]==sliced["faces"] and e0==e1,dict(result_faces=result["faces"],sliced_faces=sliced["faces"],result_edges=result["edges"],sliced_edges=sliced["edges"])
                assert result["parent"]==sliced["parent"] and result["materials"]==sliced["materials"] and result["uv"]==sliced["uv"]
                oracle=deformation_oracle(guide,i["bend_mode"],i["angle"],i["depth"],forward)
                err=max(math.dist(p,oracle(q)) for p,q in zip(result["verts"],sliced["verts"]));assert err<3e-5,err
                for idx,(face,id_) in enumerate(zip(result["faces"],result["parent"])):
                    n=id_-1;u,v=uvfun[n];assert result["materials"][idx]=="Fit Snap material %d %d"%(num,n)
                    for j,t in zip(face,result["uv"][idx]):
                        p=sliced["verts"][j];assert math.dist(t,(p[u]+n*.1,p[v]+n*.2))<2e-5,(n,p,t)
                defined+=1;maxerr=max(maxerr,err);row.update(vertices=len(result["verts"]),faces=len(result["faces"]),edges=len(result["edges"]),islands=len(cc),max_position_error=err)
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),trace=traceback.format_exc(limit=4),knots=K["attrs"],sliced_vertices=len(sliced["verts"]),sliced_faces=len(sliced["faces"]));fail.append(row)
        print("ZB_FIT_CUT_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(v["name"],v["reason"]) for v in fail]
    return dict(native_cases=len(trials),defined=defined,expected_blocked=blocked,max_position_error=maxerr)



def exterior_snap_oracle(guide,a,b,mode,custom,alignment,offset,f0,f1,rule):
    """Exhaustive, actual station grid; true exterior q is uniquely forced."""
    from struct import pack,unpack
    from itertools import product
    f=lambda x:unpack("f",pack("f",x))[0]
    S=guide["attrs"]["Z_Bend_S"];tags=guide["attrs"]["Z_Bend_Tags"]
    L=S[-1];A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
    H=f((0.,A,f(A+f(f(B-A)*.5)),B,L)[alignment]+f(offset))
    source=f(f(b)-f(a));T=source if mode==1 else f(custom)
    q=f(H+f(a)) if a>=0 or (a<0<b and mode==1) else f(H-f(T-f(b)))
    r=f(q+T)
    cap=max(0.,f(min(source,T)-f(.02)));raw=f(f0),f(f1);req=raw
    if all(raw):
        norm=[f(x/max(raw)) for x in raw];unit=f(cap/f(sum(norm)))
        if max(raw)>unit:req=tuple(f(n*unit) for n in norm)
    req=tuple(min(x,source,T) for x in req)
    symmetric=all(x==f(L-y) for x,y in zip(S,reversed(S)))
    both=bool(raw[0] and raw[1]);sym=symmetric and both and req[0]==req[1]
    end=f(L-B);out=[]
    for U,V in product(S if raw[0] else [q],S if raw[1] else [r]):
        x,y=f(U-q),f(r-V);total=f(x+y)
        if U<q or V>r or U>V or not (total<min(source,T) or source==T==total):continue
        vio=sum(bool(active) and (rule==0 and d>rr or rule==2 and d<rr) for d,rr,active in zip((x,y),req,raw))
        ex,ey=abs(f(x-req[0])),abs(f(y-req[1]))
        long=(ex if A>end else ey if end>A else 0.) if both else 0.
        prop=0.
        if both:
            re=f(sum(req))
            prop=2. if not total and re else abs(f((f(x/total) if total else 0.)-(f(req[0]/re) if re else 0.)))
        out.append(((vio,int(sym and x!=y),f(ex+ey),long,prop,total,x),U,V,x,y))
    return (min(out) if out else None),symmetric,len(out),req,(q,r,H)


def exterior_snap_manual():
    h=fit_snap_fixture(integrated=True,exterior=True)
    base=dict(a=1.,b=4.,mode=1,custom=2.5,alignment=0,offset=0.,f0=.24,f1=1.1,snap=True,rule=1,
        manual=True,width=20.,bias=.2,m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,
        angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False)
    tests=[
        ({},True), (dict(rule=0),True),(dict(rule=2),True),
        (dict(f1=0.),True),(dict(f0=0.),True),
        (dict(a=-4.,b=-1.,alignment=4,f0=1.1,f1=.24),True),
        (dict(a=-4.,b=-1.,alignment=4,f0=0.,f1=.24),True),
        (dict(mode=2),True),(dict(mode=2,a=-4.,b=-1.,alignment=4,f0=.6,f1=.24,bend_mode=1,angle=-math.pi/2,depth=.03),True),
        (dict(mode=2,offset=-.5,f0=.74,f1=.5),True),
        (dict(a=0.,b=3.,f0=1.24,f1=1.24),True),
        (dict(b=4.,f0=.4,f1=.4,manual=False,width=-100.,bias=1.),True),
        (dict(m0=.22,m1=.22,snap_m=True,f0=.24,f1=1.24),True),
        (dict(offset=4.),False), # no guide stations within occupied [5,8]
        (dict(a=-1.,b=2.),False), # free-interior not this solver
        (dict(width=-100.,f0=.24,f1=1.1),False), # unknown physical saturation
        (dict(snap=False),False),
    ]
    fail=[];defined=blocked=empty=0;maxerr=0.
    for j,(patch,expected) in enumerate(tests):
        v=dict(base,**patch);a,b=v["a"],v["b"];y0,y1=-.15,.15
        obj=mesh("Exterior Snap original "+str(j),[(a,y0,0.),(b,y0,0.),(b,y1,0.),(a,y1,0.)],[(0,1,2,3)])
        src=obj.data;uv=src.uv_layers.new(name="Island UV");refmat=bpy.data.materials.new("Exterior material "+str(j));src.materials.append(refmat)
        parent=src.attributes.new("ZB_TestParent","INT","FACE");parent.data[0].value=1
        for loop in src.loops:
            x,y,_=src.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(x,y)
        state=evaluate(obj,h,"state",**v)["verts"];placement=evaluate(obj,h,"placement",**v)["verts"]
        PS=evaluate(obj,h,"pipeline_state",**v)["verts"];K=evaluate(obj,h,"knots",**v);G=evaluate(obj,h,"guide",**v)
        row=dict(trial=j,patch=patch,state=state,placement=placement,pipeline=PS,expected_defined=expected)
        try:
            scoped=bool((a>=0 or b<=0) and v["snap"])
            assert state[0][1]==float(scoped),state
            if scoped:
                winner,sym,count,req,expected_placement=exterior_snap_oracle(G,a,b,v["mode"],v["custom"],v["alignment"],v["offset"],v["f0"],v["f1"],v["rule"])
                row.update(candidates=count,clamped=req,expected_placement=expected_placement)
                assert placement==[expected_placement],(placement,expected_placement)
                assert bool(state[0][2])==bool(winner),(state,count)
                if winner:
                    rank,U,V,f0,f1=winner;row.update(rank=rank,selected=[U,V])
                    assert state[1]==(f0,f1,float(rank[0])) and state[2]==(U,V,float(sym)),(state,winner)
                else:empty+=1
            assert bool(state[0][0])==expected,state
            if not expected:
                assert PS==[(0.,0.,0.)] and not K["verts"] and not evaluate(obj,h,"mesh",**v)["verts"],(PS,K)
                blocked+=1
            else:
                assert PS==[(1.,1.,1.)],(PS,state)
                q,r,H=placement[0];S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"]
                A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,v["width"] if v["manual"] else 0.,v["bias"] if v["manual"] else 0.)
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(xx)==len(X) and len(yy)==len(Y)
                assert max(abs(x-y) for x,y in zip(xx+yy,X+Y))<4e-6,(xx,yy,X,Y)
                assert xx[0]==a and xx[-1]==b and yy[0]==q and yy[-1]==r and abs(forward(0.)-H)<1e-7
                if f0 and U!=yy[-1]:assert yy[1]==U and xx[1]-xx[0]==f0
                if f1 and V!=yy[0]:assert yy[-2]==V and xx[-1]-xx[-2]==f1
                M=evaluate(obj,h,"stations",**v);assert M["attrs"]["Z_Bend_S"]==S and M["attrs"]["Z_Bend_Tags"]==tags
                assert max(abs(x-inverse(s)) for x,s in zip(M["attrs"]["Z_Bend_X"],S))<4e-6
                sample=mesh("Outside mapping Origin test "+str(j),[(0.,0.,0.),(a,0.,0.),(b,0.,0.)])
                assert evaluate(sample,h,"sample",**v)["verts"][0]==(0.,H,0.),(H,evaluate(sample,h,"sample",**v))
                raw=sorted(x for x in X+[inverse(s) for s in S] if a+1e-7<x<b-1e-7);want=[]
                for x in raw:
                    if not want or x-want[-1]>1e-6:want.append(x)
                P=evaluate(obj,h,"plan",**v);actual=[p[0] for p in P["verts"]]
                assert len(actual)==len(want) and max((abs(x-y) for x,y in zip(actual,want)),default=0.)<4e-6,(actual,want)
                sl=evaluated_layers(obj,h,"sliced",**v);result=evaluated_layers(obj,h,"mesh",**v)
                assert len(result["verts"])==2*(len(want)+2) and len(result["faces"])==len(want)+1
                assert result["faces"]==sl["faces"] and Counter(tuple(sorted(e)) for e in sl["edges"])==Counter(tuple(sorted(e)) for e in result["edges"])
                assert result["uv"]==sl["uv"] and result["parent"]==sl["parent"] and result["materials"]==sl["materials"]
                for face,loops in zip(sl["faces"],sl["uv"]):
                    for k,uv in zip(face,loops):assert math.dist(uv,sl["verts"][k][:2])<2e-5
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                oracle=deformation_oracle(guide,v["bend_mode"],v["angle"],v["depth"],forward)
                err=max(math.dist(p,oracle(s)) for p,s in zip(result["verts"],sl["verts"]))
                assert err<3e-5,err;maxerr=max(maxerr,err);defined+=1;row.update(vertices=len(result["verts"]),faces=len(result["faces"]),max_error=err)
            row.update(status="PASS")
        except (AssertionError,KeyError,IndexError,ValueError,StopIteration) as e:
            row.update(status="FAIL",reason=str(e),trace=traceback.format_exc(limit=4),knots=K["attrs"]);fail.append(row)
        print("ZB_EXTERIOR_SNAP_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(f["trial"],f["reason"]) for f in fail]
    assert empty>=1
    return dict(native_cases=len(tests),defined=defined,expected_blocked=blocked,no_pair_cases=empty,max_error=maxerr,
        scope="Original/Custom exterior Origin only; no product fallback on missing pair or saturation")



def fixed_snap_extended():
    h=fit_snap_fixture(integrated=True,exterior=True,extended=True)
    base=dict(a=-1.5,b=1.5,mode=1,custom=2.5,alignment=2,offset=0.,f0=1.24,f1=1.24,snap=True,rule=1,
        manual=True,width=0.,bias=0.,m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,
        angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False)
    cases=[
        ({},True,False,True), (dict(rule=0),True,False,True),(dict(f0=1.48,f1=1.48,rule=2),True,False,True),
        (dict(a=-1.,b=2.,alignment=0,offset=.5,f0=.6,f1=0.),True,False,True),
        (dict(a=-1.,b=2.,alignment=2,offset=.5,manual=False,width=500.,bias=1.),True,False,True),
        (dict(m0=.22,m1=.22,snap_m=True,f0=1.1,f1=1.1),True,False,True),
        (dict(a=1.,b=4.,alignment=0,offset=4.,f0=.25,f1=.5,width=20.,bias=.3),True,True,False),
        (dict(a=-4.,b=-1.,mode=2,alignment=0,offset=-4.,f0=.25,f1=0.,width=-20.),True,True,False),
        (dict(a=1.,b=4.,alignment=0,offset=4.,f0=0.,f1=.5,manual=False),True,True,False),
        (dict(offset=6.,f0=.25,f1=.25),True,True,True),
        (dict(a=1.,b=4.,alignment=0,offset=4.,f0=.24,f1=0.),False,True,False), # proof empty, but source length not exactly represented
        (dict(width=15.,bias=.2),False,False,False), # nonneutral interior still unresolved
        (dict(mode=2),False,False,False), # general interior Custom still unresolved
    ]
    fail=[];defined=blocked=fall_count=neutral_count=0;maxerr=0.
    for j,(patch,expect,fall,neutral) in enumerate(cases):
        v=dict(base,**patch);a,b=v["a"],v["b"]
        obj=mesh("Fixed extended "+str(j),[(a,-.15,0.),(b,-.15,0.),(b,.15,0.),(a,.15,0.)],[(0,1,2,3)])
        src=obj.data;uv=src.uv_layers.new(name="Island UV");src.materials.append(bpy.data.materials.new("Extension material "+str(j)))
        parent=src.attributes.new("ZB_TestParent","INT","FACE");parent.data[0].value=1
        for loop in src.loops:
            x,y,_=src.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(x,y)
        state=evaluate(obj,h,"state",**v)["verts"];extension=evaluate(obj,h,"extension",**v)["verts"]
        placement=evaluate(obj,h,"placement",**v)["verts"];PS=evaluate(obj,h,"pipeline_state",**v)["verts"]
        G=evaluate(obj,h,"guide",**v);K=evaluate(obj,h,"knots",**v)
        row=dict(trial=j,patch=patch,state=state,extension=extension,placement=placement,pipeline=PS,expected_defined=expect)
        try:
            assert extension==[(float(fall),float(neutral),float(expect))],(extension,expect,fall,neutral)
            assert bool(state[0][0])==expect
            if neutral or fall or a>=0 or b<=0:
                winner,sym,count,req,qp=exterior_snap_oracle(G,a,b,v["mode"],v["custom"],v["alignment"],v["offset"],v["f0"],v["f1"],v["rule"])
                assert placement==[qp],(placement,qp)
                q,r,H=qp
                if fall:
                    assert winner is None and not state[0][2] and (r<0 or q>G["attrs"]["Z_Bend_S"][-1])
                    assert state[1][:2]==req and state[1][2]==0.,(state,req)
                    f0,f1=req
                else:
                    rank,U,W,f0,f1=winner;assert state[1]==(f0,f1,float(rank[0])) and state[2]==(U,W,float(sym))
            if not expect:
                assert PS==[(0.,0.,0.)] and not K["verts"] and not evaluate(obj,h,"mesh",**v)["verts"]
                blocked+=1
            else:
                assert PS==[(1.,1.,1.)],PS
                S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"];A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,v["width"] if v["manual"] else 0.,v["bias"] if v["manual"] else 0.)
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(xx)==len(X) and len(yy)==len(Y)
                assert max(abs(x-y) for x,y in zip(xx+yy,X+Y))<4e-6,(xx,yy,X,Y)
                if neutral:assert all(abs(y-(x+H))<1e-7 for x,y in zip(xx,yy));neutral_count+=1
                sample=mesh("Extension anchor "+str(j),[(0.,0.,0.),(a,0.,0.),(b,0.,0.)])
                assert evaluate(sample,h,"sample",**v)["verts"][0]==(0.,H,0.)
                if f0:assert xx[1]-xx[0]==yy[1]-yy[0]==f0
                if f1:assert xx[-1]-xx[-2]==yy[-1]-yy[-2]==f1
                sl=evaluated_layers(obj,h,"sliced",**v);out=evaluated_layers(obj,h,"mesh",**v)
                assert sl["faces"] and sl["faces"]==out["faces"] and Counter(tuple(sorted(e)) for e in sl["edges"])==Counter(tuple(sorted(e)) for e in out["edges"])
                assert sl["uv"]==out["uv"] and sl["materials"]==out["materials"] and sl["parent"]==out["parent"]
                for face,loops in zip(sl["faces"],sl["uv"]):
                    for k,uv in zip(face,loops):assert math.dist(uv,sl["verts"][k][:2])<2e-5
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                oracle=deformation_oracle(guide,v["bend_mode"],v["angle"],v["depth"],forward)
                err=max(math.dist(p,oracle(s)) for p,s in zip(out["verts"],sl["verts"]));assert err<3e-5
                maxerr=max(maxerr,err);defined+=1;fall_count+=int(fall);row.update(vertices=len(out["verts"]),max_error=err)
            row.update(status="PASS")
        except (AssertionError,KeyError,IndexError,StopIteration,ValueError) as e:
            row.update(status="FAIL",reason=str(e),trace=traceback.format_exc(limit=4),knots=K["attrs"]);fail.append(row)
        print("ZB_FIXED_SNAP_EXTENSION_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=len(cases),defined=defined,expected_blocked=blocked,proven_empty_fallback=fall_count,neutral_interior=neutral_count,max_error=maxerr)



def exact_request_witness():
    h=fit_snap_fixture(integrated=True,exterior=True,extended=True,witness=True)
    base=dict(a=-2.,b=2.,mode=1,custom=4.,alignment=2,offset=0.,f0=.5,f1=.5,snap=True,rule=1,
        manual=True,width=25.,bias=0.,m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,
        angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False)
    # Placement q/r externally constructed (not derived from graph values);
    # conditions around paired knot classes intentionally differ.
    cases=[
        ({},(-.5,3.5,1.5),True),
        (dict(rule=0,width=-25.),(-.5,3.5,1.5),True),
        (dict(rule=2,width=50.,bend_mode=1,angle=-math.pi/2,depth=.02),(-.5,3.5,1.5),True),
        (dict(mode=2,a=-1.5,b=1.5,width=50.),(-.5,3.5,1.5),True),
        (dict(mode=2,a=-.5,b=2.5,alignment=0,offset=.5,f0=1.,f1=1.,width=25.),(0.,4.,.5),True),
        (dict(mode=2,a=-2.5,b=.5,alignment=4,offset=.5,f0=1.,f1=1.,width=-25.),(0.,4.,3.5),True),
        (dict(a=-.125,b=2.875,alignment=0,f0=.125,f1=.875,width=25.,bias=.4),(-.125,2.875,0.),True),
        (dict(f0=.49),(-.5,3.5,1.5),False), # a nonzero snap error may not prove global rank
        (dict(bias=.5),(-.5,3.5,1.5),False), # initial exact stations but uncorrected Anchor fails
        (dict(width=-100.),(-.5,3.5,1.5),False), # unresolved saturation is not a witness
    ]
    fail=[];defined=blocked=0;maxerr=0.
    for j,(patch,placed,expected) in enumerate(cases):
        v=dict(base,**patch);a,b=v["a"],v["b"];q,r,H=placed
        obj=mesh("Witness mesh "+str(j),[(a,-.1,0.),(b,-.1,0.),(b,.1,0.),(a,.1,0.)],[(0,1,2,3)])
        src=obj.data;uv=src.uv_layers.new(name="Island UV");src.materials.append(bpy.data.materials.new("Witness material "+str(j)))
        parent=src.attributes.new("ZB_TestParent","INT","FACE");parent.data[0].value=1
        for loop in src.loops:
            x,y,_=src.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(x,y)
        state=evaluate(obj,h,"state",**v)["verts"];placement=evaluate(obj,h,"placement",**v)["verts"];witness=evaluate(obj,h,"witness",**v)["verts"]
        PS=evaluate(obj,h,"pipeline_state",**v)["verts"];G=evaluate(obj,h,"guide",**v);K=evaluate(obj,h,"knots",**v)
        row=dict(trial=j,patch=patch,state=state,placement=placement,witness=witness,pipeline=PS,expected=expected)
        try:
            assert placement==[placed],(placement,placed)
            assert witness[0][:2]==(float(expected),float(expected)),witness
            if not expected:
                assert PS==[(0.,0.,0.)] and not K["verts"] and not evaluate(obj,h,"mesh",**v)["verts"]
                blocked+=1
            else:
                assert PS==[(1.,1.,1.)] and state[1]==(v["f0"],v["f1"],0.),(PS,state)
                S=G["attrs"]["Z_Bend_S"];tags=G["attrs"]["Z_Bend_Tags"];A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4)
                f0,f1=v["f0"],v["f1"];assert q+f0 in S and r-f1 in S
                assert state[2][:2]==(q+f0,r-f1)
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,q,r,f0,f1,A,B,v["width"],v["bias"])
                xx=K["attrs"]["Z_Bend_X"];yy=K["attrs"]["Z_Bend_S"]
                assert len(X)==len(xx) and len(Y)==len(yy)
                assert max(abs(x-y) for x,y in zip(xx+yy,X+Y))<4e-6
                assert abs(forward(0.)-H)<1e-7
                sample=mesh("Exact witness Origin "+str(j),[(0.,0.,0.)])
                assert evaluate(sample,h,"sample",**v)["verts"]==[(0.,H,0.)]
                sl=evaluated_layers(obj,h,"sliced",**v);out=evaluated_layers(obj,h,"mesh",**v)
                assert sl["faces"] and sl["faces"]==out["faces"] and Counter(tuple(sorted(e)) for e in sl["edges"])==Counter(tuple(sorted(e)) for e in out["edges"])
                assert sl["uv"]==out["uv"] and sl["materials"]==out["materials"] and sl["parent"]==out["parent"]
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                oracle=deformation_oracle(guide,v["bend_mode"],v["angle"],v["depth"],forward)
                err=max(math.dist(p,oracle(s)) for p,s in zip(out["verts"],sl["verts"]));assert err<3e-5
                maxerr=max(maxerr,err);defined+=1;row.update(vertices=len(out["verts"]),max_error=err)
            row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,StopIteration,ValueError) as e:
            row.update(status="FAIL",reason=str(e),trace=traceback.format_exc(limit=4),knots=K["attrs"]);fail.append(row)
        print("ZB_EXACT_WITNESS_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=len(cases),defined=defined,expected_blocked=blocked,max_error=maxerr)



def follow_union_contract():
    """Independent adjacent-cluster oracle on actual native plan rows."""
    union=z.build_follow_cut_union(bpy);union.finish()
    # triples: source X, reference S, normal guide role (base) or support bit
    cases=[
        ([(1.,1.,3),(2.,2.,4)],[],0.,3.,True,[(1.,1.,3,0),(2.,2.,4,0)]),
        ([(1.,1.,3),(2.,2.,4)],[(.5,.5,1),(2.5,2.5,2)],0.,3.,True,[(.5,.5,0,1),(1.,1.,3,0),(2.,2.,4,0),(2.5,2.5,0,2)]),
        ([(1.,1.,3),(2.,2.,4)],[(1.,1.,1),(2.,2.,2)],0.,3.,True,[(1.,1.,3,1),(2.,2.,4,2)]),
        ([(1.,1.,3),(2.,2.,4)],[(.999995,.999995,1),(2.000004,2.000004,2)],0.,3.,True,[(1.,1.,3,1),(2.,2.,4,2)]),
        ([],[(1.,1.,1),(1.000004,1.000004,2)],0.,3.,True,[(1.,1.,0,3)]),
        ([(1.,1.,3)],[(1.000008,1.000008,1),(1.000016,1.000016,2)],0.,3.,True,[(1.,1.,3,3)]),
        ([(1.,1.,3),(1.000018,1.000018,4)],[(1.000009,1.000009,1)],0.,3.,False,[]),
        ([(1.,1.,3)],[(0.,0.,1),(3.,3.,2)],0.,3.,True,[(1.,1.,3,0)]),
        ([],[],0.,3.,True,[]),
    ]
    failed=[]
    for j,(base,support,lo,hi,want_ok,want) in enumerate(cases):
        h,i,o=z.stage(bpy,"Explicit support cut union fixture",(("geo","Unused","GEO"),),(("plan","Plan","GEO"),("state","State","GEO")))
        def records(prefix,items,is_base):
            line=h.node(prefix+" empty","GeometryNodeMeshLine");h.wire(line,Count=1)
            out=[h.delete(prefix+" no rows",h.output(line,"Mesh"),"POINT","ALL",True)]
            for k,(x,s,r) in enumerate(items):
                name=prefix+str(k);n=h.node(name+" row","GeometryNodeMeshLine");h.wire(n,Count=1,Start_Location=(x,0.,0.))
                row=z.store_point(h,name+" X",h.output(n,"Mesh"),z.MAP_X,"FLOAT",x)
                row=z.store_point(h,name+" S",row,z.MAP_S,"FLOAT",s)
                row=z.store_point(h,name+" role",row,z.GUIDE_TAG if is_base else z.SUPPORT_ROLE,"INT",r)
                if is_base:row=z.store_point(h,name+" mapping",row,z.MAP_ROLE,"INT",16)
                out.append(row)
            return h.join(prefix+" rows",*out)
        ret=h.call("Actual clustered support union",union,base_plan=records("Base",base,True),base_valid=True,
            rows=records("Support",support,False),support_valid=True,min_x=lo,max_x=hi)
        h.put(h.ins(o,"plan"),ret["plan"])
        line=h.node("Validity row","GeometryNodeMeshLine");h.wire(line,Count=1)
        h.put(h.ins(o,"state"),h.set_position("Validity bit",h.output(line,"Mesh"),h.combine("Valid",ret["valid"],0.)))
        h.finish()
        obj=mesh("Union fixture "+str(j),[(0.,0.,0.)])
        P=evaluate(obj,h,"plan");state=evaluate(obj,h,"state")["verts"];attrs=P["attrs"]
        actual=list(zip(attrs.get(z.MAP_X,[]),attrs.get(z.MAP_S,[]),attrs.get(z.GUIDE_TAG,[]),attrs.get(z.SUPPORT_ROLE,[])))
        m=attrs.get(z.MAP_ROLE,[])
        row=dict(trial=j,base=base,support=support,expected=want,actual=actual,actual_state=state)
        try:
            assert state==[(float(want_ok),0.,0.)],state
            assert len(P["verts"])==len(want)==len(actual),(P,actual,want)
            for (x,s,tag,bit),(X,S,T,B),maprole in zip(actual,want,m):
                assert abs(x-X)<2e-7 and abs(s-S)<2e-7 and (tag,bit)==(T,B),(actual,want)
                assert maprole==(16 if tag else 0),(actual,m)
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError) as exc:
            row.update(status="FAIL",reason=str(exc));failed.append(row)
        print("ZB_FOLLOW_UNION_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not failed,[(r["trial"],r["reason"]) for r in failed]
    return dict(native_cases=len(cases),expected_blocked=1)


def follow_profile_pipeline():
    """Actual selected sliced/deformed meshes, after-Margins gap coordinates,
    native UV and material transfer, and a separate independent mapping oracle.
    """
    h=fit_snap_fixture(integrated=True,follow=True)
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=0.,snap=True,rule=1,manual=True,width=25.,bias=.2,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False,
        start=True,end=True,g0=.25,g1=.375)
    trials=[
        ("two independent gaps",{},False,1,True),
        ("start only",dict(end=False,g1=9.),False,1,True),
        ("end only",dict(start=False,g0=9.,angle=-math.pi/2,bend_mode=1,depth=.04),False,1,True),
        ("zero gaps",dict(g0=0.,g1=0.),False,1,True),
        ("negative gaps",dict(g0=-.125,g1=-.375),False,1,True),
        ("clamped endpoints",dict(g0=2.,g1=3.),False,1,True),
        ("clamped endpoints with actual tails",dict(g0=2.,g1=3.),True,1,True),
        ("actual After margins",dict(m0=.125,m1=.125,f0=1.11,f1=1.11,width=15.,bend_mode=1),False,1,True),
        ("near coincident original islands",dict(f0=1.24,f1=1.24,width=-15.),False,2,True),
        ("zero angle and optimization",dict(angle=0.,f0=.6,f1=.6,width=0.,bias=0.,optimize=True),False,1,True),
        ("invalid upstream mapping",dict(width=-100.),False,1,False)
    ]
    failed=[];defined=blocked=0;maxerr=0.;added=0
    for j,(name,patch,tails,n_islands,want_ok) in enumerate(trials):
        v=dict(base,**patch);a,b=v["a"],v["b"];lo,hi=(a-.25,b+.25) if tails else (a,b)
        V=[];F=[]
        for k in range(n_islands):
            y0=-.125+2e-7*k;y1=.125+2e-7*k;off=len(V)
            V.extend(((lo,y0,0.),(hi,y0,0.),(hi,y1,0.),(lo,y1,0.)));F.append(tuple(off+n for n in range(4)))
        obj=mesh("Follow Profile "+name,V,F);src=obj.data
        parent=src.attributes.new("ZB_TestParent","INT","FACE");uv=src.uv_layers.new(name="Island UV")
        for f in src.polygons:
            parent.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("Follow material "+str(j)+" "+str(f.index));src.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                x,y,_=src.vertices[src.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.25,y+f.index*.5)
        P=evaluate(obj,h,"plan",**v);D=evaluate(obj,h,"support_rows",**v);state=evaluate(obj,h,"pipeline_state",**v)["verts"]
        ds=evaluate(obj,h,"support_state",**v)["verts"]
        sliced=evaluated_layers(obj,h,"sliced",**v);final=evaluated_layers(obj,h,"mesh",**v)
        row=dict(trial=j,name=name,patch=patch,plan=P["attrs"],support=D["attrs"],state=state,diagnostics=ds)
        try:
            if not want_ok:
                assert state==[(0.,0.,0.)] and not P["verts"] and not D["verts"] and not sliced["verts"] and not final["verts"],row
                blocked+=1
            else:
                assert state==[(1.,1.,1.)],row
                G=evaluate(obj,h,"guide",**v);S=G["attrs"][z.MAP_S];tags=G["attrs"][z.GUIDE_TAG]
                A=next(s for s,t in zip(S,tags) if t&2);B=next(s for s,t in zip(S,tags) if t&4);L=S[-1]
                ms=evaluate(obj,h,"state",**v)["verts"];f0,f1=ms[1][:2]
                X,Y,forward,inverse=fixed_mapping_oracle(a,b,0.,L,f0,f1,A,B,v["width"],v["bias"])
                requested=[v["g0"],v["g1"]];active=[v["start"],v["end"]];limit=[A,L-B]
                gap=[max(0.,min(r,m)) if on else 0. for on,r,m in zip(active,requested,limit)]
                flags=[float(on and r!=g) for on,r,g in zip(active,requested,gap)]
                assert max(abs(x-y) for x,y in zip(ds[0],gap+[1.]))<2e-6,(ds,gap)
                assert ds[1]==tuple(flags+[0.]),(ds,flags)
                wanted=[(t,inverse(t),bit) for g,t,bit in zip(gap,(A-gap[0],B+gap[1]),(1,2)) if g>0.]
                actual=list(zip(D["attrs"].get(z.MAP_S,[]),D["attrs"].get(z.MAP_X,[]),D["attrs"].get(z.SUPPORT_ROLE,[])))
                assert len(actual)==len(wanted),(actual,wanted)
                assert all(abs(s-t)<2e-6 and abs(x-y)<4e-6 and bit==want for (s,x,bit),(t,y,want) in zip(actual,wanted)),(actual,wanted)
                # The base plan is unchanged. Calculate expected union externally
                # from the baseline no-support evaluation and the reference inverse.
                baseline=evaluate(obj,h,"plan",**dict(v,start=False,end=False))
                bx=baseline["attrs"].get(z.MAP_X,[]);bt=baseline["attrs"].get(z.GUIDE_TAG,[]);bm=baseline["attrs"].get(z.MAP_ROLE,[])
                expected=[(x,t,m,0) for x,t,m in zip(bx,bt,bm)]
                for _,x,bit in wanted:
                    if lo+1e-7<x<hi-1e-7:
                        matches=[n for n,r in enumerate(expected) if abs(r[0]-x)<=z.EPS_GUIDE]
                        assert len(matches)<=1
                        if matches:
                            n=matches[0];xx,t,m,bits=expected[n];expected[n]=(xx,t,m,bits|bit)
                        else:expected.append((x,0,0,bit));added+=1
                expected.sort()
                px=P["attrs"].get(z.MAP_X,[]);pbits=P["attrs"].get(z.SUPPORT_ROLE,[])
                have=list(zip(px,P["attrs"].get(z.GUIDE_TAG,[]),P["attrs"].get(z.MAP_ROLE,[]),pbits))
                assert len(have)==len(expected),(have,expected)
                assert all(abs(x-y)<4e-6 and r==s for (x,*r),(y,*s) in zip(have,expected)),(have,expected)
                assert len(sliced["verts"])==2*(len(px)+2)*n_islands and len(sliced["faces"])==(len(px)+1)*n_islands,(len(sliced["verts"]),len(sliced["faces"]),px)
                assert len(components(sliced))==n_islands
                assert all(not(min(sliced["verts"][j][0] for j in f)<x-z.EPS_MERGE and max(sliced["verts"][j][0] for j in f)>x+z.EPS_MERGE)
                    for x in px for f in sliced["faces"])
                # Same topology and inherited layers after deformation, including
                # per-original-island provenance and actual UV interpolation.
                assert sliced["faces"]==final["faces"] and sliced["edges"]==final["edges"]
                assert sliced["materials"]==final["materials"] and sliced["uv"]==final["uv"] and sliced["parent"]==final["parent"]
                for face,k,uvs,mat in zip(sliced["faces"],sliced["parent"],sliced["uv"],sliced["materials"]):
                    assert mat==src.materials[k-1].name
                    for n,uv_ in zip(face,uvs):
                        x,y,_=sliced["verts"][n]
                        assert math.dist(uv_,(x+(k-1)*.25,y+(k-1)*.5))<2e-5
                guide=[(complex(p[0],p[1]),t) for p,t in zip(G["verts"],tags)]
                oracle=deformation_oracle(guide,v["bend_mode"],v["angle"],v["depth"],forward)
                err=max(math.dist(p,oracle(s)) for p,s in zip(final["verts"],sliced["verts"]));assert err<3e-5
                maxerr=max(maxerr,err);defined+=1;row.update(vertices=len(final["verts"]),max_error=err)
            row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,ValueError,StopIteration) as exc:
            row.update(status="FAIL",reason=str(exc),trace=traceback.format_exc(limit=5));failed.append(row)
        print("ZB_FOLLOW_PIPELINE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not failed,[(r["trial"],r["reason"]) for r in failed]
    return dict(native_cases=len(trials),defined=defined,expected_blocked=blocked,added_support_count=added,max_error=maxerr)


def planar_triangle_cut():
    """Native arbitrary canonical XY planes and an exact face-crossing no-op."""
    cut=z.build_axis_cut(bpy,planar=True);repeat=z.build_planar_support_repeat(bpy,cut)
    cut.finish();repeat.finish()
    cases=[
        ("X plane",(1.,0.),(.25,),False,True),
        ("Y plane",(0.,1.),(.25,),False,True),
        ("oblique",(0.6,0.8),(0.,),False,True),
        ("reversed oblique",(-0.8,0.6),(.25,),False,True),
        ("two oblique cuts",(.6,.8),(-.25,.5),False,True),
        ("outside plane",(1.,0.),(1.5,),False,False),
        ("existing edge",(1.,0.),(0.,),True,False),
        ("existing edge diagonal",(.6,.8),(0.,),True,False),
    ]
    fail=[];maxuv=0.;defined=0;noops=0
    for j,(name,(nx,ny),positions,split,want_cut) in enumerate(cases):
        # Source points from independently specified orthogonal coordinates, no
        # GN coordinate transformation on authored geometry.
        origin=(.25,-.125,0.) if nx or ny else (0.,0.,0.)
        def point(t,u):return (origin[0]+nx*t-ny*u,origin[1]+ny*t+nx*u,0.)
        xs=(-1.,0.,1.) if split else (-1.,1.)
        V=[point(t,u) for t in xs for u in (-.125,.125)]
        F=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(len(xs)-1)]
        obj=mesh("Planar triangle "+name,V,F);m=obj.data
        marker=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV")
        for i,f in enumerate(m.polygons):
            marker.data[i].value=i+1;mat=bpy.data.materials.new("Planar material "+str(j)+" "+str(i));m.materials.append(mat);f.material_index=i
            for k in f.loop_indices:
                x,y,_=m.vertices[m.loops[k].vertex_index].co;uv.data[k].uv=(x+i*.5,y+i*.25)
        h,i,o=z.stage(bpy,"Explicit Planar planes fixture",(("geo","Geometry","GEO"),),(("mesh","Planar mesh","GEO"),))
        rows=[]
        for k,x in enumerate(positions):
            n=h.node("Plane record "+str(k),"GeometryNodeMeshLine");h.wire(n,Count=1)
            row=z.store_point(h,"Plane origin "+str(k),h.output(n,"Mesh"),z.SUPPORT_P,"FLOAT_VECTOR",point(x,0.))
            row=z.store_point(h,"Plane normal "+str(k),row,z.SUPPORT_N,"FLOAT_VECTOR",(nx,ny,0.))
            rows.append(row)
        ret=h.call("Same production Planar Repeat",repeat,geo=i["geo"],planes=h.join("Explicit planes",*rows),valid_in=True)
        h.put(h.ins(o,"mesh"),ret["mesh"]);h.finish()
        out=evaluated_layers(obj,h,"mesh")
        row=dict(trial=j,name=name,vertices=out["verts"],faces=out["faces"],expected_cut=want_cut)
        try:
            old=[tuple(v.co) for v in m.vertices]
            assert all(oldp in out["verts"] for oldp in old),("Authored coordinate changed",old,out["verts"])
            if not want_cut:
                assert out["verts"]==old and out["faces"]==[tuple(f.vertices) for f in m.polygons],out
                noops+=1
            else:
                # Each plane cuts opposite edges of this rectangle. An internal
                # support diagonal would introduce extra vertices or triangles.
                assert len(out["verts"]) == len(V) + 2*len(positions), row
                assert len(out["faces"]) == len(F) + len(positions), row
                assert all(len(face) == 4 for face in out["faces"]), row
                for t in positions:
                    ps=point(t,0.)
                    signed=lambda p:nx*(p[0]-ps[0])+ny*(p[1]-ps[1])
                    assert all(not(min(signed(out["verts"][k]) for k in f)<-z.EPS_MERGE and max(signed(out["verts"][k]) for k in f)>z.EPS_MERGE) for f in out["faces"])
                    seam=[p for p in out["verts"] if abs(signed(p))<=z.EPS_MERGE]
                    assert len(seam)>=2 and max(math.dist(a,b) for a in seam for b in seam)>.2,(t,seam,out["verts"])
                assert len(components(out))==1
                defined+=1
            err=0.
            for f,id_,us,mat in zip(out["faces"],out["parent"],out["uv"],out["materials"]):
                assert mat==m.materials[id_-1].name
                for k,val in zip(f,us):
                    x,y,_=out["verts"][k];err=max(err,math.dist(val,(x+(id_-1)*.5,y+(id_-1)*.25)))
            assert err<2e-5;maxuv=max(maxuv,err);row.update(status="PASS",max_uv_error=err)
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row.update(status="FAIL",reason=str(exc),trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_PLANAR_TRIANGLE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=len(cases),actual_cuts=defined,unchanged_noops=noops,max_uv_error=maxuv)


def planar_support_pipeline():
    """Full candidate before Finalize; original islands stay isolated across
    BOTH cut call sites, and Planar uses final-space shoulder planes.
    """
    h=fit_snap_fixture(integrated=True,follow=True,planar=True)
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=0.,snap=True,rule=1,manual=True,width=25.,bias=.2,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False,
        start=True,end=True,g0=.25,g1=.375,placement=0)
    trials=[
        ("both Planar",{},1,False,2,True),
        ("only Start",dict(end=False),1,False,1,True),
        ("negative Uniform End",dict(start=False,angle=-math.pi/2,bend_mode=1,depth=.04),1,False,1,True),
        ("zero gap",dict(g0=0.,g1=0.),1,False,0,True),
        ("clamped to actual ends",dict(g0=2.,g1=2.),1,False,0,True),
        ("already sliced actual tails",dict(g0=2.,g1=2.),1,True,0,True),
        ("After-Margins Planar",dict(m0=.125,m1=.125,f0=1.11,f1=1.11,width=15.,bend_mode=1),1,False,2,True),
        ("two near-coincident islands",dict(f0=1.24,f1=1.24,width=-15.),2,False,2,True),
        ("oblique End shoulder",dict(angle=.7,start=False,profile=.5,segments=6),1,False,1,True),
        ("same Follow Profile mode",dict(placement=1),1,False,2,True),
        ("invalid upstream",dict(width=-100.),1,False,0,False)
    ]
    fail=[];defined=blocked=0;maxuv=0.
    for j,(name,patch,n_islands,tails,ncut,want_ok) in enumerate(trials):
        v=dict(base,**patch);a,b=v["a"],v["b"];lo,hi=(a-.25,b+.25) if tails else (a,b)
        V=[];F=[]
        for k in range(n_islands):
            y0=-.125+2e-7*k;y1=.125+2e-7*k;off=len(V)
            V.extend(((lo,y0,0.),(hi,y0,0.),(hi,y1,0.),(lo,y1,0.)));F.append(tuple(off+n for n in range(4)))
        obj=mesh("Planar support "+name,V,F);src=obj.data
        parent=src.attributes.new("ZB_TestParent","INT","FACE");uv=src.uv_layers.new(name="Island UV")
        for f in src.polygons:
            parent.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("Planar support material "+str(j)+" "+str(f.index));src.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                x,y,_=src.vertices[src.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.25,y+f.index*.5)
        P=evaluate(obj,h,"plan",**v);D=evaluate(obj,h,"planes",**v);state=evaluate(obj,h,"pipeline_state",**v)["verts"]
        sliced=evaluated_layers(obj,h,"sliced",**v);final=evaluated_layers(obj,h,"mesh",**v)
        row=dict(trial=j,name=name,patch=patch,state=state,planes=D["attrs"],faces=len(final["faces"]),verts=len(final["verts"]))
        try:
            if not want_ok:
                assert state==[(0.,0.,0.)] and not P["verts"] and not final["verts"] and not D["verts"],row
                blocked+=1
            else:
                assert state==[(1.,1.,1.)],row
                off=dict(v,start=False,end=False)
                baseline=evaluated_layers(obj,h,"mesh",**off);bp=evaluate(obj,h,"plan",**off)
                assert len(final["faces"])>=len(baseline["faces"]),(baseline["faces"],final["faces"])
                if ncut:
                    assert len(final["faces"])>len(baseline["faces"]),(baseline["faces"],final["faces"])
                assert len(components(final))==n_islands
                if v["placement"]==1:
                    assert not D["verts"] and len(P["verts"])==len(bp["verts"])+ncut and len(sliced["faces"])==len(final["faces"])
                else:
                    assert P["verts"]==bp["verts"],(P["verts"],bp["verts"])
                    assert all(p in final["verts"] for p in baseline["verts"]),("Authored/intermediate vertices changed",baseline["verts"],final["verts"])
                    G=evaluate(obj,h,"guide",**v);S=G["attrs"][z.MAP_S];tags=G["attrs"][z.GUIDE_TAG];pts=G["verts"]
                    ia=next(k for k,t in enumerate(tags) if t&2);ib=next(k for k,t in enumerate(tags) if t&4)
                    A=S[ia];B=S[ib];L=S[-1]
                    want=[]
                    for start,on,req,limit,first,last,low,high in (
                        (True,v["start"],v["g0"],A,pts[0],pts[ia],0.,A),
                        (False,v["end"],v["g1"],L-B,pts[ib],pts[-1],B,L)):
                        gap=min(max(req,0.),limit) if on else 0.
                        if not gap:continue
                        t=A-gap if start else B+gap
                        k=(t-low)/(high-low)
                        delta=tuple(q-p for p,q in zip(first,last));norm=math.sqrt(sum(q*q for q in delta))
                        want.append((tuple(p+k*d for p,d in zip(first,delta)),tuple(d/norm for d in delta),1 if start else 2))
                    have=list(zip(D["attrs"].get(z.SUPPORT_P,[]),D["attrs"].get(z.SUPPORT_N,[]),D["attrs"].get(z.SUPPORT_ROLE,[])))
                    assert len(have)==len(want),(have,want)
                    for (p,n,bit),(q,m,w) in zip(have,want):
                        assert math.dist(p,q)<4e-6 and math.dist(n,m)<2e-6 and bit==w,(p,n,bit,q,m,w)
                        signed=lambda x:sum((u-v)*d for u,v,d in zip(x,q,m))
                        assert all(not(min(signed(final["verts"][k]) for k in face)<-z.EPS_MERGE and max(signed(final["verts"][k]) for k in face)>z.EPS_MERGE) for face in final["faces"])
                    # Pretriangulation can add a cut vertex on an internal
                    # diagonal. Its UV must remain finite and within the
                    # original face's UV hull; original corner UVs remain exact.
                    uv_by_parent={}
                    for id_,uvs in zip(baseline["parent"],baseline["uv"]):
                        uv_by_parent.setdefault(id_,[]).extend(uvs)
                    for face,id_,uvs,mat in zip(final["faces"],final["parent"],final["uv"],final["materials"]):
                        assert src.materials[id_-1].name==mat
                        lo=tuple(min(uv[k] for uv in uv_by_parent[id_]) for k in range(2))
                        hi=tuple(max(uv[k] for uv in uv_by_parent[id_]) for k in range(2))
                        for val in uvs:
                            assert all(math.isfinite(x) for x in val),(id_,val)
                            error=max(max(lo[k]-val[k],val[k]-hi[k],0.) for k in range(2))
                            assert error<2e-5,(id_,val,lo,hi,error)
                            maxuv=max(maxuv,error)
                defined+=1;row.update(status="PASS",baseline_faces=len(baseline["faces"]))
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,StopIteration) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_PLANAR_PIPELINE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=len(trials),defined=defined,expected_blocked=blocked,max_uv_error=maxuv)


def native_triangle_emitter():
    """Actual output edges and data, not the plan attribute as an oracle."""
    child=z.build_triangulation(bpy);child.finish()
    # Two shared-edge quads, concave quad, triangle, concave pentagon;
    # different cyclic ordering, original material and per-corner UV seams.
    V=[(0,0,0),(1,0,0),(2,0,0),(0,1,0),(1,1,0),(2,1,0),
       (4,0,0),(6,0,0),(4.5,.5,0),(4,2,0),
       (8,0,0),(9,0,0),(8,1,0),(10,0,0),(12,0,0),(12,2,0),(11,.7,0),(10,2,0)]
    F=[(0,1,4,3),(5,4,1,2),(6,7,8,9),(10,11,12),(13,14,15,16,17)]
    obj=mesh("Native D11 mixed FACE plan",V,F);m=obj.data
    ids=m.attributes.new("ZB_TestParent","INT","FACE")
    classes=m.attributes.new(z.TRI_PLAN,"INT","FACE")
    refs=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
    uv=m.uv_layers.new(name="Island UV")
    expected=[1,2,1,0,3]
    for f in m.polygons:
        ids.data[f.index].value=f.index+1
        classes.data[f.index].value=expected[f.index]
        mat=bpy.data.materials.new("D11 material "+str(f.index));m.materials.append(mat);f.material_index=f.index
        for j in f.loop_indices:
            x,y,zz=m.vertices[m.loops[j].vertex_index].co
            uv.data[j].uv=(x+f.index*.25,y-f.index*.125)
            refs.data[j].vector=(x,y,zz+f.index*.25)
    orig=[tuple(v.co) for v in m.vertices]
    source_edges={tuple(sorted(tuple(m.vertices[k].co) for k in e.vertices)) for e in m.edges}
    canonical_faces=[tuple(f.vertices) for f in m.polygons]
    diagonals={}
    for f,code in zip(m.polygons,expected):
        if code in (1,2):
            loop=list(f.vertices);diagonals[f.index+1]=tuple(sorted((orig[loop[code-1]],orig[loop[code+1]])))
    trials=[("OFF exact",False,1,False,None,True,False),
            ("OFF invalid method",False,99,False,None,True,False),
            ("Beauty mixed polygons",True,0,False,None,True,True),
            ("Symmetric certified emission",True,1,True,None,True,True),
            ("Alternate certified emission",True,2,True,None,True,True),
            ("Uncertified plan",True,1,False,None,True,False),
            ("Unknown method",True,99,True,None,True,False),
            ("Incomplete FACE class",True,2,True,(0,0),True,False),
            ("Invalid ngon diagonal",True,1,True,(4,2),True,False),
            ("Invalid triangle Beauty",True,2,True,(3,3),True,False),
            ("Invalid upstream",False,0,False,None,False,False),
            ("Missing actual FACE class",True,1,True,"missing",True,False)]
    def signed_area(points):
        return .5*sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1]))
    fail=[]
    for j,(name,enabled,method,cert,patch,upstream,triangles) in enumerate(trials):
        classes=m.attributes.get(z.TRI_PLAN)
        for k,value in enumerate(expected):classes.data[k].value=value
        if patch=="missing":m.attributes.remove(classes)
        elif patch:classes.data[patch[0]].value=patch[1]
        m.update()
        out=evaluated_layers(obj,child,"mesh",enabled=enabled,method=method,plan_valid=cert,valid_in=upstream)
        row=dict(trial=j,name=name,faces=len(out["faces"]),vertices=len(out["verts"]))
        try:
            if not upstream or (enabled and not triangles):
                assert not out["verts"] and not out["faces"],out
            else:
                assert Counter(out["verts"])==Counter(orig)
                edges={tuple(sorted(out["verts"][k] for k in e)) for e in out["edges"]}
                assert source_edges<=edges
                assert out["source_ref"] is not None
                if not enabled:
                    assert out["verts"]==orig and out["faces"]==canonical_faces and edges==source_edges,out
                by={}
                for face,id_,uvs,mat,refs_ in zip(out["faces"],out["parent"],out["uv"],out["materials"],out["source_ref"]):
                    points=[out["verts"][k] for k in face]
                    by.setdefault(id_,[]).append(points)
                    assert mat==m.materials[id_-1].name
                    assert all(p in [orig[k] for k in canonical_faces[id_-1]] for p in points)
                    for (x,y,zz),u,r in zip(points,uvs,refs_):
                        assert math.dist(u,(x+(id_-1)*.25,y-(id_-1)*.125))<1e-6
                        assert math.dist(r,(x,y,zz+(id_-1)*.25))<1e-6
                assert set(by)==set(range(1,len(F)+1))
                for id_,polys in by.items():
                    before=signed_area([orig[k] for k in canonical_faces[id_-1]])
                    if triangles:
                        assert len(polys)==len(F[id_-1])-2 and all(len(p)==3 for p in polys)
                    assert all(signed_area(p)*before>0 for p in polys)
                    assert abs(sum(signed_area(p) for p in polys)-before)<1e-6
                    if triangles and method in (1,2) and id_ in diagonals:
                        counts=Counter(tuple(sorted((a,b))) for poly in polys for a,b in zip(poly,poly[1:]+poly[:1]))
                        assert {e for e,n in counts.items() if n==2}=={diagonals[id_]},(id_,counts,diagonals)
                assert len(out["parent"])==len(out["faces"])
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        finally:
            if patch=="missing":m.attributes.new(z.TRI_PLAN,"INT","FACE")
        print("ZB_TRIANGLE_EMIT_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["name"],r["reason"]) for r in fail]
    return dict(native_cases=len(trials),actual_triangle_emissions=3,exact_bypasses=2,expected_blocked=7)


def triangle_source_lineage():
    """Real D08->D09->D10->D11 chain; affine authored UV independent test oracle.
    Source reference is not reconstructed from final deformed coordinates.
    """
    h=fit_snap_fixture(integrated=True,follow=True,planar=True)
    emit=z.build_triangulation(bpy);emit.finish()
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=0.,snap=True,rule=1,manual=True,width=25.,bias=.2,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False,
        start=True,end=True,g0=.25,g1=.375,placement=0)
    trials=[("Planar positive",{},1),("Planar negative Uniform",dict(angle=-math.pi/2,bend_mode=1,depth=.04),1),
        ("Follow Profile",dict(placement=1),1),("Two original islands",dict(f1=1.24,width=-15.),2),
        ("Supports off",dict(start=False,end=False),1)]
    fail=[]
    for j,(name,patch,n_islands) in enumerate(trials):
        v=dict(base,**patch);V=[];F=[]
        for k in range(n_islands):
            off=len(V);y=-.125+k*2e-7
            V.extend(((0,y,0),(3,y,0),(3,y+.25,0),(0,y+.25,0)))
            F.append(tuple(off+k for k in range(4)))
        obj=mesh("D11 reference "+name,V,F);m=obj.data
        ids=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV")
        for f in m.polygons:
            ids.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("D11 lineage "+str(j)+" "+str(f.index));m.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                x,y,_=m.vertices[m.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.25,y+f.index*.5)
        before=evaluated_layers(obj,h,"mesh",**v)
        # Native full candidate connects actual output, not a reconstructed mesh.
        w,i,o=z.stage(bpy,"D11 native integrated fixture",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
        actual=w.call("Actual sliced deformed and supported candidate",h,geo=i["geo"],**v)
        t=w.call("Apply native Beauty after supports",emit,geo=actual["mesh"],valid_in=True,enabled=True,method=0,plan_valid=False)
        w.put(w.ins(o,"mesh"),t["mesh"]);w.finish()
        out=evaluated_layers(obj,w,"mesh")
        row=dict(trial=j,name=name,polygon_count=len(before["faces"]),triangle_count=len(out["faces"]))
        try:
            assert before["faces"] and out["faces"]
            assert Counter(before["verts"])==Counter(out["verts"])
            assert len(out["faces"])==sum(len(f)-2 for f in before["faces"])
            assert all(len(f)==3 for f in out["faces"])
            assert len(components(out))==n_islands
            err=0.;nonzero=0
            for result in (before,out):
                assert result["source_ref"] is not None and len(result["source_ref"])==len(result["faces"])
                for face,id_,uvs,refs_,mat in zip(result["faces"],result["parent"],result["uv"],result["source_ref"],result["materials"]):
                    assert mat==m.materials[id_-1].name
                    for k,(u,w0),q in zip(face,uvs,refs_):
                        err=max(err,math.dist(q,(u-(id_-1)*.25,w0-(id_-1)*.5,0.)))
                        nonzero+=math.dist(q,result["verts"][k])>1e-3
            assert err<2e-5 and nonzero>0,(err,nonzero,before,out)
            row.update(status="PASS",max_source_reference_error=err,nonidentity_corners=nonzero)
        except (AssertionError,KeyError,ValueError,IndexError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_TRIANGLE_LINEAGE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["name"],r["reason"]) for r in fail]
    return dict(native_cases=len(trials),source_reference_domain="CORNER",analytic_inverse_used=False)


def quad_cycle_witness():
    """Known geometric labels and independent exhaustive oracle by actual loop order."""
    child=z.build_quad_cycle_witness(bpy);child.finish()
    # A source plane X=2, independent final plane Y=-3.
    def rs(p):return (4-p[0],p[1],p[2])
    def rf(p):return (p[0],-6-p[1],p[2])
    V=[];F=[];source=[];labels=[]
    def append(label,pre,post,order):
        off=len(V);V.extend(post);F.append(tuple(off+k for k in order));source.append(pre);labels.append(label)
    # Inject nontrivial final corner ordering and source/final correspondence;
    # labels are authored directly, not inferred from solver.
    def pair(tag,z0,patch=None,dup=False):
        pre=[(3,0,z0),(4,0,z0),(4,1,z0),(3,1,z0)]
        post=[(0,-1,z0),(1,-1,z0),(2,0,z0),(0,0,z0)]
        append(tag+" A",pre,post,(2,3,0,1))
        P=[rs(p) for p in pre];Q=[rf(p) for p in post]
        if patch=="source":P[0]=(P[0][0]+.1,P[0][1],P[0][2])
        elif patch=="final":Q[0]=(Q[0][0]+.1,Q[0][1],Q[0][2])
        elif patch=="wrong cycle":Q=Q[1:]+Q[:1]
        elif patch=="jitter":Q[0]=(Q[0][0]+2e-6,Q[0][1],Q[0][2])
        append(tag+" B",P,Q,(1,0,3,2))
        if dup:append(tag+" duplicate",P,Q,(3,2,1,0))
    pair("pair",0)
    pair("final broken",1,"final")
    pair("source broken",2,"source")
    pair("joint reversal broken",3,"wrong cycle")
    pair("duplicate target",4,dup=True)
    pair("jitter",5,"jitter")
    pre=[(1,0,6),(3,0,6),(3,1,6),(1,1,6)]
    post=[(0,-4,6),(0,-2,6),(1,-2,6),(1,-4,6)]
    append("central self",pre,post,(3,0,1,2))
    # Same source/final coordinate sets but cyclic orientation not a reversal.
    pre=[(3,0,7),(4,0,7),(4,1,7),(3,1,7)]
    post=[(0,-1,7),(1,-1,7),(2,0,7),(0,0,7)]
    append("same direction A",pre,post,(0,1,2,3))
    append("same direction B",list(map(rs,pre)),list(map(rf,post)),(1,2,3,0))
    append("triangle",[(3,0,8),(4,0,8),(4,1,8)],[(0,-1,8),(1,-1,8),(2,0,8)],(0,1,2))
    # Dyadic offsets survive float32 exactly: one reverse shift at zero
    # distance but four shifts inside the experimental tolerance.
    d=2.**-18
    pre=[(3,0,9),(3+d,0,9),(3+d,d,9),(3,d,9)]
    post=[(0,-1,9),(d,-1,9),(d,-1+d,9),(0,-1+d,9)]
    append("multishift A",pre,post,(0,1,2,3))
    append("multishift B",list(map(rs,pre)),list(map(rf,post)),(1,0,3,2))
    o=mesh("Joint quad correspondence fixture",V,F)
    m=o.data;ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
    # source corners follow actual final polygon indices, not any reordered face IDs
    for f in m.polygons:
        off=sum(len(q) for q in source[:f.index])
        for k in f.loop_indices:ref.data[k].vector=source[f.index][m.loops[k].vertex_index-off]
    A=[[(tuple(ref.data[k].vector),tuple(m.vertices[m.loops[k].vertex_index].co)) for k in f.loop_indices] for f in m.polygons]
    fail=[]
    for j,tol in enumerate((0.,1e-5)):
        wanted=[]
        for cycle in A:
            matches=[]
            if len(cycle)==4:
                for b,other in enumerate(A):
                    if len(other)!=4:continue
                    for shift in range(4):
                        if all(math.dist(rs(p),other[(shift-k)%4][0])<=tol and math.dist(rf(q),other[(shift-k)%4][1])<=tol
                            for k,(p,q) in enumerate(cycle)):matches.append((b,shift))
            wanted.append(matches)
        out=evaluate(o,child,"mesh",source_sum=4.,origin=(0,-3,0),normal=(0,1,0),tol=tol)
        attrs=out["attrs"]
        rows=[]
        try:
            assert out["faces"]==[tuple(f.vertices) for f in m.polygons] and out["verts"]==[tuple(v.co) for v in m.vertices]
            actual_counts=attrs[z.TRI_MATCH_COUNT];actual_faces=attrs[z.TRI_MATCH_FACE];actual_shift=attrs[z.TRI_MATCH_SHIFT];actual_recip=attrs[z.TRI_MATCH_RECIPROCAL]
            assert len(actual_counts)==len(A)
            for k,options in enumerate(wanted):
                reciprocal=False
                if len(options)==1:
                    b,shift=options[0];reciprocal=wanted[b]==[(k,shift)]
                row=dict(trial=j,tol=tol,face=k,label=labels[k],expected_matches=options,
                    actual_count=actual_counts[k],actual_candidate=actual_faces[k],actual_shift=actual_shift[k],
                    expected_reciprocal=reciprocal,actual_reciprocal=actual_recip[k])
                rows.append(row)
                assert actual_counts[k]==len(options) and bool(actual_recip[k])==reciprocal,row
                if len(options)==1:assert (actual_faces[k],actual_shift[k])==options[0],row
            # Labels independently authored to prevent an empty oracle passing.
            assert bool(actual_recip[labels.index("pair A")])
            assert bool(actual_recip[labels.index("central self")])
            assert not bool(actual_recip[labels.index("duplicate target A")])
            assert bool(actual_recip[labels.index("jitter A")])==(tol>0)
            k=labels.index("multishift A")
            assert actual_counts[k]==(4 if tol>0 else 1) and bool(actual_recip[k])==(tol==0)
            row=dict(trial=j,status="PASS",tol=tol,faces=rows)
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row=dict(trial=j,status="FAIL",tol=tol,reason=str(exc),faces=rows,trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_QUAD_WITNESS_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=2,faces=len(A),diagnostic_tolerances_only=True,matched_plan_emitted=False)


def quad_diagonal_witness():
    """Geometry-certified common diagonal masks, independent authored valid edges."""
    pairing=z.build_quad_cycle_witness(bpy);pairing.finish()
    child=z.build_quad_diagonal_witness(bpy);child.finish()
    stages,i,o=z.stage(bpy,"D11 native pairing to planar feasibility",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
    a=stages.call("Find actual reciprocal cycles",pairing,geo=i["geo"],source_sum=0.,origin=(0,0,0),normal=(1,0,0),tol=0.)
    D=stages.call("Actual common feasible quad diagonals",child,geo=a["mesh"],tol=0.)
    stages.put(stages.ins(o,"mesh"),D["mesh"]);stages.finish()
    V=[];F=[];labels=[];expected=[];partners=[]
    def R(p):return (-p[0],p[1],p[2])
    def edge(p,q):return tuple(sorted((tuple(p),tuple(q))))
    def append(label,pts,order,diags,mate):
        off=len(V);V.extend(pts);F.append(tuple(off+k for k in order));labels.append(label)
        expected.append({edge(pts[x],pts[y]) for x,y in diags})
        partners.append(mate)
    both=((0,2),(1,3));first=((0,2),)
    def pair(label,pts,diags):
        A=len(F);append(label+" A",pts,(2,3,0,1),diags,A+1)
        append(label+" B",list(map(R,pts)),(1,0,3,2),diags,A)
    pair("convex",[(2,0,0),(4,0,0),(4,2,0),(2,2,0)],both)
    pair("concave",[(2,0,1),(4,0,1),(2.5,.5,1),(2,2,1)],first)
    pair("vertical XZ",[(2,5,0),(4,5,0),(4,5,2),(2,5,2)],both)
    pair("warped",[(2,0,5),(4,0,5),(4,2,5.25),(2,2,5)],())
    append("central diagonal swap",[(-2,0,10),(2,0,10),(2,2,10),(-2,2,10)],(0,1,2,3),both,len(F))
    append("central diagonals invariant",[(0,0,11),(2,1,11),(0,2,11),(-2,1,11)],(1,2,3,0),both,len(F))
    append("central concave",[(0,0,12),(2,2,12),(0,1,12),(-2,2,12)],(2,3,0,1),first,len(F))
    pair("bow tie",[(2,0,15),(4,2,15),(2,2,15),(4,0,15)],())
    append("triangle",[(1,0,16),(2,0,16),(1,1,16)],(0,1,2),(),None)
    obj=mesh("Native quad common diagonal masks",V,F);m=obj.data
    r=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
    for k,l in enumerate(m.loops):r.data[k].vector=m.vertices[l.vertex_index].co
    out=evaluate(obj,stages,"mesh");A=out["attrs"]
    assert out["faces"]==[tuple(f.vertices) for f in m.polygons] and out["verts"]==[tuple(v.co) for v in m.vertices]
    rows=[];fail=[]
    for f in m.polygons:
        k=f.index;pts=[tuple(m.vertices[x].co) for x in f.vertices]
        actual_diags=[edge(pts[0],pts[2]),edge(pts[1],pts[3])] if len(pts)==4 else []
        own=sum(1<<j for j,d in enumerate(actual_diags) if d in expected[k])
        mate=partners[k]
        common=sum(1<<j for j,d in enumerate(actual_diags) if d in expected[k] and mate is not None and edge(*map(R,d)) in expected[mate])
        selfmask=sum(1<<j for j,d in enumerate(actual_diags) if d in expected[k] and k==mate and edge(*map(R,d))==d)
        row=dict(face=k,name=labels[k],expected_own=own,expected_common=common,expected_invariant=selfmask,
            own=A[z.TRI_DIAG_MASK][k],common=A[z.TRI_COMMON_MASK][k],invariant=A[z.TRI_SELF_MASK][k],scope=A[z.TRI_DIAG_SCOPE][k])
        try:
            assert row["own"]==own and row["common"]==common and row["invariant"]==selfmask and bool(row["scope"])==bool(own),row
            if mate is not None and own:assert A[z.TRI_MATCH_RECIPROCAL][k] and A[z.TRI_MATCH_FACE][k]==mate,row
            row["status"]="PASS"
        except AssertionError as exc:row.update(status="FAIL",reason=str(exc));fail.append(row)
        rows.append(row);print("ZB_QUAD_DIAGONAL_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,fail
    return dict(native_cases=len(F),valid_planar_quads=sum(bool(x) for x in expected),nonplanar_or_degenerate_not_classified=True,quality_policy_selected=False)


def forced_quad_symmetry():
    """Actual selected geometry, no authored diagonal class or face match IDs."""
    pair=z.build_quad_cycle_witness(bpy);feas=z.build_quad_diagonal_witness(bpy);emit=z.build_triangulation(bpy)
    for stage_ in (pair,feas,emit):stage_.finish()
    child=z.build_forced_quad_symmetry(bpy,pair,feas,emit);child.finish()
    trials=[("mirrored concave pair",("concave",),True,True),
        ("central unique invariant",("central",),True,True),
        ("pair center and existing triangle",("concave","central","triangle"),True,True),
        ("triangle only",("triangle",),True,True),
        ("unresolved two choices",("convex",),True,False),
        ("central swap",("central_swap",),True,False),
        ("unmatched concave",("unmatched",),True,False),
        ("nonplanar pair",("warped",),True,False),
        ("ngon not yet implemented",("ngon",),True,False),
        ("invalid upstream",("concave",),False,False),
        ("no partial output",("concave","convex"),True,False)]
    def edge(a,b):return tuple(sorted((tuple(a),tuple(b))))
    def R(p):return (-p[0],p[1],p[2])
    fail=[]
    for j,(name,shapes,valid,want) in enumerate(trials):
        V=[];F=[];expected=[]
        def append(pts,order,diag=None):
            offset=len(V);V.extend(pts);F.append(tuple(offset+k for k in order))
            expected.append(edge(pts[diag[0]],pts[diag[1]]) if diag else None)
        for k,shape in enumerate(shapes):
            h=3*k
            if shape in ("concave","unmatched"):
                pts=[(2,0,h),(4,0,h),(2.5,.5,h),(2,2,h)]
                append(pts,(2,3,0,1),(0,2))
                if shape=="concave":append(list(map(R,pts)),(1,0,3,2),(0,2))
            elif shape=="central":
                append([(0,0,h),(2,2,h),(0,1,h),(-2,2,h)],(1,2,3,0),(0,2))
            elif shape=="triangle":append([(5,0,h),(6,0,h),(5,1,h)],(0,1,2))
            elif shape in ("convex","warped"):
                pts=[(2,0,h),(4,0,h),(4,2,h+(.25 if shape=="warped" else 0)),(2,2,h)]
                append(pts,(0,1,2,3));append(list(map(R,pts)),(0,3,2,1))
            elif shape=="central_swap":append([(-2,0,h),(2,0,h),(2,2,h),(-2,2,h)],(0,1,2,3))
            elif shape=="ngon":append([(1,0,h),(3,0,h),(4,1,h),(2,3,h),(1,1,h)],(0,1,2,3,4))
        obj=mesh("Forced true symmetry "+name,V,F);m=obj.data
        marker=m.attributes.new("ZB_TestParent","INT","FACE");refs=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER");uv=m.uv_layers.new(name="Island UV")
        for f in m.polygons:
            marker.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("Forced D11 "+str(j)+" "+str(f.index));m.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                x,y,zz=m.vertices[m.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.5,y-f.index*.25)
                # Independently authored pre-deform lineage with different Y.
                refs.data[k].vector=(x,2*y+.125,zz)
        out=evaluated_layers(obj,child,"mesh",valid_in=valid,source_sum=0.,origin=(0,0,0),normal=(1,0,0),match_tol=0.,plane_tol=0.)
        row=dict(trial=j,name=name,expected_result=want,vertices=len(out["verts"]),faces=len(out["faces"]))
        try:
            if not want:assert not out["verts"] and not out["faces"],out
            else:
                assert Counter(out["verts"])==Counter(tuple(v.co) for v in m.vertices)
                assert len(out["faces"])==sum(len(f)-2 for f in F) and all(len(f)==3 for f in out["faces"])
                assert out["source_ref"] is not None
                orig_edges={edge(*(m.vertices[k].co for k in e.vertices)) for e in m.edges}
                result_edges={edge(*(out["verts"][k] for k in e)) for e in out["edges"]}
                assert result_edges-orig_edges=={d for d in expected if d is not None} and orig_edges<=result_edges,(expected,result_edges-orig_edges)
                grouped={}
                for f,id_,us,mat,ref in zip(out["faces"],out["parent"],out["uv"],out["materials"],out["source_ref"]):
                    grouped.setdefault(id_,[]).append(f)
                    assert mat==m.materials[id_-1].name
                    for k,u,r in zip(f,us,ref):
                        x,y,zz=out["verts"][k]
                        assert math.dist(u,(x+(id_-1)*.5,y-(id_-1)*.25))<1e-6 and math.dist(r,(x,2*y+.125,zz))<1e-6
                assert set(grouped)==set(range(1,len(F)+1))
                for id_,faces in grouped.items():
                    assert len(faces)==len(F[id_-1])-2
                    edges=Counter(edge(out["verts"][k],out["verts"][f[(q+1)%len(f)]]) for f in faces for q,k in enumerate(f))
                    assert {d for d,count in edges.items() if count==2}==({expected[id_-1]} if expected[id_-1] else set())
                    def signed(points):
                        return .5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(points,points[1:]+points[:1]))
                    before=signed([tuple(m.vertices[k].co) for k in m.polygons[id_-1].vertices])
                    after=[signed([out["verts"][k] for k in f]) for f in faces]
                    assert all(x*before>0 for x in after) and abs(sum(after)-before)<1e-6,(id_,before,after)
            row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_FORCED_SYMMETRY_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["name"],r["reason"]) for r in fail]
    return dict(native_cases=len(trials),actual_symmetric_emissions=3,existing_triangle_only=1,expected_scope_blocks=7)


def native_beauty_witness():
    """Compare the native emitted diagonal with a separate actual edge witness."""
    child=z.build_quad_beauty_witness(bpy);child.finish()
    fail=[];nquad=0;choices=Counter()
    for j in range(4):
        rng=random.Random(2030+j)
        V=[];F=[]
        def append(pts,order):
            off=len(V);V.extend(pts);F.append(tuple(off+k for k in order))
        # Mixed polygon topology, adjacent faces with seams, and disconnected
        # mirror pairs, arbitrary cyclic starts and source index permutation.
        V.extend([(0,0,0),(1,0,0),(2,0,0),(0,1,0),(1,1,0),(2,1,0)])
        F.extend([(0,1,4,3),(1,2,5,4)])
        for k in range(16):
            x=(k+1)*4
            pts=[(x,0,1),(x+2,0,1),(x+(2 if k%3==0 else .5),(.5 if k%3==1 else 2),1),(x,2,1)]
            for mirrored in (False,True):
                Q=[(-a,b,c) for a,b,c in pts] if mirrored else pts
                cycle=[3,2,1,0] if mirrored else [0,1,2,3]
                if k%4==0:Q=[(a,b,c+(0.25 if m==2 else 0)) for m,(a,b,c) in enumerate(Q)]
                shift=rng.randrange(4);append(Q,cycle[shift:]+cycle[:shift])
        append([(1,0,3),(2,0,3),(1,1,3)],(0,1,2))
        append([(4,0,3),(6,0,3),(6,2,3),(5,1,3),(4,2,3)],(2,3,4,0,1))
        vertex_order=list(range(len(V)));rng.shuffle(vertex_order)
        inverse={old:new for new,old in enumerate(vertex_order)}
        V=[V[k] for k in vertex_order];F=[tuple(inverse[k] for k in f) for f in F];rng.shuffle(F)
        obj=mesh("Actual Beauty diagonal order "+str(j),V,F);m=obj.data
        ids=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV")
        mats=[bpy.data.materials.new("Beauty fixture material "+str(j)+" "+str(k)) for k in range(3)]
        for mat in mats:m.materials.append(mat)
        for f in m.polygons:
            ids.data[f.index].value=f.index+1;f.material_index=f.index%3
            for k in f.loop_indices:
                x,y,zz=m.vertices[m.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.25,y-f.index*.125)
        before=[tuple(v.co) for v in m.vertices]
        out=evaluate(obj,child,"mesh");native=evaluate(obj,child,"native")
        # Repeat the same native diagnostic branch with all data layers.
        layers=evaluated_layers(obj,child,"native")
        A=out["attrs"];B=native["attrs"]
        row=dict(trial=j,status="FAIL",faces=len(m.polygons),quads=sum(len(f.vertices)==4 for f in m.polygons))
        try:
            assert out["verts"]==before and out["faces"]==[tuple(f.vertices) for f in m.polygons]
            assert Counter(native["verts"])==Counter(before)
            parents=B[z.TRI_BEAUTY_PARENT];ordinals=B[z.TRI_BEAUTY_CORNER];codes=A[z.TRI_BEAUTY_CODE]
            assert len(codes)==len(m.polygons) and len(parents)==len(native["faces"])
            assert len(ordinals)==sum(map(len,native["faces"]))
            grouped={};offset=0
            for face,par in zip(native["faces"],parents):
                pts=[native["verts"][k] for k in face];orig=[before[k] for k in m.polygons[par].vertices]
                assert all(orig[ordinals[offset+t]]==p for t,p in enumerate(pts)),(par,face,ordinals[offset:offset+len(face)],orig)
                offset+=len(face)
                grouped.setdefault(par,[]).append(pts)
            assert set(grouped)==set(range(len(m.polygons)))
            assert len(layers["parent"])==len(layers["faces"])
            for f,id_,us,mat in zip(layers["faces"],layers["parent"],layers["uv"],layers["materials"]):
                assert mat==mats[(id_-1)%3].name
                for k,u in zip(f,us):
                    x,y,zz=layers["verts"][k];assert math.dist(u,(x+(id_-1)*.25,y-(id_-1)*.125))<1e-6
            def edge(p,q):return tuple(sorted((p,q)))
            summary=[]
            for f in m.polygons:
                orig=[before[k] for k in f.vertices];children=grouped[f.index]
                if len(orig)!=4:
                    assert codes[f.index]==0 and len(children)==1 and children[0]==orig,(f.index,children,orig)
                    continue
                assert len(children)==2 and all(len(c)==3 for c in children)
                ec=Counter(edge(a,b) for c in children for a,b in zip(c,c[1:]+c[:1]))
                internal={e for e,count in ec.items() if count==2}
                expected=1 if internal=={edge(orig[0],orig[2])} else 2 if internal=={edge(orig[1],orig[3])} else 0
                assert expected in (1,2) and codes[f.index]==expected,(f.index,codes[f.index],expected,internal,orig)
                choices[expected]+=1;nquad+=1
                summary.append(dict(face=f.index,expected_code=expected,actual_code=codes[f.index]))
            row.update(status="PASS",diagonals=summary)
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row.update(reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_BEAUTY_WITNESS_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert set(choices)=={1,2},choices
    return dict(native_cases=4,quad_witnesses=nquad,actual_codes=dict(choices),source_topology_changed=False)


def actual_mapped_reflection():
    """Use the real mapped and supported mesh; no authored mirror plane."""
    h=fit_snap_fixture(integrated=True,follow=True,planar=True)
    sec=z.build_section_table(bpy);paired=z.build_paired_map_field(bpy);deform=z.build_deform_sections(bpy)
    ref=z.build_reflection_witness(bpy,sec,paired,deform);cycles=z.build_quad_cycle_witness(bpy)
    for child in (sec,paired,deform,ref,cycles):child.finish()
    base=dict(a=0.,b=3.,mode=0,f0=1.24,f1=1.24,snap=True,rule=1,manual=True,width=0.,bias=0.,
        m0=0.,m1=0.,snap_m=False,l0=1.5,l1=1.5,angle=math.pi/2,profile=1.,segments=4,bend_mode=0,depth=0.,optimize=False,
        start=False,end=False,g0=.25,g1=.25,placement=0)
    trials=[("symmetric Offset",{},True,True,True),
        ("negative Uniform with Planar",dict(angle=-math.pi/2,bend_mode=1,depth=.04,start=True,end=True),True,True,True),
        ("symmetric Follow Profile",dict(start=True,end=True,placement=1,width=-15.),True,True,True),
        ("one sided Planar",dict(start=True,end=False),True,True,False),
        ("asymmetric Mapping",dict(f1=0.,width=25.,bias=.2),True,False,False),
        ("asymmetric shoulder",dict(l0=2.,b=4.,f0=1.55,f1=.6,width=-20.,bias=.2),True,False,False),
        ("zero angle",dict(angle=0.,f0=.6,f1=.6,optimize=True,bend_mode=1),True,True,True),
        ("width -100 with protected symmetric span",dict(width=-100.),True,True,True),
        ("actually invalid upstream",dict(f1=0.,width=-100.,bias=.2),False,False,False)]
    fail=[];tol=1e-5
    for j,(name,patch,upstream,global_sym,all_pairs) in enumerate(trials):
        v=dict(base,**patch);a,b=v["a"],v["b"]
        obj=mesh("Actual reflection "+name,[(a,-.125,0),(b,-.125,0),(b,.125,0),(a,.125,0)],[(0,1,2,3)])
        m=obj.data;parent=m.attributes.new("ZB_TestParent","INT","FACE");parent.data[0].value=1
        mat=bpy.data.materials.new("Actual mapped reflection "+str(j));m.materials.append(mat)
        uv=m.uv_layers.new(name="Island UV")
        for k,l in enumerate(m.loops):
            x,y,_=m.vertices[l.vertex_index].co;uv.data[k].uv=(x,y)
        w,i,o=z.stage(bpy,"Actual mapped reflection fixture",(("geo","Geometry","GEO"),),
            (("mesh","Actual annotated post-support mesh","GEO"),("rows","Sampled reflection","GEO"),("state","Flag and residual","GEO")))
        R=w.call("Actual upstream D06-D10",h,geo=i["geo"],**v)
        P=w.output(w.node("Fixture state position","GeometryNodeInputPosition"),"Position")
        st=z.sample_point(w,"Actual map status row",R["state"],P,0,"FLOAT_VECTOR")
        valid,_,_=w.xyz("Actual mapping validity",st)
        H=w.call("Derive plane and test actual mapping",ref,guide=R["guide"],knots=R["knots"],stations=R["stations"],
            valid_in=valid,a=a,b=b,mode=v["bend_mode"],angle=v["angle"],depth=v["depth"],tol=tol)
        C=w.call("Read actual paired supported faces",cycles,geo=R["mesh"],source_sum=a+b,origin=H["origin"],normal=H["normal"],tol=tol)
        state=w.node("Reflection status mesh","GeometryNodeMeshLine");w.wire(state,Count=1)
        w.put(w.ins(o,"state"),w.set_position("Scope and error row",w.output(state,"Mesh"),w.combine("Reflection diagnostics",H["defined"],H["valid"],H["error"])))
        w.put(w.ins(o,"mesh"),C["mesh"]);w.put(w.ins(o,"rows"),H["rows"]);w.finish()
        state=evaluate(obj,w,"state")["verts"][0]
        records=evaluate(obj,w,"rows")
        out=evaluated_layers(obj,w,"mesh");attrs=evaluate(obj,w,"mesh")["attrs"]
        row=dict(trial=j,name=name,expected_global=global_sym,state=state,faces=len(out["faces"]),all_pairs_expected=all_pairs)
        try:
            assert bool(state[0])==upstream and bool(state[1])==global_sym,(name,state)
            if not upstream:assert not out["faces"] and not out["verts"]
            else:
                assert records["verts"] and out["faces"]
                A=records["attrs"];origin=A[z.TRI_REFLECTION_ORIGIN][0];normal=A[z.TRI_REFLECTION_NORMAL][0]
                assert abs(math.sqrt(sum(x*x for x in normal))-1.)<1e-6
                G=evaluate(obj,h,"guide",**v)["verts"]
                want_origin=tuple((x+y)*.5 for x,y in zip(G[0],G[-1]))
                delta=tuple(y-x for x,y in zip(G[0],G[-1]));length=math.sqrt(sum(x*x for x in delta))
                want_normal=tuple(x/length for x in delta)
                assert math.dist(origin,want_origin)<1e-6 and math.dist(normal,want_normal)<1e-6,(origin,normal,want_origin,want_normal)
                assert abs(max(A[z.TRI_REFLECTION_ERROR])-state[2])<1e-6
                def source_ref(p):return (a+b-p[0],p[1],p[2])
                def final_ref(p):
                    d=2*sum((x-y)*n for x,y,n in zip(p,origin,normal));return tuple(x-d*n for x,n in zip(p,normal))
                actual=[list(zip(q,(out["verts"][k] for k in f))) for f,q in zip(out["faces"],out["source_ref"])]
                matches=[]
                for cycle in actual:
                    options=[]
                    if len(cycle)==4:
                        for k,other in enumerate(actual):
                            if len(other)!=4:continue
                            for shift in range(4):
                                if all(math.dist(source_ref(p),other[(shift-t)%4][0])<=tol and math.dist(final_ref(q),other[(shift-t)%4][1])<=tol
                                    for t,(p,q) in enumerate(cycle)):options.append((k,shift))
                    matches.append(options)
                hits=0
                for k,opt in enumerate(matches):
                    reciprocal=len(opt)==1 and matches[opt[0][0]]==[(k,opt[0][1])]
                    assert attrs[z.TRI_MATCH_COUNT][k]==len(opt) and bool(attrs[z.TRI_MATCH_RECIPROCAL][k])==reciprocal,(k,opt,attrs)
                    if len(opt)==1:assert (attrs[z.TRI_MATCH_FACE][k],attrs[z.TRI_MATCH_SHIFT][k])==opt[0]
                    hits+=reciprocal
                quads=sum(len(cycle)==4 for cycle in actual)
                if all_pairs:assert hits==quads and hits>0,(hits,quads,len(actual),matches,out)
                elif name=="one sided Planar":assert 0<hits<quads,(hits,quads,len(actual),matches)
                row.update(matched_faces=hits,total_faces=len(actual),plane_origin=origin,plane_normal=normal,query_rows=len(records["verts"]))
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,TypeError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=5));fail.append(row)
        print("ZB_ACTUAL_REFLECTION_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    return dict(native_cases=len(trials),actual_pipeline=True,diagnostic_tolerance_only=True)


def native_quad_symmetry_plan():
    """Actual native Beauty compatibility, forced pairs, and authorized exceptions."""
    pair=z.build_quad_cycle_witness(bpy);feas=z.build_quad_diagonal_witness(bpy)
    beauty=z.build_quad_beauty_witness(bpy);emit=z.build_triangulation(bpy)
    child=z.build_quad_symmetry_plan(bpy,pair,feas,beauty)
    for c in (pair,feas,beauty,emit,child):c.finish()
    cases=[("forced concave","concave",0,True,True),("central invariant","center",0,True,True),
        ("central swaps diagonal","swap",0,True,True),("unmatched","unmatched",0,True,True),
        ("ambiguous duplicated pair","duplicate",0,True,True),("triangle","triangle",0,True,True),
        ("ngon","ngon",0,True,True),("nonplanar pair","nonplanar",0,True,True),
        ("untrusted context","unmatched",0,False,True),("missing lineage","unmatched",0,True,False)]
    cases.extend(("convex mirror cyclic "+str(j),"convex",j,True,True) for j in range(4))
    cases.extend(("square mirror cyclic "+str(j),"square",j,True,True) for j in range(4))
    cases.append(("mixed supported and guard","mixed",0,True,True))
    cases.append(("no common diagonal under test correspondence","no_common",0,True,True))
    fail=[];counts=Counter();valid_meshes=0
    def edge(p,q):return tuple(sorted((tuple(p),tuple(q))))
    def R(p):return (-p[0],p[1],p[2])
    for j,(name,kind,rotation,trusted,has_ref) in enumerate(cases):
        V=[];F=[];kinds=[];mates=[];forced=[]
        def append(pts,order,label,mate=None,diag=None):
            off=len(V);V.extend(pts);F.append(tuple(off+k for k in order));kinds.append(label);mates.append(mate)
            forced.append(edge(pts[diag[0]],pts[diag[1]]) if diag else None)
        def makepair(pts,label,diag=None,duplicate=False):
            n=len(F);append(pts,(0,1,2,3),label,n+1,diag)
            cyc=[0,3,2,1];cyc=cyc[rotation:]+cyc[:rotation]
            append(list(map(R,pts)),cyc,label,n,diag)
            if duplicate:append(list(map(R,pts)),(2,1,0,3),label,n,diag)
        if kind in ("concave","mixed","duplicate"):
            makepair([(2,0,0),(4,0,0),(2.5,.5,0),(2,2,0)],"ambiguous" if kind=="duplicate" else "forced",(0,2),kind=="duplicate")
        if kind in ("center","swap","mixed"):
            if kind=="center":append([(0,0,0),(2,1,0),(0,2,0),(-2,1,0)],(0,1,2,3),"center",len(F))
            else:append([(-2,0,3),(2,0,3),(2,2,3),(-2,2,3)],(0,1,2,3),"unresolved",len(F))
        if kind=="unmatched":append([(2,0,0),(4,0,0),(4,2,0),(2,2,0)],(0,1,2,3),"unmatched")
        if kind=="triangle":append([(1,0,0),(2,0,0),(1,1,0)],(0,1,2),"triangle")
        if kind=="ngon":append([(1,0,0),(3,0,0),(4,2,0),(2,3,0),(1,2,0)],(0,1,2,3,4),"unresolved")
        if kind=="no_common":
            # Different near-degenerate final concavities, same exact
            # independent source cycle. Under the explicit diagnostic
            # distance both uniquely correspond; valid diagonal sets disjoint.
            d=2.**-20
            append([(2.,0.,0.),(2.+4*d,0.,0.),(2.+d,d,0.),(2.,4*d,0.)],(0,1,2,3),"no_common",1)
            append(list(map(R,[(2.,0.,0.),(2.+4*d,0.,0.),(2.+4*d,4*d,0.),(2.+3*d,d,0.)])),(0,3,2,1),"no_common",0)
        if kind in ("convex","square","nonplanar"):
            p=[(2,0,0),(5,0,0),(4,2,0),(2,2,0)] if kind=="convex" else [(2,0,0),(4,0,0),(4,2,.25 if kind=="nonplanar" else 0),(2,2,0)]
            makepair(p,"unresolved" if kind=="nonplanar" else "pair")
        rng=random.Random(314+j);order=list(range(len(V)));rng.shuffle(order);indices={v:k for k,v in enumerate(order)}
        obj=mesh("Native general quad plan "+name,[V[k] for k in order],[tuple(indices[k] for k in f) for f in F]);m=obj.data
        ids=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV")
        ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER") if has_ref else None
        for f in m.polygons:
            ids.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("D11 plan "+str(j)+" "+str(f.index));m.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                x,y,zz=m.vertices[m.loops[k].vertex_index].co;uv.data[k].uv=(x+f.index*.25,y-f.index*.125)
                if ref:
                    if kind=="no_common":
                        orig=order[m.loops[k].vertex_index]
                        q=[(2.,0.,0.),(4.,0.,0.),(4.,2.,0.),(2.,2.,0.)][orig%4]
                        ref.data[k].vector=R(q) if orig>=4 else q
                    else:ref.data[k].vector=(x,2*y,zz)
        args=dict(valid_in=trusted,source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),match_tol=1e-5 if kind=="no_common" else 0.,plane_tol=0.)
        marked=evaluate(obj,child,"mesh",**args)
        native=evaluate(obj,beauty,"native")
        h,i,o=z.stage(bpy,"Actual quad plan to native emitter",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
        P=h.call("Actual face plan",child,geo=i["geo"],**args)
        # On failure emitter receives uncertified plan and must not emit any mesh.
        result=h.call("Native certified topology",emit,geo=P["mesh"],valid_in=trusted,enabled=True,method=1,plan_valid=P["valid"])
        h.put(h.ins(o,"mesh"),result["mesh"]);h.finish()
        out=evaluated_layers(obj,h,"mesh")
        sourcepts=[[tuple(m.vertices[k].co) for k in f.vertices] for f in m.polygons]
        observed={}
        def collect_diags(verts,faces,parents):
            grouped={}
            for f,p in zip(faces,parents):
                poly=[verts[k] for k in f];grouped.setdefault(p,[]).append(poly)
            return {p:{d for d,n in Counter(edge(a,b) for c in polys for a,b in zip(c,c[1:]+c[:1])).items() if n==2} for p,polys in grouped.items()}
        observed=collect_diags(native["verts"],native["faces"],native["attrs"][z.TRI_BEAUTY_PARENT])
        expected=[];diag=[]
        for k,label in enumerate(kinds):
            if label=="triangle":expected.append(0);diag.append(set())
            elif not trusted or not has_ref or label=="unresolved":expected.append(-1);diag.append(set())
            elif label=="forced":expected.append(1);diag.append({forced[k]})
            elif label in ("unmatched","ambiguous"):expected.append(3);diag.append(observed[k])
            elif label=="no_common":expected.append(4);diag.append(observed[k])
            elif label=="center":expected.append(2);diag.append(observed[k])
            elif label=="pair":
                mirrored={edge(*map(R,d)) for d in observed[k]}
                ok=mirrored==observed[mates[k]]
                expected.append(2 if ok else -1);diag.append(observed[k] if ok else set())
        want=trusted and all(x>=0 for x in expected)
        row=dict(trial=j,name=name,expected=expected,actual=marked["attrs"].get(z.TRI_CHOICE_STATUS,[]),expected_mesh=want,vertices=len(out["verts"]),faces=len(out["faces"]))
        try:
            assert marked["verts"]==[tuple(v.co) for v in m.vertices] and marked["faces"]==[tuple(f.vertices) for f in m.polygons]
            assert row["actual"]==expected,row
            if not want:assert not out["verts"] and not out["faces"],out
            else:
                assert Counter(out["verts"])==Counter(tuple(v.co) for v in m.vertices)
                assert len(out["faces"])==sum(len(f)-2 for f in F) and all(len(f)==3 for f in out["faces"])
                have=collect_diags(out["verts"],out["faces"],[p-1 for p in out["parent"]])
                assert have=={k:v for k,v in enumerate(diag)},(have,diag)
                for k,fs in enumerate(sourcepts):
                    if kinds[k] in ("pair","forced"):assert {edge(*map(R,d)) for d in have[k]}==have[mates[k]]
                for f,p,us,mat in zip(out["faces"],out["parent"],out["uv"],out["materials"]):
                    assert m.materials[p-1].name==mat
                    for k,u in zip(f,us):
                        x,y,zz=out["verts"][k];assert math.dist(u,(x+(p-1)*.25,y-(p-1)*.125))<1e-6
                valid_meshes+=1
            counts.update(expected);row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_NATIVE_QUAD_PLAN_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert all(counts[k]>0 for k in (-1,0,1,2,3,4)) and 0<valid_meshes<len(cases),(counts,valid_meshes)
    return dict(native_cases=len(cases),diagnostic_classes=dict(counts),actual_emitted_meshes=valid_meshes,quality_tie_policy_final=False)


def alternate_parity_witness():
    """Native graph solving with independently enumerated feasible phases."""
    from itertools import product
    child=z.build_alternate_parity_witness(bpy);child.finish()
    fixed=[
        ("regular chain",5,[(0,1),(1,2),(2,3),(3,4)],[3]*5,[0]),
        ("forced flipped",4,[(0,1),(1,2),(2,3)],[2,3,3,3],[0]),
        ("even cycle",4,[(0,1),(1,2),(2,3),(3,0)],[3]*4,[0]),
        ("actual R27 odd strip cycle",5,[(0,1),(1,2),(2,4),(0,3),(3,4)],[3]*5,[0]),
        ("incompatible forced phases",3,[(0,1),(1,2)],[1,3,2],[0]),
        ("interior phase mask zero",3,[(0,1),(1,2)],[3,0,3],[0]),
        ("isolated strip",1,[],[3],[0]),
        ("isolated forced strip",1,[],[2],[0]),
        ("missing geometric root",2,[(0,1)],[3,3],[]),
        ("two geometric roots",3,[(0,1),(1,2)],[3,3,3],[0,2]),
        ("invalid allowed mask",2,[(0,1)],[3,4],[0]),
    ]
    rng=random.Random(136)
    randoms=[]
    for j in range(80):
        n=rng.randrange(1,9);E={tuple(sorted((k,rng.randrange(k)))) for k in range(1,n)}
        E.update((a,b) for a in range(n) for b in range(a+1,n) if rng.random()<.17)
        masks=[rng.choice([0,1,2,3,3,3]) for _ in range(n)]
        randoms.append(("seeded "+str(j),n,sorted(E),masks,[rng.randrange(n)]))
    fail=[];stats=Counter()
    for trial,(fixtures,trusted) in enumerate(((fixed,True),(randoms,True),(fixed,False))):
        V=[];E=[];allowed=[];roots=[];expected=[];why=[];groups=[]
        for label,n,edges,masks,R in fixtures:
            off=len(V);V.extend((float(off+k),float(trial),0.) for k in range(n));E.extend((off+a,off+b) for a,b in edges)
            allowed.extend(masks);roots.extend(k in R for k in range(n))
            # Independent brute force (at most 2**8). Distinguish impossible
            # edge parity from allowed-phase contradiction.
            if not trusted or len(R)!=1 or any(m<0 or m>3 for m in masks):
                phase=[-2]*n;reason=-2
            else:
                edge_valid=[p for p in product((0,1),repeat=n) if all(p[a]!=p[b] for a,b in edges)]
                feasible=[p for p in edge_valid if all(mask&(1<<x) for mask,x in zip(masks,p))]
                if not edge_valid:phase=[-1]*n;reason=1
                elif not feasible:phase=[-1]*n;reason=2
                else:phase=list(min(feasible,key=lambda p:p[R[0]]));reason=0
            expected.extend(phase);why.extend([reason]*n);groups.append((label,off,n,phase,reason))
        # Arbitrary point and edge order independent of canonical root.
        permutation=list(range(len(V)));rng.shuffle(permutation);indices={k:j for j,k in enumerate(permutation)}
        EE=[(indices[a],indices[b]) for a,b in E];rng.shuffle(EE)
        obj=mesh("Alternate component graph "+str(trial),[V[k] for k in permutation],edges=EE);m=obj.data
        A=m.attributes.new(z.ALT_ALLOWED,"INT","POINT");B=m.attributes.new(z.ALT_ROOT,"BOOLEAN","POINT")
        for j,k in enumerate(permutation):A.data[j].value=allowed[k];B.data[j].value=roots[k]
        out=evaluate(obj,child,"mesh",valid_in=trusted)
        phase=out["attrs"].get(z.ALT_PHASE,[]);reason=out["attrs"].get(z.ALT_CONFLICT,[])
        rows=[]
        try:
            assert out["verts"]==[tuple(v.co) for v in m.vertices] and {tuple(sorted(e)) for e in out["edges"]}=={tuple(sorted(e)) for e in EE}
            assert len(phase)==len(V) and len(reason)==len(V)
            for label,off,n,p,r in groups:
                act=[phase[indices[k]] for k in range(off,off+n)];actual_reason=[reason[indices[k]] for k in range(off,off+n)]
                row=dict(name=label,expected_phase=p,actual_phase=act,expected_reason=r,actual_reason=actual_reason)
                assert act==p and actual_reason==[r]*n,row
                rows.append(row);stats[r]+=1
            row=dict(trial=trial,status="PASS",components=len(groups),rows=rows)
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row=dict(trial=trial,status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4),rows=rows);fail.append(row)
        print("ZB_ALTERNATE_PARITY_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[x["reason"] for x in fail]
    assert all(stats[k]>0 for k in (-2,0,1,2)),stats
    return dict(native_cases=3,components=sum(stats.values()),component_types=dict(stats),actual_strip_extraction=False)


def assert_actual_strip_graph(out,expected,transverse,intervals,phase_masks):
    """Independent exact quotient and exhaustive component phase oracle."""
    from itertools import product
    ids=sorted(set(expected)-{-1});edges={tuple(sorted((expected[a],expected[b]))) for a,b in transverse}
    E={e for e in edges if e[0]!=e[1]}
    masks={i:3 for i in ids}
    for i,p in zip(expected,phase_masks):
        if i>=0:masks[i]&=p
    lo={i:intervals[i][0] for i in ids};hi={i:intervals[i][1] for i in ids}
    A=out["attrs"];actual=A.get(z.ALT_GRAPH_LABEL,[])
    assert sorted(actual)==ids,(ids,actual)
    assert not out["faces"]
    assert len(out["edges"])==len(E), (E,out["edges"])
    actual_E={tuple(sorted((actual[a],actual[b]))) for a,b in out["edges"]}
    assert actual_E==E,(actual_E,E)
    assert len(out["verts"])==len(ids)
    assert all(out["verts"][j]==(float(i%4096),float(i//4096),0.) for j,i in enumerate(actual)),(actual,out["verts"])
    if not ids:return dict(graph_vertices=0,graph_edges=0,components=0,reasons={})
    assert dict(zip(actual,A[z.ALT_ALLOWED]))==masks
    assert dict(zip(actual,A[z.ALT_GRAPH_LO]))==lo
    assert dict(zip(actual,A[z.ALT_GRAPH_HI]))==hi
    adj={i:set() for i in ids}
    for a,b in E:adj[a].add(b);adj[b].add(a)
    pending=set(ids);reason={};phase={};R=set();stats=Counter()
    while pending:
        k=min(pending);seen={k};queue=[k]
        while queue:
            for q in adj[queue.pop()]-seen:seen.add(q);queue.append(q)
        pending-=seen;S=sorted(seen)
        minimum=min(lo[i] for i in S);roots={i for i in S if lo[i]==minimum};R|=roots
        if len(roots)!=1:
            code=-2;p=[-2]*len(S)
        else:
            index={i:j for j,i in enumerate(S)};ee=[(index[a],index[b]) for a,b in E if a in seen]
            feasible_edge=[x for x in product((0,1),repeat=len(S)) if all(x[a]!=x[b] for a,b in ee)]
            feasible=[x for x in feasible_edge if all(masks[i]&(1<<x[j]) for j,i in enumerate(S))]
            if not feasible_edge:code=1;p=[-1]*len(S)
            elif not feasible:code=2;p=[-1]*len(S)
            else:code=0;p=min(feasible,key=lambda x:x[index[next(iter(roots))]])
        stats[code]+=1
        for i,x in zip(S,p):reason[i]=code;phase[i]=x
    assert dict(zip(actual,A[z.ALT_ROOT]))=={i:i in R for i in ids}
    assert dict(zip(actual,A[z.ALT_PHASE]))==phase,(phase,dict(zip(actual,A[z.ALT_PHASE])))
    assert dict(zip(actual,A[z.ALT_CONFLICT]))==reason,(reason,dict(zip(actual,A[z.ALT_CONFLICT])))
    return dict(graph_vertices=len(ids),graph_edges=len(E),components=sum(stats.values()),reasons=dict(stats))


def regular_strip_witness(components=False,graph=False):
    """Actual mesh adjacency of the Audit08 nine-quad hole and other fixtures."""
    pair=z.build_quad_cycle_witness(bpy);feas=z.build_quad_diagonal_witness(bpy);strip=z.build_regular_strip_witness(bpy)
    for c in (pair,feas,strip):c.finish()
    h,i,o=z.stage(bpy,"Actual paired mesh regular strip witness",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),)+((("graph","Actual quotient graph","GEO"),) if graph else ()))
    p=h.call("Actual native mirror cycles",pair,geo=i["geo"],source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),tol=0.)
    q=h.call("Actual common planar validity",feas,geo=p["mesh"],tol=0.)
    s=h.call("Actual regular strip FACE and EDGE records",strip,geo=q["mesh"],source_sum=0.)
    if components:
        child=z.build_strip_components_witness(bpy);child.finish()
        result=h.call("Actual longitudinal component labels",child,geo=s["mesh"])["mesh"]
    else:result=s["mesh"]
    h.put(h.ins(o,"mesh"),result)
    if graph:
        # Only the explicit forced-mask fixture overrides feasibility.
        # All normal fixtures retain the actual common diagonal mask.
        named=h.node("Read optional fixture-only phase masks","GeometryNodeInputNamedAttribute",data_type="INT")
        h.wire(named,Name="TestOnlyPhaseMask")
        requested=h.output(named,"Attribute")
        base=h.compare("Face base phase uses first diagonal","EQUAL",z.read_point(h,"Face phase orientation",z.ALT_CODE0,"INT"),1,"INT")
        swapped=h.switch("Swap forced single phase mask","INT",h.compare("Phase zero forced","EQUAL",requested,1,"INT"),1,2)
        forced=h.switch("Local forced mask in actual cyclic convention","INT",base,swapped,requested)
        eligible=h.compare("Only test fixture single phase masks","GREATER_THAN",requested,0,"INT")
        use=h.boolean("Fixture mask exists and is active","AND",h.output(named,"Exists"),eligible)
        old=z.read_point(h,"Actual common mask",z.TRI_COMMON_MASK,"INT")
        override=z.store_face(h,"Explicit test-only mask override",result,z.TRI_COMMON_MASK,h.switch("Only explicit test constraints","INT",use,old,forced))
        g=z.build_strip_graph_witness(bpy);r=z.build_strip_root_witness(bpy);a=z.build_alternate_parity_witness(bpy)
        for c in (g,r,a):c.finish()
        G=h.call("Build actual quotient strip graph",g,geo=override)
        R=h.call("Identify nearest geometric station roots",r,geo=G["graph"])
        S=h.call("Solve actual quotient graph",a,geo=R["mesh"],valid_in=G["valid"])
        h.put(h.ins(o,"graph"),S["mesh"])
    h.finish()
    rng=random.Random(13608);fail=[];sum_types=Counter();counts=[];graph_counts=[]
    for trial in range(7 if graph else (4 if components else 3)):
        V=[];F=[];labels=[];refshift=[];lookup={}
        def face(pts,label,shift=0.):
            ids=[]
            for p in pts:
                if p not in lookup:lookup[p]=len(V);V.append(p)
                ids.append(lookup[p])
            F.append(tuple(ids));labels.append(label);refshift.append(shift)
        def rect(x0,x1,y0,y1,shift=0.):
            pts=[(x0,y0,0.),(x1,y0,0.),(x1,y1,0.),(x0,y1,0.)]
            for mirror in (False,True):
                p=[(-x,y,z0) for x,y,z0 in reversed(pts)] if mirror else pts
                c=rng.randrange(4);face(p[c:]+p[:c],"excluded" if mirror else "regular",shift)
        if trial==0:
            # A and E have three connected rows; top B+C, bottom D.
            # The five strip adjacency edges form the known odd cycle.
            for x0,x1 in ((1.,2.),(5.,6.)):
                for y in range(3):rect(x0,x1,float(y),float(y+1))
            rect(2.,3.,2.,3.);rect(3.,5.,2.,3.);rect(2.,5.,0.,1.)
            # Equal source intervals do not create shared edges.
            rect(1.,2.,10.,11.);rect(1.,2.,12.,13.)
            pts=[(1.,0.,1.),(3.,0.,1.),(2.,1.,1.),(1.,1.,1.)]
            face(pts,"excluded");face([(-x,y,z0) for x,y,z0 in reversed(pts)],"excluded")
            face([(-1.,0.,3.),(1.,0.,3.),(1.,1.,3.),(-1.,1.,3.)],"excluded")
        elif trial==1:
            rect(1.,2.,0.,1.)
            rect(2.,3.,0.,1.,shift=.125)  # mismatched source corner references on shared edge
        elif trial==3:
            # Long connected chain plus disconnected equal intervals.
            for y in range(14):rect(1.,2.,float(y),float(y+1))
            rect(1.,2.,20.,21.)
            rect(2.,3.,5.,6.)
        elif trial==4:
            # Three strips, two nearest at exactly the same station.
            for y in range(3):rect(2.,3.,float(y),float(y+1))
            rect(1.,2.,0.,1.);rect(1.,2.,2.,3.)
        elif trial==5:
            # Three actual interstrip shared edges collapse to one link.
            for x0 in (1.,2.):
                for y in range(3):rect(x0,x0+1.,float(y),float(y+1))
        elif trial==6:
            # Force opposite phases inside one strip, keep separate strip feasible.
            rect(1.,2.,0.,1.);rect(1.,2.,1.,2.);rect(1.,2.,10.,11.)
        else:
            # An actual nonmanifold edge with three incident faces.
            face([(1.,0.,0.),(2.,0.,0.),(1.,1.,0.)],"excluded")
            face([(2.,0.,0.),(1.,0.,0.),(1.,-1.,0.)],"excluded")
            face([(1.,0.,0.),(2.,0.,0.),(1.,0.,1.)],"excluded")
        order=list(range(len(V)));rng.shuffle(order);remap={lo:hi for hi,lo in enumerate(order)}
        face_order=list(range(len(F)));rng.shuffle(face_order)
        labels=[labels[j] for j in face_order];refshift=[refshift[j] for j in face_order]
        obj=mesh("Actual strip incidence "+str(trial),[V[k] for k in order],[tuple(remap[k] for k in F[j]) for j in face_order]);m=obj.data
        r=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
        for f in m.polygons:
            for k in f.loop_indices:
                x,y,z0=m.vertices[m.loops[k].vertex_index].co;r.data[k].vector=(x,y+refshift[f.index],z0)
        forced=[3]*len(m.polygons)
        if graph and trial==6:
            marker=m.attributes.new("TestOnlyPhaseMask","INT","FACE")
            for f in m.polygons:
                if labels[f.index]=="regular":
                    y=min(m.vertices[v].co.y for v in f.vertices)
                    if y==0.:forced[f.index]=1
                    elif y==1.:forced[f.index]=2
                    if forced[f.index]!=3:marker.data[f.index].value=forced[f.index]
        out=evaluate(obj,h,"mesh");A=out["attrs"]
        row=dict(trial=trial,faces=len(m.polygons),edges=len(m.edges))
        try:
            assert out["faces"]==[tuple(f.vertices) for f in m.polygons] and out["verts"]==[tuple(v.co) for v in m.vertices]
            assert out["edges"]==[tuple(e.vertices) for e in m.edges]
            expected_type=[];inc={};adj={f.index:set() for f in m.polygons if labels[f.index]=="regular"};transverse=[];intervals={}
            for f in m.polygons:
                pts=[tuple(r.data[k].vector) for k in f.loop_indices];ids=list(f.vertices)
                lo=min(p[0] for p in pts);hi=max(p[0] for p in pts);eligible=labels[f.index]=="regular"
                intervals[f.index]=(lo,hi)
                assert bool(A[z.ALT_ELIGIBLE][f.index])==eligible,(f.index,labels[f.index],A)
                if eligible:
                    j=min((j for j,p in enumerate(pts) if p[0]==lo),key=lambda j:pts[j][1:])
                    assert A[z.ALT_LO][f.index]==lo and A[z.ALT_HI][f.index]==hi and A[z.ALT_CODE0][f.index]==1+j%2
                else:assert A[z.ALT_CODE0][f.index]==0
                for k,a in enumerate(ids):
                    b=ids[(k+1)%len(ids)];key=tuple(sorted((a,b)));inc.setdefault(key,[]).append((f.index,lo,hi,{a:pts[k],b:pts[(k+1)%len(ids)]}))
            for e in m.edges:
                key=tuple(sorted(e.vertices));I=inc.get(key,[])
                assert A[z.ALT_ADJ_COUNT][e.index]==len(I),(e.index,I,A)
                expect=0
                if len(I)>2:expect=-2
                elif len(I)==2:
                    (fa,lo,hi,P),(fb,L,H,Q)=I
                    assert {A[z.ALT_ADJ_A][e.index],A[z.ALT_ADJ_B][e.index]}=={fa,fb}
                    if labels[fa]==labels[fb]=="regular":
                        if P!=Q:expect=-1
                        else:
                            x,y=(P[k][0] for k in key)
                            if x!=y and (lo,hi)==(L,H):expect=1
                            elif x==y and (hi==L==x or H==lo==x):expect=2
                            else:expect=-1
                assert A[z.ALT_ADJ_TYPE][e.index]==expect,(e.index,key,expect,I,A)
                if expect==1:adj[fa].add(fb);adj[fb].add(fa)
                if expect==2:transverse.append((fa,fb))
                expected_type.append(expect)
            types=Counter(expected_type)
            if trial==0:assert types[1]==4 and types[2]==5,types
            elif trial==1:assert types[-1]==1,types
            elif trial==2:assert types[-2]==1,types
            elif trial==3:assert types[1]==13 and types[2]==1,types
            elif trial==4:assert types[1]==2 and types[2]==2,types
            elif trial==5:assert types[1]==4 and types[2]==3,types
            elif trial==6:assert types[1]==1 and types[2]==0,types
            if components:
                # Independent DFS on expected adjacency; not GN labels.
                remaining=set(adj);expected=[-1]*len(labels);sizes=[]
                while remaining:
                    root=min(remaining);seen={root};todo=[root]
                    while todo:
                        for q in adj[todo.pop()]-seen:seen.add(q);todo.append(q)
                    remaining-=seen;sizes.append(len(seen))
                    for f in seen:expected[f]=root
                assert A[z.ALT_STRIP_ID]==expected,(trial,expected,A[z.ALT_STRIP_ID])
                row.update(strip_sizes=sorted(sizes),strip_count=len(sizes));counts.append(len(sizes))
                if graph:
                    actual=evaluate(obj,h,"graph")
                    graph_stats=assert_actual_strip_graph(actual,expected,transverse,intervals,forced)
                    graph_counts.append(graph_stats);row.update(graph_stats)
            row.update(status="PASS",edge_types=dict(types),regular_faces=labels.count("regular"));sum_types.update(types)
        except (AssertionError,KeyError,ValueError,IndexError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        prefix="ZB_STRIP_GRAPH_TRIAL " if graph else ("ZB_STRIP_COMPONENT_TRIAL " if components else "ZB_REGULAR_STRIP_TRIAL ")
        print(prefix+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[x["reason"] for x in fail]
    if graph:
        assert counts==[7,2,0,3,3,2,2],counts
        reasons=Counter()
        for row in graph_counts:reasons.update(row["reasons"])
        assert all(reasons[r]>0 for r in (0,1,2,-2)),reasons
        return dict(native_cases=7,strip_vertices=sum(counts),graph_edges=sum(x["graph_edges"] for x in graph_counts),component_reasons=dict(reasons),actual_quotient_graph=True,emission=False)
    if components:
        assert counts==[7,2,0,3],counts
        return dict(native_cases=4,strip_components=sum(counts),component_counts=counts,private_face_labels=True)
    return dict(native_cases=3,actual_edge_types=dict(sum_types),full_strip_grouping=False)


def actual_alternate_emission():
    """Actual regular symmetric quads, certified graph, R27 and native triangles."""
    pair=z.build_quad_cycle_witness(bpy);feas=z.build_quad_diagonal_witness(bpy);beauty=z.build_quad_beauty_witness(bpy)
    ordinary=z.build_quad_symmetry_plan(bpy,pair,feas,beauty);strip=z.build_regular_strip_witness(bpy)
    membership=z.build_strip_components_witness(bpy);graph=z.build_strip_graph_witness(bpy);roots=z.build_strip_root_witness(bpy)
    solve=z.build_alternate_parity_witness(bpy);transfer=z.build_alt_transfer_witness(bpy);emit=z.build_triangulation(bpy)
    topology=z.build_symmetric_topology(bpy,ordinary,strip,membership,graph,roots,solve,transfer,emit)
    for c in (pair,feas,beauty,ordinary,strip,membership,graph,roots,solve,transfer,emit,topology):c.finish()
    fail=[];outcomes=Counter();emissions=0
    def R(p):return (-p[0],p[1],p[2])
    def e(p,q):return tuple(sorted((tuple(p),tuple(q))))
    def collect(verts,faces,parents):
        D={}
        for f,p in zip(faces,parents):
            pts=[verts[k] for k in f]
            D.setdefault(p,Counter()).update(e(a,b) for a,b in zip(pts,pts[1:]+pts[:1]))
        return {p:{d for d,n in c.items() if n==2} for p,c in D.items()}
    for trial in range(6):
        rng=random.Random(27200+trial);V=[];S=[];F=[];lookup={};expected=[];mate=[];diags=[]
        def append(pts,final,order,why,diag,other):
            ids=[]
            for j in order:
                key=pts[j]
                if key not in lookup:lookup[key]=len(V);V.append(final[j]);S.append(key)
                else:assert V[lookup[key]]==final[j]
                ids.append(lookup[key])
            F.append(tuple(ids));expected.append(why);diags.append(diag);mate.append(other)
        def paired(pts,why,phase=0,final=None,compatible=True,forced_diagonal=None):
            final=pts if final is None else final
            order=list(range(4));rot=rng.randrange(4);order=order[rot:]+order[:rot]
            opposite=[0,3,2,1];r2=(-rot)%4 if compatible else rng.randrange(4);opposite=opposite[r2:]+opposite[:r2]
            # All source rect points use CCW cycles with phase0 lower
            # station / transverse lesser corner 0 opposite corner 2.
            a,b=forced_diagonal if forced_diagonal is not None else ((0,2) if phase==0 else (1,3))
            diag=e(final[a],final[b]) if why in (0,2) else None
            n=len(F);append(pts,final,order,why,diag,n+1)
            append(list(map(R,pts)),list(map(R,final)),opposite,why,e(*map(R,diag)) if diag else None,n)
        def rect(x0,x1,y0,y1,why,phase=0,**kw):
            paired([(x0,y0,0.),(x1,y0,0.),(x1,y1,0.),(x0,y1,0.)],why,phase,**kw)
        if trial==0:
            # Real regular three-strip chain. Deliberately independent mirror
            # cyclic starts: ordinary Beauty compatibility is not required.
            for j in range(3):
                for y in range(2):rect(1.+j,2.+j,float(y),float(y+1),0,j%2,compatible=False)
            rect(1.,2.,10.,11.,0,0,compatible=False)
        elif trial==1:
            # Actual odd cycle plus separate feasible Alternate strip.
            for x0,x1 in ((1.,2.),(5.,6.)):
                for y in range(3):rect(x0,x1,float(y),float(y+1),1)
            rect(2.,3.,2.,3.,1);rect(3.,5.,2.,3.,1);rect(2.,5.,0.,1.,1)
            rect(1.,2.,10.,11.,0,0,compatible=False)
        elif trial==2:
            # Actual concave faces force opposite phases in one strip;
            # no fabricated graph mask. First valid diagonal 1-3, second 0-2.
            rect(1.,2.,0.,1.,2,final=[(1.,0.,0.),(1.25,.75,0.),(2.,1.,0.),(1.,1.,0.)],forced_diagonal=(1,3))
            rect(1.,2.,1.,2.,2,final=[(1.,1.,0.),(2.,1.,0.),(1.25,1.25,0.),(1.,2.,0.)],forced_diagonal=(0,2))
            rect(1.,2.,10.,11.,0,0)
        elif trial==3:
            # Tied nearest station roots: uncertainty, NOT R27 conflict.
            for y in range(3):rect(2.,3.,float(y),float(y+1),-2)
            rect(1.,2.,0.,1.,-2);rect(1.,2.,2.,3.,-2)
        elif trial==4:
            # Valid mirrored slanted pair outside regular station witness.
            paired([(1.,0.,0.),(3.,0.,0.),(2.,1.,0.),(1.,1.,0.)],-2)
        else:
            # Missing graph must not cause ordinary or native fallback.
            rect(1.,2.,0.,1.,-2)
        order=list(range(len(V)));rng.shuffle(order);remap={k:j for j,k in enumerate(order)}
        fo=list(range(len(F)));rng.shuffle(fo);fr={k:j for j,k in enumerate(fo)}
        expected=[expected[k] for k in fo];diags=[diags[k] for k in fo];mate=[fr[mate[k]] for k in fo]
        obj=mesh("Actual Alternate output "+str(trial),[V[k] for k in order],[tuple(remap[k] for k in F[j]) for j in fo]);m=obj.data
        ids=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV");ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
        for f in m.polygons:
            k=f.index;ids.data[k].value=k+1
            mat=bpy.data.materials.new("Actual Alternate "+str(trial)+" face "+str(k));m.materials.append(mat);f.material_index=k
            for j in f.loop_indices:
                v=m.loops[j].vertex_index;x,y,zz=m.vertices[v].co
                uv.data[j].uv=(x+k*.25,y-k*.125);ref.data[j].vector=S[order[v]]
        h,i,o=z.stage(bpy,"Actual Alternate complete diagnostic pipeline",(("geo","Geometry","GEO"),),(("plan","Plan","GEO"),("mesh","Output","GEO")))
        if trial!=5:
            O=h.call("Actual shared D11 requested topology",topology,geo=i["geo"],valid_in=True,
                enabled=True,method=2,context=True,source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),match_tol=0.,plane_tol=0.)
            h.put(h.ins(o,"plan"),O["plan"]);h.put(h.ins(o,"mesh"),O["mesh"]);h.finish()
        else:
            # Retain the explicit missing-graph negative regression.
            P=h.call("Ordinary scoped symmetry records",ordinary,geo=i["geo"],valid_in=True,source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),match_tol=0.,plane_tol=0.)
            T=h.call("Actual eligible and edge records",strip,geo=P["mesh"],source_sum=0.)
            C=h.call("Actual strip membership",membership,geo=T["mesh"])
            G=h.call("Actual quotient graph",graph,geo=C["mesh"])
            Q=h.call("Actual geometric roots",roots,geo=G["graph"])
            A=h.call("Actual component phases",solve,geo=Q["mesh"],valid_in=G["valid"])
            graph_input=z.empty_when(h,"Explicit missing graph fixture",trial!=5,A["mesh"])
            B=h.call("Actual reflected Alternate plan",transfer,geo=C["mesh"],graph=graph_input,valid_in=True)
            O=h.call("Actual native triangulation",emit,geo=B["mesh"],valid_in=True,enabled=True,method=2,plan_valid=B["valid"])
            h.put(h.ins(o,"plan"),B["mesh"]);h.put(h.ins(o,"mesh"),O["mesh"]);h.finish()
        marked=evaluate(obj,h,"plan");out=evaluated_layers(obj,h,"mesh")
        M=marked["attrs"];want=trial<3
        row=dict(trial=trial,expected_status=expected,actual_status=M.get(z.ALT_TRANSFER_STATUS,[]),expected_mesh=want,faces=len(out["faces"]))
        try:
            assert marked["verts"]==[tuple(v.co) for v in m.vertices] and marked["faces"]==[tuple(f.vertices) for f in m.polygons]
            assert row["actual_status"]==expected,row
            if not want:assert not out["verts"] and not out["faces"],out
            else:
                if trial==1:
                    # Independent actual native Beauty oracle for the R27
                    # component; don't infer the native tie from an index.
                    native=evaluate(obj,beauty,"native")
                    D=collect(native["verts"],native["faces"],native["attrs"][z.TRI_BEAUTY_PARENT])
                    for k,r in enumerate(expected):
                        if r==1:
                            assert len(D[k])==1 and {e(*map(R,d)) for d in D[k]}==D[mate[k]],(k,D[k],D[mate[k]])
                            diags[k]=next(iter(D[k]))
                assert Counter(out["verts"])==Counter(tuple(v.co) for v in m.vertices)
                assert len(out["faces"])==2*len(F) and all(len(f)==3 for f in out["faces"])
                actual=collect(out["verts"],out["faces"],[p-1 for p in out["parent"]])
                assert actual=={k:{d} for k,d in enumerate(diags)},(actual,diags)
                for k,d in actual.items():assert {e(*map(R,edge)) for edge in d}==actual[mate[k]]
                for face,p,us,mat,refs in zip(out["faces"],out["parent"],out["uv"],out["materials"],out["source_ref"]):
                    assert m.materials[p-1].name==mat
                    for k,u,r in zip(face,us,refs):
                        x,y,zz=out["verts"][k];assert math.dist(u,(x+(p-1)*.25,y-(p-1)*.125))<1e-6
                        source_vertex=next(v for v in m.polygons[p-1].vertices if tuple(m.vertices[v].co)==out["verts"][k])
                        assert tuple(r)==S[order[source_vertex]]
                emissions+=1
            outcomes.update(expected);row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,ValueError,TypeError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=5));fail.append(row)
        print("ZB_ALTERNATE_EMIT_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert emissions==3 and all(outcomes[k]>0 for k in (-2,0,1,2)),outcomes
    return dict(native_cases=6,actual_emissions=emissions,face_status=dict(outcomes),general_scope=False)


def native_ngon_api_inventory():
    """Read the installed 5.3 node surface, not a claim of arbitrary emission."""
    names=[n for n in dir(bpy.types) if n.startswith("GeometryNode") and any(t in n.lower() for t in ("mesh","triangulat","face","corner","edge","vertex","connect","split"))]
    tree=bpy.data.node_groups.new("Actual native mesh topology inventory","GeometryNodeTree")
    rows={}
    try:
        for n in names:
            try:node=tree.nodes.new(n)
            except (RuntimeError,TypeError):continue
            if n=="GeometryNodeMeshBoolean":node.solver="FLOAT"
            rows[n]=dict(label=node.bl_label,
                inputs=[(x.name,x.bl_idname,bool(x.enabled)) for x in node.inputs],
                outputs=[(x.name,x.bl_idname,bool(x.enabled)) for x in node.outputs])
            tree.nodes.remove(node)
    finally:bpy.data.node_groups.remove(tree)
    assert "GeometryNodeTriangulate" in rows and "GeometryNodeMeshBoolean" in rows and "GeometryNodeCornersOfFace" in rows
    tri=rows["GeometryNodeTriangulate"]
    assert any(x[0]=="N-gon Method" and x[2] for x in tri["inputs"]),tri
    print("ZB_NGON_API_INVENTORY "+json.dumps(rows,allow_nan=False),flush=True)
    return dict(actual_node_types=len(rows),arbitrary_diagonal_emission_proven=False,
        float_intersecting_edges_enabled=any(x[0]=="Intersecting Edges" and x[2] for x in rows["GeometryNodeMeshBoolean"]["outputs"]))


def general_polygon_cycle_witness():
    """Native arbitrary cyclic boundary length, independently enumerated matches."""
    child=z.build_general_cycle_witness(bpy);child.finish()
    fail=[];stats=Counter();lengths=set()
    for trial in range(6):
        rng=random.Random(105333+trial);V=[];S=[];F=[]
        def transform(p):return (p[1]+8.,p[0]+16.,p[2]+2.)
        def R(p):return (-p[0],p[1],p[2])
        def add(source,final=None,reverse=False):
            final=list(map(transform,source)) if final is None else final
            order=list(range(len(source)))
            if reverse:order.reverse()
            k=rng.randrange(len(order));order=order[k:]+order[:k]
            start=len(V);V.extend(final);S.extend(source);F.append(tuple(start+j for j in order))
        def poly(n,tag):
            return [(float(2+j),float(j*j+tag*128),0.) for j in range(n)]
        def pair(n,tag,duplicates=False,delta=0.,source_delta=0.,wrong_winding=False):
            p=poly(n,tag);q=list(map(R,p));add(p)
            final=list(map(transform,q))
            # Perturb one actual final corner without changing source cycle.
            final[0]=(final[0][0]+delta,final[0][1],final[0][2])
            q[0]=(q[0][0],q[0][1]+source_delta,q[0][2])
            add(q,final,reverse=not wrong_winding)
            if duplicates:add(q,final,reverse=True)
        tol=0.;normal=(0.,1.,0.);has_ref=True
        if trial==0:
            for n in range(3,13):pair(n,n)
            add([(-3.,0.,0.),(-2.,-2.,0.),(0.,-3.,0.),(2.,-2.,0.),(3.,0.,0.),(2.,2.,0.),(0.,3.,0.),(-2.,2.,0.)])
            add([(-2.,-10.,0.),(2.,-10.,0.),(3.,-8.,0.),(0.,-6.,0.),(-3.,-8.,0.)])
        elif trial==1:
            pair(5,0,duplicates=True);add(poly(6,1));pair(7,2,delta=.5);pair(8,3,source_delta=.5)
            pair(9,4,wrong_winding=True)
        elif trial==2:
            tol=2.**-8
            pair(5,0,delta=2.**-10);pair(8,1,delta=2.**-6);pair(7,2,source_delta=2.**-10);pair(12,3,source_delta=2.**-6)
        elif trial==3:
            pair(4,0);pair(9,1);has_ref=False
        elif trial==4:
            pair(4,0);pair(7,1);normal=(0.,0.,0.)
        else:
            pair(4,0);pair(5,1);tol=-1.
        order=list(range(len(V)));rng.shuffle(order);remap={j:k for k,j in enumerate(order)}
        fo=list(range(len(F)));rng.shuffle(fo)
        obj=mesh("General polygon cycles "+str(trial),[V[j] for j in order],[tuple(remap[k] for k in F[j]) for j in fo]);m=obj.data
        ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER") if has_ref else None
        if ref:
            for f in m.polygons:
                for k in f.loop_indices:ref.data[k].vector=S[order[m.loops[k].vertex_index]]
        out=evaluate(obj,child,"mesh",source_sum=0.,origin=(8.,16.,2.),normal=normal,tol=tol);A=out["attrs"]
        valid=has_ref and tol>=0. and normal!=(0.,0.,0.)
        source=[[tuple(ref.data[k].vector) for k in f.loop_indices] if ref else [] for f in m.polygons]
        final=[[tuple(m.vertices[v].co) for v in f.vertices] for f in m.polygons]
        hits=[]
        for j,boundary in enumerate(final):
            H=[]
            if valid:
                for k,Q in enumerate(final):
                    n=len(boundary)
                    if len(Q)!=n:continue
                    for shift in range(n):
                        if all(math.dist(R(source[j][a]),source[k][(shift-a)%n])<=tol and
                            math.dist((boundary[a][0],32.-boundary[a][1],boundary[a][2]),Q[(shift-a)%n])<=tol for a in range(n)):
                            H.append((k,shift))
            hits.append(H)
        reciprocal=[len(H)==1 and hits[H[0][0]]==[(j,H[0][1])] for j,H in enumerate(hits)]
        row=dict(trial=trial,faces=len(m.polygons),expected_n=[len(x) for x in hits],
            actual_n=A.get(z.TRI_MATCH_COUNT,[]),expected_reciprocal=reciprocal,
            actual_reciprocal=A.get(z.TRI_MATCH_RECIPROCAL,[]))
        try:
            assert out["verts"]==[tuple(v.co) for v in m.vertices] and out["faces"]==[tuple(f.vertices) for f in m.polygons]
            assert out["edges"]==[tuple(e.vertices) for e in m.edges]
            assert A[z.TRI_GENERAL_SCOPE]==[int(valid)]*len(F)
            assert row["actual_n"]==row["expected_n"] and row["actual_reciprocal"]==reciprocal,row
            for j,H in enumerate(hits):
                if len(H)==1:
                    assert (A[z.TRI_MATCH_FACE][j],A[z.TRI_MATCH_SHIFT][j])==H[0],(j,H,A)
                if reciprocal[j]:lengths.add(len(final[j]))
                stats["reciprocal" if reciprocal[j] else ("ambiguous" if len(H)>1 else ("unmatched" if valid else "uncertified"))]+=1
            row.update(status="PASS",boundary_counts=sorted({len(f) for f in final}))
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_GENERAL_CYCLE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert lengths==set(range(3,13)) and all(stats[k]>0 for k in ("reciprocal","ambiguous","unmatched","uncertified")),stats
    return dict(native_cases=6,polygon_sizes=sorted(lengths),face_results=dict(stats),triangulation_emitted=False)



def native_ngon_convex_compatibility():
    """Independently verify convex certificate and actual native triangle sets."""
    cycles=z.build_general_cycle_witness(bpy);convex=z.build_general_convex_witness(bpy)
    B=z.build_ngon_native_witness(bpy,ngon_method="BEAUTY");C=z.build_ngon_native_witness(bpy,ngon_method="CLIP")
    simple=z.build_general_simple_witness(bpy);common=z.build_ngon_common_feasibility(bpy)
    native=z.build_ngon_native_witness(bpy,only_ngons=True)
    integrated_topology=z.build_ngon_topology(bpy,cycles,convex,simple,common,native)
    for c in (cycles,convex,B,C,simple,common,native,integrated_topology):c.finish()
    fail=[];counts=Counter();lengths=set();integrated=0
    def R(p):return (-p[0],p[1],p[2])
    def convex_exact(pts):
        # Independent exact oriented cross/plane test on fixture integer
        # coordinates. Use unnormalized Newell area vector.
        sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
        cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        dot=lambda a,b:sum(x*y for x,y in zip(a,b))
        N=tuple(sum(c[j] for c in [cross(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]) for j in range(3))
        return any(N) and all(dot(sub(p,pts[0]),N)==0 for p in pts) and all(
            dot(cross(sub(pts[(j+1)%len(pts)],pts[j]),sub(p,pts[j])),N)>0
            for j in range(len(pts)) for k,p in enumerate(pts) if k not in (j,(j+1)%len(pts)))
    for trial in range(4):
        rng=random.Random(53444+trial);V=[];F=[]
        def face(pts,reverse=False,shift=None):
            order=list(range(len(pts)))
            if reverse:order.reverse()
            k=rng.randrange(len(order)) if shift is None else shift
            order=order[k:]+order[:k]
            start=len(V);V.extend(pts);F.append(tuple(start+j for j in order))
        def pair(pts,shift=None):face(pts);face(list(map(R,pts)),True,shift)
        if trial==0:
            for n in range(3,13):
                pair([(float(2+j),float(j*j+n*128),0.) for j in range(n)])
            face([(-3.,0.,0.),(-2.,-2.,0.),(0.,-3.,0.),(2.,-2.,0.),(3.,0.,0.),(2.,2.,0.),(0.,3.,0.),(-2.,2.,0.)])
            face([(-2.,-10.,0.),(2.,-10.,0.),(3.,-8.,0.),(0.,-6.,0.),(-3.,-8.,0.)])
            face([(-1.,20.,0.),(1.,20.,0.),(1.,22.,0.),(-1.,22.,0.)])
        elif trial==1:
            # Convex symmetric pentagons with distinct cyclic starts and
            # exact integer coordinates; prove only actual native agreement.
            for j in range(5):
                pair([(2.,10.*j,0.),(5.,10.*j,0.),(6.,10.*j+2.,0.),(4.,10.*j+4.,0.),(2.,10.*j+3.,0.)],j)
        elif trial==2:
            pair([(2.,0.,0.),(5.,0.,0.),(3.,1.,0.),(5.,3.,0.),(2.,3.,0.)])  # concave
            pair([(2.,10.,0.),(3.,10.,0.),(5.,10.,0.),(5.,13.,0.),(2.,13.,0.)]) # collinear
            pair([(2.,20.,0.),(5.,20.,0.),(6.,22.,1.),(4.,24.,0.),(2.,23.,0.)]) # nonplanar
            pair([(2.,30.,0.),(5.,33.,0.),(2.,33.,0.),(5.,30.,0.),(6.,31.,0.)]) # self crossing
            face([(2.,40.,0.),(5.,40.,0.),(6.,42.,0.),(4.,44.,0.),(2.,43.,0.)]) # unmatched
        else:
            # Exactly planar vertical rotated plane, mirrored via X.
            pair([(2.,0.,0.),(4.,0.,1.),(5.,0.,4.),(3.,0.,6.),(2.,0.,4.)])
            pair([(2.,10.,0.),(4.,11.,0.),(5.,13.,0.),(5.,15.,0.),(4.,17.,0.),(2.,18.,0.)])
            p=[(2.,20.,0.),(5.,20.,0.),(6.,22.,0.),(4.,24.,0.),(2.,23.,0.)]
            face(p);face(list(map(R,p)),True);face(list(map(R,p)),True) # ambiguous
        order=list(range(len(V)));rng.shuffle(order);remap={k:j for j,k in enumerate(order)}
        fo=list(range(len(F)));rng.shuffle(fo)
        obj=mesh("Native convex polygon "+str(trial),[V[k] for k in order],[tuple(remap[k] for k in F[j]) for j in fo]);m=obj.data
        ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER");uv=m.uv_layers.new(name="Island UV")
        ids=m.attributes.new("ZB_TestParent","INT","FACE")
        for f in m.polygons:
            ids.data[f.index].value=f.index+1
            mat=bpy.data.materials.new("N-gon witness "+str(trial)+" face "+str(f.index));m.materials.append(mat);f.material_index=f.index
            for k in f.loop_indices:
                p=m.vertices[m.loops[k].vertex_index].co;ref.data[k].vector=p
                uv.data[k].uv=(p.x+f.index*.25,p.y-f.index*.125)
        h,i,o=z.stage(bpy,"Actual n-gon native modes witness",(("geo","Geometry","GEO"),),(("convex","Convex","GEO"),("beauty","Beauty","GEO"),("clip","Clip","GEO"),("native_b","Native Beauty","GEO"),("native_c","Native Clip","GEO")))
        P=h.call("General actual cycles",cycles,geo=i["geo"],source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),tol=0.)
        Q=h.call("Actual convex certificate",convex,geo=P["mesh"],tol=0.)
        b=h.call("Witness actual Beauty",B,geo=Q["mesh"]);c=h.call("Witness actual Clip",C,geo=Q["mesh"])
        for k,v in (("convex",Q["mesh"]),("beauty",b["mesh"]),("clip",c["mesh"]),("native_b",b["native"]),("native_c",c["native"])):h.put(h.ins(o,k),v)
        h.finish()
        pts=[[tuple(m.vertices[k].co) for k in f.vertices] for f in m.polygons]
        scope=[int(convex_exact(p)) for p in pts]
        hits=[]
        for p in pts:
            hs=[]
            for j,q in enumerate(pts):
                if len(q)!=len(p):continue
                for k in range(len(q)):
                    if all(R(p[n])==q[(k-n)%len(q)] for n in range(len(p))):hs.append((j,k))
            hits.append(hs)
        matched=[len(a)==1 and hits[a[0][0]]==[(j,a[0][1])] for j,a in enumerate(hits)]
        base=evaluate(obj,h,"convex");row=dict(trial=trial,face_count=len(F),convex_expected=scope,convex_actual=base["attrs"].get(z.TRI_CONVEX_SCOPE,[]),modes={})
        try:
            assert row["convex_actual"]==scope,row
            assert base["attrs"][z.TRI_MATCH_RECIPROCAL]==matched
            for mode,native in (("beauty","native_b"),("clip","native_c")):
                marked=evaluate(obj,h,mode);out=evaluated_layers(obj,h,native)
                assert marked["verts"]==[tuple(v.co) for v in m.vertices] and marked["faces"]==[tuple(f.vertices) for f in m.polygons]
                assert Counter(out["verts"])==Counter(tuple(v.co) for v in m.vertices)
                actual=out["faces"];group={}
                for f,p,us,mat,rs in zip(actual,out["parent"],out["uv"],out["materials"],out["source_ref"]):
                    j=p-1;assert len(f)==3 and m.materials[j].name==mat
                    q=[out["verts"][k] for k in f];group.setdefault(j,[]).append(frozenset(q))
                    assert all(v in pts[j] for v in q)
                    for v,u,r in zip(q,us,rs):
                        assert tuple(r)==v and math.dist(u,(v[0]+j*.25,v[1]-j*.125))<1e-6
                expected=[]
                for j,p in enumerate(pts):
                    if not matched[j] or not scope[j] or not scope[hits[j][0][0]]:expected.append(-1);continue
                    k=hits[j][0][0]
                    # Independent real triangle set reflection oracle.
                    assert len(group[j])==len(p)-2 and len(set(group[j]))==len(p)-2
                    assert len(group[k])==len(pts[k])-2 and len(set(group[k]))==len(pts[k])-2
                    mirrored={frozenset(R(v) for v in f) for f in group[j]}
                    expected.append(int(mirrored==set(group[k])));lengths.add(len(p))
                have=marked["attrs"].get(z.TRI_NGON_NATIVE_OK,[])
                row["modes"][mode]=dict(expected=expected,actual=have,triangles=len(actual))
                assert have==expected,(trial,mode,have,expected)
                assert all(len(group[j])==len(p)-2 for j,p in enumerate(pts) if scope[j])
                counts.update((mode,x) for x in expected)
            if trial in (1,3):
                # Reuse existing fixtures. Trial 1 has proven matching polygon
                # boundaries but incompatible Beauty triangles; it must block.
                # Trial 3 includes one compatible vertical mirror pair and
                # an ambiguous triple. Remove its incompatible hexagon pair.
                wrapper,wi,wo=z.stage(bpy,"Actual n-gon stage integration",(("geo","Geometry","GEO"),),(("out","Mesh","GEO"),))
                selected=wi["geo"]
                if trial==3:
                    face_index=wrapper.output(wrapper.node("Existing fixture FACE index","GeometryNodeInputIndex"),"Index")
                    exclude=wrapper.boolean("Exclude incompatible hexagon pair","OR",
                        wrapper.compare("First incompatible fixture FACE","EQUAL",face_index,3,"INT"),
                        wrapper.compare("Second incompatible fixture FACE","EQUAL",face_index,4,"INT"))
                    selected=wrapper.delete("Only existing certified/ambiguous parents",selected,"FACE","ALL",exclude)
                result=wrapper.call("Actual integrated n-gon topology",integrated_topology,geo=selected,valid_in=True,
                    source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),match_tol=0.,plane_tol=0.)
                wrapper.put(wrapper.ins(wo,"out"),result["mesh"]);wrapper.finish()
                emitted=evaluated_layers(obj,wrapper,"out")
                if trial==1:
                    assert not emitted["verts"] and not emitted["faces"],emitted
                else:
                    parents={0,1,2,5,6}
                    assert len(emitted["faces"])==sum(len(pts[j])-2 for j in parents),emitted
                    assert set(p-1 for p in emitted["parent"])==parents
                    actual_groups={}
                    for f,p,us,mat,rs in zip(emitted["faces"],emitted["parent"],emitted["uv"],emitted["materials"],emitted["source_ref"]):
                        j=p-1;assert len(f)==3 and m.materials[j].name==mat
                        q=[emitted["verts"][k] for k in f]
                        assert all(v in pts[j] for v in q)
                        actual_groups.setdefault(j,set()).add(frozenset(q))
                        for v,u,r in zip(q,us,rs):
                            assert tuple(r)==v and math.dist(u,(v[0]+j*.25,v[1]-j*.125))<1e-6
                    assert {frozenset(R(v) for v in f) for f in actual_groups[1]}==actual_groups[6]
                    assert Counter(emitted["verts"])==Counter(v for j in parents for v in pts[j])
                row["integrated_ngon_faces"]=len(emitted["faces"]);integrated+=1
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,TypeError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=5));fail.append(row)
        print("ZB_NGON_NATIVE_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert lengths==set(range(3,13)) and all(counts[(m,k)]>0 for m in ("beauty","clip") for k in (-1,0,1)),counts
    return dict(native_cases=4,polygon_sizes=sorted(lengths),mode_class_counts={m:{str(k):counts[m,k] for k in (-1,0,1)} for m in ("beauty","clip")},arbitrary_emission=False,integrated_native_cases=integrated)



def native_ngon_common_feasibility():
    """Actual simple polygon certifier and common interval DP vs enumeration."""
    from functools import lru_cache
    cycles=z.build_general_cycle_witness(bpy);simple=z.build_general_simple_witness(bpy);dp=z.build_ngon_common_feasibility(bpy)
    for c in (cycles,simple,dp):c.finish()
    fail=[];stats=Counter();sizes=set()
    def R(p):return (-p[0],p[1],p[2])
    def project(P):
        if len({p[2] for p in P})==1:return [(p[0],p[1]) for p in P]
        if len({p[1] for p in P})==1:return [(p[0],p[2]) for p in P]
        return None
    def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def sgn(a):return (a>0)-(a<0)
    def area(P):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(P,P[1:]+P[:1]))
    def on(a,b,p):return orient(a,b,p)==0 and sum((p[i]-a[i])*(p[i]-b[i]) for i in range(2))<=0
    def certify(P):
        if P is None or len(set(P))!=len(P) or area(P)==0:return False
        n=len(P)
        for j in range(n):
            a,b,c=P[j-1],P[j],P[(j+1)%n]
            if orient(a,b,c)==0 and sum((b[i]-a[i])*(c[i]-b[i]) for i in range(2))<0:return False
        for j in range(n):
            a,b=P[j],P[(j+1)%n]
            for k in range(j+1,n):
                if k==j+1 or (j==0 and k==n-1):continue
                c,d=P[k],P[(k+1)%n]
                if (orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0) or any(on(*x) for x in ((a,b,c),(a,b,d),(c,d,a),(c,d,b))):return False
        return True
    @lru_cache(None)
    def triangulations(i,j):
        if j-i<2:return ((),)
        return tuple(a+b+((i,k,j),) for k in range(i+1,j) for a in triangulations(i,k) for b in triangulations(k,j))
    def valid_set(P):
        n=len(P);sign=sgn(area(P))
        return {T for T in triangulations(0,n-1) if all(sign*orient(P[a],P[b],P[c])>0 for a,b,c in T)}
    for trial in range(4):
        rng=random.Random(53500+trial);V=[];S=[];F=[]
        def add(P,source=None,reverse=False):
            source=P if source is None else source
            order=list(range(len(P)))
            if reverse:order.reverse()
            k=rng.randrange(len(P));order=order[k:]+order[:k]
            off=len(V);V.extend(P);S.extend(source);F.append(tuple(off+j for j in order))
        def xy(p,x=20.,y=0.):return [(x+a,y+b,0.) for a,b in p]
        def exact(p,y=0.):
            P=xy(p,y=y);add(P);add(list(map(R,P)),reverse=True)
        def approx(p,q,y):
            P=xy(p,y=y);Q=xy(q,y=y)
            src=[(1000.+100*j,y*20+100.*j*j,0.) for j in range(len(P))]
            add(P,src);add(list(map(R,Q)),list(map(R,src)),True)
        tol=0.
        if trial==0:
            exact([(0,0),(4,0),(2,1),(4,4),(0,4)])
            exact([(0,0),(2,0),(4,0),(4,4),(0,4)],10.)
            exact([(0,0),(6,0),(6,2),(3,2),(3,5),(0,5)],20.)
            exact([(0,0),(2,0),(0,2)],30.)
        elif trial==1:
            tol=20.
            # Two indivually triangulatable concave boundaries with no shared
            # combinatorial triangulation; same exact source correspondence.
            approx([(6,0),(2,7),(-2,2),(-7,-4),(2,-8)],[(4,0),(2,1),(-5,6),(-1,-1),(3,-10)],0.)
            approx([(6,0),(2,3),(-2,8),(-8,0),(-5,-6),(2,-7)],[(2,0),(5,9),(-1,1),(-9,0),(-4,-2),(3,-7)],100.)
            approx([(0,0),(4,0),(2,1),(4,4),(0,4)],[(0,0),(4,0),(2,2),(4,5),(0,4)],200.)
        elif trial==2:
            exact([(0,0),(4,4),(0,4),(4,0),(5,1)])
            exact([(0,0),(4,0),(2,0),(4,4),(0,4)],10.)  # adjacent reversal
            exact([(0,0),(4,0),(4,4),(0,4),(4,0)],20.)  # repeated position
            P=[(20.,30.,0.),(24.,30.,0.),(25.,32.,1.),(23.,34.,0.),(20.,33.,0.)]
            add(P);add(list(map(R,P)),reverse=True)
            add(xy([(0,0),(4,0),(4,4),(0,4)],y=40.)) # actual unmatched
        else:
            add([(-2.,0.,0.),(2.,0.,0.),(3.,2.,0.),(0.,4.,0.),(-3.,2.,0.)]) # actual self-pair only
            P=[(20.,10.,0.),(24.,10.,0.),(24.,10.,4.),(22.,10.,2.),(20.,10.,4.)]
            add(P);add(list(map(R,P)),reverse=True)
            exact([(0,0),(5,0),(5,5),(4,5),(4,2),(1,2),(1,5),(0,5)],20.)
        order=list(range(len(V)));rng.shuffle(order);remap={j:k for k,j in enumerate(order)}
        fo=list(range(len(F)));rng.shuffle(fo)
        obj=mesh("Native simple polygon DP "+str(trial),[V[j] for j in order],[tuple(remap[k] for k in F[j]) for j in fo]);m=obj.data
        ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
        for f in m.polygons:
            for j in f.loop_indices:ref.data[j].vector=S[order[m.loops[j].vertex_index]]
        h,i,o=z.stage(bpy,"Actual common planar polygon existence",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
        C=h.call("Actual general reciprocal cycles",cycles,geo=i["geo"],source_sum=0.,origin=(0.,0.,0.),normal=(1.,0.,0.),tol=tol)
        Q=h.call("Actual simple planar certificates",simple,geo=C["mesh"],tol=0.)
        D=h.call("Actual common interval feasibility",dp,geo=Q["mesh"])
        h.put(h.ins(o,"mesh"),D["mesh"]);h.finish()
        out=evaluate(obj,h,"mesh");A=out["attrs"]
        P=[[tuple(m.vertices[k].co) for k in f.vertices] for f in m.polygons]
        S0=[[tuple(ref.data[k].vector) for k in f.loop_indices] for f in m.polygons]
        projected=list(map(project,P));certs=[certify(p) for p in projected]
        hits=[]
        for j,p in enumerate(P):
            hs=[]
            for k,q in enumerate(P):
                if len(q)!=len(p):continue
                for v in range(len(q)):
                    if all(math.dist(R(S0[j][a]),S0[k][(v-a)%len(q)])<=tol and math.dist(R(p[a]),q[(v-a)%len(q)])<=tol for a in range(len(q))):hs.append((k,v))
            hits.append(hs)
        expected=[];counts=[]
        for j,hs in enumerate(hits):
            if len(hs)!=1 or hits[hs[0][0]]!=[(j,hs[0][1])] or not certs[j] or not certs[hs[0][0]] or hs[0][0]==j:expected.append(-1);counts.append(None);continue
            k,v=hs[0];n=len(P[j])
            # Align real mate to own order; orientation sign is independently
            # computed from the aligned mate, not the GN reflection sign.
            q=[projected[k][(v-a)%n] for a in range(n)]
            X=valid_set(projected[j]);Y=valid_set(q);Z=X&Y
            assert X and Y,(trial,j,X,Y)
            expected.append(int(bool(Z)));counts.append((len(X),len(Y),len(Z)));sizes.add(n)
        row=dict(trial=trial,face_count=len(F),expected_simple=certs,actual_simple=A.get(z.TRI_SIMPLE_SCOPE,[]),
            expected_common=expected,actual_common=A.get(z.TRI_NGON_COMMON_FEASIBLE,[]),enumeration_counts=counts)
        try:
            assert out["verts"]==[tuple(v.co) for v in m.vertices] and out["faces"]==[tuple(f.vertices) for f in m.polygons]
            assert out["edges"]==[tuple(e.vertices) for e in m.edges]
            assert row["actual_simple"]==certs,row
            assert row["actual_common"]==expected,row
            stats.update(expected);row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError) as e:
            row.update(status="FAIL",reason=str(e)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_NGON_COMMON_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert all(stats[k]>0 for k in (-1,0,1)),stats
    return dict(native_cases=4,face_class_counts=dict(stats),boundary_sizes=sorted(sizes),central_invariant=False,arbitrary_emission=False)



def native_polygon_proxy_emission():
    """Prescribe actual native diagonal sets through a temporary one-face pose."""
    from functools import lru_cache
    proxies=[
        [(0,7),(0,0),(7,8),(6,8),(6,7)],
        [(1,3),(11,10),(0,4),(1,0),(10,6)],
        [(11,1),(8,4),(1,3),(8,3),(3,0)],
        [(10,8),(4,0),(11,8),(3,9),(3,6),(0,1)],
        [(7,9),(7,11),(2,7),(5,0),(6,9),(10,5)],
        [(9,9),(8,9),(6,5),(3,8),(4,9),(1,11),(4,2)],
        [(10,8),(6,7),(10,3),(2,8),(9,3),(2,6),(11,0)],
        [(3,6),(6,5),(9,2),(11,11),(4,8),(9,4),(0,11),(3,8)],
        [(3,3),(4,7),(2,0),(8,1),(6,7),(5,2),(7,2),(5,1)],
    ]
    children={mode:z.build_native_polygon_proxy_witness(bpy,ngon_method=mode) for mode in ("BEAUTY","CLIP")}
    for c in children.values():c.finish()
    @lru_cache(None)
    def tri(i,j):
        if j-i<2:return ((),)
        return tuple(a+b+((i,k,j),) for k in range(i+1,j) for a in tri(i,k) for b in tri(k,j))
    def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    fail=[];total=Counter();actual_plans=set()
    for trial,base in enumerate(proxies):
        n=len(base);valid=trial!=len(proxies) # all real proxy trials
        # Independent exhaustive proof of one valid triangulation proxy.
        choices=[T for T in tri(0,n-1) if all(orient(base[a],base[b],base[c])>0 for a,b,c in T)]
        assert len(choices)==1,(trial,choices)
        target=choices[0];actual_plans.add((n,target))
        # Real target geometry is convex, distinct from proxy, and shares
        # one edge with an untouched neighbor. One loose point and triangle
        # must also survive (including point/face corner data).
        V=[(float(j+2),float(j*j+30),0.) for j in range(n)]
        V.extend([(2.,27.,0.),(3.,28.,0.),(20.,0.,0.),(21.,0.,0.),(20.,1.,0.),(42.,7.,.125)])
        F=[tuple(range(n)),(1,0,n,n+1),(n+2,n+3,n+4)]
        rng=random.Random(53600+trial);order=list(range(len(V)));rng.shuffle(order);remap={k:j for j,k in enumerate(order)}
        shift=rng.randrange(n);F[0]=F[0][shift:]+F[0][:shift]
        fo=list(range(len(F)));rng.shuffle(fo);target_face=fo.index(0)
        obj=mesh("Native proxy fixture "+str(trial),[V[k] for k in order],[tuple(remap[k] for k in F[j]) for j in fo]);m=obj.data
        ids=m.attributes.new("ZB_TestParent","INT","FACE");uv=m.uv_layers.new(name="Island UV");ref=m.attributes.new(z.TRI_SOURCE,"FLOAT_VECTOR","CORNER")
        for f in m.polygons:
            k=f.index;ids.data[k].value=k+1
            mat=bpy.data.materials.new("Proxy fixture "+str(trial)+" face "+str(k));m.materials.append(mat);f.material_index=k
            for loop in f.loop_indices:
                p=m.vertices[m.loops[loop].vertex_index].co;ref.data[loop].vector=p
                uv.data[loop].uv=(p.x+k*.25,p.y-k*.125)
        pts=[(float(base[k][0]),float(base[k][1]),0.) for k in F[0]]
        expected={frozenset(V[k] for k in face) for face in target}
        row=dict(trial=trial,n=n,expected_triangles=[list(x) for x in target],modes={})
        try:
            for mode,child in children.items():
                def wrapper(invalid=False):
                    h,i,o=z.stage(bpy,"Actual supplied proxy "+mode,(("geo","Geometry","GEO"),),(("mesh","Actual output","GEO"),("posed","Temporary pose","GEO")))
                    line=h.node("Private ordered proxy coordinate records","GeometryNodeMeshLine");h.wire(line,Count=n-1 if invalid else n)
                    ix=h.output(h.node("Private proxy row address","GeometryNodeInputIndex"),"Index");p=(0.,0.,0.)
                    for k,q in enumerate(pts):p=h.switch("Fixture proxy row "+str(k),"VECTOR",h.compare("Actual row is "+str(k),"EQUAL",ix,k,"INT"),p,q)
                    proxy=h.set_position("Actual fixture-only proxy points",h.output(line,"Mesh"),p)
                    result=h.call("Actual selected polygon native proxy",child,geo=i["geo"],proxy=proxy,face=target_face,valid_in=True)
                    h.put(h.ins(o,"mesh"),result["mesh"]);h.put(h.ins(o,"posed"),result["posed"]);h.finish();return h
                h=wrapper();posed=evaluate(obj,h,"posed")
                posed_expected=[tuple(v.co) for v in m.vertices]
                for k,v in enumerate(m.polygons[target_face].vertices):posed_expected[v]=pts[k]
                assert posed["verts"]==posed_expected,(trial,mode,posed["verts"],posed_expected)
                assert posed["faces"]==[tuple(f.vertices) for f in m.polygons]
                out=evaluated_layers(obj,h,"mesh")
                assert out["verts"]==[tuple(v.co) for v in m.vertices],(trial,mode,out["verts"])
                emitted=set();parents=Counter()
                for f,p,us,mat,rs in zip(out["faces"],out["parent"],out["uv"],out["materials"],out["source_ref"]):
                    j=p-1;parents[j]+=1;actual=[out["verts"][k] for k in f]
                    assert m.materials[j].name==mat
                    if j==target_face:assert len(actual)==3;emitted.add(frozenset(actual))
                    else:
                        orig=[tuple(m.vertices[k].co) for k in m.polygons[j].vertices]
                        assert len(actual)==len(orig) and any(actual==orig[k:]+orig[:k] for k in range(len(orig)))
                    for v,u,r in zip(actual,us,rs):
                        assert tuple(r)==v and math.dist(u,(v[0]+j*.25,v[1]-j*.125))<1e-6
                assert emitted==expected and parents[target_face]==len(expected),(trial,mode,expected,emitted)
                assert len(out["faces"])==n and len(out["edges"])==len(m.edges)+n-3
                # All original actual edges remain, including the shared edge.
                assert {tuple(sorted(e)) for e in [tuple(e.vertices) for e in m.edges]}<={tuple(sorted(e)) for e in out["edges"]}
                shared=tuple(sorted((remap[0],remap[1])))
                assert sum(shared in {tuple(sorted((a,b))) for a,b in zip(f,f[1:]+f[:1])} for f in out["faces"])==2
                # Input positions and source face topology have not changed.
                assert [tuple(v.co) for v in m.vertices]==[V[k] for k in order]
                if trial==0:
                    guard=evaluate(obj,wrapper(True),"mesh");assert not guard["verts"] and not guard["faces"]
                total[mode]+=1;row["modes"][mode]=dict(triangles=len(emitted),faces=len(out["faces"]),exact_restoration=True)
            row["status"]="PASS"
        except (AssertionError,KeyError,ValueError,IndexError,TypeError) as e:
            row.update(status="FAIL",reason=str(e)[:3000],trace=traceback.format_exc(limit=5));fail.append(row)
        print("ZB_NGON_PROXY_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    assert not fail,[(r["trial"],r["reason"]) for r in fail]
    assert len(actual_plans)==len(proxies) and all(total[m]==len(proxies) for m in children),total
    return dict(native_cases=len(proxies),mode_trials=dict(total),distinct_plan_proxies=len(actual_plans),runtime_proxy_construction=False,arbitrary_emission_proven=False)



def native_graph_builder_name_limit():
    """Stable logical identities despite Blender's native node-name limit."""
    g,i,o=z.stage(bpy,"Name buffer regression",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
    prefix="Long shared logical prefix "+"Элемент "*12
    a=prefix+"first";b=prefix+"second"
    n=g.node(a,"GeometryNodeSetPosition");m=g.node(b,"GeometryNodeSetPosition")
    pos=g.output(g.node("Native unchanged position field","GeometryNodeInputPosition"),"Position")
    g.wire(n,Geometry=i["geo"],Position=pos);g.wire(m,Geometry=g.output(n),Position=pos);g.put(g.ins(o,"mesh"),g.output(m))
    report=g.finish()
    assert n.name!=m.name and len(n.name.encode("utf-8"))<=63 and len(m.name.encode("utf-8"))<=63
    assert g.nodes[a]==n and g.nodes[b]==m and n.name in g.depth and m.name in g.depth
    assert any(r[0]==n.name and r[2]==m.name for r in g.routes)
    obj=mesh("Builder route evaluation",[(1.,2.,3.)]);out=evaluate(obj,g,"mesh")
    assert out["verts"]==[(1.,2.,3.)]
    return dict(logical_ids=2,distinct_physical_ids=2,valid_native_links=report["links"])


def native_proxy_atlas_lookup():
    """Every labeled finite triangulation selects an exact unique proxy in GN."""
    from functools import lru_cache
    @lru_cache(None)
    def plans(i,j):
        if j-i<2:return ((),)
        return tuple(a+b+((i,k,j),) for k in range(i+1,j) for a in plans(i,k) for b in plans(k,j))
    def mask(n,T):
        diagonal=[(a,b) for a in range(n) for b in range(a+2,n) if (a,b)!=(0,n-1)]
        seen=Counter(tuple(sorted((x,y))) for t in T for x,y in zip(t,t[1:]+t[:1]))
        return sum(1<<j for j,d in enumerate(diagonal) if seen[d]==2)
    def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def on(a,b,c):return orient(a,b,c)==0 and sum((c[i]-a[i])*(c[i]-b[i]) for i in range(2))<=0
    def simple(P):
        if len(set(P))!=len(P):return False
        n=len(P)
        for i in range(n):
            a,b=P[i],P[(i+1)%n]
            for j in range(i+2,n):
                if i==0 and j==n-1:continue
                c,d=P[j],P[(j+1)%n]
                if (orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0) or any(on(*t) for t in ((a,b,c),(a,b,d),(c,d,a),(c,d,b))):return False
        return True
    child=z.build_proxy_atlas_witness(bpy);child.finish()
    fail=[];actual_counts=[]
    for n in range(5,9):
        requested=sorted({mask(n,T) for T in plans(0,n-1)})
        assert len(requested)==len(plans(0,n-1))
        obj=mesh("Independent proxy atlas evaluation "+str(n),[(0.,0.,0.)])
        h,i,o=z.stage(bpy,"Actual native batched proxy atlas queries",(("geo","Geometry","GEO"),),(("mesh","Mesh","GEO"),))
        empty=h.delete("Empty private result table",i["geo"],"POINT","ALL",True)
        ri,ro,prev=z.repeat_geo(h,"Evaluate all actual plan requests",len(requested),empty)
        idx=h.output(ri,"Iteration")
        q=h.xyz("Read independent fixture mask",z.index_vector_table(h,"Independent exhaustive requested masks",idx,[(float(m),0.,0.) for m in requested]))[0]
        A=h.call("Actual finite atlas lookup",child,n=n,mask=q)
        ix=h.output(h.node("Actual proxy boundary index","GeometryNodeInputIndex"),"Index")
        geo=z.store_point(h,"Record actual diagnostic query id",A["proxy"],z.ALT_GRAPH_LABEL,"INT",idx)
        geo=z.store_point(h,"Record actual ordered proxy point ordinal",geo,z.TRI_BEAUTY_CORNER,"INT",ix)
        h.wire(ro,Geometry=h.join("Collect complete independent proxy requests",prev,geo));h.put(h.ins(o,"mesh"),h.output(ro,"Geometry"));h.finish()
        out=evaluate(obj,h,"mesh");row=dict(n=n,requested=len(requested),actual_points=len(out["verts"]))
        try:
            records={}
            for p,j,k in zip(out["verts"],out["attrs"][z.ALT_GRAPH_LABEL],out["attrs"][z.TRI_BEAUTY_CORNER]):
                assert p[2]==0. and 0<=j<len(requested) and 0<=k<n
                assert k not in records.setdefault(j,{})
                records[j][k]=(p[0],p[1])
            assert len(records)==len(requested) and len(out["verts"])==n*len(requested)
            for j,m in enumerate(requested):
                P=[records[j][k] for k in range(n)]
                assert simple(P),(n,m,P)
                valid=[T for T in plans(0,n-1) if all(orient(P[a],P[b],P[c])>0 for a,b,c in T)]
                assert len(valid)==1 and mask(n,valid[0])==m,(n,m,P,valid)
            actual_counts.append(len(records));row["status"]="PASS"
        except (AssertionError,KeyError,IndexError,ValueError) as exc:
            row.update(status="FAIL",reason=str(exc)[:3000],trace=traceback.format_exc(limit=4));fail.append(row)
        print("ZB_PROXY_ATLAS_TRIAL "+json.dumps(row,allow_nan=False),flush=True)
    for n,m in ((9,1),(5,0),(5,-1),(8,1048576)):
        out=evaluate(mesh("Unsupported finite atlas input",[(0.,0.,0.)]),child,"proxy",n=n,mask=m)
        assert not out["verts"] and not out["faces"],(n,m,out)
    assert not fail,[(r["n"],r["reason"]) for r in fail]
    assert actual_counts==[5,14,42,132],actual_counts
    return dict(native_cases=4,labeled_plans=sum(actual_counts),native_lookup_counts=actual_counts,guard_cases=4,arbitrary_size=False)



def native_preview_selector():
    """Actual stage selection, object-local positions, guide points, cleanup and guards."""
    child=z.build_preview_candidate(bpy);child.finish()
    fields=(("geo","Geometry","GEO"),("mode","Mode","INT"),("axis","Axis","INT"),
            ("invert","Invert","BOOL"),("radius","Radius","DIST"),("invalid","Invalid stage","INT"))
    h,i,o=z.stage(bpy,"D13 preview native fixture",fields,
        (("mesh","Preview mesh component","GEO"),("points","Preview point component","GEO"),("state","Validity","GEO")))
    # Distinct native payloads: exact source face for Result, translated
    # source face for the two non-guide stages, real wire for both guides.
    p=h.output(h.node("Original fixture position","GeometryNodeInputPosition"),"Position")
    payload={"result":i["geo"]}
    for mode,name in ((3,"prepared"),(4,"sliced"),(5,"cutters")):
        payload[name]=h.set_position("Distinct supplied "+name,i["geo"],
            h.vector_math("Offset "+name,"ADD",p,(mode*10.,0.,0.)))
    for mode,name in ((1,"bent"),(2,"flat")):
        line=h.node("Actual "+name+" guide wire","GeometryNodeMeshLine")
        h.wire(line,Count=3,Start_Location=(mode*10.,1.,2.),Offset=(1.,.5,.25))
        payload[name]=z.store_point(h,"Private guide attribute "+name,h.output(line,"Mesh"),"Z_Bend_Station","INT",97)
    for mode,name in enumerate(("result","bent","flat","prepared","sliced","cutters")):
        payload[name+"_valid"]=h.compare("Stage "+name+" is valid","NOT_EQUAL",i["invalid"],mode,"INT")
    result=h.call("Actual D13 candidate",child,mode=i["mode"],axis=i["axis"],invert=i["invert"],radius=i["radius"],**payload)
    parts=h.node("Read actual components","GeometryNodeSeparateComponents");h.wire(parts,Geometry=result["preview"])
    h.put(h.ins(o,"mesh"),h.output(parts,"Mesh"))
    # Realize only the isolated marker component in this test fixture.
    # A marker must be a faceless mesh instance at each supplied station.
    markers=h.node("Inspect actual guide marker mesh","GeometryNodeRealizeInstances")
    h.wire(markers,Geometry=h.output(parts,"Instances"))
    h.put(h.ins(o,"points"),h.output(markers))
    state=h.node("Validity witness","GeometryNodeMeshLine");h.wire(state,Count=1)
    h.put(h.ins(o,"state"),h.set_position("Actual validity witness",h.output(state,"Mesh"),h.combine("Boolean as X",result["valid"],0.)))
    h.finish()
    V=[(0.,.25,1.),(1.,.5,1.),(0.,1.,1.)]
    obj=mesh("D13 actual distinct stage payloads",V,[(0,1,2)])
    a=obj.data.attributes.new("Z_Bend_Station","INT","POINT")
    for row in a.data:row.value=77
    def restore(p,axis,invert=False):
        x,y,zz=p
        if invert:x=-x
        return ((-zz,y,x),(x,-zz,y),(x,y,zz))[axis]
    cases=[]
    for mode in range(5):
        for axis in range(3):cases.append((mode,axis,bool(axis%2),.025 if axis!=2 else 0.,-1,True))
    cases.extend([(1,0,True,.1,-1,True),(2,0,True,-1.,-1,True),
                  (0,9,True,.025,-1,True),(1,9,False,.025,-1,False),(-1,0,False,.025,-1,False),(6,0,False,.025,-1,False)])
    cases.extend((mode,0,False,.025,mode,False) for mode in range(6))
    for mode,axis,invert,r,invalid,valid in cases:
        args=dict(mode=mode,axis=axis,invert=invert,radius=r,invalid=invalid)
        state=evaluate(obj,h,"state",**args)["verts"]
        a=evaluate(obj,h,"mesh",**args);b=evaluate(obj,h,"points",**args)
        assert state==[(float(valid),0.,0.)],(args,state)
        if not valid:
            assert not a["verts"] and not b["verts"],(args,a,b)
            continue
        if mode in (1,2):
            expected=[restore((mode*10.+k,1.+k*.5,2.+k*.25),axis,mode==1 and invert) for k in range(3)]
            assert a["verts"]==expected and not a["faces"] and {frozenset(e) for e in a["edges"]}=={frozenset((0,1)),frozenset((1,2))},(args,a)
            assert len(b["verts"])==36 and len(b["edges"])==90 and not b["faces"],(args,b)
            for p in expected:
                nearby=[v for v in b["verts"] if math.dist(v,p)<.25]
                assert len(nearby)==12 and all(abs(math.dist(v,p)-max(r,1e-5))<3e-6 for v in nearby),(args,b)
            assert "Z_Bend_Station" not in a["attrs"] and "Z_Bend_Station" not in b["attrs"],(args,a,b)
        else:
            expected=V if mode==0 else [restore((p[0]+mode*10.,p[1],p[2]),axis) for p in V]
            assert a["verts"]==expected and a["faces"]==[(0,1,2)] and not b["verts"],(args,a,b)
            if mode==0:assert a["attrs"]["Z_Bend_Station"]==[77]*3,a
            else:assert "Z_Bend_Station" not in a["attrs"],a
    return dict(native_cases=len(cases),defined=sum(c[-1] for c in cases),expected_guards=sum(not c[-1] for c in cases),
                scope="native selector of six supplied stage payloads; no Flat Guide generation claim")


def native_automatic_root_candidate():
    """Evaluate the actual generated TEST root, without rewiring Group Output.
    Change actual 5.3 modifier inputs, never the graph's socket links.
    """
    V=[(0.,-.125,0.),(3.,-.125,0.),(3.,.125,0.),(0.,.125,0.)]
    obj=mesh("D13 scoped automatic root candidate",V,[(0,1,2,3)])
    src=obj.data
    uv=src.uv_layers.new(name="Root UV")
    temp=src.attributes.new("Z_Bend_Station","INT","POINT")
    for a in temp.data:a.value=83
    parent=src.attributes.new("RootParent","INT","FACE");parent.data[0].value=37
    mat=bpy.data.materials.new("Root fixture material");src.materials.append(mat)
    for j in src.polygons[0].loop_indices:
        p=V[src.loops[j].vertex_index];uv.data[j].uv=(p[0]/3.,p[1]+.5)
    mod,report=z.generate(obj)
    assert report["status"]=="ASSEMBLED_UNVERIFIED" and mod.show_viewport and mod.show_render,report
    assert report["ready_for_manual_test"] and not report["manual_qa_ready"],report
    root=mod.node_group
    h=root
    output=next(n for n in h.nodes if n.bl_idname=="NodeGroupOutput")
    out=z.socket(output.inputs,"Geometry")
    assert len(out.links)==1 and out.links[0].from_node.name=="Bounds setup or normal output"
    def eval_():
        obj.update_tag();bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg)
        m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
        try:
            return dict(verts=[tuple(v.co) for v in m.vertices],faces=[tuple(f.vertices) for f in m.polygons],
                edges=[tuple(e.vertices) for e in m.edges],attrs=list(m.attributes.keys()),
                parent=[v.value for v in m.attributes["RootParent"].data] if "RootParent" in m.attributes else [],
                materials=[m.materials[f.material_index].name for f in m.polygons],
                uv=[tuple(q.uv) for q in m.uv_layers["Root UV"].data] if "Root UV" in m.uv_layers else [])
        finally:ev.to_mesh_clear()
    try:
        # Actual public default menu mapping first, then select internal Sliced
        # stage for an independent geometric comparison. No manual flags.
        final=eval_()
        assert len(final["faces"])>1 and final["verts"],final
        ids=json.loads(root["Z_Bend_public_socket_ids"])
        def set_input(key,value):
            prop=getattr(mod.properties.inputs,ids[key])
            prop.value=value
            assert (tuple(prop.value)==value if isinstance(value,tuple) else prop.value==value),(key,prop.value,value)
        def set_preview(index):
            set_input("preview",z.BY_KEY["preview"].entries[index])
        # R30: evaluate the same asymmetric canonical strip in each actual
        # local axis, using the public Bend Axis menu and unchanged Group Output.
        # Inverse permutations are independent of the generator implementation.
        for axis,restore in (("X",lambda p:(-p[2],p[1],p[0])),
                             ("Y",lambda p:(p[0],-p[2],p[1]))):
            for v,p in zip(src.vertices,V):v.co=restore(p)
            src.update()
            set_input("axis",axis)
            oriented=eval_()
            expected=[restore(p) for p in final["verts"]]
            assert len(oriented["verts"])==len(expected) and len(oriented["faces"])==len(final["faces"]), (axis,oriented)
            err=max(min(math.dist(p,q) for q in expected) for p in oriented["verts"])
            assert err<3e-5,(axis,err)
        for v,p in zip(src.vertices,V):v.co=p
        src.update()
        set_input("axis","Z")
        set_preview(4)
        sliced=eval_()
        assert len(sliced["verts"])==len(final["verts"]) and len(sliced["faces"])==len(final["faces"]), (sliced,final)
        for stage_result in (sliced,final):
            face_verts={v for f in stage_result["faces"] for v in f}
            face_edges={frozenset((f[j],f[(j+1)%len(f)])) for f in stage_result["faces"] for j in range(len(f))}
            assert len(face_verts)==len(stage_result["verts"]),("Loose points",stage_result)
            assert {frozenset(e) for e in stage_result["edges"]}==face_edges,("Loose edges",stage_result)

        guide=tagged_oracle(90,.5,8,1.5,1.5,.5,.5)
        X,_,_,S,_,_,_,_,forward,inverse=automatic_oracle(guide,0.,3.,0,4.,0,0.,0.,0.)
        oracle=deformation_oracle(guide,0,math.pi/2,0.,forward)
        xs=[]
        for x in sorted(X+[inverse(s) for s in S]):
            if not xs or x-xs[-1]>z.EPS_GUIDE:xs.append(x)
        for x in xs:
            assert sum(abs(v[0]-x)<2e-5 for v in sliced["verts"])==2,(x,sliced)
        expected=[oracle(p) for p in sliced["verts"]]
        err=max(min(math.dist(p,q) for q in expected) for p in final["verts"])
        assert err<3e-5,err
        assert final["parent"]==sliced["parent"]==[37]*len(final["faces"])
        assert final["materials"]==sliced["materials"]==[mat.name]*len(final["faces"])
        assert final["uv"]==sliced["uv"] and len(final["uv"])>4
        assert not any(n.startswith("Z_Bend_") for n in final["attrs"]+sliced["attrs"])
        # Flat Guide and physical cuts use the exact same finalized rows.
        set_preview(2)
        flat=eval_()
        assert not flat["faces"] and len(flat["edges"])==len(flat["verts"])-1
        assert len(flat["verts"])==len(xs) and all(abs(v[0]-x)<2e-5 and abs(v[1])+abs(v[2])<2e-5 for v,x in zip(flat["verts"],xs)),flat
        # Change the actual public controls, with no rewiring or mock planner.
        set_preview(0)
        set_input("triangulate",True)
        # TEST 06: real curved-strip Symmetric must now triangulate, with
        # no vanished geometry, new vertices, or independent Beauty choices
        # on actual mirror pairs. Central self-faces may use either diagonal.
        symmetric=eval_()
        assert len(symmetric["verts"])==len(final["verts"]) and len(symmetric["faces"])==2*len(final["faces"]),symmetric
        assert all(len(face)==3 for face in symmetric["faces"]),symmetric
        assert Counter(symmetric["verts"])==Counter(final["verts"]),symmetric
        assert symmetric["parent"]==[37]*len(symmetric["faces"])
        assert symmetric["materials"]==[mat.name]*len(symmetric["faces"])
        def geom_edges(m):
            return {tuple(sorted((m["verts"][a],m["verts"][b]))) for a,b in m["edges"]}
        diagonals=geom_edges(symmetric)-geom_edges(final)
        def reflect(p):return (1.5-p[1],1.5-p[0],p[2])
        for a,b in diagonals:
            ra,rb=reflect(a),reflect(b)
            # A central quad spanning the mirror plane may not possess an
            # invariant diagonal. Test the noncentral diagonals only.
            if (a[0]+a[1]-1.5)*(b[0]+b[1]-1.5)>0.:
                assert any(min(max(math.dist(ra,c),math.dist(rb,d)),max(math.dist(ra,d),math.dist(rb,c)))<3e-5
                    for c,d in diagonals),(a,b,ra,rb,diagonals)
        set_input("tri_method","Symmetric Alternate")
        alternate=eval_()
        assert len(alternate["verts"])==len(final["verts"]) and len(alternate["faces"])==2*len(final["faces"]),alternate
        assert all(len(face)==3 for face in alternate["faces"]),alternate
        assert Counter(alternate["verts"])==Counter(final["verts"]),alternate
        alternate_diagonals=geom_edges(alternate)-geom_edges(final)
        for a,b in alternate_diagonals:
            ra,rb=reflect(a),reflect(b)
            if (a[0]+a[1]-1.5)*(b[0]+b[1]-1.5)>0.:
                assert any(min(max(math.dist(ra,c),math.dist(rb,d)),max(math.dist(ra,d),math.dist(rb,c)))<3e-5
                    for c,d in alternate_diagonals),(a,b,ra,rb,alternate_diagonals)
        set_input("tri_method","Beauty")
        beauty_mesh=eval_()
        assert len(beauty_mesh["verts"])==len(final["verts"]) and len(beauty_mesh["faces"])==2*len(final["faces"]),beauty_mesh
        assert all(len(face)==3 for face in beauty_mesh["faces"]),beauty_mesh
        set_input("triangulate",False)
        # Q139: actual public Distance RNA path, no internal rewiring.
        set_preview(1)
        original_guide=eval_()
        set_input("margins",(.5,.5))
        set_input("snap_margins",True)
        assert eval_()==original_guide, "Sub-shoulder Distance must not activate Snap"
        set_input("snap_margins",False)
        set_input("margins",(1.25,0.))
        extended_guide=eval_()
        assert abs(math.dist(extended_guide["verts"][0],extended_guide["verts"][1])-1.25)<3e-5,extended_guide
        # Start follows the post-margin guide. Compare the unchanged end in the
        # fixed virtual-corner frame so translation does not mask the invariant.
        set_input("origin_anchor","Corner")
        extended_corner=eval_()
        set_input("margins",(0.,0.))
        assert math.dist(extended_corner["verts"][-1],eval_()["verts"][-1])<3e-5,extended_corner
        set_input("origin_anchor","Start")
        set_input("margins",(0.,0.))
        assert eval_()==original_guide
        set_preview(2)
        set_input("manual",True)
        set_input("width",25.)
        A=next(s for s,(_,t) in zip(S,guide) if t&2)
        B=next(s for s,(_,t) in zip(S,guide) if t&4)
        MX,_,_,minverse=fixed_mapping_oracle(0.,3.,0.,S[-1],0.,0.,A,B,25.,0.)
        want=[]
        for x in sorted(MX+[minverse(s) for s in S]):
            if not want or x-want[-1]>z.EPS_GUIDE:want.append(x)
        manual_flat=eval_()
        assert len(manual_flat["verts"])==len(want) and all(abs(v[0]-x)<2e-5 for v,x in zip(manual_flat["verts"],want)),(manual_flat,want)
        assert any(abs(v[0]-x)>1e-3 for v,x in zip(manual_flat["verts"],xs)),(manual_flat,flat)
        set_preview(4)
        manual_sliced=eval_()
        for x in want:assert sum(abs(v[0]-x)<2e-5 for v in manual_sliced["verts"])==2,(manual_sliced,want)
        set_preview(0)
        set_input("width",-100.)
        blocked=eval_()
        # Invalid mapping aborts the computation, but the public modifier
        # displays the exact source, including attributes and material.
        assert blocked["verts"]==V and blocked["faces"]==[(0,1,2,3)],blocked
        assert blocked["parent"]==[37] and blocked["materials"]==[mat.name]
        assert blocked["uv"]==[tuple(q.uv) for q in uv.data]
        assert "Z_Bend_Station" in blocked["attrs"]
        set_preview(4)
        invalid_preview=eval_()
        assert invalid_preview==blocked,invalid_preview
        set_preview(0)
        # Show Bounds must display the original mesh plus exactly eight
        # box vertices and twelve edges, even with an invalid Mapping request.
        set_input("bounds_mode","Custom")
        set_input("bounds_min",(-1.,-.5,-.25))
        set_input("bounds_max",(4.,.5,1.))
        set_input("show_bounds",True)
        bounds=eval_()
        assert len(bounds["faces"])==1 and len(bounds["verts"])==12 and len(bounds["edges"])==16,bounds
        occupied={j for f in bounds["faces"] for j in f}
        assert {tuple(bounds["verts"][j]) for j in occupied}==set(V),bounds
        box=[v for j,v in enumerate(bounds["verts"]) if j not in occupied]
        assert {tuple(v) for v in box}=={(x,y,zz) for x in (-1.,4.) for y in (-.5,.5) for zz in (-.25,1.)},box
        assert bounds["parent"]==[37] and bounds["materials"]==[mat.name]
        assert bounds["uv"]==[tuple(q.uv) for q in uv.data]
        set_input("show_bounds",False)
        set_input("bounds_mode","Auto")
        # All-False Result must preserve exact original data even with
        # an otherwise invalid requested selected pipeline.
        set_preview(0)
        set_input("selective",False)
        bypass=eval_()
        assert bypass["verts"]==V and bypass["faces"]==[(0,1,2,3)] and "Z_Bend_Station" in bypass["attrs"],bypass
        assert bypass["parent"]==[37] and bypass["materials"]==[mat.name]
        assert bypass["uv"]==[tuple(q.uv) for q in uv.data]
        assert mod.show_viewport and mod.show_render and root==h
        return dict(native_cases=12,output_vertices=len(final["verts"]),output_faces=len(final["faces"]),max_position_error=err,
            exact_bypass=True,blocked_modes=[],bounds_routed=True,canonical_flat=True,manual_dispatch=True,invalid_manual_source_visible=True,beauty_routed=True,curved_symmetry_routed=True,public_result_routed=True,public_axis_cases=3,public_RNA_inputs=True)
    finally:
        obj.modifiers.remove(mod)
        bpy.data.node_groups.remove(h)


for case,fn in [("G01_public_build",public_build),("G02_selective",selective),("G03_axis_mirror",prepare),
                ("G04_five_point_seed",five_point_seed),("G01_size_modes",size_modes),("G04_G05_guide_pair",guides),("G04_scope_guard",guide_scope),("G08_single_plane_cut",single_plane_cut),("G04_profile_field",profile_field),("G04_chord_field",chord_field),("G04_PCR",pcr_fixture),("G04_general_guide",general_guides),("G04_G05_unified_guide",unified_guides),("G06_automatic_mapping",automatic_mapping),("G06_straight_margins",straight_margins),("G08_axis_repeat",repeated_axis_cuts),("G08_axis_frame_experiment",axis_frame_experiment),("G08_axis_repeat_postcondition",axis_repeat_postcondition),("G09_deformed_meshes",deformed_meshes),("G07_cut_plan_contract",cut_plan_contract),("G07_finalized_flat_candidate",finalized_flat_plan_contract),("G07_G08_G09_pipeline",cut_plan_pipeline),("G08_G12_island_pipeline",island_pipeline),("G06_manual_fixed",manual_fixed),("G06_G09_manual_pipeline",manual_cut_pipeline),("G06_snap_straights",snapped_margins),("G06_fit_snap_manual",fit_snap_manual),("G06_G09_fit_snap_pipeline",fit_snap_cut_pipeline),("G06_G09_exterior_snap",exterior_snap_manual),("G06_G09_fixed_snap_extended",fixed_snap_extended),("G06_G09_exact_request_witness",exact_request_witness),("G07_follow_cut_union",follow_union_contract),("G07_G09_follow_profile",follow_profile_pipeline),("G08_planar_triangle",planar_triangle_cut),("G10_planar_support",planar_support_pipeline),("G11_native_emitter",native_triangle_emitter),("G11_source_lineage",triangle_source_lineage),("G11_quad_cycle_witness",quad_cycle_witness),("G11_quad_diagonal_witness",quad_diagonal_witness),("G11_forced_quad_symmetry",forced_quad_symmetry),("G11_native_beauty_witness",native_beauty_witness),("G11_actual_mapped_reflection",actual_mapped_reflection),("G11_native_quad_plan",native_quad_symmetry_plan),("G11_alternate_parity",alternate_parity_witness),("G11_regular_strip",regular_strip_witness),("G11_strip_components",lambda:regular_strip_witness(True)),("G11_strip_graph",lambda:regular_strip_witness(True,True)),("G11_alternate_emission",actual_alternate_emission),("G11_ngon_api_inventory",native_ngon_api_inventory),("G11_general_polygon_cycles",general_polygon_cycle_witness),("G11_ngon_convex_native",native_ngon_convex_compatibility),("G11_ngon_common_feasibility",native_ngon_common_feasibility),("G11_ngon_proxy_emission",native_polygon_proxy_emission),("G01_long_node_ids",native_graph_builder_name_limit),("G11_proxy_atlas_lookup",native_proxy_atlas_lookup),("G13_preview_selector",native_preview_selector),("G13_automatic_root_candidate",native_automatic_root_candidate)]:
    run(case,fn)
report=dict(schema=1,suite="ZB_GENERATOR_CHECKPOINT_51",version=list(bpy.app.version),
            build_hash=bpy.app.build_hash.decode() if isinstance(bpy.app.build_hash,bytes) else bpy.app.build_hash,
            source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
            fixtures_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
            cases=CASES,manual_qa_ready=False)
print("ZB_GENERATOR_REPORT "+json.dumps(report,allow_nan=False),flush=True)
if any(c["status"]!="PASS" for c in CASES):raise RuntimeError("Generator checkpoint tests failed")

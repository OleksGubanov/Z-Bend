"""Test actual D02/D08/D12 with identical global stations, independently and joined."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import traceback
import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import z_bend as z
z.require_target(bpy)

def quad(x0,x1,y0,y1,z0=0.,z1=None):
    z1=z0 if z1 is None else z1
    return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],[(0,1,2,3)]

def make_mesh(name,parts,bridge=False):
    v=[];f=[];labels=[]
    for n,(verts,faces,label) in enumerate(parts):
        f.extend(tuple(len(v)+i for i in face) for face in faces)
        labels.extend([label]*len(faces));v.extend(verts)
    mesh=bpy.data.meshes.new(name)
    edges=[(0,len(parts[0][0]))] if bridge else []
    mesh.from_pydata(v,edges,f);mesh.update()
    marker=mesh.attributes.new("Island lineage","INT","FACE")
    uv=mesh.uv_layers.new(name="Island UV")
    for face,label in zip(mesh.polygons,labels):
        marker.data[face.index].value=label
        material=bpy.data.materials.get("Island "+str(label)) or bpy.data.materials.new("Island "+str(label))
        if material.name not in mesh.materials:mesh.materials.append(material)
        face.material_index=mesh.materials.find(material.name)
        for j in face.loop_indices:
            x,y,zz=mesh.vertices[mesh.loops[j].vertex_index].co
            uv.data[j].uv=(label+x*.1, label+y*.2+zz*.15)
    return mesh

def snapshot(m):
    verts=[tuple(v.co) for v in m.vertices]
    mark=m.attributes.get("Island lineage")
    uv=m.uv_layers.get("Island UV")
    fmt=lambda p:tuple(round(float(c),7) for c in p)
    fc=Counter()
    for face in m.polygons:
        label=mark.data[face.index].value if mark else 0
        material=m.materials[face.material_index]
        data=[(fmt(verts[m.loops[j].vertex_index]),fmt(uv.data[j].uv) if uv else ()) for j in face.loop_indices]
        key=min(tuple(data[k:]+data[:k]) for k in range(len(data)))
        fc[(label,material.name if material else "",key)]+=1
    ec=Counter(tuple(sorted((fmt(verts[a]),fmt(verts[b])))) for a,b in (e.vertices for e in m.edges))
    return Counter(fmt(p) for p in verts),ec,fc

def components(mesh):
    adj=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices;adj[a].append(b);adj[b].append(a)
    groups=[];ids=[-1]*len(adj)
    for j in range(len(adj)):
        if ids[j]!=-1:continue
        idx=len(groups);stack=[j];ids[j]=idx;comp=[]
        while stack:
            k=stack.pop();comp.append(k)
            for n in adj[k]:
                if ids[n]==-1:ids[n]=idx;stack.append(n)
        groups.append(comp)
    labels=[set() for _ in groups]
    mark=mesh.attributes.get("Island lineage")
    if mark:
        for face in mesh.polygons:
            assert len({ids[v] for v in face.vertices})==1
            labels[ids[face.vertices[0]]].add(mark.data[face.index].value)
    return [(len(vertices),sorted(labs)) for vertices,labs in zip(groups,labels)]

def main(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cut=z.build_axis_cut(bpy)
    repeat=z.build_axis_repeat(bpy,cut,guard=True)
    plan=z.build_finalized_plan_filter(bpy)
    dispatch=z.build_island_slicing(bpy,plan,repeat,canonical=True)
    select=z.build_selective(bpy)
    finish=z.build_finish(bpy)
    g,i,o=z.stage(bpy,"Fixed-station actual island isolation",(("geo","Geometry","GEO"),("output","Output","INT")),
                  (("out","Geometry","GEO"),))
    line=g.node("Five fixed global stations","GeometryNodeMeshLine")
    g.wire(line,Count=5,Start_Location=(-1.,0.,0.),Offset=(.5,0.,0.))
    p=g.output(g.node("Fixed row position","GeometryNodeInputPosition"),"Position")
    x,_,_=g.xyz("Fixed station X",p)
    rows=z.store_point(g,"Canonical row X",g.output(line,"Mesh"),z.MAP_X,"FLOAT",x)
    split=g.call("Actual selected surface only",select,geo=i["geo"],mask=True,realize=False)
    res=g.call("Actual original island dispatch",dispatch,geo=split["selected"],rows=rows,valid_in=True,collect=True)
    final=g.call("Actual finish join",finish,geo=res["cut"],bypass=split["bypass"],has_faces=split["has_faces"],axis=2,invert=False)
    # Evaluated faces in valid output ensure actual guarded path, not fallback.
    wire=g.node("Validity point","GeometryNodeMeshLine");g.wire(wire,Count=1)
    state=g.set_position("Validity as X",g.output(wire,"Mesh"),g.combine("Validity",res["valid"],0.,0.))
    out=res["cut"]
    for j,geo in ((1,res["cutters"]),(2,final["result"]),(3,state),(4,split["selected"]),(5,split["bypass"])):
        out=g.switch("Output "+str(j),"GEOMETRY",g.compare("Select "+str(j),"EQUAL",i["output"],j,"INT"),out,geo)
    g.put(g.ins(o,"out"),out)
    for child in (cut,repeat,plan,dispatch,select,finish,g):child.finish()
    obj=bpy.data.objects.new("Island fixture",bpy.data.meshes.new("Empty"))
    bpy.context.scene.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    mod=obj.modifiers.new("Actual D08","NODES");mod.node_group=g.tree
    prop=getattr(mod.properties.inputs,g.io["output"].identifier)
    def get(mesh,k):
        obj.data=mesh;prop.value=k;obj.update_tag()
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        return bpy.data.meshes.new_from_object(obj.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    def part(a,b,label):return (*quad(a[0],a[1],b[0],b[1],b[2],b[3] if len(b)>3 else None),label)
    A=part((-2.,2.),(-1.,1.,0.),11)
    B=part((-2.,2.),(-1.,1.,0.),22)
    test_cases=[
        ("exactly coincident, disconnected",A,B,False),
        ("separation below R26 EPS",A,part((-2.,2.),(-1.,1.,.5e-6),22),False),
        ("coplanar overlapping",A,part((-1.25,1.25),(-.25,1.5,0.),22),False),
        ("crossing surfaces",A,part((-2.,2.),(-1.,1.,-1.,1.),22),False),
        ("touching edge with separate indices",A,part((-2.,2.),(1.,2.,0.),22),False),
        ("partial X overlap",A,part((0.,3.),(-1.,1.,0.),22),False),
        ("loose bridge is excluded from cutting",A,part((-2.,2.),(-1.,1.,2.),22),True),
    ]
    reports=[]
    for name,a,b,bridge in test_cases:
        try:
            combined=make_mesh(name,[a,b],bridge)
            source_snapshot=snapshot(combined)
            solo=[make_mesh(name+" solo "+str(p[-1]),[p]) for p in (a,b)]
            source=get(combined,4)
            assert len(components(source))==2,components(source)
            results=[get(m,0) for m in solo]
            both=get(combined,0)
            state=get(combined,3)
            assert len(state.vertices)==1 and state.vertices[0].co.x==1.,[(tuple(v.co)) for v in state.vertices]
            observed=snapshot(both);expected=[Counter(),Counter(),Counter()]
            for m in results:
                for t,s in zip(expected,snapshot(m)):t.update(s)
            assert tuple(expected)==observed,[(sum(e.values()),sum(o.values()),len(e-o),len(o-e)) for e,o in zip(expected,observed)]
            pairs=components(both)
            assert len(pairs)==2 and sorted(labels for _,labels in pairs)==[[11],[22]],pairs
            actual_cut=get(combined,1);slicers=[get(m,1) for m in solo]
            # Cutter metrics/positions are independent of an overlapping neighbour.
            assert Counter(tuple(v.co) for v in actual_cut.vertices)==sum((Counter(tuple(v.co) for v in m.vertices) for m in slicers),Counter())
            assert snapshot(combined)==source_snapshot,"source mutated"
            if bridge:
                bypass=get(combined,5);restored=get(combined,2)
                assert len(bypass.edges)==1 and len(bypass.vertices)==2 and not bypass.polygons
                assert len(restored.vertices)==len(both.vertices)+2 and len(restored.edges)==len(both.edges)+1
            reports.append(dict(case=name,status="PASS",components=pairs,cuts=len(actual_cut.polygons),vertices=len(both.vertices),
                                faces=len(both.polygons),bypass_loose_edge=bool(bridge)))
        except Exception:
            reports.append(dict(case=name,status="FAIL",error=traceback.format_exc(limit=5)))
        print("ISOLATION_CASE",json.dumps(reports[-1]),flush=True)
    # A true topological connection through a common point is one Mesh Island.
    # It should not be artificially split into two islands by UV/material seams.
    verts=[(-2.,-1.,0.),(0.,-1.,0.),(0.,1.,0.),(-2.,1.,0.),(2.,1.,0.),(2.,2.,0.),(0.,2.,0.)]
    common=make_mesh("shared vertex",[ (verts,[(0,1,2,3),(2,4,5,6)],33) ])
    surface=get(common,4);slices=get(common,0);cuts=get(common,1)
    assert len(components(surface))==1 and len(components(slices))==1
    assert len(cuts.polygons)==5
    reports.append(dict(case="shared topological point",status="PASS",components=components(slices),cuts=len(cuts.polygons)))
    print("ISOLATION_CASE",json.dumps(reports[-1]),flush=True)
    report=dict(version=list(bpy.app.version),build_hash=bpy.app.build_hash.decode(),source_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),cases=reports)
    Path(path).write_text(json.dumps(report,indent=2))
    if any(r["status"]!="PASS" for r in reports):raise RuntimeError("Island isolation failed")
if __name__=="__main__":main(sys.argv[-1])

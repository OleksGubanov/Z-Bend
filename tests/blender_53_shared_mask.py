"""Exercise one Boolean FACE attribute across two live Z-Bend modifiers."""
from collections import Counter
from pathlib import Path
import bpy, json, math, sys
assert bpy.app.version[:2]==(5,3)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import z_bend

if bpy.context.scene.name=="Guide • Wall + Window":
    bpy.context.window.scene=bpy.data.scenes["Z-Bend 1.4 • Local Transit"]
obj=bpy.context.object
if not obj or not obj.modifiers:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=bpy.data.objects.new("Test",bpy.data.meshes.new("Source"))
    bpy.context.collection.objects.link(obj)
    first,report=z_bend.generate(obj)
    assert not report["errors"]
else:first=obj.modifiers[0]
ids=json.loads(first.node_group["Z_Bend_public_socket_ids"])
assert 'invert_selective' in ids,'Missing Invert Selective'
assert getattr(first.properties.inputs,ids["invert_selective"]).value is False
def check_example():
    scene=bpy.data.scenes["Z-Bend 1.4 • Selective"]
    assert len(scene.objects)==1
    example=scene.objects[0]
    assert len(example.modifiers)==2
    previous=bpy.context.window.scene
    try:
        bpy.context.window.scene=scene
        assert bpy.context.active_object==example and example.select_get()
        for j,m in enumerate(example.modifiers):
            assert m.node_group==first.node_group
            def setting(k):return getattr(m.properties.inputs,ids[k])
            assert setting("selective").type=='ATTRIBUTE' and setting("selective").attribute_name=="Bend_A"
            assert setting("invert_selective").value==bool(j)
            assert not setting("only_selective").value
        def sides():
            example.update_tag()
            dg=bpy.context.evaluated_depsgraph_get()
            dg.update()
            evaluated=example.evaluated_get(dg).data
            assert not [w.message for m in example.modifiers for w in m.node_warnings]
            parts=[Counter(),Counter()]
            for face in evaluated.polygons:
                mask=evaluated.attributes['Bend_A'].data[face.index].value
                assert (face.center.z>1.5)==mask
                parts[int(not mask)][tuple(sorted(tuple(evaluated.vertices[n].co) for n in face.vertices))]+=1
            return parts
        both=sides()
        for part in (0,1):
            inactive=example.modifiers[1-part]
            inactive.show_viewport=False
            only=sides()
            assert only[part]==both[part] and only[1-part]!=both[1-part]
            inactive.show_viewport=True
    finally:
        bpy.context.window.scene=previous
    print("PASS: Selective scene, two independent islands share Bend_A",flush=True)
if bpy.data.filepath and "transit_mode" in ids:
    check_example()

mesh=bpy.data.meshes.new("Two separate islands")
mesh.from_pydata([v for z in (0.,1.6) for v in [(-1.5,0.,z),(1.5,0.,z),(1.5,0.,z+1.25),(-1.5,0.,z+1.25)]],
                 [],[(0,1,2,3),(4,5,6,7)])
mesh.update()
for j in range(2):
    mesh.materials.append(bpy.data.materials.new("Part "+str(j)))
    mesh.polygons[j].material_index=j
mask=mesh.attributes.new("Both","BOOLEAN","FACE")
mask.data[0].value=True
mask.data[1].value=False
uv=mesh.uv_layers.new(name="UVMap")
for loop in mesh.loops:
    x,y,z=mesh.vertices[loop.vertex_index].co
    uv.data[loop.index].uv=(x,z)
obj.data=mesh
def setv(m,**kw):
    for k,v in kw.items():getattr(m.properties.inputs,ids[k]).value=v
def configure(m,part):
    p=getattr(m.properties.inputs,ids['selective'])
    p.type='ATTRIBUTE'
    p.attribute_name="Both"
    setv(m,invert_selective=bool(part),origin_anchor='Corner',anchor_offset=(part*3.,0.,0.),
         bounds_mode='Auto',invert=False,angle=math.radians(90 if not part else -60),
         preview='Result',only_selective=False,segments=3)
def snapshot():
    obj.update_tag()
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    out=obj.evaluated_get(dg).data
    assert not [w.message for m in obj.modifiers for w in m.node_warnings]
    result=[Counter(),Counter()]
    assert out.attributes['Both'].domain=='FACE'
    for p in out.polygons:
        i=p.material_index
        assert out.attributes['Both'].data[p.index].value==(i==0)
        result[i][tuple(sorted((tuple(out.vertices[out.loops[j].vertex_index].co),tuple(out.uv_layers.active.data[j].uv))
                         for j in p.loop_indices))]+=1
    return result
solo=[]
for part in (0,1):
    configure(first,part)
    result=snapshot()
    assert len(result[part])>1 and len(result[1-part])==1
    solo.append(result[part])
    setv(first,only_selective=True)
    isolated=snapshot()
    assert isolated[part]==solo[part] and not isolated[1-part]
    setv(first,preview="Sliced Mesh")
    check=snapshot()
    assert len(check[part])>1 and not check[1-part]
for part in (0,1):
    configure(first,part)
    second=obj.modifiers.new('Complement','NODES')
    second.node_group=first.node_group
    # A modifier created on a saved example starts with group defaults, not
    # the first modifier's saved Freeze, guide and mapping. Match the fixture.
    for k,identifier in ids.items():
        if k=="selective":continue
        v=getattr(first.properties.inputs,identifier).value
        if z_bend.BY_KEY[k].kind in ("PAIR","ANGLES","VECTOR"):v=tuple(v)
        getattr(second.properties.inputs,identifier).value=v
    configure(second,1-part)
    assert snapshot()==solo,part
    obj.modifiers.remove(second)
assert [x.value for x in mesh.attributes["Both"].data]==[True,False]
print("PASS: same FACE mask, complement, both stack orders, Only Selective and UVs")

"""Run on examples/Z-Bend-1.3-Transit.blend with Blender 5.3.0 to rebuild the 1.4 example.
Pass the destination .blend after --. Only the new copy is saved.
"""
from pathlib import Path
import bpy,sys,json,math
assert bpy.app.version==(5,3,0)
assert bpy.app.build_hash==b'02f0899d78e3'
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
destination=Path(sys.argv[sys.argv.index("--")+1]).resolve()
assert destination.suffix==".blend" and destination!=Path(bpy.data.filepath).resolve()
import z_bend
obj=bpy.context.object
assert obj.name=="Window | Z-Bend" and bpy.data.filepath.endswith("Z-Bend-1.3-Transit.blend")
old=obj.modifiers[0]
saved={}
for key,identifier in json.loads(old.node_group["Z_Bend_public_socket_ids"]).items():
    if key not in z_bend.BY_KEY:continue
    value=getattr(old.properties.inputs,identifier).value
    saved[key]=tuple(value) if z_bend.BY_KEY[key].kind in ("PAIR","ANGLES","VECTOR") else value
obj.modifiers.remove(old)
bpy.data.orphans_purge(do_recursive=True)
mod,report=z_bend.generate(obj)
assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
# Preserve the former quarter-turn preset in Manual for an A/B comparison.
fraction=100.*.52/(1.5-.02/math.sqrt(2.)-.58)
saved.update(length_mode="Custom Length",custom_length=3.2,angle=math.pi/2.,invert=False,
    freeze=(.58,.58),snap_freeze=False,thickness_compensation=0.,thickness_start=100.,thickness_end=100.,
    thickness_start_cuts=(1.1,.58),thickness_end_cuts=(1.1,.58),
    thickness_start_scale=100.,thickness_end_scale=100.,
    thickness_start_angles=(math.pi/8.,0.),thickness_end_angles=(-math.pi/8.,0.),
    transit_mode="Automatic",transit_symmetric=True,transit_position=fraction,transit_end_position=fraction,
    invert_selective=False,preview="Result")
for key,v in saved.items():getattr(mod.properties.inputs,ids[key]).value=v
obj.update_tag()
dg=bpy.context.evaluated_depsgraph_get();dg.update()
out=obj.evaluated_get(dg).data
print("BUILD",len(out.vertices),len(out.polygons),len(out.loop_triangles),[w.message for w in mod.node_warnings],flush=True)
for p in mod.node_group.interface.items_tree:
    if p.item_type=='PANEL':
        setattr(mod.properties.panels,"open_"+str(p.identifier),p.name=="Thickness Compensation")
print("PANEL",[(s.name,s.identifier) for s in mod.node_group.interface.items_tree if s.parent and s.parent.name=='Thickness Compensation'])
bpy.context.scene.name="Z-Bend 1.4 • Local Transit"
bpy.context.preferences.filepaths.save_version=0
note=bpy.data.texts.get("Z-Bend • Как пользоваться") or bpy.data.texts.new("Z-Bend • Как пользоваться")
note.use_fake_user=True
note.from_string("""Z-Bend 1.4  /  Local Transit
Рама уже настроена. Запускать Python не требуется.
Исходная длина 3 м, итоговая длина 3,2 м, клетка исходной текстуры 50 мм.

Thickness Compensation → Transit Mode → Automatic
В примере угол 90°, Main 0%, Start и End 100%. Freeze с обеих сторон 580 мм.
Position 57,404% задаёт сечение в 1100 мм от торца до изменения длины.
0% отключает переход. На 100% он доходит до дуги и оба реза прямые.
Снимите Symmetric, чтобы отдельно задать End Position.
Угол и масштаб свободного реза вычисляются для каждой стороны по профилю
и длинам после изгиба. При изменении Custom Mesh Length исходный рез может
сместиться. Цель расчёта — выровнять шаг клеток по обе стороны от реза
на каждой стенке. Внутренняя и наружная стенки сохраняют разный шаг.

В Thickness Compensation выберите Transit Mode → Manual и раскройте Manual Transit.
Тут можно отдельно задать расстояния, углы, Scale и Pivot.
Оба Scale мышью меняются от 50% до 150%. Для значений вне диапазона введите
число с клавиатуры. При одинаковых расстояниях переход выключен.
В Manual сохранён прежний вариант с углами ±22,5° и Scale 100%.
Для прямого реза задайте оба Cut Angle в 0°. Pivot работает при Scale,
отличном от 100%, и двух свободных границах на этой стороне.
Наклон и масштаб могут подвинуть соседние вершины в месте прохода реза.
Advanced → Preview → Sliced Mesh показывает нарезку до изгиба.
Перед экспортом верните Result.

Два острова с одним булевым атрибутом граней
В сцене Z-Bend 1.4 • Selective верхняя планка помечена Bend_A, нижняя
выбрана через Invert Selective. Попробуйте менять угол каждой по отдельности.
Укажите один атрибут в Selective на обоих модификаторах. На втором включите
Invert Selective. Оставьте Only Selective выключенным на обоих.

Чтобы перенести пример, добавьте Window | Z-Bend через File → Append → Object.
Скопируйте модификатор и подгоните Bounds к своему мешу.
""")
assert not list(mod.node_warnings)
assert len(out.vertices)>len(obj.data.vertices) and len(out.loop_triangles)==4160


def add_selective_scene():
    """A separate, two-island example. Keep the original window scene untouched."""
    scene=bpy.data.scenes.new("Z-Bend 1.4 • Selective")
    scene.world=bpy.context.scene.world
    scene.unit_settings.system="METRIC"
    scene.unit_settings.length_unit="MILLIMETERS"
    vertices=[];faces=[];slots=[]
    profile=[(-.15,-.28),(.15,-.28),(.18,-.25),(.18,.25),
             (.15,.28),(-.15,.28),(-.18,.25),(-.18,-.25)]
    for mid,fill,rim in ((2.15,0,1),(.85,4,5)):
        first=len(vertices)
        vertices.extend((x,y,z+mid) for x in (-1.5,1.5) for y,z in profile)
        left=tuple(range(first,first+8));right=tuple(range(first+8,first+16))
        faces.extend([left[::-1],right]);slots.extend([2,2])
        for j in range(8):
            k=(j+1)%8
            faces.append((left[j],left[k],right[k],right[j]))
            slots.append(rim if j%2 else fill)
    source=bpy.data.meshes.new("Two profiles • one mask")
    source.from_pydata(vertices,[],faces)
    source.update()
    for mat in obj.data.materials:source.materials.append(mat)
    mask=source.attributes.new("Bend_A","BOOLEAN","FACE")
    for p,material in zip(source.polygons,slots,strict=True):
        p.material_index=material
        mask.data[p.index].value=p.center.z>1.5
    example=bpy.data.objects.new("Two islands | Bend_A",source)
    scene.collection.objects.link(example)
    view=scene.view_layers[0]
    view.objects.active=example
    example.select_set(True,view_layer=view)
    for part,title in enumerate(("A | Bend_A","B | Invert Selective")):
        m=example.modifiers.new(title,'NODES')
        m.node_group=mod.node_group
        sel=getattr(m.properties.inputs,ids['selective'])
        sel.type='ATTRIBUTE';sel.attribute_name="Bend_A"
        for key,v in dict(saved,invert_selective=bool(part),angle=math.radians(55. if part else 90.)).items():
            if key!='selective':getattr(m.properties.inputs,ids[key]).value=v
        for p in m.node_group.interface.items_tree:
            if p.item_type=="PANEL":setattr(m.properties.panels,"open_"+str(p.identifier),False)
        m.show_expanded=True


add_selective_scene()
assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True,check_existing=False)

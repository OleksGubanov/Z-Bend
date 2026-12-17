"""Run in the accepted demo with Blender 5.3.0 to rebuild the 1.3 example.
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
assert obj.name=="Window | Z-Bend" and bpy.data.filepath.endswith("Z-Bend-Transition-Cuts.blend")
old=obj.modifiers[0]
saved={}
for key,identifier in json.loads(old.node_group["Z_Bend_public_socket_ids"]).items():
    if key not in z_bend.BY_KEY:continue
    value=getattr(old.properties.inputs,identifier).value
    saved[key]=tuple(value) if z_bend.BY_KEY[key].kind in ("PAIR","VECTOR") else value
obj.modifiers.remove(old)
bpy.data.orphans_purge(do_recursive=True)
mod,report=z_bend.generate(obj)
assert not report["errors"],report["errors"]
ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
# For this symmetric one-segment profile, the difference in section
# offsets across the transit is one unit of X per unit of depth.
slope=.97 * 3. / 3.2
saved.update(length_mode="Custom Length",custom_length=3.2,
    thickness_start_cuts=(1.235,1.486),thickness_end_cuts=(1.235,1.486),
    thickness_start_scale=97.,thickness_end_scale=97.,
    thickness_start_angles=(-math.atan(slope),0.),thickness_end_angles=(math.atan(slope),0.))
for key,v in saved.items():getattr(mod.properties.inputs,ids[key]).value=v
obj.update_tag()
dg=bpy.context.evaluated_depsgraph_get();dg.update()
out=obj.evaluated_get(dg).data
print("BUILD",len(out.vertices),len(out.polygons),[w.message for w in mod.node_warnings],flush=True)
for p in mod.node_group.interface.items_tree:
    if p.item_type=='PANEL':
        setattr(mod.properties.panels,"open_"+str(p.identifier),p.name=="Thickness Compensation")
print("PANEL",[(s.name,s.identifier) for s in mod.node_group.interface.items_tree if s.parent and s.parent.name=='Thickness Compensation'])
bpy.context.scene.name="Z-Bend 1.3 • Transit"
bpy.context.preferences.filepaths.save_version=0
note=bpy.data.texts.get("Z-Bend • Как пользоваться") or bpy.data.texts.new("Z-Bend • Как пользоваться")
note.use_fake_user=True
note.from_string("""Z-Bend 1.3  /  Transit Mapping
На раме уже установлен модификатор. Запускать Python не требуется.
Исходная длина 3 м, итоговая 3,2 м. Одна клетка на прямой раме равна 50 мм.

Thickness Compensation
Start и End Transit задают два расстояния от соответствующего торца.
X и Y можно менять местами вместе с их углами. Pivot отсчитывается
от ближайшего к торцу реза (0) к дальнему (1).
Scale меняет ширину участка исходного меша. 100% — исходная ширина.
Cut Angle поворачивает каждый рез вокруг прямой направляющей.
Границы Freeze, дуги и Bounds имеют приоритет и используют общий прямой рез.
В примере внутренние границы совпадают с дугой. Чтобы освободить их,
уменьшите Y, например до 1400 мм. Тогда на обе стороны реза влияет Pivot.

Чтобы сравнить варианты, установите оба Scale в 100% и оба Cut Angle в 0°.
Эти углы подобраны для профиля примера. В другом проекте начните с 0°.
Advanced → Preview → Sliced Mesh показывает исходные грани до изгиба.
После проверки переключите Preview обратно на Result.

Mapping → Custom Mesh Length меняет длину свободной части после нарезки.
Freeze сохраняет исходную длину. Единицы сцены — миллиметры.
Для переноса настроек в другую сцену добавьте Window | Z-Bend через
File → Append → Object и скопируйте модификатор на нужный объект.
При необходимости подгоните Bounds под свой меш.
""")
assert not list(mod.node_warnings)
assert len(out.vertices)>len(obj.data.vertices)
assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True,check_existing=False)

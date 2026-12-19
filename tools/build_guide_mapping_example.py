"""Run in Blender 5.3.x on the Local Transit 1.4 example. Pass -- path/to/new.blend."""
from pathlib import Path
from math import pi, sin
import sys, json
import bpy
from mathutils import Vector

assert bpy.app.version[:2]==(5,3)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import z_bend as z

dest=Path(sys.argv[sys.argv.index("--")+1]).resolve()
assert dest.suffix==".blend" and dest!=Path(bpy.data.filepath).resolve()
window=bpy.context.object
assert window.name=="Window | Z-Bend"
old=window.modifiers[0].node_group
ids=json.loads(old["Z_Bend_public_socket_ids"])
assert len(ids)==61
original=bpy.context.scene
def snapshot(m):
    settings={}
    socket_ids=json.loads(m.node_group["Z_Bend_public_socket_ids"])
    for key,identifier in socket_ids.items():
        if key=="custom_length":
            # This 1.4 sample used the original source interval during cutting.
            settings["cut_length"]=0.
            continue
        socket=getattr(m.properties.inputs,identifier)
        if key=="selective" and socket.type=="ATTRIBUTE":
            settings[key]=socket.attribute_name
        else:
            v=socket.value
            if key=="radius" and not isinstance(v,(float,int)):
                assert v[1] in (0.,v[0])
                v=v[0]
            settings[key]=tuple(v) if z.BY_KEY[key].kind in ("PAIR","ANGLES","VECTOR") else v
    return settings

saved=[(m,snapshot(m)) for obj in bpy.data.objects for m in obj.modifiers if m.type=="NODES" and m.node_group==old]
assert len(saved)==3
tmp,report=z.generate(window)
assert not report["errors"],report["errors"]
tree=tmp.node_group
window.modifiers.remove(tmp)
new_ids=json.loads(tree["Z_Bend_public_socket_ids"])
assert all(new_ids[k]==v for k,v in ids.items() if k!="custom_length")
assert len(new_ids)==61 and new_ids["cut_length"]=="Socket_75" and "custom_length" not in new_ids

def setup(mod,settings,panels=()):
    mod.node_group=tree
    for k,v in settings.items():
        entry=getattr(mod.properties.inputs,new_ids[k])
        if k=='selective' and isinstance(v,str):
            entry.type="ATTRIBUTE"
            entry.attribute_name=v
        else:entry.value=v
    for p in tree.interface.items_tree:
        if p.item_type=="PANEL":setattr(mod.properties.panels,"open_"+str(p.identifier),p.name in panels)
    mod.show_expanded=True

for mod,v in saved:
    setup(mod,v,("Thickness Compensation",) if mod.id_data==window else ())
    assert snapshot(mod)==v
window.modifiers[0].name="Z-Bend | Transit"
bpy.data.orphans_purge(do_recursive=True)

# The sample uses equal chords of a quarter circle. A frame centered in
# arc segments 3 and 7 spans four chords plus one protected width.
radius=4.2
step=2.*radius*sin(pi/36.)
length=4.*step+.58
half=(2.+9.*step)*.5
guide=dict(angle=pi/2,length=(radius+1.,0.),size_mode="Radius",radius=radius,setback=(radius,0.),
    segments=9,profile=.5,alignment="Bend Middle",origin_anchor="Middle",
    thickness_compensation=100.,thickness_start=100.,thickness_end=100.)
scene=bpy.data.scenes.new("Guide • Wall + Window")
scene.world=original.world
scene.unit_settings.system="METRIC"
scene.unit_settings.length_unit="MILLIMETERS"

def add(name,data,options,panels):
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    mod=obj.modifiers.new("Z-Bend | Guide Mapping","NODES")
    setup(mod,dict(guide,**options),panels)
    return obj

frame=add("Window | Segments 3 + 7",window.data,
    dict(bounds_mode="Custom",bounds_min=(-1.5,-.5,0.),bounds_max=(1.5,.5,3.),
         length_mode="Custom on Guide",freeze=(.58,.58),cut_length=length),
    ("Guide Shape","Mapping","Freeze"))
# Manifold wall with a through opening. All guide cuts are made by Z-Bend.
xs=(-half,-length/2.,length/2.,half)
zs=(-.48,-.01,3.01,3.49)
vertices=[];indices={};faces=[]
def point(i,j,k):
    key=(i,j,k)
    if key not in indices:
        indices[key]=len(vertices)
        vertices.append((xs[i],(-.115,.115)[j],zs[k]))
    return indices[key]
for i in range(3):
    for k in range(3):
        if i==k==1:continue
        a,b,c,d=[point(i+dx,0,k+dz) for dx,dz in ((0,0),(1,0),(1,1),(0,1))]
        e,f,g,h=[point(i+dx,1,k+dz) for dx,dz in ((0,0),(1,0),(1,1),(0,1))]
        faces.extend(((a,b,c,d),(h,g,f,e)))
        if i==0 or (i==2 and k==1):faces.append((a,d,h,e))
        if i==2 or (i==0 and k==1):faces.append((b,f,g,c))
        if k==0 or (k==2 and i==1):faces.append((a,e,f,b))
        if k==2 or (k==0 and i==1):faces.append((d,c,g,h))
data=bpy.data.meshes.new("Wall • Flat source")
data.from_pydata(vertices,[],faces)
data.update()
uv=data.uv_layers.new(name="UVMap")
for p in data.polygons:
    axis=max(range(3),key=lambda j:abs(p.normal[j]))
    for loop in p.loop_indices:
        uv.data[loop].uv=tuple(v for j,v in enumerate(vertices[data.loops[loop].vertex_index]) if j!=axis)
mat=bpy.data.materials.new("Wall • Limestone")
mat.diffuse_color=(.56,.63,.68,1.)
data.materials.append(mat)
wall=add("Wall | Fit Guide",data,dict(length_mode="Fit Guide"),("Mapping",))
wall.show_wire=True
scene.view_layers[0].objects.active=frame
frame.select_set(True,view_layer=scene.view_layers[0])
bpy.context.window.scene=scene
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
for obj in (wall,frame):
    evaluated=obj.evaluated_get(dg).data
    print(obj.name,len(evaluated.vertices),len(evaluated.polygons),[w.message for w in obj.modifiers[0].node_warnings],flush=True)
    assert len(evaluated.vertices)>len(obj.data.vertices) and not list(obj.modifiers[0].node_warnings)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        region=space.region_3d
        region.view_rotation=Vector((1.,-1.,.68)).to_track_quat('Z','Y')
        region.view_perspective="ORTHO"
        region.view_location=(-.38,.38,1.5)
        region.view_distance=8.2
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.overlay.show_floor=False
        space.overlay.show_axis_x=space.overlay.show_axis_y=False
    if area.type=="PROPERTIES":area.spaces.active.context="MODIFIER"

note=bpy.data.texts["Z-Bend • Как пользоваться"]
note.from_string(f"""Z-Bend  /  Guide Mapping  /  экспериментальная сборка для Blender 5.3.x
Все три сцены работают без Python.

Guide • Wall + Window
На стене включено отображение рёбер. Оба объекта используют одинаковые
Guide Shape и Origin Anchor. Рама занимает часть направляющей стены.
У окна и стены отдельные экземпляры модификатора. Меняя форму пути,
повторите настройку на обоих объектах. Значения автоматически не связаны.

На раме в Mapping выбран Custom on Guide. Cut Length = {length*1000:.3f} мм.
Начало координат рамы находится на середине дуги. Меняйте Placement Offset,
чтобы сдвигать окно вдоль стены, и Cut Length, чтобы менять ширину проёма
вдоль пути. Геометрия отверстия в стене в этом примере фиксированная.
В дуге 9 сегментов по {1000*step:.3f} мм. Защищённые края по 580 мм лежат
в сегментах 3 и 7 с запасом {(step-.58)*500:.3f} мм до каждого соседнего сгиба.
Номера считаются от 1, без прямых плеч. Расстановка здесь выполнена вручную.
Snap Freeze выключен. Он прижимает границу к точке, поэтому изменит этот запас.

Оба режима Custom используют одно поле Cut Length. Ноль означает исходную
длину. После нарезки дополнительного растяжения нет.
Advanced → Preview → Sliced Mesh показывает резы на прямом меше.
Верните Result перед применением или экспортом.

Guide Shape → Size Mode → Radius
Для стены и рамы задан радиус 4200 мм. При повороте 90° точки касания
отстоят от угла на 4200 мм, центр лежит на диагонали квадрата.
При Profile = 0.500 вершины изгиба лежат на окружности. Между вершинами
идут прямые рёбра. Другие значения Profile меняют форму дуги.
Если на коротком плече не хватает места, радиус ограничивается.
Setback и Straight Length по-прежнему задаются для двух плеч. Y = 0 повторяет X.

В сцене Z-Bend 1.4 • Local Transit сохранены настройки переходов.
У окна Cut Length = 0, нарезка по исходному размеру.
""")
bpy.context.preferences.filepaths.save_version=0
assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False)

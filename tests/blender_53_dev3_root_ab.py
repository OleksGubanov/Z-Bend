"""Direct dev.3 comparison for the ROOT extraction checkpoint (Blender 5.3.0)."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys, json, math, importlib.util, time, contextlib
import bpy

BASE=Path(sys.argv[-3]); CANDIDATE=Path(sys.argv[-2]); OUT=Path(sys.argv[-1])
assert bpy.app.version==(5,3,0) and bpy.app.build_hash.decode()=='02f0899d78e3'
assert sha256(BASE.read_bytes()).hexdigest()=='2748833e2340922272e61dde265fec1603b1b48003affadaab61ba4c5798b4dd'
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
old=load('baseline_zb',BASE);new=load('candidate_zb',CANDIDATE)
bpy.ops.wm.read_factory_settings(use_empty=True)

def fmt(v):
    if isinstance(v,(float,int,bool)):return round(v,7) if isinstance(v,float) else v
    return tuple(fmt(x) for x in v)
def val(x):
    for k in ('value','vector','color'):
        if hasattr(x,k):return fmt(getattr(x,k))
    return None

def signature(m):
    attrs={}
    for a in m.attributes:
        if a.name.startswith('QA '):attrs.setdefault(a.domain,[]).append((a.name,a))
    for group in attrs.values():group.sort(key=lambda v:v[0])
    def user(domain,k):return tuple((n,val(a.data[k])) for n,a in attrs.get(domain,[]))
    ps=[(fmt(v.co),user('POINT',v.index)) for v in m.vertices]
    faces=[];edges=[]
    for p in m.polygons:
        loops=tuple((ps[m.loops[k].vertex_index],tuple((u.name,fmt(u.data[k].uv)) for u in m.uv_layers),fmt(m.corner_normals[k].vector),user('CORNER',k)) for k in p.loop_indices)
        faces.append((min(loops[i:]+loops[:i] for i in range(len(loops))),m.materials[p.material_index].name if m.materials and m.materials[p.material_index] else '',p.use_smooth,user('FACE',p.index)))
    for e in m.edges:edges.append((tuple(sorted(ps[j] for j in e.vertices)),e.use_edge_sharp,e.use_seam,user('EDGE',e.index)))
    return dict(points=Counter(ps),edges=Counter(edges),faces=Counter(faces),attrs=sorted((a.name,a.domain,a.data_type) for a in m.attributes if a.name.startswith('QA ')),uvs=[a.name for a in m.uv_layers],custom_normals=m.has_custom_normals)

materials=[bpy.data.materials.new('QA material '+str(i)) for i in range(2)]
def fixture(name,kind):
    v=[];f=[];e=[]
    def box(x0,x1,y0,y1,z0,z1):
        k=len(v);v.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        f.extend(tuple(k+i for i in face) for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    if kind=='panel':
        v=[(-1.5,0,0),(1.5,0,0),(1.5,0,1),(-1.5,0,1),(100,2,0),(101,2,0),(101,2,1),(100,2,1),(102,2,0),(103,2,0),(104,2,1)];f=[(0,1,2,3),(4,5,6,7)];e=[(8,9)]
    elif kind=='frame':
        for x0,x1,y0,y1,z0,z1 in [(-1.5,1.5,-.1,.1,0,.15),(-1.5,1.5,-.1,.1,.9,1.05),(-1.5,-1.35,-.1,.1,.2,.85),(1.35,1.5,-.1,.1,.2,.85)]:box(x0,x1,y0,y1,z0,z1)
    else:box(-1.5,1.5,-.25,.25,0,1)
    m=bpy.data.meshes.new(name);m.from_pydata(v,e,f);m.update()
    flag=m.attributes.new('Bend_1','BOOLEAN','FACE');flag.data.foreach_set('value',[j==0 if kind=='panel' else j%2==0 for j in range(len(f))])
    for domain in ('POINT','EDGE','FACE','CORNER'):
        a=m.attributes.new('QA '+domain,'FLOAT',domain);a.data.foreach_set('value',[float(k%13)/16 for k in range(len(a.data))])
    for name in ('UV A','UV B'):
        u=m.uv_layers.new(name=name)
        for l in m.loops:u.data[l.index].uv=(l.index/32,l.vertex_index/64)
    for mat in materials:m.materials.append(mat)
    for p in m.polygons:p.material_index=p.index%2;p.use_smooth=p.index%2==1
    for edge in m.edges:edge.use_edge_sharp=edge.index%2==0;edge.use_seam=edge.index%3==0
    m.update();return m
models={k:fixture(k,k) for k in ('panel','box','frame')}
# Realize final preview instances for comparison without modifying Z-Bend's tree.
real=bpy.data.node_groups.new('QA realize preview','GeometryNodeTree');real.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');real.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');ri=real.nodes.new('NodeGroupInput');ro=real.nodes.new('NodeGroupOutput');rr=real.nodes.new('GeometryNodeRealizeInstances');real.links.new(ri.outputs['Geometry'],rr.inputs['Geometry']);real.links.new(rr.outputs['Geometry'],ro.inputs['Geometry'])

def structure(tree):
    def depth(t):return 1+max((depth(n.node_tree) for n in t.nodes if n.bl_idname=='GeometryNodeGroup' and n.node_tree),default=0)
    groups={}
    def scan(t):
        if t.as_pointer() in groups:return
        groups[t.as_pointer()]=t
        for n in t.nodes:
            if n.bl_idname=='GeometryNodeGroup' and n.node_tree:scan(n.node_tree)
    scan(tree)
    return dict(root_nodes=len(tree.nodes),root_links=len(tree.links),trees=len(groups),max_tree_levels=depth(tree),nodes=sum(len(t.nodes) for t in groups.values()),links=sum(len(t.links) for t in groups.values()))
objects=[];meta=[]
for module in (old,new):
    ob=bpy.data.objects.new(module.VERSION,models['box'].copy());bpy.context.scene.collection.objects.link(ob)
    mod,report=module.generate(ob);assert not report['errors'],report['errors']
    ids=json.loads(mod.node_group['Z_Bend_public_socket_ids']);assert len(ids)==51
    post=ob.modifiers.new('QA realize preview','NODES');post.node_group=real
    objects.append((ob,mod,ids,module));meta.append(structure(mod.node_group))
assert objects[0][2]==objects[1][2], 'public IDs changed'
assert old.PARAMS==new.PARAMS or [(p.key,p.default,p.kind) for p in old.PARAMS]==[(p.key,p.default,p.kind) for p in new.PARAMS]
rows=[]
report=dict(version=list(bpy.app.version),build=bpy.app.build_hash.decode(),baseline_sha256=sha256(BASE.read_bytes()).hexdigest(),candidate_sha256=sha256(CANDIDATE.read_bytes()).hexdigest(),structures=meta,public_socket_ids=objects[0][2],cases=rows)

def record(label,model,mask='all',**settings):
    sigs=[];warn=[];counts=[];times=[]
    for ob,mod,ids,module in objects:
        # Separate mesh copies, no shared input data-block/cache across roots.
        if ob.data.name != model+' '+module.VERSION:
            prior=ob.data;ob.data=models[model].copy();ob.data.name=model+' '+module.VERSION
            if prior.users==0:bpy.data.meshes.remove(prior)
        for p in module.PARAMS:
            prop=getattr(mod.properties.inputs,ids[p.key]);
            if p.key=='selective':prop.type='VALUE'
            prop.value=settings.get(p.key,p.default)
        prop=getattr(mod.properties.inputs,ids['selective'])
        if mask=='mixed':prop.type='ATTRIBUTE';prop.attribute_name='Bend_1'
        elif mask=='none':prop.value=False
        ob.update_tag();ts=time.perf_counter();dg=bpy.context.evaluated_depsgraph_get();dg.update();m=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);times.append(round((time.perf_counter()-ts)*1000,2))
        sigs.append(signature(m));warn.append([w.message for w in mod.node_warnings]);counts.append([len(m.vertices),len(m.edges),len(m.polygons)]);bpy.data.meshes.remove(m)
    diff=[k for k in sigs[0] if sigs[0][k]!=sigs[1][k]]
    row=dict(case=label,model=model,mask=mask,settings=settings,status='PASS' if not diff and Counter(warn[0])==Counter(warn[1]) else 'FAIL',different=diff,counts=counts,warnings=warn,warning_order_equal=warn[0]==warn[1],elapsed_ms=times)
    rows.append(row);OUT.write_text(json.dumps(report,indent=2)+'\n');print('AB',label,row['status'],counts,diff,warn if row['status']=='FAIL' else '',flush=True)
    if row['status']=='FAIL':raise RuntimeError(row)

for mode in ('Result','Bent Guide','Flat Guide','Prepared Mesh','Sliced Mesh','Slicing Cutters'):
    for mask in ('mixed','none','all'):
        for only in (False,True):record(f'preview/{mode}/{mask}/{only}','panel',mask,preview=mode,only_selective=only,origin_anchor='Corner',anchor_offset=(.125,.25,.375))
for bounds in ('Auto','Custom'):
    for mask in ('mixed','none'):
        for mode in ('Result','Bent Guide','Sliced Mesh'):
            record(f'bounds/{bounds}/{mask}/{mode}','panel',mask,show_bounds=True,bounds_mode=bounds,preview=mode,mirror_y=True,only_selective=True)
for model in ('box','frame'):
    for axis in ('X','Y','Z'):
        for method in ('Beauty','Symmetric','Symmetric Alternate'):
            record(f'{model}/{axis}/{method}',model,axis=axis,triangulate=True,tri_method=method)
    for angle in (-90,0,45,120,180):
        record(f'{model}/angle/{angle}',model,angle=math.radians(angle),segments=6,invert=True)
    for placement in ('Planar','Follow Profile'):
        for cleanup in (False,True):record(f'{model}/{placement}/{cleanup}',model,support_start=True,support_end=True,support_placement=placement,cleanup_cuts=cleanup)
    for mode in ('Result','Bent Guide','Flat Guide','Sliced Mesh','Slicing Cutters'):
        for zones in ((.2,.3),(.8,.6)):
            record(f'{model}/thickness/{mode}/{zones}',model,preview=mode,thickness_start=25.,thickness_end=70.,thickness_zones=zones,thickness_transition=(.2,.25),thickness_snap=True)
    for opts in [dict(manual=True,width=30.,bias=.2),dict(length_mode='Custom Length',custom_length=2.7,freeze=(.2,.3),snap_freeze=True),dict(margins=(.3,.5),snap_margins=True),dict(curve_depth=.1,profile=.7,mirror_x=True),dict(bounds_mode='Custom',bounds_min=(-1.2,-.2,0.),bounds_max=(1.2,.2,1.))]:
        record(f'{model}/option/{len(rows)}',model,**opts)
# Return-to-settings after mode, angle, and bounds changes.
record('return/default','box')
print('AB_COMPLETE',len(rows),meta,flush=True)

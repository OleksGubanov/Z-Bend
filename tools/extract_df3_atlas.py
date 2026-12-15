"""Read-only native Z-Bend graph inventory. Run with Blender 5.3.0.
blender --background --factory-startup --disable-autoexec --threads 2 --python-exit-code 17 --python extract_atlas.py -- SOURCE.py OUTPUT.json
No product code changes. Source line trace is diagnostic, not runtime GN data.
"""
import sys, json, hashlib, importlib.util, collections
from pathlib import Path
import bpy

src, out = map(Path, sys.argv[-2:])
src = src.resolve()
assert tuple(bpy.app.version) == (5,3,0) and bpy.app.build_hash.decode() == '02f0899d78e3'
spec = importlib.util.spec_from_file_location('zb_atlas_source', src)
z = importlib.util.module_from_spec(spec); sys.modules[spec.name] = z; spec.loader.exec_module(z)
trace_nodes = {}; trace_trees = {}; builders = {}; trace_links = {}

def trace():
    f = sys._getframe(1); result = []
    while f:
        if f.f_code.co_filename == str(src):
            result.append([f.f_code.co_name, f.f_lineno])
        f = f.f_back
    return result

def simple(v):
    if isinstance(v,(str,int,float,bool)) or v is None:return v
    try:return [simple(x) for x in v]
    except (TypeError,ValueError):return str(v)

def props(o, names):
    d={}
    for name in names:
        try:d[name]=simple(getattr(o,name))
        except (AttributeError,TypeError,ValueError):pass
    return d

def original(fn):return getattr(z.Graph, fn)
init,node,put,interface = map(original, ('__init__','node','put','interface'))
def traced_init(self,*a,**k):
    init(self,*a,**k); ptr=self.tree.as_pointer(); trace_trees[ptr]=trace(); builders[ptr]=self

def traced_node(self,*a,**k):
    n=node(self,*a,**k); trace_nodes[n.as_pointer()]={'key':a[0] if a else k.get('key'),'trace':trace(),'properties':simple(k)};return n

def traced_put(self,target,value):
    put(self,target,value)
    if isinstance(value,bpy.types.NodeSocket):
        key=(self.tree.as_pointer(),value.node.name,value.identifier,target.node.name,target.identifier)
        trace_links.setdefault(key,[]).append(trace())

z.Graph.__init__=traced_init;z.Graph.node=traced_node;z.Graph.put=traced_put
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bpy.data.meshes.new('Atlas source');m.from_pydata([(-1.5,0,0),(1.5,0,0),(1.5,0,1),(-1.5,0,1)],[],[(0,1,2,3)]);m.update()
o=bpy.data.objects.new('Atlas source',m);bpy.context.scene.collection.objects.link(o)
mod, report=z.generate(o);assert not report['errors'],report['errors']
root=mod.node_group
seen={}; calls=[]; depths=collections.defaultdict(set)
def walk(t,depth,path):
    stage=t['Z_Bend_stage'];assert stage not in path, (stage,path)
    depths[stage].add(depth)
    if stage in seen:assert seen[stage].as_pointer()==t.as_pointer()
    else:seen[stage]=t
    for n in t.nodes:
        if n.bl_idname=='GeometryNodeGroup' and n.node_tree:
            walk(n.node_tree,depth+1,path+[stage])
walk(root,1,[])

def socket(s):
    r=props(s,('name','identifier','bl_idname','type','enabled','hide','hide_value','is_multi_input','is_linked','default_value','display_shape'))
    return r

def record(t):
    stage=t['Z_Bend_stage'];ptr=t.as_pointer();g=builders[ptr]
    nd=[];ln=[]
    for n in t.nodes:
        rec={'id':n.name,'type':n.bl_idname,'label':n.label,'parent':n.parent.name if n.parent else None,
             'source':trace_nodes.get(n.as_pointer()),'properties':props(n,('operation','data_type','domain','input_type','mode','component','attribute_name','mapping','clamp','use_clamp','warning_type','transform_space','delete_geometry_mode','ngon_method','quad_method','axis','dimensions','hide')),
             'inputs':[socket(s) for s in n.inputs], 'outputs':[socket(s) for s in n.outputs]}
        if n.bl_idname=='GeometryNodeGroup' and n.node_tree:rec['child']=n.node_tree['Z_Bend_stage']
        if hasattr(n,'paired_output') and n.paired_output:rec['paired_output']=n.paired_output.name
        if hasattr(n,'repeat_items'):rec['repeat_items']=[props(x,('name','socket_type','identifier')) for x in n.repeat_items]
        for key in ('bundle_items','enum_items','index_switch_items','capture_items'):
            if hasattr(n,key):rec[key]=[props(x,('name','socket_type','identifier','data_type')) for x in getattr(n,key)]
        nd.append(rec)
    for l in t.links:
        a,b=l.from_node.name,l.to_node.name; sa,sb=l.from_socket.identifier,l.to_socket.identifier
        key=(ptr,a,sa,b,sb)
        ln.append({'from':[a,sa],'to':[b,sb],'valid':l.is_valid,'multi_input_sort_id':l.multi_input_sort_id,'source':trace_links.get(key,[])})
    inter=[]; ids={s.identifier:k for k,s in g.io.items()}
    for x in t.interface.items_tree:
        rec=props(x,('name','item_type','identifier','in_out','socket_type','description','default_value','min_value','max_value','subtype','dimensions','force_non_field','default_closed','position'))
        if x.item_type=='SOCKET':rec['key']=ids.get(x.identifier);rec['kind']=g.io_kind.get(rec['key'])
        rec['parent']=x.parent.name if x.parent else None;inter.append(rec)
    return {'stage':stage,'tree_name':t.name,'levels':sorted(depths[stage]),'builder_trace':trace_trees[ptr],'interface':inter,'nodes':nd,'links':ln}
records=[record(t) for t in seen.values()]
summary={'trees':len(records),'nodes':sum(len(t['nodes']) for t in records),'links':sum(len(t['links']) for t in records),'calls':sum(sum('child' in n for n in t['nodes']) for t in records),'frames':sum(sum(n['type']=='NodeFrame' for n in t['nodes']) for t in records),'max_tree_levels':max(max(t['levels']) for t in records),'root_nodes':len(records[0]['nodes']),'root_links':len(records[0]['links']),'node_source_missing':sum(sum(n['source'] is None and n['type']!='NodeFrame' for n in t['nodes']) for t in records),'links_without_put_trace':sum(sum(not l['source'] for l in t['links']) for t in records)}
result={'schema':1,'source_path':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(src.stat().st_size).encode()+b'\0'+src.read_bytes()).hexdigest(),'blender':list(bpy.app.version),'build':bpy.app.build_hash.decode(),'summary':summary,'public_socket_ids':json.loads(root['Z_Bend_public_socket_ids']),'trees':records}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
print('ATLAS_SUMMARY',json.dumps(summary),flush=True)
for t in records:
    b=next((f for f,l in t['builder_trace'] if f.startswith('build_') or f=='generate'),'?')
    at=next((l for f,l in t['builder_trace'] if f==b),0)
    children=[n['child'] for n in t['nodes'] if 'child' in n]
    print('ATLAS_GROUP',json.dumps([t['stage'],b,at,t['levels'],len(t['nodes']),len(t['links']),children],ensure_ascii=False,separators=(',',':')),flush=True)

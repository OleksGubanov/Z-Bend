import json,collections,hashlib,sys
from pathlib import Path
src,out=map(Path,sys.argv[-2:]);data=json.loads(src.read_text())
allowed={'ShaderNodeMath','FunctionNodeCompare','FunctionNodeBooleanMath','ShaderNodeVectorMath','FunctionNodeIntegerMath','ShaderNodeSeparateXYZ','ShaderNodeCombineXYZ','GeometryNodeSwitch'}
patterns=collections.defaultdict(dict)
for ti,t in enumerate(data['trees']):
    nodes={n['id']:n for n in t['nodes']};incoming={};outgoing=collections.defaultdict(list)
    for l in t['links']:
        incoming[tuple(l['to'])]=tuple(l['from']);outgoing[tuple(l['from'])].append(tuple(l['to']))
    def pure(n):return n['type'] in allowed and not (n['type']=='GeometryNodeSwitch' and n['properties'].get('input_type') in {'GEOMETRY','BUNDLE','OBJECT','MATERIAL','COLLECTION','IMAGE','STRING','CLOSURE','MENU'})
    def sig(endpoint, depth, internal, boundary):
        name,ident=endpoint;n=nodes[name]
        if depth<=0 or not pure(n):
            s=next(s for s in n['outputs'] if s['identifier']==ident)
            key=endpoint
            return ('IN',boundary.setdefault(key,len(boundary)),s['bl_idname'])
        internal.add(name);p=n['properties'];a=[]
        for s in n['inputs']:
            if not s['enabled'] or s['hide'] or s['bl_idname']=='NodeSocketVirtual':continue
            key=(name,s['identifier'])
            if key in incoming:a.append((s['identifier'],sig(incoming[key],depth-1,internal,boundary)))
            else:a.append((s['identifier'],('CONST',s['bl_idname'],json.dumps(s.get('default_value'),sort_keys=True))))
        return (n['type'],p.get('operation'),p.get('data_type'),p.get('input_type'),ident,tuple(a))
    for endpoint,consumers in outgoing.items():
        if not pure(nodes[endpoint[0]]):continue
        for d in (2,3,4):
            inner=set();boundary={};key=sig(endpoint,d,inner,boundary)
            if not 3<=len(inner)<=6:continue
            if any(target[0] not in inner for nodeid in inner if nodeid!=endpoint[0] for s in nodes[nodeid]['outputs'] for target in outgoing.get((nodeid,s['identifier']),[])):continue
            # An extracted group has a single output. Exclude any external use of other root outputs.
            if any(target[0] not in inner for s in nodes[endpoint[0]]['outputs'] if s['identifier']!=endpoint[1] for target in outgoing.get((endpoint[0],s['identifier']),[])):continue
            key=json.dumps(key,ensure_ascii=False,separators=(',',':'))
            loc=(ti,endpoint[0],endpoint[1]);patterns[key][loc]={'tree':ti,'root':list(endpoint),'nodes':sorted(inner),'boundary_count':len(boundary),'trace':nodes[endpoint[0]]['source']['trace']}
res=[]
for key,items in patterns.items():
    chosen=[];used=collections.defaultdict(set)
    for x in sorted(items.values(),key=lambda x:(x['tree'],x['root'])):
        if set(x['nodes'])&used[x['tree']]:continue
        used[x['tree']].update(x['nodes']);chosen.append(x)
    if len(chosen)<6:continue
    nodes=len(chosen[0]['nodes']);res.append({'id':hashlib.sha256(key.encode()).hexdigest()[:12],'nodes':nodes,'instances':len(chosen),'candidate_saving_before_io_overhead':(len(chosen)-1)*(nodes-1),'signature':json.loads(key),'sites':chosen})
res.sort(key=lambda x:(-x['candidate_saving_before_io_overhead'],x['id']));out.write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print('patterns',len(res));
for x in res[:20]:
    print(x['id'],x['nodes'],x['instances'],x['candidate_saving_before_io_overhead'],x['sites'][0]['tree'],x['sites'][0]['root'],str(x['signature'])[:420])

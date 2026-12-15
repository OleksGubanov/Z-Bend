"""Z-Bend DF3 / BLOCKOUT-01 -- diagnostic, NOT the bending modifier.
A. Preparation: budget, typed interfaces, native Bundle schemas, Graph helpers.
B. Visual toolkit: port metrics, placement, ordered zones, sparse routing,
   materialization, logical validation and cooperative progress.
C. Bottom-up fixtures: leaf Tools -> Functions -> Components -> ROOT.
D. One-shot build and native before/after test; GUI timer / synchronous CLI.
Rules: docs/ZBEND_RULES.md (ZBR-01..12,14). No external dependencies.
Run in Blender 5.3 Text Editor (Run Script); creates a separate test object.
Background: blender -b --factory-startup --python DF3_Blockout.py -- --save OUT.blend --report OUT.json
"""
import bpy
import sys
import time
import json
import heapq
import traceback
from collections import defaultdict, Counter
from statistics import median
from pathlib import Path
from dataclasses import dataclass

# A. PREPARATION ------------------------------------------------------------
PITCH = 22
WIDTH = 8  # grid cells; 176 editor units
PREFIX = '.Z-Bend | '
TAG = 'ZB_DF3_Blockout'
SESSION = '_ZB_DF3_BLOCKOUT_SESSION'
COLORS = {'C': (.22,.43,.32), 'F': (.25,.38,.52), 'T': (.34,.37,.41)}

@dataclass(frozen=True)
class LayoutBudget:
    order_sweeps: int = 12
    local_refine: int = 8
    route_refine: int = 8
    repack: int = 6
    compact: int = 4
    gui_corrections: int = 3
    stall: int = 3
    max_cycles: int = 24
    slice_seconds: float = .075
    timer_seconds: float = .03

BUDGET = LayoutBudget()
TYPES = {'FLOAT':'NodeSocketFloat', 'INT':'NodeSocketInt', 'BOOLEAN':'NodeSocketBool',
         'GEOMETRY':'NodeSocketGeometry', 'VECTOR':'NodeSocketVector', 'BUNDLE':'NodeSocketBundle'}
# Stable ordered schema, distinct from Blender RNA socket identifiers.
STREAM = (('Mesh','GEOMETRY'),('A','FLOAT'),('B','FLOAT'),('C','FLOAT'),('D','FLOAT'),('Valid','BOOLEAN'))
SCHEMAS = {'Demo.Stream': STREAM}

def visible(s):
    return s.enabled and not s.hide and not s.is_unavailable and s.bl_idname != 'NodeSocketVirtual'

def sock(seq, name):
    return next(s for s in seq if s.name == name and s.enabled and not s.is_unavailable)

def ep(s):
    return (s.node.name, s.identifier)

def axis(a,b):
    return 0 if a[1] == b[1] else 1

def step(a,b):
    return ((b[0]>a[0])-(b[0]<a[0]), (b[1]>a[1])-(b[1]<a[1]))

def cells(a,b):
    assert a[0]==b[0] or a[1]==b[1], (a,b)
    d=step(a,b); p=a; result=[p]
    while p!=b:
        p=(p[0]+d[0],p[1]+d[1]);result.append(p)
    return result

def poly(*points):
    result=[points[0]]
    for a,b in zip(points,points[1:]):result.extend(cells(a,b)[1:])
    return result

def edge(a,b):return tuple(sorted((a,b)))

def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])

class Graph:
    def __init__(self, session, role, name, inputs, outputs, primitive=None):
        self.session=session; self.role=role; self.name=name; self.primitive=primitive
        self.tree=bpy.data.node_groups.new('Z-Bend | DF3 Blockout' if role=='ROOT' else PREFIX+role+' | '+name,'GeometryNodeTree')
        self.tree[TAG]=True;self.tree['ZB_Role']=role;self.tree['ZB_SemanticID']=role+'.'+name
        self.tree.is_modifier=role=='ROOT';self.tree.is_tool=False;self.tree.use_fake_user=False
        self.tree.description='DF3 diagnostic layout fixture; not the Z-Bend geometry algorithm.'
        self.ports={};self.n={};self.fixed={};self.frame_members=[];self.metric={}
        session.graphs.append(self)
        for direction, specs in [('OUTPUT',outputs),('INPUT',inputs)]:
            for name,kind,*default in specs:
                p=self.tree.interface.new_socket(name=name,in_out=direction,socket_type=TYPES[kind]);self.ports[direction,name]=p.identifier
                if default:p.default_value=default[0]
                if direction=='INPUT' and kind not in ('GEOMETRY','BUNDLE'):p.force_non_field=True
        self.i=self.node('Input','NodeGroupInput');self.o=self.node('Output','NodeGroupOutput')
    def node(self,name,typ,xy=None,**props):
        assert name not in self.n,name
        n=self.tree.nodes.new(typ);n.name=name;n.label=name;n.width=PITCH*WIDTH;n.select=False
        for k,v in props.items():setattr(n,k,v)
        self.n[name]=n
        if xy is not None:self.fixed[name]=xy
        return n
    def inp(self,name):return self.i.outputs[self.ports['INPUT',name]]
    def out(self,name):return self.o.inputs[self.ports['OUTPUT',name]]
    def put(self,dst,src):
        if isinstance(src,bpy.types.NodeSocket):return self.tree.links.new(src,dst)
        dst.default_value=src
    def call(self,name,child,xy=None,**args):
        n=self.node(name,'GeometryNodeGroup',xy,node_tree=child.tree);n.use_custom_color=True;n.color=COLORS[child.role]
        for k,v in args.items():self.put(sock(n.inputs,k),v)
        return n
    def math(self,name,op,a,b,xy=None):
        n=self.node(name,'ShaderNodeMath',xy,operation=op);self.put(n.inputs[0],a);self.put(n.inputs[1],b);return n.outputs[0]
    def pack(self,name,schema,values):
        n=self.node(name,'NodeCombineBundle')
        for k,t in SCHEMAS[schema]:n.bundle_items.new(t,k);self.put(sock(n.inputs,k),values[k])
        n['ZB_Schema']=schema;return sock(n.outputs,'Bundle')
    def unpack(self,name,schema,value,keys=None):
        n=self.node(name,'NodeSeparateBundle');n['ZB_Schema']=schema
        for k,t in SCHEMAS[schema]:n.bundle_items.new(t,k)
        self.put(sock(n.inputs,'Bundle'),value)
        if keys:
            for k,_ in SCHEMAS[schema]:
                if k not in keys:sock(n.outputs,k).hide=True
        return {k:sock(n.outputs,k) for k,_ in SCHEMAS[schema] if not keys or k in keys}
    def reorder(self,direction,names):
        # Stable RNA identifiers: move the existing sockets, do not recreate.
        before=dict(self.ports); links=logical(self.tree)
        items={item.identifier:item for item in self.tree.interface.items_tree if item.item_type=='SOCKET'}
        order=[item for item in self.tree.interface.items_tree if item.item_type=='SOCKET' and item.in_out==direction]
        base=min(item.position for item in order)
        for j,name in enumerate(names):self.tree.interface.move(items[self.ports[direction,name]],base+j)
        assert before==self.ports and all(any(item.identifier==v for item in self.tree.interface.items_tree) for v in before.values())
        assert logical(self.tree)==links
        assert [item.name for item in self.tree.interface.items_tree if item.item_type=='SOCKET' and item.in_out==direction]==list(names)
        self.tree['ZB_Reorder_IDs_preserved']=True
    def close(self):
        for n in self.n.values():
            for s in list(n.inputs)+list(n.outputs):
                if s.bl_idname=='NodeSocketVirtual':s.hide=True
                # Hide only unused Group Input outputs, never a required consumer.
                if n.bl_idname=='NodeGroupInput' and not s.is_linked:s.hide=True
        return self

# B. VISUAL TOOLKIT ----------------------------------------------------------
# This first profile is an estimate calibrated on a native node editor.
# The small socket adapters are NOT certified against exact drawn socket centers.
def metrics(n):
    outs=[s for s in n.outputs if visible(s)];ins=[s for s in n.inputs if visible(s)]
    # y=0 denotes first socket row; top is 34 editor units above it.
    typ=n.bl_idname
    first={'GeometryNodeGroup':len(outs)+1,'ShaderNodeMath':3,
           'ShaderNodeCombineXYZ':2,'GeometryNodeSetPosition':len(outs)+1,
           'GeometryNodeRepeatInput':len(outs)+1,'GeometryNodeRepeatOutput':len(outs)+1,
           'NodeCombineBundle':len(outs)+1,'NodeSeparateBundle':len(outs)+1,
           'GeometryNodeJoinGeometry':len(outs)+1}.get(typ,len(outs)+1 if outs else 0)
    rows={s.identifier:i for i,s in enumerate(outs)}
    inrows={s.identifier:first+i for i,s in enumerate(ins)}
    # Extra margin for widgets (especially unlinked vector values and multi-inputs).
    extra=sum(2 for s in ins if not s.is_linked and s.type=='VECTOR')
    bottom=max([0,*rows.values(),*inrows.values()])+2+extra
    if typ=='GeometryNodeTransform':bottom=max(bottom,15)
    if typ=='GeometryNodeSetPosition':bottom=max(bottom,7)
    return rows,inrows,bottom

def ordered_lanes(pairs,direction):
    # Closed intervals + order constraints, not simply peak occupancy.
    pairs=sorted(pairs,key=lambda z:z[1][1],reverse=direction=='down');used=[];result=[]
    for net,a,b in pairs:
        lo,hi=sorted((a[1],b[1]));lane=a[0]+1
        for other_l,other_h,other_x in used:
            if max(lo,other_l)<=min(hi,other_h):lane=max(lane,other_x+1)
        if lane>=b[0]:raise ValueError('ordered turn channel too narrow')
        used.append((lo,hi,lane));result.append((net,a,b,lane))
    return result

def primitive_unit_checks():
    def sample(intervals):
        return len({v[3] for v in ordered_lanes([(str(i),(0,a),(10,b)) for i,(a,b) in enumerate(intervals)],'down')})
    assert sample([(0,6),(2,8),(4,12),(10,14)])==4
    assert sample([(0,6),(2,8),(4,12),(13,14)])==3
    assert poly((0,0),(3,0),(3,5))==[(0,0),(1,0),(2,0),(3,0),(3,1),(3,2),(3,3),(3,4),(3,5)]
    return {'ordered_peak3_precedence4':True,'disjoint_lane_reuse3':True,'elbow_orthogonal':True}

class Plan:
    def __init__(self,g,positions,links):
        self.g=g;self.pos=positions;self.links=links;self.block=set();self.protected={};self.used={};self.inc=defaultdict(lambda:defaultdict(set));self.paths={};self.term={};self.targets=defaultdict(list);self.boxes=[]
        for name,n in g.n.items():
            x,y=positions[name];outs,ins,bottom=g.metric[name];self.boxes.append((x,y-2,x+WIDTH,y+bottom))
            for xx in range(x-1,x+WIDTH+2):
                for yy in range(y-3,y+bottom+2):self.block.add((xx,yy))
        for k,l in enumerate(links):
            a,b=l.from_socket,l.to_socket; net=ep(a);x,y=positions[a.node.name];oy=g.metric[a.node.name][0][a.identifier]
            s=(x+WIDTH+2,y+oy);sp=(x+WIDTH,y+oy)
            tx,ty=positions[b.node.name];iy=g.metric[b.node.name][1][b.identifier]
            # Multiple links to a multi-input occupy separate approach lanes.
            # Final fan-in socket adapter must be reviewed in native GUI.
            earlier=sum(1 for old in links[:k] if ep(old.to_socket)==ep(b))
            t=(tx-2,ty+iy+earlier);tp=(tx,ty+iy+earlier)
            self.term[net]=(s,sp,a)
            self.targets[net].append((k,t,tp,b))
            for q in cells(sp,s)+cells(t,tp):
                if q in self.protected and self.protected[q]!=net:raise ValueError('port adapter overlap')
                self.protected[q]=net
        xs=[p[0] for p in positions.values()];ys=[p[1] for p in positions.values()]
        self.bounds=(min(xs)-8,min(ys)-10,max(xs)+WIDTH+8,max(y+g.metric[k][2] for k,(x,y) in positions.items())+10)
    def foreign(self,p,net):return {k:v for k,v in self.inc[p].items() if k!=net} if p in self.inc else {}
    def can(self,p,q,net,previous,target):
        d=step(p,q);ax=axis(p,q);e=edge(p,q)
        if e in self.used:return False
        if q in self.block and q!=target:return False
        if q in self.protected and q!=target:return False
        f=self.foreign(p,net)
        if f and (previous!=d or len(f)!=1):return False
        f=self.foreign(q,net)
        if f:
            if q==target or len(f)!=1:return False
            dirs=next(iter(f.values()))
            if len(dirs)!=2 or any((v[1]==0)==(ax==0) for v in dirs):return False
            if tuple(-v for v in next(iter(dirs))) not in dirs:return False
        if net in self.inc.get(q,{}) and q!=target:return False
        return True
    def commit(self,net,path):
        assert len(path)>0
        for p,q in zip(path,path[1:]):
            e=edge(p,q);d=step(p,q)
            if e in self.used:raise ValueError('duplicate physical segment')
            self.used[e]=net;self.inc[p][net].add(d);self.inc[q][net].add((-d[0],-d[1]))
        self.paths.setdefault(net,[]).append(path)
    def search(self,net,start,target):
        # Multi-source A*: all legal points of existing same-source trunk are taps.
        seeds={start}
        for path in self.paths.get(net,[]):seeds.update(path)
        seeds={p for p in seeds if not self.foreign(p,net) and (p==start or p not in self.protected)}
        xmin,ymin,xmax,ymax=self.bounds;queue=[];cost={};prev={};counter=0
        for p in sorted(seeds):
            state=(p,None);cost[state]=0;heapq.heappush(queue,(dist(p,target),0,counter,state));counter+=1
        visits=0;checkpoint=time.perf_counter()
        while queue:
            _,v,_,state=heapq.heappop(queue)
            if v!=cost.get(state):continue
            p,d0=state;visits+=1
            if visits>80000:break
            if visits%128==0 and time.perf_counter()-checkpoint>.025:
                yield 'Search '+self.g.name+' / '+net[0];checkpoint=time.perf_counter()
            if p==target:
                ans=[p]
                while state in prev:state=prev[state];ans.append(state[0])
                return ans[::-1]
            for d in ((1,0),(0,1),(0,-1),(-1,0)):
                q=(p[0]+d[0],p[1]+d[1])
                if not(xmin<=q[0]<=xmax and ymin<=q[1]<=ymax):continue
                if q in seeds or not self.can(p,q,net,d0,target):continue
                nv=v+1+(4 if d0 is not None and d0!=d else 0)+(8 if d[0]<0 else 0)+(60 if self.foreign(q,net) else 0)
                ns=(q,d)
                if nv<cost.get(ns,10**9):cost[ns]=nv;prev[ns]=state;heapq.heappush(queue,(nv+dist(q,target),nv,counter,ns));counter+=1
        raise ValueError('no route: '+str(net)+' -> '+str(target))
    def primitive_routes(self):
        nets=list(self.targets)
        if self.g.primitive in ('down','up','straight'):
            pairs=[(net,self.term[net][0],self.targets[net][0][1]) for net in nets]
            if self.g.primitive=='straight':
                for net,a,b in pairs:self.commit(net,poly(a,b))
                return True
            for net,a,b,lane in ordered_lanes(pairs,self.g.primitive):
                self.commit(net,poly(a,(lane,a[1]),(lane,b[1]),b))
            return True
        if self.g.primitive=='reuse':
            pairs=[(net,self.term[net][0],self.targets[net][0][1]) for net in nets if net[0].startswith('Input')]
            assigned=ordered_lanes(pairs,'down')
            self.track_count=len(set(lane for _,_,_,lane in assigned))
            for net,a,b,lane in assigned:self.commit(net,poly(a,(lane,a[1]),(lane,b[1]),b))
            # The rest of the actual native graph is routed by the same general planner.
            return False
        if self.g.primitive=='cross':
            pairs=sorted([(net,self.term[net][0],self.targets[net][0][1]) for net in nets],key=lambda z:z[1][1]);(a,s,t),(b,u,v)=pairs
            left=s[0]+1;mid=left+2;right=mid+2;top=s[1]-2
            self.commit(b,poly(u,(mid,u[1]),(mid,v[1]),v))
            self.commit(a,poly(s,(left,s[1]),(left,top),(right,top),(right,t[1]),t))
            return True
        if self.g.primitive=='branch':
            assert len(nets)==1;net=nets[0];s=self.term[net][0];targets=sorted([v[1] for v in self.targets[net]],key=lambda t:-abs(t[1]-s[1]));x=s[0]+2
            stem=(x,s[1]);self.commit(net,poly(s,stem))
            for t in targets:
                tap=(x,t[1]);points={p for path in self.paths[net] for p in path}
                if tap not in points:
                    nearest=min((p for p in points if p[0]==x),key=lambda p:dist(p,tap));self.commit(net,poly(nearest,tap))
                self.commit(net,poly(tap,t))
            return True
        return False
    def ordered_channels(self):
        channels=defaultdict(list)
        for net,ts in self.targets.items():
            if net in self.paths or len(ts)!=1:continue
            _,t,_,dst=ts[0];a=self.term[net][0]
            if a[0]<t[0]:channels[(net[0],dst.node.name)].append((net,a,t))
        for _,pairs in sorted(channels.items(),key=lambda kv:(-len(kv[1]),kv[0])):
            if len(pairs)<2:continue
            by_source=sorted(pairs,key=lambda v:v[1][1]);by_target=sorted(pairs,key=lambda v:v[2][1])
            if [v[0] for v in by_source]!=[v[0] for v in by_target]:continue
            offsets=[b[1]-a[1] for _,a,b in pairs]
            if min(offsets)<0<max(offsets):continue
            paths=[];snapshot=dict(self.used)
            try:
                assigned=ordered_lanes([v for v in pairs if v[1][1]!=v[2][1]],'down' if max(offsets)>0 else 'up')
                paths.extend((n,poly(a,(x,a[1]),(x,b[1]),b)) for n,a,b,x in assigned)
                paths.extend((n,poly(a,b)) for n,a,b in pairs if a[1]==b[1])
                for net,path in paths:
                    previous=None
                    for a,b in zip(path,path[1:]):
                        if not self.can(a,b,net,previous,path[-1]):raise ValueError('occupied channel')
                        previous=step(a,b)
                    self.commit(net,path)
                self.validate_partial()
            except ValueError:
                # Atomic rollback: do not leave occupancy from a rejected channel.
                self.used=snapshot
                self.inc=defaultdict(lambda:defaultdict(set))
                for (a,b),n in self.used.items():
                    d=step(a,b);self.inc[a][n].add(d);self.inc[b][n].add((-d[0],-d[1]))
                for net,_,_ in pairs:self.paths.pop(net,None)
    def validate_partial(self):
        for p,nets in self.inc.items():
            if p in self.block or (p in self.protected and self.protected[p] not in nets):raise ValueError('blocked channel')
            if len(nets)>1:raise ValueError('channel crossing')
    def validate(self):
        # Hard constraints on modeled cell geometry (adapter centers are estimates).
        for p,nets in self.inc.items():
            if p in self.block:raise ValueError('route hits body '+str(p))
            if p in self.protected and self.protected[p] not in nets:raise ValueError('foreign port')
            if len(nets)>1:
                if len(nets)!=2 or any(len(v)!=2 or tuple(-x for x in next(iter(v))) not in v for v in nets.values()):raise ValueError('ambiguous crossing')
                if len({axis((0,0),next(iter(v))) for v in nets.values()})!=2:raise ValueError('parallel overlap')
        for net,(s,_,_) in self.term.items():
            if any(net not in self.inc.get(t,{}) and t!=s for _,t,_,_ in self.targets[net]):raise ValueError('unrouted target')
        for i,a in enumerate(self.boxes):
            for b in self.boxes[i+1:]:
                if max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3]):raise ValueError('body overlap')
        return sum(len(v)>1 for v in self.inc.values())
    def score(self):
        crossings=self.validate();pts=set(self.inc)|{(a,b) for a,b,c,d in self.boxes}|{(c,d) for a,b,c,d in self.boxes}
        w=max(x for x,y in pts)-min(x for x,y in pts);h=max(y for x,y in pts)-min(y for x,y in pts)
        turns=sum(len(d)!=2 or tuple(-x for x in next(iter(d))) not in d for nets in self.inc.values() for d in nets.values())
        return (crossings,w*h,turns,len(self.used))
    def materialize(self):
        g=self.g;t=g.tree;old=logical(t);ordered=multi_order(t);saved=[(l.from_socket,l.to_socket) for l in self.links]
        for l in list(t.links):t.links.remove(l)
        pending=[];count=0
        for name,(s,sp,source) in self.term.items():
            adj=defaultdict(set)
            for e,net in self.used.items():
                if net==name:a,b=e;adj[a].add(b);adj[b].add(a)
            def add(a,b):
                for u,v in zip(cells(a,b),cells(a,b)[1:]):adj[u].add(v);adj[v].add(u)
            add(sp,s);ends={}
            for k,p,tp,dst in self.targets[name]:add(p,tp);ends.setdefault(tp,[]).append((k,dst))
            visited=set();stack=[(sp,None,source)]
            while stack:
                p,parent,prevout=stack.pop()
                if p in visited:raise ValueError('route cycle')
                visited.add(p);children=sorted(adj[p]-({parent} if parent else set()))
                if p!=sp:
                    for k,dst in ends.get(p,[]):pending.append((k,prevout,dst))
                    # A tap or a corner needs a native reroute; collinear cells do not.
                    corner=len(children)!=1 or step(parent,p)!=step(p,children[0])
                    if children and (corner or p in ends):
                        n=t.nodes.new('NodeReroute');n.name='Route %03d'%count;n.location=(p[0]*PITCH,-p[1]*PITCH);n.select=False
                        if len(children)>1:n.label=source.name+' / Tap'
                        t.links.new(prevout,n.inputs[0]);prevout=n.outputs[0];count+=1
                for q in reversed(children):stack.append((q,p,prevout))
        for k,s,d in sorted(pending,key=lambda p:p[0]):t.links.new(s,d)
        restore_multi(t,ordered)
        if old!=logical(t) or ordered!=multi_order(t):raise ValueError('logical endpoint/order changed')
        return count


def resolve(s):
    seen=set()
    while s.node.bl_idname=='NodeReroute':
        assert s.node.name not in seen;seen.add(s.node.name);s=s.node.inputs[0].links[0].from_socket
    return ep(s)

def logical(tree):
    return Counter((resolve(l.from_socket),ep(l.to_socket)) for l in tree.links if l.to_node.bl_idname!='NodeReroute')

def multi_order(tree):
    result={}
    for n in tree.nodes:
        for s in n.inputs:
            if s.is_multi_input and s.is_linked:result[ep(s)]=[resolve(l.from_socket) for l in sorted(s.links,key=lambda l:l.multi_input_sort_id)]
    return result

def restore_multi(tree,expected):
    for (n,s),order in expected.items():
        socket=tree.nodes[n].inputs[s]
        for i,wanted in enumerate(order):
            ls=sorted(socket.links,key=lambda l:l.multi_input_sort_id)
            if resolve(ls[i].from_socket)!=wanted:
                j=next(j for j in range(i+1,len(ls)) if resolve(ls[j].from_socket)==wanted);ls[i].swap_multi_input_sort_id(ls[j])


def placement(g,links,gap,reverse=False,align=False):
    # Longest dependency ranks; native repeat feedback is implicit, not a link.
    rank={k:0 for k in g.n};pred=defaultdict(set);succ=defaultdict(set)
    for l in links:pred[l.to_node.name].add(l.from_node.name);succ[l.from_node.name].add(l.to_node.name)
    for _ in range(len(rank)):
        changed=False
        for k in rank:
            if pred[k]:
                v=max(rank[p]+1 for p in pred[k]);changed|=v!=rank[k];rank[k]=v
        if not changed:break
    cols=defaultdict(list)
    for k,r in rank.items():cols[r].append(k)
    order={k:i for col in cols.values() for i,k in enumerate(col)}
    for i in range(min(BUDGET.order_sweeps,12)):
        before=dict(order)
        for r in sorted(cols,reverse=bool(i%2)):
            def key(k):
                neighbors=(succ if i%2 else pred)[k];return (sum(order[n] for n in neighbors)/len(neighbors) if neighbors else order[k],k)
            cols[r].sort(key=key);order.update({k:j for j,k in enumerate(cols[r])})
        if order==before:break
    pos={}
    for r,col in sorted(cols.items()):
        y=0
        for k in (list(reversed(col)) if reverse else col):pos[k]=(r*(WIDTH+gap),y);y+=g.metric[k][2]+6
    if align:
        # Shift independent columns toward their actual connected port rows.
        # Keep semantic/fixed anchors and pack nonoverlapping bodies.
        for sweep in range(4):
            for r in sorted(cols,reverse=bool(sweep%2)):
                cursor=None
                for k in cols[r]:
                    if k in g.fixed:continue
                    suggestions=[]
                    for l in links:
                        an,bn=l.from_node.name,l.to_node.name
                        if bn==k:
                            suggestions.append(pos[an][1]+g.metric[an][0][l.from_socket.identifier]-g.metric[k][1][l.to_socket.identifier])
                        elif sweep%2 and an==k:
                            suggestions.append(pos[bn][1]+g.metric[bn][1][l.to_socket.identifier]-g.metric[k][0][l.from_socket.identifier])
                    y=round(median(suggestions)) if suggestions else pos[k][1]
                    if cursor is not None:y=max(y,cursor)
                    pos[k]=(pos[k][0],y);cursor=y+g.metric[k][2]+5
    pos.update(g.fixed);return pos


def layout(g,report):
    g.metric={k:metrics(n) for k,n in g.n.items()};links=list(g.tree.links);best=None;best_score=None;trials=[];stall=0
    for attempt in range(1 if g.primitive else min(BUDGET.repack,6)):
        gap=6+2*(attempt//2);pos=placement(g,links,gap,bool(attempt%2),align=bool(attempt%2));
        try:
            p=Plan(g,pos,links)
            if not p.primitive_routes():
                p.ordered_channels()
                nets=sorted(p.targets,key=lambda n:(-len(p.targets[n]),-max(dist(p.term[n][0],t[1]) for t in p.targets[n]),n))
                for net in nets:
                    if net in p.paths:continue
                    s=p.term[net][0]
                    for _,target,_,_ in sorted(p.targets[net],key=lambda t:(-dist(s,t[1]),t[0])):
                        path=yield from p.search(net,s,target);p.commit(net,path)
                    yield 'Route '+g.name+' / '+net[0]
            score=p.score();trials.append({'pass':attempt+1,'score':score})
            # Compactness includes the cost of excess bends/segments; crossing count remains first.
            quality=(score[0],score[1]+24*score[2]+score[3],score[2],score[3])
            if best_score is None or quality<best_score:best=p;best_score=quality;stall=0
            else:stall+=1
        except ValueError as ex:trials.append({'pass':attempt+1,'error':str(ex)});stall+=1
        yield 'Layout '+g.name+' / pass '+str(attempt+1)
        if stall>=BUDGET.stall:break
    if best is None:
        pos=placement(g,links,12);report.append({'tree':g.name,'status':'FAIL','trials':trials});
        for k,(x,y) in pos.items():g.n[k].location=(x*PITCH,-y*PITCH+35)
        return
    for k,(x,y) in best.pos.items():g.n[k].location=(x*PITCH,-y*PITCH+35)
    count=best.materialize()
    if g.frame_members:
        f=g.tree.nodes.new('NodeFrame');f.label='Affine calculation';f.use_custom_color=True;f.color=COLORS['T'];f.select=False
        for key in g.frame_members:
            n=g.n[key];old=n.location_absolute.copy();n.parent=f;n.location=old-f.location_absolute
    report.append({'tree':g.name,'status':'ESTIMATE_PASS','logical_links':len(links),'physical_links':len(g.tree.links),'reroutes':count,'score':best.score(),'quality':best_score,'tracks':getattr(best,'track_count',None),'trials':trials})
    yield 'Validate '+g.name

# C. BOTTOM-UP FIXTURES ------------------------------------------------------
F4=[(k,'FLOAT') for k in 'ABCD'];F2=F4[:2];ONE=[('Value','FLOAT')];BUNDLE=[('Stream','BUNDLE')]

def tool_affine(s):
    g=Graph(s,'T','Affine',ONE,[('Result','FLOAT')]);a=g.math('Add','ADD',g.inp('Value'),1.0);b=g.math('Double','MULTIPLY',a,2.0);c=g.math('Subtract','SUBTRACT',b,1.0);g.put(g.out('Result'),c);g.frame_members=['Add','Double','Subtract'];return g.close()

def function_turn(s,kind):
    g=Graph(s,'F',{'down':'Turn Down','up':'Turn Up','straight':'Straight'}[kind],F4,F4,kind)
    g.fixed={'Input':(0,0),'Output':(WIDTH+16,0 if kind=='straight' else 6 if kind=='down' else -6)}
    for k,_ in F4:g.put(g.out(k),g.inp(k))
    return g.close()

def function_cross(s):
    g=Graph(s,'F','Cross',F2,F2,'cross');g.fixed={'Input':(0,0),'Output':(WIDTH+16,0)}
    for k,_ in F2:g.put(g.out(k),g.inp(k))
    g.reorder('OUTPUT',['B','A']);return g.close()

def function_branch(s):
    g=Graph(s,'F','Branch',ONE,[('Upper','FLOAT'),('Middle','FLOAT'),('Lower','FLOAT')],'branch');g.fixed={'Input':(0,1),'Output':(WIDTH+14,0)}
    for k in ['Upper','Middle','Lower']:g.put(g.out(k),g.inp('Value'))
    return g.close()

def function_reuse(s):
    # Two separated pairs of independent intervals reuse the same two tracks.
    g=Graph(s,'F','Track Reuse',F4,F4,'reuse');i2=g.node('Input Lower','NodeGroupInput',(0,20));g.fixed.update({'Input':(0,0),'Output':(48,16)})
    for j,k in enumerate('ABCD'):
        source=(g.i if j<2 else i2).outputs[g.ports['INPUT',k]]
        y=(3,13,23,33)[j];v=g.math('Keep '+k,'ADD',source,0.0,(24,y));g.put(g.out(k),v)
    return g.close()

def function_obstacle(s,tool):
    g=Graph(s,'F','Obstacle and Reuse',F2,F2);g.fixed={'Input':(0,0),'Output':(48,0),'Affine A':(16,-1),'Affine B':(32,8)}
    a=g.call('Affine A',tool,Value=g.inp('B'));b=g.call('Affine B',tool,Value=sock(a.outputs,'Result'))
    g.put(g.out('A'),g.inp('A'));g.put(g.out('B'),sock(b.outputs,'Result'));return g.close()

def function_repeat(s,tool):
    g=Graph(s,'F','Repeat',ONE,[('Result','FLOAT')]);ri=g.node('Repeat Input','GeometryNodeRepeatInput',(16,0));ro=g.node('Repeat Output','GeometryNodeRepeatOutput',(50,0));ri.pair_with_output(ro);ro.repeat_items.clear();ro.repeat_items.new('FLOAT','Value');g.fixed.update({'Input':(0,0),'Output':(66,0)})
    g.put(sock(ri.inputs,'Iterations'),2);g.put(sock(ri.inputs,'Value'),g.inp('Value'));n=g.call('Repeat Affine',tool,(33,0),Value=sock(ri.outputs,'Value'));g.put(sock(ro.inputs,'Value'),sock(n.outputs,'Result'));g.put(g.out('Result'),sock(ro.outputs,'Value'));return g.close()

def function_join(s):
    g=Graph(s,'F','Multi Input',[('Mesh','GEOMETRY')],[('Mesh','GEOMETRY')]);a=g.node('Original','GeometryNodeTransform',(16,0));b=g.node('Copy','GeometryNodeTransform',(16,20));g.put(sock(a.inputs,'Geometry'),g.inp('Mesh'));g.put(sock(b.inputs,'Geometry'),g.inp('Mesh'));sock(b.inputs,'Translation').default_value=(2,0,0)
    j=g.node('Join','GeometryNodeJoinGeometry',(34,6));g.fixed.update({'Input':(0,0),'Output':(50,6)});g.put(sock(j.inputs,'Geometry'),sock(a.outputs,'Geometry'));g.put(sock(j.inputs,'Geometry'),sock(b.outputs,'Geometry'));g.put(g.out('Mesh'),sock(j.outputs,'Geometry'));return g.close()

def component_pack(s):
    g=Graph(s,'C','Prepare',[('Mesh','GEOMETRY')]+F4,BUNDLE);v={k:g.inp(k) for k,_ in STREAM if k!='Valid'};v['Valid']=True;g.put(g.out('Stream'),g.pack('Pack Stream','Demo.Stream',v));return g.close()

def component_routes(s,straight,down,up,reuse,cross,branch,obstacle,repeat):
    g=Graph(s,'C','Route Cases',BUNDLE,BUNDLE+[('Signal','FLOAT')]);v=g.unpack('Read Values','Demo.Stream',g.inp('Stream'),set('ABCD'))
    for name,child in [('Straight',straight),('Down',down),('Up',up),('Reuse Tracks',reuse)]:
        n=g.call(name,child,**v);v={k:sock(n.outputs,k) for k in 'ABCD'}
    cr=g.call('Cross',cross,A=v['A'],B=v['B']);br=g.call('Branch',branch,Value=sock(cr.outputs,'A'));ob=g.call('Obstacle',obstacle,A=sock(cr.outputs,'B'),B=v['C']);rp=g.call('Repeat',repeat,Value=v['D'])
    # Every fixture has a real consumer. Signal: A+A+A+B+(4*C+3)+(4*D+3).
    vals=[sock(br.outputs,k) for k in ('Upper','Middle','Lower')]+[sock(ob.outputs,'A'),sock(ob.outputs,'B'),sock(rp.outputs,'Result')]
    a=g.math('Sum Branch 1','ADD',vals[0],vals[1]);a=g.math('Sum Branch 2','ADD',a,vals[2]);b=g.math('Sum Obstacle','ADD',vals[3],vals[4]);c=g.math('Sum Repeat','ADD',b,vals[5]);g.put(g.out('Signal'),g.math('Signal','ADD',a,c));g.put(g.out('Stream'),g.inp('Stream'));return g.close()

def component_output(s,join):
    g=Graph(s,'C','Output',BUNDLE+[('Signal','FLOAT')],[('Mesh','GEOMETRY')]);v=g.unpack('Read Mesh','Demo.Stream',g.inp('Stream'),{'Mesh','Valid'});j=g.call('Multi Input',join,Mesh=v['Mesh']);m=g.math('Scale Signal','MULTIPLY',g.inp('Signal'),.01);xyz=g.node('Offset','ShaderNodeCombineXYZ');g.put(sock(xyz.inputs,'Z'),m);n=g.node('Move','GeometryNodeSetPosition');g.put(sock(n.inputs,'Geometry'),sock(j.outputs,'Mesh'));g.put(sock(n.inputs,'Selection'),v['Valid']);g.put(sock(n.inputs,'Offset'),sock(xyz.outputs,'Vector'));g.put(g.out('Mesh'),sock(n.outputs,'Geometry'));return g.close()

def root(s,prepare,routes,output):
    g=Graph(s,'ROOT','Blockout',[('Geometry','GEOMETRY')]+[(k,'FLOAT',i+1.) for i,k in enumerate('ABCD')],[('Geometry','GEOMETRY')]);a=g.call('Prepare',prepare,Mesh=g.inp('Geometry'),**{k:g.inp(k) for k in 'ABCD'});b=g.call('Route Cases',routes,Stream=sock(a.outputs,'Stream'));c=g.call('Output Mesh',output,Stream=sock(b.outputs,'Stream'),Signal=sock(b.outputs,'Signal'));g.put(g.out('Geometry'),sock(c.outputs,'Mesh'));return g.close()

# D. BUILD, VALIDATION AND PROGRESS -----------------------------------------
class Session:
    def __init__(self):self.graphs=[];self.obj=None;self.report=[];self.started=time.perf_counter();self.max_step=0;self.steps=0;self.result=None;self.progress=0.0
    def mesh_signature(self):
        bpy.context.view_layer.update();ev=self.obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh()
        try:return (sorted(tuple(round(x,6) for x in v.co) for v in m.vertices),len(m.edges),len(m.polygons))
        finally:ev.to_mesh_clear()
    def build(self,route):
        done={}
        specs=[
            ('tool',lambda:tool_affine(self)),
            ('straight',lambda:function_turn(self,'straight')),
            ('down',lambda:function_turn(self,'down')),
            ('up',lambda:function_turn(self,'up')),
            ('reuse',lambda:function_reuse(self)),
            ('cross',lambda:function_cross(self)),
            ('branch',lambda:function_branch(self)),
            ('obstacle',lambda:function_obstacle(self,done['tool'])),
            ('repeat',lambda:function_repeat(self,done['tool'])),
            ('join',lambda:function_join(self)),
            ('prepare',lambda:component_pack(self)),
            ('routes',lambda:component_routes(self,*(done[k] for k in ('straight','down','up','reuse','cross','branch','obstacle','repeat')))),
            ('output',lambda:component_output(self,done['join'])),
            ('root',lambda:root(self,done['prepare'],done['routes'],done['output']))]
        for j,(key,builder) in enumerate(specs):
            g=builder();yield 'Build '+g.role+' / '+g.name+' ('+str(j+1)+'/'+str(len(specs))+')'
            if route:
                yield from layout(g,self.report)
                self.progress=100*(j+1)/(len(specs)+1)
            done[key]=g
        g=done['root'];self.root=g.tree
        mesh=bpy.data.meshes.new('DF3 Blockout Source');mesh.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[(0,1,2)]);mesh.update()
        self.obj=bpy.data.objects.new('Z-Bend DF3 Blockout',mesh);bpy.context.scene.collection.objects.link(self.obj);self.obj[TAG]=True
        mod=self.obj.modifiers.new('Z-Bend | Blockout (not bend)','NODES');mod.node_group=g.tree
        return g
    def run(self):
        if tuple(bpy.app.version[:2])!=(5,3):raise RuntimeError('Requires Blender 5.3.x')
        unit=primitive_unit_checks();yield 'Primitive unit checks'
        baseline=Session()
        try:
            yield from baseline.build(False)
            before=baseline.mesh_signature();assert len(before[0])==6 and all(abs(v[2]-.390000)<1e-5 for v in before[0]),before
        finally:baseline.rollback()
        yield 'Baseline native evaluation'
        g=yield from self.build(True)
        after=self.mesh_signature();assert after==before,(before,after)
        reachable=set()
        def depth(tree,path=()):
            assert tree.name not in path;reachable.add(tree.name)
            children=[n.node_tree for n in tree.nodes if n.bl_idname=='GeometryNodeGroup'];assert tree['ZB_Role']!='T' or not children
            return 1+max([depth(c,path+(tree.name,)) for c in children] or [0])
        d=depth(g.tree);assert d==4 and len(reachable)==len(self.graphs)
        for a in self.graphs:
            assert all(l.is_valid for l in a.tree.links),a.name
            if a.role!='ROOT':assert a.tree.name.startswith('.') and not a.tree.is_modifier and not a.tree.is_tool and not a.tree.use_fake_user and not a.tree.asset_data and a.tree.users>0
            for n in a.tree.nodes:
                if n.bl_idname=='NodeReroute':assert n.inputs[0].is_linked and n.outputs[0].is_linked
        assert all(a.tree.get('ZB_Reorder_IDs_preserved') for a in self.graphs if a.name=='Cross')
        self.result={'status':'DIAGNOSTIC_ESTIMATE_ONLY','blender':bpy.app.version_string,'build':bpy.app.build_hash.decode(),'tree_levels':d,'trees':len(self.graphs),'native_before_after_equal':before==after,'geometry':after,'primitive_unit_checks':unit,'layout':self.report,'seconds':round(time.perf_counter()-self.started,3),'steps':self.steps,'max_step_seconds':self.max_step}
        self.progress=100;self.obj['ZB_Blockout_Report']=json.dumps(self.result);print('DF3_BLOCKOUT',json.dumps(self.result),flush=True)
        yield 'Native validation complete'
    def rollback(self):
        if self.obj and self.obj.name in bpy.data.objects:
            mesh=self.obj.data;bpy.data.objects.remove(self.obj,do_unlink=True)
            if not mesh.users:bpy.data.meshes.remove(mesh)
        for g in reversed(self.graphs):
            if g.tree.name in bpy.data.node_groups and not g.tree.users:bpy.data.node_groups.remove(g.tree)
    def advance(self,iterator):
        now=time.perf_counter();msg=next(iterator);self.steps+=1;self.max_step=max(self.max_step,time.perf_counter()-now);return msg

class DF3_OT_blockout(bpy.types.Operator):
    bl_idname='node.df3_blockout_build';bl_label='Z-Bend DF3 Blockout';bl_options={'INTERNAL'}
    def invoke(self,context,event):
        if bpy.app.driver_namespace.get(SESSION):self.report({'WARNING'},'A blockout build is already running');return {'CANCELLED'}
        self.s=Session();self.it=self.s.run();self.wm=context.window_manager;self.ws=context.workspace;self.timer=None;self.last_ui=0;self.count=0
        bpy.app.driver_namespace[SESSION]=True
        try:self.wm.progress_begin(0,100);self.timer=self.wm.event_timer_add(BUDGET.timer_seconds,window=context.window);self.wm.modal_handler_add(self)
        except Exception:self.finish(False);raise
        return {'RUNNING_MODAL'}
    def finish(self,success):
        try:
            if self.timer:self.wm.event_timer_remove(self.timer);self.timer=None
            if success:self.wm.progress_update(100)
            self.wm.progress_end();self.ws.status_text_set(None)
            if not success:
                self.it.close();self.s.rollback()
            elif self.s.obj:
                bpy.context.view_layer.objects.active=self.s.obj;self.s.obj.select_set(True)
        finally:
            bpy.app.driver_namespace.pop(SESSION,None)
            def unregister():
                try:bpy.utils.unregister_class(DF3_OT_blockout)
                except Exception:pass
                return None
            bpy.app.timers.register(unregister,first_interval=.01)
    def modal(self,context,event):
        if event.type=='ESC':self.finish(False);return {'CANCELLED'}
        if event.type!='TIMER':return {'PASS_THROUGH'}
        deadline=time.perf_counter()+BUDGET.slice_seconds
        try:
            while time.perf_counter()<deadline:
                msg=self.s.advance(self.it);self.count+=1
                if time.perf_counter()-self.last_ui>.12:
                    self.ws.status_text_set('Z-Bend Blockout | '+msg+' | work units '+str(self.count));self.wm.progress_update(self.s.progress);self.last_ui=time.perf_counter()
            # Progress = completed candidate trees plus final validation, not a time estimate.
        except StopIteration:
            self.finish(True);self.report({'INFO'},'DF3 blockout built; inspect its node groups');return {'FINISHED'}
        except Exception:
            traceback.print_exc();self.finish(False);self.report({'ERROR'},'DF3 blockout failed; see console');return {'CANCELLED'}
        return {'RUNNING_MODAL'}
    def cancel(self,context):self.finish(False)

def main():
    if bpy.app.background:
        s=Session();it=s.run()
        try:
            while True:s.advance(it)
        except StopIteration:pass
        except Exception:s.rollback();raise
        args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
        if '--report' in args:Path(args[args.index('--report')+1]).write_text(json.dumps(s.result,indent=2))
        if '--save' in args:
            bpy.ops.object.select_all(action='DESELECT');s.obj.select_set(True);bpy.context.view_layer.objects.active=s.obj
            bpy.ops.wm.save_as_mainfile(filepath=args[args.index('--save')+1])
    else:
        if bpy.app.driver_namespace.get(SESSION):raise RuntimeError('Blockout already running')
        bpy.utils.register_class(DF3_OT_blockout);bpy.ops.node.df3_blockout_build('INVOKE_DEFAULT')

if __name__=='__main__':main()

"""Isolated Blender 4.3.2 BMesh research, not GN or product code. No source assets modified."""
import bpy,bmesh,math,json
from collections import Counter,defaultdict
from mathutils import Vector
from math import sin,cos,pi,hypot
from pathlib import Path
print("BLENDER",bpy.app.version_string,flush=True)
def length(a,b):return math.dist(a,b)
def bez(theta,N,p,shoulders=(1,1),full=True):
 t=(math.cos(theta),math.sin(theta),0)
 pts=[(-1-shoulders[0],0,0),(-1,0,0),(0,0,0),t,tuple((1+shoulders[1])*z for z in t)]
 bm=bmesh.new()
 v=[bm.verts.new(x) for x in pts]
 for i in range(4):bm.edges.new([v[i],v[i+1]])
 bm.normal_update()
 try:
  res=bmesh.ops.bevel(bm,geom=[v[2]],offset=1.,offset_type='OFFSET',segments=N,profile=p,affect='VERTICES',clamp_overlap=False)
  if not v[0].is_valid or not v[4].is_valid:return None,"end_invalid"
  line=[v[0]];prev=None
  while line[-1]!=v[-1]:
   curr=line[-1];nxt=[e.other_vert(curr) for e in curr.link_edges if e.other_vert(curr)!=prev]
   if len(nxt)!=1:return None,"branch"
   prev=curr
   if nxt[0] in line:return None,"cycle"
   line.append(nxt[0])
  if len(line)!=len(bm.verts):return None,"unvisited"
  # 9 vertices on the 8-segment bevel etc. native ret verts identifies arc
  arc=set(res['verts']);ids=[i for i,vv in enumerate(line) if vv in arc]
  if len(ids)!=N+1 or ids!=list(range(ids[0],ids[-1]+1)):return None,"arc_count"
  coords=[tuple(vv.co) for vv in line];arc_coords=coords[ids[0]:ids[-1]+1]
  return (coords,arc_coords,ids),None
 finally:bm.free()
def oracle(theta,N,p):
 # symmetric circle only, p=.25 straight, p=.5 circle; sharp evaluated piecewise separately
 t=(cos(theta),sin(theta))
 if p==.25:return [(-1+(1+t[0])*i/N,t[1]*i/N,0) for i in range(N+1)]
 if p==.5:
  h=abs(theta)/2;den=sin(h)**2
  return [(-sin((1-i/N)*h)**2/den+t[0]*sin(i/N*h)**2/den,t[1]*sin(i/N*h)**2/den,0) for i in range(N+1)]
def spread(pts):
 ds=[length(a,b) for a,b in zip(pts,pts[1:])]
 return (max(ds)-min(ds))/(sum(ds)/len(ds)) if sum(ds)>0 else float('inf')
def transform(x,theta,a,b):
 # x=-alpha*t0+beta*t1; stable only away from theta=0,pi
 y=x[1];bv=y/sin(theta);av=cos(theta)*bv-x[0]
 return (-a*av+b*bv*cos(theta),b*bv*sin(theta),0)
data=[];counts=Counter();profiles=defaultdict(Counter);maxes=defaultdict(float)
worst={}
for ang in (1,15,45,90,120,150,165,175,179):
 for sign in (-1,1):
  theta=sign*math.radians(ang)
  for N in (1,2,3,4,5,8,16,32,64):
   for p in (0,.25,.375,.5,.75,1):
    for shoulders in ((1,1),(0,1),(1,0),(0,0)):
     counts['cases']+=1
     g,err=bez(theta,N,p,shoulders)
     if err:counts[err]+=1;continue
     line,arc,ids=g
     counts['paths_ok']+=1
     zero=sum(length(a,b)==0 for a,b in zip(line,line[1:]));counts['zero_exact_path_edges']+=zero
     if zero:counts['paths_with_zero_edges']+=1
     near=sum(length(a,b)<=1e-5 for a,b in zip(line,line[1:]));counts['paths_with_near_zero_edges']+=int(near>0)
     d0=length(arc[0],(-1,0,0));d1=length(arc[-1],(cos(theta),sin(theta),0))
     maxes['endpoint_error']=max(maxes['endpoint_error'],d0,d1)
     k=f'p{p}';profiles[k]['n']+=1
     if p in (.25,.5) and N>=2:
      ref=oracle(theta,N,p);e=max(length(a,b)for a,b in zip(arc,ref))
      maxes[k+'_oracle_point_error']=max(maxes[k+'_oracle_point_error'],e)
      if e>1e-5:profiles[k]['oracle_miss_gt_1e-5']+=1
      if e>maxes.get(k+'_worst',0):maxes[k+'_worst']=e;worst[k]=(ang,sign,N,shoulders,e)
     if N>=3 and p!=1 and p!=0:
      s=spread(arc)
      maxes[k+'_symmetric_rel_spread']=max(maxes[k+'_symmetric_rel_spread'],s)
      if s>1e-5:profiles[k]['symmetric_spread_gt_1e-5']+=1
     if p==1 and N>=2:
      d=min(length(a,(0,0,0))for a in arc)
      if d>1e-5:profiles[k]['missing_corner_gt_1e-5']+=1
      maxes['sharp_corner_nearest_dist']=max(maxes['sharp_corner_nearest_dist'],d)
     # use one shoulder pattern for affine asym tests (arc geometry should not depend on shoulders)
     if shoulders==(1,1) and N>=3 and p in (.25,.375,.5,.75):
      for ratio in (1,.5,.1,.01,.001):
       ax=[transform(v,theta,1,ratio)for v in arc]
       s=spread(ax);profiles[k]['asym_tests']+=1
       profiles[k]['asym_spread_gt_1e-5']+=int(s>1e-5)
       maxes[k+'_asym_max_spread']=max(maxes[k+'_asym_max_spread'],s)
       # save arc for research numeric correction, actual native results
       if sign==1:
        data.append({"angle":ang,"N":N,"p":p,"ratio":ratio,"pts":ax,"spread":s})
print("COUNTS",dict(counts))
print("PROFILES",json.dumps({k:dict(v)for k,v in profiles.items()}))
print("MAXES",json.dumps(dict(maxes)))
print("WORST",worst)


print("CIRCLE_RADIAL_BY_ANGLE", {angle:max(max(abs(math.hypot(v[0]+1,v[1]-1/math.tan(math.radians(angle)/2))-1/math.tan(math.radians(angle)/2)) for v in row["pts"]) for row in data if row["angle"]==angle and row["p"]==.5 and row["ratio"]==1) for angle in (1,15,45,90,120,150,165,175,179)})

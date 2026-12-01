"""Host-only study of fail-closed guards for D08 predecessor EDGE ties.

This models exact binary32 input geometry and an index-first nearest resolver.
It does not emulate Blender Sample Nearest, Boolean output, or node FLOAT order.
"""
from __future__ import annotations
import struct
from fractions import Fraction

EPS32=struct.unpack("!f",struct.pack("!f",1.0e-6))[0]

def f32(value):
    return struct.unpack("!f",struct.pack("!f",float(value)))[0]

def q32(value):
    return Fraction(f32(value))

def point_segment_d2(point,a,b):
    p=tuple(q32(x) for x in point); a=tuple(q32(x) for x in a); b=tuple(q32(x) for x in b)
    u=tuple(p[i]-a[i] for i in range(3)); v=tuple(b[i]-a[i] for i in range(3))
    vv=sum(x*x for x in v); dot=sum(u[i]*v[i] for i in range(3))
    if vv==0 or dot<=0: return sum(x*x for x in u)
    if dot>=vv:
        w=tuple(p[i]-b[i] for i in range(3)); return sum(x*x for x in w)
    cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    return sum(x*x for x in cross)/vv

def midpoint32(a,b):
    return tuple(f32(f32(f32(a[i])+f32(b[i]))*f32(.5)) for i in range(3))

def lerp32(a,b,t):
    return tuple(f32(f32(a[i])+f32(f32(b[i])-f32(a[i]))*f32(t)) for i in range(3))

def nearest_set(point,segments):
    ds=tuple(point_segment_d2(point,a,b) for a,b in segments); m=min(ds)
    return m,tuple(i for i,d in enumerate(ds) if d==m)

def nearest_index_first(point,segments):
    d,indices=nearest_set(point,segments); return indices[0],d,indices

def selected_probe_signature(a,b,segments):
    out=[]
    for t in (0.,.25,.5,.75,1.):
        p=lerp32(a,b,t); i,d,_=nearest_index_first(p,segments); s=segments[i]
        out.append((i,tuple(f32(x) for x in s[0]),tuple(f32(x) for x in s[1]),d))
    return tuple(out)

def multiprobe_disagreement_guard(a,b,segments):
    return len({row[0] for row in selected_probe_signature(a,b,segments)})>1

def endpoint_margin_bound(a,b,midpoint_distance_sq,eps=EPS32):
    """Exact test sqrt(d2)+|b-a|/2 <= eps; does not certify birth identity."""
    e=q32(eps); l2=sum((q32(b[i])-q32(a[i]))**2 for i in range(3)); d2=midpoint_distance_sq
    q=4*e*e-4*d2-l2
    return q>=0 and q*q>=16*d2*l2

def inherited_birth_for_segment(a,b,segment,birth_id,eps=EPS32):
    e2=q32(eps)**2
    return int(birth_id) if point_segment_d2(a,*segment)<=e2 and point_segment_d2(b,*segment)<=e2 else -1

def audit_tie(a,b,segments,birth_ids):
    midpoint=midpoint32(a,b); minimum,tied=nearest_set(midpoint,segments)
    births=tuple(inherited_birth_for_segment(a,b,segments[i],birth_ids[i]) for i in tied)
    distinct=tuple(sorted(set(births)))
    return {"minimum_distance_sq":str(minimum),"tied_indices":tied,"tie_count":len(tied),
            "births_by_tied_index":births,"distinct_births":distinct,
            "lineage_ambiguous":len(distinct)>1,
            "multiprobe_flags":multiprobe_disagreement_guard(a,b,segments),
            "endpoint_margin_certifies_geometry":endpoint_margin_bound(a,b,minimum)}

def lineage_outcome(a,b,segment,birth_id,*,cut_axis=0,cut_value=0.,step=17,eps=EPS32):
    e2=q32(eps)**2; mid=midpoint32(a,b)
    ain=point_segment_d2(a,*segment)<=e2; bin_=point_segment_d2(b,*segment)<=e2
    min_=point_segment_d2(mid,*segment)<=e2; plane=q32(cut_value)
    on_a=abs(q32(a[cut_axis])-plane)<=q32(eps); on_b=abs(q32(b[cut_axis])-plane)<=q32(eps)
    if ain and bin_: return int(birth_id)
    if not min_ and on_a and on_b: return int(step)
    return -1

def full_tie_outcomes(a,b,segments,birth_ids,*,cut_axis=0,cut_value=0.,step=17,eps=EPS32):
    _,tied=nearest_set(midpoint32(a,b),segments)
    return tuple(lineage_outcome(a,b,segments[i],birth_ids[i],cut_axis=cut_axis,
                                 cut_value=cut_value,step=step,eps=eps) for i in tied)

def midpoint_away_tie_is_branch_invariant(a,b,segments,birth_ids,*,cut_axis=0,cut_value=0.,step=17,eps=EPS32):
    minimum,_=nearest_set(midpoint32(a,b),segments)
    if minimum<=q32(eps)**2: return False
    outcomes=full_tie_outcomes(a,b,segments,birth_ids,cut_axis=cut_axis,cut_value=cut_value,step=step,eps=eps)
    return len(set(outcomes))<=1

def parallel_fixture(offset,edge_length=None):
    offset=f32(offset)
    if edge_length is None: edge_length=f32(EPS32*.5)
    a=(f32(0),f32(0),f32(0)); b=(f32(edge_length),f32(0),f32(0))
    segments=(((f32(-1),offset,f32(0)),(f32(1),offset,f32(0))),
              ((f32(-1),-offset,f32(0)),(f32(1),-offset,f32(0))))
    return a,b,segments

def crossing_fixture():
    a=(f32(0),f32(0),f32(0)); b=(f32(1),f32(0),f32(0))
    return a,b,( (a,b), ((f32(.5),f32(-1),f32(0)),(f32(.5),f32(1),f32(0))) )

def exact_tie_exists(a,b,segments):
    return len(nearest_set(midpoint32(a,b),segments)[1])>1

def second_nearest_gap(a,b,segments):
    ds=sorted(point_segment_d2(midpoint32(a,b),*s) for s in segments)
    return None if len(ds)<2 else ds[1]-ds[0]

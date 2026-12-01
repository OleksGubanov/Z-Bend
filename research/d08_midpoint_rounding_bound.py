"""Host-only conservative bound for the D08 FLOAT ADD -> SCALE(0.5) midpoint.
This bounds midpoint construction only, not the later GN classifier.
"""
from __future__ import annotations
import math, struct
from fractions import Fraction
from typing import Iterable

U32=Fraction(1,1<<24)
ETA32=Fraction(1,1<<149)
MIN_NORMAL32=Fraction(1,1<<126)

def f32(value: float) -> float:
    try: return struct.unpack("<f",struct.pack("<f",float(value)))[0]
    except OverflowError: return math.copysign(math.inf,value)

def q32(value: float) -> Fraction:
    x=f32(value)
    if not math.isfinite(x): raise ValueError("non-finite binary32 value")
    return Fraction.from_float(x)

def add_scale_component(a: float,b: float) -> tuple[float,float]:
    aa,bb=f32(a),f32(b)
    if not (math.isfinite(aa) and math.isfinite(bb)): raise ValueError("non-finite input")
    r=f32(aa+bb)
    if not math.isfinite(r): raise ValueError("ADD overflow has no finite certificate")
    m=f32(r*0.5)
    if not math.isfinite(m): raise ValueError("SCALE result is non-finite")
    return r,m

def component_error_bound_from_sum(summed: float) -> Fraction:
    """Graph-friendly bound: u*abs(rounded ADD output) + 2^-126."""
    r=f32(summed)
    if not math.isfinite(r): raise ValueError("non-finite ADD result")
    return U32*abs(Fraction.from_float(r))+MIN_NORMAL32

def midpoint_l1_error_bound(a: Iterable[float],b: Iterable[float]):
    av,bv=tuple(a),tuple(b)
    if len(av)!=3 or len(bv)!=3: raise ValueError("expected 3D endpoints")
    sums=[]; mids=[]; bound=Fraction(0)
    for x,y in zip(av,bv):
        r,m=add_scale_component(x,y)
        sums.append(r); mids.append(m)
        bound+=component_error_bound_from_sum(r)
    return tuple(sums),tuple(mids),bound

def exact_midpoint(a: Iterable[float],b: Iterable[float]):
    return tuple((q32(x)+q32(y))/2 for x,y in zip(a,b))

def exact_midpoint_error_l1(a,b,midpoint):
    return sum((abs(x-y) for x,y in zip(exact_midpoint(a,b),(q32(v) for v in midpoint))),Fraction(0))

def point_segment_distance_sq(point,a,b):
    p=tuple(q32(x) for x in point); x=tuple(q32(v) for v in a); y=tuple(q32(v) for v in b)
    v=tuple(y[i]-x[i] for i in range(3)); w=tuple(p[i]-x[i] for i in range(3))
    vv=sum(t*t for t in v)
    if vv==0: return sum(t*t for t in w)
    dot=sum(w[i]*v[i] for i in range(3))
    if dot<=0: return sum(t*t for t in w)
    if dot>=vv:
        z=tuple(p[i]-y[i] for i in range(3))
        return sum(t*t for t in z)
    c=(w[1]*v[2]-w[2]*v[1],w[2]*v[0]-w[0]*v[2],w[0]*v[1]-w[1]*v[0])
    return sum(t*t for t in c)/vv

def midpoint_away_certificate_exact(a,b,segment,eps=1e-6):
    _,m,delta=midpoint_l1_error_bound(a,b)
    d2=point_segment_distance_sq(m,segment[0],segment[1])
    threshold=q32(eps)+delta
    return d2>threshold*threshold

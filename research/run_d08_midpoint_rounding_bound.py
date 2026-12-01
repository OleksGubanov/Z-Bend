"""Deterministic exact-rational audit of binary32 ADD -> SCALE(0.5) midpoint error."""
from __future__ import annotations
import json,math,random,struct,sys,time
from fractions import Fraction
from research.d08_midpoint_rounding_bound import (
 ETA32,MIN_NORMAL32,U32,add_scale_component,component_error_bound_from_sum,
 exact_midpoint,exact_midpoint_error_l1,f32,midpoint_l1_error_bound,q32,
 point_segment_distance_sq,midpoint_away_certificate_exact)

SEED=2026120101
N=120000
def from_bits(bits): return struct.unpack("<f",struct.pack("<I",bits))[0]

def run():
 rng=random.Random(SEED)
 counts={"random_vector_fixtures":0,"scalar_components_checked":0,
  "nonzero_midpoint_error_components":0,"subnormal_add_outputs":0,"zero_add_outputs":0,
  "overflow_components_rejected":0,"certified_midpoint_away":0,"near_eps_rejected":0}
 max_ratio=Fraction(0); max_actual=Fraction(0); start=time.perf_counter()
 for _ in range(N):
  exps=[rng.randint(-145,125) for _ in range(6)]
  mans=[rng.uniform(-1.999,1.999) for _ in range(6)]
  vals=[f32(m*(2.**e)) for m,e in zip(mans,exps)]
  if not all(math.isfinite(v) for v in vals): continue
  a,b=vals[:3],vals[3:]
  try: sums,mid,bound=midpoint_l1_error_bound(a,b)
  except ValueError:
   counts["overflow_components_rejected"]+=1; continue
  actual=exact_midpoint_error_l1(a,b,mid); assert actual<=bound
  counts["random_vector_fixtures"]+=1; counts["scalar_components_checked"]+=3
  if actual:
   counts["nonzero_midpoint_error_components"]+=sum((q32(x)+q32(y))/2!=q32(m) for x,y,m in zip(a,b,mid))
  for s in sums:
   if s==0.: counts["zero_add_outputs"]+=1
   elif abs(s)<2.**-126: counts["subnormal_add_outputs"]+=1
  if bound: max_ratio=max(max_ratio,actual/bound)
  max_actual=max(max_actual,actual)
 directed=0; directed_overflow=0
 for bits in range(1,0x7F800000,7919):
  x=from_bits(bits)
  if not math.isfinite(x): continue
  for y in (x,-x,f32(math.nextafter(x,math.inf)),f32(math.nextafter(x,-math.inf))):
   if not math.isfinite(y): continue
   try: s,m=add_scale_component(x,y)
   except ValueError: directed_overflow+=1; continue
   assert abs(q32(m)-(q32(x)+q32(y))/2)<=component_error_bound_from_sum(s)
   directed+=1
 a=(0.,f32(1000.),0.); b=(0.,f32(0.0001),0.)
 sums,mid,delta=midpoint_l1_error_bound(a,b)
 d=f32(2.**-12); extent=f32(4096.); my=mid[1]
 s1=((0.,f32(my-extent),d),(0.,f32(my+extent),d))
 s2=((0.,f32(my+d),-extent),(0.,f32(my+d),extent))
 d1=point_segment_distance_sq(mid,*s1); d2=point_segment_distance_sq(mid,*s2)
 assert d1==d2 and d1>(q32(1e-6)+delta)**2
 assert midpoint_away_certificate_exact(a,b,s1) and midpoint_away_certificate_exact(a,b,s2)
 counts["certified_midpoint_away"]=2; counts["near_eps_rejected"]=1
 exact_mid=exact_midpoint(a,b); eps2=q32(1e-6)**2; outcomes=[]
 for seg in (s1,s2):
  ain=point_segment_distance_sq(a,*seg)<=eps2
  bin_=point_segment_distance_sq(b,*seg)<=eps2
  midin=point_segment_distance_sq(mid,*seg)<=eps2
  outcomes.append(5 if ain and bin_ else (17 if (not midin and q32(a[0])==0 and q32(b[0])==0) else -1))
 assert outcomes==[17,17]
 tie={"a":a,"b":b,"rounded_midpoint":mid,"exact_midpoint":[str(x) for x in exact_mid],
  "midpoint_l1_error":float(exact_midpoint_error_l1(a,b,mid)),"l1_bound":float(delta),
  "segment_distance_sq_at_rounded_midpoint":str(d1),"equal_tie":d1==d2,
  "segment_birth_ids":[5,9],"branch_outcomes":outcomes}
 scale=[]
 for m in (0.1,0.5,1,2,4,8,16,32,100,1000):
  r=f32(2*m); bound=3*component_error_bound_from_sum(r)
  scale.append({"max_abs_endpoint_coordinate_all_axes_BU":m,"three_axis_l1_bound_BU":float(bound),
                "below_eps":bound<q32(1e-6)})
 through=((0.,f32(my-extent),0.),(0.,f32(my+extent),0.))
 assert not midpoint_away_certificate_exact(a,b,through)
 return {"schema":"d08-midpoint-rounding-bound-v1",
  "environment":{"python":sys.version.split()[0],"platform":sys.platform,"seed":SEED},
  "operation_model":"binary32 round-to-nearest ADD then SCALE(0.5); gradual underflow; no fused operation",
  "bound":"per component: u*abs(rounded_sum)+2^-126; vector displacement bounded by L1 sum",
  "constants":{"u":"2^-24","eta":"2^-149","min_normal":"2^-126","eps":"1e-6"},
  "counts":counts,"tie_fixture":tie,"scale_sensitivity":scale,
  "coordinate_thresholds_BU":{"one_axis_only":float(q32(1e-6)/(2*U32)),
   "same_max_coordinate_on_three_axes":float(q32(1e-6)/(6*U32))},
  "directed_scalar_pairs":directed,"directed_overflow_pairs_rejected":directed_overflow,
  "max_actual_l1_error_fraction":str(max_actual),"max_actual_over_bound_fraction":str(max_ratio),
  "max_actual_over_bound_decimal":float(max_ratio),"elapsed_seconds":time.perf_counter()-start,
  "scope_limits":["Host IEEE binary32 model only; Blender VectorMath not executed",
   "Bound covers ADD->SCALE midpoint only, not on_ancestor projection/residual",
   "Does not model Sample Nearest tie-breaking or Boolean output",
   "Not a production-safe GN tie guard; no product change proposed"]}

if __name__=="__main__": print(json.dumps(run(),indent=2,sort_keys=True))

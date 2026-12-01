import math,random,struct,unittest
from fractions import Fraction
from research.d08_midpoint_rounding_bound import (
 ETA32,MIN_NORMAL32,U32,add_scale_component,component_error_bound_from_sum,
 exact_midpoint_error_l1,f32,midpoint_l1_error_bound,q32,
 point_segment_distance_sq,midpoint_away_certificate_exact)

def from_bits(bits): return struct.unpack("<f",struct.pack("<I",bits))[0]
MAX_FINITE=from_bits(0x7F7FFFFF)

class MidpointRoundingBoundTests(unittest.TestCase):
 def test_zero_and_subnormal_cancellation_is_bounded(self):
  eta=float(ETA32)
  for a,b in ((eta,0.),(eta,eta),(eta,-eta),(3*eta,-2*eta),
              (from_bits(0x00800001),-from_bits(0x00800000))):
   s,m=add_scale_component(a,b)
   self.assertLessEqual(abs(q32(m)-(q32(a)+q32(b))/2),component_error_bound_from_sum(s))
 def test_midpoint_component_bound_covers_normal_rounding(self):
  for a,b in ((1.,1.),(1.,2.**-23),(12345.25,12345.5),(-12345.25,-12345.5),
              (2.**80,2.**80),(2.**-100,2.**-100),(MAX_FINITE,-MAX_FINITE)):
   s,m=add_scale_component(a,b)
   self.assertLessEqual(abs(q32(m)-(q32(a)+q32(b))/2),component_error_bound_from_sum(s))
 def test_graph_friendly_bound_dominates_tighter_analytic_bound(self):
  for value in (0.,float(ETA32),2.**-126,1.,-1.,2.**100,MAX_FINITE):
   r=q32(value); tight=U32*abs(r)/(2*(1-U32))+ETA32
   self.assertGreaterEqual(component_error_bound_from_sum(value),tight)
  self.assertEqual(MIN_NORMAL32,Fraction(1,1<<126))
 def test_l1_bound_encloses_vector_error(self):
  a=(12345.25,-0.12500001,2.**-140); b=(12345.5,-0.12499999,2.**-140)
  _,m,bound=midpoint_l1_error_bound(a,b)
  self.assertLessEqual(exact_midpoint_error_l1(a,b,m),bound)
 def test_bound_is_fail_closed_for_overflow(self):
  with self.assertRaises(ValueError): add_scale_component(MAX_FINITE,MAX_FINITE)
 def test_distance_lipschitz_pre_gate_rejects_near_eps(self):
  a=(0.,0.,0.); b=(0.,1.,0.); s=((0.,0.,0.),(0.,1.,0.))
  self.assertFalse(midpoint_away_certificate_exact(a,b,s))
 def test_distance_lipschitz_pre_gate_accepts_well_separated_segment(self):
  a=(0.,0.,0.); b=(0.,1.,0.); s=((-1.,0.,0.0001),(1.,0.,0.0001))
  self.assertTrue(midpoint_away_certificate_exact(a,b,s))
 def test_exact_point_segment_oracle_degenerate_and_clamped(self):
  p=(1.,2.,3.)
  self.assertEqual(point_segment_distance_sq(p,p,p),Fraction(0))
  self.assertEqual(point_segment_distance_sq(p,(0,0,0),(0,0,0)),Fraction(14))
  self.assertEqual(point_segment_distance_sq((2,0,0),(0,0,0),(1,0,0)),Fraction(1))
 def test_midpoint_error_bound_dominates_exact_error_for_seeded_pairs(self):
  rng=random.Random(2026120101); checked=0
  for _ in range(20000):
   exps=[rng.randint(-140,120) for _ in range(6)]
   mans=[rng.uniform(-1.999,1.999) for _ in range(6)]
   vals=[f32(m*(2.**e)) for m,e in zip(mans,exps)]
   if not all(math.isfinite(x) for x in vals): continue
   a,b=vals[:3],vals[3:]
   try: _,mid,bound=midpoint_l1_error_bound(a,b); actual=exact_midpoint_error_l1(a,b,mid)
   except ValueError: continue
   self.assertLessEqual(actual,bound); checked+=1
  self.assertGreaterEqual(checked,19900)
 def test_exact_midpoint_tie_invariance_under_bound(self):
  a=(0.,f32(1000.),0.); b=(0.,f32(0.0001),0.)
  _,mid,delta=midpoint_l1_error_bound(a,b)
  self.assertGreater(exact_midpoint_error_l1(a,b,mid),Fraction(0))
  d=f32(2.**-12); my=mid[1]; extent=f32(4096.)
  s1=((0.,f32(my-extent),d),(0.,f32(my+extent),d))
  s2=((0.,f32(my+d),-extent),(0.,f32(my+d),extent))
  dm1=point_segment_distance_sq(mid,*s1); dm2=point_segment_distance_sq(mid,*s2)
  self.assertEqual(dm1,dm2); self.assertGreater(dm1,(q32(1e-6)+delta)**2)
  exact=tuple((q32(x)+q32(y))/2 for x,y in zip(a,b)); eps2=q32(1e-6)**2
  outcomes=[]
  for seg in (s1,s2):
   self.assertGreater(point_segment_distance_sq(exact,*seg),eps2)
   self.assertTrue(midpoint_away_certificate_exact(a,b,seg))
   ain=point_segment_distance_sq(a,*seg)<=eps2
   bin_=point_segment_distance_sq(b,*seg)<=eps2
   midin=point_segment_distance_sq(mid,*seg)<=eps2
   fresh=(not midin) and q32(a[0])==0 and q32(b[0])==0
   outcomes.append(5 if ain and bin_ else (17 if fresh else -1))
  self.assertEqual(outcomes,[17,17])

if __name__=="__main__": unittest.main(verbosity=2)

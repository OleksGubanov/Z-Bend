import math, random, struct, unittest
from fractions import Fraction
from d08_dyadic_exact_oracle import EPS32, f32, exact_segment_within_eps, interval_filter, hybrid_segment_within_eps, _add_bounds, _mul_bounds, _div_bounds


def next32(x, up=True):
    bits=struct.unpack('!I',struct.pack('!f',x))[0]
    bits = bits+1 if ((x>0)==up) else bits-1
    return struct.unpack('!f',struct.pack('!I',bits))[0]


def fraction_oracle(p,a,b,eps=EPS32):
    P=list(map(lambda x:Fraction(f32(x)),p)); A=list(map(lambda x:Fraction(f32(x)),a)); B=list(map(lambda x:Fraction(f32(x)),b)); E=Fraction(f32(eps))
    u=[P[i]-A[i] for i in range(3)]; v=[B[i]-A[i] for i in range(3)]; vv=sum(x*x for x in v); dot=sum(u[i]*v[i] for i in range(3))
    if vv==0 or dot<=0: return sum(x*x for x in u)<=E*E
    if dot>=vv:
        w=[P[i]-B[i] for i in range(3)]; return sum(x*x for x in w)<=E*E
    c=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
    return sum(x*x for x in c)<=E*E*vv


class ExactOracleTests(unittest.TestCase):
    def test_degenerate_segment(self):
        self.assertTrue(exact_segment_within_eps((0,EPS32,0),(0,0,0),(0,0,0)))
        self.assertFalse(exact_segment_within_eps((0,2*EPS32,0),(0,0,0),(0,0,0)))
    def test_endpoint_a_neighbors(self):
        self.assertTrue(exact_segment_within_eps((0,next32(EPS32,False),0),(0,0,0),(1,0,0)))
        self.assertTrue(exact_segment_within_eps((0,EPS32,0),(0,0,0),(1,0,0)))
        self.assertFalse(exact_segment_within_eps((0,next32(EPS32,True),0),(0,0,0),(1,0,0)))
    def test_endpoint_b_neighbors(self):
        self.assertTrue(exact_segment_within_eps((1,next32(EPS32,False),0),(0,0,0),(1,0,0)))
        self.assertFalse(exact_segment_within_eps((1,next32(EPS32,True),0),(0,0,0),(1,0,0)))
    def test_interior_neighbors(self):
        self.assertTrue(exact_segment_within_eps((.5,next32(EPS32,False),0),(0,0,0),(1,0,0)))
        self.assertTrue(exact_segment_within_eps((.5,EPS32,0),(0,0,0),(1,0,0)))
        self.assertFalse(exact_segment_within_eps((.5,next32(EPS32,True),0),(0,0,0),(1,0,0)))
    def test_reverse_segment(self):
        p=(.37,EPS32*.7,-EPS32*.2); a=(-2.,0.,0.); b=(3.,0.,0.)
        self.assertEqual(exact_segment_within_eps(p,a,b),exact_segment_within_eps(p,b,a))
    def test_power_two_similarity(self):
        p=(.25,EPS32*.75,0.); a=(0.,0.,0.); b=(1.,0.,0.); base=exact_segment_within_eps(p,a,b)
        for e in (-20,-5,5,20):
            s=math.ldexp(1.,e); scale=lambda v:tuple(f32(x*s) for x in v)
            self.assertEqual(base,exact_segment_within_eps(scale(p),scale(a),scale(b),f32(EPS32*s)))
    def test_exact_translation(self):
        p=(.25,EPS32*.75,0.); a=(0.,0.,0.); b=(1.,0.,0.); sh=(1024.,-2048.,4096.)
        add=lambda v:tuple(f32(v[i]+sh[i]) for i in range(3))
        self.assertEqual(exact_segment_within_eps(p,a,b),exact_segment_within_eps(add(p),add(a),add(b)))
    def test_f32_quantization(self):
        p=(.5,EPS32*.5+1e-15,0.)
        self.assertEqual(exact_segment_within_eps(p,(0,0,0),(1,0,0)),exact_segment_within_eps(tuple(f32(x) for x in p),(0,0,0),(1,0,0)))
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError): exact_segment_within_eps((math.inf,0,0),(0,0,0),(1,0,0))
    def test_fraction_crosscheck_seeded(self):
        r=random.Random(20261201)
        for _ in range(10000):
            s=math.ldexp(1.,r.randint(-60,60)); a=tuple(f32(r.uniform(-2,2)*s) for _ in range(3)); b=tuple(f32(a[i]+r.uniform(-2,2)*s) for i in range(3)); p=tuple(f32(r.uniform(-2,2)*s) for _ in range(3))
            self.assertEqual(exact_segment_within_eps(p,a,b),fraction_oracle(p,a,b))

class IntervalTests(unittest.TestCase):
    def test_certified_inside(self): self.assertIs(interval_filter((.5,EPS32*.5,0),(0,0,0),(1,0,0)),True)
    def test_certified_outside(self): self.assertIs(interval_filter((.5,EPS32*2,0),(0,0,0),(1,0,0)),False)
    def test_hybrid_threshold_exact(self):
        p=(.5,EPS32,0); a=(0,0,0); b=(1,0,0)
        self.assertEqual(hybrid_segment_within_eps(p,a,b),exact_segment_within_eps(p,a,b))
    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError): interval_filter((math.inf,0,0),(0,0,0),(1,0,0))
    def test_directed_bounds_against_fraction(self):
        r=random.Random(991)
        for _ in range(5000):
            a=math.ldexp(r.uniform(-2,2),r.randint(-200,200)); b=math.ldexp(r.uniform(-2,2),r.randint(-200,200))
            lo,hi=_add_bounds(a,b); ex=Fraction(a)+Fraction(b); self.assertLessEqual(Fraction(lo),ex); self.assertGreaterEqual(Fraction(hi),ex)
            lo,hi=_mul_bounds(a,b); ex=Fraction(a)*Fraction(b); self.assertLessEqual(Fraction(lo),ex); self.assertGreaterEqual(Fraction(hi),ex)
            if b:
                lo,hi=_div_bounds(a,b); ex=Fraction(a)/Fraction(b); self.assertLessEqual(Fraction(lo),ex); self.assertGreaterEqual(Fraction(hi),ex)
    def test_filter_never_misclassifies_seeded_points(self):
        r=random.Random(20261201)
        for _ in range(10000):
            s=math.ldexp(1.,r.randint(-60,60)); a=tuple(f32(r.uniform(-2,2)*s) for _ in range(3)); b=tuple(f32(a[i]+r.uniform(-2,2)*s) for i in range(3)); p=tuple(f32(r.uniform(-2,2)*s) for _ in range(3))
            exact=exact_segment_within_eps(p,a,b); d=interval_filter(p,a,b)
            if d is not None: self.assertEqual(d,exact)
            self.assertEqual(hybrid_segment_within_eps(p,a,b),exact)

if __name__=='__main__': unittest.main(verbosity=2)

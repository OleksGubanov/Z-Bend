from __future__ import annotations
import math, random, unittest
from collections import defaultdict
from research.d08_seam_spatial_index import EPS, _OFFSETS, seam_adjacency_linear
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming
from research.d08_seam_bucket_order import seam_adjacency_bucket_sort
from research.d08_seam_bucket_single import (_ordered_candidates_single_fastpath, _ordered_candidates_direct_fastpath, seam_adjacency_bucket_single_fastpath, seam_adjacency_bucket_direct_fastpath)

def edge(a,b): return tuple(a),tuple(b)

class SingleBucketFastpathTests(unittest.TestCase):
    def assert_all_equal(self,left,right,eps=EPS):
        expected=seam_adjacency_linear(left,right,eps=eps)
        self.assertEqual(seam_adjacency_spatial_streaming(left,right,eps=eps),expected)
        self.assertEqual(seam_adjacency_bucket_sort(left,right,eps=eps),expected)
        self.assertEqual(seam_adjacency_bucket_single_fastpath(left,right,eps=eps),expected)
        self.assertEqual(seam_adjacency_bucket_direct_fastpath(left,right,eps=eps),expected)

    def test_01_randomized_exact_adjacency_against_linear_oracle(self):
        rng=random.Random(0x51A61E)
        eps_values=(EPS,1e-12,1e-4,0.0,-EPS,float('nan'),float('inf'),1e-320)
        for case in range(20000):
            count=rng.randrange(0,26); eps=eps_values[case%len(eps_values)]; scale=10.0**rng.randint(-12,12)
            left=[]; right=[]
            for _ in range(count):
                a=tuple(scale*rng.uniform(-2,2) for _ in range(3)); b=tuple(scale*rng.uniform(-2,2) for _ in range(3))
                left.append(edge(a,b)); mode=rng.randrange(7)
                if mode==0: candidate=edge(a,b)
                elif mode==1: candidate=edge(b,a)
                elif mode in (2,3) and math.isfinite(eps) and eps>0:
                    aa=tuple(a[k]+rng.uniform(-0.3,0.3)*eps for k in range(3)); bb=tuple(b[k]+rng.uniform(-0.3,0.3)*eps for k in range(3)); candidate=edge(aa,bb)
                elif mode==4: candidate=edge(a,b)
                else:
                    aa=tuple(scale*rng.uniform(-2,2) for _ in range(3)); bb=tuple(scale*rng.uniform(-2,2) for _ in range(3)); candidate=edge(aa,bb)
                right.append(candidate)
            rng.shuffle(right); self.assert_all_equal(left,right,eps)

    def test_02_zero_one_and_multiple_bucket_paths(self):
        base=(0,0,0); buckets=defaultdict(list)
        self.assertEqual(_ordered_candidates_single_fastpath(base,buckets),())
        one=[3,5,8]; buckets[(0,0,0)]=one
        result=_ordered_candidates_single_fastpath(base,buckets)
        self.assertIs(result,one); self.assertEqual(result,[3,5,8])
        self.assertIs(_ordered_candidates_direct_fastpath(base,buckets),one)
        buckets[(1,0,0)]=[0,2]; buckets[(0,1,0)]=[4]
        result=_ordered_candidates_single_fastpath(base,buckets)
        self.assertEqual(result,[0,2,3,4,5,8])
        self.assertEqual(_ordered_candidates_direct_fastpath(base,buckets),[0,2,3,4,5,8])
        self.assertEqual(one,[3,5,8]); self.assertEqual(buckets[(1,0,0)],[0,2]); self.assertEqual(buckets[(0,1,0)],[4])

    def test_03_single_bucket_return_is_read_only(self):
        left=[edge((0,0,0),(0,1,0))]; right=[edge((0,0,0),(0,1,0))]
        first=seam_adjacency_bucket_single_fastpath(left,right)
        for _ in range(5): self.assertEqual(seam_adjacency_bucket_single_fastpath(left,right),first)
        self.assertEqual(right,[edge((0,0,0),(0,1,0))])
        self.assertEqual(seam_adjacency_bucket_direct_fastpath(left,right),first)

    def test_04_island_cut_matrix_is_independent(self):
        rng=random.Random(0x1A51A)
        for islands in (1,4,8,16):
            for cuts in (1,4,8,12,24):
                count=max(8,cuts*4); left_islands=[]; right_islands=[]
                for island in range(islands):
                    left=[]; right=[]; base_y=island*4.0
                    for index in range(count):
                        y=base_y+index*0.02; z=(index%7)*0.003; a=(0.0,y,z); b=(0.0,y+0.006,0.5+(index%5)*0.004)
                        left.append(edge(a,b)); jitter=lambda:rng.uniform(-0.2*EPS,0.2*EPS)
                        aa=tuple(a[k]+jitter() for k in range(3)); bb=tuple(b[k]+jitter() for k in range(3)); right.append(edge(bb,aa) if index%2 else edge(aa,bb))
                    rng.shuffle(right); left_islands.append(left); right_islands.append(right)
                for left,right in zip(left_islands,right_islands): self.assert_all_equal(left,right)

    def test_05_eps_axis_and_negative_cell_boundaries(self):
        offsets=(-EPS,math.nextafter(-EPS,-math.inf),0.0,EPS,math.nextafter(EPS,math.inf))
        for dx in offsets:
            for dy in offsets:
                left=[edge((0,0,0),(1,1,1))]; right=[edge((dx,dy,0),(1+dx,1+dy,1))]; self.assert_all_equal(left,right)
        for x in (-4*EPS,-2*EPS,-EPS,-0.0,0.0,EPS,2*EPS,4*EPS):
            e=edge((x,0,0),(x,1,0)); self.assert_all_equal([e],[e])

    def test_06_unsafe_and_nonfinite_fallback(self):
        base=[edge((0,0,0),(0,1,0))]
        for eps in (0.0,-EPS,float('nan'),float('inf'),1e-320): self.assert_all_equal(base,base,eps)
        for value in (float('nan'),float('inf'),-float('inf'),1e300):
            unsafe=[edge((value,0,0),(value,1,0))]; self.assert_all_equal(unsafe,unsafe,EPS)

    def test_07_empty_and_mismatched_inputs(self):
        self.assertEqual(seam_adjacency_bucket_single_fastpath([],[]),[])
        self.assertEqual(seam_adjacency_bucket_direct_fastpath([],[]),[])
        one=[edge((0,0,0),(0,1,0))]; self.assertIsNone(seam_adjacency_bucket_single_fastpath(one,[]))
        self.assertIsNone(seam_adjacency_bucket_direct_fastpath(one,[]))

    def test_08_dense_same_midpoint_cell(self):
        left=[]; right=[]
        for i in range(192):
            angle=(i+0.25)*(2.0*math.pi/192)
            a=(0.5*math.cos(angle),0.5*math.sin(angle),0.0); b=(-a[0],-a[1],0.0)
            left.append(edge(a,b)); right.append(edge(b,a) if i%2 else edge(a,b))
        random.Random(911).shuffle(right); self.assert_all_equal(left,right)

    def test_09_deterministic_repeated_calls(self):
        left=[edge((0,i*0.01,0),(0,i*0.01+0.002,1)) for i in range(100)]; right=list(reversed(left))
        first=seam_adjacency_bucket_single_fastpath(left,right)
        for _ in range(5): self.assertEqual(seam_adjacency_bucket_single_fastpath(left,right),first)

if __name__=='__main__': unittest.main(verbosity=2)

from __future__ import annotations
import itertools, random, unittest
from math import sqrt
from research.d08_seam_certificate import has_unique_perfect_matching, unique_seam_bijection_linear

def brute_unique(adjacency):
    n=len(adjacency)
    if any(not row for row in adjacency): return n==0
    count=0
    for p in itertools.permutations(range(n)):
        if all(p[i] in adjacency[i] for i in range(n)):
            count+=1
            if count>1: return False
    return count==1

class CertificateTests(unittest.TestCase):
    def test_empty_and_forced_graphs(self):
        self.assertTrue(has_unique_perfect_matching([]))
        self.assertTrue(has_unique_perfect_matching([[0]]))
        self.assertTrue(has_unique_perfect_matching([[0,1],[1]]))
        self.assertFalse(has_unique_perfect_matching([[0],[0]]))
        self.assertFalse(has_unique_perfect_matching([[0,1],[0,1]]))
        self.assertFalse(has_unique_perfect_matching([[0],[]]))
    def test_duplicate_adjacency_ids_are_ignored(self):
        self.assertTrue(has_unique_perfect_matching([[0,0,1],[1,1]]))
        self.assertFalse(has_unique_perfect_matching([[0,1,0],[0,1]]))
    def test_invalid_right_id_raises(self):
        with self.assertRaises(ValueError): has_unique_perfect_matching([[1]])
        with self.assertRaises(ValueError): has_unique_perfect_matching([[-1]])
    def test_random_graphs_against_independent_permutation_oracle(self):
        rng=random.Random(0xD08C37); cases=0
        for n in range(1,7):
            for _ in range(240):
                rows=[]
                for _left in range(n):
                    row=[j for j in range(n) if rng.random()<0.43]
                    if row and rng.random()<0.15: row.append(rng.choice(row))
                    rows.append(row)
                self.assertEqual(has_unique_perfect_matching(rows),brute_unique(rows),msg=(n,rows))
                cases+=1
        self.assertEqual(cases,1440)
    def test_product_two_way_membership_counterexample(self):
        A=((0.,0.,0.),(1.,0.,0.)); B=((0.,1.,0.),(1.,1.,0.)); eps=1e-6
        def dist(p,q): return sqrt(sum((p[k]-q[k])**2 for k in range(3)))
        def match(a,b):
            return ((dist(a[0],b[0])<=eps and dist(a[1],b[1])<=eps) or
                    (dist(a[0],b[1])<=eps and dist(a[1],b[0])<=eps))
        left=[A,A,B]; right=[A,B,B]
        two_way=(len(left)==len(right) and all(any(match(a,b) for b in right) for a in left)
                 and all(any(match(b,a) for a in left) for b in right))
        adjacency=[[j for j,b in enumerate(right) if match(a,b)] for a in left]
        self.assertTrue(two_way)
        self.assertEqual(adjacency,[[0],[0],[1,2]])
        self.assertFalse(has_unique_perfect_matching(adjacency))
        self.assertFalse(brute_unique(adjacency))
        self.assertFalse(unique_seam_bijection_linear(left,right,eps=eps))

if __name__=='__main__': unittest.main(verbosity=2)

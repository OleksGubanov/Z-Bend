"""Host numerical broad-phase proof checks; not native Blender certification."""
import random
import struct
import math
import unittest

def f(x):
    return struct.unpack("f",struct.pack("f",x))[0]
EPS=f(1e-5)

def dist(a,b):
    ds=[f(x-y) for x,y in zip(a,b)]
    return f(math.sqrt(f(f(f(ds[0]*ds[0])+f(ds[1]*ds[1]))+f(ds[2]*ds[2]))))

def key(a):
    return min(p[0] for p in a)

def bounds(xs,q):
    out=[]
    for upper in (False,True):
        lo=0;hi=len(xs)
        rounds=math.ceil(math.log2(max(1,len(xs))))+1
        for _ in range(rounds):
            if lo==hi:continue
            mid=(lo+hi)//2
            dx=f(xs[mid]-q)
            before=dx<=f(2*EPS) if upper else dx<f(-2*EPS)
            if before:lo=mid+1
            else:hi=mid
        assert lo==hi
        out.append(lo)
    return out

def hits(a,af,b,bf):
    return [s for s in range(4) if all(dist(a[j],b[(s-j)%4])<=EPS and
                         dist(af[j],bf[(s-j)%4])<=EPS for j in range(4))]

class IndexContract(unittest.TestCase):
    def test_float32_broadphase_inclusion(self):
        r=random.Random(53)
        for scale in (1e-8,1e-4,1.,1000.,1e8):
            for _ in range(80):
                a=[tuple(f(r.uniform(-scale,scale)) for _ in range(3)) for _ in range(4)]
                s=r.randrange(4)
                b=[tuple(f(x+r.uniform(-EPS,EPS)) for x in a[(s-j)%4]) for j in range(4)]
                k=key(b);q=key(a)
                if hits(a,a,b,b):
                    self.assertLessEqual(abs(f(k-q)),f(2*EPS))
                    xs=sorted([k]+[f(r.uniform(-scale,scale)) for _ in range(31)])
                    lo,hi=bounds(xs,q)
                    self.assertIn(k,xs[lo:hi])
    def test_all_duplicate_and_reversal_hits(self):
        r=random.Random(20)
        for count in (0,1,2,3,7,8,9,16,33):
            rows=[]
            for i in range(count):
                x=f((i%3)*1e-6)
                a=[(x,0.,0.),(x,1.,0.),(x,1.,1.),(x,0.,1.)]
                s=r.randrange(4);b=[a[(s-j)%4] for j in range(4)]
                # Same source keys; some final cycles do not match.
                bf=b if i%4 else [(x,2.,0.)]*4
                rows.append((i,b,bf))
            sorted_rows=sorted(rows,key=lambda row:key(row[1]))
            xs=[key(row[1]) for row in sorted_rows]
            for _,a,af in rows:
                old=[(j,s) for j,b,bf in rows for s in hits(a,af,b,bf)]
                lo,hi=bounds(xs,key(a))
                new=[(j,s) for j,b,bf in sorted_rows[lo:hi] for s in hits(a,af,b,bf)]
                self.assertEqual(sorted(old),sorted(new))
                self.assertEqual((len(old),max(old,default=(-1,-1))),(len(new),max(new,default=(-1,-1))))
    def test_empty_exact_boundaries(self):
        self.assertEqual(bounds([],0.),[0,0])
        q=f(1.)
        xs=[f(q+i*EPS) for i in range(-5,6)]
        lo,hi=bounds(xs,q)
        self.assertEqual(xs[lo:hi],[x for x in xs if abs(f(x-q))<=f(2*EPS)])
    def test_local_candidate_work_not_runtime_claim(self):
        xs=[f(i*.125) for i in range(256)]
        widths=[]
        for q in xs:
            lo,hi=bounds(xs,q)
            widths.append(hi-lo)
        self.assertEqual(max(widths),1)
        self.assertEqual(sum(widths),256)
        self.assertEqual(256*256,65536)

if __name__=="__main__":unittest.main()

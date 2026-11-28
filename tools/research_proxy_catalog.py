"""Host-only prototype search for uniquely triangulatable polygon proxies.

No bpy, no runtime use; exact integer planar geometry and Catalan orbits.
A finite catalogue is not a proof for arbitrary polygon size.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import random
import time

@lru_cache(None)
def triangulations(i,j):
    if j-i<2:return ((),)
    return tuple(a+b+((i,k,j),) for k in range(i+1,j)
                 for a in triangulations(i,k) for b in triangulations(k,j))

def signature(n,T):
    return min(tuple(sorted(tuple(sorted((sign*x+r)%n for x in t)) for t in T))
               for sign in (1,-1) for r in range(n))

def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def on(a,b,c):
    return orient(a,b,c)==0 and sum((c[i]-a[i])*(c[i]-b[i]) for i in range(2))<=0

def is_simple(P):
    n=len(P)
    if len(set(P))!=n or any(orient(P[i-1],P[i],P[(i+1)%n])==0 for i in range(n)):return False
    for i in range(n):
        a,b=P[i],P[(i+1)%n]
        for j in range(i+2,n):
            if i==0 and j==n-1:continue
            c,d=P[j],P[(j+1)%n]
            if ((orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0)
                or any(on(*t) for t in ((a,b,c),(a,b,d),(c,d,a),(c,d,b)))):return False
    return True

def unique_dp(P):
    """Exact capped count and constructive unique triangle set."""
    n=len(P);D={};T={}
    for i in range(n-1):D[i,i+1]=1;T[i,i+1]=()
    for span in range(2,n):
        for i in range(n-span):
            j=i+span;count=0;plan=None
            for k in range(i+1,j):
                if orient(P[i],P[k],P[j])<=0:continue
                q=D[i,k]*D[k,j]
                if not q:continue
                if q==1 and count==0:plan=T[i,k]+T[k,j]+((i,k,j),)
                count+=q
                if count>1:count=2;plan=None;break
            D[i,j]=count;T[i,j]=plan
    return T[0,n-1]

def run(max_n,budget):
    rows=[];grid=[(x,y) for x in range(16) for y in range(16)]
    for n in range(5,max_n+1):
        start=time.monotonic();rng=random.Random(536000+n)
        all_tri=triangulations(0,n-1);target={signature(n,t) for t in all_tri}
        found={};simple=0;unique=0
        for trial in range(1,budget+1):
            P=rng.sample(grid,n)
            if not is_simple(P):continue
            simple+=1
            if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(P,P[1:]+P[:1]))<0:P.reverse()
            t=unique_dp(P)
            if t is None:continue
            unique+=1;sig=signature(n,t)
            assert sig in target
            if sig not in found:
                # Independent exhaustive Catalan validation.
                exhaustive=[x for x in all_tri if all(orient(P[a],P[b],P[c])>0 for a,b,c in x)]
                assert exhaustive==[t]
                found[sig]=dict(proxy=P,triangles=t,canonical_signature=sig)
            if len(found)==len(target):break
        row=dict(n=n,catalan_plans=len(all_tri),target_orbits=len(target),found_orbits=len(found),attempts=trial,
                 simple=simple,unique=unique,proxies=list(found.values()))
        rows.append(row)
        print(n,len(found),len(target),trial,round(time.monotonic()-start,2),flush=True)
    return dict(kind="host_only_unique_proxy_search",seed_base=536000,budget_per_n=budget,rows=rows)

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--max-n",type=int,default=8);ap.add_argument("--budget",type=int,default=250000)
    ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    a.output.write_text(json.dumps(run(a.max_n,a.budget),indent=2)+"\n")

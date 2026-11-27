"""Host-only targeted LP witness search; every candidate checked exactly."""
import argparse,json,math,random,time
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from collections import Counter
from research_proxy_catalog import triangulations,signature,is_simple,unique_dp,orient

def options(n,T):
    e=Counter(tuple(sorted((a,b))) for t in T for a,b in zip(t,t[1:]+t[:1]))
    res=[]
    for d,c in e.items():
        if c!=2:continue
        a,b,c,d0=sorted(set(x for t in T if set(d)<=set(t) for x in t))
        res.append(((a,b,d0),(b,c,d0)) if d==(a,c) else ((a,b,c),(a,c,d0)))
    assert len(res)==n-3
    return res

def find(n,T,rng,budget=2500):
    O=options(n,T);T=tuple(tuple(sorted(t)) for t in T)
    for it in range(1,budget+1):
        x=rng.sample(range(n),n)
        def row(t):
            a,b,c=t;r=[0.]*n;r[a]=x[c]-x[b];r[b]=x[a]-x[c];r[c]=x[b]-x[a];return np.array(r)
        A=[-row(t) for t in T]+[row(rng.choice(o)) for o in O]
        # Maximize common strict orientation margin given bounded y;
        # verify exact after rounding, not LP floating result alone.
        M=np.column_stack((np.array(A),np.ones(len(A))))
        cost=[0.]*n+[-1.]
        sol=linprog(cost,A_ub=M,b_ub=np.zeros(len(A)),bounds=[(-float(n),float(n))]*n+[(0.,None)],method="highs")
        if not sol.success or sol.x[-1]<.01:continue
        P=[(int(x[j])*1000,round(sol.x[j]*1000)) for j in range(n)]
        # Drop exact gcd to keep native proxy coordinates modest.
        g=math.gcd(*(abs(v) for p in P for v in p)) or 1
        P=[(a//g,b//g) for a,b in P]
        if not is_simple(P):continue
        p=unique_dp(P)
        if p is None or tuple(sorted(p))!=tuple(sorted(T)):continue
        valid=[t for t in triangulations(0,n-1) if all(orient(P[a],P[b],P[c])>0 for a,b,c in t)]
        assert len(valid)==1 and tuple(sorted(valid[0]))==tuple(sorted(T))
        return dict(proxy=P,triangles=p,canonical_signature=signature(n,p),targeted_attempt=it),it
    return None,budget

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--input",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    data=json.loads(args.input.read_text())
    for row in data["rows"]:
        n=row["n"];entries={tuple(tuple(t) for t in r["canonical_signature"]):r for r in row["proxies"]}
        target={signature(n,t) for t in triangulations(0,n-1)}
        missing=sorted(target-set(entries));rng=random.Random(537000+n)
        for i,t in enumerate(missing):
            start=time.monotonic();p,it=find(n,t,rng,2000)
            print(n,i+1,len(missing),bool(p),it,round(time.monotonic()-start,2),flush=True)
            if p:entries[t]=p
        row["proxies"]=list(entries.values());row["found_orbits"]=len(entries)
    data["targeted_method"]="fixed integer X permutation, strict target triangle orientation and one invalid alternate triangle per internal diagonal, LP max margin; exact independent checks"
    args.output.write_text(json.dumps(data,indent=2)+"\n")

"""Research-only root coverage study for continuous Mapping. Exact symbolic coefficient generation
and outward-rounded binary32 interval subdivision, not GN/product implementation."""
from mapping_domain_oracle import *
from math import comb
import numpy as np
from time import perf_counter

D=np.float32
def qrat(x):return Q(int(x.numerator),int(x.denominator))
def local_coeffs(P,a,b):
    # P(q), q=a+(b-a)t. Exact here, for independent coefficient source.
    # Degree <=4 observed for reduced field numerators/denominators; don't assume.
    power=[Q(0)]*(P.degree()+1)
    for (i,),c in P.terms():
        c=qrat(c)
        for j in range(i+1):
            power[j]+=c*comb(i,j)*a**(i-j)*(b-a)**j
    n=len(power)-1
    bern=[sum(power[j]*Q(comb(k,j),comb(n,j)) for j in range(k+1)) for k in range(n+1)]
    scale=max(map(abs,bern))
    if not scale:return None
    return tuple(v/scale for v in bern)
def down(x):return np.nextafter(np.asarray(x,dtype=D),D(-np.inf),dtype=D)
def up(x):return np.nextafter(np.asarray(x,dtype=D),D(np.inf),dtype=D)
def enc(v):
    r=np.asarray([float(x) for x in v],dtype=D)
    # Unconditionally outward one float32 step from nearest as a conservative enclosure.
    return down(r),up(r)
def split(l,h):
    ls=[l[0]];hs=[h[0]];rs=[l[-1]];rh=[h[-1]]
    # average of two represented float32 values evaluated in double, then
    # outward cast to float32: diagnostic implementation, NOT a promise GN nextafter.
    while len(l)>1:
        l=down((l[:-1].astype(float)+l[1:].astype(float))*.5)
        h=up((h[:-1].astype(float)+h[1:].astype(float))*.5)
        ls.append(l[0]);hs.append(h[0]);rs.append(l[-1]);rh.append(h[-1])
    return (np.array(ls),np.array(hs)),(np.array(rs[::-1]),np.array(rh[::-1]))
def rootboxes(bern,depth,budget=4096,early=True):
    if bern is None:return [(Q(0),Q(1))],0,False
    stack=[(0,1,0,*enc(bern))];out=[];work=0
    # index i represents [i/2^d,(i+1)/2^d], dyadic bounds exact.
    while stack:
        i,_,d,l,h=stack.pop();work+=1
        if np.all(l>0) or np.all(h<0):continue
        if d>=depth or (early and np.all(l<=0) and np.all(h>=0)):
            out.append((Q(i,2**d),Q(i+1,2**d)));continue
        if work>=budget:
            # Retain every unclassified box; budget is research diagnostic only, never silently drop roots.
            out.append((Q(i,2**d),Q(i+1,2**d)))
            out.extend((Q(j,2**e),Q(j+1,2**e))for j,_,e,_,_ in stack)
            stack.clear()
            return merge(out),work,True
        L,R=split(l,h)
        stack.append((2*i+1,1,d+1,*R));stack.append((2*i,1,d+1,*L))
    return merge(out),work,False
def merge(boxes):
    out=[]
    for a,b in sorted(boxes):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    return out
def exact_events(P,a,b):
    # SymPy exact roots of the ORIGINAL polynomial, then change coordinates.
    xs=[]
    for (l,r),mult in P.intervals(eps=SQ(1,10**22)):
        l,r=Q(l),Q(r)
        if r<a or l>b:continue
        xs.append((max(Q(0),(l-a)/(b-a)),min(Q(1),(r-a)/(b-a)),mult))
    return xs
def collect(n=240):
    rng=Random(20261127);cases=Counter();st=perf_counter();records={}
    for i in range(n):
        S=Q(rng.randint(4,40),4);T=Q(rng.randint(4,40),4);cap=min(S,T)-Q(1,50)
        fw=cap*Q(rng.randint(0,8),10);f0=fw*Q(rng.randint(0,10),10);f1=fw-f0
        qw=Q(rng.randint(-20,20),4);H=qw+T*Q(rng.randint(1,19),20)
        B0=Q(rng.randint(-12,20),4);B1=B0+Q(rng.randint(0,24),4)
        p=Q(rng.randint(-4,12),4);bias=Q(rng.randint(-4,4),4)
        b0=qw+f0 if i&1 else f0; s0=-1 if i&1 else 0
        b1=f1-qw if i&2 else f1; s1=1 if i&2 else 0
        l=Q(rng.randint(1,19),20)*S
        if i%3!=2:
            m=model(S,T,qw,f0,f1,B0,B1,H,l,p,bias);assert m
            sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
            keep=i%3==0
            w=wr if keep else Nb+(wr-Nb)*Q(rng.randrange(13),12)
            xn=al*(sf-w)
            xr=max(m0,min(sf-w-m1,be*(sf-w))) if A0 and A1 else sf-w if A0 else 0
            x=xr if keep else xn+(xr-xn)*Q(rng.randrange(13),12)
            if H<=qw+f0:l=H-qw
            elif H>=qw+T-f1:l=S+H-(qw+T)
            else:l=l-c+a*x+b*w
            assert 0<l<S
        F0=const(b0)+s0*q;F1=const(b1)+s1*q;L=q+F0;Rr=q+T-F1
        ev=[F0,F1,const(cap)-F0-F1,const(S)-F0-F1,const(T)-F0-F1]
        for xx in (q,q+T,L,Rr):
            for y in (B0,B1,H):ev.append(xx-y)
        bounds={H-T,H}
        for f in ev:
            v0,v1=val(f,0),val(f,1)
            if v0!=v1:
                root=-v0/(v1-v0)
                if H-T<root<H:bounds.add(root)
        bounds=sorted(bounds)
        for a,b in zip(bounds,bounds[1:]):
            mid=(a+b)/2;F0m=b0+s0*mid;F1m=b1+s1*mid
            if F0m<0 or F1m<0 or F0m+F1m>cap or S<=F0m+F1m or T<=F0m+F1m:continue
            cases['geometry_cells']+=1
            ps,cs=rect_rows(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,mid)
            fs=set(rf(f)for g,h in ps+cs for f in [*g,h])
            # Nonzero denominators have constant sign inside each geometry cell by construction.
            # Retain numerator roots; denominator roots included in diagnostic to check this.
            for f in fs:
                if not f:cases['zero_expr']+=1;continue
                num=Poly.from_dict(f.numer.to_dict(),z,domain=SQ)
                den=Poly.from_dict(f.denom.to_dict(),z,domain=SQ)
                if den.degree()>0:
                    rr=exact_events(den,a,b)
                    assert not any(u>0 and v<1 for u,v,m in rr),(a,b,f,rr)
                    cases['denominator_checks']+=1
                if num.degree()<=0:cases['constant_expr']+=1;continue
                num=num.monic()
                key=(num.as_expr(),a,b)
                cases['nonconstant_expr']+=1
                if key not in records:
                    bern=local_coeffs(num,a,b)
                    events=exact_events(num,a,b)
                    records[key]=(bern,events,num.degree())
        cases['cases']+=1
    print("collected",dict(cases),"polynomials",len(records),"secs",round(perf_counter()-st,2),flush=True)
    return records,cases

def restrict(bern,a,b):
    # Diagnostic interval blossom. All t are dyadic in [0,1].
    l,h=enc(bern);n=len(l)-1;left=[];right=[]
    for k in range(n+1):
        u,v=l.copy(),h.copy()
        for t in [float(a)]*(n-k)+[float(b)]*k:
            u=down((1-t)*u[:-1].astype(float)+t*u[1:].astype(float))
            v=up((1-t)*v[:-1].astype(float)+t*v[1:].astype(float))
        left.append(u[0]);right.append(v[0])
    return np.array(left),np.array(right)
def certificate(bern,a,b):
    # Opposite strict endpoint signs + same strict derivative sign prove one simple root.
    # Otherwise keep candidate; absence of proof never means absence of a root.
    l,h=restrict(bern,a,b)
    if (h[0]<0<l[-1] and np.all(l[1:]>h[:-1])) or (l[0]>0>h[-1] and np.all(h[1:]<l[:-1])):
        return True
    return False
def check(records,depth):
    c=Counter();worst=0.;worst_record=None;st=perf_counter()
    for k,(bern,ev,degree) in records.items():
        boxes,work,budget=rootboxes(bern,depth)
        c['polynomials']+=1;c['root_events']+=len(ev);c['multiplicity_gt1']+=sum(m>1 for _,_,m in ev)
        c['max_degree']=max(c['max_degree'],degree)
        c['subdivision_work']+=work;c['max_work']=max(c['max_work'],work)
        c['budget_hit']+=budget;c['boxes']+=len(boxes)
        c['no_reference_roots']+=not ev
        c['rootless_retained']+=bool(boxes) and not ev
        c['all_roots_covered']+=all(any(lo<=u and v<=hi for lo,hi in boxes) for u,v,_ in ev)
        c['missing_events']+=sum(not any(lo<=u and v<=hi for lo,hi in boxes) for u,v,_ in ev)
        c['multi_root_boxes']+=sum(sum(lo<=u and v<=hi for u,v,_ in ev)>1 for lo,hi in boxes)
        c['boxes_without_root']+=sum(not any(lo<=u and v<=hi for u,v,_ in ev) for lo,hi in boxes)
        for lo,hi in boxes:
            if certificate(bern,lo,hi):
                c['certified_unique_simple']+=1
                assert sum(lo<=u and v<=hi and m==1 for u,v,m in ev)==1
            else:c['uncertified_boxes']+=1
        if boxes:
            width=max(float(hi-lo)for lo,hi in boxes)
            if width>worst:worst=width;worst_record=(str(k),str(ev),str(boxes))
    print('depth',depth,dict(c),'max box width',worst,'worst',worst_record,'secs',round(perf_counter()-st,2),flush=True)
    return c

def stress():
    records={}
    # exact repeated roots, close roots, and positive minima with no real root.
    for j in (2,4,8,12,16,20,24):
        h=Q(1,2**j);a=Q(1,2)
        for k in (1,2,3,4):
            P=Poly((z-SQ(a+h))**k,z,domain=SQ)
            records[(P.as_expr(),Q(0),Q(1))]=(local_coeffs(P,Q(0),Q(1)),exact_events(P,Q(0),Q(1)),P.degree())
        P=Poly((z-SQ(a-h))*(z-SQ(a+h)),z,domain=SQ)
        records[(P.as_expr(),Q(0),Q(1))]=(local_coeffs(P,Q(0),Q(1)),exact_events(P,Q(0),Q(1)),P.degree())
        P=Poly((z-SQ(a))**2+SQ(h*h),z,domain=SQ)
        records[(P.as_expr(),Q(0),Q(1))]=(local_coeffs(P,Q(0),Q(1)),exact_events(P,Q(0),Q(1)),P.degree())
    print('STRESS',len(records),flush=True)
    for d in (12,16,20):check(records,d)
if __name__=='__main__':
    import sys
    records,_=collect(int(sys.argv[1]) if len(sys.argv)>1 else 800)
    for d in (12,16,20):check(records,d)
    stress()

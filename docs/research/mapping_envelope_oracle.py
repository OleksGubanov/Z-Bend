"""Independent exact-rational M04/M05 research oracle. No bpy or product code. Research floor eta is not an adopted product tolerance."""
from fractions import Fraction as Q
from random import Random
from itertools import combinations
from collections import Counter
from time import perf_counter

eta=Q(1,10000) # research only
def ov(a,b,c,d): return max(Q(0),min(b,d)-max(a,c))
def model(S,T,q,F0,F1,B0,B1,H,l,p,bias):
    L,R=q+F0,q+T-F1
    sf,tf=S-F0-F1,T-F0-F1
    if F0<0 or F1<0 or F0+F1>max(min(S,T)-Q(1,50),0) or sf<=0 or tf<=0:return None
    A0=max(Q(0),min(R,B0)-L); Ab=ov(L,R,B0,B1); A1=max(Q(0),R-max(L,B1))
    E=ov(q,q+T,B0,B1)-Ab
    N0,Nb,N1=[sf*a/tf for a in [A0,Ab,A1]]
    m0,mb,m1=[eta*n for n in [N0,Nb,N1]]
    wref=0 if not Ab else sf if not A0+A1 else min(sf-m0-m1,max(mb,Nb+p*(Nb+E)))
    alpha=A0/(A0+A1) if A0+A1 else Q(0)
    beta=alpha*(1-bias) if bias>=0 else alpha-(1-alpha)*bias
    if H<=L: a=b=0;c=l-(H-q)
    elif H>=R: a=b=0;c=l-(S+H-(q+T))
    else:
        h=[max(Q(0),min(H,B0)-L),ov(L,H,B0,B1),max(Q(0),H-max(L,B1))]
        r0,rb,r1=[hh/aa if aa else Q(0) for hh,aa in zip(h,[A0,Ab,A1])]
        a,b,c=r0-r1,rb-r1,l-F0-r1*sf
    return sf,(A0,Ab,A1),(N0,Nb,N1),(m0,mb,m1),wref,alpha,beta,a,b,c

def envelope(m):
    sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
    lo,hi=sorted([Nb,wr])
    def xs(w):
        if not A0:return Q(0),Q(0)
        if not A1:return sf-w,sf-w
        return al*(sf-w),max(m0,min(sf-w-m1,be*(sf-w)))
    wl=[lo,hi]
    if A0 and A1:
        if be>al and be<1: w=sf-m1/(1-be)
        elif be<al and be>0: w=sf-m0/be
        else:w=None
        if w is not None and lo<w<hi:wl.append(w)
    values=[a*x+b*w-c for w in wl for x in xs(w)]
    exact=a*xs(wr)[1]+b*wr-c
    return exact==0, min(values)<=0<=max(values), min(values),max(values),len(set(wl))

# Independent full polygon vertices (anchor not included: range of affine functional)
def polygon(m):
    sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
    # x,w; all inequalities A*x+B*w<=C
    lo,hi=sorted([Nb,wr])
    planes=[(0,-1,-lo),(0,1,hi),(-1,0,-m0),(1,1,sf-m1)]
    if not A0:planes += [(1,0,0)]
    if not A1:planes += [(-1,-1,-sf)]
    if A0 and A1:
        s0,s1=sorted([al,be])
        planes += [(-1,-s0,-s0*sf),(1,s1,s1*sf)]
    def vertices(planes):
        out=[]
        for (a0,b0,c0),(a1,b1,c1) in combinations(planes,2):
            d=a0*b1-b0*a1
            if not d:continue
            x,w=Q(c0*b1-b0*c1,d),Q(a0*c1-c0*a1,d)
            if all(aa*x+bb*w<=cc for aa,bb,cc in planes):out.append((x,w))
        return out
    v=vertices(planes)
    assert v,(m,planes)
    res=[a*x+b*w-c for x,w in v]
    v2=vertices(planes+[(0,1,wr),(0,-1,-wr)])
    assert v2
    # Preserved requested bias corresponds to closest allowable x to raw beta*remainder.
    target=(sf-wr)*be
    x=min((x for x,w in v2),key=lambda x:abs(x-target))
    return a*x+b*wr==c,min(res)<=0<=max(res),min(res),max(res)

def test_fixed():
    rng=Random(20261126);counts=Counter(); start=perf_counter()
    # generate broad class masks + extremes, protected/external and interior anchors
    for i in range(10000):
        S=Q(rng.randint(1,80),8); T=Q(rng.randint(1,80),8);q=Q(rng.randint(-80,80),8)
        cap=max(min(S,T)-Q(1,50),0)
        F0=cap*Q(rng.randrange(11),10);F1=(cap-F0)*Q(rng.randrange(11),10)
        L,R=q+F0,q+T-F1;tf=R-L
        rel=[(-2,-1),(2,3),(-1,2),(-1,Q(1,2)),(Q(1,2),2),(Q(1,4),Q(3,4)),(-1,0),(1,2),(Q(1,2),Q(1,2))][i%9]
        B0,B1=[L+t*tf for t in rel]
        H=q+T*Q(rng.randint(-4,20),16)
        p=Q(rng.randint(-4,16),4);bias=Q(rng.randint(-8,8),8)
        l=S*Q(rng.randint(-4,20),16)
        m=model(S,T,q,F0,F1,B0,B1,H,l,p,bias);assert m
        # half anchor exactly from a randomly interpolated valid width and share, not from endpoint oracle.
        if i%2==0:
            sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
            w=Nb+(wr-Nb)*Q(rng.randint(0,12),12)
            x0=al*(sf-w)
            x1=max(m0,min(sf-w-m1,be*(sf-w))) if A0 and A1 else sf-w if A0 else 0
            x=x0+(x1-x0)*Q(rng.randint(0,12),12)
            if i%10==0:w=wr;x=max(m0,min(sf-w-m1,be*(sf-w))) if A0 and A1 else sf-w if A0 else 0
            if H<=L:l=H-q
            elif H>=R:l=S+H-(q+T)
            else:l=F0+(l-F0-c)+a*x+b*w
            m=model(S,T,q,F0,F1,B0,B1,H,l,p,bias)
        e=envelope(m); o=polygon(m)
        assert e[:4]==o,(i,m,e,o)
        if i%2==0:assert e[1]
        counts['trials']+=1;counts['preserved']+=e[0];counts['feasible']+=e[1];counts['kink']+=e[4]==3
        counts['mask '+''.join(str(int(v>0))for v in m[1])]+=1
    print(dict(counts),'secs',perf_counter()-start,flush=True)
if __name__=='__main__':test_fixed()

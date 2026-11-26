"""Exact algebraic reference for continuous placement domains, not a GN or product implementation. Requires SymPy 1.14.0; optional CLI trial count. Quantization sample uses first 240 trials only."""
from mapping_envelope_oracle import *
from sympy.polys.fields import field
from sympy import QQ as SQ, Poly, symbols
from sympy.polys.polytools import intervals
import struct
quant=Counter()
examples=[]
def f32(x):return Q(struct.unpack("f",struct.pack("f",float(x)))[0])
R,q=field('q',SQ); z=symbols('z')
def rf(f):return R(f)
def val(f,x):
    f=rf(f)
    # field numerator denominator polynomials
    n=f.numer.evaluate(R.ring.gens[0],SQ(x));d=f.denom.evaluate(R.ring.gens[0],SQ(x))
    return Q(int(n.numerator),int(n.denominator))/Q(int(d.numerator),int(d.denominator))
def poly(f):
    f=rf(f)
    # sign-preserving expression, sign(f)=sign(num*den); cancel common factors first (field)
    # use numerator alone if denominator sign guaranteed positive throughout cell? sign num*den universal.
    return Poly.from_dict((f.numer*f.denom).to_dict(),z,domain=SQ)
def const(x):return R(x)
def choice(a,b,i,cmp):return a if cmp(val(a,i),val(b,i)) else b
def mn(a,b,i):return choice(a,b,i,lambda a,b:a<=b)
def mx(a,b,i):return choice(a,b,i,lambda a,b:a>=b)
zero=const(0);one=const(1)
def ovf(a,b,c,d,i):return mx(zero,mn(b,d,i)-mx(a,c,i),i)
def rect_rows(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,mid):
    S,T,B0,B1,H,l,p,bias=map(const,(S,T,B0,B1,H,l,p,bias))
    f0=const(b0)+s0*q;f1=const(b1)+s1*q
    L,Rr=q+f0,q+T-f1;sf=S-f0-f1;tf=T-f0-f1
    A0=mx(zero,mn(Rr,B0,mid)-L,mid);Ab=ovf(L,Rr,B0,B1,mid);A1=mx(zero,Rr-mx(L,B1,mid),mid)
    E=ovf(q,q+T,B0,B1,mid)-Ab
    N0,Nb,N1=[sf*a/tf for a in [A0,Ab,A1]];m0,mb,m1=[const(eta)*n for n in [N0,Nb,N1]]
    if val(H-L,mid)<=0:return [([],H-q-l)],[([],H-q-l)]
    if val(H-Rr,mid)>=0:return [([],S+H-q-T-l)],[([],S+H-q-T-l)]
    h=[mx(zero,mn(H,B0,mid)-L,mid),ovf(L,H,B0,B1,mid),mx(zero,H-mx(L,B1,mid),mid)]
    r0,rb,r1=[hh/aa if aa else zero for hh,aa in zip(h,[A0,Ab,A1])]
    a,b,c=r0-r1,rb-r1,l-f0-r1*sf
    al=A0/(A0+A1) if A0+A1 else zero
    be=al*(one-bias) if val(bias,mid)>=0 else al-(one-al)*bias
    raw=Nb+p*(Nb+E);up=sf-m0-m1
    widths=[([],zero)] if not Ab else [([],sf)] if not A0+A1 else [([mb-raw],mb),([raw-mb,up-raw],raw),([raw-up],up)]
    def xs(w):
        if not A0:return [([],zero)]
        if not A1:return [([],sf-w)]
        raw=be*(sf-w);up=sf-w-m1
        return [([m0-raw],m0),([raw-m0,up-raw],raw),([raw-up],up)]
    preserved=[];corrected=[]
    def res(x,w):return a*x+b*w-c
    for wconds,wr in widths:
        for xconds,x in xs(wr):
            preserved.append((wconds+xconds,res(x,wr)))
        for w in (Nb,wr):
            xn=al*(sf-w)
            corrected.append((wconds,res(xn,w)))
            corrected.extend((wconds+xc,res(x,w)) for xc,x in xs(w))
        if A0 and A1:
            bv=val(bias,mid)
            if 0<bv<1:
                w=sf-m0/be;xc=m0
            elif -1<bv<0:
                w=sf-m1/(one-be);xc=sf-w-m1
            else:continue
            # kink membership: between Nb and wr, split by order rather than multiply factors
            corrected.extend([(wconds+[w-Nb,wr-w],res(xc,w)),(wconds+[w-wr,Nb-w],res(xc,w))])
    return preserved,corrected

def domain_case(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,extra_samples=4,witness=None,preserved_witness=False,quantize=False):
    assert 0<l<S
    # partition geometry + hard bounds by affine events inside q in [H-T,H]
    F0=const(b0)+s0*q;F1=const(b1)+s1*q;L=q+F0;Rr=q+T-F1
    cap=max(min(S,T)-Q(1,50),0)
    ev=[F0,F1,const(cap)-F0-F1,const(S)-F0-F1,const(T)-F0-F1]
    for x in (q,q+T,L,Rr):
        for y in (B0,B1,H):ev.append(x-y)
    lo,hi=H-T,H
    bounds={lo,hi}
    for f in ev:
        v0,v1=val(f,0),val(f,1)
        if v0!=v1:
            root=-v0/(v1-v0)
            if lo<root<hi:bounds.add(root)
    bounds=sorted(bounds)
    cnt=Counter()
    def actual(t):
        m=model(S,T,t,b0+s0*t,b1+s1*t,B0,B1,H,l,p,bias)
        if not m:return (False,False)
        p0=polygon(m);e0=envelope(m)
        assert e0[:4]==p0
        return p0[:2]
    # verify all rational geometry breakpoints by direct method, no extrapolation.
    for v in bounds:
        result=actual(v);cnt['geometry_points']+=1
        if v==witness:
            assert result[1] and (not preserved_witness or result[0])
            cnt['witnesses']+=1
            cnt['preserved_witnesses']+=preserved_witness
    for a,b in zip(bounds,bounds[1:]):
        mid=(a+b)/2;F0m=b0+s0*mid;F1m=b1+s1*mid
        if F0m<0 or F1m<0 or F0m+F1m>cap:continue
        if S<=F0m+F1m or T<=F0m+F1m:continue
        ps,cs=rect_rows(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,mid)
        # All sign polynomials factored exactly; isolate every distinct real root in this open cell.
        # Polynomial multiplication with denominator may increase represented degree; roots unique factors.
        facmap={};fact=set()
        def factor(f):
            if f in facmap:return facmap[f]
            p=poly(f)
            if p.is_zero:res=(0,[])
            else:
                cof,fs=p.factor_list();terms=[(F.monic(),j) for F,j in fs]
                for F,j in terms:fact.add(F)
                res=(1 if p.LC()>0 else -1,terms)
                cnt['max_sign_degree']=max(cnt['max_sign_degree'],p.degree())
            facmap[f]=res
            return res
        rows=[]
        for rr in (ps,cs):
            rows.append([(tuple(factor(f) for f in g),factor(h)) for g,h in rr])
        # Use exact isolating intervals, refine if intervals overlap or touch rational cell boundary.
        # Rational roots may be singleton. Ignore roots outside the cell by exact interval exclusion.
        for exponent in (14,24,40,64):
            roots=[]
            for F in fact:
                cnt['max_factor_degree']=max(cnt['max_factor_degree'],F.degree())
                if F.degree()==1:
                    x=-Q(F.nth(0))/Q(F.nth(1))
                    if a<x<b:roots.append((x,x,F))
                    continue
                for (u,v),_ in F.intervals(eps=SQ(1,10**exponent)):
                    u,v=Q(u),Q(v)
                    if v<=a or u>=b:continue
                    roots.append((u,v,F))
            roots.sort(key=lambda k:k[:2])
            if all(a<u<=v<b for u,v,F in roots) and all(x[1]<y[0] for x,y in zip(roots,roots[1:])):break
        else:raise AssertionError("isolation failed")
        def sign(f,t,root=None):
            sg,terms=f
            for F,j in terms:
                if F==root:return 0
                v=F.eval(SQ(t))
                if not v:return 0
                if v<0 and j%2:sg=-sg
            return sg
        def classify(t,root=None):
            pr,cr=rows
            p=any(all(sign(f,t,root)>=0 for f in g) and sign(h,t,root)==0 for g,h in pr)
            cs=[sign(h,t,root) for g,h in cr if all(sign(f,t,root)>=0 for f in g)]
            assert cs
            c=min(cs)<=0<=max(cs)
            assert not p or c
            return p,c
        if witness is not None and a<witness<b:
            result=classify(witness)
            assert result==actual(witness) and result[1] and (not preserved_witness or result[0])
            cnt['witnesses']+=1
            cnt['preserved_witnesses']+=preserved_witness
        # Exact samples on every open subinterval; signs constant by polynomial partition.
        endpoints=[(a,a,None)]+roots+[(b,b,None)]
        for r0,r1 in zip(endpoints,endpoints[1:]):
            start,end=r0[1],r1[0]
            for j in range(1,extra_samples+1):
                t=start+(end-start)*Q(j,extra_samples+1)
                cand=classify(t);ref=actual(t)
                assert cand==ref,("sample",S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,t,cand,ref)
                cnt['samples']+=1
            cnt['open_cells']+=1
            if cand[1]:cnt['correctable_cells']+=1
        for u,v,F in roots:
            t=(u+v)/2;cand=classify(t,F)
            if u==v:
                assert cand==actual(t),("rational_event",t,cand,actual(t))
                cnt['rational_roots']+=1
            else:
                cnt['irrational_roots']+=1
                if cand[0]:
                    cnt['preserved_irrational_roots']+=1
                    for offset in ((0,16,1024,1000000) if quantize else ()):
                        # round only q+offset to binary32, then subtract exact translation; all other values exact.
                        t32=f32(t+offset)-offset
                        m=model(S,T,t32,b0+s0*t32,b1+s1*t32,B0,B1,H,l,p,bias)
                        quant[(offset,'n')]+=1
                        quant[(offset,'max_qerr')]=max(quant[(offset,'max_qerr')],float(abs(t32-t)))
                        if m is None or t32<H-T or t32>H:
                            quant[(offset,'hard_invalid')]+=1;continue
                        sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a0,b0a,c0=m
                        x=max(m0,min(sf-wr-m1,be*(sf-wr))) if A0 and A1 else sf-wr if A0 else 0
                        err=abs(a0*x+b0a*wr-c0)
                        quant[(offset,'max_residual')]=max(quant[(offset,'max_residual')],float(err))
                        if err>Q(1,1000000):quant[(offset,'res_gt_1e-6')]+=1
                    if quantize and len(examples)<4:
                        examples.append((list(map(str,(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias))),str(F.as_expr()),float(t)))
                # algebraic sign proof; direct polygon tested only rational samples, not at irrational q.
            cnt['correctable_events']+=cand[1];cnt['preserved_events']+=cand[0]
        cnt['geom_cells']+=1
        cnt['max_candidate_rows']=max(cnt['max_candidate_rows'],len(ps)+len(cs))
    return cnt

def trials(n=800):
    rng=Random(20261127);tot=Counter();st=perf_counter();cases=Counter()
    for i in range(n):
        S=Q(rng.randint(4,40),4);T=Q(rng.randint(4,40),4);cap=min(S,T)-Q(1,50)
        fw=cap*Q(rng.randint(0,8),10);f0=fw*Q(rng.randint(0,10),10);f1=fw-f0
        qw=Q(rng.randint(-20,20),4);H=qw+T*Q(rng.randint(1,19),20)
        B0=Q(rng.randint(-12,20),4);B1=B0+Q(rng.randint(0,24),4)
        p=Q(rng.randint(-4,12),4);bias=Q(rng.randint(-4,4),4)
        b0=qw+f0 if i&1 else f0; s0=-1 if i&1 else 0
        b1=f1-qw if i&2 else f1; s1=1 if i&2 else 0
        l=Q(rng.randint(1,19),20)*S
        witness=None;preserved_witness=False
        if i%3!=2:
            m=model(S,T,qw,f0,f1,B0,B1,H,l,p,bias);assert m
            sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
            preserved_witness=i%3==0
            w=wr if preserved_witness else Nb+(wr-Nb)*Q(rng.randrange(13),12)
            xn=al*(sf-w)
            xr=max(m0,min(sf-w-m1,be*(sf-w))) if A0 and A1 else sf-w if A0 else 0
            x=xr if preserved_witness else xn+(xr-xn)*Q(rng.randrange(13),12)
            if H<=qw+f0:l=H-qw
            elif H>=qw+T-f1:l=S+H-(qw+T)
            else:l=l-c+a*x+b*w
            assert 0<l<S
            witness=qw
        r=domain_case(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,witness=witness,preserved_witness=preserved_witness,quantize=i<240)
        assert r['witnesses']==int(witness is not None)
        for k,v in r.items():
            if k.startswith('max'):tot[k]=max(tot[k],v)
            else:tot[k]+=v
        cases[i%4]+=1
        if i%100==99:print(i+1,dict(tot),'secs',round(perf_counter()-st,1),flush=True)
    print('FINAL',dict(tot),'modes',dict(cases),'secs',perf_counter()-st,flush=True)
if __name__=='__main__':
    import sys
    trials(int(sys.argv[1]) if len(sys.argv)>1 else 800)
    print('Quantization:',dict(quant),'Examples:',examples,flush=True)

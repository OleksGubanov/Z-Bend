"""Research-only continuous multi-station Mapping oracle (R29/R24/R28).
Exact rational/algebraic event partition. Not GN code. See Audit16.
"""
from mapping_domain_oracle import *
from itertools import product

# Each root belongs to one irreducible monic rational polynomial and isolated bracket.
# At a root, signs of rational functions are exact via polynomial remainder and refinement.
def polynomial(f):
    return Poly.from_dict(rf(f).numer.to_dict(),z,domain=SQ)
def denominator(f):
    return Poly.from_dict(rf(f).denom.to_dict(),z,domain=SQ)
class Event:
    def __init__(self,a,b=None,P=None):
        self.a=Q(a);self.b=Q(a if b is None else b);self.P=P
    def mid(self):return (self.a+self.b)/2
    def refine(self):
        if self.a==self.b:return
        a,b=self.P.refine_root(SQ(self.a),SQ(self.b),eps=SQ((self.b-self.a)/100))
        self.a,self.b=Q(a),Q(b)
    def signpoly(self,P):
        if self.P is not None:P=P.rem(self.P)
        if P.is_zero:return 0
        while True:
            if self.a==self.b:
                v=P.eval(SQ(self.a));return int(bool(v>0))-int(bool(v<0))
            if P.count_roots(SQ(self.a),SQ(self.b))==0:
                v=P.eval(SQ(self.mid()));return int(bool(v>0))-int(bool(v<0))
            self.refine()
    def sign(self,f):
        if self.P is None:
            v=val(f,self.a);return int(bool(v>0))-int(bool(v<0))
        n=self.signpoly(polynomial(f));d=self.signpoly(denominator(f));assert d
        return n*d
    def value(self,f=q):return A(self,rf(f))
    def __repr__(self):return str(self.a) if self.a==self.b else f'root~{float(self.mid()):.12g}'

# Exact algebraic evaluation of rational functions at the SAME isolated root.
# For cross-root rank comparisons construct a polynomial for the transformed value
# only if intervals overlap; rational interval evaluation uses exact Horner bounds.
def mulint(x,y):
    c=[a*b for a in x for b in y];return min(c),max(c)
def polyint(P,a,b):
    out=(Q(0),Q(0))
    for c in P.all_coeffs():
        l,h=mulint(out,(a,b));out=(l+Q(c),h+Q(c))
    return out
class A:
    def __init__(self,e,f):self.e=e;self.f=rf(f);self._poly=None
    def local(self,x):
        if isinstance(x,A):
            assert x.e is self.e
            return x.f
        return const(x)
    def __add__(self,x):return A(self.e,self.f+self.local(x))
    __radd__=__add__
    def __neg__(self):return A(self.e,-self.f)
    def __sub__(self,x):return self+-A(self.e,self.local(x))
    def __rsub__(self,x):return -self+x
    def __mul__(self,x):return A(self.e,self.f*self.local(x))
    __rmul__=__mul__
    def __truediv__(self,x):
        d=self.local(x);assert self.e.sign(d)
        return A(self.e,self.f/d)
    def __rtruediv__(self,x):return A(self.e,self.local(x))/self
    def __abs__(self):return -self if self.e.sign(self.f)<0 else self
    def __bool__(self):return bool(self.e.sign(self.f))
    def bounds(self):
        while True:
            n=polyint(polynomial(self.f),self.e.a,self.e.b)
            d=polyint(denominator(self.f),self.e.a,self.e.b)
            if d[0]*d[1]>0:
                return mulint(n,(1/d[1],1/d[0]))
            self.e.refine()
    def minpoly(self):
        if self._poly is None:
            if self.e.P is None:self._poly=Poly(z-SQ(val(self.f,self.e.a)),z,domain=SQ)
            else:
                # resultant in root variable gives polynomial in transformed value.
                from sympy import resultant, Symbol
                y=Symbol('y')
                p=resultant(self.e.P.as_expr(),polynomial(self.f).as_expr()-y*denominator(self.f).as_expr(),z)
                self._poly=Poly(p,y,domain=SQ).sqf_part().monic().replace(z)
        return self._poly
    def cmp(self,x):
        if not isinstance(x,A):return self.e.sign(self.f-const(x))
        if self.e is x.e:return self.e.sign(self.f-x.f)
        while True:
            a,b=self.bounds();c,d=x.bounds()
            if b<c:return -1
            if d<a:return 1
            if a==b==c==d:return 0
            P=self.minpoly();R=x.minpoly()
            g=P.gcd(R)
            if g.degree()>0 and g.count_roots(SQ(max(a,c)),SQ(min(b,d)))==1 and P.count_roots(SQ(a),SQ(b))==1 and R.count_roots(SQ(c),SQ(d))==1:return 0
            self.e.refine();x.e.refine()
    def __eq__(self,x):return self.cmp(x)==0
    def __lt__(self,x):return self.cmp(x)<0
    def __le__(self,x):return self.cmp(x)<=0
    def __gt__(self,x):return self.cmp(x)>0
    def __ge__(self,x):return self.cmp(x)>=0
    def __float__(self):return float(val(self.f,self.e.mid()))

def halfplanes(m):
    sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
    lo,hi=sorted([Nb,wr])
    ps=[(0,-1,-lo),(0,1,hi),(-1,0,-m0),(1,1,sf-m1)]
    if not A0:ps.append((1,0,0))
    if not A1:ps.append((-1,-1,-sf))
    if A0 and A1:
        u,v=sorted([al,be])
        ps += [(-1,-u,-u*sf),(1,v,v*sf)]
    return [tuple(Q(v) if isinstance(v,int) else v for v in r) for r in ps]

def vertices(ps):
    ps=[tuple(Q(v) if isinstance(v,int) else v for v in r) for r in ps]
    for (u,v,d),(U,V,D) in combinations(ps,2):
        det=u*V-U*v
        if det:
            X=(d*V-D*v)/det;W=(u*D-U*d)/det
            if all(U*X+V*W<=D for U,V,D in ps):yield X,W

def polygon_generic(m):
    # Independent polygon, same construction as Audit12 but exact algebraic arithmetic allowed.
    sf,_,_,_,wr,_,be,a,b,c=m
    ps=halfplanes(m);vs=list(vertices(ps));assert vs
    vals=[a*X+b*W-c for X,W in vs]
    xs=[X for X,W in vertices(ps+[(0,1,wr),(0,-1,-wr)])]
    x=min(max(be*(sf-wr),min(xs)),max(xs))
    return a*x+b*wr==c,min(vals)<=0<=max(vals)

def classify(modelargs,t):
    m=model(*modelargs(t))
    if m is None:return False,False
    if isinstance(t,A):return polygon_generic(m)
    return polygon(m)[:2]

def rank(t,b0,s0,b1,s1,req,snap,rule,sym,long,qa,ids,preserved,category=None):
    f0=b0+s0*t;f1=b1+s1*t;a,b=req
    d0=abs(f0-a);d1=abs(f1-b)
    # Zero total handled as research category, not an adopted tolerance/choice.
    def cat(t):
        F0=b0+s0*t;F1=b1+s1*t
        violations=sum(sn and ((rule==-1 and f>r) or (rule==1 and f<r)) for sn,f,r in zip(snap,(F0,F1),req))
        symmetry=int(sym and F0!=F1)
        return violations,symmetry
    v,s=cat(t if category is None else category)
    if f0+f1:
        pr=abs(f0/(f0+f1)-a/(a+b)) if a+b else 0
    elif category is not None and (s0+s1)!=0:
        pr=abs(Q(s0,s0+s1)-a/(a+b)) if a+b else 0
    else:pr=1 if a+b else 0
    return (v,s,int(not preserved),d0+d1,d0 if long==0 else d1 if long==1 else 0,pr,f0+f1,abs(t-qa),*ids,t)

def partition(S,T,B0,B1,H,l,p,bias,req,snap,rule,sym,long,qa,b0,s0,b1,s1,ids,counts):
    def args(x):return (S,T,x,b0+s0*x,b1+s1*x,B0,B1,H,l,p,bias)
    def rnk(x,pr,cat=None):return rank(x,b0,s0,b1,s1,req,snap,rule,sym,long,qa,ids,pr,cat)
    def point(e,pr):return (rnk(e.value() if e.P else e.a,pr),True,e,pr,ids)
    if l<=0 or l>=S:
        t=H-l if l<=0 else H-T+(S-l)
        pr,co=classify(args,t)
        return [point(Event(t),pr)] if co else []
    lo,hi=H-T,H
    F0=const(b0)+s0*q;F1=const(b1)+s1*q;L=q+F0;Rr=q+T-F1
    cap=max(min(S,T)-Q(1,50),0);a,b=req
    ev=[F0,F1,const(cap)-F0-F1,const(S)-F0-F1,const(T)-F0-F1]
    for x in (q,q+T,L,Rr):
        for y in (B0,B1,H):ev.append(x-y)
    # split rank events along with original geometry events; sign formulas unchanged.
    ev += [F0-a,F1-b,F0-F1,(a+b)*F0-a*(F0+F1),q-qa]
    bounds={lo,hi}
    for f in ev:
        v0,v1=val(f,0),val(f,1)
        if v0!=v1:
            r=-v0/(v1-v0)
            if lo<r<hi:bounds.add(r)
    bounds=sorted(bounds);out=[]
    for v in bounds:
        pr,co=classify(args,v);counts['rational_points']+=1
        if co:out.append(point(Event(v),pr))
    for a,b in zip(bounds,bounds[1:]):
        mid=(a+b)/2
        if model(*args(mid)) is None:continue
        ps,cs=rect_rows(S,T,b0,s0,b1,s1,B0,B1,H,l,p,bias,mid)
        factors=set()
        for g,h in ps+cs:
            for f in [*g,h]:
                P=poly(f)
                if not P.is_zero:
                    factors.update(F.monic() for F,j in P.factor_list()[1])
        for ex in (14,24,40,64):
            roots=[]
            for P in factors:
                for (u,v),_ in P.intervals(eps=SQ(1,10**ex)):
                    u,v=Q(u),Q(v)
                    if v<=a or u>=b:continue
                    roots.append(Event(u,v,None if u==v else P))
            roots.sort(key=lambda e:e.a)
            if all(a<e.a<=e.b<b for e in roots) and all(e.b<f.a for e,f in zip(roots,roots[1:])):break
        else:raise AssertionError('isolation failed')
        def status(e):
            pr=any(all(e.sign(f)>=0 for f in g) and e.sign(h)==0 for g,h in ps)
            rs=[e.sign(h) for g,h in cs if all(e.sign(f)>=0 for f in g)]
            assert rs
            return pr,min(rs)<=0<=max(rs)
        for e in roots:
            pr,co=status(e);counts['algebraic_events' if e.P else 'rational_events']+=1
            if e.P is None:assert (pr,co)==classify(args,e.a)
            # direct exact model verification at irrational event too
            else:
                assert (pr,co)==classify(args,e.value()),(e,pr,co)
                counts['algebraic_direct_checks']+=1
            if co:out.append(point(e,pr))
        for e,f in zip([Event(a)]+roots,roots+[Event(b)]):
            v=(e.b+f.a)/2;pr,co=status(Event(v));counts['open_cells']+=1
            assert (pr,co)==classify(args,v)
            if not co:continue
            # Every metric monotone or constant here. Compare both one-sided limits.
            # A limit isn't an attained solution, but must compete as infimum.
            for x in (e,f):
                t=x.value() if x.P else x.a
                out.append((rnk(t,pr,v),False,x,pr,ids))
            counts['compatible_open_cells']+=1
    return out

def allocate(m):
    sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,a,b,c=m
    l,h=sorted([Nb,wr])
    planes=halfplanes(m)+[(a,b,c),(-a,-b,-c)]
    planes=[tuple(Q(v) if isinstance(v,int) else v for v in row) for row in planes]
    def clip(k,d,lo,hi):
        if k>0:hi=min(hi,d/k)
        elif k<0:lo=max(lo,d/k)
        elif d<0:return None
        return (lo,hi) if lo<=hi else None
    if a:
        for u,v,d in planes:
            rng=clip(v-u*b/a,d-u*c/a,l,h)
            if rng is None:return None
            l,h=rng
        w=min(h,max(l,wr));x=(c-b*w)/a
    else:
        if b:
            w=c/b
            if not l<=w<=h:return None
        elif c:return None
        else:w=wr
        l,h=0,sf-w
        for u,v,d in planes:
            rng=clip(u,d-v*w,l,h)
            if rng is None:return None
            l,h=rng
        x=min(h,max(l,be*(sf-w)))
    # independent polygon with equality included, vertices and width-slice.
    vs=list(vertices(planes));assert vs
    W=min(max(wr,min(W for X,W in vs)),max(W for X,W in vs))
    xs=[X for X,W0 in vertices(planes+[(0,1,W),(0,-1,-W)])]
    X=min(max(be*(sf-W),min(xs)),max(xs))
    assert x==X and w==W
    return x,w

def knots(S,T,t,F0,F1,B0,B1,H,l,x,w,m):
    sf,A,_,_,_,_,_,_,_,_=m
    sw=(F0,x,w,sf-w-x,F1);tw=(F0,*A,F1)
    s=0;y=t;rows=[(s,y)]
    for W,V in zip(sw,tw):
        assert (W>0)==(V>0) and W>=0 and V>=0
        s+=W;y+=V
        if W:rows.append((s,y))
    assert s==S and y==t+T
    def inverse(y):
        if y<=t:return y-t
        if y>=t+T:return S+y-t-T
        for (s0,t0),(s1,t1) in zip(rows,rows[1:]):
            if t0<=y<=t1:return s0+(y-t0)*(s1-s0)/(t1-t0)
        assert False
    assert inverse(H)==l
    for (s0,t0),(s1,t1) in zip(rows,rows[1:]):
        for k in (0,Q(1,3),Q(2,3),1):
            assert inverse(t0+k*(t1-t0))==s0+k*(s1-s0)
    return len(rows)

def run(n=360):
    rng=Random(20261128);c=Counter();start=perf_counter()
    for i in range(n):
        steps=[Q(rng.randint(1,6),2) for _ in range(4)]
        if i%6==0:steps[3]=steps[0];steps[2]=steps[1]
        grid=[Q(0)]
        for v in steps:grid.append(grid[-1]+v)
        B0,B1=grid[1],grid[3]
        S=Q(rng.randint(4,16),2);T=Q(rng.randint(4,16),2)
        cap=min(S,T)-Q(1,50);qa=Q(rng.randint(-8,8),4);H=Q(rng.randint(-4,24),4)
        a=cap*Q(rng.randint(1,6),10);b=(cap-a)*Q(rng.randint(1,8),10)
        if i%6==0:a=b=cap/3
        if i%4==1:b=Q(0)
        if i%4==2:a=Q(0)
        if i%4==3:a=b=Q(0)
        req=a,b;snap=(bool(a) and i%8!=4,bool(b) and i%8!=4)
        # single global snap; inactive sides fixed zero, or both fixed for off.
        rule=(-1,0,1)[i%3];sym=a==b and bool(a) and steps==steps[::-1]
        long=0 if steps[0]>steps[-1] else 1 if steps[0]<steps[-1] else -1
        l=S*Q(rng.randint(1,9),10)
        if i%10==0:l=-S/5
        if i%10==1:l=S+S/5
        p=Q(rng.randint(-4,12),4);bias=Q(rng.randint(-4,4),4)
        if i%5==0:p=bias=Q(0)
        opts0=list(enumerate(grid)) if snap[0] else [(-1,a)]
        opts1=list(enumerate(grid)) if snap[1] else [(-1,b)]
        # Some independent cases constructed with exact compatible hidden witness.
        # Use actual immutable station pair / direct fixed values, not injected domains.
        if i%3!=2 and 0<l<S:
            basic=[]
            for (j,k0),(k,k1) in product(opts0,opts1):
                for t in [Q(n,4) for n in range(-8,25)]:
                    F0=k0-t if snap[0] else a;F1=t+T-k1 if snap[1] else b
                    H0=t+T*Q(1+(i%9),10)
                    m=model(S,T,t,F0,F1,B0,B1,H0,l,p,bias)
                    if m is not None:basic.append((t,F0,F1,H0,m))
            if basic:
                t,F0,F1,H,m=rng.choice(basic)
                sf,(A0,Ab,A1),(_,Nb,_),(m0,mb,m1),wr,al,be,aa,bb,cc=m
                w=wr if i%3==0 else Nb+(wr-Nb)*Q(rng.randrange(13),12)
                xn=al*(sf-w);xr=max(m0,min(sf-w-m1,be*(sf-w))) if A0 and A1 else sf-w if A0 else 0
                x=xr if i%3==0 else xn+(xr-xn)*Q(rng.randrange(13),12)
                l=l+aa*x+bb*w-cc
                assert 0<l<S
                c['constructed_witnesses']+=1
                constructed=True
            else:constructed=False
        else:constructed=False
        candidates=[];visited=[]
        for (j,k0),(k,k1) in product(opts0,opts1):
            c['enumerated_pairs']+=1
            if snap[0] and snap[1] and not T-cap<=k1-k0<=T:continue
            b0,s0=(k0,-1) if snap[0] else (a,0)
            b1,s1=(T-k1,1) if snap[1] else (b,0)
            ids=j,k;c['range_pairs']+=1
            r=partition(S,T,B0,B1,H,l,p,bias,req,snap,rule,sym,long,qa,b0,s0,b1,s1,ids,c)
            candidates.extend(r);visited.append((ids,b0,s0,b1,s1))
        c['cases']+=1
        if candidates:
            best=min(candidates,key=lambda e:(e[0],not e[1]))
            rev=min(reversed(candidates),key=lambda e:(e[0],not e[1]))
            assert best[0]==rev[0] and best[1]==rev[1]
            if not best[1]:
                c['unattained_infimum']+=1
                print('UNATTAINED',i,best,flush=True);continue
            rk,_,e,pr,ids=best;t=e.value() if e.P else e.a
            j,k=ids;F0=grid[j]-t if j>=0 else a;F1=t+T-grid[k] if k>=0 else b
            m=model(S,T,t,F0,F1,B0,B1,H,l,p,bias);assert m is not None
            x,w=allocate(m);knots(S,T,t,F0,F1,B0,B1,H,l,x,w,m)
            c['winners']+=1;c['constructed_recovered']+=constructed;c['irrational_winners']+=bool(e.P);c['corrected_winners']+=not pr;c['fallback_direction_winners']+=bool(rk[0]);c['symmetric_winners']+=sym and not rk[1]
            # Independent direct polygon at fixed rational lattice, including q boundaries.
            # Any compatible lattice result must not beat exact continuous winner.
        else:
            assert not constructed
            best=None;c['no_compatible']+=1
        checks=[H-l] if l<=0 else [H-T+S-l] if l>=S else [H-T+T*Q(j,24) for j in range(25)]
        for ids,b0,s0,b1,s1 in visited:
            for t in checks:
                m=model(S,T,t,b0+s0*t,b1+s1*t,B0,B1,H,l,p,bias);c['direct_checks']+=1
                if m is None:continue
                pr,co,*_=polygon(m)
                if co:
                    c['direct_feasible']+=1
                    r=rank(t,b0,s0,b1,s1,req,snap,rule,sym,long,qa,ids,pr)
                    assert best is not None and best[0]<=r,(i,best,r)
        if i%10==9:print('progress',i+1,dict(c),'s',round(perf_counter()-start,2),flush=True)
    print('FINAL',dict(c),'s',round(perf_counter()-start,2),flush=True)
def fixture_best(S,T,grid,B0,B1,H,l,p,bias,req,snap,rule,sym,long,qa,allowed=None):
    a,b=req
    o0=list(enumerate(grid)) if snap[0] else [(-1,a)]
    o1=list(enumerate(grid)) if snap[1] else [(-1,b)]
    cand=[];counts=Counter()
    for (j,k0),(k,k1) in product(o0,o1):
        if allowed is not None and (j,k) not in allowed:continue
        b0,s0=(k0,-1) if snap[0] else (a,0)
        b1,s1=(T-k1,1) if snap[1] else (b,0)
        cand.extend(partition(S,T,B0,B1,H,l,p,bias,req,snap,rule,sym,long,qa,b0,s0,b1,s1,(j,k),counts))
    if not cand:return None
    best=min(cand,key=lambda e:(e[0],not e[1]))
    assert best[1]
    rk,_,e,pr,ids=best;t=e.value() if e.P else e.a
    j,k=ids;F0=grid[j]-t if j>=0 else a;F1=t+T-grid[k] if k>=0 else b
    m=model(S,T,t,F0,F1,B0,B1,H,l,p,bias)
    x,w=allocate(m);knots(S,T,t,F0,F1,B0,B1,H,l,x,w,m)
    return t,F0,F1,x,w,pr,rk

def fixtures():
    # Q138 full competing station set; Previous keeps End direction before Distance.
    for mirror in (False,True):
        grid=list(map(Q,('0','.7','3.55','4','4.5')))
        if not mirror:
            ans=fixture_best(Q(4),Q(4),grid,Q('.7'),Q(4),Q(0),Q('-.1'),Q(0),Q(0),(Q('.5'),Q('.5')),(True,True),-1,False,0,Q('.1'))
            assert ans[:3]==(Q('.1'),Q('.6'),Q('.1'))
        else:
            gg=[grid[-1]-k for k in reversed(grid)]
            ans=fixture_best(Q(4),Q(4),gg,Q('.5'),Q('3.8'),Q('4.5'),Q('4.1'),Q(0),Q(0),(Q('.5'),Q('.5')),(True,True),-1,False,1,Q('.4'))
            assert ans[:3]==(Q('.4'),Q('.1'),Q('.6'))
    # Q137 fixed winning pair only, R28 allocation after R29/24.
    grid=list(map(Q,('0','.5','1.5','3.5','4.5','5')))
    ans=fixture_best(Q(5),Q(5),grid,Q('1.5'),Q('3.5'),Q('2.5'),Q('1.975'),Q('-.2'),Q('.5'),(Q('.5'),Q('.5')),(True,True),-1,True,-1,Q(0),allowed={(1,4)})
    assert ans[:6]==(Q(0),Q('.5'),Q('.5'),Q('.675'),Q('1.6'),False),ans
    # R24 check: preserved at same symmetry+direction must win over a closer corrected allocation.
    full=fixture_best(Q(5),Q(5),grid,Q('1.5'),Q('3.5'),Q('2.5'),Q('1.975'),Q('-.2'),Q('.5'),(Q('.5'),Q('.5')),(True,True),-1,True,-1,Q(0))
    assert full[:6]==ans[:6]
    # Asymmetric extended End shoulder disables applicable symmetry while keeping
    # q=0 exactly compatible with correction and zero snap error.
    gg=grid+[Q('5.25')]
    r24=fixture_best(Q(5),Q(5),gg,Q('1.5'),Q('3.5'),Q('2.5'),Q('1.975'),Q('-.2'),Q('.5'),(Q('.5'),Q('.5')),(True,True),0,False,1,Q(0))
    assert r24[:6]==(Q('-.075'),Q('.575'),Q('.425'),Q('.6'),Q('1.6'),True)
    assert r24[6][3]==Q('.15') # greater distance than q=0 corrected candidate
    nxt=fixture_best(Q(4),Q(4),list(map(Q,('0','.7','3.55','4','4.5'))),Q('.7'),Q(4),Q(0),Q('-.1'),Q(0),Q(0),(Q('.5'),Q('.5')),(True,True),1,False,0,Q('.1'))
    assert nxt[:3]==(Q('.1'),Q('.6'),Q('.55'))
    # Exact cross-root value equality and inequality, not approximate E/tie comparison.
    P=Poly(z*z-2,z,domain=SQ);R=Poly(z*z-8,z,domain=SQ)
    e=Event(Q(1),Q(2),P);f=Event(Q(2),Q(3),R)
    assert e.value()==f.value()/2 and e.value()<f.value()
    # Empty snapped set, compatible exact direct-q unsnapped alternative.
    # Stations 0,1,9,10; occupied target [4,6], none is an eligible positive snap.
    args=(Q(2),Q(2),[Q(0),Q(1),Q(9),Q(10)],Q(1),Q(9),Q(4),Q(0),Q(0),Q(0),(Q('.5'),Q('.5')))
    assert fixture_best(*args,(True,True),0,False,-1,Q(4)) is None
    fallback=fixture_best(*args,(False,False),0,False,-1,Q(4))
    assert fallback[:3]==(Q(4),Q('.5'),Q('.5'))
    print('FIXTURES Q138 Previous+mirror+Next, Q137 fixed/full, R24, cross-root tie, unsnapped fallback passed',flush=True)
if __name__=='__main__':
    import sys
    fixtures()
    run(int(sys.argv[1]) if len(sys.argv)>1 else 360)

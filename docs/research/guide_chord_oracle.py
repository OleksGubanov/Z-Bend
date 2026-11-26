"""Independent numerical equal-chord/PCR study; no bpy or product implementation."""
import numpy as np
from collections import Counter,defaultdict
from math import radians,sin,cos,sqrt
from time import perf_counter
import json

def geometry(theta,ratio,p,dtype):
    d=dtype; h=d(abs(theta)/2); c=d(np.cos(d(theta))); s=d(np.sin(d(theta))); den=d(np.sin(h)**2);r=d(ratio)
    def f(u,deriv=False):
        u=np.asarray(u,dtype=d);v=d(1)-u
        P0=np.stack((-v+r*u*c,r*u*s),axis=-1)
        a=np.sin(v*h)**2/den;b=np.sin(u*h)**2/den
        P05=np.stack((-a+r*b*c,r*b*s),axis=-1)
        P1=np.stack((np.where(u<=d(.5),d(-1)+d(2)*u,d(2)*r*(u-d(.5))*c),np.where(u<=d(.5),d(0),d(2)*r*(u-d(.5))*s)),axis=-1)
        if deriv:
            ap=-h*np.sin(d(2)*v*h)/den;bp=h*np.sin(d(2)*u*h)/den
            D05=np.stack((-ap+r*bp*c,r*bp*s),axis=-1)
            D0=np.broadcast_to(np.array([1+r*c,r*s],dtype=d),P0.shape)
            D1=np.stack((np.where(u<=d(.5),d(2),d(2)*r*c),np.where(u<=d(.5),d(0),d(2)*r*s)),axis=-1)
        if p<=.5:
            k=d(2*p);P=(d(1)-k)*P0+k*P05
            return (P,(d(1)-k)*D0+k*D05) if deriv else P
        k=d(2*p-1);P=(d(1)-k)*P05+k*P1
        return (P,(d(1)-k)*D05+k*D1) if deriv else P
    return f

def pcr(a,b,c,y):
    # Each row stores a,b,c relative to current stride; out-of-domain omitted.
    # No arbitrary pivot substitution: exact zero/nonfinite -> fail.
    n=len(b);d=b.dtype;stride=1
    orig=(a.copy(),b.copy(),c.copy(),y.copy())
    while stride<n:
        if np.any(b==0) or not np.isfinite(b).all():return None
        al=np.zeros(n,dtype=d);ga=np.zeros(n,dtype=d)
        al[stride:]=-a[stride:]/b[:-stride]
        ga[:-stride]=-c[:-stride]/b[stride:]
        bn=b.copy();yn=y.copy();an=np.zeros(n,dtype=d);cn=np.zeros(n,dtype=d)
        bn[stride:]+=al[stride:]*c[:-stride];bn[:-stride]+=ga[:-stride]*a[stride:]
        yn[stride:]+=al[stride:]*y[:-stride];yn[:-stride]+=ga[:-stride]*y[stride:]
        an[stride:]=al[stride:]*a[:-stride];cn[:-stride]=ga[:-stride]*c[stride:]
        a,b,c,y=an,bn,cn,yn;stride*=2
    if np.any(b==0) or not np.isfinite(b).all():return None
    out=y/b
    return out if np.isfinite(out).all() else None

def thomas(a,b,c,y):
    a,b,c,y=[x.copy().astype(np.float64) for x in (a,b,c,y)]
    for i in range(1,len(b)):
        if b[i-1]==0:return None
        k=a[i]/b[i-1];b[i]-=k*c[i-1];y[i]-=k*y[i-1]
    if np.any(b==0):return None
    x=y/b
    for i in range(len(b)-2,-1,-1):x[i]=(y[i]-c[i]*x[i+1])/b[i]
    return x

def measures(P):
    e=np.diff(P,axis=0);lens=np.linalg.norm(e,axis=-1);spread=(np.max(lens)-np.min(lens))/np.mean(lens)
    r=np.sum(e[:-1]**2,axis=1)-np.sum(e[1:]**2,axis=1)
    return float(spread),r,e

def sym(u,d,symmetric): 
    if symmetric:u=(u+(d(1)-u[::-1]))*d(.5)
    u[0]=0;u[-1]=1;return u

def solve(f,N,seed,d,symmetric,tol,stats):
    u=sym(np.array(seed,dtype=d),d,symmetric)
    best=100.
    for it in range(80):
        P,D=f(u,True);sp,r,e=measures(P)
        best=min(best,sp)
        if sp<=tol and (np.diff(u)>0).all():return u,sp,it
        if not np.isfinite(r).all():break
        a=np.zeros(N-1,dtype=d);c=np.zeros_like(a)
        a[1:]=-d(2)*np.sum(e[1:-1]*D[1:-2],axis=1)
        b=d(2)*np.sum((e[:-1]+e[1:])*D[1:-1],axis=1)
        c[:-1]=-d(2)*np.sum(e[1:-1]*D[2:-1],axis=1)
        delta=pcr(a,b,c,-r)
        if delta is None:stats['pivot_fail']+=1;break
        # Independent tridiagonal solve on occasional actual steps; don't rely on same recurrence.
        if stats['pcr_steps']%97==0:
            ref=thomas(a,b,c,-r)
            if ref is not None:
                diff=float(np.linalg.norm(delta.astype(float)-ref)/max(np.linalg.norm(ref),1e-30))
                stats['pcr_ref_checks']+=1
                stats['max_pcr_rel_diff']=max(stats['max_pcr_rel_diff'],diff)
        stats['pcr_steps']+=1
        old=float(np.dot(r.astype(float),r.astype(float)));ok=False
        for j in range(24):
            test=u.copy();test[1:-1]+=d(2.**-j)*delta
            test=sym(test,d,symmetric)
            if np.any(np.diff(test)<=0):continue
            st,rr,ee=measures(f(test));cost=float(np.dot(rr.astype(float),rr.astype(float)))
            if st<=tol or cost<old:
                if np.array_equal(test,u):break
                u=test;ok=True;break
        if not ok:stats['stalled']+=1;break
    return None,best,it

def seeds(f,N,d):
    grid=np.linspace(0,1,513,dtype=d);P=f(grid)
    cum=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1).astype(float))]
    return [np.interp(np.linspace(0,cum[-1],N+1),cum,grid),np.linspace(0,1,N+1)]
def sharp_seeds(theta,r,N):
    c=cos(theta)
    for k in range(N):
        m=N-1-k
        A=k*k+m*m+2*k*m*c-1;B=-2*(k+r*m+c*(m+r*k));C=1+r*r+2*r*c
        roots=[-C/B] if abs(A)<1e-14 and B else []
        if abs(A)>=1e-14:
            disc=B*B-4*A*C
            if disc>=0:roots=[(-B+sqrt(disc))/(2*A),(-B-sqrt(disc))/(2*A)]
        for ll in roots:
            if ll<=0 or k*ll>1+1e-12 or m*ll>r+1e-12:continue
            u=np.array([i*ll/2 for i in range(k+1)]+[1-j*ll/(2*r) for j in range(m,-1,-1)])
            if len(u)==N+1 and (np.diff(u)>0).all():yield u

def run(dtype):
    t0=perf_counter();stats=Counter();bins=Counter();fail=[];res=[];tol=1e-9 if dtype==np.float64 else 1e-4
    for ang in (1,15,45,90,120,150,165,175,179):
     for r in (1,.5,.1,.01,.001):
      for p in (0,.1,.25,.5,.75,.95,.999):
       for N in (3,8,32):
        theta=radians(ang);f=geometry(theta,r,p,dtype)
        stats['cases']+=1
        trialseeds=seeds(f,N,dtype)
        win=None;best=100.
        for k,seed in enumerate(trialseeds):
            u,sp,its=solve(f,N,seed,dtype,r==1,tol,stats);best=min(best,sp)
            if u is not None:win=(u,sp,its);bins['initial']+=1;break
        if win is None:
            for seed in sharp_seeds(theta,r,N):
                u,sp,its=solve(f,N,seed,dtype,r==1,tol,stats);best=min(best,sp)
                if u is not None:win=(u,sp,its);bins['sharp']+=1;break
        if win is None:
            # Branch distributions close to first seed; not exhaustive product guarantee.
            k0=int(np.sum(trialseeds[0][1:-1]<.5))
            for k in sorted(range(N),key=lambda k:abs(k-k0)):
                m=N-1-k
                seed=np.array([0.]+[.5*i/(k+.5)for i in range(1,k+1)]+[.5+.5*(j-.5)/(m+.5)for j in range(1,m+1)]+[1.])
                u,sp,its=solve(f,N,seed,dtype,r==1,tol,stats);best=min(best,sp)
                if u is not None:win=(u,sp,its);bins['branch']+=1;break
        if win is None:fail.append([ang,r,p,N,best]);continue
        u,sp,its=win
        # Re-evaluate positions in double at represented u, comparing float32 computations.
        sp64=measures(geometry(theta,r,p,np.float64)(u.astype(float)))[0]
        stats['solved']+=1;stats['max_spread']=max(stats['max_spread'],sp);stats['max_recomputed_spread64']=max(stats['max_recomputed_spread64'],sp64)
        if sp64>1e-4:stats['recomputed_gt_1e-4']+=1
        if sp64>1e-5:stats['recomputed_gt_1e-5']+=1
        stats['max_iters_winner']=max(stats['max_iters_winner'],its)
        res.append((ang,r,p,N,sp,sp64,its))
     print(dtype.__name__,ang,dict(stats),dict(bins),'fails',len(fail),'secs',round(perf_counter()-t0,1),flush=True)
    print("FINAL",dtype.__name__,dict(stats),dict(bins),'fails',len(fail),'examples',fail[:15],flush=True)
    return dict(stats),dict(bins),fail,res
if __name__=='__main__':
    out={}
    for d in (np.float64,np.float32):out[d.__name__]=run(d)


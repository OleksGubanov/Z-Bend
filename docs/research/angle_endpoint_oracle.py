"""Independent R25 endpoint/near-endpoint research; no Blender or generator."""
from itertools import product
from collections import Counter
import math
import numpy as np
import mpmath as mp
mp.mp.dps=65
D=np.float32
PI_HI=D(math.pi)
PI_LO=D(float(mp.pi-mp.mpf(float(PI_HI))))
def hypot32(x,y):
    return D(np.hypot(x,y))
def normal_chord(t,a,b):
    c=D(np.cos(t));s=D(np.sin(t))
    return np.array([D(a+b*c),D(b*s)],dtype=D)
def half_chord(t,a,b):
    # Endpoint identity has been classified before any trig.
    if abs(t)==PI_HI:return np.array([D(a-b),D(0)],dtype=D)
    h=D(abs(t)*D(.5))
    if h>=D(math.pi/4):
        # Compensated small complement from the represented radian angle.
        d=D((D(PI_HI-abs(t))+PI_LO)*D(.5))
        c=D(np.sin(d));s=D(np.cos(d))
    else:c=D(np.cos(h));s=D(np.sin(h))
    return np.array([D(D(a-b)+D(D(2)*b*c*c)),D(D(2)*b*s*c*D(np.sign(t)))],dtype=D)
def precision():
    cnt=Counter();maxes={};worst={}
    def stat(k,val,row):
        if val>maxes.get(k,-1):maxes[k]=val;worst[k]=row
    vals=[D(math.radians(x)) for x in (1,45,90,120,150,170,175,179,179.9,179.99,179.999,179.9999,179.99999,180)]
    t=PI_HI
    for _ in range(8):
        t=np.nextafter(t,D(0),dtype=D);vals.append(t)
    vals=sorted(set(vals))
    for t,sg,a,ratio in product(vals,(-1,1),(.0001,.001,1,100,1e6),(.001,.1,.5,.9999,.9999999,1,1.0000001,1.001,2,10,1000)):
        t=D(t*sg);a=D(a);b=D(a*D(ratio));end=abs(t)==PI_HI
        aa,bb=mp.mpf(float(a)),mp.mpf(float(b));theta=mp.mpf(float(t)) if not end else mp.pi*sg
        ref=[aa+bb*mp.cos(theta),bb*mp.sin(theta)]
        if end:ref=[aa-bb,mp.mpf(0)]
        reflen=mp.sqrt(sum(v*v for v in ref));scale=max(aa,bb)
        for label,fun in [('direct',normal_chord),('half',half_chord)]:
            z=fun(t,a,b);zz=[mp.mpf(float(v)) for v in z]
            err=mp.sqrt(sum((x-y)**2 for x,y in zip(zz,ref)))
            zlen=mp.sqrt(sum(x*x for x in zz))
            row=(float(t),float(a),float(b),[float(v)for v in z],[float(v)for v in ref])
            stat((label,'normalized'),float(err/scale),row)
            if reflen:
                stat((label,'relative_len'),float(abs(zlen-reflen)/reflen),row)
                if not end:stat((label,'nonendpoint_relative_len'),float(abs(zlen-reflen)/reflen),row)
                if abs(zlen-reflen)/reflen>mp.mpf('1e-4'):cnt[(label,'relative_len_gt_1e-4')]+=1
            if end:
                cnt[(label,'spurious_y')]+=int(z[1]!=0)
            if not reflen:
                cnt[(label,'false_nonzero_chord')]+=int(zlen>0)
            elif zlen==0:cnt[(label,'false_zero_chord')]+=1
        cnt['total']+=1
        cnt['endpoint']+=end
    print('precision counts',dict(cnt))
    print('precision max',maxes)
    print('worst',worst)
def xfun(u,a,b,p):
    # At exact ±pi, all points of the agreed positive analytic reference lie on x.
    g0=a*(1-u)+b*u
    gh=a*math.cos(math.pi*u/2)**2+b*math.sin(math.pi*u/2)**2
    gs=a*max(1-2*u,0)+b*max(2*u-1,0)
    g=(1-2*p)*g0+2*p*gh if p<=.5 else (2-2*p)*gh+(2*p-1)*gs
    return -g
def breakpoints(a,b,p):
    if p<=.5:return [0.,1.]
    k=2*p-1
    v=(1-k)*(b-a)*math.pi/2
    pts=[0.,.5,1.]
    if v:
        # g' before center = v*sin(pi*u)-2*k*a
        z=2*k*a/v
        if 0<z<1:pts.append(math.asin(z)/math.pi)
        # g' after center = v*sin(pi*u)+2*k*b
        z=-2*k*b/v
        if 0<z<1:pts.append(1-math.asin(z)/math.pi)
    return sorted(set(pts))
def endpoint():
    cnt=Counter();mx=0.;tol=1e-10
    for a,b,p,sign in product((0,.001,.1,.5,1,10),(0,.001,.1,.5,1,10),(0,.1,.25,.5,.5001,.75,.95,.999,1),(-1,1)):
        # Reference test assumes both positive setbacks; zero one belongs separate Q82 branch.
        if not a or not b:continue
        br=breakpoints(a,b,p)
        vals=[xfun(u,a,b,p) for u in br]
        var=sum(abs(y-x)for x,y in zip(vals,vals[1:]))
        scale=max(a,b)
        dense=np.linspace(0,1,4097);x=np.array([xfun(u,a,b,p)for u in dense])
        v_d=float(sum(abs(np.diff(x))))
        cnt['continuous_profiles']+=1
        cnt['flat_arc']+=var<=tol*scale
        if a==b:cnt['negative_profile_zero_chord']+=int(p>0)
        else:cnt['negative_profile_nonzero_chord']+=int(p>0)
        cnt['retrace_arc']+=var>abs(a-b)+tol*scale
        cnt['interior_stationary']+=len(br)>3
        if v_d-var>tol*scale:raise AssertionError((a,b,p,br,var,v_d))
        mx=max(mx,(var-v_d)/scale)
        for u,v in zip(br,br[1:]):
            xs=np.array([xfun(w,a,b,p)for w in np.linspace(u,v,65)])
            dif=np.diff(xs)
            assert min(dif)>=-tol*scale or max(dif)<=tol*scale,(a,b,p,u,v)
        # Not a proposed new sampler: uniform u includes corner when even N.
        # Preserve separate path stations at repeated positions, not global geometric weld.
        for N,h0,h1 in product((1,2,3,4,8,32),(0,1),(0,1)):
            arc=[xfun(i/N,a,b,p) for i in range(N+1)] if N>1 else [-a,-b]
            # exact canonicalize analytic endpoints in reference values
            arc[0]=-a;arc[-1]=-b
            line=[-a-h0*a]+arc+[-b-h1*b]
            # zero/nearzero threshold here only for identifying exact math-point equality in doubles
            # for all comparisons use research normalized arithmetic error, not guide dedup constant
            q=[line[0]]
            for v in line[1:]:
                if abs(v-q[-1])>tol*scale:q.append(v)
            ds=np.diff(q)
            cnt['sampled_paths']+=1
            if not len(ds):cnt['zero_total_path']+=1;continue
            cnt['nonzero_path']+=1
            reversal=any(ds[1:]*ds[:-1]<0)
            cnt['reversal_paths']+=int(reversal)
            if reversal:cnt['offset_nonzero_depth_undefined']+=1
            else:cnt['offset_nonzero_depth_direction_finite']+=1
            # Uniform actual shoulder tangents this fixture are opposite (no Straight Margins).
            cnt['uniform_bisector_undefined']+=1
            cnt['coincident_nonadjacent_station']+=int(any(abs(q[i]-q[j])<=tol*scale for i in range(len(q)) for j in range(i+2,len(q))))
            lens=[abs(v)for v in ds]
            s=np.r_[0,np.cumsum(lens)]
            assert all(np.diff(s)>0)
            assert abs(float(s[-1])-sum(lens))<tol*max(scale,1.)
    print('exact endpoint counts',dict(cnt),'max normalized dense undershoot',mx)
if __name__=='__main__':precision();endpoint()

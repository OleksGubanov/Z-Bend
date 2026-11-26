"""Independent M03 section/Jacobian oracle; no bpy."""
from guide_chord_oracle import *
from itertools import product

def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def n(t):return np.array([-t[1],t[0]])
def mit(t0,t1):
    c=float(np.dot(t0,t1));s=float(cross(t0,t1))
    if c<0 and abs(s)<1e-12:return None
    k=s/(1+c) if c>=0 else (1-c)/s
    return n(t0)-k*t0

def section(P,t0,t1,has0,has1,mode):
    P=np.asarray(P)
    if has0:P=np.vstack([P[0]-.5*t0,P])
    if has1:P=np.vstack([P,P[-1]+.75*t1])
    e=np.diff(P,axis=0);ll=np.linalg.norm(e,axis=1)
    if min(ll)<1e-12:return None,'zero_edge'
    tang=e/ll[:,None];m=[]
    if mode=='Offset':
        for i in range(len(P)):
            if i==0:
                if has0:m.append(n(tang[0]))
                else:
                    den=np.dot(n(t0),n(tang[0]))
                    if abs(den)<1e-12:return None,'end_singular'
                    m.append(n(t0)/den)
            elif i==len(P)-1:
                if has1:m.append(n(tang[-1]))
                else:
                    den=np.dot(n(t1),n(tang[-1]))
                    if abs(den)<1e-12:return None,'end_singular'
                    m.append(n(t1)/den)
            else:
                mm=mit(tang[i-1],tang[i])
                if mm is None:return None,'miter_singular'
                m.append(mm)
    else:
        b=mit(t0,t1)
        if b is None:return None,'uniform_singular'
        m=[b.copy() for p in P]
        m[0]=n(t0);m[-1]=n(t1)
    return (P,ll,tang,np.array(m)),None

def run():
    cnt=Counter();mp=defaultdict(float);cats=Counter();stats=Counter();tstart=perf_counter()
    for ang,r,p,N in product((1,15,45,90,120,150,165,175,179),(1,.5,.1,.01,.001),(0,.1,.25,.5,.75,.95,.999),(3,8,32)):
        f=geometry(radians(ang),r,p,np.float64);u=None
        ss=seeds(f,N,np.float64)
        for seed in ss+list(sharp_seeds(radians(ang),r,N)):
            u,_,_=solve(f,N,seed,np.float64,r==1,1e-9,stats)
            if u is not None:break
        if u is None:
            k0=int(np.sum(ss[0][1:-1]<.5))
            for k in sorted(range(N),key=lambda k:abs(k-k0)):
                m=N-1-k;seed=[0.]+[.5*i/(k+.5)for i in range(1,k+1)]+[.5+.5*(j-.5)/(m+.5)for j in range(1,m+1)]+[1.]
                u,_,_=solve(f,N,seed,np.float64,r==1,1e-9,stats)
                if u is not None:break
        assert u is not None
        pos=f(u)
        # reflect about chord for negative Profile, then reflect y for negative angle
        for sign_p,sign_theta,has0,has1,mode in product((1,-1),(1,-1),(False,True),(False,True),('Offset','Uniform')):
            if p==0 and sign_p==-1:continue
            P=pos.copy();ch=P[-1]-P[0]
            if sign_p<0:P=2*(P[0]+((P-P[0])@ch/np.dot(ch,ch))[:,None]*ch)-P
            P[:,1]*=sign_theta
            t0=np.array([1.,0.]);t1=np.array([cos(radians(ang)),sign_theta*sin(radians(ang))])
            cnt['shape_mode_cases']+=1
            out,err=section(P,t0,t1,has0,has1,mode)
            if err:cnt[err]+=1;continue
            P,ll,t,m=out
            cnt['valid_section_cases']+=1
            # verify normal thickness constraints and end alignment
            mp['end_tangent_dot']=max(mp['end_tangent_dot'],abs(np.dot(m[0],t0)),abs(np.dot(m[-1],t1)))
            if mode=='Offset':
                mp['offset_normal_res']=max(mp['offset_normal_res'],float(np.max(np.abs(cross(t,m[:-1])-1))),float(np.max(np.abs(cross(t,m[1:])-1))))
            else:
                for j in ([0] if has0 else [])+([-1] if has1 else []):
                    mp['uniform_shoulder_normal_res']=max(mp['uniform_shoulder_normal_res'],abs(cross(t[j],m[:-1][j])-1),abs(cross(t[j],m[1:][j])-1))
            dm=m[1:]-m[:-1]
            base=cross(t,m[:-1]);du=cross(t,dm);dd=cross(dm/ll[:,None],m[:-1])
            for width in (.05,.2,.4):
                # det(t + d*dm/len, m0+u*dm) exactly affine in u,d.
                corners=np.stack([base-width*dd,base+width*dd,base+du-width*dd,base+du+width*dd])
                lo=np.min(corners,axis=0);hi=np.max(corners,axis=0)
                cats[(mode,'rects')]+=len(ll)
                cats[(mode,'cross_or_zero')]+=int(np.sum((lo<=0)&(hi>=0)))
                cats[(mode,'strictly_negative')]+=int(np.sum(hi<0))
                cats[(mode,'strictly_positive')]+=int(np.sum(lo>0))
                if ang<=120:
                    cats[(mode,'recommended_rects')]+=len(ll)
                    cats[(mode,'recommended_cross_or_zero')]+=int(np.sum((lo<=0)&(hi>=0)))
                    cats[(mode,'recommended_negative')]+=int(np.sum(hi<0))
                # sample 5x5 points, verify actual direct formula vs affine and bound.
                U=np.linspace(0,1,5)[:,None,None]
                D=np.linspace(-width,width,5)[None,:,None]
                direct=cross(t[None,None,:,:]+D[...,None]*dm[None,None,:,:]/ll[None,None,:,None],m[:-1][None,None,:,:]+U[...,None]*dm[None,None,:,:])
                formula=base[None,None,:]+U*du[None,None,:]+D*dd[None,None,:]
                mag=np.maximum(1.,np.maximum(np.abs(direct),np.abs(formula)))
                mp['affine_rel_error']=max(mp['affine_rel_error'],float(np.max(abs(direct-formula)/mag)))
                overs=np.maximum(lo[None,None,:]-direct,direct-hi[None,None,:])/np.maximum(1.,np.maximum(abs(lo),abs(hi)))[None,None,:]
                mp['corner_rel_overshoot']=max(mp['corner_rel_overshoot'],float(np.max(overs)))
                cnt['sample_dets']+=25*len(ll)
    print('counts',dict(cnt));print('cats',dict(cats));print('maxima',dict(mp));print('time',perf_counter()-tstart,flush=True)
if __name__=='__main__':run()

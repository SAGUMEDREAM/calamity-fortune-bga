"""Bake temporally coherent geometric control points. No video or raster input."""
from pathlib import Path
import numpy as np
from math import pi
from settings import ROOT
DIR=ROOT/'tracks'
def groups(name):
    a=np.load(DIR/(name+'.npz'))['keys'].astype(float)
    return {int(b[0,0]):b[:,1:] for b in split(a)}
def split(a):
    return np.split(a,np.flatnonzero(np.diff(a[:,0]))+1)
def gap(v,period):
    return (v+.5*period)%period-.5*period
def filtered(v,amount=.2):
    # Symmetric FIR on control points, separately on each side of a cut.
    if len(v)<=2:return v.copy()
    out=v.copy()
    out[1:-1]+=amount*(v[2:]+v[:-2]-2*v[1:-1])
    return out
def evaluate(times,values,x):
    # Bounded Hermite, no overshoot at stops or direction changes.
    if len(times)==1:return np.repeat(values,len(x),axis=0)
    f=np.clip(x,times[0],times[-1])
    i=np.searchsorted(times[1:-1],f,side='right')
    dt=np.diff(times)
    delta=np.diff(values,axis=0)/dt[:,None]
    m=np.zeros_like(values)
    m[0]=delta[0];m[-1]=delta[-1]
    a,b=delta[:-1],delta[1:]
    m[1:-1]=np.where(a*b>0,2*a*b/np.where(abs(a+b)>1e-8,a+b,1.),0.)
    u=((f-times[i])/dt[i])[:,None]
    q=values[i]+(values[i+1]-values[i])*u*u*(3-2*u)
    q+=dt[i,None]*u*(1-u)*((1-u)*m[i]-u*m[i+1])
    return q
def assign(points,lo,hi,kind):
    entire=[]
    active=[]
    words=kind=='type'
    ribbon=kind=='paths'
    period=pi if words else 2*pi/5
    for f in range(lo,hi):
        obs=[p.copy() for p in points.get(f,[])]
        active=[i for i in active if f-entire[i][-1][0]<=(2 if ribbon else 3)]
        edges=[]
        for i in active:
            hist=entire[i]
            prev,v=hist[-1]
            dt=f-prev
            pred=v.copy()
            if len(hist)>1:
                prev2,q=hist[-2]
                pred+=(v-q)*(.63*dt/(prev-prev2))
            for j,b in enumerate(obs):
                if ribbon:
                    sample=pred[[0,3,6,9,12],:2]
                    candidate=b[[0,3,6,9,12],:2]
                    d1=np.mean((candidate-sample)**2)
                    d2=np.mean((candidate[::-1]-sample)**2)
                    d=min(d1,d2)**.5
                    limit=.14 if f>=1700 else .104
                    flip=d2<d1
                    ratio=max(b[0,3],v[0,3])/min(b[0,3],v[0,3])
                    if ratio>2.63:continue
                    d+=.028*abs(np.log(ratio))
                else:
                    d=np.linalg.norm(pred[:2]-b[:2])+.55*np.linalg.norm(v[2:-1]-b[2:-1])
                    d+=abs(gap(b[-1]-pred[-1],period))*(.074 if words else .033)
                    limit=.268 if words else .25 if f<145 else .185
                    flip=False
                    if words and abs(gap(b[-1]-v[-1],period))>.97:continue
                    if not words and abs(np.log(b[2]/v[2]))>.69:continue
                if d<limit*(1.+.31*(dt-1)):edges.append((d+.062*(dt-1),i,j,flip))
        used=set();tracked=set()
        for cost,i,j,flip in sorted(edges):
            if i in tracked or j in used:continue
            used.add(j);tracked.add(i)
            b=obs[j]
            if flip:b=b[::-1].copy()
            if not ribbon:
                v=entire[i][-1][1]
                b[-1]=v[-1]+gap(b[-1]-v[-1],period)
            entire[i].append((f,b))
        for j,b in enumerate(obs):
            if j in used:continue
            if words:
                b[-1]+=pi*round((-.034*(f-1735)-b[-1])/pi)
            active.append(len(entire))
            entire.append([(f,b)])
    return entire
def bake(kind,spans):
    data=groups(kind)
    words=kind=='type'
    ribbon=kind=='paths'
    if ribbon:
        for f in list(data):
            paths=[]
            for path in split(data[f]):
                p=path[:,1:]
                if len(p)<2:continue
                s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
                if s[-1]<.045:continue
                u=np.linspace(0,s[-1],13)
                paths.append(np.column_stack([np.interp(u,s,q) for q in p.T]+[np.full(13,s[-1])]))
            data[f]=paths
    elif words:
        for f,b in data.items():
            x,y,w,h,a=b.T
            data[f]=b[(w*h>.013)&(w>.108)&(h>.064)]
    rows=[];key=0
    for lo,hi in spans:
        for tr in assign(data,lo,hi,kind):
            time=np.array([t for t,p in tr])
            vs=np.stack([p for t,p in tr])
            length=len(tr)
            weight=1.
            if length==1:
                if words or (not ribbon and vs[0,2]<.063):continue
                if ribbon and vs[0,0,3]<.15:continue
                weight=.53 if ribbon else .42
            if length==2 and words:weight=.65
            ramp=1.15 if ribbon else 2.0 if words else 1.63
            frames=np.arange(max(2*lo,int(2*(time[0]-ramp))+1),min(2*hi,int(2*(time[-1]+ramp))+1))
            f=frames*.5
            k=np.minimum(1.,np.minimum((f-time[0]+ramp)/ramp,(time[-1]+ramp-f)/ramp))
            if words or (length<3 and not ribbon):k*=np.minimum(1.,np.minimum((f-time[0]+ramp)/(ramp+1.1),(time[-1]+ramp-f)/(ramp+1.1)))
            a=k*k*(3.-2.*k)*weight
            if words:
                # Fix layout and facing for an entire piece of type, including the interstitial frames.
                height=np.median(vs[:,3])
                lines=2 if height>.324 else 1
                count=int(np.clip(round(np.median(vs[:,2])/(.87*min(.204,height/lines))),1,10))
                side=int(np.median(vs[:,0])<0)
                vs[:,2:4]=.53*vs[:,2:4]+.47*np.median(vs[:,2:4],axis=0)
            vs=filtered(vs,.145 if ribbon else .26)
            if words:vs=filtered(vs,.195)
            z=evaluate(time,vs.reshape(length,-1),f)
            if ribbon:
                z=z.reshape(-1,13,4)
                samples=int(np.clip(round(np.median(vs[:,0,3])/(.066 if lo>1700 else .037)),5,46))
                # Cubic spatial resampling of the same material positions at every tick.
                t=np.linspace(0.,12.,samples)
                u=t.astype(int);v=(t-u)[None,:,None]
                pad=np.pad(z[:,:,:3],((0,0),(1,2),(0,0)),mode='edge')
                A,B,C,D=[pad[:,u+i] for i in range(4)]
                xyw=B+.5*v*((C-A)+v*((2*A-5*B+4*C-D)+v*(3*(B-C)+D-A)))
                for n,alpha,p in zip(frames,a,xyw):
                    if alpha>.001:rows.append(np.column_stack([np.full(samples,x) for x in (n,key,alpha)]+list(p.T)))
            else:
                extra=[np.full(len(f),j) for j in (lines,count,side)] if words else []
                rows.append(np.column_stack([frames,np.full(len(f),key),a,z]+extra))
            key+=1
    out=np.vstack(rows).astype('f')
    print(kind,key,'objects',len(out),'samples',flush=True)
    return out[np.argsort(out[:,0],kind='stable')]

def beacon():
    # Robust trajectory of the leading light, never switch to another endpoint mid-flight.
    starts=groups('paths')
    measured=np.loadtxt(DIR/'light.csv',delimiter=',')
    out=np.zeros((1045,3))
    prev=None
    for f in range(798,1045):
        pts=[v[k,1:3] for v in split(starts[f]) for k in (0,-1) if abs(v[k,1])<.848 and abs(v[k,2])<.458] if f in starts else []
        if not pts:continue
        aim=measured[f,6:8]
        pred=prev[0] if prev is not None and f-prev[1]<4 else aim
        pt=min(pts,key=lambda x:np.linalg.norm(x-pred)+.31*np.linalg.norm(x-aim))
        if np.linalg.norm(pt-pred)>.242:
            if prev is not None and f-prev[1]<3:continue
        out[f]=[*pt,1]
        prev=(pt,f)
    idx=np.flatnonzero(out[:,2])
    if len(idx):
        for i in range(2):out[:,i]=np.interp(np.arange(1045),idx,out[idx,i])
    out[798:]=filtered(filtered(out[798:],.25),.25)
    return out.astype('f')
if __name__=='__main__':
    stars=bake('stars',[(110,137),(359,649),(798,1044)])
    letters=bake('type',[(1733,2266)])
    paths=bake('paths',[(359,649),(798,1044),(1733,2266)])
    np.savez_compressed(DIR/'motion.npz',stars=stars,letters=letters,paths=paths,head=beacon())

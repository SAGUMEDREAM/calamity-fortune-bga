"""Control point tracks in 640 x 360 framing coordinates. No texture or footage inputs."""
from functools import lru_cache
from pathlib import Path
import numpy as np

@lru_cache(None)
def load_points(name):
    with np.load(Path(__file__).parent/'tracks'/(name+'.npz')) as a:data=a['controls']
    return {int(g[0,0]):g[:,1:] for g in np.split(data,np.flatnonzero(np.diff(data[:,0]))+1)}

def points(name,f):
    # At half-frames move persistent emitters, fading only births and deaths.
    data=load_points(name)
    u=f-int(f)
    p=data.get(int(f))
    if not u:return p
    q=data.get(int(f)+1)
    if p is None and q is None:return None
    if q is None or p is None:
        r=(q if p is None else p).copy()
        r[:,5]*=u if p is None else 1-u
        return r
    _,i,j=np.intersect1d(p[:,0],q[:,0],assume_unique=True,return_indices=True)
    mask=np.ones(len(q),bool)
    mask[j]=False
    r=np.vstack([p,q[mask]])
    r[:len(p),5]*=1-u
    r[len(p):,5]*=u
    r[i]=p[i]*(1-u)+q[j]*u
    return r

def plumes(f,add,pool):
    highlights(f,add)
    p=points('embers',f)
    if p is None:return
    key,x,y,a,width,g,hot=p.T
    x=(x-319.5)/360.
    y=(y-179.5)/360.
    c,s=np.cos(a),np.sin(a)
    # Thin white filament within a much wider, progressively cooling wake.
    core=.0007+.00152*hot+.000052*width
    add(x,y,.038,core,a,(2.05,1.86,1.60),np.sqrt(g)*hot**1.54*1.50)
    add(x,y,.047,core*3.4,a,(1.,.53,.70),g*hot*.31)
    add(x,y,.031,width*.0031,a,(.89,.17,.28),g*(.154+.084*hot))
    # Estimate forward-facing tips from the one-sided support of the filament.
    # Reject local breaks that still have bright neighbours on both sides.
    lit=np.flatnonzero((hot>.79)&(g>.27))
    if len(lit):
        dx=(x[None,:]-x[lit,None])*360
        dy=(y[None,:]-y[lit,None])*360
        u=dx*c[lit,None]+dy*s[lit,None]
        v=dy*c[lit,None]-dx*s[lit,None]
        valid=(abs(v)<7)&(abs(u)<28)&(abs(u)>2)&(hot[None,:]>.46)
        fore=np.sum(valid&(u>0),1)
        back=np.sum(valid&(u<0),1)
        power=g[lit]*(np.minimum(fore,back)==0)*np.minimum(1.,np.maximum(fore,back)*.32)
        add(x[lit],y[lit],.019,.019,0.,(1.95,1.46,1.56),power)
        add(x[lit],y[lit],.054,.054,0.,(1.38,.59,.83),power*.61)
    n=32
    ids=(key.astype(int)[:,None]*151+np.arange(n))%pool.shape[1]
    u,v,w,h,z,l,dt,t,b=pool[:,ids]
    cross=(u+v+w-1.5)*width[:,None]*.0031
    travel=((z+f*.073)%1.-.5)*.021
    dx=travel*c[:,None]-cross*s[:,None]
    dy=travel*s[:,None]+cross*c[:,None]
    size=.0008+.00117*l
    opacity=g[:,None]*(.73+.54*hot[:,None])*(.57+.43*np.cos(37*t+f*.34))*np.minimum(1.,1.5-abs(travel)*136)
    add(x[:,None]+dx,y[:,None]+dy,size*(2.+h*2.5),size,a[:,None]+.26*(b-.5),
        (1.3,.39+dt*.56,.38+dt*.61),opacity)

def flyby(f,add):
    p=points('motes',f)
    if p is None:return
    key,x,y,a,r,alpha,red,green,blue,ratio=p.T
    x=(x-319.5)/360.
    y=(y-179.5)/360.
    e=np.maximum(1.,ratio*.81)
    w=r*e/360.
    h=r/e/360.
    # The near circles occult the grid. Smaller streaks retain a translucent fringe.
    col=(red*1.08,green*1.07,blue*1.05)
    if 3150<=f<3164:
        u=(f-3150.)/12
        add((205.-175.*u-320)/360,(94.-48.*u-180)/360,.013+.025*u,.010+.021*u,.67,(1.08,.627,.844),.82,13)
    # The main pink foreground dot crosses a cloud edge and becomes occluded.
    if 3147<=f<3178:
        keys=np.array([[3147,292,173,3],[3150,309,181,4],[3158,370,201,9],
             [3162,411,204,11.5],[3166,453,204,15],[3171,487,203,25],
             [3175,430,192,52],[3177,237,205,105],[3178,136,181,155]])
        px,py,pr=[np.interp(f,keys[:,0],v) for v in keys.T[1:]]
        fade=min(1.,(f-3147)/4,(3178-f)/2)
        add((px-320)/360,(py-180)/360,pr/330,pr/330,0.,(1.1,.563,.811),fade,13)
        alpha=alpha*np.minimum(1.,np.maximum(0.,np.hypot(x*360+320-px,y*360+180-py)/pr-1.))
    add(x,y,w*1.14,h*1.14,a,col,alpha*.95,13)
    add(x,y,w*2,h*2,a,col,alpha*.134)


with np.load(Path(__file__).parent/'tracks/glints.npz') as controls:
    data=controls['rays']
    RAYS={int(g[0,0]):g[:,1:] for g in np.split(data,np.flatnonzero(np.diff(data[:,0]))+1)}
    BURSTS=controls['bursts']
    del data

def highlights(f,add):
    # Reinforce saturated strokes that drop out of the chroma fit.
    for n in range(int(f)-1,int(f)+3):
        weight=max(0.,1.-abs(n-f))
        if weight<=0. or n not in RAYS:continue
        x,y,theta,r,alpha=RAYS[n].T
        x=(x-319.5)/360.
        y=(y-179.5)/360.
        radius=(.55+r*.52)/360
        add(x,y,.034,radius*1.54,theta,(1.68,1.48,1.32),alpha*weight*.46)
        add(x,y,.042,radius*5.1,theta,(1.28,.621,.651),alpha*weight*.22)
        add(x,y,.058,radius*10.,theta,(1.,.54,.71),alpha*weight*.086)

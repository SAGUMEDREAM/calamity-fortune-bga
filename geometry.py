"""All positions in screen heights. One time unit is 1/30 second."""
from settings import *
from emission import plumes,flyby
from math import sin,cos,atan2,pi,hypot,sqrt,exp,floor
from functools import lru_cache
import numpy as np
T=2*pi
W=(1,1,1)
D=(.014,.013,.052)
TRACKS=ROOT/'tracks'
def table(k):return np.loadtxt(TRACKS/(k+'.csv'),delimiter=',')
LIGHT=table('light')
BALL=table('intro')
CIRCLE=table('circle')
def index(a):
    return {int(b[0,0]):b[:,1:] for b in np.split(a,np.flatnonzero(np.diff(a[:,0]))+1)}
with np.load(TRACKS/'motion.npz') as m:
    STARS=index(m['stars'])
    WORDS=index(m['letters'])
    CURVES=index(m['paths'])
    HEAD=m['head']
def curves(f):
    batch=CURVES.get(round(f*2))
    if batch is None:return
    for p in np.split(batch,np.flatnonzero(np.diff(batch[:,0]))+1):
        yield int(p[0,0]),p[:,2:],p[0,1]
CUTS30={37,80,110,148,180,209,291,297,305,317,331,359,649,659,668,681,695,723,732,768,786,824,1044,1052,1058,1073,1081,1086,1107,1117,1155,1165,1174,1191,1228,1262,1340,1407,1552,1659,1725,2261,2298,2320,2369,2436,2442,2449,2594,2603,2612,2621,2657,2786,2838,2847,2875,2884,2892,2901,2910,2919,2946,3054,3310,3344,3628,3926}
def sample(a,t):
    t=max(0,min(t,len(a)-1));i=int(t)
    if t==i:return a[i]
    return a[i]+(a[i+1]-a[i])*(t-i)
# Screen-space focal paths are authored independently of the brightest letter.
FLARES=[(2021,(-.401,.063),(-.181,-.256)),(2056,(-.211,-.21),(.06,-.447)),
        (2095,(.11,-.4),(-.222,.117)),(2164,(-.184,-.217),(.102,-.316)),
        (2200,(.047,.197),(-.113,-.169)),(2236,(.196,.034),(-.31,-.39))]
def focus(f):
    t,(x,y),(u,v)=min(FLARES,key=lambda row:abs(f-row[0]))
    s=ease(f,t-5,t+5)
    return x+(u-x)*s,y+(v-y)*s
def curtain(f):
    t=[1695,1699,1700,1702,1704,1706,1708,1710,1712,1714,1716,1718,1720,1721,1722,1723,1724,1725,1726,1727,1728,1729,1730,1731,1732,1733]
    y=[0,.071,.119,.222,.365,.548,.778,1.063,1.413,1.841,2.349,2.976,3.730,4.016,4.508,5.087,5.754,6.484,7.349,8.349,9.532,10.905,12.405,13.794,14.841,15.50]
    return np.interp(f,t,y)
def light(f):
    tick=(LIGHT[int(f)] if int(f)+1 in CUTS30 else sample(LIGHT,f)).copy()
    if 1733<=f<2266:tick[6:8]=focus(f)
    if 1659<=f<1733:tick[6]=curtain(f)
    if 1370<=f<1408:
        a=.26*(f-1371.)
        tick[6:8]=polar(a,.453-.01*(f-1371))
    return tick
def sat(t):return min(1,max(0,t))
def ease(t,a,b):
    d=sat((t-a)/(b-a));return d*d*(3-2*d)
def kf(t,pts):
    d=np.array(pts)
    return np.array([np.interp(t,d[:,0],v) for v in d.T[1:]])
def polar(a,r):return r*cos(a),r*sin(a)
def turn(x,y,a):return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def strokes(f):
    for key,p,a in curves(f):yield p,a
def stable_tracks():
    # Keep beat cuts exact. Reject isolated shifts in exposure and the grid's measured phase.
    for start,end,weight in [(80,291,.19),(359,649,.19),(798,1044,.2),(1370,1407,.23),(1559,1658,.16),(1733,2265,.195),(2299,2320,.22),(2369,2436,.19),(3054,3310,.17),(3345,3627,.17),(3630,3913,.22)]:
        for i in range(start+1,end-1):
            if i in CUTS30 or i+1 in CUTS30:continue
            v=LIGHT[i-1:i+2,:3]
            if np.max(np.ptp(v,axis=0))>.34:continue
            LIGHT[i,:3]+=weight*(v[0]+v[2]-2*v[1])
    for lo,hi in [(0,30),(30,68),(68,100),(100,129),(129,209)]:
        values=BALL[lo:hi,0]
        values[:]=np.unwrap(values*4)/4
        for _ in range(2):
            values[1:-1]+=.207*(values[:-2]+values[2:]-2*values[1:-1])
    for start in (0,18,36,54,72,90,108,126):
        pts=CIRCLE[start:start+15]
        ok=pts[:,2]>.085
        if np.any(ok):
            center=np.median(pts[ok,:2],axis=0)
            pts[:,:2]=center
            pts[:,2]=.15
stable_tracks()
def ribbons(f):
    # Join the ends of occluded strokes only where position and tangents agree.
    paths=list(strokes(f))
    yield from paths
    if len(paths)<2:return
    ends=[]
    for i,(p,fade) in enumerate(paths):
        for q in (p,p[::-1]):
            tangent=q[0,:2]-q[min(2,len(q)-1),:2]
            tangent=tangent/max(.000001,np.linalg.norm(tangent))
            ends.append((i,q[0],tangent,fade))
    links=[]
    for j,(i,p,a,alpha) in enumerate(ends):
        for k in range(j):
            ii,q,b,beta=ends[k]
            if i==ii:continue
            r=q[:2]-p[:2]
            dd=r.dot(r)
            if dd<.00004 or dd>(.011 if f>1700 else .0064):continue
            d=sqrt(dd)
            c=min(a.dot(r),-b.dot(r))/d
            if c<.78 and d>.041 or c<.24:continue
            links.append((d*(1.59-c),j,k,p,q,min(alpha,beta)))
    occupied=set()
    for _,j,k,p,q,gain in sorted(links,key=lambda v:v[0]):
        if j in occupied or k in occupied:continue
        occupied.update((j,k))
        yield np.stack([p,q]),gain*.94
seed=np.random.default_rng(947)
pool=seed.random((9,16500),dtype='f')
def particles(f):
    layers=[]
    def add(x,y,w,h,angle,c,g,t=7):
        k=np.stack(np.broadcast_arrays(x,y,w,h,angle,t,0.,0.,*c,g,0.,0.,0.,0.),axis=-1).reshape(-1,16)
        layers.append(k)
    if 355<=f<650 or 791<=f<1046 or 1117<=f<1408 or 1408<=f<1736 or 1735<=f<2262 or 2449<=f<2595 or 2595<=f<2948 or 3630<=f<4022:
        snow=2449<=f<2595
        line=358<=f<650 or 790<=f<1046
        flare=1735<=f<2262
        end=f>=3630
        n=15100 if snow else 1580 if line else 3750 if flare or end else 694 if 1408<=f<1735 else 420
        if 1117<=f<1340:n=748
        a,b,c,d,u,v,h,l,t=pool[:,:n]
        z=(c-f*(.0028 if flare else .00091))%1
        p=.44/(.25+z)
        x=(a-.5)*p*3.
        y=(((b+f*(.0015 if snow else -.00073 if end else .0024 if line else .00012))%1)-.5)*p*2.
        ang=f*(-.0324 if flare else .014 if 790<=f<1046 else .006 if snow else 0.)
        x,y=x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang)
        size=(.0016+.005*v**3)*(.43+p)
        g=(.19+.84*h)*(.75+.25*np.cos(t*74+f*.194))
        g*=np.minimum(1.,np.minimum(z,1.-z)*46.)
        if 1117<=f<1340:
            fine=(.00325+.0041*v**5)*(.89+.20*p)
            add(x,y,fine,fine,ang,(.86,.91,1.),g*1.18)
        elif snow:
            g*=.71*np.exp(-x*x*.89-y*y*1.4)
            add(x,y,size*.93,size*(1.25+.3*c),ang,(.66,.78,1.),g)
        elif flare:
            add(x,y,size*(3.1+2*u),size*.76,np.arctan2(y,x)+.59,(.76,.81,1.),g*.143)
        elif line:
            add(x,y,size*(1.36+u),size*(3.63+u*2.7),ang+(.25*np.cos(f*.043) if f>780 else .097),(.68,.72,1.),g*1.15*ease(f,355,369))
        else:
            k=(1.12 if f>=3926 else .612) if end else .983 if 1408<=f<1735 else .42
            if 2369<=f<2436 or 2838<=f<2919:k=.22
            add(x,y,size*(2.02 if 1552<=f<1670 else 1.55),size*(2.02 if 1552<=f<1670 else 1.57),ang,((.13,.11,.142) if 2369<=f<2436 else (.85,.9,1.)),g*k,13 if 2369<=f<2436 else 7)
    if 802<f<1044:
        fire=f>1700
        for track,path,opacity in curves(f):
            ix=(track*1427)%14300
            ct=min(len(path)*(88 if fire else 15),1600)
            a,b,c,d,u,v,h,l,t=pool[:,ix:ix+ct]
            m=(a+f*.011)%1
            q=m*(len(path)-1)
            i=np.minimum(q.astype(int),len(path)-2)
            base=path[i];vec=path[i+1]-base
            x,y,w=(base+(q-i)[:,None]*vec).T
            phi=np.arctan2(vec[:,1],vec[:,0])
            jitter=(b+c+d-1.5)*(.017+.054*m+.012*u)*(.65 if not fire else 1)
            jitter+=.004*np.sin(l*41+f*.29)
            mag=v*m+.4
            opacity=opacity*np.minimum(1.,np.minimum(m,1.-m)*16.)
            size=(.0023+.005*h**2)*mag
            add(x+np.sin(phi)*jitter,y-np.cos(phi)*jitter,size*(2.35+1.35*u),size*.81,phi,
                (1.,.34+.45*u,.19+.33*t) if fire else (.93,.65,1.),(.84+t*1.15)*opacity)
    if 3054<=f<3629:
        flyby(f,add)
        # The field pans across the gap. Exposure follows the projected velocity.
        a,b,c,d,u,v,h,l,t=pool[:,:1110]
        warm=ease(f,3310,3344)
        depth=.46+1.35*c*c
        x=((a+.008*(f-3162)*depth)%1-.5)*2.1
        bank=np.interp(f,[3054,3130,3162,3200,3275,3330,3426,3480,3540,3629],
                       [.18,.38,.17,-.37,.25,.0,.79,1.12,-.36,-.48])
        y=(b-.5)*1.18+bank*x*.37+.071*np.sin((f-3162)*.048+d*22.)
        angle=bank-.32*x
        w=(.003+.005*t)*depth
        tint=(np.where(u<.22,.36+.61*warm,.97),np.where(u>.84,.56,.939),np.where(u<.22,.96,.82-.35*warm))
        add(x,y,w*2.4,w*.72,angle,tint,(.27+.46*l)*ease(f,3054,3069)*ease(f,3628,3605),13)
    if 1733<=f<2261:
        plumes(f,add,pool)
    return np.vstack(layers).astype('f') if layers else np.empty((0,16),'f')

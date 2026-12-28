"""Perspective floor in the 52-second passage.
A rotating reveal traverses the complete circle, visiting one raised key at a time.
X is lateral, Z points toward the lens. The focal length is in screen heights.
"""
from math import pi,cos,sin,hypot
import numpy as np
from motion import evaluate

# Time, viewer distance, plane centre, tip of the circular reveal, radius of the star.
TRACK=np.array([
 [1552,1.116,831,207,126],[1559,1.098,786,202,115],[1564,1.05,733,186,107],
 [1569,1.039,716,148,102],[1574,1.026,713,121,101],[1577,1.016,714,103,101],
 [1582,1.,717,80,102],[1586,.98,718,58,104],[1592,.949,720,32,106],[1599,.914,724,4,110],
 [1605,.882,729,-10,114],[1610,.857,732,-21,117],[1616,.827,736,-36,121],
 [1621,.798,741,-48,125],[1627,.762,746,-65,129],[1631,.743,749,-84,132],
 [1636,.724,751,-115,135],[1640,.707,753,-136,138],[1648,.684,756,-160,143],
 [1658,.666,759,-183,147],[1668,.659,766,-194,146]],float)

# Inner and outer ends of the visible rectangular outlines measured on the levelled floor.
# Each tuple is (azimuth in degrees, inside, outside, total width).
KEYS=[
 (186,.58,1.19,.131),(181,.316,1.035,.116),(177,.502,1.012,.13),
 (171,.608,1.32,.121),(166,.74,1.254,.119),(161,.57,1.16,.128),
 (155,.66,1.335,.13),(150,.51,1.31,.122),(145,.58,1.32,.13),
 (140,.584,1.25,.144),(135,.536,1.281,.118),(130,.595,1.121,.121),
 (124,.49,1.169,.118),(119,.671,1.385,.14),(113,.438,1.084,.122),
 (107,.522,1.114,.114),(102,.443,1.11,.114),(95,.779,1.32,.132),
 (93.5,.526,1.127,.116),(89.6,.747,1.429,.135),(81.8,.713,1.476,.125),
 (76,.706,1.482,.124),(68,.492,1.184,.119),(63,.604,1.317,.111),
 (58,.623,1.328,.125),(53,.542,1.127,.133),(47,.679,1.274,.119),
 (42,.751,1.345,.117),(36,.472,1.09,.118),(31,.61,1.231,.119),
 (25,.404,1.071,.13),(20,.471,1.129,.111),(15,.734,1.222,.123),
 (10,.662,1.369,.127),(5,.421,1.057,.11),(0,.608,1.176,.12),
 (-5,.501,1.09,.118),(-11,.612,1.335,.112),(-16,.496,1.273,.115),
 (-21,.534,1.203,.112),(-26,.564,1.135,.1),(-32,.631,1.211,.126),
 (-37,.592,1.291,.123),(-43,.612,1.083,.115),(-48,.725,1.229,.109),
 (-53,.602,1.176,.118),(-59,.451,.991,.11),(-65,.41,1.035,.118),
 (-70,.285,1.058,.122),(-75,.47,1.121,.106),(-80,.39,1.032,.108),
 (-86,.536,1.215,.122),(-91,.582,1.205,.122),(-97,.383,1.089,.134),
 (-102,.489,1.106,.112),(-108,.422,1.184,.127),(-113,.26,1.033,.12),
 (-119,.485,1.27,.118),(-125,.321,.944,.124),(-130,.463,1.152,.123),
 (-135,.48,1.162,.117),(-141,.421,1.235,.132),(-146,.437,1.232,.129),
 (-152,.492,1.19,.106),(-157,.392,1.158,.122),(-163,.582,1.158,.127),
 (-168,.52,1.083,.132),(-173,.37,1.124,.113)]
def smooth(a):
    x=max(0.,min(1.,a))
    return x*x*(3.-2.*x)
def camera(t):
    return evaluate(TRACK[:,0],TRACK[:,1:],np.array([t]))[0]
def orbit(layer,t):
    dist,center,end,radius=camera(t)
    strength=smooth((1670.-t)/9.)
    # The plane changes its pitch relative to the camera. The near edge may leave the frame.
    def project(x,z):
        denom=max(.101,dist-.555*z)
        return .6213*x/denom,(center-540)*dist/(1080*denom)
    def edge(a,b,w,c,alpha):
        length=hypot(b[1]-a[1],b[0]-a[0])
        if length<1e-7:return
        normal=(-(b[1]-a[1])/length*w,(b[0]-a[0])/length*w)
        p=project(*a);q=project(*b)
        if min(p[1],q[1])>.517 or min(p[0],q[0])>.907 or max(p[0],q[0])<-.907:return
        def width(xy,at):
            px=project(xy[0]+normal[0],xy[1]+normal[1])
            return max(.00082,abs((px[0]-at[0])*(q[1]-p[1])-(px[1]-at[1])*(q[0]-p[0]))/max(.00001,hypot(q[0]-p[0],q[1]-p[1])))
        u,v=width(a,p),width(b,q)
        layer.line(p,q,u*3.5,(.739,.636,1.16),.119*alpha,v*3.5)
        layer.line(p,q,u,c,alpha,v)
    for i,(deg,inner,outer,width) in enumerate(KEYS):
        growth=smooth((deg-end+4.8)/6.4)
        if growth==0:continue
        phi=deg*pi/180+layer.turn
        x,z=cos(phi),sin(phi)
        # Key ends follow the reveal. In the distance thinner wire edges overlap.
        radius0=(inner+(1.-growth)*.18)*layer.mag
        radius1=(inner+(1.-growth)*.18+growth*(outer-inner))*layer.mag
        def corner(r,s):
            return (x*r-s*z*width*.5,z*r+s*x*width*.5)
        pts=[corner(radius0,-1),corner(radius0,1),corner(radius1,1),corner(radius1,-1)]
        for j,pt in enumerate(pts):
            edge(pts[j-1],pt,.0066,(1.42,1.344,1.83),strength*growth)
    # The moving light is attached to the current extremity of the radial sequence.
    if 1560<t<1658:
        phase=end*pi/180+layer.turn
        x,y=project(.832*cos(phase),.832*sin(phase))
        layer.obj(7,x,y,.083,.057,c=(1.14,1.04,1.32),a=.47*strength)
    # These shafts and the floor are behind the star.
    if t<1660:
        y=(np.interp(t,[1552,1563,1574,1658],[744,642,628,629])-540)/1080
        layer.obj(7,0.,y,.131,c=(.796,.774,1.02),a=.23)
        layer.star(0.,y,radius/1047.,(1.39,1.414,1.543),pi*.531)

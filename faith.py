"""Glauben. The 30 Hz framing chart and the audio clock are independent.
All angular values in the chart are unwrapped clockwise within each take.
No samples cross the wipe cuts. Frame 1148 is output frame 2296.
"""
import numpy as np
from math import sin,cos,pi,radians
from geometry import table,ease,W
from camera import motion_keys

BPM=200.
BEAT=30*60/BPM
DIAL=table('glauben')
TAKES=np.split(DIAL,np.flatnonzero(np.diff(DIAL[:,0])>BEAT)+1)
# The first take anticipates the strongest audio transients. The returns
# use a different phase. Keep the authored lead time across each cut.
TURN_BEATS=tuple(start+BEAT*j for start,count in ((1126,3),(1191,4),(1272,7)) for j in range(count))
ARROWS=(1246,1250,1252,1254,1256,1258)

def pose(f):
    take=TAKES[0 if f<1190 else 1 if f<1261 else 2]
    return motion_keys(f,take)

def dial(scene,f):
    x,y,r,theta,kick,shutter,aspect,roll=pose(f)
    x/=1080
    y/=1080
    r*=scene.mag/1080
    roll=radians(roll)
    # Rotate in the plane first, then project the entire face including the type.
    ink=(.956,.956,.96)
    scene.obj(18,x,y,1.42*r,1.42*r*aspect,roll,ink,u=radians(theta)+scene.turn,
              v=radians(shutter),rect=(kick,0.,0.,0.))
    scene.obj(20,x-.003*r,y+.008*r*aspect,.8742*r,.163*r*aspect,roll,ink,
              u=kick,rect=scene.glyphs[1,'Glauben'])

def crosses(scene,f):
    x=motion_keys(f,[(1153,-1.31),(1154,-.144),(1155,-.024),(1156,.005),
         (1185,.005),(1186,-.006),(1187,-.045),(1188,-.137),(1189,-.34),
         (1190,-1.20),(1191,-1.62)])[0]
    a,r=motion_keys(f,[(1153,0,.187),(1154,0,.24),(1155,0,.251),(1156,0,.237),
         (1157,0,.21),(1158,.5,.21),(1159,2.4,.21),(1160,6.4,.21),(1161,15,.21),
         (1162,40.3,.21),(1163,58.7,.21),(1164,61,.21),(1165,57.1,.21),(1166,42.9,.21),
         (1167,31.9,.21),(1168,29.9,.21),(1169,32,.21),(1170,39.7,.21),(1171,44.9,.21),(1172,45,.21),(1178,45,.21),(1179,45,.215),
         (1180,45,.232),(1181,45,.201),(1182,45,.018),(1183,45,0)])
    if f>=1164.5:
        a2=radians(motion_keys(f,[(1164,0),(1168,0),(1172,15),(1174,58.8),
            (1175,60.8),(1176,57.2),(1177,43),(1178,31.8),(1179,30),
            (1180,31.9),(1181,39.7),(1182,45)])[0])
        for j in (-1,1):
            for k in (-1,1):
                for X,Y in [(.219,.338),(.339,.169),(.446,.423)]:
                    yy=Y*k
                    xx=X*j+x-.007*(1-k)
                    if yy>min(.48,.23*(f-1164)) or (1172.7<=f<1173.6 and xx<.39):continue
                    tint=(.421,.344,.064) if f<1173 else W
                    scene.obj(8,xx,yy,.092,ang=a2,c=tint,u=.181,a=1.-.75*ease(f,1186,1190))
    ink=(.39,.322,.058) if 1164<=f<1173.5 else W
    show=1.-ease(f,1172.4,1173.)*ease(f,1173.63,1173.)
    scene.obj(8,x,-.001,r,ang=radians(a),c=ink,u=.182,a=show)

    if f>1181:
        size,face=motion_keys(f,[(1181,0,0),(1182,.136,.009),(1183,.237,.035),
              (1184,.273,.144),(1185,.286,.176),(1187,.306,.198),(1189,.312,.202),
              (1191,.312,.202)])
        scene.disk(x,-.002,size,(1.16,.378,.845),ease(f,1190.4,1189.))
        scene.face(x,-.002,face,-.315*ease(f,1188,1183)+.095*ease(f,1185,1189))

def arrows(scene,f):
    if f<1236:
        x=motion_keys(f,[(1227,1240),(1228,545),(1229,-60),(1230,-380),
             (1231,-559),(1232,-661),(1233,-731),(1234,-774),(1235,-802),(1236,-817)])[0]
        for k in (-1,0,1):scene.obj(19,x/1080,k*.255+.007,.154,ang=0,u=-pi*.5)
        return
    phase=sum(ease(f,h-.87,h+.87) for h in ARROWS)
    a=.5*pi*(phase-1)
    step,off=motion_keys(f,[(1236,146,0),(1237,225,0),(1238,258,0),(1239,277,0),
         (1240,287,0),(1241,293,0),(1243,297,0),(1245,298,0),(1259,298,0),
         (1260,298,25),(1261,298,139),(1262,298,900),(1263,298,1940)])
    blur=abs(sin(phase*pi))
    for j in range(8):
        x=(-803+step*j+off+13*sin(a))/1080.
        if x>1.05:break
        for k in (-1,0,1):
            y=(7+k*275-13*cos(a))/1080.
            exposure=(.04+.10*ease(f,1237,1236))*min(1,j/4)*ease(f,1239,1237)
            scene.obj(19,x,y,.154,u=a,v=blur*1.44,rect=(exposure,0.,0.,0.))

def draw(scene,f):
    if 1153<=f<1191:crosses(scene,f)
    if 1227.5<=f<1263:arrows(scene,f)
    if f<1153 or 1190<=f<1228 or 1261.5<=f<1379:dial(scene,f)

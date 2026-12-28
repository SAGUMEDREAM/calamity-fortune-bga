"""Parametric shot choreography and batched sprite geometry."""
from camera import *
from timeline import FRAGMENTS,current_fragment

class Symbols:
    def __init__(self,f,glyphs,cfg):
        self.f=f;self.glyphs=glyphs;self.batches=[]
        self.cam=view(f)
        self.turn=cfg['angle']*pi/180
        self.mag=cfg['radius']
        self.gain=cfg['symbols']
    def obj(self,k,x,y,r,h=None,ang=0,c=W,a=1.,u=0.,v=0.,rect=(0.,0.,0.,0.)):
        if h is None:h=r
        if r<=.0001 or h<=.0001 or a<=.001:return
        self.batches.append([x,y,r,h,ang,k,u,v,*c,min(a,1.),*rect])
    def disk(self,x,y,r,c=W,a=1):self.obj(1,x,y,r*self.mag,c=c,a=a)
    def star(self,x,y,r,c=W,phi=-pi/2,a=1.):
        self.obj(2,x,y,r*self.mag,ang=phi+pi/2+self.turn,c=c,a=a)
    def face(self,x,y,r,ang=0):self.obj(9,x,y,r*self.mag,ang=ang+self.turn)
    def line(self,p,q,w,c=W,a=1,w2=None):
        x,y=p;X,Y=q
        m=hypot(X-x,Y-y)*.5
        w2=w if w2 is None else w2
        v=max(w,w2)+.0012
        self.obj(3,(x+X)*.5,(y+Y)*.5,m+v,v,atan2(Y-y,X-x),c,a,m,w,(w2,0,0,0))
    def ring(self,x,y,r,w,c=W,a=1.):self.obj(5,x,y,r*self.mag,c=c,a=a,u=w/max(.0001,r))
    def lens(self,x,y,r=.35,c=(.64,.74,1.4),a=1.):
        self.obj(12,x,y,r,.32*r,c=c,a=a)
        self.obj(7,x,y,r*.23,c=c,a=a)
    def text(self,word,x,y,w,h,c=W,ang=0.,alpha=1.,style=0):
        if not word:return
        self.obj(6,x,y,w/2,h/2,ang,c,alpha,rect=self.glyphs[style,word])
    def letters(self,word,x,y,gap,h,c=W,ang=0.,style=0,scatter=0.,phase=0.,alpha=1.):
        for i,ch in enumerate(word):
            if ch==' ':continue
            dx=(i-(len(word)-1)/2)*gap+scatter*cos(2.389*i+phase)*.37
            dy=scatter*sin(7.964*i+phase)
            dx,dy=turn(dx,dy,ang)
            rect=self.glyphs[style,ch]
            hh=h*(.77 if ch.islower() and ch not in 'fhdlkty' else 1.)
            self.text(ch,x+dx,y+dy,min(abs(gap)*.96,hh*rect[2]/rect[3]),hh,c,ang+scatter*6.*sin(i*3.19+phase),alpha,style)
    def title(self,x,y,w,ang=0,c=W,alpha=1.,style=0):
        for j,word in enumerate(('Calamity','Fortune')):
            dx,dy=turn(0,(j-.5)*w*.213,ang)
            self.text(word,x+dx,y+dy,w*(1.-.087*j),w*(.234-.031*j),c,ang,alpha,style)
    def constellation(self,count,r,s,a,c=W,x=0.,y=0.,alpha=1.):
        for j in range(count):
            theta=T*j/count+a+self.turn
            dx,dy=polar(theta,r*self.mag)
            self.star(x+dx,y+dy,s,c,theta+pi*.15,alpha)
    def tracked(self,c=W,scale=1.,minimum=.044):
        for ident,alpha,x,y,r,phi in STARS.get(round(self.f*2),[]):
            a=ease(r,minimum*.62,minimum*1.14)
            self.star(x,y,r*scale,c,phi,alpha*a)
    def counter(self):
        f=self.f;g=2.67*(f-37.)
        if f>=74 or f<37:return
        x=0 if g<10 else -.185
        for j,n in enumerate(str(int(g))):
            xx=x+j*.374
            d=int(n)
            k=.32+.63*ease(f,39,45)
            for b in (-1,1):
                self.text(str((d+b)%10),xx,b*.389,.32,.48,(.53,1.,.81),alpha=.26*k,style=1)
                self.obj(14,xx,b*.375,.136,.338,c=(.51,1.,.765),a=.273*k)
            self.text(n,xx,0.,.333,.524,(.918,1.,.949),alpha=ease(f,36.8,40.2),style=1)
    def intro(self):
        f=self.f
        if 110<=f<148:
            if f<137:
                self.tracked((1.,.795,.213),1.15,.04)
            else:
                x,y,r=kf(f,[(137,0,0,.223),(140,0,0,.385),(145,0,-.062,.385),(148,-.54,-.68,.235)])
                self.constellation(4,.306+.306*ease(f,137,142),.082,-.726,(1.,.854,.188))
                self.face(x,y,r,.152+.152*sin(f*.37))
            return
        if 180<=f<210:
            cx,cy,r=kf(f,[(180,.751,.41,.509),(188,.255,.113,.464),(199,.151,.091,.439),(204,0,0,.434),(206,0,0,.435),(208,0,0,.6),(210,-.42,-.63,1.03)])
            pts=[(cx+r*sin(-4*pi*i/5+self.turn),cy-r*cos(-4*pi*i/5+self.turn)) for i in range(6)]
            age=(f-181.)/4.53
            for j,(p,q) in enumerate(zip(pts,pts[1:])):
                if age<=j:break
                p2=tuple(np.array(p)+(np.array(q)-p)*sat(age-j))
                self.line(p,p2,.016,(1.,.938,.469))
                if j<=age<j+1:self.lens(*p2,.207,(2.8,.57,.063))
            return
        if f>=286.5:
            rr,offx,offy,rot=kf(f,[(286.5,1.12,.634,.413,.39),(288,.5,.074,.14,.092),(289,.476,.04,0,0),(291,.421,0,0,0)])
            points=[]
            for i in range(10):
                a=rot+i*T/10.
                r=rr*(.488 if i%2 else 1.)
                points.append((offx+sin(a)*r,offy-cos(a)*r))
            for i,p in enumerate(points):self.line(points[i-1],p,.009)
            colors=[(1,.51,.51),(1,.74,.77),(.98,.57,1.),(.67,.65,1.),(.43,1,.97),(.59,1,.42),(1,1,.25),(.98,.5,.73),(.55,1,.33),(1,.86,.57)]
            for i,p in enumerate(points):self.disk(*p,rr*.093,colors[i])
            return
        marks=[
            (80,92,(1,.881,.517),-1.80,0.),(103,109,(1.,.498,.499),.1,0.),
            (156,166,(1.,.629,.87),-1.136,3.065),(173,179,(.838,.39,1.),0.,0.),
            (210,222,(.613,.992,1.),-2.998,2.45),(228,242,(.546,1.,.545),-2.41,-.46),
            (244,259,(.984,1.,.488),2.72,-1.53),(264,276,(1.,.478,.878),2.24,.798),
            (281,287,(.601,1.,.49),1.253,.39)]
        for start,end,c,a,b in marks:
            if start<=f<end:
                _,x,y,r,*_=sample(BALL,min(f,end-1)-80)
                if start==80:
                    y,r=kf(f,[(80,.0,.0),(83,.042,.231),(85,.04,.325),(87,.062,.297),(89,.221,.26),(91,.534,.23)])
                    x=.053+.118*ease(f,87,92)
                    self.lens(.116,-.424,.312,(.5,1.06,.94),ease(f,90,82))
                    if f<89:a=0
                if start==173:
                    x,y,r=kf(f,[(173,.03,.04,.25),(174,.00,.03,.327),(175,-.39,-.034,.291),(176,-.76,-.09,.245),(177,-1.18,-.14,.19)])
                if start==244:
                    a=2.72+1.26*ease(f,248,252)
                    b=-1.53-.83*ease(f,248,252)
                if start==228:
                    a=-.63-1.78*ease(f,230,234)
                    b=1.17-1.63*ease(f,230,234)
                if start==264:a=-2.39-1.653*ease(f,267,271)
                for angle in [a,b]:
                    if angle==0:continue
                    L=1.17*ease(f,start-2,start+3)
                    if angle==b:L*=ease(f,start+1,start+5)
                    self.line((x,y),(x+cos(angle)*L,y+sin(angle)*L),.0485)
                self.disk(x,y,r,c)
                return
        for start,end,a,x,y,u,v in [(91,103,1.248,.06,.343,0,.076),(148,156,2.991,-.66,.36,.171,.073),(166,173,1.965,-.19,.416,.21,-.088),(222,228,-.785,.564,-.398,-.08,.123),(242,244,-.44,-.57,.14,.11,-.125),(259,264,.828,.335,.297,-.067,-.052),(276,281,1.24,-.057,.266,-.139,-.152)]:
            if start<=f<end:
                k=ease(f,start,end-1);x+=k*(u-x);y+=k*(v-y)
                self.line((x,y),(x+1.24*cos(a),y+1.24*sin(a)),.049)
    def opening(self):
        f=self.f
        if f<297:self.star(0,0,.427-.118*ease(f,291,297))
        elif f<326:
            c=(.151,.018,.092) if f<305 else W if f<317 else (.93,.317,.363)
            if f<300:self.star(0,0,.31-.18*ease(f,297,300),c)
            if f<311:self.disk(0,0,.136*ease(f,311,307),c)
            rr=.43*ease(f,308,316)+.094*ease(f,316,326)
            self.ring(0,0,rr,max(.002,.119*(1-ease(f,310,323))),c)
            self.constellation(3,.259*ease(f,297,301)*(1-ease(f,315,320)),.077*ease(f,326,320),-pi/2+T*ease(f,302,314),c)
        else:
            color=(.849,.226,.254) if f<331 else W
            if f<346:
                w=.809-.384*ease(f,331,336)
                self.title(0,0,w,0,color)
                if 334<=f<=343:self.ring(0,0,.05+(f-334)*.149,max(.001,.124*(1-ease(f,336,341))),W,.85)
            else:
                k=ease(f,351,358)
                for j,word in enumerate(['Calamity','Fortune']):
                    self.letters(word,0.,(j-.5)*.116,.162,.097*(1.-.84*k),W,scatter=k*.25,phase=f*.52,alpha=1.-k)
    def trails(self):
        f=self.f
        fire=f>=1700.
        for branch,fade in ribbons(f):
            if not fire:
                color=(.89,.846,1.27) if f<790 else (1.32,.91,1.64)
            else:color=(1.74,1.003,.82)
            if len(branch)>=3:
                padded=np.vstack((branch[:1],branch,branch[-1:]))
                smooth=np.empty((2*len(branch)-1,3))
                smooth[::2]=branch
                smooth[1::2]=.5625*(branch[1:]+branch[:-1])-.0625*(padded[:-3]+padded[3:])
                branch=smooth
            for j,(u,v) in enumerate(zip(branch,branch[1:])):
                a,b,w=u;x,y,r=v
                factor=.69 if not fire else .61
                w=min(.018,w*factor);r=min(.018,r*factor)
                self.line((a,b),(x,y),w,color,fade,r)
                if fire or f>790:self.line((a,b),(x,y),w*2.47,(1.,.284,.614) if fire else (.527,.442,1.),.143*fade,r*2.47)
            if fire:
                x,y,w=branch[0]
                self.obj(7,x,y,.058,c=(1.43,.56,.38),a=.76*fade)
                x,y,w=branch[-1]
                self.obj(7,x,y,.037,c=(1.67,.65,.62),a=.87*fade)
        if not fire:
            self.tracked(scale=1.018,minimum=.038 if f<770 else .041)
            if f>790:
                x,y,alpha=sample(HEAD,f)
                self.lens(x,y,.39,a=alpha)
        if f>1036 and f<1045:self.lens(.0,0.,.18+.124*(f-1036),a=ease(f,1036,1044))
    def nightmares(self):
        f=self.f
        if f<659:
            self.star(.113*sin((f-654.)*.25),.018*(f-654.)**2-.104,.124,phi=.24*f)
            return
        if f>=794:
            off=.132+max(0,f-795)*.162
            for i in range(4):self.face(off-1.778*i,.052,.241*ease(f,819,806),.268+.117*(f-795))
            if f>798:
                u=np.linspace(-1,1,51)
                ps=list(zip(u,.306*np.cos(4.93*(u+1.19-.153*(f-805)))))
                for a,b in zip(ps,ps[1:]):self.line(a,b,.015,(.95,.82,1.),ease(f,798,806)*ease(f,827,819))
            self.trails()
            return
        k=ease(f,661,677)
        inverse=659<=f<668 or 681<=f<695 or 723<=f<732 or 768<=f<786
        color=(.067,.086,.149) if inverse else W
        if f<690:
            ang=-.826-.047*(f-665)
            radius=.345+.24*ease(f,659,665)+.294*k
            for i in range(4):
                a=ang+i*pi/2
                dx,dy=polar(a,radius)
                self.text('Alptraum',dx-.237*k,dy+.315*k,.812,.156,color,a)
        if 677<=f<716:
            self.text('Konflikt',-.17-.62*ease(f,692,714),.127+.286*ease(f,681,714),.882,.155,color,-.61+.048*(f-682))
        if 723<=f<757:
            a=.058*(f-729)
            self.text('Verzweiflung',.176-.587*ease(f,729,758),-.018-.257*ease(f,729,758),1.,.122,color,a)
        if 752<=f<779:
            for j in range(5):
                a=(j/5)*T-.026*(f-754)
                dx,dy=polar(a,.416*ease(f,751,759))
                self.text('Ausfall',dx-.384,dy-.482*ease(f,759,776),.514,.108,color,a)
                self.star(dx*1.72-.384,dy*1.72-.482*ease(f,759,776),.067,color,a)
        if f>=767:
            t=ease(f,773,790)
            self.text('Schmerz',-.158*t,-.373*t,.627,.104,color,.59*t-.34)
        if f>=786:self.face(.131,.047,.24*ease(f,784,789),-.34+.079*(f-786))
        elif f<712 or f>722:
            x,y,r=kf(f,[(659,0,0,.011),(664,0,0,.28),(668,.021,0,.044),(674,.136,-.154,.104),(681,.129,-.139,.363),(686,.137,.007,.373),(695,.105,-.293,.04),(700,.143,-.093,.32),(709,.141,.093,.01),(723,-.084,.137,.39),(735,.14,.285,.01),(739,.16,.267,.026),(746,.175,.097,.218),(753,.147,.079,.063),(760,.217,.244,.026),(766,.111,.283,.281),(778,.145,.171,.21),(785,.143,.123,.144)])
            self.constellation(5,r,.071,.126*f,color,x,y)
        else:self.lens(.0,.13,.236,(1.16,.64,.61))

    def fortune(self):
        f=self.f
        if f<1081.:
            ink=D if f<1052 or f>=1058 and f<1073 else W
            radius,ang=kf(f,[(1044,.08,-.2),(1047,.33,.0),(1053,.217,1.2),(1058,.112,1.49),(1066,.327,1.61),(1072,.44,1.69),(1078,.171,2.84)])
            self.constellation(6,radius,.068,ang,ink,alpha=ease(f,1079,1070))
            if f>=1058:
                s=ease(f,1061,1069)
                self.letters('Vermögen',0.,0.,.074+.107*s,.094+.041*s,ink,scatter=.234*ease(f,1071,1076),phase=f*.63,alpha=ease(f,1079,1074))
        elif f<1102:
            a,z=kf(f,[(1081,.412,1.29),(1085,.234,.676),(1089,-.229,.519),(1094,.057,.316),(1098,0,.28),(1101,0,.295)])
            self.title(0,0,z,a,D if f<1086 else W)
        else:
            for j,word in enumerate(('Calamity','Fortune')):
                self.letters(word,0.,(j-.5)*.091,.144+.008*(f-1102),max(.005,.064-.0061*(f-1102)),D if f>=1107 else W,scatter=.032,phase=f*.78,alpha=ease(f,1113,1108))
    def faith(self):
        f=self.f
        if 1155<=f<1191:
            ink=(.365,.305,.075) if 1165<=f<1174 else W
            a=ease(f,1159,1167)*.535+.25*ease(f,1167,1175)
            self.obj(8,0,0,.237,ang=a,c=ink,u=.17)
            if f>=1165:
                for j in range(4):
                    for k in range(3):
                        x=(.212+.11*k)*(-1 if j&1 else 1)
                        y=(.399-.124*k)*(-1 if j<2 else 1)
                        self.obj(8,x,y,.095,ang=.778*ease(f,1170,1179),c=ink,u=.215)
            if f>=1179:
                s=ease(f,1179,1185)*ease(f,1191,1186)
                self.disk(0,0,.31*s,(1.,.18,.729))
                self.face(0,0,.155*s,.22*sin(f))
            return
        if 1227<=f<1265:
            a=kf(f,[(1227,-1.57),(1242,-1.57),(1246,0),(1251,0),(1254,3.14),(1259,3.14),(1261,1.57)])[0]
            off=(1-ease(f,1228,1235))*1.62+ease(f,1259,1265)*1.86
            for j in range(9):
                for k in (-1,0,1):self.obj(10,(j-4)*.276+off,k*.274,.091,.096,a,W)
            return
        if f<1374:
            ang=.7854*(floor((f-1114.)/9.)+ease((f-1114.)%9.,6.,9.))+.075*(f-1114)
            r=.291+.051*ease(f,1128,1117)-.176*ease(f,1292,1322)
            r*=self.mag
            q=ease(f,1338,1348)
            x,y=.14*q,.12*q
            # Settle into the ellipse modulo its fourfold symmetry, not the entire rotation history.
            target=round((.7854*25+.075*(1340-1114))/(pi/2))*pi/2-.187
            self.obj(15,x,y,r,r*(1.-.613*q),ang*(1-q)+target*q+self.turn)
            self.text('Glauben',x,y,.403*r/.291,.091*r/.291*(1.-.55*q),W,-.182*q,style=1)
        if f>=1371:
            a=.26*(f-1371.)
            x,y=polar(a,.453-.01*(f-1371))
            self.lens(x,y,.49)
    def fall(self):
        f=self.f
        if f<1552:
            y,r=kf(f,[(1407,-.474,.135),(1411,-.37,.131),(1428,-.277,.116),(1455,-.216,.108),(1494,-.135,.101),(1529,.0,.101),(1552,.298,.11)])
            self.star(0.,y,r,phi=(f-1412.)*.082-1.61)
            if f<1414:self.line((0.,y),(0.,.16),.021,(.82,.865,1.),.38)
        elif f<1660:
            self.star(0.,.04,.092+.027*ease(f,1554,1657),phi=.076*f)
            self.lens(.0,.034,.224,(.56,.54,.81))
            a=pi*ease(f,1571,1591)
            self.lens(-.672*cos(a),.173+.121*sin(a),.38,(.944,.65,1.22),ease(f,1564,1570)*ease(f,1599,1592))
            for j in (-1,1):
                self.line((j*.035,.046),(j*.035,.607),.009,(.79,.711,1.),ease(f,1571,1589))
        else:
            offset=(max(0,f-1702)*.078*ease(f,1702,1708))%1
            for j in (0,-1):
                self.constellation(6,.266,.052+.056*ease(f,1681,1669),.049*f,W,0.,-.036+offset+j)
            self.lens(.0,.28,.4,(.65,.37,.3),ease(f,1707,1723))
    def verse(self):
        f=self.f
        self.trails()
        phrases=FRAGMENTS
        idx=current_fragment(f*2)
        for ident,opacity,x,y,w,h,theta,lines,count,left in WORDS.get(round(f*2),[]):
            h=min(h/lines,.205)
            for row in range(int(lines)):
                # The orientation, row count and clipping side stay attached to the same sign.
                dx,dy=turn(0,(row-.5*(lines-1))*h,theta)
                change=ease(f,phrases[idx][0]-.01,phrases[idx][0]+1.55) if idx else 1.
                for j,gain in ((idx,change),(idx-1,1-change)):
                    if gain<.001:continue
                    word=phrases[max(0,j-row)][1]
                    size=min(len(word),int(count))
                    word=word[-size:] if left else word[:size]
                    self.letters(word,x+dx,y+dy,w/size,h,(1.14,1.17,1.36),theta,alpha=opacity*gain)
        if 2216<=f<2225:self.disk(.0,-.291,.117)
        for t,_,_ in FLARES:
            if abs(f-t)<8:
                x,y=focus(f)
                e=exp(-((f-t)/3.9)**2)*ease(abs(f-t),8,6)*.78
                self.obj(7,x,y,.552,c=(2.91,1.41,2.67),a=e)
                self.lens(x,y,.72,(1.,.74,1.5),e)
    def panes(self):
        f=self.f
        if f<2266:
            self.verse()
            r=.856-.065*(f-2261)
            for j in [-1,1]:
                for s in [0,.046]:self.line((j*(r-s),-.54),(j*(r-s),.54),.012)
            return
        if f<2321:
            neg=f>=2298
            center=ease(f,2310,2318.5)
            a=.558*ease(f,2292,2304)
            base=.5-.361*ease(f,2263,2278)
            scale=base if not neg else .084
            for c in (0,1):
                cx=-1.834*center+c*1.834
                if f>=2318.5:cx+=.29*(f-2318.5)
                if neg:
                    self.obj(11,cx,0,.253,.253,a+.31*(f-2317.),W,ease(f,2316.8,2320.2),v=.102)
                    self.disk(cx,0.,.485,(.356,.333,.364),ease(f,2310,2302))
                    self.ring(cx,0.,.482+.19*ease(f,2298,2312),.026,(.384,.361,.4),ease(f,2298,2307)*ease(f,2319,2315))
                for i in [-1,0,1]:
                    for j in [-1,0,1]:
                        appear=ease(f,2281,2285) if i*j else ease(f,2273,2277) if i or j else 1.
                        if appear<=.001:continue
                        k=a if neg else a*(1-abs(i)*.257)
                        dx,dy=turn(i*scale*2.31*appear,j*scale*2.31*appear,a)
                        x=cx+dx;y=dy
                        if neg:self.obj(14,x,y,scale,scale,k,(.018,.013,.038),ease(f,2320.5,2316.5))
                        else:
                            self.obj(11,x,y,scale,scale,k,W,v=.068)
                            self.obj(14,x,y,scale*.76,scale*.76,k,(.133,.083,.139))
                            for b in (-1,1):
                                v=scale*.697
                                self.line((x-v,y+v*.64+b*.156*v),(x+v*.54,y-v+b*.14*v),scale*.037,(1,.652,.735))
                            self.letters('SICH',x-.16*scale,y+.05*scale,.268*scale,.379*scale,W,k-.46)
            return
        if f<2369:
            a,r,x,y=kf(f,[(2320,1.34,.25,.436,0),(2321,1.84,.254,.725,0),(2322.5,1.14,.279,-.53,.05),(2324,.785,.283,-.61,.068),(2327,.193,.271,-.315,.031),(2332,-.694,.269,.131,0),(2341,0,.287,.0,.027),(2346,-.143,.315,0,.026),(2354,-.821,.329,.13,-.011),(2361,-1.164,.344,.082,-.035),(2369,-1.571,.414,0,0)])
            if f<2322.5:
                x=.725+.29*(f-2321)+.04*(f-2321)**2
                for n in range(2):self.obj(11,x-1.78*n,0.,r,r,a,W,v=.103)
                return
            for j in range(2):
                if j and f<2342:continue
                dx,dy=polar(a,-j*r*2.07)
                self.obj(11,x+dx,y+dy,r,r,a,W,u=j,v=.103)
            return
        if f>=2442:return
        neg=f>=2436
        ink=W if neg else (.014,.009,.027)
        # The whole domino chain is animated in local grid coordinates. The pivot
        # moves off screen, but the other cards stay on the same rotating lattice.
        x,y,a,r=grid_at(f)
        s=2.07*r
        cards=[(3,2,2366,0),(3,3,2371,0),(2,2,2377,pi/2),(2,1,2380,pi/2),
               (2,0,2384,pi),(1,1,2388,0),(1,0,2390,pi/2),(0,0,2392,pi/2),
               (-1,0,2400,pi/2),(-2,0,2410,pi/2),(3,0,2413,pi/2)]
        for i,(dx,dy,start,rot) in enumerate(cards):
            scale=ease(f,start,start+2.9)
            if scale<=0:continue
            if i in (1,2,3,5):scale*=ease(f,2418.,2412.)
            if i==4:scale*=ease(f,2415.,2411.)
            if i==10:scale*=ease(f,2417,2421)
            if i==2 or i==5:rot+=pi*ease(f,2397,2406)
            X,Y=turn(dx*s,dy*s,a)
            self.obj(11,x+X,y+Y,r,r*scale,a,ink,u=0,v=.179 if neg else .664)
            if not i:
                self.face(x+X,y+Y,r*(.385+.301*ease(f,2370,2376)),a)
            elif scale>.01:self.obj(16,x+X,y+Y,r,r*scale,a+rot,ink,v=.179 if neg else .664)
        u=ease(f,2404,2410)
        X,Y=turn((-.91+2.64*ease(f,2408,2436))*s,-s,a)
        self.obj(11,x+X,y+Y,r,r*u,a,ink,u=1,v=.179 if neg else .664)
        # Rolling card joins the row before its neighbour unfolds.
        X,Y=turn(2*s,0.,a)
        self.obj(11,x+X,y+Y,r,r*ease(f,2411.,2415.),a-pi/2,ink,u=1,v=.179 if neg else .664)
    def dark(self):
        f=self.f
        age=(f-2449)%18.06
        j=floor((f-2449)/18.06)
        a=.61*j
        x,y=polar(a,.273*ease(f,2449,2478)*ease(f,2576,2549))
        s=ease(age,2,14)
        r=.233-.121*s
        row=sample(CIRCLE,f-2449)
        if row[2]>.085:
            x,y=row[:2]
        self.ring(x,y,r,.024+.006*s,(.274,.064,.042),.77*ease(age,18,6))
        k=1-ease(age,5,13)
        self.text('Calamity' if j%2==0 else 'Fortune',x,y-r+.031+.19*s,.429,.096,(.742,.701,.855),.226*cos(j),k,2)
    def honey(self):
        f=self.f
        if f<2666:
            if f<2603:self.star(0,0,.135+.122*ease(f,2601,2594),D)
            elif f<2621:
                u=f>=2612
                w='Fortune' if u else 'Calamity'
                c=(.053,.36,.568) if u else W
                self.text(w,0.,0.,.703,.164,c,-.217 if u else 0.,style=2)
                self.constellation(5,.368,.067,.079*f,c)
            else:
                if f<2629:
                    for j,w in enumerate(['Calamity','Fortune']):self.letters(w,0,(j-.5)*.143,.095,.15,style=2,scatter=.456*ease(f,2629,2621),phase=.2*f)
                else:
                    y=0. if f<2634 else .484*sin((f-2634)*.374)
                    self.title(0,y,.735,style=2)
        if f<2657:return
        if f<2675:
            r=.403*ease(f,2677,2657)+.097
            self.obj(4,0,0,r,ang=f*.052)
            if f>2666:self.obj(4,0,0,r*ease(f,2666,2674),ang=f*.052,c=D,v=4.)
            return
        inverse=2838<=f<2847 or 2875<=f<2884 or 2892<=f<2901 or 2910<=f<2919
        ink=D if inverse else (.879,.874,1.)
        if f<2772:
            x,y,r,a=kf(f,[(2675,-.139,-.006,.141,.116),(2686,0.,0.,.136,0.),(2696,0.,0.,.13,0.),(2705,.167,-.144,.171,-.822),(2717,.104,-.021,.16,-.521),(2729,.079,-.137,.155,-.51),(2735,-.047,-.082,.144,.275),(2749,.0,.116,.142,.346),(2763,.076,.032,.133,.631),(2772,0,0,.091,1.04)])
            count=1 if f<2750 else 3
            s=ease(f,2750,2760)
            a=a*(1.-s)+.43*ease(f,2761,2767)*ease(f,2772,2767)
            x*=1-s;y*=1-s;r=r*(1-s)+.105*s
        else:
            x=y=0
            r=.105+.009*sin((f-2772)*.213)+.021*ease(f,2780,2789)*ease(f,2806,2799)
            count=3
            a=.0
            for ns,ne in [(2800,2818),(2823,2838),(2847,2867),(2867,2875),(2884,2892),(2901,2910)]:
                a+=pi/3*ease(f,ns,ne)
            a+=2*pi/3*ease(f,2919,2933)
            if inverse:a=pi if 2892<=f<2901 else 0
        for j in range(count):
            phi=j*T/3+a+self.turn
            rr=(.304+.009*sin(f*.266)+.096*ease(f,2781,2789)*ease(f,2807,2800))*self.mag*ease(f,2750,2758) if count>1 else 0
            px,py=polar(phi-pi/2,rr)
            for k in range(3):
                ang=k*T/3+phi-pi/2
                dx,dy=polar(ang,r*1.069)
                X=x+px+dx;Y=y+py+dy
                self.obj(4,X,Y,r*self.mag,ang=phi,c=ink,u=.039)
                if f<2686 or 2703<=f<2712 or 2732<=f<2746:
                    self.obj(4,X,Y,r*.97,ang=phi,c=ink,a=.73+.27*sin(k+f),v=3.49)
        if inverse:
            w='edel' if f<2847 else 'hoffen' if f<2884 else 'erfolg' if f<2901 else 'wunder'
            self.letters(w,0.,0.,.121,.114,D,style=2)
        elif f>=2800:self.face(0,0,(.13+.012*sin(f*.41))*ease(f,2800,2806),a+.047*f)
        elif f>=2774:self.obj(8,0,0,(.136+.058*ease(f,2780,2788))*ease(f,2774,2776)*ease(f,2800,2796),ang=.786-(f-2777)*.061,u=.202)
        if f>=2932:self.lens(.0,.012,.27+.025*(f-2932),(.92,.617,.534),ease(f,2932,2947))
    def sun(self):
        f=self.f
        z=.421+.23*ease(f,2978,2955)+.088*sin((f-2962)*.183)
        a=.25*sin((f-2967.)*.156)+1.37*ease(f,2985,2969)
        u=ease(f,2991,3027)
        scale=1.-.388*u
        offset=ease(f,3048,3055)*.974
        palette=[(1.,.559,.55),(.912,.534,1),(.483,.747,1.),(.488,.972,.643),(.959,1.,.379),(1.,.65,.314)]
        for i in (0,1):
            x=offset-1.77*i
            for j,c in enumerate(palette):
                r=z*scale+(.55-.082*j)*ease(f,2987+4*(5-j),2994+4*(5-j))
                self.disk(x,.0,r,c)
            self.disk(x,.0,z*scale,(.708,.536,.071))
            self.disk(x,.0,z*scale*.92,(1.,.931,.54))
            if f>2970:self.title(x,.0,z*scale*1.67,a,(.619,.444,.027))
            elif f>2956:
                for j,w in enumerate('Calamity'):
                    self.text(w,x+(.109*j-.39),-.036,.089,.122,(.651,.489,.074),alpha=ease(f,2957+j*1.57,2961+j*1.27))
    def credits(self):
        f=self.f
        if f<3926:
            w=.959-.042*ease(f,3629,3748)
            self.title(0.,-.098,w)
            for j,(a,b) in enumerate([('Remix','LeaF'),('Movie','Optie'),('Genre','Emotional Hardcore Techno')]):
                s=ease(f,3771+30*j,3785+30*j)
                if not s:continue
                y=[.197,.293,.399][j]
                self.text(a,[-.088,-.088,-.217][j],y,.179 if j<2 else .103,.057 if j<2 else .036,alpha=s)
                self.text(b,[.098,.104,.069][j],y,.184 if j<2 else .459,.084 if j<2 else .037,alpha=s)
        elif f<4019:
            s=ease(f,3926,3949)*ease(f,4020,3987)
            self.letters('Good luck!',0.,.056,.081+.013*ease(f,3926,4015),.084,style=2,alpha=s)
    def generate(self):
        f=self.f
        if f<80:self.counter()
        elif f<291:self.intro()
        elif f<359:self.opening()
        elif f<649:self.trails()
        elif f<824:self.nightmares()
        elif f<1044:self.trails()
        elif f<1117:self.fortune()
        elif f<1407:self.faith()
        elif f<1726:self.fall()
        elif f<2261:self.verse()
        elif f<2449:self.panes()
        elif f<2594:self.dark()
        elif f<2946:self.honey()
        elif f<3054:self.sun()
        elif f>=3629:self.credits()
        a=np.asarray(self.batches,'f')
        if len(a):a[:,8:11]*=self.gain
        return a

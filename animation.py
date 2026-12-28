"""Parametric shot choreography and batched sprite geometry."""
from camera import *
import faith,accents
from incline import spirals
from ribbon import glyphs,baseline
from timeline import FRAGMENTS,current_fragment

from cues import Cues
class Symbols(Cues):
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
            k=.61+.34*ease(f,39,45)
            for b in (-1,1):
                if b<0 and f<64:continue
                self.text(str((d+b)%10),xx,b*.389,.32,.48,(.53,1.,.81),alpha=.49*k,style=1)
                self.obj(14,xx,b*.375,.136,.338,c=(.51,1.,.765),a=.372*k)
            self.text(n,xx,0.,.331,.447,(.918,1.,.949),alpha=ease(f,36.8,40.2),style=1)
    def intro(self):
        f=self.f
        if 110<=f<148:
            if f<137:
                self.tracked((1.,.727,.283),1.15,.04)
            else:
                x,y,r=kf(f,[(137,0,0,.223),(140,0,0,.385),(145,0,-.062,.385),(148,-.54,-.68,.235)])
                self.constellation(4,.306+.306*ease(f,137,142),.082,-.726,(1.,.854,.188))
                self.face(x,y,r,-.092+.066*sin(f*.37))
            return
        if 180<=f<210:
            cx,cy,r=kf(f,[(180,.751,.41,.509),(188,.255,.113,.464),(199,.151,.091,.439),(204,0,0,.434),(206,0,0,.435),(208,0,0,.6),(210,-.42,-.63,1.03)])
            pts=[(cx+r*sin(-4*pi*i/5+self.turn),cy-r*cos(-4*pi*i/5+self.turn)) for i in range(6)]
            age=(f-181.)/4.69
            for j,(p,q) in enumerate(zip(pts,pts[1:])):
                if age<=j:break
                p2=tuple(np.array(p)+(np.array(q)-p)*sat(age-j))
                self.line(p,p2,.018,(1.,.938,.469))
                if j<=age<j+1:self.lens(*p2,.331,(2.9,.77,.187))
                if j<=age<j+1:self.obj(7,*p2,.095,.188,c=(1.6,.624,.126))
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
                    self.line((x,y),(x+cos(angle)*L,y+sin(angle)*L),.051)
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
            rr=.437*ease(f,307,315)+.078*ease(f,315,326)
            self.ring(0,0,rr,max(.002,.093*(1-ease(f,309,323))),c)
            self.constellation(3,.236*ease(f,297,301)*(1-ease(f,315,320)),.082*ease(f,326,320),-pi/2+T*ease(f,302,313),c)
        else:
            color=(.849,.226,.254) if f<331 else W
            if f<346:
                w=.809-.384*ease(f,331,336)
                self.title(0,0,w,0,color)
                if 333<=f<=343:
                    r=.01+(f-333)*.145
                    self.obj(7,0.,0.,.451,c=(1.42,1.32,1.22),a=ease(f,333,335)*ease(f,337,335))
                    self.ring(0.,0.,r*.98,.123*ease(f,342,336),W,.98*ease(f,335,336))
            else:
                k=ease(f,351,358)
                for j,word in enumerate(['Calamity','Fortune']):
                    self.letters(word,0.,(j-.5)*.116,.162,.097*(1.-.84*k),W,scatter=k*.25,phase=f*.52,alpha=1.-k)
    def trails(self):
        f=self.f
        fire=f>=1700.
        for branch,fade in ribbons(f):
            if not fire:
                color=(1.09,1.01,1.53) if f<790 else (1.32,.91,1.64)
            else:color=(1.74,1.003,.82)
            if len(branch)>=3:
                padded=np.vstack((branch[:1],branch,branch[-1:]))
                smooth=np.empty((2*len(branch)-1,3))
                smooth[::2]=branch
                smooth[1::2]=.5625*(branch[1:]+branch[:-1])-.0625*(padded[:-3]+padded[3:])
                branch=smooth
            for j,(u,v) in enumerate(zip(branch,branch[1:])):
                a,b,w=u;x,y,r=v
                factor=.69 if not fire else .77
                w=min(.018,w*factor);r=min(.018,r*factor)
                self.line((a,b),(x,y),w,color,fade,r)
                if fire or f>790:self.line((a,b),(x,y),w*2.47,(1.,.284,.614) if fire else (.527,.442,1.),.143*fade,r*2.47)
            if fire:
                x,y,w=branch[0]
                self.obj(7,x,y,.058,c=(1.43,.56,.38),a=.76*fade)
                x,y,w=branch[-1]
                self.obj(7,x,y,.037,c=(1.67,.65,.62),a=.87*fade)
        if not fire:
            self.tracked((1.3,1.31,1.54),scale=1.076,minimum=.035 if f<770 else .037)
            if f>790:
                x,y,alpha=sample(HEAD,f)
                self.lens(x,y,.39,a=alpha)
        if f>1036 and f<1045:self.lens(.0,0.,.18+.124*(f-1036),a=ease(f,1036,1044))
    def fortune(self):
        f=self.f
        if f<1082.:
            ink=D if f<1052 or f>=1058 and f<1073 else W
            radius,ang=kf(f,[(1044,.08,-.2),(1047,.33,.0),(1053,.217,1.2),(1058,.112,1.49),(1066,.327,1.61),(1072,.44,1.69),(1078,.171,2.84)])
            self.constellation(6,radius,.068,ang,ink,alpha=ease(f,1079,1070))
            if 1058<=f<1074:
                s=ease(f,1061,1069)
                self.letters('Vermögen',0.,0.,.074+.107*s,.094+.041*s,ink,scatter=.234*ease(f,1071,1076),phase=f*.63,alpha=ease(f,1079,1074))
        elif f<1102:
            a,z=kf(f,[(1081,.412,1.29),(1085,.234,.676),(1089,-.229,.519),(1094,.057,.316),(1098,0,.28),(1101,0,.295)])
            self.title(0,0,z,a,D if f<1086 else W)
        else:
            for j,word in enumerate(('Calamity','Fortune')):
                self.letters(word,0.,(j-.5)*.091,.144+.008*(f-1102),max(.005,.064-.0061*(f-1102)),D if f>=1107 else W,scatter=.032,phase=f*.78,alpha=ease(f,1113,1108))
    def faith(self):
        if self.f>=1370:spirals(self,self.f)
        faith.draw(self,self.f)
    def verse(self):
        f=self.f
        if f<1733:self.trails()
        if f>=1733:
            for age,alpha in [(.35,.15),(0.,.97)]:
                for ch,u,y,a,phi,w,h,opacity in glyphs(f-age):
                    for side in (-1,1):
                        yy,tilt,show=baseline(f-age,u,y,side,a)
                        x1,y1=turn(u,yy,phi)
                        self.obj(6,x1,y1,w*.555,h*.48,phi+tilt,(1.27,1.39,1.74),show*alpha*opacity*ease(u,.006,-.248),side,phi+(pi if y<0 else 0),rect=self.glyphs[0,ch])
        from emission import BURSTS
        x,y,r=sample(BURSTS,f-1725)
        if r>0.6:
            x=(x-319.5)/360
            y=(y-179.5)/360
            radius=(r+11.)/405.
            e=ease(r,5.,27.)
            self.obj(7,x,y,radius*2.95,c=(2.91,2.05,2.54),a=e)
            self.obj(7,x,y,radius*1.96,c=(2.5,2.34,2.57),a=e)
            for k in range(15):
                th=k*pi/15+.026*f
                w=radius*(1.09+.495*sin(k*27+f*.282))
                self.obj(7,x,y,w*2.24,.049,ang=th,c=(1.31,.95,1.34),a=.61*e)
    def mirrored_type(self):
        f=self.f
        for ch,u,y,a,phi,w,h,alpha in glyphs(f):
            # The two signs share a baseline. Clip them on the moving mirror axis.
            for side in (-1,1):
                x1,y1=turn(u,side*y,phi)
                self.obj(6,x1,y1,w*.5,h*.5,phi+side*a,(1.08,1.165,1.42),alpha,side,phi+(pi if y<0 else 0),rect=self.glyphs[0,ch])
    def panel_graphics(self):
        f=self.f
        ang=(2259.29-f)*pi/96
        for i in range(4):
            y=[-.422,-.088,.097,.418][i]
            k=.034*sin(.096*f+i)
            prev=turn(-1.,y+k,ang)
            for n in range(1,36):
                t=n/35.
                pt=turn(-1.+t*1.8,y+.21*sin(t*4.5+i)*ease(t,.17,.74)+k,ang)
                self.line(prev,pt,.002+.008*t,(1.38,.875,.745))
                self.line(prev,pt,.027,(.835,.267,.49),.23)
                prev=pt
            self.lens(*pt,.089,(1.,.71,.59))
        # The mirrored caption continues to scroll while the panel replicates.
        passage='SICH, DEN SCHREIN ZU'
        progress=motion_keys(f,[(2266,-.242),(2269,-.448),(2274,-.869),(2279,-1.196),(2287,-1.968),(2296,-2.776)])[0]
        for n,ch in enumerate(passage):
            u=progress+n*.163
            if ch==' ' or u<-.986 or u>.142:continue
            for sign in (-1,1):
                dx,dy=turn(u,sign*(.182+.03*cos(f*.163)),ang)
                self.obj(6,dx,dy,.079,.094,ang,(1.27,1.235,1.46),ease(u,.112,-.047),sign,ang,rect=self.glyphs[0,ch])
        return np.asarray(self.batches,'f')
    def panes(self):
        f=self.f
        if f<2267:
            self.verse()
            if f>=2263:
                for j in (-1,1):
                    for u,w in ((.568,.021),(.506,.01)):
                        self.obj(14,j*u-.003,0,w,.55)
                    self.obj(14,j*.776,0,.188,.55,c=(.054,.042,.076))
            return
        if f<2320:
            neg=f>=2298
            center=motion_keys(f,[(2306,0),(2308,30),(2310,124),(2312,302),(2314,592),(2316,1063),(2317,1370),(2318,1728),(2319,2338),(2320,3129)])[0]
            angle,side,pitch=motion_keys(f,[(2266,0,1276,0),(2267,0,844,0),(2268,0,753,0),(2270,0,693,0),
                (2274,0,665,0),(2275,0,663,42),(2276,0,401,217),(2277,0,339,264),(2278,0,310,287),
                (2280,0,283,309),(2284,0,268,320),(2290,0,268,320),(2292,1,266,316),(2296,6,244,288),
                (2297,9,231,273),(2298,17,187,237),(2299,23,174,212),(2300,27,165,199),(2303,31,155,187),
                (2306,32,152,182),(2317,32,152,182),(2320,32,134,175)])
            a=angle*pi/180
            scale=side/2110
            for c in (0,1,2):
                cx=(-center-4+c*1920)/1080
                if abs(cx)>1.604:continue
                if neg:
                    if f>=2316:self.obj(11,cx,0,.253,.253,a+.414*(f-2317.),W,ease(f,2316.8,2319.5),v=.102)
                    self.disk(cx,0.,.471,(.356,.333,.364),ease(f,2300,2298))
                    self.ring(cx,0.,.467+.149*ease(f,2298,2303),.044-.023*ease(f,2301,2310),(.384,.361,.4),ease(f,2297,2300)*ease(f,2319,2315))
                for i in [-1,1,0]:
                    for j in [-1,1,0]:
                        appear=motion_keys(f,[(2284,0.),(2285,.57),(2286,.78),(2287,.9),(2290,1.)])[0] if i*j else 1. if f>=2275 or not (i or j) else 0.
                        if appear<=.001:continue
                        k=a
                        dx,dy=turn(i*pitch/1080,j*pitch*appear/1080,a)
                        x=cx+dx;y=dy
                        if neg:self.obj(14,x,y,scale,scale,k,(.018,.013,.038),ease(f,2320.5,2316.5))
                        else:
                            self.obj(11,x,y,scale,scale,k,W,v=.068)
                            self.obj(17,x,y,scale*.838,scale*.838,k)
            return
        # The deck is drawn with its own shutter and depth order in cards.glsl.
        return
    def dark(self):
        f=self.f
        # Eight brief appearances of the same title, alternating above and below centre.
        j=int((f-2449)//18)
        age=f-2449-18*j
        if j>7 or age>14:return
        x,y=CIRCLE[18*j+9,:2]
        r=motion_keys(age,[(0,.43),(2,.333),(4,.22),(6,.166),(9,.136),(12,.145),(14,.29)])[0]
        fade=ease(age,2,4)*ease(age,13,10)
        a=[.026,.231,-.294,.197,-.15,-.277,-.114,-.215][j]
        self.ring(x,y,r,.031,(.331,.075,.052),.838*fade)
        self.text('calamity',x,y-(r-.128)*1.11-.023,.433,.098,(.723,.707,.811),a,fade*.82,2)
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
                    y=0. if f<2634 else .484*sin((f-2634)*.374) if f<2657 else .021+1.13*ease(f,2657,2661)
                    self.title(0,y,.735,style=2,alpha=ease(f,2661,2657))
        if f<2657:return
        if 2665<=f<2775:return accents.cells(self,f)
        if f<2675:
            y,r=motion_keys(f,[(2657,.02,.247),(2659,-.502,.257),(2661,-1.037,.269),(2665,-1.775,.264),(2668,-1.9,.213),(2674,-1.934,.159)])
            for i in range(3):
                self.obj(4,0,y+i,r,ang=f*.052)
                if f>2666:self.obj(4,0,y+i,r*ease(f,2666,2674),ang=f*.052,c=D,v=4.)
            if f>2669:self.obj(4,-.133,.139,.146*ease(f,2669,2675),ang=.026)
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
            if f>=2919:
                a=0.
                r*=1.+.52*ease(f,2938,2946)
            if inverse:a=pi if f>=2875 else 0
        for j in range(count):
            phi=j*T/3+a+self.turn
            rr=(.304+.009*sin(f*.266)+.096*ease(f,2781,2789)*ease(f,2807,2800))*self.mag*ease(f,2750,2758) if count>1 else 0
            px,py=polar(phi-pi/2,rr)
            for k in range(3):
                ang=k*T/3+phi-pi/2
                dx,dy=polar(ang,r*1.069)
                X=x+px+dx;Y=y+py+dy
                self.obj(4,X,Y,r*self.mag,ang=phi,c=ink,u=.039)
                if (f<2686 and k!=0) or (2703<=f<2717 and k==1) or (2702<=f<2711 and k==0) or (2732<=f<2746 and k==1) or (2732<=f<2740 and k==0):
                    self.obj(4,X,Y,r*.97,ang=phi,c=ink,a=.73+.27*sin(k+f),v=3.49)
        if 2700<=f<2759:
            dx,dy=turn(.907,.0,(f-2711)*-.021)
            if f>=2731:dx,dy=turn(.94,.0,-.674-(f-2731)*.094)
            for j in range(3):
                g=a+j*T/3-pi/2
                self.obj(4,x+dx+cos(g)*r,y+dy+sin(g)*r,r,ang=a,c=ink,a=.62*ease(f,2700,2703)*ease(f,2759,2754),u=.027)
        if inverse:
            w='edel' if f<2847 else 'hoffen' if f<2884 else 'erfolg' if f<2901 else 'wunder'
            self.letters(w,0.,0.,.121,.114,D,style=2)
        elif f>=2800:self.face(0,0,(.13+.012*sin(f*.41))*ease(f,2800,2806),a+.047*(f-2925)*ease(f,2925,2919))
        elif f>=2774:self.obj(8,0,0,(.13+.066*ease(f,2780,2788))*ease(f,2774,2776)*ease(f,2800,2796),ang=.786-(f-2777)*.033,u=.202)
        if f>=2932:
            b=ease(f,2932,2946)
            self.lens(.0,.012,.29+.044*(f-2932),(1.5,1.017,.782),b)
            self.obj(7,0,0,.28,c=(1.45,.89,.43),a=b)
            for i in range(12):
                g=i*T/12
                self.obj(7,0,0,.86,.067,ang=g,c=(1.015,.518,.286),a=b*(.236 if i%2 else .56))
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
        elif f>=3631:self.credits()
        a=np.asarray(self.batches,'f')
        if len(a):a[:,8:11]*=self.gain
        return a

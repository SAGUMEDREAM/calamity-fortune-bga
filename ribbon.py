"""A single text ribbon and its reflection. Times in the 30 Hz reference clock."""
import numpy as np
from math import atan,cos,sin,pi
from timeline import FRAGMENTS
from motion import evaluate

# Three signed transverse positions across the moving line: left, middle, right.
PROFILE=np.array([
[1732,.04,.10,.29],[1739,.09,.04,.12],[1747,-.21,.13,.36],[1755,.29,.55,.634],
[1761,.53,.626,.605],[1767,.694,.558,.342],[1773,.61,.28,-.13],[1777,.30,-.148,-.42],
[1783,-.183,-.431,-.51],[1791,-.46,-.496,-.35],[1797,-.58,-.494,-.42],[1801,-.584,-.477,-.28],
[1806,-.447,-.176,.07],[1811,-.222,.086,.146],[1819,.035,.13,.249],[1828,.193,.36,.452],
[1836,.41,.476,.566],[1841,.565,.563,.467],[1846,.608,.471,.363],[1852,.502,.294,.158],
[1858,.207,.107,.046],[1864,.097,.073,.073],[1872,.026,.167,.304],[1878,.15,.357,.479],
[1886,.479,.559,.586],[1891,.625,.572,.454],[1897,.583,.35,.088],[1902,.514,.048,-.273],
[1908,-.052,-.316,-.512],[1916,-.534,-.6,-.609],[1923,-.61,-.554,-.499],
[1928,-.574,-.397,-.212],[1935,-.326,.016,.315],[1941,.094,.294,.451],[1946,.309,.449,.54],
[1954,.487,.516,.507],[1963,.468,.378,.268],[1971,.36,.162,.012],[1976,.227,-.09,-.247],
[1981,-.031,-.338,-.46],[1986,-.26,-.337,-.233],[1992,-.465,-.202,.127],[1998,-.233,.082,.273],
[2005,.245,.281,.295],[2014,.383,.385,.301],[2021,.353,.232,.086],[2026,.067,-.159,-.279],
[2035,-.246,-.34,-.435],[2041,-.405,-.376,-.296],[2047,-.365,-.234,-.065],
[2053,-.214,-.033,.147],[2062,.124,.305,.432],[2069,.406,.446,.463],[2075,.526,.363,.188],
[2081,.351,.054,-.284],[2089,-.052,-.091,-.136],[2097,-.113,.077,.203],[2105,.16,.268,.302],
[2116,.34,.401,.444],[2125,.473,.29,.199],[2134,.29,.241,.271],[2143,.25,.352,.419],
[2152,.385,.444,.461],[2161,.455,.436,.403],[2169,.339,.147,.017],
[2175,.063,-.196,-.316],[2181,-.225,-.347,-.456],[2188,-.398,-.459,-.527],
[2197,-.54,-.577,-.565],[2206,-.598,-.566,-.46],[2213,-.377,-.18,-.096],
[2219,-.021,.066,.093],[2225,.05,.101,.13],[2233,.128,.126,.126],[2241,.146,.142,.167],
[2250,.165,.183,.179],[2260,.196,.211,.219],[2269,.214,.199,.206],[2281,.165,.182,.204],[2299,.19,.19,.19]])
with np.load(__import__('pathlib').Path(__file__).parent/'tracks'/'baseline.npz') as data:
    BASELINES=data['keys']
def baseline(f,u,y,side,slope):
    # Separate the two moving lines at their crossing. Interpolate neighbouring
    # control points in time and along the baseline before rotating the type.
    pos=min(len(BASELINES)-1.001,max(f-1725,0))
    i=int(pos)
    a=(1.-(pos-i))*BASELINES[i]+(pos-i)*BASELINES[i+1]
    row=a[int(side*y>=0)]
    v=max(0.,min((u+1.10)/.06,len(row)-1.001))
    j=int(v)
    m,vis=row[j]+(v-j)*(row[j+1]-row[j])
    w=.86*min(1.,vis*2.5)
    dy=row[j+1,0]-row[j,0]
    da=max(-.45,min(.45,atan(dy/.06)-side*slope))
    return w*m+(1.-w)*side*y,side*slope+w*da,.03+.97*min(1.,vis*1.34)
def glyphs(f):
    l,m,r=evaluate(PROFILE[:,0],PROFILE[:,1:],np.array([f]))[0]
    roll=(2259.29-f)*pi/96
    gap=.161
    # Keep advance uniform within words. A cue controls the first visible letter.
    pos=0.;starts=[]
    for i,(when,word) in enumerate(FRAGMENTS):
        starts.append(pos)
        pos+=len(word)+(.46 if word[-1] in '.,' else .68)
    times=[t for t,_ in FRAGMENTS]+[2278.]
    starts.append(pos)
    progress=np.interp(f,times,starts)+max(0,f-2278.)*.43
    for j,(when,word) in enumerate(FRAGMENTS):
        if starts[j]-progress>1. or starts[j]+len(word)-progress<-7.:continue
        for k,ch in enumerate(word):
            u=(starts[j]+k-progress)*gap-.109
            if u< -1.09 or u>.064 or ch==' ':continue
            t=(u+.463)/.382
            b=.5*(r-l)
            c=.5*(r+l)-m
            y=m+t*(b+t*c)
            angle=atan((b+2*t*c)/.382)
            a=min(1,max(0,(.063-u)/.094))
            h=.204 if ch not in ',.' else .061
            width=.175 if ch not in 'I.,' else .074
            if ch in '.,':y+=.063
            yield ch,u,y,angle,roll,width,h,a

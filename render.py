"""Calamity Fortune • independent real-time preview and offline renderer."""
import argparse,ctypes,subprocess,time,sys,os
if os.name=='nt':
    try:nv=ctypes.WinDLL('nvapi64')
    except OSError:pass
import moderngl as gl
from animation import *
from deck import deck
from incline import rims
from orbits import camera as orbit_view
from material import build
from PIL import Image
FULL="""#version 430
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
def read(name):return (ROOT/name).read_text(encoding='utf8')+'\n'
def setv(p,k,v):
    if k in p:p[k].value=v
class Studio:
    def __init__(self,h,bloom=1.):
        self.settings=read_settings()
        self.h=h;self.w=w=h*16//9;self.bloom=bloom
        self.c=c=gl.create_standalone_context(require=430)
        print(w,h,'on',c.info['GL_RENDERER'],flush=True)
        sheet,self.glyphs=build()
        self.letters=c.texture(sheet.size,1,sheet.tobytes());self.letters.build_mipmaps()
        self.noise=c.texture((512,512),4,np.random.default_rng(473).integers(0,256,(512,512,4),'u1').tobytes())
        self.layer=c.texture((w,h),4,dtype='f2')
        self.finish=c.texture((w,h),4)
        self.layer.repeat_x=self.layer.repeat_y=False
        self.scene=c.framebuffer([self.layer]);self.out=c.framebuffer([self.finish])
        def fullscreen(source):
            p=c.program(vertex_shader=FULL,fragment_shader='#version 430\n'+read('common.glsl')+source)
            setv(p,'noiseMap',1);setv(p,'frameMap',2)
            return p,c.vertex_array(p,[])
        self.bg=fullscreen(read('orrery.glsl')+read('cards.glsl')+read('world.glsl'))
        self.post=fullscreen(read('finish.glsl'))
        self.buf=c.buffer(reserve=6000000,dynamic=True)
        self.spr=p=c.program(vertex_shader=read('sprite.vert'),fragment_shader=read('sprite.frag'))
        self.items=c.vertex_array(p,[(self.buf,'4f 4f 4f 4f /i','frame','spec','tint','rect')])
        p['atlas']=0
        p['panel']=3
        self.panel=c.texture((w,h),4,dtype='f1')
        self.panel_fbo=c.framebuffer([self.panel])
        for j,tex in enumerate([self.letters,self.noise,self.layer]):tex.use(j)
        c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
    def draw(self,n):
        f=n*.5;c=self.c
        cfg=self.settings[str(CUTS[shot_index(n)][0])]
        tick=light(f)
        objs=Symbols(f,self.glyphs,cfg)
        data=objs.generate()
        motion=(0.,0.,0.,0.)
        if 1299<=f<1384:
            angle,circles=rims(f)
            setv(self.bg[0],"bank",angle)
            self.bg[0]["rims"].write(circles.tobytes())
        if 1552<=f<1670:setv(self.bg[0],"ground",tuple(orbit_view(f)))
        if 2320<=f<2442:self.bg[0]['deckData'].write(deck(f))
        for pg,_ in [self.bg,self.post]:
            for k,v in dict(size=(self.w,self.h),gridMotion=motion,F=f,meanColor=tuple(tick[:3]),baseColor=tuple(tick[3:6]),
                focus=tuple(tick[6:]),roll=float(sample(BALL,f-80)[0]),bloom=cfg['bloom']*self.bloom,
                grade=(cfg['red'],cfg['green'],cfg['blue']),control=(cfg['radius'],cfg['angle']*pi/180),
                cam1=tuple(objs.cam[:4]),cam2=tuple(objs.cam[4:8]),cam3=tuple(objs.cam[8:])).items():
                setv(pg,k,v)
        if 2267<=f<2298:
            # Render the moving text and comets once, then project them into all nine cells.
            self.letters.use(3)
            self.panel_fbo.use()
            self.panel_fbo.clear(.094,.064,.108,1.)
            c.enable(gl.BLEND)
            for seq in (particles(2260+(f-2266)*.08),Symbols(f,self.glyphs,cfg).panel_graphics()):
                if len(seq):
                    self.buf.write(seq)
                    self.items.render(gl.TRIANGLE_STRIP,vertices=4,instances=len(seq))
            c.disable(gl.BLEND)
            self.panel.build_mipmaps()
        self.panel.use(3)
        self.scene.use()
        self.bg[1].render(vertices=3)
        c.enable(gl.BLEND)
        for i,arr in enumerate((particles(f),data)):
            if not len(arr):continue
            if i==0:
                arr[:,:2]*=cfg['spread'];arr[:,2:4]*=cfg['size']
                arr[:,11]*=cfg['particles']
            if arr.nbytes>self.buf.size:self.buf.orphan(arr.nbytes+4096)
            self.buf.write(arr)
            self.items.render(gl.TRIANGLE_STRIP,vertices=4,instances=len(arr))
        c.disable(gl.BLEND)
        self.layer.build_mipmaps()
        self.out.use();self.post[1].render(vertices=3)
    def render(self,n):
        self.draw(n)
        return self.out.read(components=4,alignment=1)

def encode(path,studio,a):
    w,h=studio.w,studio.h
    out=Path(path).resolve()
    out.parent.mkdir(exist_ok=True,parents=True)
    fmt='yuv420p' if a.codec=='h264_nvenc' or a.codec=='libx264' else 'p010le'
    cmd=['ffmpeg','-y','-nostdin','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgba',
         '-video_size',f'{w}x{h}','-framerate',str(FPS),'-i','-']
    audio=ROOT/'calamity.m4a'
    if not a.silent and audio.is_file():
        if a.start:cmd+=['-ss',str(a.start/FPS)]
        if a.end<N:cmd+=['-t',str((a.end-a.start)/FPS)]
        cmd+=['-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:a','copy']
    elif not a.silent:
        print('No local calamity.m4a found. Rendering silent video.',flush=True)
    # RGB to BT.709 YUV only. Frame dimensions are identical before and after conversion.
    cmd+=['-vf',f'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format={fmt}',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v',a.codec]
    if 'nvenc' in a.codec:
        cmd+=['-preset','p5','-tune','hq','-rc','vbr','-cq',str(a.cq),'-b:v','0','-g','120','-bf','3','-spatial-aq','1','-aq-strength','6','-rc-lookahead','16']
        if a.codec=='hevc_nvenc':cmd+=['-tag:v','hvc1','-profile:v','main10']
    else:cmd+=['-crf',str(a.cq),'-preset','fast']
    cmd+=['-movflags','+faststart','-metadata','title=Calamity Fortune | BGA reanimation',str(out)]
    st=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=2**22) as proc:
        for i in range(a.start,a.end):
            proc.stdin.write(studio.render(i))
            if (i-a.start)%60==0:
                print('frame',i,round((i-a.start+1)/(time.monotonic()-st),2),'fps',flush=True)
        proc.stdin.close()
        if proc.wait():raise SystemExit('Encoding failed')
    print(out,'encoded in',round(time.monotonic()-st,2),'seconds')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--frames',nargs='+',type=int)
    ap.add_argument('--height',type=int,default=2160)
    ap.add_argument('--start',type=int,default=0)
    ap.add_argument('--end',type=int,default=N)
    ap.add_argument('--bloom',type=float,default=1.)
    ap.add_argument('--silent',action='store_true')
    ap.add_argument('--cq',type=int,default=15)
    ap.add_argument('--codec',choices=['hevc_nvenc','h264_nvenc','libx264'],default='hevc_nvenc')
    ap.add_argument('--out',default='calamity60.mp4')
    a=ap.parse_args()
    if a.height<=0 or a.height%18:
        ap.error('Choose a positive multiple of 18 for an even 16:9 video frame')
    if not 0<=a.start<a.end<=N:
        ap.error(f'Expected 0 <= start < end <= {N}')
    if a.frames and not all(0<=n<N for n in a.frames):
        ap.error(f'Still frame numbers must be in 0..{N-1}')
    s=Studio(a.height,a.bloom)
    if a.frames:
        folder=Path(a.out)
        folder.mkdir(parents=True,exist_ok=True)
        for f in a.frames:
            data=s.render(f)
            Image.frombytes('RGBA',(s.w,s.h),data).save(folder/f'{f:04d}.png',compress_level=1)
    else:encode(a.out,s,a)
if __name__=='__main__':main()

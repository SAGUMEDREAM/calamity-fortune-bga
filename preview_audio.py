"""Optional Windows PCM preview. The exported AAC stream is always read from calamity.m4a."""
import ctypes, subprocess, tempfile
from settings import ROOT,FPS
from pathlib import Path

class Audio:
    def __init__(self):
        self._dir=None
        self.ready=False
        self.active=False
    def command(self,cmd):
        response=ctypes.create_unicode_buffer(256)
        code=ctypes.windll.winmm.mciSendStringW(cmd,response,256,None)
        if code:
            ctypes.windll.winmm.mciGetErrorStringW(code,response,len(response))
            raise OSError(f'{code} {response.value}')
        return response.value
    def prepare(self):
        if self.ready:return
        self._dir=tempfile.TemporaryDirectory(prefix='Calamity-preview-')
        wave=Path(self._dir.name)/'temp.wav'
        subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(ROOT/'calamity.m4a'),'-vn',
                        '-ac','2','-ar','44100','-c:a','pcm_s16le',str(wave)],check=True,
                        creationflags=subprocess.CREATE_NO_WINDOW)
        self.command(f'open "{wave}" type waveaudio alias cfpreview')
        self.ready=True
        self.command('set cfpreview time format milliseconds')
    def play(self,n):
        self.prepare()
        self.command(f'play cfpreview from {round(n*1000/FPS)}')
        self.active=True
    def stop(self):
        if self.active:
            self.command('stop cfpreview')
            self.active=False
    def close(self):
        if self.ready:
            self.command('close cfpreview')
            self.ready=self.active=False
        if self._dir:
            self._dir.cleanup()
            self._dir=None
if __name__=='__main__':
    a=Audio()
    try:
        a.prepare()
        print('PCM preview length',a.command('status cfpreview length'))
        a.command('seek cfpreview to 59000')
        print('seek OK',a.command('status cfpreview position'))
    finally:a.close()

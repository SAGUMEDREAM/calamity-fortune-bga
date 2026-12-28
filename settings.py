from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
SETTINGS=ROOT/'look.json'
TICKS=[(0,'序幕 · 计数'),(80,'彩珠与笑脸'),(180,'五芒星连线'),(209,'彩珠连线'),(291,'星环与标题'),(359,'星轨 I'),(649,'Alptraum · Konflikt'),(723,'Verzweiflung · Schmerz'),(798,'星轨 II'),(1044,'Vermögen'),(1117,'Glauben · 十字'),(1227,'箭头与同心环'),(1340,'螺旋'),(1407,'星落'),(1552,'星轨舞台'),(1659,'六星开门'),(1725,'燃烧的文字 I'),(2015,'燃烧的文字 II'),(2261,'九宫格'),(2320,'方块接力'),(2449,'星尘与红环'),(2594,'Calamity Fortune'),(2657,'蜂巢'),(2786,'四个愿望'),(2946,'放射与彩虹'),(3054,'苍蓝星阵'),(3310,'双层星阵转场'),(3344,'金色星阵'),(3503,'掠过星环'),(3628,'片尾署名'),(3926,'Good luck!')]
CUTS=[(i*2,s) for i,s in TICKS]
N=8104
FPS=60
DEFAULTS=dict(bloom=1.,symbols=1.,particles=1.,angle=0.,radius=1.,size=1.,spread=1.,red=1.,green=1.,blue=1.)
def read_settings():
    cfg=json.loads(SETTINGS.read_text('utf8')) if SETTINGS.exists() else {}
    return {str(n):{**DEFAULTS,**cfg.get(str(n),{})} for n,_ in CUTS}
def save_settings(cfg):
    SETTINGS.write_text(json.dumps(cfg,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def shot_index(f):return max(i for i,(n,_) in enumerate(CUTS) if n<=f)
def shot_end(i):return CUTS[i+1][0] if i+1<len(CUTS) else N
if __name__=='__main__':save_settings(read_settings())

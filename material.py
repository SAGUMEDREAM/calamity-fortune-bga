from PIL import Image,ImageFont,ImageDraw,ImageFilter
from functools import lru_cache
from pathlib import Path
import numpy as np,os
fonts=Path(os.getenv('WINDIR',r'C:\Windows'))/'Fonts'
STRINGS=['SICH','Calamity','Fortune','Alptraum','Konflikt','Verzweiflung','Ausfall','Schmerz','Vermögen','Glauben','edel','hoffen','erfolg','wunder','Remix','LeaF','Movie','Optie','Genre','Emotional Hardcore Techno','Good luck!']
LETTERS='ABCDEFGHIJKLMNOPQRSTUVWXYZÄÜÖabcdefghijklmnopqrstuvwxyzö0123456789.,!?'
def face(i):
    names=['ariblk.ttf','arialbd.ttf','times.ttf','arial.ttf']
    return str(fonts/names[i])
@lru_cache(maxsize=1)
def build():
    sheet=Image.new('L',(4096,4096))
    draw=ImageDraw.Draw(sheet)
    rects={}
    x=y=hh=0
    for style,texts,px in [(0,STRINGS+list(LETTERS),210),(1,['Glauben']+list('0123456789'),298),(2,['calamity','Calamity','Fortune']+list('CalamityFortuneedlhofrnguwGck!'),173),(3,["Calamity","Fortune"],155)]:
        for word in texts:
            if (style,word) in rects:continue
            font=ImageFont.truetype(face(0 if style==3 else style),px)
            l,t,r,b=font.getbbox(word)
            w,h=r-l,b-t
            if x+w+26>sheet.width:x=0;y+=hh;hh=0
            if y+h+26>sheet.height:raise ValueError('Text atlas is full')
            draw.text((x+13-l,y+13-t),word,font=font,fill=255)
            if style==3 or (style==1 and word=='Glauben'):
                region=(x+9,y+9,x+w+17,y+h+17)
                sheet.paste(sheet.crop(region).filter(ImageFilter.MaxFilter(7)),region)
            rects[style,word]=tuple(v/4096 for v in [x+9,y+9,w+8,h+8])
            x+=w+26;hh=max(hh,h+26)
    return sheet,rects

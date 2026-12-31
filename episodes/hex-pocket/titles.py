from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,subprocess as sp,io
from functools import lru_cache
W,H=1080,1920
C='#63eee1'; A='#ffb74c'; R='#ff8662'; white='#fafbff'
@lru_cache(None)
def font(sz):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',sz,index=2)
def text(d,x,y,s,sz,c=white,anchor='lm',stroke=0):
    d.text((x,y),s,font=font(sz),fill=c,anchor=anchor,stroke_width=stroke,stroke_fill='#0a1826')
def shade(top,bottom):
    a=np.zeros((H,1,4),np.uint8);a[:,:,:3]=[6,15,26]
    a[:,0,3]=np.interp(np.arange(H),[0,top-94,top,bottom,bottom+175,1920],[236,216,0,0,198,225])
    return Image.fromarray(a).resize((W,H))
def logo(d):
    d.rounded_rectangle([58,117,494,181],radius=15,fill=(3,14,22,179))
    d.rounded_rectangle([58,121,65,177],3,fill=A)
    text(d,85,147,'星猫造物局',33,'#ffd891')
    text(d,275,147,'/   AI 三维示意',29,'#ecf4f7')
def stamp(n):
    return f'00:00:{n//24:02d},{round((n%24)*1000/24):03d}'
S=[(0,'怎么拧不紧？',white),(53,'螺母跟着转',A),(102,'',white),
   (150,'换个六角槽',A),(209,'',white),(250,'卡住了',C),
   (293,'',white),(353,'拧紧了',C),(401,'',white),(432,'',white)]
def layers():
    ff='ffconcat version 1.0\n';srt='';n=0
    for i,(start,s,c) in enumerate(S[:-1]):
        end=S[i+1][0]
        a=Image.new('RGBA',(W,H));d=ImageDraw.Draw(a)
        logo(d)
        if s:
            n+=1
            srt+=f'{n}\n{stamp(start)} --> {stamp(end)}\n{s}\n\n'
            z=np.zeros((H,1,4),np.uint8)
            z[:,:,:3]=[6,13,20]
            z[:,0,3]=np.interp(np.arange(H),[0,1295,1515,1700,1920],[0,0,157,127,40])
            a=Image.alpha_composite(a,Image.fromarray(z).resize((W,H)))
            d=ImageDraw.Draw(a)
            text(d,515,1518,s,96,c,'mm',5)
        if i in (1,5,7):
            x,y=(792,515) if i!=7 else (770,711)
            d.ellipse([x-61,y-61,x+61,y+61],fill='#081b28',outline=R if i==1 else C,width=6)
            if i==1:
                for sign in [-1,1]:d.line((x-26,y-26*sign,x+26,y+26*sign),R,14)
            else:d.line([(x-29,y),(x-6,y+22),(x+31,y-21)],C,14,joint='curve')
        a.save(f'build/t{i}.png',compress_level=1)
        ff+=f'file t{i}.png\noption framerate 24\nduration {(end-start)/24:.8f}\n'
    Path('build/type.ffconcat').write_text(ff+f'file t{i}.png\noption framerate 24\n')
    Path('captions.srt').write_text(srt)
def cover():
    m=Image.open('build/hero.png').convert('RGBA')
    over=shade(454,1365);d=ImageDraw.Draw(over);logo(d)
    text(d,70,348,'螺母跟着转？',139,white,'lm',4)
    text(d,529,1544,'一个槽搞定',148,A,'mm',5)
    Image.alpha_composite(m,over).convert('RGB').save('cover.jpg',quality=94,subsampling=0)
if __name__=='__main__':layers();cover()


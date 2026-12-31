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
def logo(d,y,c):
    for i,h in enumerate([22,36,26]):d.rounded_rectangle((76+i*15,y-h//2,84+i*15,y+h//2),3,c)
    text(d,134,y,'星猫 DIY   /   3D 打印',34,'#d7e7ed')
    text(d,992,y,'AI 三维示意',32,'#c2d5df','rm')
S=[
(0,'螺丝孔一拧就裂？',R,'','螺丝还没拧紧'),
(1.62,None,None,None,'打印件先裂了！'),
(3.2,'先看孔壁',C,'','先看这圈塑料'),
(5.1,'底孔小或孔壁薄',R,'','底孔太小，或者孔壁太薄'),
(7.72,'孔壁要留够厚度',C,'','硬拧就容易把它撑裂'),
(10,'直接攻丝',C,'01   /   轻载 · 少拆','平时很少拆，受力也小'),
(12.22,None,None,None,'可以直接在塑料上攻丝'),
(14.8,'丝锥切出内螺纹',C,'01   /   轻载 · 少拆','先留好底孔'),
(16.25,None,None,None,'再用丝锥切出螺纹'),
(18.5,'热熔铜螺母',A,'02   /   经常拆装','经常拆的外壳'),
(19.9,None,None,None,'让螺丝咬住铜'),
(21.47,None,None,None,'别反复磨塑料'),
(23.2,'孔径按嵌件选',A,'02   /   经常拆装','热塑性材料'),
(24.52,None,None,None,'可以用热熔铜螺母'),
(26.5,'垂直压入',A,'高温   /   注意防烫','按规格留孔，垂直热压'),
(28.56,'完全冷却再装',A,'时间压缩示意','小心烫手'),
(29.83,None,None,None,'等它冷透再拧'),
(31.5,'贯穿螺栓＋螺母',C,'03   /   背面有空间','手能伸到背面吗？'),
(33.04,None,None,None,'那就把螺栓穿过去'),
(35,'垫片分散压力',C,'03   /   背面有空间','背面加垫片和螺母'),
(36.92,None,None,None,'把压力摊开'),
(38.12,None,None,None,'别压坏塑料'),
(39.6,'轻载少拆',C,'01   /   直接攻丝','记住，少拆就攻丝'),
(41.77,'反复拆装',A,'02   /   热熔铜螺母','常拆用铜'),
(42.87,None,None,None,'背面有空间'),
(43.83,'背面有空间',C,'03   /   贯穿螺栓＋螺母','就考虑贯穿'),
(46,'','','','')]
def stamp(n):
    t=round(n/24*1000)
    return f'00:00:{t//1000:02d},{t%1000:03d}'
def layers():
    srt='';ff='ffconcat version 1.0\n'
    for i,(t,h,c,tag,sub) in enumerate(S[:-1]):
        if h:head,col,desc=h,c,tag
        b,e=round(t*24),round(S[i+1][0]*24)
        layer=shade(480 if desc else 398,1320 if t>3 else 1370); d=ImageDraw.Draw(layer)
        logo(d,117,col)
        size=90 if len(head)>6 else 96
        text(d,73,230,head,size,white,stroke=2)
        if desc:text(d,80,325,desc,40,col,stroke=1)
        fs=min(71,846//len(sub));assert font(fs).getlength(sub)<900
        text(d,518,1485,sub,fs,white,'mm',4)
        d.rounded_rectangle([161,1580,873,1586],3,fill='#405061')
        d.rounded_rectangle([161,1580,161+round(712*e/1104),1586],3,fill=col)
        layer.save(f'build/title{i}.png',compress_level=1)
        srt+=f'{i+1}\n{stamp(b)} --> {stamp(e)}\n{sub}\n\n'
        ff+=f"file title{i}.png\noption framerate 24\nduration {(e-b)/24:.8f}\n"
    Path('captions.srt').write_text(srt)
    Path('build/type.ffconcat').write_text(ff+f'file title{i}.png\noption framerate 24\n')
def cover():
    raw=sp.check_output(['build/render','1440','66'])
    m=Image.frombytes('RGB',(1440,2560),raw).resize((1080,1920),Image.Resampling.LANCZOS)
    top=shade(468,1430);d=ImageDraw.Draw(top)
    logo(d,139,A)
    text(d,70,280,'螺丝孔',135,white)
    text(d,73,426,'一拧就裂？',138,A,stroke=3)
    text(d,540,1580,'3 种装法，剖开看',76,white,'mm',3)
    Image.alpha_composite(m.convert('RGBA'),top).convert('RGB').save('cover.jpg',quality=95,subsampling=0)
if __name__=='__main__':layers();cover()


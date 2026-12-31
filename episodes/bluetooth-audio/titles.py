from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,subprocess as sp,io
from functools import lru_cache
W,H=1080,1920
C='#60edff'; A='#ffb74c'; R='#ff8662'; white='#fafbff'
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
    text(d,134,y,'星猫一分钟   /   蓝牙耳机',34,'#d7e7ed')
    text(d,992,y,'AI 原理动画',32,'#c2d5df','rm')
S=[
(0,'没插线，怎么听歌？',C,'','耳机没插线'),
(1.83,None,None,None,'歌是怎么传过去的？'),
(4.1,'这声鼓，在哪儿响？',A,'','听，这一声鼓响'),
(6.6,'鼓声飞过来了？',R,'','它可不是从手机里'),
(8.73,None,None,None,'飞进你耳朵的'),
(10.5,'把音频变成数据包',C,'01   手机编码','手机先把数字音频'),
(12.62,None,None,None,'编码压缩'),
(13.95,'数据分小包',C,'01   手机编码','再把数据切成小包'),
(15.93,None,None,None,'依次发出去'),
(17.6,'中间这段，靠什么？',C,'02   无线传输','这些数据'),
(18.68,None,None,None,'怎么跑过中间这段路？'),
(21.1,'无线电波带着数据',C,'蓝牙   /   2.4 GHz 频段','手机让无线电波'),
(23.04,None,None,None,'按数据的规律变化'),
(25.45,'天线收到信号',C,'03   耳机接收','耳机的天线接收信号'),
(27.72,'芯片读出数据',C,'03   耳机接收','芯片从中读出数据'),
(30.1,'解码得到音频',C,'03   耳机解码','再把数据解码'),
(31.82,None,None,None,'还原出音频信号'),
(33.9,'怎么还没响？',A,'','可到这一步'),
(35.46,None,None,None,'你还听不到鼓声'),
(37.3,'拆开动圈耳机',A,'04   扬声器发声','拆开一只动圈耳机'),
(39.49,'磁铁、线圈、振膜',A,'从左到右   /   分解示意','里面藏着一圈铜线'),
(41.7,'电流带动线圈',A,'振动已放慢、放大','电流变化时'),
(43.09,None,None,None,'铜线圈在磁场里来回运动'),
(45.7,'振膜推动空气',A,'橙色波纹   /   声波示意','它带着振膜'),
(47.03,None,None,None,'推动空气振动'),
(49,'传的是数据',C,'','那一声鼓响'),
(50.44,'响在你耳边',A,'','是耳机在你耳边'),
(52.01,None,None,None,'重新敲出来的'),
(54,'','','','')]
def stamp(n):
    t=round(n/24*1000)
    return f'00:00:{t//1000:02d},{t%1000:03d}'
def layers():
    srt='';ff='ffconcat version 1.0\n'
    for i,(t,h,c,tag,sub) in enumerate(S[:-1]):
        if h:head,col,desc=h,c,tag
        b,e=round(t*24),round(S[i+1][0]*24)
        layer=shade(480 if desc else 398,1338); d=ImageDraw.Draw(layer)
        logo(d,117,col)
        size=min(96,850//len(head))
        text(d,73,230,head,size,white,stroke=2)
        if desc:text(d,80,325,desc,40,col,stroke=1)
        fs=min(71,846//len(sub));assert font(fs).getlength(sub)<900
        text(d,518,1485,sub,fs,white,'mm',4)
        d.rounded_rectangle([161,1580,873,1586],3,fill='#405061')
        d.rounded_rectangle([161,1580,161+round(712*e/1296),1586],3,fill=col)
        layer.save(f'build/title{i}.png',compress_level=1)
        srt+=f'{i+1}\n{stamp(b)} --> {stamp(e)}\n{sub}\n\n'
        ff+=f"file title{i}.png\noption framerate 24\nduration {(e-b)/24:.8f}\n"
    Path('captions.srt').write_text(srt)
    Path('build/type.ffconcat').write_text(ff+f'file title{i}.png\noption framerate 24\n')
def cover():
    raw=sp.check_output(['build/render','1440','45'])
    m=Image.frombytes('RGB',(1440,2560),raw).resize((1080,1920),Image.Resampling.LANCZOS)
    base=Image.new("RGB",m.size,(6,15,26));base.paste(m,(0,142));m=base
    top=shade(554,1430);d=ImageDraw.Draw(top)
    logo(d,140,C)
    text(d,64,304,'没插线，',132,white)
    text(d,64,451,'歌是怎么传的？',129,C,stroke=3)
    text(d,540,1560,'拆开一只蓝牙耳机',75,white,'mm',3)
    Image.alpha_composite(m.convert('RGBA'),top).convert('RGB').save('cover.jpg',quality=95,subsampling=0)
if __name__=='__main__':layers();cover()


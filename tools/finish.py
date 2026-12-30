"""Draw captions and editorial marks at the final output resolution."""
import math,sys,os
from math import sin, cos
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
root=Path('review/20261230_01_第四颗')
gold='#FFBE34'
aqua='#52F7E2'
white='#FFFCF4'
black='#09131E'
red='#FF593C'
@lru_cache(None)
def font(size):
    return ImageFont.truetype(os.getenv('FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),size,index=2)
def ramp(start,peak,power):
    im=Image.new('RGBA',(1,H))
    for y in range(H):
        im.putpixel((0,y),(3,11,21,int(power*max(0,min(1,(y-start)/(peak-start))))))
    return im.resize((W,H))
def text(d,x,y,s,size,col=white,stroke=1):
    d.text((x,y),s,fill=col,font=font(size),anchor='lt',stroke_width=stroke,stroke_fill=col)
def brand(d):
    d.rounded_rectangle((68,150,492,211),radius=14,fill=(2,10,18,182))
    d.polygon([(90,166),(102,175),(114,175),(126,166),(126,193),(90,193)],fill=gold)
    for x in [99,114]:d.rectangle((x,180,x+4,186),fill=black)
    text(d,145,164,'星猫   /   AI 辅助 3D 概念演示',26,white,0)
def cover():
    im=Image.open('build/key.png').convert('RGBA')
    im.alpha_composite(ramp(1120,1640,219))
    d=ImageDraw.Draw(im)
    brand(d)
    text(d,68,1174,'第四颗',142,white,2)
    text(d,64,1440,'为啥卡住？',174,gold,2)
    im.convert('RGB').save(root/'cover.jpg',quality=96,subsampling=0)

def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def project(x,z,az,el,width):
    """Project a feature in the y=0 section plane with the scene camera."""
    k=1-x*sin(az)*cos(el)/(width*2.68)-z*sin(el)/(width*2.68)
    return (round(540+x*cos(az)*1080/(width*k)),
            round(960-(z*cos(el)-x*sin(az)*sin(el))*1080/(width*k)))

def check(d,x,y,t):
    r=round((1+.18*math.sin(min(1,t/.19)*math.pi))*33)
    d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=black)
    d.ellipse((x-r,y-r,x+r,y+r),fill=aqua)
    d.line([(x-17,y-1),(x-4,y+11),(x+16,y-12)],fill=black,width=9,joint='curve')

def marks(d,t):
    intro=t<1.375
    k=smooth((t-15.5)/1.5)
    az,width,focus,cz=(.87+.1*t,12.83-1.35*t,.77,1.17) if intro else (.94-.11*k,11.76+1.01*k,.82,1.01)
    for i in range(4):
        x,y=project(3.6*(i-1.5)-focus,.392-cz,az,.51,width)
        delta=t-(.042+i*.17 if intro else 15.53+i*.156)
        if delta<0: continue
        if intro and i==3:
            y-=64
            r=round(83+10*sin(t*12))
            d.rounded_rectangle((x-r,y-116,x+r,y+121),r,outline='#FE502D',width=11)
            d.rounded_rectangle((x-r+11,y-105,x+r-11,y+110),r-11,outline=white,width=3)
        else:check(d,x-32,y-87,delta)

def highlight(d,t):
    if 4.69<=t<7.5:
        width=4.59-2.08*smooth((t-3.5)/1.34)+.4*smooth((t-6.35)/1.15)
        a,y=project(-.26,.02,.005,0,width)
        b,_=project(.58-.26,.02,.005,0,width)
        if t<5.32:
            k=(t-4.69)/.63
            r=round(47+37*k)
            d.ellipse((a-r,y-r,a+r,y+r),outline=red,width=10)
            for i in range(8):
                u=i*math.pi/4+.21
                d.line([(a+(r+8)*cos(u),y+(r+8)*sin(u)),
                        (a+(r+38)*cos(u),y+(r+38)*sin(u))],fill=gold,width=7)
        else:
            for x,onset,c,direction in [(a,5.32,white,-1),(b,5.67,aqua,1)]:
                if t<onset:continue
                for j in range(0,int(262*smooth((t-onset)/.22)),31):
                    d.line([(x,y+j*direction),(x,y+(j+16)*direction)],fill=c,width=7)
                d.ellipse((x-11,y-11,x+11,y+11),fill=c)
            if t>=5.93:
                end=b-int((b-a)*smooth((t-5.93)/.3))
                d.line((b-12,y,end+11,y),fill=red,width=12)
                d.polygon([(end+3,y),(end+42,y-21),(end+42,y+21)],fill=red)
    if 7.5<=t<10.5:
        k=smooth((t-7.5)/1.7)
        width=5.73-1.13*smooth((t-8.87)/1.63)
        def pt(x,z):return project(x-.705,z+1.78,.37-.366*k,.093-.09*k,width)
        a,y=pt(0,-1.3)
        b,_=pt(.58*(1-smooth((t-8.55)/1.29)),-1.3)
        for j in range(-155,163,29):
            d.line((a,y+j,a,y+j+14),fill=white if t<9.84 else aqua,width=5)
        d.ellipse((b-12,y-12,b+12,y+12),fill=aqua,width=2)
        if t<9.84:
            x2,y2=pt(1.85+.58*(1-smooth((t-8.55)/1.29)),-2.29)
            for i in range(2):
                x=x2-i*46-15*math.sin(11*t)
                d.line([(x,y2-28),(x-26,y2),(x,y2+28)],fill=black,width=18,joint='curve')
                d.line([(x,y2-28),(x-26,y2),(x,y2+28)],fill=gold,width=10,joint='curve')
        else:check(d,a+109,y-46,t-9.84)

# Each caption identifies one visible action. The face gets a silent beat.
cues=[
 (0,'前三颗都拧紧了',white),
 (1.375,'第四颗怎么卡了？',gold),
 (3.5,'看螺丝尖',white),
 (4.69,'顶在孔边了！',gold),
 (5.67,'底下的螺母偏了',white),
 (7.5,'把螺母往左推',gold),
 (9.84,'对齐了！',aqua),
 (11.5,'这次拧进去了',white),
 (13.75,'',white),
 (15.5,'四颗，齐了！',gold),
]
def frame(f):
    t=f/24
    im=base.copy()
    d=ImageDraw.Draw(im)
    start,main,accent=next(c for c in reversed(cues) if t>=c[0])
    if t<1.375 or t>=15.5: marks(d,t)
    highlight(d,t)
    if main:
        size=min(101,int(801/len(main)))
        x=81
        y=1386+round(19*(1-smooth((t-start)/.14)))
        assert x+font(size).getlength(main)<919
        text(d,x+3,y+6,main,size,'#03111F',5)
        text(d,x,y,main,size,accent,1)
    return im

if __name__=='__main__':
    cover()
    base=ramp(1170,1570,184)
    brand(ImageDraw.Draw(base))
    if 'cover' not in sys.argv:
        for f in range(408):sys.stdout.buffer.write(frame(f).tobytes())

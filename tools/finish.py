"""Draw captions and editorial marks at the final output resolution."""
import math,sys,os
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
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
    im.alpha_composite(ramp(990,1680,235))
    d=ImageDraw.Draw(im)
    brand(d)
    text(d,72,1209,'第四颗',139,white,2)
    text(d,68,1398,'它罢工了',189,gold,2)
    d.line((83,1636,315,1636),fill=gold,width=11)
    im.convert('RGB').save(root/'cover.jpg',quality=96,subsampling=0)
def ease(k):return 1-(1-min(1,max(0,k)))**3
def label(d,x,y,s,c):
    width=int(font(34).getlength(s))+41
    d.rounded_rectangle((x,y,x+width,y+64),12,fill=c)
    text(d,x+20,y+14,s,34,black,0)
def pointer(d,t):
    # Projection of the bolt axis and bore centre on the moving section view
    width=4.41-1.96*smooth((t-10.82)/1.70)+.32*smooth((t-13.45)/1.05)
    def px(x):return round(540+(x-.19)*1080/width)
    a,b=px(0),px(.49)
    for x,c,onset,y0,y1 in [(a,white,12.37,652,985),(b,aqua,12.68,995,1223)]:
        q=ease((t-onset)/.23)
        if q<=0:continue
        for y in range(y0,int(y0+q*(y1-y0)),29):d.line((x,y,x,y+14),fill=c,width=5)
        d.ellipse((x-10,982,x+10,1002),fill=c)
    if t>12.87:
        end=a+int((b-a)*ease((t-12.87)/.22))
        d.line((a+10,992,end-12,992),fill=red,width=9)
        d.polygon([(end-6,992),(end-35,974),(end-35,1010)],fill=red)
def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def frame(f):
    t=f/24
    top=t<2.25 or 14.5<=t<16.25
    im=(upper if top else base).copy()
    d=ImageDraw.Draw(im)
    if t<2.25:
        main='让你往里拧' if t<.875 else '怎么往外拔？'
        accent=white if t<.875 else gold
        start=0 if t<.875 else .875
    elif t<8.75:
        num=min(3,int((t-2.75)/2)+1)
        start=[2.25,4.75,6.75][num-1]
        label(d,84,1280,'0%d   /   04'%num,aqua if t>num*2+2.47 else gold)
        main=['给打印件装外壳','我想让电批自己拧','还得知道啥时停'][num-1]
        accent=white
    elif t<10.75:
        label(d,84,1280,'04   /   04',red if t>=9.61 else gold)
        start=8.75 if t<9.62 else 9.62
        main,accent=('最后一颗……',white) if t<9.62 else ('卡住了！',gold)
    elif t<14.5:
        label(d,84,1280,'剖面回放',aqua)
        start=10.75 if t<12.375 else 12.375
        main,accent=('顶到铜螺母边上了',white) if t<12.375 else ('上下孔没对齐',gold)
        pointer(d,t)
    elif t<16.25:
        start=14.5
        main,accent='不硬拧，吸出来',gold
    elif t<17.625:
        start=16.25
        main,accent='还以为它在偷懒',white
    else:
        start=17.625
        main,accent='原来在救我的壳',gold
    size=min(97,int(792/len(main)))
    y=(278 if top else 1378)+round(27*(1-ease((t-start)/.16)))
    assert font(size).getlength(main)<838
    text(d,87,y+6,main,size,'#03111F',5)
    text(d,84,y,main,size,accent,1)
    return im
if __name__=='__main__':
    cover()
    base=ramp(1120,1550,192)
    brand(ImageDraw.Draw(base))
    upper=ramp(650,208,159)
    brand(ImageDraw.Draw(upper))
    if 'cover' not in sys.argv:
        for f in range(456):sys.stdout.buffer.write(frame(f).tobytes())

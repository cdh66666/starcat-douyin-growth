"""Editorial tracks. Run from the project root."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finish import Image,ImageDraw,brand,ramp,text,font,white,gold,aqua,smooth
files={'clock':'20261230_02_逃跑闹钟','cup':'20261230_03_不倒咖啡','bud':'20261230_04_沙发夹爪'}
covers={'clock':('贪睡键','只给按一次',gold),
        'cup':('同样倾斜','谁会洒？',aqua),
        'bud':('沙发缝里','捞耳机',gold)}
lines={
'clock':[(0,'按下贪睡键'),(1.17,'再睡五分钟',aqua),(2.88,'又响了！'),(3.78,'再按一次？'),(4.95,'按空了！',gold),(6.1,'它自己开跑了'),(8.26,'还跑到拖鞋旁边'),(10.27,'左脚……'),(11.22,'右脚……'),(12.78,'终于够得着了'),(14.84,'等等，我起床了？',gold)],
'cup':[(0,'托盘一歪'),(.66,'咖啡洒了！',gold),(2.34,'这杯白买了'),(3.25,'换个能转的杯托'),(5.29,'杯底加块配重'),(7.0,'同样往右倾'),(8.36,'杯子还立着',aqua),(9.5,'换方向'),(10.63,'看，液面没漫出来'),(12,''),(14,'只演示倾斜'),(15,'急刹还没测',gold)],
'bud':[(0,'耳机掉进沙发缝！',gold),(1.66,'差这么一截'),(3.82,'换两根细爪'),(5.1,'沿两侧往下探'),(7.06,'绕到底下再收拢',gold),(8.4,'托住了！',aqua),(10.48,'出缝了'),(11.34,'顺路送回充电盒'),(14.12,'这下凑齐了',gold)]}
events={'clock':[1.01,2.85,4.15,5.23,5.87,9.93,11.25,12.14,14.23],'cup':[.86,1.22,3.25,5.12,6.6,7.86,11.23,12.86,15.77],'bud':[1.32,2.38,3.86,6.93,8.08,11.31,12.91,14.08,14.54]}
def pill(d,x,y,s,col):
    width=round(font(47).getlength(s))+44
    d.rounded_rectangle((x,y,x+width,y+79),18,fill=(4,15,25,232))
    text(d,x+21,y+12,s,47,col)
def emphasis(d,key,t):
    if key=='cup':
        if t<2.34 or 7<=t<9.34:
            pill(d,80,283,'固定杯座' if t<3 else '悬挂杯托',gold if t<3 else aqua)
        if 3.5<=t<5.26:
            r=round(1080*.48/(4.17-1.01*smooth((t-3.25)/1.43)))
            d.arc((540-r,960-r,540+r,960+r),-128,-128+int(322*smooth((t-3.5)/.43)),fill=gold,width=10)
            d.line([(540,960-r),(540,679),(650,606)],fill=gold,width=6)
            pill(d,610,537,'转轴',gold)
        if 5.35<=t<6.93:
            h=round(844+288*smooth((t-5.35)/.41))
            d.line((854,766,854,h),fill='#101726',width=22)
            d.line((854,766,854,h),fill=aqua,width=10)
            d.polygon([(854,h+41),(820,h-9),(888,h-9)],fill=aqua)
            pill(d,753,684,'重力',aqua)
        if 12<=t<14:
            d.rectangle((0,954,1080,966),fill='#0A141E')
            pill(d,70,245,'固定',gold)
            pill(d,70,1000,'悬挂',aqua)
    if key=='bud' and 2.31<=t<3.12:
        # Visualize the remaining gap between the finger and the earbud.
        for y in range(1000,1300,31):
            d.line((540,y,540,y+15),fill=gold,width=7)
        d.line((497,993,583,993),fill=gold,width=7)
        d.line((497,1301,583,1301),fill=gold,width=7)
def titles(key):
    target=Path('review')/files[key]
    im=Image.open('build/shorts/'+key+'.png').convert('RGBA')
    im.alpha_composite(ramp(1060,1650,231))
    d=ImageDraw.Draw(im)
    brand(d)
    first,second,color=covers[key]
    y=1350 if key=="clock" else 1231
    for word,size,yy,col in [(first,min(135,872//len(first)),y,white),(second,min(186,900//len(second)),1490 if key=='clock' else 1460,color)]:
        text(d,76,yy+6,word,size,'#0A1823',6)
        text(d,72,yy,word,size,col,2)
    im.convert('RGB').save(target/'cover.jpg',quality=96,subsampling=0)
    base=ramp(1160,1540,188)
    top=ramp(668,190,192)
    for layer in [base,top]:brand(ImageDraw.Draw(layer))
    for f in range(384):
        t=f/24
        up=(key=="bud" and 1.66<=t<11.3) or (key=="clock" and 8.25<=t<12.73) or (key=="cup" and 1.46<=t<3.25)
        img=(top if up else base).copy()
        if key=="cup" and 12<=t<14:
            img=Image.new('RGBA',(1080,1920))
            brand(ImageDraw.Draw(img))
        d=ImageDraw.Draw(img)
        emphasis(d,key,t)
        start,s,*color=next(row for row in reversed(lines[key]) if t>=row[0])
        y=(284 if up else 1370)+round(22*(1-smooth((t-start)/.16)))
        if not s:
            sys.stdout.buffer.write(img.tobytes())
            continue
        if key=="cup" and 1.46<=t<2.34:y=389
        size=min(101,808//len(s))
        assert 83+font(size).getlength(s)<906
        text(d,85,y+6,s,size,'#06111C',5)
        text(d,82,y,s,size,color[0] if color else white,1)
        sys.stdout.buffer.write(img.tobytes())
if __name__=='__main__':
    if len(sys.argv)==3:print('review/'+files[sys.argv[1]])
    else:titles(sys.argv[1])

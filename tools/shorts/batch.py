"""Editorial tracks. Run from the project root."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from finish import Image,ImageDraw,brand,ramp,text,font,white,gold,aqua,smooth
files={'clock':'20261230_02_逃跑闹钟','cup':'20261230_03_不倒咖啡','bud':'20261230_04_沙发夹爪'}
covers={'clock':('再睡五分钟？','它跑了！',gold),
        'cup':('托盘斜了','咖啡没洒',aqua),
        'bud':('耳机掉进','沙发缝了',gold)}
lines={
'clock':[(0,'闹钟只让赖床一次'),(1.63,'再睡五分钟',gold),(3.75,'又响了！'),(4.58,'还想按？'),(5.92,'它先溜了！',gold),(7.96,'追闹钟，得下床'),(10.78,'它还挺会挑地方'),(12.86,'就停在拖鞋旁边',aqua),(14.45,'行，我起。',gold)],
'cup':[(0,'托盘一歪……'),(1.13,'咖啡先下车了',gold),(3.99,'把杯子吊起来呢？'),(6.25,'托盘往右斜'),(7.65,'杯子自己摆正',aqua),(8.84,'换边再来'),(10.45,'还是正的',aqua),(11.34,'看杯口，没洒！',gold),(13.41,'急刹车能扛住吗？')],
'bud':[(0,'耳机掉进沙发缝！',gold),(1.96,'看得见，够不着'),(3.84,'派两根细爪下去'),(5.45,'从耳机两边绕过去'),(7.25,'小钩子往里收',gold),(8.64,'托住了！',aqua),(10.16,'慢慢提上来'),(11.61,'还有送回家的服务'),(13.52,'两只终于凑齐了',gold)]}
events={'clock':[1.61,3.76,5.42,6.98,10.64,12.6,13.08],'cup':[1.54,4.05,6.27,8.09,10.73,13.2,15.47],'bud':[1.77,3.86,6.95,8.11,11.22,12.97,14.08,14.54]}
def titles(key):
    target=Path('review')/files[key]
    im=Image.open('build/shorts/'+key+'.png').convert('RGBA')
    im.alpha_composite(ramp(1060,1650,231))
    d=ImageDraw.Draw(im)
    brand(d)
    first,second,color=covers[key]
    y=1210 if key=='clock' else 1236
    for word,size,yy,col in [(first,min(146,872//len(first)),y,white),(second,188,1429,color)]:
        text(d,76,yy+6,word,size,'#0A1823',6)
        text(d,72,yy,word,size,col,2)
    im.convert('RGB').save(target/'cover.jpg',quality=96,subsampling=0)
    base=ramp(1160,1540,188)
    top=ramp(668,190,192)
    for layer in [base,top]:brand(ImageDraw.Draw(layer))
    for f in range(384):
        t=f/24
        up=(key=='bud' and 5.42<=t<11.3) or (key=='clock' and t>=10.75)
        img=(top if up else base).copy()
        d=ImageDraw.Draw(img)
        start,s,*color=next(row for row in reversed(lines[key]) if t>=row[0])
        y=(284 if up else 1370)+round(22*(1-smooth((t-start)/.16)))
        size=min(101,808//len(s))
        assert 83+font(size).getlength(s)<906
        text(d,85,y+6,s,size,'#06111C',5)
        text(d,82,y,s,size,color[0] if color else white,1)
        sys.stdout.buffer.write(img.tobytes())
if __name__=='__main__':
    if len(sys.argv)==3:print('review/'+files[sys.argv[1]])
    else:titles(sys.argv[1])

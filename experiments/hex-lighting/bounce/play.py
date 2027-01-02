from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
import numpy as np
from pathlib import Path
import time,json
exec(Path('../play.py').read_text().split('dark=')[0])
out=Image.new('RGB',(1200,1730),'#10161e')
d=ImageDraw.Draw(out)
def label(x,y,msg,n=28):
    d.text((x,y),msg,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2),anchor='lt',fill='#eef7fa')
label(32,24,'星猫造物局   /   六角槽布光测试',42)
label(32,104,'A    原布光',32)
label(610,104,'B    哑光底板 + 反射补光',32)
stats={}
for i,f in enumerate([172,261]):
    x,y,l=cfg['crops'][str(f)]
    for j,root in enumerate(['../build','build']):
        pic=finish(Image.open(root+'/b%d.png'%f).convert('RGB'))
        pic=pic.crop((x,y,x+l,y+l)).resize((556,556),Image.Resampling.LANCZOS)
        out.paste(pic,(32+j*578,157+i*568))
        if not i:
            v=np.asarray(pic.convert('L'))
            stats[str(j)]=[round(float(v[88:148,52:140].mean()),1),round(float(v[430:455,282:318].mean()),1)]
label(32,1312,'同一补光帧   /   仅切换色彩变换，右两图叠加轻微光晕',26)
for i,name in enumerate(['AgX','PBR Neutral','AgX + 低光晕','AgX + 中光晕']):
    im=Image.open('build/'+('neutral' if i==1 else 'agx')+'.png').convert('RGB')
    if i>1:
        t=time.perf_counter()
        a=np.asarray(im,dtype='f')
        b=gaussian_filter(np.maximum(a-196,0),(9,9,0))
        im=Image.fromarray(np.uint8(np.clip(a+b*(.1 if i==2 else .25),0,255)))
        stats[name]=round(time.perf_counter()-t,4)
    out.paste(im.crop((0,268,466,734)).resize((272,272)),(32+286*i,1362))
    label(32+286*i,1652,name,23)
out.save('lighting.jpg',quality=92,subsampling=0)
out.resize((500,721)).save('build/q.png')
Path('build/grade.json').write_text(json.dumps(stats,ensure_ascii=False))

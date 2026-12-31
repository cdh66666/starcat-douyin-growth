"""Two matched crops, no reconstruction or retouching of individual parts."""
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import median_filter, gaussian_filter
from PIL import Image,ImageDraw,ImageFont
cfg=json.loads(Path('preset.json').read_text())
g=cfg['grade']
def finish(im):
    # Low-cost range-aware spatial filter on display RGB, not a temporal denoiser.
    a=np.asarray(im,dtype='f')
    med=median_filter(a,size=(3,3,1))
    a=np.where(np.mean(np.abs(a-med),axis=2,keepdims=True)>58,med,a)
    pad=np.pad(a,((2,2),(2,2),(0,0)),mode='reflect')
    total=np.zeros_like(a)
    weight=np.zeros_like(a[:,:,:1])
    h,w=a.shape[:2]
    for y in range(-2,3):
        for x in range(-2,3):
            b=pad[2+y:2+y+h,2+x:2+x+w]
            diff=np.mean((a-b)**2,axis=2,keepdims=True)
            k=np.exp(-diff/(2*g['range_sigma']**2)-(x*x+y*y)/3.2)
            total+=b*k
            weight+=k
    c=total/weight/255.
    # Soft hue key lowers bright cyan paint while keeping specular whites.
    key=np.clip((c[:,:,2:3]-c[:,:,0:1]-.06)*7,0,1)*np.clip((.998-c[:,:,1:2])*8,0,1)
    key=gaussian_filter(key,(2,2,0))
    v=g['toe']*c+(1-g['toe'])*c**g['power']
    gray=v.mean(axis=2,keepdims=True)
    v=(gray+(v-gray)*g['saturation'])*(1-g['cool_attenuation']*key)
    return Image.fromarray(np.uint8(np.clip(v*255+.5,0,255)))

dark='#101419'
paper='#f5f4ef'
pale='#a4b0ba'
cyan='#69ebdc'
gold='#e6b779'
board=Image.new('RGB',(1376,1732),dark)
d=ImageDraw.Draw(board)
def label(x,y,msg,size,color):
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)
    d.text((x,y),msg,font=f,fill=color,anchor='lt')
label(46,36,'星猫造物局    /    材质测试     01',26,cyan)
label(44,90,'六角槽怎么卡住螺母？',57,paper)
label(48,187,'原版   /   Embree',32,pale)
label(698,187,'试验版   /   Cycles  +  调色',32,gold)
times=json.loads(Path('build/times.json').read_text())
for i,frame in enumerate(cfg['frames']):
    key=str(frame)
    left,top,side=cfg['crops'][key]
    y=242+i*709
    for prefix,x in [('a',46),('b',700)]:
        im=Image.open('build/%s%d.png'%(prefix,frame)).convert('RGB')
        if prefix=='b':
            im=finish(im)
            im.save('build/c%d.png'%frame)
        crop=im.crop((left,top,left+side,top+side))
        board.paste(crop.resize((630,630),Image.Resampling.LANCZOS),(x,y))
    label(46,y+649,('01   对准槽口，观察内孔与棱边','02   嵌入槽底，观察六边间隙与标记')[i],29,paper)
    t=times[key]
    label(847,y+652,'%.2f 秒    /    渲染  %.2f s  →  %.2f s'%(frame/cfg['fps'],t['embree_seconds'],t['cycles_seconds']),24,pale)
d.line((46,1661,1330,1661),fill='#39454d',width=2)
label(46,1681,'同一模型   ·   同一机位   ·   左右等比裁切                                       3D 动画关键帧',23,pale)
board.save('compare.jpg',quality=94,subsampling=0,optimize=True)
board.resize((688,866),Image.Resampling.LANCZOS).save('build/small.png')


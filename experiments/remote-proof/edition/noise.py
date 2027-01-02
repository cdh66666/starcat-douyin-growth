import numpy as np, json, time
from scipy.ndimage import gaussian_filter as blur,median_filter,uniform_filter
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
b=Path('build')
def load(n):return Image.open(b/(n+'.png')).convert('RGB')
def polish(im):
    x=np.array(im,dtype='f')
    l=x.mean(axis=2)
    med=median_filter(l,3)
    hot=(l-med>34)&(l>med*1.46)
    if hot.any():
        patch=blur(x,(.85,.85,0))
        x[hot]=patch[hot]
    l=x.mean(axis=2)
    guide=blur(l,.72)
    # More suppression in patches of asphalt, less across spokes and tire edges.
    var=np.maximum(0,uniform_filter(guide**2,5)-uniform_filter(guide,5)**2)
    k=np.clip((var-9)/(var+168),0,.92)[:,:,None]
    out=k*(.60*x+.40*blur(x,(.63,.63,0)))+(1-k)*blur(x,(1.33,1.33,0))
    return Image.fromarray(np.uint8(np.clip(out+.5,0,255)))
def new(i):return polish(load(('car' if i<30 else 'lit')+'%02d'%i))
def ab():
    im=Image.new('RGB',(1430,1470),'#0d1620')
    d=ImageDraw.Draw(im)
    def text(x,y,s,size=26,c='#f6f7f9'):
        d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2),anchor='lt',fill=c)
    text(32,30,'行驶段  /  同机位、同几何、每像素 7 样本',41)
    for j,label in enumerate(['A    原固定灯光','B    灯光跟随车轴','C    跟随灯光 + 保边降噪']):
        text(31+460*j,108,label,28,'#66dee8')
    table=[]
    for row,i in enumerate([38,49,61]):
        y=161+row*370
        panels=[load('car%d'%i),load('lit%d'%i),new(i)]
        vals=[]
        for j,v in enumerate(panels):
            im.paste(v.crop((0,237,450,553)),(28+460*j,y))
            arr=np.asarray(v,dtype=float).mean(axis=2)
            patch=arr[216:256,52:118]
            rms=(patch-blur(patch,1.25)).std()
            vals.append([round(float(arr[329:469,80:354].mean()),2),round(float(rms),3)])
            text(29+460*j,y+324,'帧 %02d     局部亮度 %.1f    噪声估计 %.1f'%(i,*vals[-1]),21)
        table.append(vals)
    text(30,1302,'亮度为车身区域的平均灰度。噪声用同一块路面的高频残差标准差估算。',28)
    text(30,1364,'右栏保留轮胎边界和轮毂反光。纹理和细小沟槽也可能被平滑。',26,'#abc6d3')
    im.save('light.jpg',quality=94)
    im.resize((800,822)).save(b/'small.jpg')
    (b/'noise.json').write_text(json.dumps(table))
    print(table)
if __name__=='__main__':ab()


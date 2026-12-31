from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
W,H=1080,1920
def face(size):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)
def identity(d):
    d.rounded_rectangle((60,110,495,176),14,fill=(3,14,24,192))
    d.rounded_rectangle((62,116,69,170),3,fill='#67ffff')
    d.text((89,142),'星猫一分钟  /  AI 原理示意',font=face(31),fill='#f4fbfe',anchor='lm')
def frames():
    timeline=[(0,''),(92,'存在检测传感器'),(118,''),(408,'')]
    src='ffconcat version 1.0\n'
    for i,(frame,label) in enumerate(timeline[:-1]):
        img=Image.new('RGBA',(W,H))
        d=ImageDraw.Draw(img)
        if label:
            d.rounded_rectangle((257,568,810,670),27,fill=(4,16,25,206))
            d.text((529,615),label,font=face(60),fill='#aafffb',anchor='mm')
        identity(d)
        img.save(f'build/layer{i}.png')
        src+=f'file layer{i}.png\noption framerate 24\nduration {(timeline[i+1][0]-frame)/24:.9f}\n'
    Path('build/type.ffconcat').write_text(src+'file layer2.png\noption framerate 24\n')
def cover():
    base=Image.open('build/hero.png').convert('RGBA')
    title=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(title)
    d.text((540,83),'星 猫 一 分 钟   /   存 在 检 测',font=face(36),anchor='mm',fill='#70f7f0')
    d.text((540,219),'门怎么又开了？',font=face(129),anchor='mm',fill='white',stroke_width=2,stroke_fill='#092439')
    Image.alpha_composite(base,title).convert('RGB').save('cover.jpg',quality=95,subsampling=0)
if __name__=='__main__':frames();cover()

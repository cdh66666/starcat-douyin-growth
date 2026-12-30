import os
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from lines import segments
base=Path('build/lift');out=Path('review/EXP03_下楼发电');out.mkdir(parents=True,exist_ok=True)
white='#fffefd';coal='#08121c';orange='#ffb138';cyan='#89efe9';red='#ff705f';green='#6affbf'
@lru_cache(None)
def font(s):return ImageFont.truetype(os.getenv('FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),s,index=2)
def txt(d,xy,s,size,col=white,stroke=4,anchor='mm',limit=0):
 while limit and font(size).getlength(s)>limit:size-=1
 d.text((xy[0],xy[1]+3),s,font=font(size),anchor=anchor,fill=coal,stroke_width=stroke+2,stroke_fill=coal)
 d.text(xy,s,font=font(size),anchor=anchor,fill=col,stroke_width=stroke,stroke_fill=coal)
def fade():
 x=np.interp(np.arange(1920),[0,380,1200,1920],[205,15,0,175]).astype('uint8')
 im=Image.new('RGBA',(1080,1920),coal);im.putalpha(Image.fromarray(x[:,None]).resize(im.size));return im
def ident(d):
 d.rectangle((68,114,75,184),fill=orange);txt(d,(94,112),'星猫机械城   /   03',34,white,1,'lt')
 txt(d,(95,159),'AI 生成   ·   虚构工程实验',26,white,1,'lt')
def project():
 out={}
 for r in (base/'points.txt').read_text().splitlines():
  if r.startswith('@ '):
   _,i,*a=r.split();out[int(i)]=np.asarray(a,float).reshape(-1,2)
 return out
P=project()
def arrow(d,a,b,c):
 a=np.asarray(a);b=np.asarray(b);v=(b-a)/max(1,np.linalg.norm(b-a));q=np.array([-v[1],v[0]])
 d.line([tuple(a),tuple(b)],fill=coal,width=14);d.line([tuple(a),tuple(b)],fill=c,width=7)
 for k in (-1,1):d.line([tuple(b),tuple(b-35*v+18*k*q)],fill=c,width=7)
def cover():
 im=Image.fromarray(np.array(Image.open(base/'cover.png').convert('RGBA')));im.alpha_composite(fade());d=ImageDraw.Draw(im);ident(d)
 txt(d,(68,318),'空梯下楼',142,white,4,'lm');txt(d,(68,504),'居然在用电？',112,orange,4,'lm')
 txt(d,(70,1498),'装满货，反而能发电',71,white,4,'lm',950)
 im.convert('RGB').save(out/'cover.jpg',quality=97,subsampling=0)
 for h,n in [(1440,'3x4'),(810,'4x3')]:
  q=im.crop((0,(1920-h)//2,1080,(1920+h)//2)).convert('RGB')
  d=ImageDraw.Draw(q);txt(d,(55,130),'星猫机械城 / 03',41,white,2,'lm')
  txt(d,(55,280),'空梯下楼',112,white,3,'lm');txt(d,(55,410),'反而用电？',101,orange,3,'lm')
  txt(d,(55,h-123),'配重把差别放大',56,white,3,'lm')
  q.save(out/f'cover-{n}.jpg',quality=97,subsampling=0)
def title(i):
 t=i/24;im=fade();d=ImageDraw.Draw(im);ident(d);p=P[i]
 if t<2.76:
  txt(d,(70,300),'空轿厢   /   下行',62,orange,3,'lm');arrow(d,p[0],[p[0][0],min(1610,p[0][1]+230)],orange)
 elif t<5:
  txt(d,(70,300),'同一台电机   /   货物加入',54,orange,3,'lm')
 elif t<8.25:
  txt(d,(70,300),'维修楼 L01   /   已恢复',56,green,3,'lm')
 elif t<11.12:
  txt(d,(70,300),'空轿厢 = 4 份',68,orange,3,'lm')
 elif t<14:
  txt(d,(70,300),'配重 = 6 份',68,cyan,3,'lm')
 elif t<19.75:
  txt(d,(70,300),'空载下行   /   还差 2 份',58,red,3,'lm')
 elif t<22.76:
  txt(d,(70,300),'加 2 箱   /   4 + 2 = 6',60,orange,3,'lm')
 elif t<27.5:
  txt(d,(70,300),'6 : 6   /   平衡',74,green,3,'lm')
 elif t<30:
  txt(d,(70,300),'匀速   /   只补损耗',56,cyan,3,'lm')
 elif t<35.52:
  txt(d,(70,300),'8 : 6   /   重的一边下行',55,orange,3,'lm');arrow(d,p[4],[p[4][0],min(1580,p[4][1]+190)],orange)
 elif t<39:
  txt(d,(70,300),'电机反拖   /   回收一部分',55,green,3,'lm');arrow(d,p[2],[p[2][0],max(260,p[2][1]-210)],green)
 elif t<42.28:
  txt(d,(70,300),'能量回楼下   /   灯亮',59,green,3,'lm')
 elif t<45.24:
  txt(d,(70,300),'但上行仍要花电',62,red,3,'lm')
 else:
  txt(d,(70,300),'下一项工程   /   直角窗台',54,orange,3,'lm')
 a,b,st=next(r for r in segments if t<r[1]);rows=st.split('|');y=1450-49*(len(rows)-1)
 for j,s in enumerate(rows):txt(d,(515,y+98*j),s.rstrip('。，'),76,white,5,limit=875)
 return im
if __name__=='__main__':
 cover()
 for i in range(1152):print('',end='') or __import__('sys').stdout.buffer.write(title(i).tobytes())

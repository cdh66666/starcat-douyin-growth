"""2D explanatory overlay is projected onto the Blender stage at emitter height."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from pathlib import Path
from functools import lru_cache
import json,subprocess as sp,time,sys
dpath=Path('build')
@lru_cache(None)
def font(sz):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',sz,index=2)
white='#f3f6f9'; gold='#ffba64'; blue='#5de3ff'; red='#ff8763'; bg='#0b141e'
def label(d,x,y,s,n=36,c=white):
 d.text((x,y+2),s,font=font(n),fill=bg,anchor='mm',stroke_width=3,stroke_fill=bg)
 d.text((x,y),s,font=font(n),fill=c,anchor='mm')
def tag(d,x,y,s,n=30,c=white):
 w=int(d.textlength(s,font(n))/2)+21
 d.rounded_rectangle((x-w,y-n*.85,x+w,y+n*.85),n*.52,fill=bg,outline=c,width=2)
 label(d,x,y-2,s,n,c)
def gradient(im):
 h=np.arange(im.height)
 f=np.clip((h-1290)/160,0,1)*.92+np.clip((260-h)/170,0,1)*.9
 return Image.composite(Image.new('RGB',im.size,bg),im,Image.fromarray(np.uint8(f*255)[:,None]).resize(im.size))
def end(im,text,sub):
 d=ImageDraw.Draw(im)
 label(d,444,1401,text,37)
 label(d,444,1477,sub,26,'#c1d3e3')
 label(d,444,1548,'星猫一分钟    /    AI 三维示意',20,'#849aaf')
def arrow(d,x,y,color,hit):
 if hit:
  d.line([(x-19,y),(x-5,y+14),(x+21,y-17)],fill=color,width=8)
 else:
  for s in [-1,1]:d.line((x-15,y-s*15,x+15,y+s*15),fill=color,width=8)
points=json.loads((dpath/'points.json').read_text())
base=gradient(Image.open(dpath/'desk.png').convert('RGB').filter(ImageFilter.GaussianBlur(.66)))
inside=gradient(Image.open(dpath/'cut.png').convert('RGB').resize((900,1600),Image.Resampling.LANCZOS))
def signals(im,t):
 a=np.asarray(im).copy()
 y,x=np.mgrid[665:1190,0:900].astype('f')
 rgb=a[665:1190].astype('f')
 l,r=points[3:5]
 D=l[1]-y
 u=np.abs(x-l[0])
 aperture=9+.166*D
 # Narrow light cone is clipped at the near surface of the opaque board.
 mask=np.clip((aperture-u)/3+.5,0,1)*(D>0)*(y>=points[5][1])
 dx=x-r[0];dy=(y-r[1])*(points[1][0]-450)/(800-points[2][1])
 R=np.hypot(dx,dy)
 clip=(x>454)*(y>=679)*((y<points[6][1])|(y>818))*(y<=1083)
 # Ordered pulses describe one abstract command. Timing is not an RF or IR protocol.
 for seed in [.28,.62,1.25,2.22,2.56,3.19]:
  age=t-seed
  if not 0<age<1.62:continue
  front=340*age
  long=seed in (1.25,3.19)
  heat=np.clip((front-D)/12,0,1)*np.clip((D-front+(148 if long else 87))/35,0,1)
  s=heat*mask
  rgb+=s[:,:,None]*np.array([212,43,8])
  rgb+=np.exp(-((u/(aperture.clip(1)*.39))**2))[:,:,None]*s[:,:,None]*np.array([155,153,84])
  if 230<front<385:
   h=np.exp(-((D-235)**2/90+(u/43)**2))*(y>793)
   rgb+=h[:,:,None]*np.array([180,41,4])
  field=np.exp(-((R-front)*.18)**2)+.21*np.exp(-((R-front)*.043)**2)
  if long:field+=.64*np.exp(-((R-front+23)*.12)**2)*(R>9)
  field*=clip*np.clip((466-R)/120,0,1)*np.clip((255-abs(dx))/43,0,1)
  rgb+=field[:,:,None]*np.array([10,142,215])
  for xx,yy,co in [(*l,[230,64,16]),(*r,[16,145,228])]:
   if age<.22:rgb+=np.exp(-((x-xx)**2+(y-yy)**2)/470)[:,:,None]*np.array(co)
  if 365<front<441:
   rgb+=np.exp(-((x-r[0])**2+(y-685)**2)/690)[:,:,None]*np.array([16,184,220])
 a[665:1190]=np.clip(rgb,0,255)
 return Image.fromarray(a)
def lab(t):
 im=signals(base,t)
 d=ImageDraw.Draw(im)
 label(d,447,92,'同按「前进」，谁能收到？' if t<2.15 else '同是电磁波，波长差约 13 万倍',46)
 for x,kind,unit,c in [(229,'红外光','940 nm',red),(671,'无线电','2.4 GHz · 约 12.5 cm',blue)]:
  label(d,x,196,kind,43,c)
  label(d,x,260,unit,31)
  if .19<t<.68 or 2.15<t<2.65:
   d.ellipse((x-63,1082,x+63,1208),outline=c,width=6)
  if t>2.14:
   tag(d,x,376,'未收到' if x==229 else '已收到',29,c)
   arrow(d,x+109,375,c,x>400)
 tag(d,449,770,'不透红外的非金属板',27)
 if t<2.15:end(im,'红外光被挡住，电波能穿过','两种遥控方式对照 · 传播过程慢放示意')
 else:end(im,'换成金属板，无线电也可能受阻','波长按空气估算 · 波形、速度与尺度均为示意')
 return im
def chassis(t):
 im=inside.copy()
 d=ImageDraw.Draw(im)
 label(d,448,107,'收到的是什么？',50)
 label(d,448,205,'短   短   长    →    解码为「前进」',34,blue)
 for i,(x,y) in enumerate(json.loads((dpath/'cut.json').read_text())[1:]):
  if t<[0,.41,.82][i]:continue
  color=[blue,gold,gold][i]
  a,b=[(688,420),(168,700),(617,1167)][i]
  d.line([(x,y),(x+(a-x)*.64,b),(a,b)],fill=color,width=3)
  d.ellipse((x-9,y-9,x+9,y+9),fill=color,outline=bg,width=2)
  tag(d,a,b,['接收器','车载电池','驱动电机'][i],31,color)
 if t>.45:
  for i in range(4):
   u=((t-.45)*1.79+i*.25)%1
   x=462-63*u;y=841+128*u
   d.ellipse((x-5,y-5,x+5,y+5),fill=gold)
 end(im,'指令告诉车要做什么','脉冲节奏仅为编码示例')
 return im
def race(i):
 im=Image.open(dpath/('car%02d.png'%i)).convert('RGB')
 # Use a smooth highlight-preserving lift as the car leaves the key light.
 k=max(0.,(i-27)/34)**1.75
 a=np.asarray(im,dtype=np.float32)/255
 a=1-(1-a)**(1+.99*k)
 im=Image.fromarray(np.uint8(255*a)).filter(ImageFilter.GaussianBlur(.57))
 im=gradient(im.resize((900,1600),Image.Resampling.LANCZOS))
 fog=np.clip((408-np.arange(1600))/196,0,1)
 im=Image.composite(Image.new('RGB',im.size,bg),im,Image.fromarray(np.uint8(fog*255)[:,None]).resize(im.size))
 d=ImageDraw.Draw(im)
 label(d,446,134,'遥控器发指令',49,blue)
 label(d,446,222,'车载电池给电机供电',48)
 end(im,'车轮靠车上的电转起来','无线电传递控制信息 · 去壳演示')
 return im
def compose(i):
 return lab(i/20) if i<88 else chassis((i-88)/20) if i<134 else race(i-134)
if __name__=='__main__':
 if 'still' in sys.argv:
  for i in [32,75,124,134]:
   compose(i).resize((315,560)).save(dpath/('s%d.png'%i))
 else:
  t=time.perf_counter()
  enc=sp.Popen('ffmpeg -v error -y -f rawvideo -s 900x1600 -r 20 -pix_fmt rgb24 -i - -an -vf hqdn3d=2:1.5:2.5:2 -c:v libx264 -crf 16 -threads 6 -preset fast -movflags +faststart -pix_fmt yuv420p proof.mp4'.split(),stdin=sp.PIPE)
  for i in range(196):enc.stdin.write(compose(i).tobytes())
  enc.stdin.close()
  assert enc.wait()==0
  (dpath/'encode.json').write_text(str(round(time.perf_counter()-t,3)))


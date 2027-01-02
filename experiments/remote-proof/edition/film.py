"""Run from experiments/remote-proof using python edition/film.py."""
from noise import new, polish, load
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from play import Image,ImageDraw,ImageFilter,label,tag,font,red,blue,gold,bg,white,base,gradient,points,signals,lru_cache,sp,np,json
b=Path('build')
F=20
W,H=900,1600
def ease(t):
 t=min(1,max(0,t))
 return t*t*(3-2*t)
@lru_cache(22)
def pic(name):
 return polish(load(name))
def cutin(im,scale=1,offset=0):
 # Slow optical crop within overscan
 w,h=im.size
 ww=w/scale
 hh=ww*1.16
 x=(w-ww)*.5;y=(h-hh)*.5+offset
 v=im.transform((900,1044),Image.Transform.EXTENT,(x,y,x+ww,y+hh),Image.Resampling.BILINEAR)
 r=Image.new('RGB',(W,H),bg);r.paste(v,(0,267))
 return r
def text(d,y,txt,sz=49,c=white):
 if txt:label(d,445,y,txt,min(int(799/len(txt)),sz),c)
def story(im,headline,foot,sub='',section=''):
 d=ImageDraw.Draw(im)
 if section:text(d,70,section,27,blue)
 text(d,165,headline,52)
 text(d,1381,foot,40,gold)
 text(d,1469,sub,29,'#d6e6ee')
 label(d,444,1556,'星猫一分钟   /   AI 三维示意',21,'#7f9db6')
 return im
def drawpulse(d,center,y,t,pattern='001',col=blue,scale=1,legend=True):
 x=center-185*scale
 for j,sym in enumerate(pattern):
  size=(52 if sym=='0' else 122)*scale
  pos=x+j*160*scale
  q=min(1,max(0,(t-j*.58)/(.21 if sym=='0' else .43)))
  d.rounded_rectangle((pos-67*scale,y-34*scale,pos+67*scale,y+34*scale),9,fill=bg,outline='#4d5f72',width=2)
  if q>0:
   d.rounded_rectangle((pos-size*.5,y-15*scale,pos-size*.5+q*size,y+15*scale),5,fill=col)
  if legend and q>=.96:label(d,pos,y+74*scale,'短' if sym=='0' else '长',int(29*scale),col)
def spot(im,x,y,rgb,sigma=26):
 x=int(x);y=int(y);n=int(3*sigma)
 a,b=max(0,x-n),max(0,y-n)
 u,v=min(W,x+n),min(H,y+n)
 if u<=a or v<=b:return
 yy,xx=np.ogrid[b:v,a:u]
 hot=np.exp(-((yy-y)**2+(xx-x)**2)/(2*sigma*sigma))
 im.paste(Image.fromarray(np.uint8(np.clip(np.asarray(im.crop((a,b,u,v)))+hot[:,:,None]*np.array(rgb),0,255))),(a,b))
def pointer(d,x,y,tx,ty,s,c):
 d.line([(x,y),(tx*.8+x*.2,ty),(tx,ty)],fill=c,width=4)
 d.ellipse((x-9,y-9,x+9,y+9),fill=c,outline=bg,width=2)
 tag(d,tx,ty,s,33,c)
def blink(t):
 return any(0<=t-a<k for a,k in [(0,.21),(.58,.21),(1.16,.43)])
@lru_cache(4)
def right(i):
 return pic('right%02d'%i)
def board(t,part):
 # Base image and rendered crop share an orthographic projection.
 im=signals(base,t+.26) if t<4.4 else base.copy()
 if part==0:
  if t>=2.25:
   j=min(38,16+round((t-2.25)*20))
   v=right(j)
   mask=Image.new('L',v.size,0)
   ImageDraw.Draw(mask).rectangle((19,40,430,638),fill=255)
   im.paste(v,(450,64),mask.filter(ImageFilter.GaussianBlur(9)))
  d=ImageDraw.Draw(im)
  text(d,81,'同按前进，怎么只跑了一辆？',49)
  for x,c,n in [(229,red,'红外遥控'),(671,blue,'无线电遥控')]:
   if t<2.23:tag(d,x,238,n,31,c)
   if t<.55:d.ellipse((x-65,1080,x+65,1210),outline=c,width=6)
   if t>2.28:tag(d,x,609,'没收到' if x<390 else '收到，出发',32,c)
  tag(d,448,770,'同一块不透红外的非金属板',27)
  text(d,1414,'先看遥控器发出的东西' if t>3.2 else '两辆车，接收方式不同',36)
  text(d,1490,'红外光与无线电均不可见 · 传播示意',25,'#beccde')
  return im
 d=ImageDraw.Draw(im)
 if part==1:
  # Enlarge the common obstacle and arrival at each receiver.
  z=1+.35*ease(t/3)
  im=im.transform((900,1600),Image.Transform.EXTENT,(450-450/z,800-800/z,450+450/z,800+800/z),Image.Resampling.BILINEAR)
  d=ImageDraw.Draw(im)
  text(d,94,'同一块板，两种结果',48)
  for side,s,col in [(-1,'直射光被挡住',red),(1,'这次电波能到',blue)]:
   tag(d,450+side*222,222,s,31,col)
  tag(d,449,770,'不透红外的非金属板',28)
  text(d,1395,'能穿过这块板，不代表能穿所有墙',38,gold)
  text(d,1480,'金属屏蔽、距离和干扰都会影响接收',28)
  return im
 text(d,99,'都是电磁波，波长差多少？',51)
 for x,kind,unit,c in [(229,'红外光','940 nm',red),(671,'无线电','2.4 GHz',blue)]:
  label(d,x,186,kind,34,c)
  tag(d,x,269,unit,32,c)
  if t>.75:tag(d,x,511,'0.00094 mm' if x==229 else '约 125 mm',31,c)
 tag(d,448,771,'同一把尺，单位都是毫米',26)
 if t>1.66:text(d,1404,'约 13 万倍',57,gold)
 text(d,1507,'按空气估算 · 波形与尺寸不按比例',27)
 return im
def key(t):
 k=round(9*ease((t-1)/.7)*(1-ease((t-3.23)/.64)))
 im=cutin(pic('pad%d'%k),1+.082*ease(t/4))
 d=ImageDraw.Draw(im)
 if k==9:
  for s in [-1,1]:
   for j in range(3):
    q=(t*1.15+j/3)%1
    spot(im,455+s*(110+250*q),833-26*s*q,[7,160,166],9)
  tag(d,444,1092,'触点接通',32,blue)
 else:tag(d,444,1092,'触点分开',32,white)
 return story(im,'按键下面，藏着一个开关','按下，芯片就知道你按了哪个键','导电片把两侧触点连起来','01    /    按键')
def code(t):
 im=cutin(pic('pad9'),1.12-.08*ease(t/4.5))
 d=ImageDraw.Draw(im)
 drawpulse(d,469,1038,t-.17)
 if t>2:tag(d,450,421,'前进   →   短  短  长',38,blue)
 return story(im,'怎么把「前进」装进信号？','先约定一套双方都懂的编码','这里用短、长代替真实协议中的数据','02    /    编码示例')
def diode(t,phone=False):
 im=cutin(pic('lens'),1.04)
 d=ImageDraw.Draw(im)
 # Location in the camera crop of the front LED
 on=blink((t-.2)%2.17)
 if on:
  spot(im,470,897,[155,54,171] if phone else [166,75,25],51)
  d.ellipse((438,864,502,928),fill='#fceaff' if phone else '#ffddba')
 if phone:
  for x,s in [(136,1),(760,-1)]:
   for y,k in [(375,1),(1142,-1)]:
    d.line([(x+s*58,y),(x,y),(x,y+k*58)],fill=white,width=4)
  d.ellipse((409,1177,489,1257),outline=white,width=4)
  d.ellipse((418,1186,480,1248),fill=white)
  return story(im,'拿手机相机对准红外灯','按住按键，有些镜头能拍到闪光','部分镜头会滤掉红外光，拍不到也可能正常','手机取景示意    /    传统红外遥控器')
 if on:
  d.polygon([(459,938),(480,938),(532,1139),(408,1139)],fill='#ff9552')
 drawpulse(d,471,1200,(t-.2)%2.17,'001',gold,.81,False)
 return story(im,'红外灯按编码闪烁','眼睛看不到，接收窗能检测到','颜色、节奏与光路为慢放示意','03    /    红外光')
def radio(t):
 im=cutin(pic('aerial'),1.026)
 for j in range(4):
  r=(t*256+j*136)%544
  d=ImageDraw.Draw(im)
  d.arc((351-r,1001-r,351+r,1001+r),192,350,fill=blue,width=5)
 tag(d,442,1188,'2.4 GHz',37,blue)
 return story(im,'这支遥控器用天线发射','指令调制到无线电波上','蓝色圆弧示意扩散的波前，肉眼不可见','04    /    无线电')
def television(t):
 im=Image.new('RGB',(W,H),bg)
 im.paste(pic('tv'),(45,257))
 d=ImageDraw.Draw(im)
 plus=t<3
 elapsed=t%3
 y=602
 # Two distinct illustrative envelopes. The screen updates after all three slots.
 pat='011' if plus else '100'
 hand=496 if plus else 404
 if .15<elapsed<.77:d.ellipse((hand-46,969,hand+46,1033),outline=gold,width=6)
 for j,sym in enumerate(pat):
  q=elapsed-.16-.58*j
  if q<0:continue
  a=max(765,952-q*423)
  h=min(951,952-(q-(.2 if sym=='0' else .43))*423)
  if h>a:d.polygon([(436,a),(464,a),(459,h),(441,h)],fill='#ffac63')
  if .43<q<(.63 if sym=='0' else .86):spot(im,450,764,[165,73,27],21)
 vol=(4 if elapsed<2.24 else 8) if plus else (8 if elapsed<2.24 else 4)
 label(d,446,485,'音量  + ' if plus else '音量  − ',39)
 for j in range(10):
  x=225+45*j
  d.rounded_rectangle((x,y-27,x+33,y+27),5,fill=blue if j<vol else '#344458')
 drawpulse(d,471,1158,elapsed-.16,pat,gold,.94,False)
 return story(im,'电视怎么分清加减音量？','换一组编码，电视就执行另一条指令','红外灯 → 接收窗 → 电视解码   ·   节奏举例','传统红外电视遥控器')
def decode(t):
 im=cutin(pic('decoder'),1+.08*ease(t/5))
 d=ImageDraw.Draw(im)
 u=(t-.45)/1.55
 drawpulse(d,476,427,u,'001',blue,1.04)
 if blink(u):spot(im,450,752,[33,169,201],49)
 for j,seq in enumerate(['001','010']):
  y=1058+112*j
  label(d,230,y,'前进' if j==0 else '停止',32)
  drawpulse(d,492,y,2,seq,blue if j==0 and t>3.34 else '#a8b0b5',.73,False)
  if t>=3.34:label(d,706,y,'✓' if j==0 else '×',45,blue if j==0 else red)
 if t>=3.34:tag(d,449,882,'匹配成功     前进',36,blue)
 return story(im,'接收器怎样读懂这串信号？','先还原数据，再按约定找指令' if t<3.34 else '短、短、长，对上了「前进」','为看清原理，省略配对、校验等步骤','05    /    解码示例')
def car(t,mode):
 im=gradient(pic('empty' if mode==1 else 'cut').resize((900,1600),Image.Resampling.BICUBIC))
 d=ImageDraw.Draw(im)
 if mode==0:
  pointer(d,533,590,696,385,'接收器',blue)
  if t>1:pointer(d,416,781,142,683,'电池',gold)
  if t>1.93:pointer(d,357,1009,668,1184,'电机',gold)
  return story(im,'收到「前进」，车就一定会动？','先把车上的电池拿掉试试','结构与断电过程均为示意','06    /    谁在供能')
 for k in range(3):
  r=(t*180+k*66)%200
  d.arc((543-r,349-r,543+r,349+r),37,139,fill=blue,width=6)
 if mode==1:
  tag(d,450,766,'电池已移除',35,red)
  return story(im,'遥控器还在发，车却没反应','接收器和电机都断了电','假设车辆没有其他电源','断电对照')
 tag(d,431,1139,'车载电池供电',33,gold)
 return story(im,'恢复供电，重新连接','遥控器传命令，电池提供动力','省略开机和连接等待时间')
def motor(t):
 im=cutin(pic('motor'),1.04+.06*ease(t/3))
 d=ImageDraw.Draw(im)
 for j in range(4):
  u=(t*1.6+j/4)%1
  spot(im,665+9*u,755+121*u,[174,94,25],11)
 if t<1.7:pointer(d,453,623,201,471,'电池',gold)
 if t>1:pointer(d,521,903,728,1116,'电机',gold)
 return story(im,'电调按指令控制电机功率','电机转动，带动车轮','供电与传动路径简化示意')
def drive(i):
 im=new(i).resize((900,1600),Image.Resampling.BICUBIC)
 fade=np.maximum(np.clip((467-np.arange(1600))/204,0,1),np.clip((np.arange(1600)-1160)/206,0,1))
 im=Image.composite(Image.new('RGB',im.size,bg),im,Image.fromarray(np.uint8(fade*255)[:,None]).resize(im.size))
 return story(im,'指令从遥控器来','动力从车载电池来','去壳行驶演示')
def frame(i):
 t=i/20
 if t<5:return board(t,0)
 if t<9:return key(t-5)
 if t<13:return code(t-9)
 if t<17:return diode(t-13)
 if t<23:return television(t-17)
 if t<27:return radio(t-23)
 if t<31:return board(t-27,1)
 if t<35:return board(t-31,2)
 if t<41:return decode(t-35)
 if t<45:return car(t-41,0)
 if t<48:return car(t-45,1)
 if t<49.3:return car(t-48,2)
 if t<52:return motor(t-49.3)
 if i<1102:return drive(i-1040)
 return diode(t-55.1,True)
if __name__=='__main__':
 if 'test' in sys.argv:
  st=time.perf_counter()
  ims=[frame(i).resize((198,352),Image.Resampling.LANCZOS) for i in [20,59,79,129,212,283,377,448,485,574,687,740,791,887,923,1017,1057,1101,1120,1170]]
  out=Image.new('RGB',(990,1408))
  for j,im in enumerate(ims):out.paste(im,(198*(j%5),352*(j//5)))
  out.save(b/'test-minute.jpg',quality=94)
  print('review',time.perf_counter()-st)
 elif 'sample' in sys.argv:
  p=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -s 450x800 -r 12 -pix_fmt rgb24 -i - -an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p build/motion-test.mp4'.split(),stdin=sp.PIPE)
  for i in [*range(0,80,3),*range(710,791,4),*range(1040,1102,2)]:
   p.stdin.write(frame(i).resize((450,800),Image.Resampling.BILINEAR).tobytes())
  p.stdin.close()
  assert p.wait()==0
 else:
  start=time.perf_counter()
  p=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 900x1600 -r 20 -i - -i build/effects.wav -vf scale=720:1280:flags=lanczos -c:v libx264 -threads 6 -crf 16 -preset fast -maxrate 1850k -bufsize 3M -movflags +faststart -pix_fmt yuv420p -c:a aac -b:a 96k signal.mp4'.split(),stdin=sp.PIPE)
  for i in range(1200):
   im=frame(i)
   if i==65:im.save('cover.jpg',quality=94,subsampling=0)
   p.stdin.write(im.tobytes())
   if i%100==0:print(i,round(time.perf_counter()-start,2),flush=True)
  p.stdin.close()
  assert p.wait()==0
  (b/'minute.seconds').write_text(str(round(time.perf_counter()-start,2)))


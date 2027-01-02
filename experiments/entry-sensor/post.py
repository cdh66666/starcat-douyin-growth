"""Create the vertical review master, labels, comparison plate and original motor Foley."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont,ImageFilter
import numpy as np,subprocess as sp, wave, time,sys
from scipy.signal import butter,sosfilt
root=Path('.')
ink='#0d2229';gold='#ffcd83';cream='#fff2d9'
def font(sz):
 return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',sz,index=2)
def text(d,p,t,s,col,anc='lt',shadow=0):
 d.text(p,t,font=font(s),fill=col,anchor=anc,stroke_width=shadow,stroke_fill='#0b2229')
def grade(im):
 a=im.filter(ImageFilter.GaussianBlur(.62))
 return Image.blend(im,a,.40).convert('RGB')
def plate():
 im=Image.new('RGB',(1512,1470),ink);d=ImageDraw.Draw(im)
 text(d,(24,26),'星猫工坊   /   自动门',47,cream)
 text(d,(1485,44),'同机位   ·   第 034 帧   ·   58 mm',26,gold,'rt')
 for x,folder,label in [(24,'before','基础场景'),(768,'after','精修场景')]:
  text(d,(x,107),label,29,gold)
  a=grade(Image.open(folder+'/0034.ppm'));im.paste(a,(x,158))
  if folder=='after':a.save('Starcat-Entrance.jpg',quality=96,subsampling=0)
 im.save('Starcat-Entry-AB.jpg',quality=95,subsampling=0)
def sound():
 sr=48000;rng=np.random.default_rng(718)
 buf=np.zeros(14*sr)
 def motor(t,d,rate,vol):
  x=np.arange(round(d*sr))/sr;u=x/d
  m=np.sin(np.pi*u)**.86
  phase=2*np.pi*np.cumsum(rate*(.39+.74*m))/sr
  q=sosfilt(butter(3,[168,1990],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(x)))
  y=(.39*np.sin(phase)+.15*np.sin(2*phase)+.053*np.sin(4*phase)+1.46*q)*m
  buf[round(t*sr):round(t*sr)+len(x)]+=y*vol
 def snap(t,vol,h):
  x=np.arange(8800)/sr
  q=sosfilt(butter(2,[180,4240],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(x)))
  y=vol*(.68*q*np.exp(-112*x)+(.43*np.sin(h*x*6.28)+.21*np.sin(2.42*h*x*6.28))*np.exp(-36*x))
  i=round(sr*t);buf[i:i+len(x)]+=y
 for t,d in [(.22,1.63),(2.23,1.57),(7.25,1.28),(11.59,1.97)]:
  motor(t,d,245,.156);snap(t,.28,412);snap(t+d,.48,126);snap(t+d+.047,.17,225)
 for t,d in [(2.37,1.65),(8.71,3.09)]:motor(t,d,389,.11)
 snap(3.53,.27,801);snap(7.18,.19,639);snap(10.08,.18,140);snap(10.39,.145,164)
 buf+=.0018*sosfilt(butter(2,1600,fs=sr,output='sos'),rng.standard_normal(len(buf)))
 buf*=.78/np.max(abs(buf))
 with wave.open('switch.wav','wb') as f:
  f.setparams((2,2,sr,0,'NONE','NONE'));f.writeframes(np.repeat(np.int16(buf*32767),2).tobytes())
def title(im,k):
 t=(k-1)/18;im=im.resize((720,1280),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im,'RGBA')
 # Bottom safe zone on the shop's floor, above the chassis on the close pass
 d.rounded_rectangle((25,26,209,68),radius=12,fill=(9,25,29,181))
 text(d,(117,46),'AI 生成  ·  原理示意',18,cream,'mm')
 lines=[(0,2.16,'自动门，怎么知道我还在？'),(2.25,3.47,'门要关了…'),(3.5,4.22,'停！'),(4.22,5.95,'门顶的红外传感器'),(5.95,7.25,'小车停着，也能被检测到'),(7.25,8.81,'门重新打开'),(11.54,14,'保护区空了，门才合上')]
 for a,b,line in lines:
  if a<=t<b:
   size=43 if t<2.2 else 38
   w=font(size).getlength(line)+62;y=1057 if t<11.54 else 348
   d.rounded_rectangle((360-w/2,y-43,360+w/2,y+43),radius=25,fill=(9,26,32,224))
   text(d,(360,y-2),line,size,gold if 3.5<=t<4.22 or 7.25<=t<8.81 else cream,'mm')
 if 4.45<=t<8.71:text(d,(360,1131),'红外检测区示意',23,cream,'mm',2)
 if t>=11.54:text(d,(360,422),'仅示意带存在检测的门，请勿用身体试门',22,cream,'mm',2)
 return im
def film():
 sound()
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','18','-i','-','-i','switch.wav','-c:v','libx264','-threads','4','-preset','fast','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-c:a','aac','-b:a','144k','Starcat-Entry.mp4']
 p=sp.Popen(cmd,stdin=sp.PIPE)
 for k in range(1,253):
  file=root/('frames/%04d.ppm'%k)
  for _ in range(120):
   if file.exists() and file.stat().st_size>=432*768*3+15:break
   time.sleep(.5)
  im=title(grade(Image.open(file)),k)
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
if __name__=='__main__':
 plate()
 if '--plate' not in sys.argv:film()


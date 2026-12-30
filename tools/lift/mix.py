"""Original motor, cable, relay and cargo sounds. No music."""
import sys
from pathlib import Path
import numpy as np
from scipy.io.wavfile import read,write
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import butter,sosfilt
from lines import segments
sys.path.insert(0,str(Path(__file__).parents[1]))
import foley as fx
from foley import add,knock,noise,sr,thunk,travel,times
work=Path('build/lift');work.mkdir(exist_ok=True)
fx.out=np.zeros((48*sr,2))
def motor(a,d,p=.3,pan=0):
 t=times(d);vel=np.sin(np.pi*t/d)**.58
 y=.23*np.sin(2*np.pi*(188+92*vel)*t)+.11*np.sin(2*np.pi*(376+185*vel)*t)+noise(t,90,620)*.18
 add(a,y*vel,p,pan)
def relay(a):knock(a,.35,1.72);thunk(a+.02,.18)
def cable(a,d):
 t=times(d);add(a,noise(t,210,1850)*np.sin(np.pi*t/d)**.45,.045,.2)
for a,d in [(0,2.76),(14,5.75),(24.5,5.5),(30,5.5),(39,3.3)]:
 motor(a,d,.28 if a<30 else .34)
for a in [5.02,8.27,14.01,19.77,22.78,27.52,30.02,35.55,39.04,42.32]:
 relay(a)
for a,d in [(0,2.76),(5,3.2),(14,5.7),(24.5,5.3),(30,5.4),(35.5,3.4),(39,3.2)]:
 cable(a,d)
for a in [19.8,20.35,21.2,27.6,28.15,29.0]:knock(a,.3,1.06,.3)
for a in [35.7,36.1,36.5,37.1,37.6,38.0]:fx.buzz(a)
thunk(41.9,.36);fx.buzz(43.0);fx.buzz(44.2)
narr=np.zeros(48*sr);rec=[]
def trim(y,s):
 env=maximum_filter1d(abs(y),int(.043*s));active=(env>.004).astype(int)
 on=np.where(np.diff(active)>0)[0];off=np.where(np.diff(active)<0)[0]
 for i in off[::-1]:
  q=on[on>i]
  if len(q) and q[0]-i>.224*s:
   k=int(.096*s);y=np.concatenate([y[:i+k],y[q[0]-k:]])
 return y
for i,(a,b,txt) in enumerate(segments):
 s,y=read(work/f'cn/vo{i}.wav');y=trim(y,s);rate=max(1.026,len(y)/s/(b-a-.19))
 import subprocess as sp
 z=sp.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar',str(s),'-i','-','-af',f'atempo={rate:.6f}','-ar',str(sr),'-f','f32le','-'],input=y.astype('<f4').tobytes())
 y=np.frombuffer(z,'<f4').astype(float);y*=.148/max(1e-6,np.std(y));y=np.tanh(1.2*y)
 pos=round(sr*a);narr[pos:pos+len(y)]=y[:max(0,len(narr)-pos)];rec.append([i,round(a,3),round(b,3),round(rate,3)])
act=uniform_filter1d(maximum_filter1d(abs(narr),5500),3821);fx.out*=.96-np.minimum(.62,act*1.63)[:,None]
write(work/'fx.wav',sr,(np.tanh(fx.out)*27900).astype(np.int16));write(work/'mix.wav',sr,(np.tanh(fx.out+narr[:,None])*27900).astype(np.int16))
(work/'timing.json').write_text(__import__('json').dumps(rec))

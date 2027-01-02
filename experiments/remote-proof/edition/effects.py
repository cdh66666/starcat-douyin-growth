from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
from functools import lru_cache
import subprocess as sp,numpy as np,time
start=time.perf_counter()
rate=48000
mix=np.zeros(rate*60)
rng=np.random.default_rng(6724)
def add(at,x):
    i=round(at*rate)
    mix[i:i+len(x)]+=x
def grain(t,lo,hi):
    return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos'),rng.normal(size=len(t)))
def tap(at,amp,hz):
    t=np.arange(7200)/rate
    v=grain(t,680,8600)*np.exp(-t*220)
    for f,g in [(hz,.68),(hz*3.17,.35),(hz*6.3,.15)]:
        v+=g*np.sin(2*np.pi*f*t)*np.exp(-t*96)
    add(at,amp*v)
def glide(at,duration):
    t=np.arange(round(rate*duration))/rate
    add(at,.135*grain(t,140,3400)*np.sin(np.pi*t/duration)**2)

for a in [.13,6.64,8.83,13.23,17.16,20.16,23.19,27.24,31.25,45.14,48.14,55.31,57.48,59.65]:
    tap(a,.34,372)
    tap(a+.12,.135,578)
for a in [9.17,35.45]:
    k=1.55 if a>20 else 1
    for i in range(3):tap(a+i*.58*k,.093,705)
for a in [19.24,22.24,38.37]:tap(a,.147,873)
for a,d in [(44.75,.37),(47.72,.36)]:
    glide(a,d)
    tap(a+d,.31,256)
for a,d in [(2.25,1.1),(52, .76),(52.78,2.32)]:
    u=np.arange(round(rate*d))/rate
    power=np.minimum(1,u*5)*np.minimum(1,(d-u)*8)
    pitch=312 if a==52 else (110+166*u/d)
    ph=np.cumsum(2*np.pi*(pitch+np.sin(u*25)*3)/rate)
    add(a,.087*power*(.52*np.sin(ph)+.19*np.sin(ph*3.3)+.85*grain(u,423,3900)))
write('build/effects.wav',rate,np.int16(20480*mix/max(abs(mix))))


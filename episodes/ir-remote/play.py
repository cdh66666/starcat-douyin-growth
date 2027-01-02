from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
from functools import lru_cache
import subprocess as sp,numpy as np,time
start=time.perf_counter()
rate=48000
mix=np.zeros(rate*18)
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
for i,a in enumerate([.12,1.02,3.53,5.24,8.06,10.36,12.84,15.13]):
    tap(a+.058,.34,418 if i!=6 else 324)
    tap(a+(.49 if i<2 else .82),.12,622)
for a,d in [(0,.3),(2,.84),(6.8,1.06)]:
    glide(a,d)
    tap(a+d,.24,227)
for t in [9.5,11.8,14.28,16.57]:tap(t,.092,781)
write('build/keys.wav',rate,np.int16(20800*mix/max(abs(mix))))
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)
def label(d,x,y,msg,n,fill='#fffaf3'):
    d.text((x,y+3),msg,font=font(n),anchor='mm',fill='#041325',stroke_width=3,stroke_fill='#041325')
    d.text((x,y),msg,font=font(n),anchor='mm',fill=fill,stroke_width=1,stroke_fill='#071420')
def hook(d):
    label(d,345,68,'红外遥控器，竟是支',44)
    label(d,345,140,'看不见的手电筒',58,'#ffbd67')
assert Path('build/remote.rgb').stat().st_size==432*720*1280*3
p=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -s 720x1280 -pix_fmt rgb24 -r 24 -i - -i build/keys.wav -vf scale=1080:1920:flags=lanczos,format=yuv420p -c:v libx264 -threads 6 -preset veryfast -crf 16 -maxrate 3700k -bufsize 6M -movflags +faststart -c:a aac -b:a 128k remote.mp4'.split(),stdin=sp.PIPE)
with open('build/remote.rgb','rb') as f:
    for i in range(432):
        t=i/24
        im=Image.frombytes('RGB',(720,1280),f.read(720*1280*3))
        d=ImageDraw.Draw(im)
        label(d,349,1116,'星猫一分钟    /    AI 动画示意',21,'#d9e9ed')
        if 3.5<=t<16.94:
            label(d,151,1036,'红外光 · 示意',27,'#ffd1a1')
        if i==211:
            cover=im.copy()
            hook(ImageDraw.Draw(cover))
            cover.resize((1080,1920),Image.Resampling.LANCZOS).save('cover.jpg',quality=95)
        if t<2.15:hook(d)
        elif 2.87<t<4.84:label(d,342,161,'藏在前端的红外灯',41)
        elif 5.15<t<6.84:label(d,342,130,'挡住光，音量没变',41)
        elif 8.05<t<10.05:label(d,342,130,'移开，再按一次',41)
        elif 10.3<t<14.62:label(d,342,130,'按键不同，闪法也不同',40)
        elif t>15.18:label(d,342,130,'电视读懂了光的节奏',41)
        p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
Path('build/encode.time').write_text(str(round(time.perf_counter()-start,2)))


from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np,subprocess as sp,time
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
start=time.perf_counter()
rate=48000
mix=np.zeros(rate*16)
rng=np.random.default_rng(7261)
def put(at,x):
    a=round(at*rate)
    mix[a:a+len(x)]+=x
def noise(t,lo,hi):
    return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos'),rng.normal(size=len(t)))
def click(at,amp,base):
    t=np.arange(9600)/rate
    v=noise(t,1200,9200)*np.exp(-t*140)
    for k,w in [(1,.75),(2.64,.32),(4.37,.1)]:
        v+=w*np.sin(6.283*t*k*base)*np.exp(-t*42*k**.45)
    put(at,amp*v)
def driver(at,duration,amp,load):
    t=np.arange(int(duration*rate))/rate
    u=t/duration
    env=np.clip(t*21,0,1)*np.clip((duration-t)*12,0,1)
    f=125+3*np.sin(41*t)+1.6*np.sin(95*t)-load*47*u**4
    phase=np.cumsum(2*np.pi*f/rate)
    z=.51*np.sin(phase)+.21*np.sin(3*phase)+.08*np.sin(phase*8.03)
    put(at,amp*env*(z+noise(t,450,4200)*(.6+.25*np.sin(t*46))))
    for j in np.arange(.04,duration-.02,.103):
        click(at+j,.024,620+rng.uniform(-50,70))
def slide(at,duration):
    t=np.arange(int(duration*rate))/rate
    put(at,.19*np.sin(np.pi*t/duration)**2*noise(t,210,3750))
driver(0,3.78,.135,0)
click(3.81,.20,310)
slide(4.25,.9)
click(5.19,.12,790)
slide(5.57,.91)
click(6.45,.28,380)
click(6.49,.10,743)
slide(7.72,.91)
click(8.71,.38,720)
click(8.77,.13,950)
slide(9.11,1.18)
click(10.35,.18,585)
driver(10.4,4.51,.14,1)
click(14.91,.42,258)
click(14.965,.24,531)
click(15.10,.08,780)
write('build/sound.wav',rate,(mix/max(abs(mix)) * 22000).astype('int16'))
def font(n):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)
big=font(51)
small=font(21)
def text(d,x,y,s,f,c='white'):
    d.text((x,y+3),s,font=f,anchor='mm',fill='#061720',stroke_width=3,stroke_fill='#061720')
    d.text((x,y),s,font=f,anchor='mm',fill=c,stroke_width=1,stroke_fill='#061720')
assert Path('build/raw.rgb').stat().st_size==384*720*1280*3
enc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 24 -i - -i build/sound.wav -vf scale=1080:1920:flags=lanczos,format=yuv420p -c:v libx264 -threads 6 -preset veryfast -crf 17 -maxrate 4M -bufsize 6M -c:a aac -b:a 128k -movflags +faststart hex-lock.mp4'.split(),stdin=sp.PIPE)
with open('build/raw.rgb','rb') as f:
    for i in range(384):
        im=Image.frombytes('RGB',(720,1280),f.read(720*1280*3))
        d=ImageDraw.Draw(im)
        text(d,338,1090,'星猫造物局    /    AI 动画示意',small,'#d5e7ed')
        if i==173:
            cover=im.copy()
            text(ImageDraw.Draw(cover),360,245,'螺母跟着转？',font(78))
            cover.resize((1080,1920),Image.Resampling.LANCZOS).save('cover.jpg',quality=95)
        for a,b,title in [(0,54,'螺母也在转'),(140,211,'换成六角槽'),(253,276,'螺母不转了')]:
            if a<=i<b:text(d,353,229,title,big)
        enc.stdin.write(im.tobytes())
enc.stdin.close()
assert enc.wait()==0
Path('build/encode').write_text(str(round(time.perf_counter()-start,2)))

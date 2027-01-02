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

for a in [.42,1.36,2.68,3.94,5.77,8.4,9.7,12.37,15.23,18.1,21.30,24.76,28.4,29.72,39.68,49.55,53.37,56.08,58.1]:
    tap(a,.31,405)
    tap(a+.205,.115,691)
for a,d in [(5.17,1.12),(33.2,1.02),(41.52,.93),(49.45,.95),(52.27,1.1)]:
    glide(a,d)
    tap(a+d,.24,227)
for t in [20.3,23.47,26.8]:tap(t,.13,768)
for a,d,pitch in [(.61,3.44,164),(36.76,.78,418),(38.11,.7,390),(41.34,3.43,137),(48.02,1.49,173),(53.39,1.6,174)]:
    u=np.arange(round(d*rate))/rate
    env=np.clip(u*6,0,1)*np.clip((d-u)*4,0,1)
    ph=np.cumsum(2*np.pi*pitch*(.72+.51*env+.025*np.sin(u*77))/rate)
    add(a,.079*env*(.62*np.sin(ph)+.24*np.sin(ph*3.4)+.81*grain(u,150,3980)))
write('build/keys.wav',rate,np.int16(20700*mix/max(abs(mix))))
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)
white='#f9f6eb'
gold='#ffbc58'
cyan='#6ae4ff'
navy='#08131e'
def label(d,x,y,msg,n,c=white):
    d.text((x,y+2),msg,font=font(n),anchor='mm',fill='#051120',stroke_width=3,stroke_fill='#051120')
    d.text((x,y),msg,font=font(n),anchor='mm',fill=c,stroke_width=1,stroke_fill='#071420')
def chip(d,x,y,s,col=gold,n=22):
    w=int(d.textlength(s,font=font(n)))//2+14
    d.rounded_rectangle((x-w,y-21,x+w,y+22),12,fill=navy,outline=col,width=1)
    label(d,x,y-1,s,n,col)
def packet(d,x,y,minus,t):
    # Same number of flashes, different intervals. Schematic only.
    d.rounded_rectangle((x-158,y-28,x+158,y+28),13,fill=navy)
    label(d,x-125,y-1,'−' if minus else '+',29,gold)
    d.line((x-87,y+11,x+133,y+11),fill='#72808a',width=2)
    for dt in [0,.43 if minus else .18,.62]:
        xp=x-81+int(dt*302)
        d.rectangle((xp,y-13,xp+16,y+11),fill=gold if t>=dt else '#464f58')
    if 0<t<.77:
        xp=x-81+int(t*302)
        d.line((xp,y-19,xp,y+18),fill='white',width=2)
def line(d,y,s,c=white):
    label(d,260,y,s,min(36,int(478/len(s))),c)
def frame(i):
    return Image.fromarray(raw[i])
def duo(i):
    t=i/24
    im=Image.new('RGB',(540,960),navy)
    a=frame(i+1440 if i<120 else i+480)
    b=frame(i)
    im.paste(a.crop((18,65,522,870)).resize((266,425),Image.Resampling.LANCZOS),(0,258))
    im.paste(b.resize((266,473),Image.Resampling.LANCZOS),(274,234))
    d=ImageDraw.Draw(im)
    label(d,131,207,'电视 · 红外光',23,gold)
    label(d,399,207,'小车 · 无线电',23,cyan)
    if t<5:
        line(d,83,'同一块挡板，怎么只拦住了电视？')
        if t>1:
            chip(d,131,742,'音量没变',gold)
            chip(d,397,742,'车却跑了',cyan)
    else:
        line(d,88,'载体不同，传的都是指令')
        line(d,760,'那车轮的力气从哪儿来？',gold)
    return im
def compose(i):
    t=i/24
    if t<5 or 45<=t<48:
        im=duo(i)
    else:
        im=frame(i)
        d=ImageDraw.Draw(im)
        if t<7:
            line(d,104,'先拆开电视遥控器')
        elif t<9.55:
            line(d,102,'按下去，导电片接通两边')
            chip(d,262,764,'触点接通' if t>=8.4 else '触点分开',cyan if t>=8.4 else gold)
        elif t<15:
            line(d,92,'芯片认出按键，编成数字指令' if t<12 else '换个键，编码也换了')
            chip(d,262,767,'音量 +    0 1 1 0' if t<11.96 else '音量 −    1 0 0 1')
            label(d,262,823,'编码举例，非实际码值',17)
        elif t<18:
            line(d,90,'红外灯把指令闪出去')
            chip(d,251,766,'肉眼看不见的光',gold)
        elif t<28:
            if t<19.35:line(d,72,'移开挡板，看这三下闪光')
            elif t<21.24:
                line(d,114,'接收窗把光变回电信号',cyan)
                chip(d,267,719,'解码成功    音量 +' if t>=20.30 else '读取脉冲间隔')
            elif t<24.59:line(d,74,'前两下挨得近，音量加',gold)
            else:line(d,74,'后两下挨得近，音量减',gold)
            first=18.19 if t<21.24 else 21.36 if t<24.59 else 24.81
            packet(d,258,784,t>=24.59,(t-first)*.65)
        elif t<30:
            line(d,82,'换成遥控车，摇杆也在发指令')
            chip(d,138,749,'油门',gold)
            chip(d,387,749,'方向',cyan)
        elif t<33.2:
            line(d,81,'无线电波带着油门和方向数据')
            chip(d,262,782,'2.4 GHz 无线电传送',cyan)
        elif t<36:
            line(d,93,'车载接收器还原指令')
            if t>34.2:chip(d,272,775,'绿板上的接收芯片亮起',cyan,19)
        elif t<39:
            line(d,92,'方向指令交给蓝色舵机')
            chip(d,264,763,'拉动连杆，前轮转向',cyan)
        elif t<42:
            line(d,86,'油门指令交给电调')
            chip(d,264,765,'调节电机功率',gold)
        elif t<45:
            line(d,88,'无线电能穿过一些挡板')
            chip(d,264,774,'金属等障碍仍可能挡住信号',cyan,19)
        elif t<55:
            thumb=frame(693).crop((27,221,505,691)).resize((112,109),Image.Resampling.LANCZOS)
            im.paste(thumb,(47,135))
            d.rounded_rectangle((46,134,160,245),5,outline=cyan,width=2)
            label(d,265,186,'油门保持不变',23)
            for k in range(3):
                r=9+(t*32+k*11)%33
                d.arc((353-r,187-r,353+r,187+r),-52,52,fill=cyan,width=3)
            if t<49.5:line(d,93,'把车架起来，试一试')
            elif t<52.4:
                line(d,89,'拿掉车上的电池')
                chip(d,260,747,'指令没变，车轮却停了',gold,20)
            else:
                line(d,88,'装回电池，车轮又转了')
                chip(d,261,748,'遥控器发令，车载电池供能',cyan,20)
        else:
            # Camera display guides and simulated sensor response.
            for x,s in [(61,1),(479,-1)]:
                for y,k in [(233,1),(721,-1)]:
                    d.line([(x+s*46,y),(x,y),(x,y+k*46)],fill=white,width=3)
            d.ellipse((235,757,305,827),outline=white,width=4)
            d.ellipse((242,764,298,820),fill=white)
            line(d,83,'手机相机对准红外灯，按一下')
            line(d,154,'有些镜头能看到闪光' if t<57.54 else '看不到？镜头可能滤掉了红外光',gold)
            label(d,270,681,'手机取景示意',19)
        if 15<=t<28:label(d,263,850,'红外光 · 慢放示意，节奏仅举例',17)
        if 30<=t<33.2:label(d,263,850,'无线电传播示意',17)
    label(ImageDraw.Draw(im),262,891,'星猫一分钟    /    AI 动画示意',16,'#d4dfec')
    return im
raw=np.memmap('build/full.rgb',dtype='uint8',mode='r',shape=(1632,960,540,3))
compose(63).resize((1080,1920),Image.Resampling.LANCZOS).save('cover.jpg',quality=95)
enc=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -s 540x960 -pix_fmt rgb24 -r 24 -i - -i build/keys.wav -vf scale=1080:1920:flags=lanczos,format=yuv420p -c:v libx264 -threads 7 -crf 17 -preset veryfast -maxrate 2900k -bufsize 5M -movflags +faststart -c:a aac -b:a 96k minute.mp4'.split(),stdin=sp.PIPE)
for i in range(1440):enc.stdin.write(compose(i).tobytes())
enc.stdin.close()
assert enc.wait()==0
Path('build/encode.time').write_text(str(round(time.perf_counter()-start,2)))


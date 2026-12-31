from pathlib import Path
import numpy as np, subprocess as sp
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
R=48000
out=np.zeros((R*54,2));rng=np.random.default_rng(686)
lines=Path('lines.txt').read_text().splitlines()
times=[float(x.split()[0]) for x in lines]+[54]
def put(t,s,g,pan=0):
    a=round(t*R)
    s=s*g/(abs(s).max()+1e-8)
    out[a:a+len(s)]+=s[:,None]*np.sqrt(np.array([1-pan,1+pan]))
def band(s,lo,hi):return sosfilt(butter(2,[lo,hi],btype='band',fs=R,output='sos'),s)
for i,l in enumerate(lines):
    t=times[i];d=times[i+1]-t
    path=f'build/{i}.wav'
    r,s=read(path)
    speed=max(1,len(s)/r/(d-(.45 if i==13 else .16)))
    v=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-af',f'atempo={speed:.6f},highpass=f=85','-ar',str(R),'-f','f32le','-']),np.float32)
    v=np.tanh(v/(np.mean(v*v)**.5*4.3))
    print(i,round(t,2),round(t+len(v)/R,2))
    put(t,v,.69)
def tick(t,mag=.18,f=2200,p=0,ring=.022):
    x=np.arange(int(R*ring*6))/R
    hit=band(rng.normal(size=len(x)),620,10900)*np.exp(-x/.0035)
    for j,a in enumerate([1,1.72,2.352,3.2]):
        hit+=np.cos(6.2831853*x*f*a)*np.exp(-x*(1+j)/ring)*(.51/(1+j))
    put(t,hit,mag,p)
def friction(t,d,mag=.11,hz=750,p=0):
    x=np.arange(int(R*d))/R
    y=band(rng.normal(size=len(x)),hz,hz*3)
    y*=np.sin(x*np.pi/d)**.6*(1+.32*np.sin(182*x+21*x*x))
    put(t,y,mag*.39,p)

# One synthesized drum strike, reprised when the driver is revealed.
def knock(t,mag):
    x=np.arange(28100)/R
    phi=2*np.pi*(83*x+4.3*(1-np.exp(-x*45)))
    v=(np.sin(phi)+.54*np.sin(1.883*phi)*np.exp(-x*9)+.28*np.sin(3.125*phi)*np.exp(-x*15))*np.exp(-x*8.2)
    v+=band(rng.normal(size=len(x)),350,6300)*np.exp(-x*93)*.69
    put(t,v,mag)
def airy(t,mag,pan=0):
    x=np.arange(17420)/R
    y=np.sin(6.283185*(610*x+864*x*x))*np.exp(-x*18)
    put(t,y,mag,pan)
    friction(t,.32,mag*1.88,971,pan)
tick(.03,.27,1720,.18,.052)
knock(6.03,.70)
knock(53.39,.72)
friction(6.6,.45,.31,520)
tick(6.94,.22,420)
for j in range(7):tick(13.91+j*.29,.112,1613+j*84,(j-3)*.15)
for j in range(4):airy(18.33+j*.565,.086,(j-2)*.29)
for j in range(6):
    friction(21.44+j*.59,.4,.168,870+j*90,(-1)**j*.25)
    tick(21.5+j*.59,.09,2900)
for j in range(5):tick(28.82+j*.235,.13,1130+j*95,.22)
for ts in (10.5,17.62,25.41,30.08,33.87,37.54,39.79,41.75,45.19,49):
    friction(ts-.19,.483,.224,545)
    tick(ts,.156,990 if ts>36 else 1740,.19,.037)
for k in range(3):
    tick(38.13+k*.153,.184,640+k*315,(k-1)*.38,.036)
x=np.arange(160000)/R
put(42.21,np.sin(610*x+3*np.cos(22.67*x))*(1+np.sin(22.67*x))*np.sin(x*np.pi/x[-1]),.061)
out=.61*np.tanh(out*1.4)
write('build/mix.wav',R,np.int16(out*32767))


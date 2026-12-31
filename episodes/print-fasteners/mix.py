from pathlib import Path
import numpy as np, subprocess as sp
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
R=48000
out=np.zeros((R*46,2));rng=np.random.default_rng(686)
lines=Path('lines.txt').read_text().splitlines()
times=[float(x.split()[0]) for x in lines]+[46]
def put(t,s,g,pan=0):
    a=round(t*R)
    s=s*g/(abs(s).max()+1e-8)
    out[a:a+len(s)]+=s[:,None]*np.sqrt(np.array([1-pan,1+pan]))
def band(s,lo,hi):return sosfilt(butter(2,[lo,hi],btype='band',fs=R,output='sos'),s)
for i,l in enumerate(lines):
    t=times[i];d=times[i+1]-t
    path=f'build/{i}.wav'
    r,s=read(path)
    speed=max(1,len(s)/r/(d-.16))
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
def turn(t,d,s=.11):
    friction(t,d,s,520)
    for j,u in enumerate(np.linspace(.04,.97,max(3,round(d*10)))):
        tick(t+d*u,s*rng.uniform(.38,.91),1360+j*38,np.sin(j)*.25,.009)
def seat(t,g=.24):
    tick(t,g,1260,-.1,.03);tick(t+.018,g*.46,3500,.15,.031)
    x=np.arange(7200)/R
    put(t,np.sin(x*(1300-4600*x))*np.exp(-x/.036),g*.55)
turn(.01,.39,.2)
for dt in (0,.007,.021,.067,.096,.13,.19):
    tick(.418+dt,.52*np.exp(-dt*10),rng.integers(390,1730),np.sin(dt*65)*.42,.009)
seat(.47,.35)
for t,d in ((3.36,1.33),(6.28,1.87),(10.26,3.3),(15.6,1.77),(17.54,.84),(18.8,1.7),(20.96,1.86),(30.63,.63),(36.67,.95),(39.8,1.16),(41.88,1.14),(44,1.17)):
    turn(t,d,.074 if t>38 else .102)
for t in [8.34,13.55,22.89,30.08,31.24,34.35,37.64,41.03,43.12,45.21]:seat(t,.24)
for t in (23.44,26.42,28.4,35.73,35.784,36.66):
    tick(t,.19,2700,.14,.069)
friction(26.51,1.91,.084,2210)
friction(28.42,.83,.08,450)
friction(31.9,2.2,.073,360)
friction(34.6,1.09,.095,940)
out=.61*np.tanh(out*1.4)
write('build/mix.wav',R,np.int16(out*32767))


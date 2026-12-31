# Synthesized door drive, brake and robot footsteps. No music or narration.
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(1215)
m=np.zeros((17*R,2))
def ts(d):return np.arange(int(R*d))/R
def add(t,s,g,pan=0):
    x=int(t*R)
    z=s[:len(m)-x]*g/np.max(abs(s))
    m[x:x+len(z)]+=z[:,None]*np.sqrt([1-pan,1+pan])
def noise(x,a,b):
    return sosfilt(butter(2,[a,b],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(x)))
def contact(t,amp=.42,scale=1.0,pan=0):
    x=ts(.285)
    c=np.sin(6.2832*scale*(143*x-89*x*x))+.37*np.sin(6.2832*scale*491*x)
    add(t,c*np.exp(-x*59)*.45+noise(x,120,4200)*np.exp(-x*72),amp,pan)
    add(t+.016,noise(x,970,5600)*np.exp(-x*147),amp*.53,pan)
def drive(t,d,sg,g=.253):
    x=ts(d);u=x/d
    speed=np.sin(u*np.pi)**.72
    attack=np.clip(np.minimum(x,d-x)/.084,0,1)
    f=(178+speed*(76+sg*19))*(1+.016*np.cos(38*x))
    th=np.cumsum(f)*2*np.pi/R
    whir=np.sin(th)+.34*np.sin(2*th)+.12*np.sin(9*th)
    for side in (-1,1):
        roll=noise(x,215,952)*1.37+noise(x,1480,6140)*.282
        y=(.102*whir+roll)*(.93+.07*np.sin(.22*th))*attack*(.35+.65*speed)
        add(t,y,g,side*.66)
    contact(t+d-.017,.345 if sg>0 else .43,.91,.14)
def step(t,g,side):
    contact(t,g,1.38,side*.26)
    x=ts(.105)
    add(t-.06,np.sin(6.28*(418*x+1049*x*x))*np.sin(30*x)**2,g*.22,side*.26)
x=ts(17)
add(0,noise(x,138,1000)*np.clip(np.minimum(x,17-x)*9,0,1),.021)
drive(.001,1.262,-1);drive(1.704,1.38,1)
drive(6.24,2.16,-1);drive(9.24,1.68,1)
drive(14.442,2.168,-1,.204)
for t in [.96,7.92]:
    contact(t,.251,2.98)
    x=ts(.155);add(t+.025,np.sin(8730*x)*np.exp(-29*x)*np.minimum(x*400,1),.146)
for t in [3.706,4.74,13.505]:
    contact(t,.162,3.1)
for i,t in enumerate([.105,.39,.604,.82,1.074,1.327,6.63,6.968,7.24,7.48,7.746,8.046,8.398,12.22,12.6,12.935,13.272,13.58,13.883,14.23,14.642]):
    step(t,.405 if t<11 else .427,(-1)**i)
contact(16.667,.388,.673)
out=np.tanh(m*1.46)*.89
write('build/mix.wav',R,np.int16(out*32767))

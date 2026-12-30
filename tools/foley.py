"""Original mechanical Foley. No recordings, speech or musical material."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
sr=48000
rng=np.random.default_rng(480)
out=np.zeros((19*sr,2))
def times(n):
    return np.arange(round(n*sr))/sr
def add(start,y,amp,pan=0):
    i=round(sr*start)
    stereo=np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
    end=min(i+len(y),len(out))
    out[i:end]+=amp*y[:end-i,None]*stereo
def noise(t,lo,hi):
    a=sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=t.size))
    return a/a.std()
def knock(a,vol=1,scale=1,pan=0):
    t=times(.52)
    y=noise(t,380,5300)*np.exp(-t*139)*.28
    for f,amp,b in [(139,.71,38),(457,.25,55),(1362,.16,30),(3201,.11,23),(4735,.044,19)]:
        y+=amp*np.sin(6.283185*f*scale*t)*np.exp(-b*t)
    add(a,y,vol,pan)
def travel(a,span,power=.38,kind=0,pan=0):
    t=times(span)
    k=t/span
    vel=np.sin(np.pi*k)**.66
    freq=[181,332,85,122][kind]*(1+1.05*vel)*(1+.014*np.sin(108*t))
    phase=np.cumsum(freq*2*np.pi/sr)
    y=.19*np.sin(phase)+.13*np.sin(2*phase)+.06*np.sin(5*phase)+.026*np.sin(9*phase)
    y+=noise(t,480,4600)*(.091+.037*np.sin(.24*phase))
    if kind in [1,2]:y+=noise(t,100,840)*.13+.084*np.sin(.266*phase)
    add(a,y*vel**.6,power,pan)
def swish(a,span,power):
    t=times(span)
    add(a,(noise(t,67,245)*.53+noise(t,600,2300)*.12)*np.sin(np.pi*t/span)**2,power)
def thunk(a,power):
    t=times(.65)
    add(a,(np.sin(2*np.pi*(51*t-1.8*np.exp(-t*53)))+.28*noise(t,60,161))*np.exp(-t*9),power)
def buzz(a):
    t=times(.17)
    add(a,np.sin(t*2*np.pi*774+.4*np.sin(t*300))*np.minimum(1,np.minimum(t,.17-t)*99),.093)
def pop(a,rev=False):
    t=times(.09)
    add(a,np.sin(t*2*np.pi*(590+t*(4300 if not rev else -2900)))*np.sin(t/.09*np.pi)**2,.126)
t=times(19)
for p in [-.8,.8]:
    add(0,noise(t,55,279)+noise(t,600,4000)*.3,.008,p)
knock(0,.67,.75)
travel(.34,1.08,.59)
knock(.96,.33,1.9);pop(.96);swish(.7,.53,.24)
knock(1.42,.56,1.12);pop(1.56)
swish(2.03,.42,.39);thunk(2.25,.45)
for i in range(3):
    a=3.125+2*i
    pan=-.22+i*.16
    travel(a-.02,.45,.42,0,pan)
    knock(a+.425,.57,1.32,pan)
    travel(a+.44,.936,.61,1,pan)
    knock(a+1.364,.85,.92+.08*i,pan)
    knock(a+1.411,.44,1.84,pan)
    travel(a+1.4,.29,.38,0,pan)
    travel(a+1.65,.345,.54,3,pan)
    swish(a+1.633,.35,.22)
travel(9.125,.43,.55)
knock(9.55,.9,.64)
for a in [9.56,10.31]:
    travel(a,.235,.84,2)
    knock(a+.15,.54,1.4)
buzz(9.95);buzz(10.18)
swish(10.51,.48,.47);thunk(10.75,.56)
travel(10.95,.81,.27,3)
knock(11.76,.73,.7);thunk(11.77,.36)
knock(12.37,.23,2.1,-.32);knock(12.68,.23,2.2,.32)
swish(14.26,.51,.43)
travel(14.55,1.08,.54)
knock(15.17,.33,1.9);pop(15.17);knock(15.63,.54,1.12);pop(15.77)
swish(16.06,.39,.28);thunk(16.25,.38)
pop(17.72,True);knock(17.78,.33,1.69);pop(17.94)
for delay,volume in [(680,.122),(1730,.078),(2610,.033)]:
    out[delay:]+=out[:-delay,::-1]*volume
out[-3600:]*=np.linspace(1,0,3600)[:,None]
out[:160]*=np.linspace(0,1,160)[:,None]
write('build/workshop.wav',sr,(np.tanh(1.47*out)*30000).astype(np.int16))

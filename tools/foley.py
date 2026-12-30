"""Original mechanical Foley. No recordings, speech or musical material."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
sr=48000
rng=np.random.default_rng(480)
out=np.zeros((17*sr,2))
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
if __name__=='__main__':
    t=times(17)
    for p in [-.8,.8]:
        add(0,noise(t,55,279)+noise(t,600,4000)*.3,.008,p)
    # The three green marks and the first failed engagement
    for i in range(3):
        knock(.045+.17*i,.39,1.36+.08*i,-.32+.19*i)
    travel(.23,.99,.43,3)
    swish(.84,.53,.22)
    knock(1.22,.49,.8)
    travel(1.33,.57,.56)
    knock(1.90,.85,.9)
    travel(1.91,.28,.82,2)
    knock(2.19,.76,.61)
    travel(2.30,.29,.49,2)
    swish(2.57,.35,.26)
    buzz(2.77);buzz(3.025)
    swish(3.25,.5,.42)
    thunk(3.50,.46)
    # Cutaway replay as tip hits the shoulder
    travel(3.51,.44,.29)
    travel(4.03,.66,.31,3)
    knock(4.69,.92,.67)
    thunk(4.70,.44)
    knock(5.32,.26,1.84,-.24)
    knock(5.67,.31,1.87,.31)
    travel(6.63,.78,.54)
    knock(7.41,.43,1.16)
    swish(7.32,.38,.31)
    # Plunger sliding along the rail and seating
    knock(8.52,.47,1.4,.32)
    travel(8.55,1.29,.43,3,.22)
    u=times(1.29)
    add(8.55,noise(u,1280,3650)*np.sin(np.pi*u/1.29)**.6,.026,.25)
    knock(9.84,.88,.84);knock(9.9,.37,1.67)
    pop(9.96)
    swish(10.31,.4,.23)
    travel(10.75,.74,.43)
    knock(11.49,.53,1.34)
    travel(11.50,2.24,.64,1)
    swish(12.6,.28,.17)
    knock(13.74,.85,.72);knock(13.8,.46,1.37)
    travel(13.88,.67,.49)
    knock(14.55,.47,1.16)
    pop(14.99,True); pop(15.22)
    swish(15.30,.38,.28)
    for i in range(4):
        knock(15.53+i*.156,.31 if i<3 else .58,1.6 if i<3 else .97,-.27+i*.18)
    thunk(16.0,.32)
    for delay,volume in [(680,.122),(1730,.078),(2610,.033)]:
        out[delay:]+=out[:-delay,::-1]*volume
    out[-3600:]*=np.linspace(1,0,3600)[:,None]
    out[:160]*=np.linspace(0,1,160)[:,None]
    write('build/workshop.wav',sr,(np.tanh(1.47*out)*30000).astype(np.int16))

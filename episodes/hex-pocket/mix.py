# Starcat mechanical Foley. No recordings, music or narration.
from pathlib import Path
from scipy.io.wavfile import write
import numpy as np
from scipy.signal import butter,sosfilt
R=48000
a=np.zeros((18*R,2));rng=np.random.default_rng(5154)
def put(t,x,gain,pan=0):
    i=int(t*R);x=x[:len(a)-i]
    a[i:i+len(x)]+=gain*x[:,None]/np.max(abs(x))*np.sqrt([1-pan,1+pan])
def time(d):return np.arange(round(d*R))/R
def noise(t,f,b):
    return sosfilt(butter(2,[f,b],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(t)))
def click(start,g=.34,hz=1380,pan=.0,d=.062):
    x=time(d*7)
    y=noise(x,670,8000)*np.exp(-x/.002)
    for n,r in enumerate([1,1.63,2.462,3.06]):
        y+=np.sin(x*2*np.pi*r*hz)*np.exp(-x*(n+1)/d)/(n+1)
    put(start,y,g,pan)
def impact(start,amp):
    click(start,amp,847,.13,.033);click(start+.021,amp*.4,2550,-.25,.04)
    x=time(.23)
    put(start,(np.sin(930*x-1620*x*x)+.6*noise(x,110,930))*np.exp(-x/.044),amp*.75)
def move(start,d,amp,pan):
    x=time(d);v=np.sin(np.pi*x/d)
    put(start,noise(x,270,2030)*v**1.78,amp,pan)
    put(start,noise(x,90,390)*v**2,amp*.56,pan)
def drive(start,d,gain,free=False):
    x=time(d);u=x/d
    p=(1+.085*np.cos(6.7*x)+.054*np.sin(12*x)) if free else (4*u*(1-u))**.63
    f=169+291*p+8*np.sin(87*x)
    ph=2*np.pi*np.cumsum(f)/R
    v=(np.sin(ph)+.38*np.sin(ph*2.01)+.17*np.cos(ph*3.94))*.121
    v+=.42*noise(x,460,1910)+.14*noise(x,2200,6800)
    vol=np.minimum(1,np.minimum(x/.028,(d-x)/.09))*(.62+.31*p)
    put(start,(v*(.8+.2*np.sin(ph*.092))+noise(x,65,260)*.67)*vol,gain)
    clicks=np.nonzero(np.diff(np.floor(ph/250)))[0]
    for i in clicks:click(start+x[i],.058+.033*p[i],rng.integers(678,1810),.1,.009)
x=time(18)
put(0,noise(x,82,500)*np.minimum(1,np.minimum(18-x,x)*12),.039)
drive(.015,4.04,.28,True)
impact(.045,.37);click(2.252,.19,574);impact(4.051,.4)
move(4.35,1.18,.175,.25);click(4.5,.32,1890)
move(5.78,.71,.228,-.56);move(6.03,.71,.196,.53)
impact(6.715,.59)
click(7.298,.18,2570);move(7.43,.49,.123,.2)
move(7.94,.96,.235,-.22);impact(8.91,.69);click(8.99,.22,1690,.15)
move(9.25,1.1,.21,.14);impact(10.26,.38)
drive(10.34,4.36,.327);click(10.53,.43,2300)
impact(14.658,.81);click(14.74,.38,1030);click(14.81,.26,2275)
move(15.31,.89,.29,-.13);click(15.47,.37,1570);impact(16.2,.41)
write('build/mix.wav',R,np.int16(np.tanh(a*1.62)*27000))

